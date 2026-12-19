from pathlib import Path
p=Path('/home/michael/DriveScene-phase7')
print('scripts', [x.name for x in (p/'src/v2').glob('*phase7*')])
print('scripts scaled', [x.name for x in (p/'src/v2').glob('*phase67*')])
for n in ('phase67_scaling_confirmation','phase67_scaling_models','phase67_scaling_data_test','phase7_kinematic_test','phase7_temporal_test'):
 q=p/'results/v2'/n;print(n,[(f.name, f.stat().st_size) for f in q.iterdir() if f.is_file()][:25])
