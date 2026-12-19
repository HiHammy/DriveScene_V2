import numpy as n
from pathlib import Path
p=Path('/home/michael/DriveScene-phase7/results/v2')
a=n.load(p/'phase67_scaling_data_test/trajectory.npz')
b=n.load(p/'phase67_scaling_confirmation/predictions.npz')
print([(x,a[x].shape,str(a[x].dtype)) for x in a.files])
print([(x,b[x].shape,str(b[x].dtype)) for x in b.files])
print((p/'phase67_scaling_data_test/trajectory_index.csv').read_text().splitlines()[:4])
print((p/'phase67_scaling_data_test/summary.json').read_text())
print((p/'phase67_scaling_confirmation/trajectory_metrics.csv').read_text().splitlines()[:3])
