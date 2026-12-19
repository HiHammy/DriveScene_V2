"""Oracle instance association and robust curve-fitting diagnostic, dev only.
Known annotation instances and known seeds are privileged diagnostic inputs,
not a deployed lane detector. Evaluate only uniquely intersecting painted lanes.
"""
from pathlib import Path
import sys,csv,json,time
from collections import defaultdict,Counter
import numpy as np
import cv2
root=Path('/home/michael/DriveScene')
out=Path(__file__).resolve().parent/'instance_geometry'
out.mkdir(exist_ok=True)
sys.path[:0]=[str(root/'src'),str(root/'src/v2')]
from build_road_masks import get_poly_items,extract_vertices
from bdd_lane_geometry import densify_bdd_poly2d
rng=np.random.default_rng(20261214)
W,H=512,288
ys=np.linspace(.48,.95,32)
def cross_rows(pts):
    a=pts[:-1];b=pts[1:];dy=b[:,1]-a[:,1]
    result=np.full(len(ys),np.nan)
    for i,y in enumerate(ys):
        hit=(np.abs(dy)>1e-9)&(y>=np.minimum(a[:,1],b[:,1]))&(y<=np.maximum(a[:,1],b[:,1]))
        if not hit.any():continue
        xx=np.sort(a[hit,0]+(y-a[hit,1])*(b[hit,0]-a[hit,0])/dy[hit])
        if xx[-1]-xx[0]<1e-4 and 0<=xx.mean()<1:result[i]=xx.mean()
    return result
def instances(path,w,h):
    out=[]
    for obj in json.loads(path.read_text())['frames'][0]['objects']:
        cat=obj.get('category','')
        if not cat.startswith('lane/') or not any(c in cat for c in ['white','yellow']):continue
        for poly in get_poly_items(obj.get('poly2d')):
            v=extract_vertices(poly)
            if len(v)<2:continue
            if isinstance(poly,dict):v=[[x[0],x[1],poly['types'][i]] for i,x in enumerate(v)]
            p=densify_bdd_poly2d(v,curve_steps=101,line_steps=12)/[w-1,h-1]
            if len(p)<2:continue
            arr=cross_rows(p)
            if np.isfinite(arr).any():out.append(arr)
    return np.asarray(out).reshape(-1,len(ys))
def fit(x,y):
    return np.linalg.lstsq(np.column_stack([y*y,y,np.ones_like(y)]),x,rcond=None)[0]
def ransac(x,y):
    # Same fit representation as LS; deterministic 48 nondegenerate hypotheses.
    n=len(x)
    combos=np.array([rng.choice(n,3,replace=False) for _ in range(48)])
    yy=y[combos];xx=x[combos]
    mat=np.stack([yy*yy,yy,np.ones_like(yy)],axis=-1)
    try: co=np.linalg.solve(mat,xx[...,None])[...,0]
    except np.linalg.LinAlgError:return fit(x,y)
    pred=co@np.stack([y*y,y,np.ones_like(y)])
    residual=np.abs(pred-x)
    good=residual<=4/W
    counts=good.sum(axis=1)
    costs=np.minimum(residual,4/W).sum(axis=1)
    idx=np.lexsort((costs,-counts))[0]
    mask=good[idx]
    return fit(x[mask],y[mask]) if mask.sum()>=3 else fit(x,y)
def ipm_predict(x,y,q,src):
    dst=np.float32([[.25,0],[.75,0],[.75,1],[.25,1]])
    M=cv2.getPerspectiveTransform(np.float32(src),dst)
    inv=cv2.getPerspectiveTransform(dst,np.float32(src))
    a=cv2.perspectiveTransform(np.column_stack([x,y]).astype(np.float32).reshape(-1,1,2),M).reshape(-1,2)
    if not np.isfinite(a).all() or np.ptp(a[:,1])<.01:return np.full(len(q),np.nan)
    c=fit(a[:,0],a[:,1])
    yy=np.linspace(a[:,1].min(),a[:,1].max(),300)
    p=cv2.perspectiveTransform(np.column_stack([np.polyval(c,yy),yy]).astype(np.float32).reshape(-1,1,2),inv).reshape(-1,2)
    if not np.isfinite(p).all() or not (np.all(np.diff(p[:,1])>0) or np.all(np.diff(p[:,1])<0)):return np.full(len(q),np.nan)
    order=np.argsort(p[:,1])
    return np.interp(q,p[order,1],p[order,0],left=np.nan,right=np.nan)
errors=defaultdict(list);coverage=Counter();assoc=defaultdict(Counter);scene_counts=Counter()
def score(method,pred,truth):
    ok=np.isfinite(pred);coverage[method]+=len(truth)
    errors[method].extend((np.abs(pred[ok]-truth[ok])*W).tolist())
def association(arr,target,method):
    # Oracle seed: the lowest two visible rows from the target instance.
    # Predict upward among pooled annotated crossings; no image segmentation error.
    row_ids=np.flatnonzero(np.isfinite(arr[target]))[::-1]
    if len(row_ids)<8:return
    j0,j1=row_ids[:2];history=[(j0,arr[target,j0]),(j1,arr[target,j1])]
    for j in row_ids[2:]:
        assoc[method]['opportunities']+=1
        jp,xp=history[-1];pred=xp
        if method=='velocity':
            jpp,xpp=history[-2];pred=xp+(xp-xpp)*(j-jp)/(jp-jpp)
        pool=np.flatnonzero(np.isfinite(arr[:,j]))
        delta=np.abs(arr[pool,j]-pred);k=int(np.argmin(delta))
        if delta[k]>.09:
            assoc[method]['reject']+=1
            continue
        chosen=int(pool[k]);xx=arr[chosen,j]
        history.append((j,xx))
        assoc[method]['chosen']+=1
        assoc[method]['exact']+=int(chosen==target)
        assoc[method]['near2']+=int(abs(xx-arr[target,j])*W<=2)
        assoc[method]['wrong']+=int(chosen!=target)
with (root/'data/manifests/v2/bdd100k_lane_split.csv').open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
assert len(dev)==1000
s0=[[.43,.63],[.57,.63],[.91,.95],[.09,.95]]
s1=[[.36,.48],[.64,.48],[.96,.90],[.04,.90]]
t0=time.monotonic();lanes=0;all_instances=0;used_images=0
for i,r in enumerate(dev):
    # Read image dimensions, not pixels; annotations are diagnostic input.
    from PIL import Image
    with Image.open(root/r['image_path']) as im:w,h=im.size
    arr=instances(root/r['label_path'],w,h);all_instances+=len(arr)
    any_used=False
    for j,row in enumerate(arr):
        ids=np.flatnonzero(np.isfinite(row))
        if len(ids)<8:continue
        # Endpoints always training; alternate interior rows held out.
        test=ids[1:-1:2];train=np.setdiff1d(ids,test)
        if len(train)<4 or len(test)<3:continue
        any_used=True;lanes+=1;scene_counts[r['scene']]+=1
        x=row[train];y=ys[train];truth=row[test];q=ys[test]
        pred=np.polyval(fit(x,y),q)
        score('image_ls_clean',pred,truth)
        for key,src in [('ipm_default',s0),('ipm_broad',s1)]:
            # Only assess within the selected ROI, not extrapolated support.
            lo,hi=src[0][1],src[2][1]
            left=np.interp(y,[lo,hi],[src[0][0],src[3][0]])
            right=np.interp(y,[lo,hi],[src[1][0],src[2][0]])
            use=(y>=lo)&(y<=hi)&(x>=left)&(x<=right)
            if use.sum()>=4:
                p=ipm_predict(x[use],y[use],q,src)
                qleft=np.interp(q,[lo,hi],[src[0][0],src[3][0]])
                qright=np.interp(q,[lo,hi],[src[1][0],src[2][0]])
                p[(q<lo)|(q>hi)|(truth<qleft)|(truth>qright)]=np.nan
            else:p=np.full(len(q),np.nan)
            score(key,p,truth)
            # Paired direct-image fit uses identical training support and test rows.
            pp=np.polyval(fit(x[use],y[use]),q) if use.sum()>=4 else np.full(len(q),np.nan)
            pp[~np.isfinite(p)]=np.nan
            score(key+'_paired_image_ls',pp,truth)
        for frac in [0.,.20,.40]:
            noise=x+rng.normal(0,1.5/W,len(x))
            n=int(round(frac*len(x)))
            if n:
                idx=rng.choice(len(x),n,replace=False)
                noise[idx]+=rng.choice([-1,1],n)*rng.uniform(30/W,90/W,n)
            tag=str(int(frac*100))
            score('ls_noise_'+tag,np.polyval(fit(noise,y),q),truth)
            score('ransac_noise_'+tag,np.polyval(ransac(noise,y),q),truth)
        association(arr,j,'nearest');association(arr,j,'velocity')
    used_images+=int(any_used)
    if (i+1)%200==0:print('images',i+1,'instances used',lanes,'seconds',round(time.monotonic()-t0,1),flush=True)
with (out/'fit_summary.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['method','evaluated_points','possible_points','coverage','mae_px','median_px','p90_px','within4'])
    for k,e in sorted(errors.items()):
        a=np.asarray(e);row=[k,len(a),coverage[k],len(a)/coverage[k],a.mean(),np.median(a),np.quantile(a,.9),np.mean(a<=4)]
        wr.writerow(row);print(k,'n',len(a),'coverage',round(row[3],4),'MAE',round(row[4],3),'p90',round(row[6],3),'within4',round(row[7],4),flush=True)
with (out/'association_summary.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['method','opportunities','chosen','exact','near2','wrong','reject'])
    for k,c in assoc.items():
        wr.writerow([k,*[c[z] for z in ['opportunities','chosen','exact','near2','wrong','reject']]])
        print(k,dict(c),flush=True)
print('FINAL images',len(dev),'used_images',used_images,'all_crossing_instances',all_instances,'eligible_instances',lanes,'scenes',dict(scene_counts),'seconds',round(time.monotonic()-t0,1),flush=True)
print('Oracle instance control, row interpolation and synthetic corruption only. No ego GT; no holdout.',flush=True)
