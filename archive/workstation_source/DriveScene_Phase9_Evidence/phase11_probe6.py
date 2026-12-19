from pathlib import Path
import numpy as np,csv,json
h=Path('/home/michael')
p=h/'DriveScene-phase3/results/v2/phase3_independent_validation/scenes'
print('P3',[(q.name,q.is_dir()) for q in list(sorted(p.iterdir()))[:4]])
q=sorted(p.iterdir())[0]
if q.is_dir():print('contents',[(r.name,r.stat().st_size) for r in list(sorted(q.iterdir()))[:15]])
else: print('first',q.read_text()[:1500])
p=h/'DriveScene-phase7/results/v2/phase67_scaling_data_test'
for name in ['trajectory','velocity']:
 with np.load(p/(name+'.npz'),allow_pickle=False) as z:
  print(name,[(k,z[k].shape,str(z[k].dtype)) for k in z.files])
 with (p/(name+'_index.csv')).open() as f:r=csv.DictReader(f);print(r.fieldnames);print(next(r))
