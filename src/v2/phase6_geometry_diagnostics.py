"""Summarize frozen geometry estimator errors on training OOF and development.
No new fits, no model or threshold change.
"""
from pathlib import Path
import csv,collections,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';O=V/'phase6_geometry_diagnostics';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
out=[];scenes=[]
for co in ['train','development']:
 root=V/('phase6_geometry_'+co);raw={(r['scene'],r['frame'],r['id']):r for r in read(V/('phase6_motion_'+co)/'measurement_rows.csv')}
 rs=[r for r in read(root/'predictions.csv') if r['reference_valid']=='1' and r['method'] in ['zero','cv_kf','hgb_l1']]
 for method in ['zero','cv_kf','hgb_l1']:
  a=[r for r in rs if r['method']==method];groups=collections.defaultdict(list)
  for r in a:
   x=raw[r['scene'],r['frame'],r['id']];ran=float(x['ego_range_m']);n=int(x['history_count'])
   for k in ['all','class_'+x['cls'],'range_<10' if ran<10 else 'range_10_to_30' if ran<30 else 'range_30_plus','history_2' if n==2 else 'history_3plus','same_prior_reference' if x['prev_reference_same']=='1' else 'other_prior_reference']:
    groups[k].append(float(r['vector_error_mps']))
  for k,v in sorted(groups.items()):out.append(dict(cohort=co,method=method,group=k,n=len(v),mean_error_mps=float(np.mean(v)),rmse_mps=float(np.sqrt(np.mean(np.square(v))))))
  for scene in sorted({r['scene'] for r in a}):
   vv=[float(r['vector_error_mps']) for r in a if r['scene']==scene]
   scenes.append(dict(cohort=co,method=method,scene=scene,n=len(vv),mean_error_mps=float(np.mean(vv))))
write(O/'stratified_metrics.csv',out);write(O/'scene_metrics.csv',scenes)
for r in out:
 if r['cohort']=='development' and r['method']=='hgb_l1' and r['group'].startswith('range'):print(r)
q=dict(scope='Post-freeze diagnostic only; training OOF and development. Not used for tuning. No final test accessed by script.',files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in O.iterdir()})
(O/'summary.json').write_text(json.dumps(q,indent=2)+'\n')
