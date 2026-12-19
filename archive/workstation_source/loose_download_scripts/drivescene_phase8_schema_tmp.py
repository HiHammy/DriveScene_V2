from pathlib import Path
import json,csv,numpy as np
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2'
for n in ['phase67_scaling_split.json','phase7_frozen_split.json']:
 z=json.loads((R/'configs/v2'/n).read_text());print(n,[(k,len(v) if isinstance(v,(dict,list)) else str(v)[:400]) for k,v in z.items()])
 for k,v in z.items():
  if 'log' in k or 'unused' in k: print(k,str(v)[:1800])
for x in ['train','development']:
 p=V/f'phase67_scaling_data_{x}';a=np.load(p/'trajectory.npz');u=np.load(p/'velocity.npz')
 print(x,'velocity keys',[(k,u[k].shape) for k in u.files]);print((p/'velocity_index.csv').open().readline())
 idx=list(csv.DictReader((p/'trajectory_index.csv').open()));print('logs',[(log,sum(z['log']==log and z['reference_valid']=='1' for z in idx)) for log in sorted({z['log'] for z in idx})])
 print('X finite',np.isfinite(a['X']).mean(), 'query minmax',a['query_times'].min(),a['query_times'].max())
for p in [R/'src/v2/phase67_scaling_data.py',R/'src/v2/phase7_temporal_train.py',R/'src/v2/phase67_scaling_models.py']:
 print(p.name)
 for i,l in enumerate(p.read_text().splitlines(),1):
  if any(k in l for k in ['FEATURE_NAMES','feature_names','sigma_proxy','reference_valid','fit_velocity','velocity_index','def load','def predict']): print(i,l[:250])
print('timing header',(V/'phase67_scaling_motion_train/frame_timing.csv').open().readline())
