from pathlib import Path
import json,csv
h=Path('/home/michael');r=h/'DriveScene-phase3';v=r/'results/v2/phase3_independent_validation';w=h/'DriveScene-phase7'
for p in [v/'provenance.json',v/'summary.json',h/'DriveScene/results/v2/phase2_metric_depth_final_holdout/final_holdout_results.json',w/'results/v2/phase67_scaling_test_cache/scene-0366/summary.json']:
 z=json.loads(p.read_text()); print(p, str(z)[:5000])
for p in [v/'frames',v/'scenes',v/'reviews',r/'results/v2/segformer_b2_8k_recovery_verified_dev/visualizations',r/'data',h/'DriveScene/data']:
 print(p,[(x.name,x.is_dir()) for x in list(p.iterdir())[:10]] if p.exists() else 'absent')
 for x in list(p.iterdir())[:1] if p.exists() else []:
  if x.is_dir(): print('sub',[(z.name,z.is_dir()) for z in list(x.iterdir())[:10]])
print('P3 model files',list((r/'models/v2').glob('*')))
print('A6 export velocity source');s=(w/'src/v2/export_phase6_scaling_review.py').read_text();print('\n'.join(x for x in s.splitlines() if 'old_velocity' in x or 'new_velocity' in x or 'target_x' in x or 'rotation' in x))
