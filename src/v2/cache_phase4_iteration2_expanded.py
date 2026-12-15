"""Phase4 development cache: frozen detections, depth, semantics, surface context and projected reference.
Only 20 frozen development scenes; never iterate/evaluate reserved holdout scenes.
"""
from pathlib import Path
import csv,json,hashlib,time,collections
import numpy as np,cv2
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
from prepare_phase4_smoke_reference import project,CLASSES
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_semantic_gated_free_space as sem
import evaluate_phase3_actor_occupied_measurements as actor
import evaluate_phase3_expanded_mini as expanded
R=Path(__file__).resolve().parents[2];A=Path('/home/michael/DriveScene')
D=Path('/home/michael/datasets/nuscenes_trainval');O=R/'results/v2/phase4_iteration2_expanded_cache'
assert not O.exists();O.mkdir(parents=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rows,fields=None):
 if fields is None:fields=list(rows[0])
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
cfg=json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text());split=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text())
names=split['new_cache'];assert len(names)==20
model=Path(cfg['model']);dp=A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth'
assert sha(model)==cfg['sha256'] and sha(dp)=='f628a4e5bd5edb033f7ca1c9649b0710015d45c7c4609122b193b058e177de83'
assert sha(sem.DEFAULT_CHECKPOINT)=='6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79'
provenance=dict(split_sha=sha(R/'configs/v2/phase4_iteration2_expanded_split.json'),detector=cfg,depth_sha=sha(dp),seg_sha=sha(sem.DEFAULT_CHECKPOINT),scenes=[x['name'] for x in names],scope='Only frozen extra training and fresh development scene tokens traversed. NuScenes devkit loads trainval metadata indexes; no holdout image, reference extraction, metrics or inference. No model training.')
(O/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
print('Loading nuScenes metadata indexes',flush=True)
n=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
dm,_=base.make_depth_model(A,'cuda');sm,_=sem.load_segformer(sem.DEFAULT_CHECKPOINT,'cuda');yolo=YOLO(str(model));spec=base.make_grid_spec(base.load_config())
total=0;t=time.monotonic();globalrows=collections.defaultdict(list)
for si,s in enumerate(names):
 out=O/s['name'];out.mkdir();grids=out/'grids';grids.mkdir();rows=collections.defaultdict(list);tok=s['first_sample_token'];prev=None;idx=0;geom=[]
 while tok:
  sample=n.get('sample',tok);assert sample['scene_token']==s['token']
  sd=n.get('sample_data',sample['data']['CAM_FRONT']);cal=n.get('calibrated_sensor',sd['calibrated_sensor_token']);pose=n.get('ego_pose',sd['ego_pose_token'])
  dt='' if prev is None else (sd['timestamp']-prev)/1e6;assert dt=='' or 0<dt<1
  image=D/sd['filename'];im=cv2.imread(str(image));assert im is not None and im.shape[:2]==(sd['height'],sd['width'])
  key=dict(scene=s['name'],frame=idx)
  f=dict(**key,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],dt_s=dt,image=sd['filename'],width=sd['width'],height=sd['height'],calibration_token=cal['token'],pose_token=pose['token'])
  rows['frames'].append(f);rows['source_image_hashes'].append(dict(**key,path=str(image),sha256=sha(image)));geom.append(dict(**key,calibration=cal,ego_pose=pose))
  K=np.array(cal['camera_intrinsic']);rot=Quaternion(pose['rotation']).rotation_matrix;trans=np.array(pose['translation'])
  for at in sample['anns']:
   a=n.get('sample_annotation',at);cls=CLASSES.get(a['category_name'])
   if cls is None:continue
   b=n.get_box(at);b.translate(-trans);b.rotate(Quaternion(pose['rotation']).inverse);b.translate(-np.array(cal['translation']));b.rotate(Quaternion(cal['rotation']).inverse)
   xy=project(b.corners(),K,sd['width'],sd['height'])
   if xy is None:continue
   reason='low_visibility' if int(a['visibility_token'])<2 else 'small_box' if min(xy[2:]-xy[:2])<12 else 'eligible'
   rows['references'].append(dict(**key,sample_token=tok,annotation_token=at,instance_id=a['instance_token'],category=a['category_name'],class_id=cls,visibility=a['visibility_token'],status=reason,x1=xy[0],y1=xy[1],x2=xy[2],y2=xy[3],center_cam_x=b.center[0],center_cam_y=b.center[1],center_cam_z=b.center[2],center_global_x=a['translation'][0],center_global_y=a['translation'][1],center_global_z=a['translation'][2]))
  boxes=yolo.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
  ds=[]
  for j,(b,c,cls) in enumerate(zip(boxes.xyxy.cpu().numpy(),boxes.conf.cpu().numpy(),boxes.cls.cpu().numpy())):
   x1,y1,x2,y2=map(float,b);q=dict(**key,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],detection_id=j,class_id=int(cls),confidence=float(c),x1=x1,y1=y1,x2=x2,y2=y2);ds.append(q);rows['detections'].append(q)
  depth=base.predict_depth(dm,im);semantic=sem.predict_semantics(sm,im,'cuda');surf,_=expanded.surface(ds,depth,semantic,K,cal,spec)
  np.savez_compressed(grids/(str(idx)+'.npz'),depth=depth.astype(np.float32),semantic=semantic.astype(np.uint8),occupied_surface=surf)
  for r in ds:
   b=[r[k] for k in ['x1','y1','x2','y2']];x1,y1,x2,y2=b;xa,xb=np.clip([int(x1),int(np.ceil(x2))],0,depth.shape[1]);ya,yb=np.clip([int(y1),int(np.ceil(y2))],0,depth.shape[0])
   patch=semantic[ya:yb,xa:xb];road=float(np.mean(patch!=0)) if patch.size else 0
   q=dict(**key,detection_id=r['detection_id'],valid=0,u='',v='',z='',ego_x='',ego_y='',ego_z='',global_x='',global_y='',global_z='',road_fraction=road,surface_neighbor=0)
   est=actor.robust_object_depth(depth,b) if min(x2-x1,y2-y1)>=12 else None
   if est is not None:
    u,v,z,_=est;p=actor.camera_measurement_to_ego(u,v,z,K,cal);pg=rot@p+trans;rr,cc,ok=spec.ego_xy_to_grid(p[0],p[1]);support=0
    if ok:
     rr,cc=int(rr),int(cc);support=int(surf[max(0,rr-2):rr+3,max(0,cc-2):cc+3].sum())
    if np.isfinite(pg).all() and 1<=z<80:q.update(valid=1,u=u,v=v,z=z,ego_x=p[0],ego_y=p[1],ego_z=p[2],global_x=pg[0],global_y=pg[1],global_z=pg[2],surface_neighbor=support)
   rows['measurements'].append(q)
  prev=sd['timestamp'];tok=sample['next'];idx+=1;total+=1
 assert idx==s['nbr_samples'];assert len(rows['detections'])==len(rows['measurements'])
 for name,rr in rows.items():
  if rr:write(out/(name+'.csv'),rr);globalrows[name].extend(rr)
 (out/'frame_geometry.json').write_text(json.dumps(geom,indent=2)+'\n');globalrows['geometry'].extend(geom)
 print('Completed development scene',si+1,'/20',s['name'],idx,'frames; total',total,'elapsed',round(time.monotonic()-t,1),flush=True)
for name,rows in globalrows.items():
 if name=='geometry':(O/'frame_geometry.json').write_text(json.dumps(rows,indent=2)+'\n')
 else:write(O/(name+'.csv'),rows)
assert total==sum(s['nbr_samples'] for s in names)
(O/'summary.json').write_text(json.dumps(dict(frames=total,scenes=len(names),detections=len(globalrows['detections']),reference_rows=len(globalrows['references']),valid_measurements=sum(r['valid'] for r in globalrows['measurements']),elapsed_s=time.monotonic()-t),indent=2)+'\n')
print('DEVELOPMENT CACHE COMPLETE',total,flush=True)
