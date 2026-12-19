from pathlib import Path
import json,csv
R=Path('/home/michael/DriveScene/results/v2')
for name in ['phase2_metric_depth_final_holdout/final_holdout_results.json','phase2_metric_depth_calibration/metric_calibration_results.json','phase2_metric_depth_monotonic/monotonic_calibration_results.json','phase2_metric_depth_residual_diagnostic/signed_residual_diagnostic.json']:
 p=R/name;print(name,p.read_text()[:4300])
p=Path('/home/michael/DriveScene-phase3/results/v2/segformer_b2_8k_recovery_verified_dev')
print('Phase1 summary', (p/'summary.csv').read_text())
print('per-image sample', (p/'per_image_lane_iou.csv').read_text()[:400])
for f in R.glob('phase2_*/**/*.csv'):
 if 'per_' in f.name or 'prediction' in f.name or 'evaluation' in f.name or 'metrics' in f.name:print(f.relative_to(R),f.stat().st_size)
