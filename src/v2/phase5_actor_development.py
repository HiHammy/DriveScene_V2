"""Phase5 development evaluation of persistence. No test. Uses frozen DS-A.
All annotation association and support labels are computed after predictions.
"""
from pathlib import Path
import json,csv,collections,argparse,math,time,hashlib
import numpy as np,cv2
from nuscenes.nuscenes import NuScenes
from phase5_actor_pilot import R,V,C,D,load,replay,Memory,read,write,dump,sha,obj,assign,measure,GRID
from pyquaternion import Quaternion
O=V/'phase5_actor_development';cfg=json.loads((C/'phase5_frozen_split.json').read_text())
policy=json.loads((C/'phase5_development_protocol.json').read_text())
assert not {x['name'] for x in cfg['development']}&{x['name'] for x in cfg['test']}
assert not O.exists();O.mkdir()
sig=json.loads((V/'phase5_actor_pilot/radial_proxy.json').read_text())['sigma_per_axis_m']
assert sha(V/'phase5_actor_pilot/radial_proxy.json')==policy['radial_proxy_sha']
cv2.setNumThreads(1);cv2.setRNGSeed(42)
print('Loading nuScenes metadata; evaluate development only',flush=True)
nusc=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
def present(f):
 sample=nusc.get('sample',f['sample_token'])
 return {a['instance_token']:a for a in [nusc.get('sample_annotation',t) for t in sample['anns']]}
def match(fr,rr,rep):
 frames=[]
 for f,(_,_,obs) in zip(fr,rep):
  r=[x for x in rr[f['frame']] if x['status']=='eligible'];m={obs[j]['id']:r[i]['instance_id'] for i,j in assign([obj(x,'instance_id') for x in r],obs)}
  frames.append(m)
 return frames
def endpoint(fr,rr,rep,matched,gap):
 rows=[]
 for start in [10,26]:
  if gap<=0 or start+gap>=len(fr):continue
  bef={v:k for k,v in matched[start-1].items()};after={v:k for k,v in matched[start+gap].items()}
  current={r['instance_id'] for r in rr[fr[start+gap]['frame']] if r['status']=='eligible'}
  for ref,tid in bef.items():
   if ref not in current:continue
   rows.append(dict(scene=fr[0]['scene'],gap_frames=gap,start=start,end=start+gap,ref=ref,prior_id=tid,post_id=after.get(ref,''),reacquired=int(ref in after),same_id=int(after.get(ref)==tid)))
 return rows
def eval_variant(fr,rr,ge,rep,matched,ann,variant,gap):
 mode=variant['mode'];ttl=variant['ttl'];mem=Memory(mode,sig,ttl,q=variant.get('q',4.));anchors={};rows=[];events=[];counts=collections.Counter()
 for idx,(f,(ts,drop,obs),mm,annnow) in enumerate(zip(fr,rep,matched,ann)):
  k=f['frame'];projected={r['instance_id']:r for r in rr[k]};ob={o['id']:o for o in obs}
  # Predictions use only observation history; all reference logic below is scoring.
  # Optional gate-only variant uses last raw metric rather than filtered metric.
  prior_mode=mem.mode
  if variant.get('gate_only'):
   mem.mode='fixed'
  pred=mem.step(ts,obs)
  if variant.get('gate_only'):
   pred=[p for p in pred if p['status']=='observed' or (p['hits']>=2 and p['score']>=.18 and p['radial_std_proxy'] is not None and p['radial_std_proxy']<=12 and p['metric_age_s']<=ttl)]
  mem.mode=prior_mode
  pm={p['id']:p for p in pred}
  for tid,o in ob.items():
   ref=mm.get(tid)
   if ref:anchors[tid]=dict(ref=ref,last=ts)
   else:anchors.pop(tid,None)
  pose=ge[k]['ego_pose'];rot=Quaternion(pose['rotation']).rotation_matrix;trans=np.asarray(pose['translation'])
  for p in pred:
   tid=p['id'];anchor=anchors.get(tid);rid=anchor['ref'] if anchor else '';a=annnow.get(rid);g=projected.get(rid)
   status='unanchored' if not rid else 'projected_'+g['status'] if g else 'annotated_outside_projection' if a else 'annotation_absent'
   point=np.array([p['global_x'],p['global_y'],p['global_z']]) if p['global_x'] is not None else None
   if point is not None:
    ego=rot.T@(point-trans);ri,ci,valid=GRID.ego_xy_to_grid(*ego[:2]);ri,ci=(int(ri),int(ci)) if valid else (None,None)
   else:ego=[None]*3;ri=ci=None
   error=float(np.linalg.norm(point[:2]-np.asarray(a['translation'][:2]))) if point is not None and a else None
   r=dict(scene=f['scene'],frame=k,gap_frames=gap,drop=int(drop),variant=variant['name'],ts=ts,**{key:v for key,v in p.items() if key!='last_box'},last_box=json.dumps(p['last_box']),reference_id=rid,reference_status=status,center_error_m=error,ego_x=ego[0],ego_y=ego[1],ego_z=ego[2],grid_row=ri,grid_col=ci)
   if tid in ob and measure(ob[tid]['det']) is not None:
    d=ob[tid]['det'];ca=ge[k]['calibration'];K=np.array(ca['camera_intrinsic']);z=float(d['z']);bb=ob[tid]['box'];r.update(raw_surface_x=float(d['global_x']),raw_surface_y=float(d['global_y']),raw_surface_z=float(d['global_z']),image_plane_width_proxy_m=(bb[2]-bb[0])*z/K[0,0],image_plane_height_proxy_m=(bb[3]-bb[1])*z/K[1,1])
   rows.append(r)
   counts[p['status']]+=1
   if p['status']=='hypothesis':counts['hypothesis_'+status]+=1
  for tid,a0 in list(anchors.items()):
   age=ts-a0['last']
   if age>3.05:del anchors[tid];continue
   if tid in ob:continue
   rid=a0['ref'];a=annnow.get(rid);g=projected.get(rid);p=pm.get(tid)
   status='projected_'+g['status'] if g else 'annotated_outside_projection' if a else 'annotation_absent'
   counts['opportunity_'+status]+=1;counts['emitted_'+status]+=bool(p)
   events.append(dict(scene=f['scene'],frame=k,gap_frames=gap,drop=int(drop),variant=variant['name'],ts=ts,actor_id=tid,reference_id=rid,age_s=age,status=status,emitted=int(p is not None),has_metric=int(p is not None and p['global_x'] is not None)))
 return rows,events,dict(counts)
start=time.monotonic();summary=[];endpoints=[]
for si,s in enumerate(cfg['development']):
 name=s['name'];fr,dd,rr,ge,emb=load(name);ann=[present(f) for f in fr];p=O/name;tmp=O/(name+'.partial');tmp.mkdir()
 for gap in [0,1,2,4,6]:
  rep,motion=replay(fr,dd,ge,emb,gap);matched=match(fr,rr,rep);endpoints.extend(endpoint(fr,rr,rep,matched,gap))
  records=[];events=[]
  for v in policy['variants']:
   a,b,c=eval_variant(fr,rr,ge,rep,matched,ann,v,gap);records+=a;events+=b;summary.append(dict(scene=name,gap_frames=gap,variant=v['name'],**c))
  write(tmp/f'actors_gap{gap}.csv',records);write(tmp/f'events_gap{gap}.csv',events)
  if gap==0:write(tmp/'motion.csv',motion)
 dump(tmp/'summary.json',dict(scene=name,frames=len(fr),sha256={x.name:sha(x) for x in tmp.iterdir()}));tmp.rename(p)
 print('DEVELOPMENT',si+1,'/',len(cfg['development']),name,'elapsed',round(time.monotonic()-start,1),flush=True)
write(O/'scene_metrics.csv',summary);write(O/'reacquisition_endpoints.csv',endpoints)
aggregate=[]
for gap in [0,1,2,4,6]:
 for v in policy['variants']:
  a=collections.Counter()
  for r in summary:
   if r['gap_frames']==gap and r['variant']==v['name']:a.update({k:x for k,x in r.items() if k not in ['scene','gap_frames','variant']})
  support=sum(a[k] for k in a if k.startswith('opportunity_projected_'));emit=sum(a[k] for k in a if k.startswith('emitted_projected_'))
  aggregate.append(dict(gap_frames=gap,variant=v['name'],supported_projected=support,supported_emitted=emit,supported_coverage=emit/support if support else None,annotation_absent_opportunities=a['opportunity_annotation_absent'],annotation_absent_emitted=a['emitted_annotation_absent'],out_of_projection_emitted=a['emitted_annotated_outside_projection'],unanchored_hypotheses=a['hypothesis_unanchored'],hypotheses=a['hypothesis'],observed=a['observed']))
write(O/'comparison.csv',aggregate);dump(O/'summary.json',dict(scenes=len(cfg['development']),scope='Development only. Annotation absent is unsupported, not proven nonexistent; separate out-of-projection and unanchored. Reacquisition endpoints report frozen DS-A continuity, not a memory-induced reassociation gain. No test.',comparison=aggregate))
print('DEVELOPMENT COMPLETE',flush=True)
