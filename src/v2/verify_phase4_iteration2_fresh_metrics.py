"""Independent motmetrics cross-check of the fresh development confirmation."""
from pathlib import Path
import csv,json,collections
import numpy as np,motmetrics as mm
from phase4_diagnostic_metrics import iou
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4_iteration2_expanded';I=O/'combined_inputs';C=O/'fresh_development_confirmation'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
split=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text());names={x['name'] for x in split['fresh_development']}
frames=collections.defaultdict(list)
for f in read(I/'frames.csv'):
 if f['scene'] in names:frames[f['scene']].append(f)
refs=group(read(I/'references.csv'));summary=json.loads((C/'summary.json').read_text());result={}
for label,v in summary.items():
 tracks=group(read(C/(label+'_tracks.csv')));events=read(C/(label+'_events.csv'));ignore={(r['scene'],r['frame'],r['track_id']) for r in events if r.get('ignored')=='1'}
 metrics=['num_objects','num_predictions','num_detections','num_misses','num_false_positives','num_switches','num_fragmentations','idtp','idfp','idfn','idf1','mota'];accs=[];diff={}
 for scene,fs in frames.items():
  ac=mm.MOTAccumulator(auto_id=True);gm={};pm={}
  for f in fs:
   k=scene,f['frame'];g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];p=[obj(r,'track_id') for r in tracks[k] if (scene,f['frame'],r['track_id']) not in ignore]
   for a in g:gm.setdefault(a['id'],len(gm))
   for a in p:pm.setdefault(a['id'],len(pm))
   a=np.array([[iou(x['box'],y['box']) if x['class_id']==y['class_id'] else 0. for y in p] for x in g]).reshape(len(g),len(p));ac.update([gm[x['id']] for x in g],[pm[x['id']] for x in p],np.where(a>=.5,1-a,np.nan))
  m=mm.metrics.create().compute(ac,metrics=metrics,name='s').loc['s'];accs.append(ac)
  q=v['scenes'][scene];mapping={'gt':'num_objects','pred':'num_predictions','tp':'num_detections','fn':'num_misses','fp':'num_false_positives','id_switches':'num_switches','fragments':'num_fragmentations','idtp':'idtp','idfp':'idfp','idfn':'idfn','idf1':'idf1','mota':'mota'}
  d={k:[q[k],float(m[a])] for k,a in mapping.items() if q[k] is not None and np.isfinite(m[a]) and abs(q[k]-m[a])>1e-9}
  if d:diff[scene]=d
 tab=mm.metrics.create().compute_many(accs,metrics=metrics,generate_overall=True).loc['OVERALL']
 result[label]=dict(motmetrics={k:float(z) if np.isfinite(z) else None for k,z in tab.items()},differences=diff)
 print(label,result[label],flush=True)
(O/'fresh_development_motmetrics_crosscheck.json').write_text(json.dumps(result,indent=2)+'\n')
