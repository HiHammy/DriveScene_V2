from pathlib import Path
import json
for r,d,m in [('/home/michael/DriveScene-phase7','phase67_scaling_data_test','phase67_scaling_motion_test'),('/home/michael/DriveScene-phase8','phase8G_transfer_data_test','phase8G_transfer_motion_test')]:
 p=Path(r)/'results/v2'
 for x in [p/d/'source_manifest.csv',p/m/'measurement_rows.csv',p/m/'summary.json']:
  print(x)
  with x.open() as f:
   print(f.readline()[:1000] if x.suffix=='.csv' else f.read()[:1200])
  if x.name=='source_manifest.csv': print(x.read_text().splitlines()[1:3])
