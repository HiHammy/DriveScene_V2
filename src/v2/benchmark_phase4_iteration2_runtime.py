"""Controlled cached-input tracker-only CPU benchmark. No model selection."""
from pathlib import Path
import csv,json,collections,time,gc,tracemalloc,os,platform,hashlib
import numpy as np
from types import SimpleNamespace
from ultralytics.engine.results import Boxes
from ultralytics.trackers.byte_tracker import BYTETracker
from ultralytics.trackers.oc_sort import OCSORT
from drivescene_tracker import Tracker
from drivescene_tracker_iteration2_expanded import Iteration2Tracker
R=Path(__file__).resolve().parents[2];V=R/'results/v2';E=V/'phase4_iteration2_expanded';I=E/'combined_inputs';O=V/'phase4_iteration2_runtime';assert not O.exists();O.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
split=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text());names={x['name'] for x in split['fresh_development']}
frames=collections.defaultdict(list);dets=collections.defaultdict(list)
for f in read(I/'frames.csv'):
 if f['scene'] in names:frames[f['scene']].append(f)
for r in read(I/'detections.csv'):
 if r['scene'] in names:dets[r['scene'],r['frame']].append(r)
ms={(r['scene'],r['frame'],r['detection_id']):r for r in read(I/'measurements.csv')}
emb=np.load(E/'appearance_embeddings.npy');ei={(r['scene'],r['frame'],r['detection_id']):int(r['embedding_index']) for r in read(E/'detection_labels.csv')}
cal=json.loads((E/'metric_reliability.json').read_text())['bins'];edges=[r['lo'] for r in cal]+[1000]
def sigma(z):return cal[int(np.clip(np.searchsorted(edges,z,side='right')-1,0,4))]['sigma_proxy']
p=json.loads((E/'mlp_motion_numpy.json').read_text());cols=p['cols'];mu=np.array(p['mu'],np.float32);sd=np.array(p['sd'],np.float32);params=[(np.array(x['weight'],np.float32),np.array(x['bias'],np.float32)) for x in p['params']]
def score(x):
 z=np.clip((x[cols]-mu)/sd,-8,8)
 for i,(w,b) in enumerate(params):
  z=w@z+b
  if i<len(params)-1:z=np.maximum(z,0)
 return 1/(1+np.exp(-np.clip(float(z[0]),-40,40)))
pack={}
for scene,fs in frames.items():
 aa=[];ts0=int(fs[0]['timestamp_us'])
 for f in fs:
  key=scene,f['frame'];obs=[]
  for r in dets[key]:
   k=key+(r['detection_id'],);m=ms[k];z=float(m['z']) if int(m['valid']) else 0.
   obs.append(dict(id=r['detection_id'],key=k,class_id=int(r['class_id']),confidence=float(r['confidence']),box=[float(r[a]) for a in ['x1','y1','x2','y2']],metric=np.array([float(m['global_x']),float(m['global_y'])]) if int(m['valid']) else None,R=None,embedding=emb[ei[k]],depth=z,sigma=sigma(z) if z else 0.))
  arr=np.array([r['box']+[r['confidence'],r['class_id']] for r in obs],np.float32).reshape(-1,6)
  aa.append((f,obs,Boxes(arr,(int(f['height']),int(f['width']))),(int(f['timestamp_us'])-ts0)/1e6))
 pack[scene]=aa
base=dict(track_high_thresh=.4,track_low_thresh=.1,new_track_thresh=.4,track_buffer=4,match_thresh=.8,fuse_score=True,delta_t=3,inertia=.2,use_byte=False)
variants=['ds_track_c','iteration2_classical','iteration2_mlp_motion','bytetrack','ocsort']
def new(v):
 if v=='ds_track_c':return Tracker('2d',high=.4)
 if v=='iteration2_classical':return Iteration2Tracker('classical')
 if v=='iteration2_mlp_motion':return Iteration2Tracker('mlp_motion',score=score,threshold=.4)
 if v=='bytetrack':return BYTETracker(SimpleNamespace(**base))
 return OCSORT(SimpleNamespace(**base))
def run(v,rep,subset=None):
 records=[]
 for scene,rows in pack.items():
  if subset is not None and scene!=subset:continue
  t=new(v)
  for f,o,b,ts in rows:
   if v.startswith('iteration2'):t.samples=[]
   start=time.perf_counter_ns()
   ans=t.update(b) if v in ['bytetrack','ocsort'] else t.step(o,ts)
   elapsed=(time.perf_counter_ns()-start)/1e6
   records.append(dict(variant=v,repeat=rep,scene=scene,frame=f['frame'],input_detections=len(o),wall_ms=elapsed))
 return records
# Warm all implementations once, then rotate repeat order to reduce order bias.
for v in variants:run(v,-1)
allrows=[]
for rep in range(3):
 for v in variants[rep:]+variants[:rep]:
  gc.collect();allrows.extend(run(v,rep))
 print('Timing repeat',rep+1,'/3',flush=True)
write(O/'frame_timings.csv',allrows)
summary={}
for v in variants:
 q=np.array([x['wall_ms'] for x in allrows if x['variant']==v])
 gc.collect();tracemalloc.start();run(v,99,subset=next(iter(pack)));_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
 summary[v]=dict(frames=len(q),median_ms=float(np.median(q)),p95_ms=float(np.percentile(q,95)),mean_ms=float(q.mean()),python_peak_alloc_bytes=int(peak))
 print(v,summary[v],flush=True)
j=dict(variants=summary,frames_per_repeat=sum(map(len,pack.values())),repeats=3,cpu=platform.processor(),platform=platform.platform(),thread_env={k:os.environ.get(k) for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},scope='Cached observation tracker-only wall time; no detector/depth/appearance inference, file decode, rendering, or metric evaluation. Custom tracker emits debug state and candidate cost records, library baselines do not; not equal logging instrumentation. Python tracemalloc on one scene only; excludes most native/GPU allocations. Machine load outside experiment uncontrolled. No end-to-end FPS claim.')
(O/'summary.json').write_text(json.dumps(j,indent=2)+'\n')
