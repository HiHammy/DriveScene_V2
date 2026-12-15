"""Frozen final cohort: RGB detector and appearance embeddings only (no depth needed)."""
from pathlib import Path
import csv,json,hashlib,collections,time
import cv2,numpy as np,torch
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
from torchvision.models import resnet18,ResNet18_Weights
from prepare_phase4_smoke_reference import project,CLASSES
R=Path(__file__).resolve().parents[2];D=Path('/home/michael/datasets/nuscenes_trainval');O=R/'results/v2/phase4_iteration3_final_holdout_cache'
assert not O.exists();O.mkdir()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
C=R/'configs/v2';selection=json.loads((C/'phase4_iteration3_final_selection.json').read_text());cfg=json.loads((C/'phase4_detector_smoke.json').read_text());assert sha(C/'phase4_detector_smoke.json')==selection['detector_config_sha']
assert sha(Path(cfg['model']))==cfg['sha256']
assert sha(R/'results/v2/phase4_gmc_confirmation/summary.json')==selection['selection_sha']
names=selection['holdout'];assert len(names)==20
assert torch.cuda.is_available()
weights=Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth');assert sha(weights)==selection['appearance_weight_sha']
det=YOLO(cfg['model']);net=resnet18(weights=ResNet18_Weights.IMAGENET1K_V1);net.fc=torch.nn.Identity();net.cuda().eval()
mean=torch.tensor([.485,.456,.406],device='cuda')[None,:,None,None];std=torch.tensor([.229,.224,.225],device='cuda')[None,:,None,None]
n=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False)
F=[];G=[];B=[];L=[];E=[];geom=[];t0=time.monotonic()
for si,s in enumerate(names):
 tok=s['first_sample_token'];idx=0;prev=None
 while tok:
  sample=n.get('sample',tok);assert sample['scene_token']==s['token'];sd=n.get('sample_data',sample['data']['CAM_FRONT']);ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token']);K=np.array(ca['camera_intrinsic'])
  dt=None if prev is None else (sd['timestamp']-prev)/1e6;assert dt is None or 0<dt<1
  p=D/sd['filename'];im=cv2.imread(str(p));assert im is not None and im.shape[:2]==(sd['height'],sd['width'])
  key=dict(scene=s['name'],frame=idx);F.append(dict(**key,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],dt_s=dt,image=sd['filename'],width=sd['width'],height=sd['height'],sha256=sha(p)))
  geom.append(dict(**key,calibration=ca,ego_pose=po))
  for at in sample['anns']:
   a=n.get('sample_annotation',at);cl=CLASSES.get(a['category_name'])
   if cl is None:continue
   b=n.get_box(at);b.translate(-np.array(po['translation']));b.rotate(Quaternion(po['rotation']).inverse);b.translate(-np.array(ca['translation']));b.rotate(Quaternion(ca['rotation']).inverse)
   xy=project(b.corners(),K,sd['width'],sd['height'])
   if xy is None:continue
   status='low_visibility' if int(a['visibility_token'])<2 else 'small_box' if min(xy[2:]-xy[:2])<12 else 'eligible'
   G.append(dict(**key,sample_token=tok,annotation_token=at,instance_id=a['instance_token'],class_id=cl,category=a['category_name'],visibility=a['visibility_token'],status=status,**dict(zip(['x1','y1','x2','y2'],xy))))
  b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
  bb=b.xyxy.cpu().numpy();conf=b.conf.cpu().numpy();cl=b.cls.cpu().numpy();crops=[]
  for j,(box,c,k) in enumerate(zip(bb,conf,cl)):
   r=dict(**key,sample_token=tok,detection_id=j,class_id=int(k),confidence=float(c),**dict(zip(['x1','y1','x2','y2'],map(float,box))));B.append(r)
   x1,y1,x2,y2=np.asarray(box).astype(int);x1=max(0,x1);y1=max(0,y1);x2=min(im.shape[1],max(x1+1,x2));y2=min(im.shape[0],max(y1+1,y2));crop=im[y1:y2,x1:x2];assert crop.size
   crops.append(cv2.resize(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB),(128,128)))
  if crops:
   with torch.inference_mode():
    x=torch.from_numpy(np.stack(crops)).permute(0,3,1,2).cuda().float()/255;vec=torch.nn.functional.normalize(net((x-mean)/std),dim=1).cpu().numpy().astype(np.float32)
   for j,e in enumerate(vec):L.append(dict(**key,detection_id=j,embedding_index=len(E)));E.append(e)
  prev=sd['timestamp'];tok=sample['next'];idx+=1
 assert idx==s['nbr_samples'];print('Final holdout cache',si+1,'/20',s['name'],'frames',len(F),'elapsed',round(time.monotonic()-t0,1),flush=True)
assert len(F)==803 and len(B)==len(L)==len(E)
for name,r in [('frames',F),('references',G),('detections',B),('detection_labels',L)]:write(O/(name+'.csv'),r)
np.save(O/'appearance_embeddings.npy',np.stack(E));(O/'frame_geometry.json').write_text(json.dumps(geom,indent=2)+'\n')
(O/'summary.json').write_text(json.dumps(dict(frames=len(F),scenes=20,detections=len(B),reference_rows=len(G),embedding_dim=512,elapsed_s=time.monotonic()-t0,selection_sha=sha(C/'phase4_iteration3_final_selection.json'),scope='Frozen one-time final holdout detector and appearance cache. No geometry inference needed, no training. References never supplied to trackers.'),indent=2)+'\n')
print('FINAL CACHE COMPLETE',len(F),len(B),flush=True)
