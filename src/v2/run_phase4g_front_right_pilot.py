"""Exploratory two-camera association and online ID linking on smoke scenes.
Front/right selected from measured reference overlap audit; not a final tracking benchmark.
No holdout, no training. Pairing does not consume annotation data.
"""
from pathlib import Path
import csv,json,collections,hashlib,time
import numpy as np,cv2
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
from scipy.optimize import linear_sum_assignment
from drivescene_tracker import Tracker
from phase4_diagnostic_metrics import assign
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_actor_occupied_measurements as actor
R=Path(__file__).resolve().parents[2];A=Path('/home/michael/DriveScene');D=Path('/home/michael/datasets/nuscenes')
I=R/'results/v2/phase4a_smoke';G=R/'results/v2/phase4_geometry_smoke';F=R/'results/v2/phase4g_feasibility';O=R/'results/v2/phase4g_front_right_pilot'
# Avoid competing GPU allocations with the bounded development cache.
deadline=time.monotonic()+240
while not (R/'results/v2/phase4_development_cache/summary.json').exists():
 if time.monotonic()>deadline:raise TimeoutError('Development cache not completed')
 time.sleep(1)
assert not O.exists();O.mkdir(parents=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
cfg=json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text());model=Path(cfg['model']);assert sha(model)==cfg['sha256']
cal=json.loads((R/'results/v2/phase4cdef_smoke/measurement_uncertainty.json').read_text())
covs=[np.array(x['second_moment']) for x in cal['bins']];edges=[x['lo'] for x in cal['bins']]+[1000]
def cov(z,rot):
 i=int(np.clip(np.searchsorted(edges,z,side='right')-1,0,len(covs)-1));return rot[:2]@covs[i]@rot[:2].T+np.eye(2)*.25
n=NuScenes(version='v1.0-mini',dataroot=str(D),verbose=False);dm,_=base.make_depth_model(A,'cuda');det=YOLO(str(model))
frames=read(I/'frames.csv');fr=collections.defaultdict(list)
for r in read(I/'detections.csv'):fr[r['scene'],r['frame']].append(r)
fm={(r['scene'],r['frame'],r['detection_id']):r for r in read(G/'measurements.csv')}
refs=collections.defaultdict(list)
for r in read(F/'projected_references.csv'):refs[r['scene'],r['frame'],r['camera']].append(r)
def trans(sd):
 ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token'])
 re=Quaternion(po['rotation']).rotation_matrix;rc=Quaternion(ca['rotation']).rotation_matrix
 return ca,po,re@rc,re@np.array(ca['translation'])+np.array(po['translation'])
def to_obs(r,p,z,rot,origin):
 return dict(id=str(r['detection_id']),class_id=int(r['class_id']),confidence=float(r['confidence']),box=[float(r[k]) for k in ['x1','y1','x2','y2']],metric=None if p is None else p[:2]-origin,R=None if p is None else cov(z,rot),p_global=p)
def projected(point,rot,t,K,box):
 p=rot.T@(point-t)
 if p[2]<=.1:return False
 u,v=(K@p)[:2]/p[2];x1,y1,x2,y2=box;w=x2-x1;h=y2-y1
 return bool(x1-.25*w<=u<=x2+.25*w and y1-.25*h<=v<=y2+.25*h)
class Linker:
 """Online cross-view links. Current IDs canonicalize prospectively only; prior outputs not rewritten."""
 def __init__(self):self.parents={};self.members={};self.next=1;self.local={};self.intervals={}
 def key(self,cam,tid,frame):
  k=(cam,tid)
  if k not in self.local:
   g=self.next;self.next+=1;self.local[k]=g;self.parents[g]=g;self.members[g]={k};self.intervals[k]=[frame,frame]
  else:self.intervals[k][1]=frame
  return self.root(self.local[k])
 def root(self,a):
  while self.parents[a]!=a:a=self.parents[a]
  return a
 def link(self,a,b):
  a,b=self.root(a),self.root(b)
  if a==b:return True
  for x in self.members[a]:
   for y in self.members[b]:
    if x[0]==y[0] and max(self.intervals[x][0],self.intervals[y][0])<=min(self.intervals[x][1],self.intervals[y][1]):return False
  lo,hi=sorted([a,b]);self.parents[hi]=lo;self.members[lo]|=self.members[hi]
  return True
# Analytical conflict test: prevent merging simultaneous same-view local IDs.
l=Linker();a=l.key('F',1,0);b=l.key('R',1,0);c=l.key('F',2,0)
assert l.link(a,b) and not l.link(c,b)
# Pair matching. Same per-camera detector and track outputs; only gate changes.
variants=['metric_only','metric_bidirectional_projection'];links={k:Linker() for k in variants}
pairrows=[];candidate=[];side=[];local=[];globalrows=[];frameinfo=[];scene=None;origins={};t0=time.monotonic();grids=O/'side_depth';grids.mkdir()
for fidx,f in enumerate(frames):
 s=f['scene'];idx=int(f['frame']);key=s,f['frame'];sample=n.get('sample',f['sample_token'])
 if s!=scene:
  scene=s;trackers={cam:Tracker('hybrid') for cam in ['CAM_FRONT','CAM_FRONT_RIGHT']};links={k:Linker() for k in variants};ts0=int(f['timestamp_us']);origin=np.array(n.get('ego_pose',n.get('sample_data',sample['data']['CAM_FRONT'])['ego_pose_token'])['translation'][:2])
 packets={};contexts={};images={}
 for cam in trackers:
  sd=n.get('sample_data',sample['data'][cam]);ca,po,rot,t=trans(sd);K=np.array(ca['camera_intrinsic']);contexts[cam]=(rot,t,K)
  im=cv2.imread(str(D/sd['filename']));assert im is not None;images[cam]=im
  frameinfo.append(dict(scene=s,frame=idx,camera=cam,timestamp_us=sd['timestamp'],path=sd['filename'],sha256=sha(D/sd['filename']),calibration=json.dumps(ca),pose=json.dumps(po)))
  obs=[]
  if cam=='CAM_FRONT':
   for r in fr[key]:
    m=fm[key+(r['detection_id'],)];p=np.array([float(m['global_'+a]) for a in 'xyz']) if int(m['valid']) else None
    obs.append(to_obs(r,p,float(m['z']) if p is not None else 0,rot,origin))
  else:
   dep=base.predict_depth(dm,im);np.savez_compressed(grids/(s+'_'+str(idx)+'.npz'),depth=dep.astype(np.float32))
   boxes=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
   for j,(bb,score,cl) in enumerate(zip(boxes.xyxy.cpu().numpy(),boxes.conf.cpu().numpy(),boxes.cls.cpu().numpy())):
    r=dict(detection_id=j,class_id=int(cl),confidence=float(score),**dict(zip(['x1','y1','x2','y2'],map(float,bb))))
    est=actor.robust_object_depth(dep,list(map(float,bb))) if min(bb[2:]-bb[:2])>=12 else None;p=None;z=0
    if est is not None:
     u,v,z,_=est
     if np.isfinite(z) and 1<=z<80:p=rot@np.array([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z])+t
    obs.append(to_obs(r,p,z,rot,origin))
    side.append(dict(scene=s,frame=idx,camera=cam,**r,z=z if p is not None else '',global_x=p[0] if p is not None else '',global_y=p[1] if p is not None else '',global_z=p[2] if p is not None else ''))
  out,states,costs=trackers[cam].step(obs,(sd['timestamp']-ts0)/1e6)
  q=[]
  for tr,j,bb in out:
   d=obs[j];b=np.clip(bb,[0,0,0,0],[sd['width'],sd['height'],sd['width'],sd['height']])
   if b[2]<=b[0] or b[3]<=b[1]:continue
   q.append(dict(id=tr.id,class_id=tr.cls,box=b,detection_id=d['id'],p=d['p_global'],R=d['R'],confidence=d['confidence']))
  # Reference association is evaluation-only and not used by the cross-camera linker.
  gt=[dict(id=r['instance_id'],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']]) for r in refs[key+(cam,)]]
  matched={j:gt[i]['id'] for i,j in assign(gt,q)}
  for j,d in enumerate(q):d['ref']=matched.get(j,'')
  packets[cam]=q
  for d in q:local.append(dict(scene=s,frame=idx,camera=cam,local_id=d['id'],class_id=d['class_id'],detection_id=d['detection_id'],reference_id=d['ref'],confidence=d['confidence'],x1=d['box'][0],y1=d['box'][1],x2=d['box'][2],y2=d['box'][3]))
 Fq=packets['CAM_FRONT'];Rq=packets['CAM_FRONT_RIGHT'];rF,tF,KF=contexts['CAM_FRONT'];rR,tR,KR=contexts['CAM_FRONT_RIGHT']
 for variant in variants:
  linker=links[variant];lf=[linker.key('F',d['id'],idx) for d in Fq];lr=[linker.key('R',d['id'],idx) for d in Rq]
  mat=np.full((len(Fq),len(Rq)),1e6);details={}
  for i,a in enumerate(Fq):
   for j,b in enumerate(Rq):
    if a['class_id']!=b['class_id'] or a['p'] is None or b['p'] is None:continue
    delta=a['p'][:2]-b['p'][:2];S=a['R']+b['R'];d2=float(delta@np.linalg.solve(S,delta));dist=float(np.linalg.norm(delta))
    both=projected(a['p'],rR,tR,KR,b['box']) and projected(b['p'],rF,tF,KF,a['box'])
    ok=d2<=5.991 and dist<=6. and (variant=='metric_only' or both)
    candidate.append(dict(scene=s,frame=idx,variant=variant,front_local_id=a['id'],right_local_id=b['id'],distance_m=dist,mahalanobis2=d2,bidirectional_projection=int(both),allowed=int(ok)))
    if ok:mat[i,j]=d2/5.991;details[i,j]=(dist,d2,both)
  if mat.size:
   ni,nj=mat.shape;cost=np.zeros((ni+nj,ni+nj));cost[:ni,:nj]=np.where(mat<1e5,min(ni,nj)+1-mat,-1e6)
   ii,jj=linear_sum_assignment(cost,maximize=True)
   for i,j in zip(ii,jj):
    if i>=ni or j>=nj or mat[i,j]>=1e5:continue
    a,b=Fq[i],Rq[j];accepted=linker.link(lf[i],lr[j]);dist,d2,both=details[i,j]
    truth='unverified' if not a['ref'] or not b['ref'] else 'same' if a['ref']==b['ref'] else 'different'
    pairrows.append(dict(scene=s,frame=idx,variant=variant,front_local_id=a['id'],right_local_id=b['id'],distance_m=dist,mahalanobis2=d2,bidirectional_projection=int(both),link_accepted=int(accepted),front_reference=a['ref'],right_reference=b['ref'],evaluation=truth))
  for cam,qs,gids in [('CAM_FRONT',Fq,lf),('CAM_FRONT_RIGHT',Rq,lr)]:
   for d,gid in zip(qs,gids):globalrows.append(dict(scene=s,frame=idx,camera=cam,variant=variant,local_id=d['id'],global_id=linker.root(gid),reference_id=d['ref']))
 if (fidx+1)%20==0 or fidx+1==len(frames):print('Cross-camera pilot',fidx+1,'/',len(frames),flush=True)
write(O/'camera_frames.csv',frameinfo);write(O/'right_detections.csv',side);write(O/'local_tracks.csv',local);write(O/'candidate_costs.csv',candidate);write(O/'paired_links.csv',pairrows);write(O/'global_id_observations.csv',globalrows)
# Compare simultaneous shared identity on actual doubly matched actor observations.
counts={}
for v in variants:
 g=collections.defaultdict(dict)
 for r in globalrows:
  if r['variant']==v and r['reference_id']:g[r['scene'],r['frame'],r['reference_id']][r['camera']]=r['global_id']
 opportunities=[x for x in g.values() if len(x)==2];same=sum(len(set(x.values()))==1 for x in opportunities)
 p=[x for x in pairrows if x['variant']==v];c=collections.Counter(x['evaluation'] for x in p if x['link_accepted'])
 counts[v]=dict(pair_proposals=len(p),accepted=sum(x['link_accepted'] for x in p),verifiable_same=c['same'],verifiable_different=c['different'],unverified=c['unverified'],simultaneously_matched_actor_views=len(opportunities),same_global_id=same,shared_id_rate=same/len(opportunities) if opportunities else None)
(O/'summary.json').write_text(json.dumps(dict(frames=len(frames),right_detections=len(side),variants=counts,elapsed_s=time.monotonic()-t0,scope='Exploratory two-view online linking of independent local hybrid trackers. Existing front and new right-camera RGB depth. Pair precision only among matched projected-reference IDs, not all proposed matches; simultaneous shared ID is not a full cross-camera HOTA or handoff score. No claim of full surround tracking. Same covariance proxy from front applied to side, uncalibrated. Prior outputs never rewritten. No holdout.'),indent=2)+'\n')
print('CROSS-CAMERA PILOT',json.dumps(counts),flush=True)
