"""Delayed endpoint recovery and observed image-plane extent proxy diagnostics.
Development only. Does not infer physical extent or change tracker behavior.
"""
from pathlib import Path
import csv,collections,json,hashlib,math
import numpy as np
from phase5_actor_pilot import R,V,C,load,read,write,dump,sha
O=V/'phase5_extent_and_recovery_dev';O.mkdir(exist_ok=False)
D=V/'phase5_actor_development';split=json.loads((C/'phase5_frozen_split.json').read_text())
end=[];extent=[];gaps=[]
for s in split['development']:
 name=s['name'];fr,dd,rr,ge,_=load(name);folder=D/name
 for gap in [0,1,2,4,6]:
  rows=[r for r in read(folder/f'actors_gap{gap}.csv') if r['variant']=='ttl_20']
  obs=collections.defaultdict(dict)
  for r in rows:
   if r['status']=='observed' and r['reference_id']:obs[int(r['frame'])][r['reference_id']]=r
  if gap>0:
   for start in [10,26]:
    resumed=start+gap
    if resumed>=len(fr):continue
    for ref,b in obs[start-1].items():
     if ref not in {r['instance_id'] for r in rr[str(resumed)] if r['status']=='eligible'}:continue
     k=int(b['id']);a=[]
     for delay in range(4):
      i=resumed+delay
      if i>=len(fr):break
      cur=obs[i].get(ref)
      if cur:a.append((delay,int(cur['id'])))
     end.append(dict(scene=name,gap_frames=gap,mask_start=start,resumed=resumed,ref=ref,prior_id=k,followup_frames=min(4,len(fr)-resumed),first_matched_delay=a[0][0] if a else '',first_matched_id=a[0][1] if a else '',first_same_id_delay=next((d for d,t in a if t==k),'')))
  if gap==0:
   for i,items in obs.items():
    refs={r['instance_id']:r for r in rr[str(i)] if r['status']=='eligible'}
    for ref,r in items.items():
     if ref not in refs or not r.get('raw_surface_x') or not r.get('image_plane_width_proxy_m'):continue
     b=refs[ref];bb=json.loads(r['last_box']);rw=float(b['x2'])-float(b['x1']);rh=float(b['y2'])-float(b['y1'])
     if rw<=0 or rh<=0:continue
     dw=bb[2]-bb[0];dh=bb[3]-bb[1];w=float(r['image_plane_width_proxy_m']);h=float(r['image_plane_height_proxy_m'])
     extent.append(dict(scene=name,frame=i,ref=ref,actor_id=r['id'],class_id=r['cls'],width_proxy_m=w,height_proxy_m=h,box_width_px=dw,box_height_px=dh,projected_reference_width_px=rw,projected_reference_height_px=rh,detector_width_ratio=dw/rw,detector_height_ratio=dh/rh,ref_box_same_surface_depth_width_proxy_m=w*rw/dw,ref_box_same_surface_depth_height_proxy_m=h*rh/dh))
print('delayed endpoint events',len(end),'extent rows',len(extent),flush=True)
write(O/'delayed_reacquisition.csv',end);write(O/'image_plane_extent_proxy.csv',extent)
summary=[]
for gap in [1,2,4,6]:
 e=[r for r in end if r['gap_frames']==gap and r['followup_frames']==4]
 for delay in range(4):
  n=len(e);a=sum(r['first_matched_delay']!='' and r['first_matched_delay']<=delay for r in e);b=sum(r['first_same_id_delay']!='' and r['first_same_id_delay']<=delay for r in e)
  summary.append(dict(gap_frames=gap,resumed_delay_frames=delay,n=n,matched=a,same_id=b))
write(O/'reacquisition_summary.csv',summary)
by=[]
for cls in sorted({r['class_id'] for r in extent}):
 a=[r for r in extent if r['class_id']==cls]
 by.append(dict(class_id=cls,n=len(a),median_width_proxy_m=float(np.median([r['width_proxy_m'] for r in a])),median_height_proxy_m=float(np.median([r['height_proxy_m'] for r in a])),median_width_ratio=float(np.median([r['detector_width_ratio'] for r in a])),median_height_ratio=float(np.median([r['detector_height_ratio'] for r in a]))))
write(O/'extent_class_summary.csv',by)
dump(O/'summary.json',dict(scope='Four resumed-frame complete-followup subset. Reappearance by same prior id separate from detection recovery. Extent is image-plane span at the same noisy predicted visible-surface depth, not physical dimensions or BEV footprint; do not promote physical extent.',delayed_recovery=summary,extent=by,sha256={p.name:sha(p) for p in O.iterdir()}))
print('DIAGNOSTICS COMPLETE',json.dumps(summary),flush=True)
