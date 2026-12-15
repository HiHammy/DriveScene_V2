"""Frozen Phase 4 geometry and context cache. No holdout reads or model updates."""
import csv,json,hashlib,collections,time
from pathlib import Path
import numpy as np,cv2
from pyquaternion import Quaternion
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_actor_occupied_measurements as actor
import evaluate_phase3_expanded_mini as expanded
R=Path(__file__).resolve().parents[2];A=Path('/home/michael/DriveScene');I=R/'results/v2/phase4a_smoke';O=R/'results/v2/phase4_geometry_smoke'
assert not O.exists();O.mkdir(parents=True)
def read(n):
 with (I/n).open() as f:return list(csv.DictReader(f))
def write(n,rows):
 with (O/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
depthpath=A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth'
assert sha(depthpath)=='f628a4e5bd5edb033f7ca1c9649b0710015d45c7c4609122b193b058e177de83'
assert sha(sem.DEFAULT_CHECKPOINT)=='6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79'
frames=read('frames.csv');dets=collections.defaultdict(list)
for r in read('detections.csv'):dets[r['scene'],r['frame']].append(r)
geo={(x['scene'],str(x['frame'])):x for x in json.loads((I/'frame_geometry.json').read_text())}
spec=base.make_grid_spec(base.load_config())
dm,_=base.make_depth_model(A,'cuda');sm,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,'cuda')
rows=[];t=time.monotonic();grids=O/'grids';grids.mkdir()
for i,f in enumerate(frames):
 key=f['scene'],f['frame'];g=geo[key];cal=g['calibration'];pose=g['ego_pose'];K=np.array(cal['camera_intrinsic']);rot=Quaternion(pose['rotation']).rotation_matrix;trans=np.array(pose['translation'])
 im=cv2.imread(str(Path('/home/michael/datasets/nuscenes')/f['image']));assert im is not None
 depth=base.predict_depth(dm,im);semantic=sem.predict_semantics(sm,im,'cuda')
 boxes=[{k:float(r[k]) for k in ['x1','y1','x2','y2']} for r in dets[key]]
 surf,_=expanded.surface(boxes,depth,semantic,K,cal,spec)
 np.savez_compressed(grids/(f['scene']+'_'+f['frame']+'.npz'),depth=depth.astype(np.float32),semantic=semantic.astype(np.uint8),occupied_surface=surf)
 for r in dets[key]:
  b=[float(r[k]) for k in ['x1','y1','x2','y2']];x1,y1,x2,y2=b
  xa,xb=np.clip([int(x1),int(np.ceil(x2))],0,depth.shape[1]);ya,yb=np.clip([int(y1),int(np.ceil(y2))],0,depth.shape[0])
  patch=semantic[ya:yb,xa:xb];road=float(np.mean(patch!=0)) if patch.size else 0.
  q=dict(scene=key[0],frame=key[1],detection_id=r['detection_id'],valid=0,u='',v='',z='',ego_x='',ego_y='',ego_z='',global_x='',global_y='',global_z='',road_fraction=road,surface_neighbor=0)
  est=actor.robust_object_depth(depth,b) if min(x2-x1,y2-y1)>=12 else None
  if est is not None:
   u,v,z,_=est;p=actor.camera_measurement_to_ego(u,v,z,K,cal);pg=rot@p+trans
   rr,cc,ok=spec.ego_xy_to_grid(p[0],p[1]);support=0
   if ok:
    rr,cc=int(rr),int(cc);support=int(surf[max(0,rr-2):rr+3,max(0,cc-2):cc+3].sum())
   if np.isfinite(pg).all() and 1<=z<80:q.update(valid=1,u=u,v=v,z=z,ego_x=p[0],ego_y=p[1],ego_z=p[2],global_x=pg[0],global_y=pg[1],global_z=pg[2],surface_neighbor=support)
  rows.append(q)
 if (i+1)%20==0 or i+1==len(frames):print('Geometry smoke',i+1,'/',len(frames),'elapsed',round(time.monotonic()-t,2),flush=True)
write('measurements.csv',rows)
assert len(rows)==sum(map(len,dets.values()))
j=dict(frames=len(frames),rows=len(rows),valid=sum(x['valid'] for x in rows),elapsed_s=time.monotonic()-t,depth_sha=sha(depthpath),seg_sha=sha(sem.DEFAULT_CHECKPOINT),input_sha={n:sha(I/n) for n in ['frames.csv','detections.csv','frame_geometry.json']},scope='CAM_FRONT smoke only. RGB inference, no reference used for measurements. Surface context is frozen Phase3 non-road depth-sampled occupied evidence, no FREE or full footprint claim. Raw depth, semantic and surface grids retained per frame.')
(O/'summary.json').write_text(json.dumps(j,indent=2)+'\n');print(json.dumps(j),flush=True)
