"""Annotation semantics sensitivity and optimistic any-lane alignment.
Does not identify the ego-lane ground truth. No holdout evaluation.
"""
from pathlib import Path
import sys, types, csv, argparse, time, json
from collections import defaultdict, Counter
import numpy as np
import cv2
from PIL import Image, ImageDraw
root=Path('/home/michael/DriveScene')
here=Path(__file__).resolve().parent
out=here/'bdd_geometry_audit';out.mkdir(exist_ok=True)
sys.path[:0]=[str(root/'src'),str(root/'src/v2')]
from build_road_masks import build_mask_for_sample,get_poly_items,extract_vertices
from bdd_lane_geometry import densify_bdd_poly2d
base=here.parent/'classical_lane_baseline.py'
source=base.read_text(encoding='utf-8-sig')
m=types.ModuleType('base')
assert source.count('return out,valid')==1
exec(compile(source.replace('return out,valid','return out,valid,warp,inv,fits'),str(base),'exec'),m.__dict__)
args=argparse.Namespace(src=m.parse_quad('.43,.63,.57,.63,.91,.95,.09,.95'),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False)
size=(512,288)
def res(x):return np.asarray(Image.fromarray(x.astype(np.uint8)).resize(size,Image.Resampling.NEAREST),dtype=bool)
def corrected(path,w,h):
    data=json.loads(path.read_text())
    canvas=Image.new('L',(w,h));draw=ImageDraw.Draw(canvas)
    curves=0
    for obj in data['frames'][0]['objects']:
        if not obj.get('category','').startswith('lane/'):continue
        for poly in get_poly_items(obj.get('poly2d')):
            v=extract_vertices(poly)
            if len(v)<2:continue
            if isinstance(poly,dict):
                # Some BDD schemas store a separate type string.
                t=poly.get('types')
                if t is None:raise ValueError('dict has no point types')
                if len(t)!=len(v):raise ValueError('type length mismatch')
                v=[[x[0],x[1],t[i]] for i,x in enumerate(v)]
            if any(len(x)<3 for x in v):raise ValueError('missing point type')
            curves+=int(any(x[2]=='C' for x in v[1:]))
            pts=densify_bdd_poly2d(v,curve_steps=101,line_steps=10)
            if len(pts)>=2:draw.line([tuple(x) for x in pts],fill=1,width=6)
    return np.asarray(canvas.resize(size,Image.Resampling.NEAREST),dtype=bool),curves
def triple(p,g):return np.array([np.count_nonzero(p&g),np.count_nonzero(p&~g),np.count_nonzero(~p&g)],np.int64)
def iou(v):return v[0]/max(1,sum(v))
def align(pred,gt):
    if not np.any(pred):return [0.,0.,0.]
    if not np.any(gt):return [0.,0.,0.]
    dist=cv2.distanceTransform((~gt).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    return [float(np.mean(dist[pred]<=t)) for t in [2.,4.,8.]]
manifest=root/'data/manifests/v2/bdd100k_lane_split.csv'
with manifest.open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
totals=defaultdict(lambda:np.zeros(3,np.int64));groups=defaultdict(Counter);errors=[];rows=[];sample_tiles=[];curved_images=0;valid_images=0;any_pairs=0;accepted=0
t0=time.monotonic()
for i,r in enumerate(dev):
    image_path=root/r['image_path'];label=root/r['label_path']
    f=cv2.imread(str(image_path));assert f is not None
    h,w=f.shape[:2]
    old,_=build_mask_for_sample(image_path,label,6)
    old=np.asarray(old.resize(size,Image.Resampling.NEAREST))==3
    try:new,ncurves=corrected(label,w,h)
    except (ValueError,RuntimeError,TypeError,IndexError) as e:
        errors.append((r['sample_id'],str(e)));continue
    valid_images+=1;curved_images+=int(ncurves>0)
    totals['legacy_vs_corrected']+=triple(old,new)
    diag,ok,warp,inv,fits=m.lane_frame(f,args)
    keys=['all','scene:'+r['scene'],'time:'+r['timeofday'],'weather:'+r['weather']]
    for key in keys:groups[key]['images']+=1;groups[key]['accepted']+=int(ok)
    accepted+=int(ok)
    fitted=np.zeros_like(old)
    scores=[]
    if ok:
        for fit in fits:
            y=np.arange(h,dtype=np.float32)
            x=np.polyval(fit,y/(h-1))*(w-1)
            pts=cv2.perspectiveTransform(np.column_stack([x,y]).astype(np.float32).reshape(-1,1,2),inv).reshape(-1,2)
            mask=np.zeros((h,w),np.uint8)
            cv2.polylines(mask,[np.rint(pts).astype(np.int32)],False,1,6)
            pred=res(mask);fitted|=pred
            scores.append(align(pred,new))
        pair=np.min(scores,axis=0)
        # Optimistic criterion: both curves have >=70% predicted pixels
        # within 4 evaluation pixels of ANY annotated lane, not necessarily ego.
        supported=bool(pair[1]>=.7)
        any_pairs+=int(supported)
        for key in keys:groups[key]['supported']+=int(supported)
        rows.append([r['sample_id'],r['scene'],r['timeofday'],r['weather'],*scores[0],*scores[1],int(supported)])
        if len(sample_tiles)<16 and (len(sample_tiles)%2==0 or not supported):
            tile=cv2.resize(f,size)
            tile[new]=(0,220,255);tile[fitted]=(255,60,50)
            cv2.putText(tile,f'{r["sample_id"]} | both near4 min={pair[1]:.2f}',(3,15),cv2.FONT_HERSHEY_SIMPLEX,.4,(255,255,255),1,cv2.LINE_AA)
            sample_tiles.append(tile)
    light=cv2.cvtColor(f,cv2.COLOR_BGR2HLS)
    hue,l,sat=cv2.split(light)
    k=max(9,int(w/80)|1)
    local=cv2.morphologyEx(l,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    paint=res(((l>=90)&(sat<=120)&(local>=18))|((hue>=10)&(hue<=40)&(sat>=85)&(l>=55)&(local>=8)))
    for nm,pred in [('paint',paint),('fit',fitted)]:
        totals[nm+'_legacy']+=triple(pred,old)
        totals[nm+'_corrected']+=triple(pred,new)
    if (i+1)%100==0:print('Processed',i+1,'valid',valid_images,'errors',len(errors),'elapsed',round(time.monotonic()-t0,1),flush=True)
with (out/'accepted_alignment.csv').open('w',newline='') as f:
    c=csv.writer(f);c.writerow(['id','scene','time','weather','left_near2','left_near4','left_near8','right_near2','right_near4','right_near8','both_ge70pct_near4']);c.writerows(rows)
with (out/'groups.csv').open('w',newline='') as f:
    c=csv.writer(f);c.writerow(['group','images','accepted','optimistic_supported'])
    for k,v in sorted(groups.items()):c.writerow([k,v['images'],v['accepted'],v['supported']])
with (out/'parser_errors.csv').open('w',newline='') as f:
    c=csv.writer(f);c.writerow(['id','error']);c.writerows(errors)
with (out/'mask_sensitivity.csv').open('w',newline='') as f:
    c=csv.writer(f);c.writerow(['comparison','tp','fp','fn','iou'])
    for k,v in totals.items():c.writerow([k,*v,iou(v)]);print(k,round(iou(v),6),flush=True)
if sample_tiles:
    for j in range(0,len(sample_tiles),8):
        s=sample_tiles[j:j+8]
        while len(s)%2:s.append(np.zeros_like(s[0]))
        cv2.imwrite(str(out/f'alignment_samples_{j//8+1}.jpg'),np.vstack([np.hstack(s[z:z+2]) for z in range(0,len(s),2)]))
print('FINAL images',valid_images,'parser_errors',len(errors),'with_C_curves',curved_images,'accepted',accepted,'optimistic_supported',any_pairs,'seconds',round(time.monotonic()-t0,1),flush=True)
print('Support is only proximity to any annotated lane; not verified ego identity or ground-truth correctness.',flush=True)
