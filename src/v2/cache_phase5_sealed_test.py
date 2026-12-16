"""Compact resumable front-camera cache. Independent test only, after frozen model selection.
Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings.
"""
from pathlib import Path
import argparse,csv,json,hashlib,time,collections,os,shutil
import cv2,numpy as np,torch
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
from torchvision.models import resnet18,ResNet18_Weights
from prepare_phase4_smoke_reference import project,CLASSES
import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_actor_occupied_measurements as actor
R=Path(__file__).resolve().parents[2];C=R/'configs/v2';V=R/'results/v2';A=Path('/home/michael/DriveScene');D=Path('/home/michael/datasets/nuscenes_trainval')
p=argparse.ArgumentParser();p.add_argument('--cohort',choices=['test'],required=True);args=p.parse_args()
O=V/'phase5_test_cache';O.mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rows,fields):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
split=json.loads((C/'phase4p_frozen_split.json').read_text());cfg=json.loads((C/'phase4_detector_smoke.json').read_text())
assert sha(C/'phase4_detector_smoke.json')==split['detector_config_sha'] and sha(Path(cfg['model']))==cfg['sha256']
assert sha(A/'models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth')==split['depth_sha']
assert sha(Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'))==split['appearance_sha']
assert sha(D/'v1.0-trainval/scene.json')==split['scene_metadata_sha']
p5=json.loads((C/'phase5_frozen_split.json').read_text());names=p5['test'];split['camera_channels']=['CAM_FRONT'];selection=json.loads((C/'phase5_frozen_test_selection.json').read_text());assert args.cohort=='test' and selection['split_sha']==sha(C/'phase5_frozen_split.json') and selection['protocol_sha']==sha(C/'phase5_learned_protocol.json');assert [x['name'] for x in names]==selection['test_scenes'];assert selection['source_sha']['src/v2/cache_phase5_sealed_test.py']==sha(Path(__file__))
frozen=dict(split_sha=sha(C/'phase5_frozen_split.json'),source_sha=sha(Path(__file__)),detector_sha=cfg['sha256'],depth_sha=split['depth_sha'],appearance_sha=split['appearance_sha'],storage='float32 embeddings and per-detection metric points; no dense arrays, no image duplication')
if (O/'provenance.json').exists():assert json.loads((O/'provenance.json').read_text())==frozen
else:dump(O/'provenance.json',frozen)
cv2.setNumThreads(1);torch.set_num_threads(1)
print('Loading frozen models and nuScenes metadata',flush=True)
n=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False);dm,_=base.make_depth_model(A,'cuda');det=YOLO(cfg['model']);net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.cuda().eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
torch.cuda.reset_peak_memory_stats();t0=time.monotonic();summaries=[]
for si,s in enumerate(names):
 out=O/s['name'];tmp=O/(s['name']+'.partial')
 if out.exists():
  q=json.loads((out/'summary.json').read_text())
  assert q['keyframes']==s['nbr_samples'] and q['split_sha']==frozen['split_sha']
  for file,h in q['sha256'].items():assert sha(out/file)==h
  summaries.append(q);print('Verified existing shard',s['name'],flush=True);continue
 assert not tmp.exists(),f'Partial shard requires inspection: {tmp}'
 tmp.mkdir();F=[];G=[];B=[];E=[];geom=[];tok=s['first_sample_token'];idx=0;started=time.monotonic()
 while tok:
  sample=n.get('sample',tok);assert sample['scene_token']==s['token']
  for c in split['camera_channels']:
   sd=n.get('sample_data',sample['data'][c]);ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token']);K=np.array(ca['camera_intrinsic'])
   re=Quaternion(po['rotation']).rotation_matrix;rc=Quaternion(ca['rotation']).rotation_matrix;rot=re@rc;trans=re@np.array(ca['translation'])+np.array(po['translation'])
   p=D/sd['filename'];im=cv2.imread(str(p));assert im is not None and im.shape[:2]==(sd['height'],sd['width'])
   key=dict(scene=s['name'],frame=idx,camera=c);F.append(dict(**key,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],image=sd['filename'],width=sd['width'],height=sd['height'],sha256=sha(p)));geom.append(dict(**key,calibration=ca,ego_pose=po))
   for at in sample['anns']:
    a=n.get('sample_annotation',at);cl=CLASSES.get(a['category_name'])
    if cl is None:continue
    b=n.get_box(at);b.translate(-np.array(po['translation']));b.rotate(Quaternion(po['rotation']).inverse);b.translate(-np.array(ca['translation']));b.rotate(Quaternion(ca['rotation']).inverse)
    xy=project(b.corners(),K,sd['width'],sd['height'])
    if xy is None:continue
    status='low_visibility' if int(a['visibility_token'])<2 else 'small_box' if min(xy[2:]-xy[:2])<12 else 'eligible'
    G.append(dict(**key,annotation_token=at,instance_id=a['instance_token'],class_id=cl,status=status,visibility=a['visibility_token'],**dict(zip(['x1','y1','x2','y2'],map(float,xy))),**dict(zip(['center_global_x','center_global_y','center_global_z'],a['translation']))))
   b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
   bb=b.xyxy.cpu().numpy();conf=b.conf.cpu().numpy();cl=b.cls.cpu().numpy();dep=base.predict_depth(dm,im);crops=[]
   for j,(box,score,k) in enumerate(zip(bb,conf,cl)):
    r=dict(**key,detection_id=j,class_id=int(k),confidence=float(score),**dict(zip(['x1','y1','x2','y2'],map(float,box))),embedding_index=len(E)+j,valid=0,u='',v='',z='',global_x='',global_y='',global_z='')
    est=actor.robust_object_depth(dep,list(map(float,box))) if min(box[2:]-box[:2])>=12 else None
    if est is not None:
     u,v,z,_=est
     if np.isfinite(z) and 1<=z<80:
      pg=rot@np.array([(u-K[0,2])*z/K[0,0],(v-K[1,2])*z/K[1,1],z])+trans
      if np.isfinite(pg).all():r.update(valid=1,u=float(u),v=float(v),z=float(z),**dict(zip(['global_x','global_y','global_z'],map(float,pg))))
    B.append(r)
    x1,y1,x2,y2=np.asarray(box).astype(int);x1=max(0,x1);y1=max(0,y1);x2=min(im.shape[1],max(x1+1,x2));y2=min(im.shape[0],max(y1+1,y2));crop=im[y1:y2,x1:x2];assert crop.size
    crops.append(cv2.resize(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB),(128,128)))
   if crops:
    with torch.inference_mode():
     x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255;vec=torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32)
    E.extend(vec)
   del dep
  idx+=1;tok=sample['next']
  if idx%10==0:print('Cache',s['name'],idx,'/',s['nbr_samples'],'keyframes',flush=True)
 assert idx==s['nbr_samples'] and len(F)==idx and len(B)==len(E)
 for name,rr,fields in [('frames',F,['scene','frame','camera','sample_token','camera_token','timestamp_us','image','width','height','sha256']),('references',G,['scene','frame','camera','annotation_token','instance_id','class_id','status','visibility','x1','y1','x2','y2','center_global_x','center_global_y','center_global_z']),('detections',B,['scene','frame','camera','detection_id','class_id','confidence','x1','y1','x2','y2','embedding_index','valid','u','v','z','global_x','global_y','global_z'])]:write(tmp/(name+'.csv'),rr,fields)
 arr=np.asarray(E,np.float32).reshape(-1,512);assert np.isfinite(arr).all();np.save(tmp/'appearance_embeddings.npy',arr);dump(tmp/'frame_geometry.json',geom)
 hashes={p.name:sha(p) for p in tmp.iterdir() if p.is_file()}
 q=dict(scene=s['name'],keyframes=idx,camera_frames=len(F),detections=len(B),reference_rows=len(G),valid_metric=sum(r['valid'] for r in B),bytes=sum(p.stat().st_size for p in tmp.iterdir()),elapsed_s=time.monotonic()-started,split_sha=frozen['split_sha'],sha256=hashes)
 dump(tmp/'summary.json',q);tmp.rename(out);summaries.append(q)
 print('SHARD VERIFIED',si+1,'/',len(names),json.dumps({k:v for k,v in q.items() if k!='sha256'}),flush=True)
total={k:sum(q[k] for q in summaries) for k in ['keyframes','camera_frames','detections','reference_rows','valid_metric','bytes','elapsed_s']};total.update(cohort=args.cohort,scenes=len(summaries),peak_torch_allocated_bytes=torch.cuda.max_memory_allocated(),wall_s=time.monotonic()-t0)
dump(O/(args.cohort+'_summary.json'),total);print('CACHE COMPLETE',json.dumps(total),flush=True)
