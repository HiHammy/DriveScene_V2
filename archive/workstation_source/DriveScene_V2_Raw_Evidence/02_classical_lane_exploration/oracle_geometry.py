"""Oracle evidence ablation for fixed geometry; not a deployable detector.
Label-conditioned runs deliberately use human annotations as input.
"""
from pathlib import Path
import sys,types,csv,json,time,argparse
from collections import Counter,defaultdict
import numpy as np
import cv2
from PIL import Image,ImageDraw
root=Path('/home/michael/DriveScene')
here=Path(__file__).resolve().parent
out=here/'oracle_geometry';out.mkdir(exist_ok=True)
sys.path[:0]=[str(root/'src'),str(root/'src/v2')]
from build_road_masks import get_poly_items,extract_vertices
from bdd_lane_geometry import densify_bdd_poly2d
source=(here.parent/'classical_lane_baseline.py').read_text(encoding='utf-8-sig')
line='    binary = (((gx >= a.grad_min) & (gx <= a.grad_max)) | (sat >= a.sat_min)).astype(np.uint8)'
assert source.count(line)==1
m=types.ModuleType('oracle')
exec(compile(source.replace(line,'    binary = a.mask.astype(np.uint8)').replace('return out,valid','return out,valid,warp,inv,fits'),'<oracle>','exec'),m.__dict__)
# Reuse the actual winning classical line segment method. Execute definitions only.
sweep=(here/'classical_pixel_sweep.py').read_text(encoding='utf-8-sig')
prefix=sweep.split("with (root/'data/manifests/v2/bdd100k_lane_split.csv').open")[0]
# Strip output-directory creation, preserve all detector definitions.
prefix=prefix.replace("out.mkdir(exist_ok=True)","")
px=types.ModuleType('pixel')
px.__dict__['__file__']=str(here/'classical_pixel_sweep.py')
exec(compile(prefix,'<pixel_extract>','exec'),px.__dict__)
size=(512,288)
def resized(a):return np.asarray(Image.fromarray(a.astype(np.uint8)).resize(size,Image.Resampling.NEAREST),dtype=bool)
def masks(label,w,h):
    all_lanes=Image.new('L',(w,h));paint=Image.new('L',(w,h))
    da,dp=ImageDraw.Draw(all_lanes),ImageDraw.Draw(paint)
    categories=Counter()
    for obj in json.loads(label.read_text())['frames'][0]['objects']:
        cat=obj.get('category','')
        if not cat.startswith('lane/'):continue
        categories[cat]+=1
        for poly in get_poly_items(obj.get('poly2d')):
            v=extract_vertices(poly)
            if len(v)<2:continue
            if isinstance(poly,dict):v=[[x[0],x[1],poly['types'][i]] for i,x in enumerate(v)]
            pts=densify_bdd_poly2d(v,curve_steps=101,line_steps=10)
            if len(pts)<2:continue
            q=[tuple(x) for x in pts];da.line(q,fill=1,width=6)
            if 'white' in cat or 'yellow' in cat:dp.line(q,fill=1,width=6)
    return np.asarray(all_lanes),np.asarray(paint),categories
def support(fits,inv,w,h,dist):
    fractions=[]
    for fit in fits:
        yy=np.arange(h,dtype=np.float32)
        xx=np.polyval(fit,yy/(h-1))*(w-1)
        points=cv2.perspectiveTransform(np.column_stack([xx,yy]).astype(np.float32).reshape(-1,1,2),inv).reshape(-1,2)
        pred=np.zeros((h,w),np.uint8)
        cv2.polylines(pred,[np.rint(points).astype(np.int32)],False,1,6)
        pred=resized(pred)
        fractions.append(float(np.mean(dist[pred]<=4)) if np.any(pred) else 0.)
    return min(fractions)
configs=[
('lsd_convergence_default','.43,.63,.57,.63,.91,.95,.09,.95','lsd'),
('oracle_all_default','.43,.63,.57,.63,.91,.95,.09,.95','all'),
('oracle_paint_default','.43,.63,.57,.63,.91,.95,.09,.95','paint'),
('oracle_paint_broader','.36,.48,.64,.48,.96,.90,.04,.90','paint')]
with (root/'data/manifests/v2/bdd100k_lane_split.csv').open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
t0=time.monotonic();counts=defaultdict(Counter);rows=[];samples=[];cats=Counter()
sampleids=set(np.linspace(0,len(dev)-1,12,dtype=int))
for i,r in enumerate(dev):
    f=cv2.imread(str(root/r['image_path']));assert f is not None
    h,w=f.shape[:2]
    gt,paint,c=masks(root/r['label_path'],w,h);cats.update(c)
    ls=px.extract(f)['lsd_convergence']
    ls=cv2.resize(ls.astype(np.uint8),(w,h),interpolation=cv2.INTER_NEAREST)
    evidence={'all':gt,'paint':paint,'lsd':ls}
    gt_eval=resized(gt)
    dist=cv2.distanceTransform((~gt_eval).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE) if np.any(gt_eval) else np.full(size[::-1],1e6)
    tiles=[]
    for name,roi,kind in configs:
        args=argparse.Namespace(src=m.parse_quad(roi),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False,mask=evidence[kind])
        diag,ok,warp,inv,fits=m.lane_frame(f,args)
        score=support(fits,inv,w,h,dist) if ok else 0.
        passed=bool(ok and score>=.7)
        for group in ['all','scene:'+r['scene'],'time:'+r['timeofday']]:
            c=counts[group,name];c['n']+=1;c['accepted']+=int(ok);c['supported']+=int(passed)
        rows.append([r['sample_id'],name,int(ok),score,int(passed)])
        if i in sampleids:
            ph=max(90,h//4);im=cv2.resize(diag[ph:ph+h,:w],size)
            cv2.rectangle(im,(0,0),(size[0],24),(0,0,0),-1)
            cv2.putText(im,name+' '+str(round(score,2)),(5,17),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1,cv2.LINE_AA)
            tiles.append(im)
    if tiles:samples.append(np.hstack(tiles))
    if (i+1)%100==0:print('Processed',i+1,'/',len(dev),'seconds',round(time.monotonic()-t0,1),flush=True)
with (out/'summary.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['group','config','images','accepted','supported'])
    for (g,name),c in sorted(counts.items()):
        wr.writerow([g,name,c['n'],c['accepted'],c['supported']])
        if g=='all':print(name,dict(c),flush=True)
with (out/'per_image.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['sample_id','config','accept','min_near4','both_ge70pct_near4']);wr.writerows(rows)
for i in range(0,len(samples),4):
    cv2.imwrite(str(out/f'review_{i//4+1}.jpg'),np.vstack(samples[i:i+4]))
print('Categories',dict(cats),flush=True)
print('FINISHED',round(time.monotonic()-t0,1),'seconds. Oracle uses labels directly, not an accuracy benchmark.',flush=True)
