from pathlib import Path
import fitz,json,csv
import numpy as np
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2'
for i,pg in enumerate(fitz.open(R/'docs/V2/DriveScene_v2_Assignment.pdf')):
 t=pg.get_text()
 if i!=9 and any(x in t.lower() for x in ['time-to-collision','path conflict','uncertainty propagation','collision probability','ttc']):
  print('PAGE',i+1,t[:7000])
for x in ['phase67_scaling_models','phase67_scaling_data_train','phase67_scaling_data_development','phase67_scaling_motion_train']:
 p=V/x; print(x,[(z.name,z.stat().st_size) for z in p.iterdir()][:65])
for p in (V/'phase67_scaling_models').rglob('*.npz'):
 print('NPZ',str(p.relative_to(V)),[(k,a.shape) for k,a in np.load(p).items()])
for x in ['train','development']:
 p=V/f'phase67_scaling_data_{x}'
 a=np.load(p/'trajectory.npz');print(x,'trajectory',[(k,a[k].shape,str(a[k].dtype)) for k in a.files])
 print('index', (p/'trajectory_index.csv').open().readline());print('row',(p/'trajectory_index.csv').open().readlines()[1][:600])
print('motion', (V/'phase67_scaling_motion_train/measurement_rows.csv').open().readline())
print('split configs', [p.name for p in (R/'configs/v2').glob('*split*')])
