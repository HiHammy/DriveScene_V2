"""Development-only fixed classical pixel detector comparison.
Tune on 200 deterministic random dev images; freeze selection, score 800 others.
The whole development split was previously used for exploratory experiments.
No holdout access or learned models.
"""
from pathlib import Path
import csv,sys,time
from collections import defaultdict
import numpy as np
import cv2
from PIL import Image
root=Path('/home/michael/DriveScene')
out=Path(__file__).resolve().parent/'classical_pixel_sweep'
out.mkdir(exist_ok=True)
sys.path.insert(0,str(root/'src'))
from build_road_masks import build_mask_for_sample
size=(512,288);w,h=size
lsd=cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD)
names=['paint_reference','sobel_reference','lsd_lower_12','lsd_lower_25','lsd_oblique_12','lsd_convergence','lsd_paint_support','ridge_3','ridge_5','ridge_8','ridge_12','ridge_color_3','ridge_color_5','ridge_color_8']
def res(x):return np.asarray(Image.fromarray(x.astype(np.uint8)).resize(size,Image.Resampling.NEAREST),dtype=bool)
def extract(frame):
    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    gx=np.abs(cv2.Sobel(gray,cv2.CV_32F,1,0,ksize=3))
    gx=(gx*255/max(float(gx.max()),1e-6)).astype(np.uint8)
    hue,l,sat=cv2.split(cv2.cvtColor(frame,cv2.COLOR_BGR2HLS))
    k=max(9,int(frame.shape[1]/80)|1)
    local=cv2.morphologyEx(l,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    paint=res(((l>=90)&(sat<=120)&(local>=18))|((hue>=10)&(hue<=40)&(sat>=85)&(l>=55)&(local>=8)))
    sobel=res(((gx>=20)&(gx<=100))|(sat>=170))
    small=cv2.resize(frame,size,interpolation=cv2.INTER_AREA)
    g=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
    hc,lc,sc=cv2.split(cv2.cvtColor(small,cv2.COLOR_BGR2HLS))
    lower=(np.arange(h)[:,None]>=.40*h)&(np.arange(h)[:,None]<=.96*h)
    paint_d=cv2.dilate(paint.astype(np.uint8),np.ones((5,5),np.uint8))>0
    masks={k:np.zeros((h,w),np.uint8) for k in names[2:7]}
    lines=lsd.detect(g)[0]
    if lines is not None:
        for x1,y1,x2,y2 in lines.reshape(-1,4):
            dx=x2-x1;dy=y2-y1;length=float(np.hypot(dx,dy))
            if length<12 or min(y1,y2)<.40*h:continue
            a=(round(float(x1)),round(float(y1)));b=(round(float(x2)),round(float(y2)))
            flags=['lsd_lower_12']
            if length>=25:flags.append('lsd_lower_25')
            if abs(dy)>=.30*length:flags.append('lsd_oblique_12')
            if abs(dy)>=.30*length:
                vx=x1+dx*(.43*h-y1)/dy
                if .12*w<vx<.88*w:flags.append('lsd_convergence')
            xx=np.clip(np.rint(np.linspace(x1,x2,20)).astype(int),0,w-1)
            yy=np.clip(np.rint(np.linspace(y1,y2,20)).astype(int),0,h-1)
            if np.mean(paint_d[yy,xx])>=.25:flags.append('lsd_paint_support')
            for nm in flags:cv2.line(masks[nm],a,b,1,2)
    ridge=np.zeros((h,w),np.float32)
    for sigma in [.8,1.6,3.2]:
        z=cv2.GaussianBlur(g.astype(np.float32),(0,0),sigma)
        xx=cv2.Sobel(z,cv2.CV_32F,2,0,ksize=3,scale=.25)*sigma*sigma
        yy=cv2.Sobel(z,cv2.CV_32F,0,2,ksize=3,scale=.25)*sigma*sigma
        xy=cv2.Sobel(z,cv2.CV_32F,1,1,ksize=3,scale=.25)*sigma*sigma
        d=np.sqrt((xx-yy)**2+4*xy**2)
        a=(xx+yy-d)/2;b=(xx+yy+d)/2
        strength=np.maximum(-a,0)*np.maximum(0,1-np.abs(b)/(np.abs(a)+1e-6))
        ridge=np.maximum(ridge,strength)
    color=((lc>=100)&(sc<=140))|((hc>=10)&(hc<=40)&(sc>=70)&(lc>=45))
    pred={'paint_reference':paint,'sobel_reference':sobel}
    pred.update({n:(v>0)&lower for n,v in masks.items()})
    for t in [3,5,8,12]:pred['ridge_'+str(t)]=(ridge>=t)&lower
    for t in [3,5,8]:pred['ridge_color_'+str(t)]=(ridge>=t)&lower&color
    return pred
def triple(p,g):return np.array([np.count_nonzero(p&g),np.count_nonzero(p&~g),np.count_nonzero(~p&g)],np.int64)
def metrics(v):
    tp,fp,fn=map(int,v)
    return [tp,fp,fn,tp/max(1,tp+fp+fn),tp/max(1,tp+fp),tp/max(1,tp+fn)]
with (root/'data/manifests/v2/bdd100k_lane_split.csv').open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
assert len(dev)==1000
rng=np.random.default_rng(20261214)
perm=rng.permutation(len(dev))
tuning=perm[:200];later=perm[200:]
def evaluate(ids,selected,tag):
    sums=defaultdict(lambda:np.zeros(3,np.int64));counts=defaultdict(int);rows=[];tiles=[]
    t0=time.monotonic()
    for j,i in enumerate(ids):
        r=dev[int(i)];ip=root/r['image_path'];lp=root/r['label_path']
        g,_=build_mask_for_sample(ip,lp,6);g=np.asarray(g.resize(size,Image.Resampling.NEAREST))==3
        f=cv2.imread(str(ip));assert f is not None
        pred=extract(f)
        for n in selected:
            v=triple(pred[n],g)
            for group in ['all','scene:'+r['scene'],'weather:'+r['weather'],'time:'+r['timeofday']]:
                sums[group,n]+=v;counts[group,n]+=1
            rows.append([r['sample_id'],n,*v])
        if tag=='later' and j in [0,100,200,300,400,500,600,700]:
            f=cv2.resize(f,size);panels=[]
            for n in selected:
                q=pred[n];img=f.copy();col=np.zeros_like(img)
                col[g&~q]=(0,220,255);col[q&~g]=(0,0,255);col[g&q]=(0,220,0)
                mask=g|q;img[mask]=cv2.addWeighted(img,.30,col,.70,0)[mask]
                cv2.rectangle(img,(0,0),(w,23),(0,0,0),-1)
                cv2.putText(img,n,(5,17),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv2.LINE_AA)
                panels.append(img)
            tiles.append(np.hstack(panels))
        if (j+1)%100==0:print(tag,j+1,'/',len(ids),'elapsed',round(time.monotonic()-t0,1),flush=True)
    with (out/(tag+'_summary.csv')).open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['group','method','n','tp','fp','fn','iou','precision','recall'])
        for (group,n),v in sorted(sums.items()):
            wr.writerow([group,n,counts[group,n],*metrics(v)])
            if group=='all':print(tag,n,metrics(v),flush=True)
    with (out/(tag+'_per_image.csv')).open('w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['id','method','tp','fp','fn']);wr.writerows(rows)
    if tiles:
        for i in range(0,len(tiles),4):cv2.imwrite(str(out/f'later_review_{i//4+1}.jpg'),np.vstack(tiles[i:i+4]))
    return {n:metrics(sums['all',n])[3] for n in selected}
scores=evaluate(tuning,names,'tuning')
winner=max(names,key=lambda n:scores[n])
print('Frozen tuning winner',winner,scores[winner],flush=True)
selected=list(dict.fromkeys(['paint_reference','sobel_reference',winner]))
evaluate(later,selected,'later')
(out/'protocol.txt').write_text('Original V2 1000-image dev split only. Fixed RNG 20261214 200/800 partition. Select maximum micro-IoU among 14 classical configurations on 200 tuning images; compare winner and two original references on 800 later images. Entire dev split previously used in earlier exploratory metrics. No independent final test, original 1000-image holdout untouched. Historical 6-pixel native rasterizer including all lane/* classes. Nominal 512x288 mask. No checkpoint comparison. Winner: '+winner+'\n')
print('FINISHED',flush=True)
