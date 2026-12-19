from pathlib import Path
import json,csv,collections
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2'
for n in ['phase67_scaling_motion_train/frame_timing.csv','phase67_scaling_motion_train/measurement_rows.csv']:
 p=V/n
 with p.open() as f:
  rd=csv.DictReader(f);ct=collections.Counter(r['scene'] for r in rd)
 print(n,len(ct), 'dev sample',ct['scene-0517'],'train',ct['scene-0199'])
for n in ['phase4_split.json','phase4p_frozen_split.json','phase4_crossview_confirmation_split.json','phase4_iteration2_split.json']:
 z=json.loads((R/'configs/v2'/n).read_text())
 for k in z:
  if any(x in k for x in ['holdout','test','confirmation']):
   print(n,k,str(z[k])[:350])
for p in [R/'src/v2/phase67_scaling_data.py',R/'src/v2/phase67_scaling_models.py',R/'src/v2/phase67_scaling_motion_train.py']:
 if p.exists():
  print('SOURCE',p.name)
  for i,l in enumerate(p.read_text().splitlines()):
   if any(x in l for x in ['ego_vx','ego_vy','frame_timing','cv_hgb','anchor=','rotation','reference_anchor','def load']):print(i+1,l[:250])
print('available source files',[x.name for x in (R/'src/v2').glob('phase67*')])
