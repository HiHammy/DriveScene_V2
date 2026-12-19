from pathlib import Path
import csv,json,numpy as np
h=Path('/home/michael')
for i,f,k in [(6,'phase6_geometry_test/predictions.csv','method'),(5,'phase5_final_audit/verified_actor_scene_metrics.csv','variant'),(4,'phase4p_audit/scene_metrics.csv','variant'),(7,'phase67_scaling_confirmation/trajectory_metrics.csv','method'),(7,'phase67_scaling_confirmation/velocity_metrics.csv','method')]:
 with (h/f'DriveScene-phase{i}/results/v2'/f).open() as g:print(i,f,sorted({r[k] for r in csv.DictReader(g)}))
x=json.loads((h/'DriveScene-phase3/results/v2/phase3_independent_validation/summary.json').read_text())
print('P3 example',json.dumps(next(iter(x['per_scene'].values())))[:2200])
p=h/'DriveScene-phase7/results/v2/phase67_scaling_confirmation/predictions.npz'
with np.load(p,allow_pickle=False) as z:
 print('P7 arrays:',[(k,z[k].shape,str(z[k].dtype)) for k in z.files])
