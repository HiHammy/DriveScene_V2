"""Oracle support-density diagnostic; deliberately not an accuracy benchmark."""
from pathlib import Path
import csv,types,time
p=Path(__file__).resolve().parent
o=types.ModuleType('oracle_defs')
o.__dict__['__file__']=str(p/'oracle_geometry.py')
src=(p/'oracle_geometry.py').read_text(encoding='utf-8-sig')
exec(compile(src.split('configs=[')[0],'<oracle_defs>','exec'),o.__dict__)
np,cv2,argparse=o.np,o.cv2,o.argparse
out=p/'oracle_geometry'/'support_ablation';out.mkdir(exist_ok=True)
s=o.source.replace(o.line,'    binary = a.mask.astype(np.uint8)').replace('return out,valid','return out,valid,warp,inv,fits')
old='minpix = max(5, round(30*w*h/(1280*720)))'
assert s.count(old)==1
relaxed=types.ModuleType('relaxed')
exec(compile(s.replace(old,'minpix = max(3, round(10*w*h/(1280*720)))'),'<relaxed>','exec'),relaxed.__dict__)
with (o.root/'data/manifests/v2/bdd100k_lane_split.csv').open(newline='') as f:dev=[r for r in csv.DictReader(f) if r['split']=='dev']
configs=['oracle_dilate_9','oracle_lower_minpix','oracle_both','oracle_both_broader']
totals={k:[0,0] for k in configs}
rows=[]
t0=time.monotonic()
for i,r in enumerate(dev):
    frame=cv2.imread(str(o.root/r['image_path']));assert frame is not None
    h,w=frame.shape[:2]
    gt,paint,_=o.masks(o.root/r['label_path'],w,h)
    gt_eval=o.resized(gt)
    dist=cv2.distanceTransform((~gt_eval).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE) if np.any(gt_eval) else np.full(o.size[::-1],1e6)
    dilated=cv2.dilate(gt,np.ones((9,9),np.uint8))
    for k in configs:
        mod=o.m if k=='oracle_dilate_9' else relaxed
        evidence=gt if k=='oracle_lower_minpix' else dilated
        roi='.36,.48,.64,.48,.96,.90,.04,.90' if k.endswith('broader') else '.43,.63,.57,.63,.91,.95,.09,.95'
        a=argparse.Namespace(src=mod.parse_quad(roi),grad_min=20,grad_max=100,sat_min=170,margin=.08,approx_meters=False,mask=evidence)
        _,valid,_,inv,fits=mod.lane_frame(frame,a)
        score=o.support(fits,inv,w,h,dist) if valid else 0.
        passed=bool(valid and score>=.7)
        totals[k][0]+=int(valid);totals[k][1]+=int(passed)
        rows.append([r['sample_id'],k,int(valid),score,int(passed)])
    if (i+1)%200==0:print('Processed',i+1,'/',len(dev),'seconds',round(time.monotonic()-t0,1),flush=True)
with (out/'summary.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['config','images','accepted','optimistic_supported'])
    for k,(a,b) in totals.items():wr.writerow([k,len(dev),a,b]);print(k,'accepted',a,'supported',b,flush=True)
with (out/'per_image.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['sample_id','config','accepted','min_near4','both_ge70pct_near4']);wr.writerows(rows)
print('FINISHED',round(time.monotonic()-t0,1),'seconds; label-conditioned sensitivity test only',flush=True)
