"""Phase 4A front-camera projected-reference extraction; never opens holdout."""
import csv,json,hashlib,math
from pathlib import Path
from collections import Counter
import numpy as np
import cv2
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
R=Path(__file__).resolve().parents[2]
OUT=R/'results/v2/phase4a_smoke'
D=Path('/home/michael/datasets/nuscenes')
CLASSES={'vehicle.car':2,'vehicle.truck':7,'vehicle.bus.bendy':5,'vehicle.bus.rigid':5,'vehicle.motorcycle':3,'vehicle.bicycle':1,'human.pedestrian.adult':0,'human.pedestrian.child':0,'human.pedestrian.construction_worker':0,'human.pedestrian.police_officer':0}
def csvwrite(p,rows):
 assert rows
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def project(corners,K,w,h,near=.1):
 # Convex cuboid clipped to near plane. All crossing chords lie inside cuboid;
 # includes every edge-plane intersection, and interior chords do not enlarge hull.
 p=np.asarray(corners).T
 pts=[v for v in p if v[2]>=near]
 for i in range(len(p)):
  for j in range(i+1,len(p)):
   a,b=p[i],p[j]
   if (a[2]<near)!=(b[2]<near):
    pts.append(a+(b-a)*(near-a[2])/(b[2]-a[2]))
 if len(pts)<3:return None
 v=(K@np.asarray(pts).T).T
 uv=v[:,:2]/v[:,2:3]
 hull=cv2.convexHull(uv.astype(np.float32))
 area,poly=cv2.intersectConvexConvex(hull,np.array([[0,0],[w,0],[w,h],[0,h]],np.float32))
 if poly is None or area<=0:return None
 p=poly.reshape(-1,2)
 return np.array([max(0,p[:,0].min()),max(0,p[:,1].min()),min(w,p[:,0].max()),min(h,p[:,1].max())],float)
def main():
 OUT.mkdir(parents=True,exist_ok=False)
 n=NuScenes(version='v1.0-mini',dataroot=str(D),verbose=False)
 cfg=json.loads((R/'configs/v2/phase4_split.json').read_text())
 frames=[];refs=[];counts=Counter();seq=[]
 for scene in cfg['smoke_mini']:
  tok=scene['first_sample_token'];prev=None;last=None;idx=0
  while tok:
   s=n.get('sample',tok);assert s['scene_token']==scene['token']
   assert s['prev']==(last or '')
   sd=n.get('sample_data',s['data']['CAM_FRONT']);cal=n.get('calibrated_sensor',sd['calibrated_sensor_token']);pose=n.get('ego_pose',sd['ego_pose_token'])
   dt=None if prev is None else (sd['timestamp']-prev)/1e6
   assert dt is None or 0<dt<1
   im=cv2.imread(str(D/sd['filename']));assert im is not None and im.shape[:2]==(sd['height'],sd['width'])
   frames.append(dict(scene=scene['name'],frame=idx,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],dt_s='' if dt is None else dt,image=sd['filename'],width=sd['width'],height=sd['height'],calibration_token=cal['token'],pose_token=pose['token']))
   seq.append(dict(scene=scene['name'],frame=idx,calibration=cal,ego_pose=pose))
   K=np.array(cal['camera_intrinsic'])
   seen=set()
   for ann in s['anns']:
    a=n.get('sample_annotation',ann);assert a['instance_token'] not in seen;seen.add(a['instance_token'])
    if a['prev']:assert n.get('sample_annotation',a['prev'])['instance_token']==a['instance_token']
    if a['next']:assert n.get('sample_annotation',a['next'])['instance_token']==a['instance_token']
    cls=CLASSES.get(a['category_name'])
    counts['annotations_total']+=1
    if cls is None:counts['unsupported_class']+=1;continue
    b=n.get_box(ann);b.translate(-np.array(pose['translation']));b.rotate(Quaternion(pose['rotation']).inverse);b.translate(-np.array(cal['translation']));b.rotate(Quaternion(cal['rotation']).inverse)
    xy=project(b.corners(),K,sd['width'],sd['height'])
    if xy is None:counts['out_of_view']+=1;continue
    reason='eligible'
    if int(a['visibility_token'])<2:reason='low_visibility'
    elif min(xy[2]-xy[0],xy[3]-xy[1])<12:reason='small_box'
    counts[reason]+=1
    refs.append(dict(scene=scene['name'],frame=idx,sample_token=tok,annotation_token=ann,instance_id=a['instance_token'],category=a['category_name'],class_id=cls,visibility=a['visibility_token'],status=reason,x1=xy[0],y1=xy[1],x2=xy[2],y2=xy[3],center_cam_x=b.center[0],center_cam_y=b.center[1],center_cam_z=b.center[2],center_global_x=a['translation'][0],center_global_y=a['translation'][1],center_global_z=a['translation'][2]))
   prev=sd['timestamp'];last=tok;tok=s['next'];idx+=1
  assert idx==scene['nbr_samples'] and last==scene['last_sample_token']
  print('Decoded reference frames',scene['name'],idx,flush=True)
 csvwrite(OUT/'frames.csv',frames);csvwrite(OUT/'references.csv',refs)
 (OUT/'frame_geometry.json').write_text(json.dumps(seq,indent=2)+'\n')
 result=dict(frames=len(frames),scene_count=len(cfg['smoke_mini']),counts=dict(counts),eligible_unique_instances=len({(r['scene'],r['instance_id']) for r in refs if r['status']=='eligible'}),class_counts=dict(Counter(r['category'] for r in refs if r['status']=='eligible')),dt_min=min(float(x['dt_s']) for x in frames if x['dt_s']!=''),dt_max=max(float(x['dt_s']) for x in frames if x['dt_s']!=''),scope='Projected sample-time 3D cuboid bounds in camera-time pose; not tight visible 2D annotations. Visibility token is annotation-level, not camera-specific. Unsupported classes omitted; low visibility and small projected boxes ignored. No holdout opened.')
 (OUT/'reference_summary.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
