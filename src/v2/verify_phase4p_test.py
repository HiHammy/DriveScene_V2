"""Audit stored 4P test predictions, no inference or retuning."""
from pathlib import Path
import csv,json,collections,hashlib
import numpy as np,motmetrics as mm
from trackeval.metrics import HOTA
from phase4_diagnostic_metrics import iou
R=Path(__file__).resolve().parents[2];V=R/'results/v2';O=V/'phase4p_audit';O.mkdir(exist_ok=True);I=V/'phase4p_test_cache';P=V/'phase4p_online_test'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def group(a,k):
 d=collections.defaultdict(list)
 for r in a:d[tuple(r[x] for x in k)].append(r)
 return d
def obj(r,k):return dict(id=r[k],cls=int(r['class_id']),box=[float(r[x]) for x in ['x1','y1','x2','y2']])
split=json.loads((R/'configs/v2/phase4p_frozen_split.json').read_text());names=[s['name'] for s in split['test']];summary=json.loads((P/'summary.json').read_text())
variants=[r['variant'] for r in summary['single']];cv=[r['variant'] for r in summary['cross']]
metric=HOTA({'PRINT_CONFIG':False});mapping={'gt':'num_objects','pred':'num_predictions','tp':'num_detections','fn':'num_misses','fp':'num_false_positives','id_switches':'num_switches','fragments':'num_fragmentations','idtp':'idtp','idfp':'idfp','idfn':'idfn','idf1':'idf1','mota':'mota'}
aud=[];diff=[];hotas=collections.defaultdict(dict);accs=collections.defaultdict(list);cross=collections.defaultdict(collections.Counter);classrows=[];duplicates=[]
for ix,s in enumerate(names):
 a=I/s;b=P/s
 for folder in [a,b,V/'phase4p_test_pairs'/s]:
  for f,h in json.loads((folder/'summary.json').read_text())['sha256'].items():assert sha(folder/f)==h
 fr=[r for r in read(a/'frames.csv') if r['camera']=='CAM_FRONT'];ref=group([r for r in read(a/'references.csv') if r['camera']=='CAM_FRONT' and r['status']=='eligible'],['frame']);tracks=group(read(b/'tracks.csv') if (b/'tracks.csv').exists() else [],['variant','frame']);ev=group(read(b/'events.csv') if (b/'events.csv').exists() else [],['variant','frame']);q=json.loads((b/'summary.json').read_text());grows=group(read(b/'global_ids.csv') if (b/'global_ids.csv').exists() else [],['variant']);links=group(read(b/'links.csv') if (b/'links.csv').exists() else [],['variant'])
 for n in variants:
  seq=[];ct=collections.Counter()
  for f in fr:
   k=f['frame'];g=[obj(r,'instance_id') for r in ref[(k,)]];ignore={r['track_id'] for r in ev[n,k] if r.get('ignored')=='1'};p=[obj(r,'track_id') for r in tracks[n,k] if r['track_id'] not in ignore];seq.append((g,p))
   cls={r['id']:r['cls'] for r in g}
   for r in ev[n,k]:
    if r['reference_id']:ct[cls[r['reference_id']],'gt']+=1;ct[cls[r['reference_id']],'tp']+=bool(r['track_id'])
  gi={v:i for i,v in enumerate(dict.fromkeys(r['id'] for g,p in seq for r in g))};pi={v:i for i,v in enumerate(dict.fromkeys(r['id'] for g,p in seq for r in p))}
  sim=[np.array([[iou(x['box'],y['box']) if x['cls']==y['cls'] else 0. for y in p] for x in g]).reshape(len(g),len(p)) for g,p in seq];gg=[np.array([gi[x['id']] for x in g],int) for g,p in seq];pp=[np.array([pi[x['id']] for x in p],int) for g,p in seq]
  h=metric.eval_sequence(dict(num_timesteps=len(seq),num_gt_ids=len(gi),num_tracker_ids=len(pi),num_gt_dets=sum(map(len,gg)),num_tracker_dets=sum(map(len,pp)),gt_ids=gg,tracker_ids=pp,similarity_scores=sim));hotas[n][s]=h
  acc=mm.MOTAccumulator(auto_id=True)
  for g,p,m in zip(gg,pp,sim):acc.update(g.tolist(),p.tolist(),np.where(m>=.5,1-m,np.nan))
  accs[n].append(acc);m=mm.metrics.create().compute(acc,metrics=list(mapping.values()),name='s').loc['s'];old=q['single'][n]['metrics'];hh=float(np.mean(h['HOTA']));assert abs(hh-float(np.mean(q['single'][n]['hota']['HOTA'])))<1e-9
  aud.append(dict(scene=s,variant=n,HOTA=hh,**{k:float(m[v]) if np.isfinite(m[v]) else '' for k,v in mapping.items()}))
  for k,v in mapping.items():
   z=float(m[v]);a0=old[k]
   if (a0 is None and np.isfinite(z)) or (a0 is not None and (not np.isfinite(z) or abs(z-a0)>1e-9)):diff.append(dict(scene=s,variant=n,metric=k,original=a0,independent=z if np.isfinite(z) else ''))
  for cl in {k[0] for k in ct}:classrows.append(dict(scene=s,variant=n,class_id=cl,gt=ct[cl,'gt'],tp=ct[cl,'tp']))
 for n in cv:
  rows=grows[(n,)];g=collections.defaultdict(dict)
  for r in rows:
   if r['reference_id']:g[int(r['frame']),r['reference_id']][r['camera']]=r['global_id']
  over=[x for x in g.values() if len(x)==2];hand=[]
  for (i,refid),aa in g.items():
   bb=g.get((i+1,refid),{})
   if len(aa)==len(bb)==1 and set(aa).isdisjoint(bb):hand.append(int(next(iter(aa.values()))==next(iter(bb.values()))))
  groups=group(rows,['frame','camera','global_id']);du=sum(len(z)-1 for z in groups.values() if len(z)>1)
  for k,z in groups.items():
   if len(z)>1:duplicates.append(dict(scene=s,variant=n,frame=k[0],camera=k[1],global_id=k[2],local_ids=';'.join(r['local_id'] for r in z),reference_ids=';'.join(r['reference_id'] for r in z)))
  d=dict(shared=sum(len(set(x.values()))==1 for x in over),overlap_opportunities=len(over),handoff_correct=sum(hand),handoff_opportunities=len(hand),duplicates=du)
  for kind in ['overlap','handoff']:
   c=collections.Counter(int(r['label']) for r in links[(n,)] if r['accepted']=='1' and r['kind']==kind)
   for k,v in [('same',1),('different',0),('unknown',-1)]:d[kind+'_'+k]=c[v]
  assert d==q['cross'][n],(s,n,d,q['cross'][n]);cross[n].update(d)
 if (ix+1)%10==0:print('AUDIT',ix+1,'/',len(names),flush=True)
rows=[]
for n in variants:
 m=mm.metrics.create().compute_many(accs[n],metrics=list(mapping.values()),generate_overall=True).loc['OVERALL'];h=metric.combine_sequences(hotas[n]);d=dict(variant=n,**{k:float(m[v]) for k,v in mapping.items()},**{k:float(np.mean(h[k])) for k in ['HOTA','DetA','AssA','LocA']})
 old=next(r for r in summary['single'] if r['variant']==n);assert abs(d['HOTA']-old['HOTA'])<1e-9;rows.append(d)
for n,c in cross.items():
 old=next(r for r in summary['cross'] if r['variant']==n);assert all(old[k]==v for k,v in c.items())
logs=collections.defaultdict(list)
for s in split['test']:logs[s['log_token']].append(s['name'])
a={s:float(np.mean(hotas['small_full'][s]['HOTA'])-np.mean(hotas['ds_track_a'][s]['HOTA'])) for s in names};arr=np.array([np.mean([a[s] for s in ss]) for ss in logs.values()]);rng=np.random.default_rng(42);boot=arr[rng.integers(0,len(arr),(10000,len(arr)))].mean(1)
write(O/'verified_test_single.csv',rows);write(O/'scene_metrics.csv',aud);write(O/'metric_differences.csv',diff);write(O/'class_counts.csv',classrows);write(O/'duplicate_events.csv',duplicates);write(O/'verified_test_cross.csv',[dict(variant=n,**c) for n,c in cross.items()])
out=dict(scenes=len(names),single_scene_packets=len(aud),cross_scene_packets=len(names)*len(cv),difference_fields=len(diff),difference_types=dict(collections.Counter(r['metric'] for r in diff)),bootstrap=dict(logs=len(arr),log_macro_mean=float(arr.mean()),ci95=np.quantile(boot,[.025,.975]).tolist(),wins=sum(x>1e-12 for x in a.values()),ties=sum(abs(x)<=1e-12 for x in a.values()),losses=sum(x< -1e-12 for x in a.values())),scope='Recomputed TrackEval HOTA from stored predictions; independent motmetrics with stored ignore exclusions; cross counts recomputed from global rows and link logs; no retraining. Does not independently rederive projected ground truth or ignore decisions.')
(O/'summary.json').write_text(json.dumps(out,indent=2)+'\n');print('AUDIT COMPLETE',json.dumps(out),flush=True)
