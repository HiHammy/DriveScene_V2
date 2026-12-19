from pathlib import Path
import json
r=Path('/home/michael/DriveScene/results/v2')
for n in ('phase2_metric_depth_final_holdout','phase2_metric_depth_eval','phase2_relative_depth_eval','phase2_metric_depth_calibration','phase2_metric_depth_monotonic','phase2_metric_depth_head_finetune_run2','phase2_metric_depth_residual_diagnostic'):
 p=r/n;print('\n',n)
 for f in sorted(p.iterdir()):
  if f.is_file():
   print(f.name,f.stat().st_size)
   if f.suffix=='.csv':
    with f.open() as h: print(h.readline().strip()[:450])
   if f.name=='summary.json': print(f.read_text()[:3500])
p=Path('/home/michael/DriveScene-phase3/results/v2')
for f in (p/'segformer_b2_8k_recovery_verified_dev').iterdir():
 if f.is_file():print('recovery',f.name,f.stat().st_size, f.open().readline()[:300] if f.suffix=='.csv' else '')
