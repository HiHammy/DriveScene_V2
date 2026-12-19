from pathlib import Path
import csv,json
h=Path('/home/michael');r=h/'DriveScene-phase7'
for root in [h/'DriveScene',h/'DriveScene-phase3',r]:
 print('\nROOT',root)
 print('scripts', [p.name for p in (root/'src/v2').glob('*.py') if any(x in p.name for x in ['segformer','depth','phase2','phase6_scaling'])][:75])
 for n in ['phase2_metric_depth_final_holdout','phase2_object_metric_xyz','segformer_b2_8k_recovery_verified_dev','phase3_trainval_preparation','phase3_independent_validation']:
  p=root/'results/v2'/n
  if p.exists():print(n,[x.name for x in p.iterdir()][:35])
for p in [r/'results/v2/phase67_scaling_data_test/velocity_index.csv',r/'results/v2/phase67_scaling_motion_test/measurement_rows.csv',r/'results/v2/phase67_scaling_test_cache/scene-0366/frames.csv',r/'docs/V2/artifacts/phase67_scaling/phase6_review/plot_sources/camera_cases.csv']:
 print(p.name,p.open().readline().strip(),p.open().readlines()[1][:450])
import numpy as np
for p in [r/'results/v2/phase67_scaling_confirmation/predictions.npz',r/'results/v2/phase67_scaling_data_test/velocity.npz']:
 a=np.load(p);print(p.name,[(k,a[k].shape) for k in a.files])
print('datasets',[p.name for p in h.glob('*/data*')][:40])
