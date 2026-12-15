"""Phase4G feasibility: actual six-camera projected reference and timestamps on smoke scenes.
No model inference; quantify overlap and handoff opportunities without using reference for tracking.
"""
from pathlib import Path
import json,csv,collections,time
import numpy as np,cv2
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
from prepare_phase4_smoke_reference import project,CLASSES
R=Path(__file__).resolve().parents[2];D=Path('/home/michael/datasets/nuscenes');O=R/'results/v2/phase4g_feasibility'
assert not O.exists();O.mkdir(parents=True)
n=NuScenes(version='v1.0-mini',dataroot=str(D),verbose=False)
split=json.loads((R/'configs/v2/phase4_split.json').read_text())
cams=['CAM_FRONT','CAM_FRONT_LEFT','CAM_FRONT_RIGHT','CAM_BACK_LEFT','CAM_BACK_RIGHT','CAM_BACK']
rows=[];frames=[];by=collections.defaultdict(set);times=collections.defaultdict(dict);seen=collections.defaultdict(set)
for scene in split['smoke_mini']:
 tok=scene['first_sample_token'];idx=0
 while tok:
  s=n.get('sample',tok)
  for cam in cams:
   sd=n.get('sample_data',s['data'][cam]);cal=n.get('calibrated_sensor',sd['calibrated_sensor_token']);pose=n.get('ego_pose',sd['ego_pose_token']);K=np.array(cal['camera_intrinsic'])
   assert (D/sd['filename']).exists()
   times[scene['name'],idx][cam]=sd['timestamp'];frames.append(dict(scene=scene['name'],frame=idx,camera=cam,timestamp_us=sd['timestamp'],path=sd['filename'],calibration_token=cal['token'],pose_token=pose['token']))
   for at in s['anns']:
    a=n.get('sample_annotation',at);cls=CLASSES.get(a['category_name'])
    if cls is None or int(a['visibility_token'])<2:continue
    b=n.get_box(at);b.translate(-np.array(pose['translation']));b.rotate(Quaternion(pose['rotation']).inverse);b.translate(-np.array(cal['translation']));b.rotate(Quaternion(cal['rotation']).inverse)
    xy=project(b.corners(),K,sd['width'],sd['height'])
    if xy is None or min(xy[2:]-xy[:2])<12:continue
    key=scene['name'],idx,a['instance_token'];by[key].add(cam);seen[key[0],key[2]].add(cam)
    rows.append(dict(scene=scene['name'],frame=idx,camera=cam,sample_token=tok,instance_id=a['instance_token'],class_id=cls,x1=xy[0],y1=xy[1],x2=xy[2],y2=xy[3],center_cam_z=b.center[2]))
  tok=s['next'];idx+=1
 print('Surround reference',scene['name'],idx,'frames',flush=True)
def write(p,rr):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]),lineterminator='\n');w.writeheader();w.writerows(rr)
write(O/'camera_frames.csv',frames);write(O/'projected_references.csv',rows)
import itertools
pairs=[]
for a,b in itertools.combinations(cams,2):
 overlap=sum(a in c and b in c for c in by.values());pa=sum(a in c for c in by.values());pb=sum(b in c for c in by.values())
 dt=[abs(x[a]-x[b])/1e6 for x in times.values()]
 pairs.append(dict(camera_a=a,camera_b=b,overlapping_actor_observations=overlap,a_observations=pa,b_observations=pb,median_timestamp_delta_s=float(np.median(dt)),max_timestamp_delta_s=max(dt)))
write(O/'camera_pair_overlap.csv',pairs)
handoffs=[]
for (s,i,instance),c in by.items():
 if (s,i+1,instance) not in by:continue
 nxt=by[s,i+1,instance]
 if c.isdisjoint(nxt):
  handoffs.append(dict(scene=s,frame=i,instance_id=instance,from_cameras=';'.join(sorted(c)),to_cameras=';'.join(sorted(nxt))))
if handoffs:write(O/'disjoint_view_transitions.csv',handoffs)
else:(O/'disjoint_view_transitions.csv').write_text('scene,frame,instance_id,from_cameras,to_cameras\n')
result=dict(keyframes=len(times),camera_frames=len(frames),projected_observations=len(rows),unique_actor_frame_observations=len(by),simultaneous_multiview=sum(len(x)>1 for x in by.values()),unique_instances_seen_multiple_cameras=sum(len(x)>1 for x in seen.values()),disjoint_consecutive_view_transitions=len(handoffs),scope='Oracle geometric feasibility, not camera-specific visibility annotations or measured cross-camera tracker. File existence verified, not all six image streams decoded. No holdout.')
(O/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result),flush=True)
for p in pairs:
 if p['camera_a']=='CAM_FRONT':print(p,flush=True)
