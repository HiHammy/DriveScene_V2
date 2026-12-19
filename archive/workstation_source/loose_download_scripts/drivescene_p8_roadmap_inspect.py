from pathlib import Path
import json,csv
R=Path('/home/michael/DriveScene-phase7');C=R/'configs/v2';V=R/'results/v2'
p=C/'phase67_scaling_split.json';z=json.loads(p.read_text())
print('split fields',list(z))
for k,v in z.items():
 print(k, (list(v)[:12] if isinstance(v,dict) else str(v)[:900]), 'len',len(v) if isinstance(v,(list,dict)) else '')
print('phase8 paths',list((R/'docs/V2').glob('*phase8*')),list((R/'src/v2').glob('*phase8*')))
for p in [V/'phase67_scaling_motion_train/frame_timing.csv', V/'phase67_scaling_motion_train/motion_rows.csv',V/'phase67_scaling_data_train/velocity_index.csv']:
 print(p.name,p.open().readline().strip())
for root in [V/'phase67_scaling_data_train',V/'phase67_scaling_data_development']:
 print(root.name,(root/'summary.json').read_text()[:2200])
