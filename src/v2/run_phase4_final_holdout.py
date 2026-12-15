"""One-time Phase4 reserved-scene comparison. Frozen 2D candidate; no geometry variants.
All predictions generated from RGB, reference used only by evaluation. No retuning.
"""
from pathlib import Path
import csv,json,hashlib,collections,time,subprocess
from types import SimpleNamespace
import numpy as np,cv2
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from ultralytics import YOLO
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.engine.results import Boxes
from trackeval.metrics import HOTA
import motmetrics as mm
from prepare_phase4_smoke_reference import project,CLASSES
from drivescene_tracker import Tracker,selftest
from phase4_diagnostic_metrics import evaluate,iou,valid
R=Path(__file__).resolve().parents[2];D=Path('/home/michael/datasets/nuscenes_trainval');O=R/'results/v2/phase4_final_holdout'
assert not O.exists();O.mkdir(parents=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,j):p.write_text(json.dumps(j,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x))+'\n')
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']])
C=R/'configs/v2';selection=json.loads((C/'phase4_final_selection.json').read_text());split=json.loads((C/'phase4_split.json').read_text());cfg=json.loads((C/'phase4_detector_smoke.json').read_text())
assert selection['selection']=='custom_2d_high040' and selection['high']==.4
assert selection['tracker_sha']==sha(R/'src/v2/drivescene_tracker.py') and selection['split_sha']==sha(C/'phase4_split.json') and selection['detector_config_sha']==sha(C/'phase4_detector_smoke.json')
assert selection['development_summary_sha']==sha(R/'results/v2/phase4_development_comparison/summary.json')
model=Path(cfg['model']);assert sha(model)==cfg['sha256']
names=split['sealed_holdout_trainval'];assert len(names)==20 and sum(x['nbr_samples'] for x in names)==803
assert not {x['log_token'] for x in names}&{x['log_token'] for x in split['development_trainval']}
variants=['custom_2d_high040','bytetrack_4_high040','bytetrack_4','bytetrack_30'];assert variants[1:]==selection['comparators']
dump(O/'provenance.json',dict(selection=selection,selection_sha=sha(C/'phase4_final_selection.json'),source_sha=sha(Path(__file__)),git_commit=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip(),detector=cfg,scenes=[x['name'] for x in names],scope='One-time reserved log-disjoint trainval scenes; projected annotation box diagnostic, not official nuScenes MOT. No final holdout parameter changes.'))
metric=HOTA({'PRINT_CONFIG':False})
def independent(seq,events):
 ignored={(e['scene'],e['frame'],e['track_id']) for e in events if e.get('ignored',0)}
 pairs=[(g,[x for x in p if (s,f,x['id']) not in ignored]) for s,f,g,p,ig in seq]
 gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in pairs for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in pairs for x in p))}
 sim=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g],float).reshape(len(g),len(p)) for g,p in pairs]
 data=dict(num_timesteps=len(pairs),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in pairs),num_tracker_dets=sum(len(p) for g,p in pairs),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in pairs],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in pairs],similarity_scores=sim)
 h=metric.eval_sequence(data)
 ac=mm.MOTAccumulator(auto_id=True)
 for g,p,a in zip(data['gt_ids'],data['tracker_ids'],sim):
  ac.update(g.tolist(),p.tolist(),np.where(a>=.5,1-a,np.nan))
 m=mm.metrics.create().compute(ac,metrics=['num_objects','num_predictions','num_detections','num_misses','num_false_positives','num_switches','num_fragmentations','idtp','idfp','idfn','idf1','mota'],name='seq').loc['seq']
 return h,{k:float(v) if np.isfinite(v) else None for k,v in m.items()}
mapping={'gt':'num_objects','pred':'num_predictions','tp':'num_detections','fn':'num_misses','fp':'num_false_positives','id_switches':'num_switches','fragments':'num_fragmentations','idtp':'idtp','idfp':'idfp','idfn':'idfn','idf1':'idf1','mota':'mota'}
def compare(d,m):
 return {k:[d[k],m[v]] for k,v in mapping.items() if not ((d[k] is None and m[v] is None) or (d[k] is not None and m[v] is not None and abs(d[k]-m[v])<1e-9))}
print('Loading metadata; frozen holdout selected',flush=True)
n=NuScenes(version='v1.0-trainval',dataroot=str(D),verbose=False);det=YOLO(str(model))
rec=collections.defaultdict(dict);hs=collections.defaultdict(dict);ms=collections.defaultdict(dict);differences={};t0=time.monotonic();total=0
base=dict(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,match_thresh=.8,fuse_score=True,tracker_type='bytetrack')
for si,s in enumerate(names):
 name=s['name'];out=O/name;out.mkdir();frames=[];refs=[];dets=[];geom=[];groups=[];tok=s['first_sample_token'];prev=None;idx=0
 while tok:
  sample=n.get('sample',tok);assert sample['scene_token']==s['token'];sd=n.get('sample_data',sample['data']['CAM_FRONT']);ca=n.get('calibrated_sensor',sd['calibrated_sensor_token']);po=n.get('ego_pose',sd['ego_pose_token']);K=np.array(ca['camera_intrinsic'])
  dt=None if prev is None else (sd['timestamp']-prev)/1e6;assert dt is None or 0<dt<1
  image=D/sd['filename'];im=cv2.imread(str(image));assert im is not None and im.shape[:2]==(sd['height'],sd['width'])
  f=dict(scene=name,frame=idx,sample_token=tok,camera_token=sd['token'],timestamp_us=sd['timestamp'],dt_s=dt,image=sd['filename'],width=sd['width'],height=sd['height'],sha256=sha(image));frames.append(f);geom.append(dict(scene=name,frame=idx,calibration=ca,ego_pose=po))
  g=[];ig=[]
  for at in sample['anns']:
   a=n.get('sample_annotation',at);cl=CLASSES.get(a['category_name'])
   if cl is None:continue
   b=n.get_box(at);b.translate(-np.array(po['translation']));b.rotate(Quaternion(po['rotation']).inverse);b.translate(-np.array(ca['translation']));b.rotate(Quaternion(ca['rotation']).inverse)
   xy=project(b.corners(),K,sd['width'],sd['height'])
   if xy is None:continue
   reason='low_visibility' if int(a['visibility_token'])<2 else 'small_box' if min(xy[2:]-xy[:2])<12 else 'eligible'
   rr=dict(scene=name,frame=idx,sample_token=tok,annotation_token=at,instance_id=a['instance_token'],class_id=cl,category=a['category_name'],visibility=a['visibility_token'],status=reason,**dict(zip(['x1','y1','x2','y2'],xy)))
   refs.append(rr);(g if reason=='eligible' else ig).append(obj(rr,'instance_id'))
  boxes=det.predict(im,**{k:cfg[k] for k in ['conf','iou','imgsz','classes','device','max_det','agnostic_nms','half','augment']},verbose=False)[0].boxes;obs=[]
  for j,(bb,score,cl) in enumerate(zip(boxes.xyxy.cpu().numpy(),boxes.conf.cpu().numpy(),boxes.cls.cpu().numpy())):
   r=dict(scene=name,frame=idx,sample_token=tok,detection_id=j,class_id=int(cl),confidence=float(score),**dict(zip(['x1','y1','x2','y2'],map(float,bb))))
   dets.append(r);obs.append(dict(obj(r,'detection_id'),confidence=float(score),metric=None,R=None))
  groups.append((f,obs,g,ig));prev=sd['timestamp'];tok=sample['next'];idx+=1;total+=1
 assert idx==s['nbr_samples']
 write(out/'frames.csv',frames);write(out/'references.csv',refs,fields=list(refs[0]) if refs else ['scene','frame','instance_id','status']);write(out/'detections.csv',dets,fields=list(dets[0]) if dets else ['scene','frame','detection_id']);dump(out/'frame_geometry.json',geom)
 for label in variants:
  custom=label==variants[0];high=.4 if custom or label.endswith('040') else .25;buffer=30 if label=='bytetrack_30' else 4
  tr=Tracker('2d',high=high) if custom else BYTETracker(SimpleNamespace(**(base|dict(track_high_thresh=high,new_track_thresh=high)),track_buffer=buffer))
  rows=[];states=[];costs=[];seq=[];ts0=frames[0]['timestamp_us']
  for f,obs,g,ig in groups:
   if custom:
    q,st,co=tr.step(obs,(f['timestamp_us']-ts0)/1e6);outs=[(x.id,x.cls,j,b) for x,j,b in q]
    for z in st:states.append(dict(frame=f['frame'],**{k:json.dumps(v) if isinstance(v,list) else v for k,v in z.items()}))
    for z in co:costs.append(dict(frame=f['frame'],detection_id=obs[z['det_index']]['id'],**z))
   else:
    arr=np.array([d['box']+[d['confidence'],d['class_id']] for d in obs],np.float32).reshape(-1,6);outs=[(int(tid),int(cl),int(j),[x1,y1,x2,y2]) for x1,y1,x2,y2,tid,score,cl,j in tr.update(Boxes(arr,(f['height'],f['width'])))]
    for pool in ['tracked_stracks','lost_stracks']:
     for x in getattr(tr,pool):states.append(dict(frame=f['frame'],track_id=x.track_id,pool=pool,state=json.dumps(x.mean.tolist()),covariance=json.dumps(x.covariance.tolist())))
   p=[]
   for tid,cl,j,b in outs:
    d=obs[j];bb=np.clip(b,[0,0,0,0],[f['width'],f['height'],f['width'],f['height']])
    if bb[2]<=bb[0] or bb[3]<=bb[1]:continue
    p.append(dict(id=tid,class_id=cl,box=bb));rows.append(dict(scene=name,frame=f['frame'],timestamp_us=f['timestamp_us'],track_id=tid,detection_id=d['id'],class_id=cl,confidence=d['confidence'],**dict(zip(['x1','y1','x2','y2'],bb))))
   seq.append((name,f['frame'],g,p,ig))
  d,e=evaluate(seq);h,m=independent(seq,e);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});rec[label][name]=d;hs[label][name]=h;ms[label][name]=m
  diff=compare(d,m)
  if diff:differences[label+'/'+name]=diff
  write(out/(label+'_tracks.csv'),rows,fields=list(rows[0]) if rows else ['scene','frame','track_id']);write(out/(label+'_states.csv'),states,fields=list(dict.fromkeys(k for r in states for k in r)) if states else ['frame','track_id'])
  if costs:write(out/(label+'_candidate_costs.csv'),costs)
  write(out/(label+'_events.csv'),e);dump(out/(label+'_metrics.json'),dict(diagnostic=d,motmetrics=m,differences=diff,hota_arrays=h))
 print('Final holdout scene',si+1,'/20',name,'frames',total,'elapsed',round(time.monotonic()-t0,1),flush=True)
def aggregate(d,h):
 keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn'];v={k:sum(x[k] for x in d.values()) for k in keys};v.update(idf1=2*v['idtp']/(2*v['idtp']+v['idfp']+v['idfn']),mota=1-(v['fp']+v['fn']+v['id_switches'])/v['gt'],recall=v['tp']/v['gt']);comb=metric.combine_sequences(h);v.update({k:float(np.mean(comb[k])) for k in ['HOTA','DetA','AssA','LocA']});return v
results={k:dict(filtered=aggregate(rec[k],hs[k]),scenes=rec[k],motmetrics_scenes=ms[k]) for k in rec};assert total==803
a=results[variants[0]];b=results[variants[1]];dd=np.array([a['scenes'][x['name']]['HOTA']-b['scenes'][x['name']]['HOTA'] for x in names]);rng=np.random.default_rng(42);bs=dd[rng.integers(0,len(dd),size=(5000,len(dd)))].mean(axis=1)
summary=dict(frames=total,scenes=20,results=results,metric_differences=differences,paired_scene_hota=dict(mean=float(dd.mean()),ci95=np.quantile(bs,[.025,.975]).tolist(),wins=int(sum(dd>0)),ties=int(sum(dd==0)),losses=int(sum(dd<0)),bootstrap_seed=42,draws=5000),elapsed_s=time.monotonic()-t0,holdout_consumed=True)
dump(O/'summary.json',summary);write(O/'comparison.csv',[dict(variant=k,**v['filtered']) for k,v in results.items()])
for k,v in results.items():print(k,v['filtered'],flush=True)
print('HOLDOUT COMPLETE; metric differences',len(differences),'paired',summary['paired_scene_hota'],flush=True)
