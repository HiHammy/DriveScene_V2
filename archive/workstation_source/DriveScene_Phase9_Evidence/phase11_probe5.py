import json,csv
from pathlib import Path
x=json.loads(Path('/home/michael/DriveScene-phase3/results/v2/phase3_independent_validation/summary.json').read_text())
print('first per scene',next(iter(x['per_scene'].items()))[0],list(next(iter(x['per_scene'].values())).keys()))
print('variant keys',list(x['variants']['surface_1'].keys()))
for i,f in [(7,'phase67_scaling_confirmation/paired_log_bootstrap.csv'),(8,'phase8_G/8G_log_cluster_coverage.csv')]:
 p=Path(f'/home/michael/DriveScene-phase{i}/results/v2')/f
 with p.open() as h:
  r=csv.DictReader(h);print(f,r.fieldnames);print(next(r))
