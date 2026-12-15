"""Measure training-derived empirical metric error bounds on development cohorts."""
from pathlib import Path
import csv,json,numpy as np
R=Path('/home/michael/DriveScene-phase4');O=R/'results/v2/phase4_iteration2_expanded'
with (O/'detection_labels.csv').open() as f:rows=list(csv.DictReader(f))
rr=[]
for r in rows:
 if r['center_residual_x']=='':continue
 rr.append(dict(scene=r['scene'],frame=r['frame'],detection_id=r['detection_id'],cohort=r['cohort'],z=float(r['pred_z']),error=np.hypot(float(r['center_residual_x']),float(r['center_residual_y']))))
edges=[0,10,20,40,60,1000];out=[]
for lo,hi in zip(edges,edges[1:]):
 t=np.array([x['error'] for x in rr if x['cohort']=='train' and lo<=x['z']<hi]);assert len(t)>=20
 bound=float(np.quantile(t,.9,method='higher'))
 for c in ['train','development','fresh_development']:
  a=np.array([x['error'] for x in rr if x['cohort']==c and lo<=x['z']<hi])
  out.append(dict(range_lo=lo,range_hi=hi,cohort=c,n=len(a),training_p90_bound_m=bound,coverage=float(np.mean(a<=bound)) if len(a) else '',median_error_m=float(np.median(a)) if len(a) else '',rmse_m=float(np.sqrt(np.mean(a*a))) if len(a) else ''))
with (O/'metric_reliability_coverage.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
with (O/'metric_reliability_residuals.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rr[0]),lineterminator='\n');w.writeheader();w.writerows(rr)
print('Metric error bounds and empirical coverage',json.dumps(out),flush=True)
