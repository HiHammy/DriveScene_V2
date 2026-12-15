from pathlib import Path
import csv,json,collections,hashlib,time
from types import SimpleNamespace
import numpy as np
import motmetrics as mm
import lap,cv2
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.engine.results import Boxes
from phase4_diagnostic_metrics import evaluate,valid,iou,assign,synthetic
import importlib.metadata as md
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4a_smoke';O=R/'results/v2/phase4b_bytetrack_smoke'
assert not O.exists();O.mkdir(parents=True)
def read(n):
 with (I/n).open() as f:return list(csv.DictReader(f))
def write(n,rows,fields=None):
 with (O/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']])
frames=read('frames.csv');refs=collections.defaultdict(list);dets=collections.defaultdict(list)
for r in read('references.csv'):refs[r['scene'],r['frame']].append(r)
for r in read('detections.csv'):dets[r['scene'],r['frame']].append(r)
# Unmodified library defaults except lost lifetime: 2 seconds ~= 4 frames at 2 Hz.
# Also run exact default buffer as separately labeled sensitivity, not tuned selection.
base=dict(track_high_thresh=.25,track_low_thresh=.1,new_track_thresh=.25,match_thresh=.8,fuse_score=True,tracker_type='bytetrack')
def standard(seq):
 # Feed already-filtered ignore predictions to independent library. Distinct matcher conventions can differ.
 acc=mm.MOTAccumulator(auto_id=True)
 scene=None;accs=[];counts=[]
 for s,f,g,p,ig in seq:
  if s!=scene:
   if scene is not None:accs.append(acc)
   acc=mm.MOTAccumulator(auto_id=True);scene=s
  # reproduce diagnostic's ignore decision only, not actual association; independent metric matching
  # caller supplies filtered p with ignore list empty
  mat=np.full((len(g),len(p)),np.nan)
  for i,a in enumerate(g):
   for j,b in enumerate(p):
    if valid(a,b,.5):mat[i,j]=1-iou(a['box'],b['box'])
  # string IDs supported? motmetrics event dtype float; map to stable integers per scene.
  if not hasattr(acc,'gmap'):acc.gmap={};acc.pmap={}
  for a in g:acc.gmap.setdefault(a['id'],len(acc.gmap)+1)
  for b in p:acc.pmap.setdefault(b['id'],len(acc.pmap)+1)
  acc.update([acc.gmap[a['id']] for a in g],[acc.pmap[b['id']] for b in p],mat)
 if scene is not None:accs.append(acc)
 metrics=['num_objects','num_predictions','num_matches','num_detections','num_misses','num_false_positives','num_switches','num_fragmentations','idtp','idfp','idfn','idf1','mota']
 tab=mm.metrics.create().compute_many(accs,metrics=metrics,generate_overall=True)
 return {k:(None if not np.isfinite(v) else float(v)) for k,v in tab.loc['OVERALL'].items()}
# Analytical cases independently verified using motmetrics.
def o(i,x=0,c=2):return dict(id=i,class_id=c,box=[x,0,x+10,10])
a,b=o('a'),o('b',20)
def f(t,g,p,s='s'):return(s,t,g,p,[])
tests={'perfect':[f(i,[a,b],[o(1),o(2,20)]) for i in range(3)],
'switch':[f(0,[a,b],[o(1),o(2,20)]),f(1,[a,b],[o(2),o(1,20)])],
'gap':[f(0,[a],[o(1)]),f(1,[a],[]),f(2,[a],[o(1)])],
'scene_reset':[f(0,[a],[o(1)]),f(0,[a],[o(2)],'s2')],
'class_mismatch':[f(0,[a],[o(1,c=7)])],
'crossing':[f(0,[a,b],[o(1),o(2,20)]),f(1,[o('a',8),o('b',9)],[o(2,8),o(1,9)])],
'empty':[f(0,[],[])]}
mapping={'gt':'num_objects','pred':'num_predictions','tp':'num_detections','fn':'num_misses','fp':'num_false_positives','id_switches':'num_switches','fragments':'num_fragmentations','idtp':'idtp','idfp':'idfp','idfn':'idfn','idf1':'idf1','mota':'mota'}
def compare(a,b):
 return {k:[a[k],b[v]] for k,v in mapping.items() if not ((a[k] is None and b[v] is None) or (a[k] is not None and b[v] is not None and abs(a[k]-b[v])<1e-9))}
audit={}
for name,seq in tests.items():
 d,_=evaluate(seq);m=standard(seq);audit[name]={'diagnostic':d,'motmetrics':m,'differences':compare(d,m)}
print('Synthetic metric cross-check', {k:v['differences'] for k,v in audit.items()},flush=True)
(O/'metric_crosscheck_synthetic.json').write_text(json.dumps(audit,indent=2)+'\n')
allmetrics={}
for name,buffer in [('cadence_aware_4_frames',4),('library_default_30_frames',30)]:
 t=time.perf_counter();rows=[];states=[];seq=[];scene=None;tracker=None
 for f0 in frames:
  s=f0['scene'];idx=int(f0['frame']);key=(s,f0['frame'])
  if s!=scene:tracker=BYTETracker(SimpleNamespace(**base,track_buffer=buffer));scene=s
  raw=dets[key]
  arr=np.array([[float(r[k]) for k in ['x1','y1','x2','y2','confidence','class_id']] for r in raw],dtype=np.float32).reshape(-1,6)
  # numpy Boxes preserves original input ordering and detection indices.
  out=tracker.update(Boxes(arr,(int(f0['height']),int(f0['width']))))
  p=[]
  for x in out:
   assert len(x)==8,x
   x1,y1,x2,y2,tid,conf,cls,di=x;di=int(di);assert 0<=di<len(raw)
   assert int(cls)==int(raw[di]['class_id'])
   b=[float(np.clip(x1,0,int(f0['width']))),float(np.clip(y1,0,int(f0['height']))),float(np.clip(x2,0,int(f0['width']))),float(np.clip(y2,0,int(f0['height'])))]
   if b[2]<=b[0] or b[3]<=b[1]:raise ValueError('invalid output box')
   p.append(dict(id=int(tid),class_id=int(cls),box=b))
   rows.append(dict(scene=s,frame=idx,sample_token=f0['sample_token'],timestamp_us=f0['timestamp_us'],track_id=int(tid),detection_id=raw[di]['detection_id'],class_id=int(cls),confidence=float(conf),x1=b[0],y1=b[1],x2=b[2],y2=b[3],raw_x1=float(x1),raw_y1=float(y1),raw_x2=float(x2),raw_y2=float(y2)))
  for pool in ['tracked_stracks','lost_stracks','removed_stracks']:
   for tr in getattr(tracker,pool):
    if pool=='removed_stracks' and tr.frame_id!=tracker.frame_id:continue
    states.append(dict(scene=s,frame=idx,track_id=tr.track_id,pool=pool,activated=int(tr.is_activated),mean=json.dumps(tr.mean.tolist()) if tr.mean is not None else '',covariance=json.dumps(tr.covariance.tolist()) if tr.covariance is not None else ''))
  g=[obj(r,'instance_id') for r in refs[key] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[key] if r['status']!='eligible']
  seq.append((s,idx,g,p,ig))
 write(name+'_tracks.csv',rows);write(name+'_states.csv',states)
 d,events=evaluate(seq)
 for e in events:e.setdefault('ignored',0)
 write(name+'_events.csv',events)
 # Apply exactly same ignore exclusions for comparison, retaining all frames.
 ignore_ids={(e['scene'],e['frame'],e['track_id']) for e in events if e['ignored']}
 filtered=[(s,i,g,[x for x in p if (s,i,x['id']) not in ignore_ids],[]) for s,i,g,p,ig in seq]
 m=standard(filtered);diff=compare(d,m)
 per={}
 for s in sorted({x[0] for x in seq}):
  dd,_=evaluate([x for x in seq if x[0]==s]);per[s]=dd
 allmetrics[name]=dict(diagnostic=d,motmetrics=m,differences=diff,scene_metrics=per,output_rows=len(rows),track_ids=len({(r['scene'],r['track_id']) for r in rows}),low_confidence_outputs=sum(r['confidence']<.25 for r in rows),elapsed_s=time.perf_counter()-t,buffer_frames=buffer)
 print(name,json.dumps(allmetrics[name]),flush=True)
 # real overlays at three frames per scene, use measured tracker output and reference.
 vis=O/'reviews'/name;vis.mkdir(parents=True)
 by=collections.defaultdict(list)
 for row in rows:by[row['scene'],row['frame']].append(row)
 for f0 in frames:
  idx=int(f0['frame'])
  if idx not in (0,20,39):continue
  s=f0['scene'];im=cv2.imread(str(Path('/home/michael/datasets/nuscenes')/f0['image']))
  assert im is not None
  for r in refs[s,f0['frame']]:
   if r['status']!='eligible':continue
   x1,y1,x2,y2=map(lambda k:int(float(r[k])),['x1','y1','x2','y2']);cv2.rectangle(im,(x1,y1),(x2,y2),(255,160,20),2)
  for r in by[s,idx]:
   x1,y1,x2,y2=map(lambda k:int(r[k]),['x1','y1','x2','y2']);cv2.rectangle(im,(x1,y1),(x2,y2),(40,220,40),2);cv2.putText(im,f"ID {r['track_id']} {r['confidence']:.2f}",(x1,max(20,y1-4)),cv2.FONT_HERSHEY_SIMPLEX,.55,(40,220,40),2)
  cv2.rectangle(im,(0,0),(950,36),(20,20,20),-1);cv2.putText(im,'Blue: projected reference | Green: ByteTrack ID', (10,25),cv2.FONT_HERSHEY_SIMPLEX,.7,(255,255,255),2)
  assert cv2.imwrite(str(vis/f'{s}_{idx:03d}.jpg'),im)
(O/'summary.json').write_text(json.dumps(allmetrics,indent=2)+'\n')
cfg=dict(base=base,variants={'cadence_aware_4_frames':4,'library_default_30_frames':30},versions={k:md.version(k) for k in ['lap','motmetrics','pandas','ultralytics','numpy','scipy']},source_hashes={n:hashlib.sha256((I/n).read_bytes()).hexdigest() for n in ['frames.csv','references.csv','detections.csv','frame_geometry.json']},note='Unmodified Ultralytics BYTETracker; fixed frame steps, not timestamp-aware. Buffer 4 predeclared for nominal 2 Hz; 30 exact library default. No selection by smoke scores. Class-agnostic library association; evaluation class-compatible. HOTA not yet assessed.')
(O/'config.json').write_text(json.dumps(cfg,indent=2)+'\n')
print('DONE',flush=True)
