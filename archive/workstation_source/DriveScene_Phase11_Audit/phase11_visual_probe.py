from pathlib import Path
import csv
h=Path('/home/michael')
for i,n in [(6,'phase6_test_cache'),(7,'phase67_scaling_test_cache'),(8,'phase8G_transfer_test_cache')]:
 p=h/f'DriveScene-phase{i}/results/v2'/n
 q=next(p.glob('*/frames.csv'));print(i,q)
 with q.open() as f:r=csv.DictReader(f);print(r.fieldnames);print(next(r))
p=h/'DriveScene-phase3/results/v2/phase3_independent_validation'
print('frame dirs',list(sorted((p/'frames').iterdir()))[:3]);print('review dirs',list(sorted((p/'reviews').iterdir()))[:3])
