from pathlib import Path
import numpy as n
p=Path('/home/michael/DriveScene-phase8/results/v2')
for s in ['phase8G_transfer_data_test','phase8_G']:
 for x in (p/s).iterdir():
  if x.suffix =='.npz' and x.name in ['frozen_predictions.npz','trajectory.npz']:
   a=n.load(x)
   print(x.name,[(y,a[y].shape,str(a[y].dtype)) for y in a.files])
  if x.name in ('trajectory_index.csv','conditioned_propagated_ellipse_rows.csv','input_hashes.json','summary.json'):
   print(x.name)
   with x.open() as f:
    if x.suffix=='.csv':print(f.readline().strip()[:500]);print(f.readline().strip()[:500])
    elif x.name=='input_hashes.json' or s!='phase8_G':print(x.read_text()[:3000])
