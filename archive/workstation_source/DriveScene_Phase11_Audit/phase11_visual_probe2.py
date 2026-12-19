from pathlib import Path
import numpy as np,csv
h=Path('/home/michael')
p=h/'DriveScene-phase3/results/v2/phase3_independent_validation/frames'
with np.load(next(p.glob('*.npz')),allow_pickle=False) as z:print([(k,z[k].shape,str(z[k].dtype)) for k in z.files])
q=next((h/'DriveScene-phase6/results/v2/phase6_test_cache').glob('*/frames.csv'))
with q.open() as f:r=next(csv.DictReader(f))
d=h/'datasets/nuscenes_trainval';print('image path exists', (d/r['image']).exists(),(d/'v1.0-trainval'/r['image']).exists())
