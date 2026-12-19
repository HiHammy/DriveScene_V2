from pathlib import Path
import json,csv,collections,numpy as np
R=Path('/home/michael/DriveScene-phase7'); V=R/'results/v2'
for p in [V/'phase67_scaling_geometry_train/feature_schema.json',V/'phase67_scaling_actor_train/scene-0199/actors_gap0.csv',V/'phase67_scaling_motion_train/frame_timing.csv',V/'phase67_scaling_motion_train/measurement_rows.csv',V/'phase67_scaling_data_train/trajectory_index.csv',V/'phase67_scaling_data_train/eligibility.csv']:
 print(p, p.read_text()[:1800] if p.suffix=='.json' else ''.join(p.open().readlines()[:2]))
for part in ['train','development']:
 d=V/f'phase67_scaling_data_{part}'; t=np.load(d/'trajectory.npz');v=np.load(d/'velocity.npz');p=np.load(V/'phase67_scaling_models'/('train_oof_predictions.npz' if part=='train' else 'development_predictions_194.npz'))
 print(part,'velocity',[(k,v[k].shape) for k in v.files]);print('pred',[(k,p[k].shape) for k in p.files]);print('time',np.min(t['query_times'],axis=0),np.max(t['query_times'],axis=0)); print('anchor',t['anchor'][0],t['rotation'][0],t['reference'][0],p['cv_hgb'][0]);print('finite',np.isfinite(t['reference']).all((1,2)).sum(),np.isfinite(v['Y']).all(1).sum())
print('split configs')
for f in (R/'configs/v2').glob('*split*.json'):
 j=json.loads(f.read_text()); print(f.name,[(k,len(v) if isinstance(v,(list,dict)) else str(v)[:40]) for k,v in j.items()])
print('metadata',[(p.name,p.stat().st_size) for p in (R.parent/'datasets/nuscenes_trainval/v1.0-trainval').glob('*.json')])
print('actor dir',list((V/'phase67_scaling_actor_train/scene-0199').iterdir()))
