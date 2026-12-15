"""Compare custom architectures on frozen smoke inputs. No model tuning or holdout."""
from pathlib import Path
import csv,json,collections,hashlib,time,sys
import numpy as np
from pyquaternion import Quaternion
from drivescene_tracker import Tracker,selftest
from phase4_diagnostic_metrics import evaluate,iou
from trackeval.metrics import HOTA
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4a_smoke';M=R/'results/v2/phase4_geometry_smoke';O=R/'results/v2/phase4cdef_smoke'
assert not O.exists();O.mkdir(parents=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']])
# Prior Phase2 internal-validation matched cuboid-center residuals, NOT new smoke or final holdout.
# Use regularized second moment (bias retained), binned by predicted depth.
calpath=Path('/home/michael/DriveScene/results/v2/phase2_object_metric_xyz/object_metric_xyz_samples.csv')
cal=read(calpath);err=np.array([[float(r['signed_error_'+k+'_m']) for k in 'xyz'] for r in cal]);z=np.array([float(r['pred_z_m']) for r in cal]);edges=[0,10,20,40,60,1000]
global2=err.T@err/len(err);covs=[];cr=[]
for lo,hi in zip(edges,edges[1:]):
 x=err[(z>=lo)&(z<hi)];n=len(x)
 second=(x.T@x+15*global2)/(n+15)+np.diag([.25,.25,1.])
 covs.append(second)
 cr.append(dict(lo=lo,hi=hi,count=n,second_moment=second.tolist(),mean_residual=x.mean(axis=0).tolist() if n else None))
(O/'measurement_uncertainty.json').write_text(json.dumps(dict(source=str(calpath),sha256=sha(calpath),samples=len(cal),bins=cr,method='Regularized uncentered second moment in camera XYZ, 15 pseudo-counts pooled moment + diagonal floors; retains bias, rotates to global XY; not calibrated Gaussian covariance or independent likelihood. Phase2 oracle regions differ from detector boxes.'),indent=2)+'\n')
def getR(depth,rot):
 j=int(np.clip(np.searchsorted(edges,depth,side='right')-1,0,len(covs)-1));return rot[:2]@covs[j]@rot[:2].T+np.eye(2)*.25
frames=read(I/'frames.csv');refs=collections.defaultdict(list);dets=collections.defaultdict(list)
geo={(x['scene'],str(x['frame'])):x for x in json.loads((I/'frame_geometry.json').read_text())}
ms={(x['scene'],x['frame'],x['detection_id']):x for x in read(M/'measurements.csv')}
for r in read(I/'references.csv'):refs[r['scene'],r['frame']].append(r)
for r in read(I/'detections.csv'):dets[r['scene'],r['frame']].append(r)
def hota(seq,events):
 ignored={(e['scene'],e['frame'],e['track_id']) for e in events if e.get('ignored',0)}
 results={};metric=HOTA({'PRINT_CONFIG':False})
 for s in dict.fromkeys(q[0] for q in seq):
  a=[(g,[x for x in p if (s,f,x['id']) not in ignored]) for ss,f,g,p,ig in seq if ss==s]
  gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in a for x in p))}
  data=dict(num_timesteps=len(a),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in a),num_tracker_dets=sum(len(p) for g,p in a),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in a],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in a],similarity_scores=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g],float).reshape(len(g),len(p)) for g,p in a])
  results[s]=metric.eval_sequence(data)
 combined=metric.combine_sequences(results)
 return {k:float(np.mean(combined[k])) for k in ['HOTA','DetA','AssA','LocA']}
# Independent standard HOTA analytical checks.
a=dict(id='a',class_id=2,box=[0,0,10,10]);b=dict(a,id=1);c=dict(a,id=2)
assert abs(hota([('s',0,[a],[b],[]),('s',1,[a],[b],[])],[])['HOTA']-1)<1e-9
assert abs(hota([('s',0,[a],[b],[]),('s',1,[a],[c],[])],[])['HOTA']-np.sqrt(.5))<1e-9
tests=selftest();tests['trackeval_perfect_and_switch']=True
(O/'synthetic_tests.json').write_text(json.dumps(tests,indent=2)+'\n')
variants=[('custom_2d','2d',.6,False),('metric_only','metric',.6,False),('hybrid','hybrid',.6,False),('hybrid_semantic','hybrid',.6,'semantic'),('hybrid_surface','hybrid',.6,'surface'),('hybrid_both','hybrid',.6,'both')]
config=dict(variants=variants,thresholds=dict(high=.25,low=.1,max_age_s=2,alpha=.6),input_hashes={str(p):sha(p) for p in [I/'frames.csv',I/'references.csv',I/'detections.csv',I/'frame_geometry.json',M/'measurements.csv',calpath]},metric_note='Standard TrackEval HOTA algorithm with same 0.5-IoU ignore prefilter as diagnostic IDF1; class-aware similarities; not official benchmark preprocessing. Smoke comparison only, no selection. All variants share lifecycle and image state; metric-only falls back on missing metric.')
(O/'config.json').write_text(json.dumps(config,indent=2)+'\n')
results={}
def assess(seq):
 d,events=evaluate(seq);d.update(hota(seq,events));return d,events
for name,mode,alpha,ctx in variants:
 t0=time.monotonic();rows=[];states=[];costs=[];seq=[];rawseq=[];scene=None
 for f in frames:
  key=f['scene'],f['frame'];g=geo[key]
  if key[0]!=scene:
   scene=key[0];tracker=Tracker(mode,alpha,context=ctx);origin=np.array(g['ego_pose']['translation'][:2]);tbase=int(f['timestamp_us'])
  rot=Quaternion(g['ego_pose']['rotation']).rotation_matrix@Quaternion(g['calibration']['rotation']).rotation_matrix
  obs=[]
  for r in dets[key]:
   d=obj(r,'detection_id');m=ms[key+(r['detection_id'],)];d.update(confidence=float(r['confidence']),metric=None,R=None,road_fraction=float(m['road_fraction']),surface_neighbor=int(m['surface_neighbor']))
   if int(m['valid']):d.update(metric=np.array([float(m['global_x']),float(m['global_y'])])-origin,R=getR(float(m['z']),rot))
   obs.append(d)
  out,st,co=tracker.step(obs,(int(f['timestamp_us'])-tbase)/1e6);p=[];pr=[]
  for tr,j,bb in out:
   d=obs[j];b=np.clip(bb,[0,0,0,0],[int(f['width']),int(f['height']),int(f['width']),int(f['height'])])
   if b[2]<=b[0] or b[3]<=b[1]:continue
   p.append(dict(id=tr.id,class_id=tr.cls,box=b));pr.append(dict(id=tr.id,class_id=tr.cls,box=d['box']))
   rows.append(dict(scene=scene,frame=f['frame'],timestamp_us=f['timestamp_us'],track_id=tr.id,detection_id=d['id'],class_id=tr.cls,confidence=d['confidence'],x1=b[0],y1=b[1],x2=b[2],y2=b[3],raw_x1=d['box'][0],raw_y1=d['box'][1],raw_x2=d['box'][2],raw_y2=d['box'][3],metric_x='' if tr.metric is None else tr.metric.x[0]+origin[0],metric_y='' if tr.metric is None else tr.metric.x[1]+origin[1]))
  for x in st:states.append(dict(scene=scene,frame=f['frame'],**{k:json.dumps(v) if isinstance(v,list) else v for k,v in x.items()}))
  for x in co:costs.append(dict(scene=scene,frame=f['frame'],detection_id=obs[x['det_index']]['id'],**x))
  gt=[obj(r,'instance_id') for r in refs[key] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[key] if r['status']!='eligible']
  seq.append((scene,int(f['frame']),gt,p,ig));rawseq.append((scene,int(f['frame']),gt,pr,ig))
 d,ev=assess(seq);rd,rev=assess(rawseq)
 results[name]=dict(filtered=d,raw_box=rd,elapsed_s=time.monotonic()-t0,track_rows=len(rows),low_confidence_outputs=sum(x['confidence']<.25 for x in rows))
 write(O/(name+'_tracks.csv'),rows);write(O/(name+'_states.csv'),states);write(O/(name+'_candidate_costs.csv'),costs);write(O/(name+'_events.csv'),ev);write(O/(name+'_raw_box_events.csv'),rev)
 print(name,json.dumps(results[name]),flush=True)
# Compute HOTA for both frozen library baseline outputs with same preprocessing.
B=R/'results/v2/phase4b_bytetrack_smoke'
for name in ['cadence_aware_4_frames','library_default_30_frames']:
 pp=collections.defaultdict(list)
 for r in read(B/(name+'_tracks.csv')):pp[r['scene'],r['frame']].append(obj(r,'track_id'))
 seq=[]
 for f in frames:
  k=f['scene'],f['frame'];g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible']
  seq.append((k[0],int(k[1]),g,pp[k],ig))
 d,ev=assess(seq);results['bytetrack_'+name]=dict(filtered=d)
 print('bytetrack_'+name,d,flush=True)
(O/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
write(O/'comparison.csv',[dict(variant=k,**v['filtered']) for k,v in results.items()])
print('DONE',flush=True)
