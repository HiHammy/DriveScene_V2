"""Evaluate fixed classical lane masks on the original V2 development split.
Uses the historical target builder, NOT a corrected poly2d parser. Holdout untouched.
Outputs pixel scores, scenario breakdowns and qualitative review; no model training.
"""
from pathlib import Path
import sys, types, csv, argparse, time
from collections import defaultdict, Counter
import numpy as np
import cv2
from PIL import Image

root=Path('/home/michael/DriveScene')
here=Path(__file__).resolve().parent
out=here/'bdd_dev_metrics'
out.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'src'))
from build_road_masks import build_mask_for_sample
base=here.parent/'classical_lane_baseline.py'
source=base.read_text(encoding='utf-8-sig')
assert source.count('return out,valid')==1
m=types.ModuleType('baseline')
exec(compile(source.replace('return out,valid','return out,valid,warp,inv,fits'),str(base),'exec'),m.__dict__)
roi_text='.43,.63,.57,.63,.91,.95,.09,.95'
args=argparse.Namespace(src=m.parse_quad(roi_text),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False)
size=(512,288)
methods=['sobel_hls_full','sobel_hls_roi','paint_full','paint_roi','fitted_ego_boundaries','empty']
def resize_mask(x):
    return np.asarray(Image.fromarray(x.astype(np.uint8)).resize(size,Image.Resampling.NEAREST),dtype=bool)
def stats(pred,gt):
    return np.array([np.count_nonzero(pred&gt),np.count_nonzero(pred&~gt),np.count_nonzero(~pred&gt)],np.int64)
def metrics(v):
    tp,fp,fn=map(int,v)
    def div(a,b):return a/b if b else float('nan')
    return [tp,fp,fn,div(tp,tp+fp+fn),div(tp,tp+fp),div(tp,tp+fn),div(2*tp,2*tp+fp+fn)]
def overlay(img,gt,pred):
    a=img.copy()
    color=np.zeros_like(a)
    color[gt&~pred]=(0,220,255) # yellow GT only
    color[pred&~gt]=(0,0,255) # red false-positive pixel
    color[pred&gt]=(0,220,0) # green overlap
    mask=gt|pred
    a[mask]=cv2.addWeighted(a,.35,color,.65,0)[mask]
    return a
manifest=root/'data/manifests/v2/bdd100k_lane_split.csv'
with manifest.open(newline='') as f: rows=list(csv.DictReader(f))
print('Split counts:',dict(Counter(r['split'] for r in rows)),flush=True)
dev=[r for r in rows if r['split']=='dev']
assert dev
sums=defaultdict(lambda:np.zeros(3,np.int64))
counts=Counter()
results=[]
qual=[]
qual_ids=set(np.linspace(0,len(dev)-1,min(12,len(dev)),dtype=int))
accepts=0
t0=time.monotonic()
for i,row in enumerate(dev):
    image_path=root/row['image_path'];label_path=root/row['label_path']
    gt_native,_=build_mask_for_sample(image_path,label_path,6)
    gt=np.asarray(gt_native.resize(size,Image.Resampling.NEAREST))==3
    frame=cv2.imread(str(image_path))
    assert frame is not None,row['sample_id']
    h,w=frame.shape[:2]
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    gx=np.abs(cv2.Sobel(gray,cv2.CV_32F,1,0,ksize=3))
    gx=(gx*(255./max(float(gx.max()),1e-6))).astype(np.uint8)
    hue,light,sat=cv2.split(cv2.cvtColor(frame,cv2.COLOR_BGR2HLS))
    raw=((gx>=20)&(gx<=100))|(sat>=170)
    k=max(9,int(w/80)|1)
    local=cv2.morphologyEx(light,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    paint=((light>=90)&(sat<=120)&(local>=18))|((hue>=10)&(hue<=40)&(sat>=85)&(light>=55)&(local>=8))
    roi=np.zeros((h,w),np.uint8)
    cv2.fillConvexPoly(roi,np.rint(args.src*np.array([w-1,h-1])).astype(np.int32),1)
    diag,ok,warp,inv,fits=m.lane_frame(frame,args)
    accepts+=int(ok)
    fitted=np.zeros_like(roi)
    if ok:
        # Project each fitted centerline to original image and rasterize at same
        # nominal native width as original historical ground-truth mask.
        y=np.arange(h,dtype=np.float32)
        for fit in fits:
            x=np.polyval(fit,y/(h-1))*(w-1)
            pts=np.column_stack([x,y]).astype(np.float32).reshape(-1,1,2)
            pts=cv2.perspectiveTransform(pts,inv).reshape(-1,2)
            cv2.polylines(fitted,[np.rint(pts).astype(np.int32)],False,1,6)
    preds=[resize_mask(raw),resize_mask(raw&roi.astype(bool)),resize_mask(paint),resize_mask(paint&roi.astype(bool)),resize_mask(fitted),np.zeros_like(gt)]
    groups=['all','scene:'+row['scene'],'time:'+row['timeofday'],'weather:'+row['weather']]
    rr={'sample_id':row['sample_id'],'scene':row['scene'],'time':row['timeofday'],'weather':row['weather'],'accepted':int(ok)}
    for method,pred in zip(methods,preds):
        v=stats(pred,gt)
        for group in groups:
            sums[group,method]+=v;counts[group,method]+=1
        rr.update({method+'_tp':int(v[0]),method+'_fp':int(v[1]),method+'_fn':int(v[2])})
    results.append(rr)
    if i in qual_ids:
        img=np.asarray(Image.open(image_path).convert('RGB').resize(size,Image.Resampling.BILINEAR))[:,:,::-1].copy()
        tiles=[]
        for method,pred in [('GT (yellow)',np.zeros_like(gt)),('Sobel/HLS ROI',preds[1]),('Paint ROI',preds[3]),('Fitted ego boundaries',preds[4])]:
            im=overlay(img,gt,pred)
            cv2.rectangle(im,(0,0),(size[0],25),(0,0,0),-1)
            cv2.putText(im,method,(8,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1,cv2.LINE_AA)
            tiles.append(im)
        qual.append(np.hstack(tiles))
    if (i+1)%100==0:print('Processed',i+1,'/',len(dev),'elapsed',round(time.monotonic()-t0,1),'s',flush=True)
with (out/'per_image.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(results[0]));writer.writeheader();writer.writerows(results)
with (out/'summary.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['group','method','images','tp','fp','fn','iou','precision','recall','f1'])
    for (group,method),v in sorted(sums.items()):
        mm=metrics(v)
        writer.writerow([group,method,counts[group,method],*mm])
        if group=='all':print(method,'TP FP FN',mm[:3],'IoU P R F1',*[round(x,5) for x in mm[3:]],flush=True)
for j in range(0,len(qual),4):
    assert cv2.imwrite(str(out/f'qualitative_{j//4+1}.jpg'),np.vstack(qual[j:j+4]))
print('FINAL dev images',len(dev),'geometric_accepts',accepts,'elapsed',round(time.monotonic()-t0,1),'seconds',flush=True)
print('Original 6px target rasterizer; nominal 512x288 evaluation; full-image lane class includes all lane categories, not just ego lines. No holdout touched.',flush=True)
