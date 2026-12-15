from pathlib import Path
import csv,json,collections,hashlib
import numpy as np
import motmetrics as mm
from trackeval.metrics import HOTA
from phase4_diagnostic_metrics import evaluate,iou
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';I=V/'phase4_iteration3_final_holdout_cache';O=V/'phase4_iteration3_verification'
O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def group(rr):
 g=collections.defaultdict(list)
 for r in rr:g[r['scene'],r['frame']].append(r)
 return g
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
frames=read(I/'frames.csv');refs=group(read(I/'references.csv'));ds=group(read(I/'detections.csv'));labels=read(I/'detection_labels.csv');em=np.load(I/'appearance_embeddings.npy')
assert len(frames)==803 and len(labels)==len(em)==5613 and em.shape==(5613,512) and np.isfinite(em).all()
assert len({(r['scene'],r['frame'],r['detection_id']) for r in labels})==5613
assert sorted(int(r['embedding_index']) for r in labels)==list(range(5613))
for r in frames:assert sha(Path('/home/michael/datasets/nuscenes_trainval')/r['image'])==r['sha256']
print('803 original image hashes and 5613 embeddings verified',flush=True)
metric=HOTA({'PRINT_CONFIG':False})
mapping={'gt':'num_objects','pred':'num_predictions','tp':'num_detections','fn':'num_misses','fp':'num_false_positives','id_switches':'num_switches','fragments':'num_fragmentations','idtp':'idtp','idfp':'idfp','idfn':'idfn','idf1':'idf1','mota':'mota'}
rows=[];diff=[];sceneout=[];allscene={}
for folder in ['phase4_iteration3_final_holdout','phase4_iteration3_final_baselines']:
 root=V/folder;j=json.loads((root/'summary.json').read_text());j=j.get('variants',j)
 for name,record in j.items():
  tracks=group(read(root/(name+'_tracks.csv')));ev=read(root/(name+'_events.csv'));ignore={(r['scene'],r['frame'],r['track_id']) for r in ev if r.get('ignored')=='1'}
  scenes=collections.defaultdict(list);c=collections.Counter()
  for r in ev:
   if r['reference_id'] and r['track_id']:c['tp']+=1
   elif r['reference_id']:c['fn']+=1
   elif r.get('ignored')=='1':c['ignored_predictions']+=1
   else:c['fp']+=1
   c['id_switches']+=int(r['id_switch'] or 0);c['fragments']+=int(r['fragment'] or 0)
  assert all(record['aggregate'][k]==c[k] for k in ['tp','fp','fn','ignored_predictions','id_switches','fragments'])
  for f in frames:
   k=f['scene'],f['frame'];g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];p=[]
   for r in tracks[k]:
    if (k[0],k[1],r['track_id']) in ignore:continue
    p.append(obj(r,'track_id'))
   assert len({a['id'] for a in p})==len(p)
   scenes[k[0]].append((g,p))
  accs=[];hotas={};allscene[name]={}
  for scene,seq in scenes.items():
   gi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in seq for x in g))};pi={v:i for i,v in enumerate(dict.fromkeys(x['id'] for g,p in seq for x in p))}
   sim=[np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g]).reshape(len(g),len(p)) for g,p in seq]
   data=dict(num_timesteps=len(seq),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(len(g) for g,p in seq),num_tracker_dets=sum(len(p) for g,p in seq),gt_ids=[np.array([gi[x['id']] for x in g],int) for g,p in seq],tracker_ids=[np.array([pi[x['id']] for x in p],int) for g,p in seq],similarity_scores=sim)
   h=metric.eval_sequence(data);hotas[scene]=h
   acc=mm.MOTAccumulator(auto_id=True)
   for a,b,m in zip(data['gt_ids'],data['tracker_ids'],sim):acc.update(a.tolist(),b.tolist(),np.where(m>=.5,1-m,np.nan))
   accs.append(acc)
   m=mm.metrics.create().compute(acc,metrics=list(mapping.values()),name='s').loc['s']
   d=record['scenes'][scene];hh=float(np.mean(h['HOTA']));assert abs(hh-d['HOTA'])<1e-9
   allscene[name][scene]=hh
   sceneout.append(dict(variant=name,scene=scene,HOTA=hh,**{k:float(m[v]) if np.isfinite(m[v]) else '' for k,v in mapping.items()}))
   for k,v in mapping.items():
    a=d[k];b=float(m[v])
    if a is None and not np.isfinite(b):continue
    if a is None or not np.isfinite(b) or abs(a-b)>1e-9:diff.append(dict(variant=name,scene=scene,metric=k,diagnostic=a,motmetrics=b if np.isfinite(b) else ''))
  m=mm.metrics.create().compute_many(accs,metrics=list(mapping.values()),generate_overall=True).loc['OVERALL']
  h=metric.combine_sequences(hotas);a=record['aggregate']
  assert abs(float(np.mean(h['HOTA']))-a['HOTA'])<1e-9
  rows.append(dict(variant=name,**{k:float(m[v]) for k,v in mapping.items()},**{k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']}))
  print(name,'verified',rows[-1],flush=True)
write(O/'verified_comparison.csv',rows);write(O/'scene_metrics.csv',sceneout)
if diff:write(O/'metric_differences.csv',diff)
cfg=json.loads((R/'configs/v2/phase4_iteration3_final_selection.json').read_text());logs=collections.defaultdict(list)
for s in cfg['holdout']:logs[s['log_token']].append(s['name'])
rng=np.random.default_rng(42);out={}
for b in ['classical_raw','classical_filtered','bytetrack_4_high040','ocsort','botsort_resnet_gmc']:
 d={s:allscene['gmc_appearance_raw'][s]-allscene[b][s] for s in allscene[b]};a=np.array([np.mean([d[s] for s in ss]) for ss in logs.values()]);boot=a[rng.integers(0,len(a),(10000,len(a)))].mean(1)
 out[b]=dict(logs=len(a),log_macro_mean=float(a.mean()),ci95=np.quantile(boot,[.025,.975]).tolist(),scene_wins=sum(v>1e-12 for v in d.values()),scene_ties=sum(abs(v)<=1e-12 for v in d.values()),scene_losses=sum(v< -1e-12 for v in d.values()))
(O/'summary.json').write_text(json.dumps(dict(frames=803,embeddings=5613,scene_variant_packets=len(sceneout),difference_fields=len(diff),comparison=rows,paired_log_bootstrap=out,scope='Independent motmetrics using original ignore exclusions; recomputed TrackEval HOTA using class-compatible projected box similarities. No model inference or tuning.'),indent=2)+'\n')
print('AUDIT COMPLETE',len(sceneout),'packets',len(diff),'differences',out,flush=True)
