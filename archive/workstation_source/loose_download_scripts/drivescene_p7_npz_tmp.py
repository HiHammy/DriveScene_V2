from pathlib import Path
import numpy as np, csv,json
R=Path('/home/michael/DriveScene-phase7'); V=R/'results/v2'
import matplotlib; print('mpl',matplotlib.__version__)
for p in [V/'phase67_scaling_data_test/trajectory.npz',V/'phase67_scaling_confirmation/predictions.npz']:
 a=np.load(p); print(str(p),[(k,a[k].shape,str(a[k].dtype)) for k in a.files])
p=V/'phase67_scaling_data_test/trajectory_index.csv'; print(p.open().readline())
for p in [V/'phase67_scaling_motion_test/frame_timing.csv', V/'phase67_scaling_data_test/source_manifest.csv']:
 print(p, p.open().readline(),p.open().readlines()[1][:400])
for d in V.glob('phase67_scaling*'):
 if d.is_dir():print(d.name)
a=R/'docs/V2/artifacts/phase67_scaling/learning_curve_trajectory.csv'
r=list(csv.DictReader(a.open()))
print('CURVES')
for x in r:
 if x['partition']=='development' and float(x['horizon_s'])==3 and x['group']=='all' and x['method'] in ('cv_hgb','lstm','gru','mlp','blend'):print(x['size'],x['method'],round(float(x['displacement_ade_m']),5),round(float(x['displacement_fde_m']),5))
print('selection',list((V/'phase67_scaling_train').glob('*selection*')))
