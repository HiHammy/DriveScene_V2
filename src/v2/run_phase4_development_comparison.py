"""Streaming development comparison. Per-scene atomic data packets, then aggregate.
All experiment candidates frozen in config before metrics. No holdout evaluation."""
from pathlib import Path
import csv,json,time,collections,hashlib,os,sys
from types import SimpleNamespace
import numpy as np
from pyquaternion import Quaternion
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.engine.results import Boxes
from drivescene_tracker import Tracker,selftest
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
import cv2
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4_development_cache';O=R/'results/v2/phase4_development_comparison'
assert not (O/"summary.json").exists();O.mkdir(parents=True,exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,d):p.write_text(json.dumps(d,indent=2,default=lambda x:x.tolist() if isinstance(x,np.ndarray) else x.item() if isinstance(x,np.generic) else str(x))+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']])
def group(rows):
 g=collections.defaultdict(list)
 for r in rows:g[r['scene'],r['frame']].append(r)
 return g
config=json.loads((R/'configs/v2/phase4_development_experiment.json').read_text());split=json.loads((R/'configs/v2/phase4_split.json').read_text())
# Exact previous frozen uncertainty estimate.
cal=json.loads((R/'results/v2/phase4cdef_smoke/measurement_uncertainty.json').read_text());covs=[np.array(x['second_moment']) for x in cal['bins']];edges=[x['lo'] for x in cal['bins']]+[1000]
def getR(depth,rot):
 j=int(np.clip(np.searchsorted(edges,depth,side='right')-1,0,len(covs)-1));return rot[:2]@covs[j]@rot[:2].T+np.eye(2)*.25
metric=HOTA({'PRINT_CONFIG':False})
def hota_one(seq,events):
 ignored={(e['scene'],e['frame'],e['track_id']) for e in events if e.get('ignored',0)}
 a=[(g,[x for x in p if (s,f,x['id']) not in ignored]) for s,f,g,p,ig in seq]
 gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in p))}
 data=dict(num_timesteps=len(a),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in a),num_tracker_dets=sum(len(p) for g,p in a),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in a],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in a],similarity_scores=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g],float).reshape(len(g),len(p)) for g,p in a])
 return metric.eval_sequence(data)
def assess(seq):
 d,e=evaluate(seq);h=hota_one(seq,e);d.update({k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']});return d,e,h
def clipped(bb,f):
 b=np.clip(bb,[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
 return b if b[2]>b[0] and b[3]>b[1] else None
base=dict(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,match_thresh=.8,fuse_score=True,tracker_type='bytetrack')
records=collections.defaultdict(dict);hotas=collections.defaultdict(dict);rawrecords=collections.defaultdict(dict);rawhotas=collections.defaultdict(dict)
dump(O/'provenance.json',dict(config=config,config_sha=sha(R/'configs/v2/phase4_development_experiment.json'),split_sha=sha(R/'configs/v2/phase4_split.json'),uncertainty=cal,synthetic=selftest()))
t0=time.monotonic()
for si,scene in enumerate(split['development_trainval']):
 name=scene['name'];src=I/name
 # Only process complete per-scene packets. Cache writes frame_geometry.json last.
 deadline=time.monotonic()+180
 while not (src/'frame_geometry.json').exists():
  if time.monotonic()>deadline:raise TimeoutError('Incomplete upstream cache '+name)
  time.sleep(.5)
 time.sleep(.5)
 frames=read(src/'frames.csv');assert len(frames)==scene['nbr_samples']
 refs=group(read(src/'references.csv') if (src/'references.csv').exists() else []);dets=group(read(src/'detections.csv') if (src/'detections.csv').exists() else [])
 geo={(x['scene'],str(x['frame'])):x for x in json.loads((src/'frame_geometry.json').read_text())}
 ms={(x['scene'],x['frame'],x['detection_id']):x for x in (read(src/'measurements.csv') if (src/'measurements.csv').exists() else [])}
 origin=np.array(geo[name,'0']['ego_pose']['translation'][:2]);ts0=int(frames[0]['timestamp_us'])
 # Prepare observation packets without reference information.
 obs=[];gts=[];igs=[]
 for f in frames:
  k=name,f['frame'];g=geo[k];rot=Quaternion(g['ego_pose']['rotation']).rotation_matrix@Quaternion(g['calibration']['rotation']).rotation_matrix
  ds=[]
  for r in dets[k]:
   d=obj(r,'detection_id');m=ms[k+(r['detection_id'],)];d.update(confidence=float(r['confidence']),metric=None,R=None,road_fraction=float(m['road_fraction']),surface_neighbor=int(m['surface_neighbor']))
   if int(m['valid']):d.update(metric=np.array([float(m['global_x']),float(m['global_y'])])-origin,R=getR(float(m['z']),rot))
   ds.append(d)
  obs.append(ds);gts.append([obj(r,'instance_id') for r in refs[k] if r['status']=='eligible']);igs.append([obj(r,'instance_id') for r in refs[k] if r['status']!='eligible'])
 out=O/name
 candidates=config['candidates']+[[n,'byte',0,False,h,False,0,b] for n,b,h in config['baseline_variants']]
 if out.exists():
  assert all((out/(v[0]+'_metrics.json')).exists() for v in candidates), 'Incomplete prior scene; preserve before restarting'
  for v in candidates:
   label=v[0];j=json.loads((out/(label+'_metrics.json')).read_text())
   records[label][name]=j['filtered'];rawrecords[label][name]=j['raw_box']
   hotas[label][name]={k:np.array(x) if isinstance(x,list) else x for k,x in j['hota_arrays'].items()}
   rawhotas[label][name]={k:np.array(x) if isinstance(x,list) else x for k,x in j['raw_hota_arrays'].items()}
  print('Resumed completed scene',si+1,name,flush=True)
  continue
 out.mkdir()
 if not (src/'references.csv').exists():print('Zero projected references; retaining all frames',name,flush=True)
 for v in candidates:
  label,mode,alpha,ctx,high,strict,minout=v[:7]
  tracker=BYTETracker(SimpleNamespace(**(base|dict(track_high_thresh=high,new_track_thresh=high)),track_buffer=v[7])) if mode=='byte' else Tracker(mode,alpha,high=high,context=ctx,strict=strict)
  rows=[];states=[];costs=[];seq=[];rawseq=[]
  for i,(f,ds,gt,ig) in enumerate(zip(frames,obs,gts,igs)):
   if mode=='byte':
    arr=np.array([d['box']+[d['confidence'],d['class_id']] for d in ds],dtype=np.float32).reshape(-1,6)
    raw=tracker.update(Boxes(arr,(int(f['height']),int(f['width']))))
    q=[]
    for x in raw:
     x1,y1,x2,y2,tid,conf,cls,di=x;di=int(di);assert 0<=di<len(ds)
     q.append((int(tid),int(cls),di,np.array([x1,y1,x2,y2]),None))
    for pool in ['tracked_stracks','lost_stracks']:
     for tr in getattr(tracker,pool):states.append(dict(frame=i,track_id=tr.track_id,pool=pool,state=json.dumps(tr.mean.tolist()),covariance=json.dumps(tr.covariance.tolist())))
   else:
    z,st,co=tracker.step(ds,(int(f['timestamp_us'])-ts0)/1e6);q=[(tr.id,tr.cls,j,b,tr.metric) for tr,j,b in z]
    for x in st:states.append(dict(frame=i,**{k:json.dumps(v) if isinstance(v,list) else v for k,v in x.items()}))
    for x in co:costs.append(dict(frame=i,detection_id=ds[x['det_index']]['id'],**x))
   p=[];pr=[]
   for tid,cls,j,bb,m in q:
    d=ds[j]
    if d['confidence']<minout:continue
    b=clipped(bb,f)
    if b is None:continue
    p.append(dict(id=tid,class_id=cls,box=b));pr.append(dict(id=tid,class_id=cls,box=d['box']))
    rows.append(dict(scene=name,frame=i,timestamp_us=f['timestamp_us'],track_id=tid,detection_id=d['id'],class_id=cls,confidence=d['confidence'],x1=b[0],y1=b[1],x2=b[2],y2=b[3],raw_x1=d['box'][0],raw_y1=d['box'][1],raw_x2=d['box'][2],raw_y2=d['box'][3],metric_x='' if m is None else m.x[0]+origin[0],metric_y='' if m is None else m.x[1]+origin[1]))
   seq.append((name,i,gt,p,ig));rawseq.append((name,i,gt,pr,ig))
  d,e,h=assess(seq);rd,re,rh=assess(rawseq)
  records[label][name]=d;hotas[label][name]=h;rawrecords[label][name]=rd;rawhotas[label][name]=rh
  write(out/(label+'_tracks.csv'),rows,fields=list(rows[0]) if rows else ['scene','frame','track_id'])
  write(out/(label+'_states.csv'),states,fields=list(dict.fromkeys(k for r in states for k in r)) if states else ['frame','track_id'])
  if costs:write(out/(label+'_candidate_costs.csv'),costs)
  write(out/(label+'_events.csv'),e);write(out/(label+'_raw_box_events.csv'),re)
  dump(out/(label+'_metrics.json'),dict(filtered=d,raw_box=rd,hota_arrays=h,raw_hota_arrays=rh))
 print('Evaluated development scene',si+1,'/20',name,'elapsed',round(time.monotonic()-t0,1),flush=True)
 # Checkpoint pooled summaries for completed scenes, no candidate selection until all complete.
 def aggregate(d,h):
  keys=['gt','pred','tp','fp','fn','ignored_predictions','id_switches','fragments','idtp','idfp','idfn']
  v={k:sum(x[k] for x in d.values()) for k in keys};v['idf1']=2*v['idtp']/(2*v['idtp']+v['idfp']+v['idfn']);v['mota']=1-(v['fp']+v['fn']+v['id_switches'])/v['gt'];v['recall']=v['tp']/v['gt']
  comb=metric.combine_sequences(h);v.update({k:float(np.mean(comb[k])) for k in ['HOTA','DetA','AssA','LocA']});return v
 result={k:dict(filtered=aggregate(records[k],hotas[k]),raw_box=aggregate(rawrecords[k],rawhotas[k]),scenes=records[k],raw_scene_metrics=rawrecords[k]) for k in records}
 dump(O/'partial_summary.json',dict(completed_scenes=si+1,results=result))
assert len(records['hybrid'])==20
dump(O/'summary.json',result);write(O/'comparison.csv',[dict(variant=k,**v['filtered']) for k,v in result.items()])
for k,v in result.items():print(k,'HOTA',round(v['filtered']['HOTA'],4),'IDF1',round(v['filtered']['idf1'],4),'MOTA',round(v['filtered']['mota'],4),'FP',v['filtered']['fp'],flush=True)
print('DEVELOPMENT COMPARISON COMPLETE',flush=True)
