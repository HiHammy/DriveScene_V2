"""4M cadence comparison on previously used mini; shared keyframe detections and references."""
from pathlib import Path
import csv,json,collections,time,hashlib
import numpy as np,cv2
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion
from prepare_phase4_smoke_reference import project,CLASSES
from ultralytics import YOLO
from drivescene_tracker import Tracker
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4a_smoke';O=R/'results/v2/phase4_iteration2/cadence_all_mini';D=Path('/home/michael/datasets/nuscenes')
assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
n=NuScenes(version='v1.0-mini',dataroot=str(D),verbose=False)
cfg=json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text());p=Path(cfg['model']);assert hashlib.sha256(p.read_bytes()).hexdigest()==cfg['sha256'];det=YOLO(str(p))
oldframes={(f['scene'],f['camera_token']):f for f in read(I/'frames.csv')}
dets=group(read(I/'detections.csv'));refs=collections.defaultdict(list);scenes=collections.defaultdict(list);frames=[];refrows=[]
for scene in n.scene:
 tok=scene['first_sample_token'];idx=0
 while tok:
  sample=n.get('sample',tok);sd=n.get('sample_data',sample['data']['CAM_FRONT']);ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token']);K=np.array(ca['camera_intrinsic'])
  f=dict(scene=scene['name'],frame=str(idx),sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],image=sd['filename'],width=sd['width'],height=sd['height'])
  frames.append(f);scenes[scene['name']].append(f)
  for at in sample['anns']:
   a=n.get('sample_annotation',at);cls=CLASSES.get(a['category_name'])
   if cls is None:continue
   b=n.get_box(at);b.translate(-np.array(po['translation']));b.rotate(Quaternion(po['rotation']).inverse);b.translate(-np.array(ca['translation']));b.rotate(Quaternion(ca['rotation']).inverse)
   xy=project(b.corners(),K,sd['width'],sd['height'])
   if xy is None:continue
   status='low_visibility' if int(a['visibility_token'])<2 else 'small_box' if min(xy[2:]-xy[:2])<12 else 'eligible'
   r=dict(scene=scene['name'],frame=str(idx),instance_id=a['instance_token'],class_id=cls,status=status,**dict(zip(['x1','y1','x2','y2'],xy)))
   refs[scene['name'],str(idx)].append(r);refrows.append(r)
  tok=sample['next'];idx+=1
 assert idx==scene['nbr_samples']
assert len(frames)==404 and len(scenes)==10
# Verify existing smoke reference labels are exactly recovered under same geometry.
oldref=read(I/'references.csv')
newref={(r['scene'],r['frame'],r['instance_id']):r for r in refrows}
for r in oldref:
 q=newref[r['scene'],r['frame'],r['instance_id']]
 assert q['status']==r['status'] and np.allclose([q[k] for k in ['x1','y1','x2','y2']],[float(r[k]) for k in ['x1','y1','x2','y2']])
write(O/'keyframe_references.csv',refrows)
metric=HOTA({'PRINT_CONFIG':False})
def assess(seq):
 d,ev=evaluate(seq);ignored={(x['scene'],x['frame'],x['track_id']) for x in ev if x.get('ignored',0)}
 a=[(g,[x for x in p if (s,f,x['id']) not in ignored]) for s,f,g,p,ig in seq]
 gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in p))}
 data=dict(num_timesteps=len(a),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in a),num_tracker_dets=sum(len(p) for g,p in a),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in a],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in a],similarity_scores=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g],float).reshape(len(g),len(p)) for g,p in a])
 h=metric.eval_sequence(data);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});return d,ev,h
allpack={};frows=[];drows=[]
for s,fs in scenes.items():
 key={f['camera_token']:f for f in fs};token=fs[0]['camera_token'];last=fs[-1]['camera_token'];pack=[];i=0
 while token:
  sd=n.get('sample_data',token);assert sd['filename'].startswith(('samples/CAM_FRONT/','sweeps/CAM_FRONT/'))
  f=key.get(token);r=dict(scene=s,stream_frame=i,camera_token=token,timestamp_us=sd['timestamp'],keyframe='' if f is None else f['frame'],path=sd['filename'],width=sd['width'],height=sd['height'],sha256=hashlib.sha256((D/sd['filename']).read_bytes()).hexdigest())
  frows.append(r)
  if f is None or (s,token) not in oldframes:
   im=cv2.imread(str(D/sd['filename']));assert im is not None
   b=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes
   obs=[dict(id=str(j),class_id=int(c),confidence=float(q),box=list(map(float,bb)),metric=None,R=None) for j,(bb,q,c) in enumerate(zip(b.xyxy.cpu().numpy(),b.conf.cpu().numpy(),b.cls.cpu().numpy()))]
  else:obs=[dict(obj(x,'detection_id'),confidence=float(x['confidence']),metric=None,R=None) for x in dets[s,f['frame']]]
  for d in obs:drows.append(dict(scene=s,stream_frame=i,keyframe=r['keyframe'],detection_id=d['id'],class_id=d['class_id'],confidence=d['confidence'],**dict(zip(['x1','y1','x2','y2'],d['box']))))
  pack.append((r,obs))
  if token==last:break
  token=sd['next'];i+=1
 assert token==last and sum(x[0]['keyframe']!='' for x in pack)==len(fs)
 allpack[s]=pack;print('Stream cached',s,len(pack),'frames, keyframes',len(fs),flush=True)
write(O/'stream_frames.csv',frows);write(O/'stream_detections.csv',drows)
results={}
for mode in ['keyframes_only','full_camera_stream','keyframes_drop_every_5th','full_stream_drop_keyframes_every_5th']:
 scene_stats={};hs={};tracks=[];events=[];costs=[];states=[]
 for s,pack in allpack.items():
  t=Tracker('2d',high=.4);ts0=pack[0][0]['timestamp_us'];seq=[]
  for r,obs in pack:
   k=r['keyframe'];is_key=k!=''
   if not is_key and mode.startswith('keyframes'):continue
   drop=is_key and int(k)%5==2 and 'drop' in mode
   out,st,co=t.step([] if drop else obs,(r['timestamp_us']-ts0)/1e6);p=[]
   for x in st:states.append(dict(scene=s,stream_frame=r['stream_frame'],**{k:json.dumps(v) if isinstance(v,list) else v for k,v in x.items()}))
   for x in co:costs.append(dict(scene=s,stream_frame=r['stream_frame'],**x))
   for tr,j,bb in out:
    b=np.clip(bb,[0,0,0,0],[r['width'],r['height'],r['width'],r['height']])
    if b[2]<=b[0] or b[3]<=b[1]:continue
    p.append(dict(id=tr.id,class_id=tr.cls,box=b))
    tracks.append(dict(scene=s,stream_frame=r['stream_frame'],keyframe=k,track_id=tr.id,detection_id=obs[j]['id'],class_id=tr.cls,**dict(zip(['x1','y1','x2','y2'],b))))
   if not is_key:continue
   gt=[obj(z,'instance_id') for z in refs[s,k] if z['status']=='eligible'];ig=[obj(z,'instance_id') for z in refs[s,k] if z['status']!='eligible']
   seq.append((s,int(k),gt,p,ig))
  d,e,h=assess(seq);scene_stats[s]=d;hs[s]=h;events.extend(e)
 keys=['gt','pred','tp','fp','fn','id_switches','fragments','idtp','idfp','idfn'];a={k:sum(q[k] for q in scene_stats.values()) for k in keys}
 a.update(idf1=2*a['idtp']/(2*a['idtp']+a['idfp']+a['idfn']),mota=1-(a['fp']+a['fn']+a['id_switches'])/a['gt'])
 h=metric.combine_sequences(hs);a.update({k:float(np.mean(h[k])) for k in ['HOTA','AssA','DetA']})
 results[mode]=dict(aggregate=a,scenes=scene_stats)
 write(O/(mode+'_tracks.csv'),tracks);write(O/(mode+'_events.csv'),events);write(O/(mode+'_states.csv'),states);write(O/(mode+'_candidate_costs.csv'),costs)
 print(mode,a,flush=True)
(O/'summary.json').write_text(json.dumps(dict(stream_frames=len(frows),keyframes=len(frames),intermediate_frames=len(frows)-len(frames),results=results,scope='All 10 nuScenes mini scenes, exploratory (upstream exposure). Same keyframe detections, full stream adds intermediate RGB detections; compare on all 404 common keyframes. Existing two smoke-scene detections reused exactly. Drop modes remove every fifth keyframe measurement, so evaluate confirmed matched outputs only; no predicted-only output. Not final independent benchmark.'),indent=2)+'\n')
