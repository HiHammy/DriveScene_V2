from pathlib import Path
import json,subprocess
B=Path('/mnt/c/Users/Michael/Downloads')
A=B/'DriveScene_Phase11_Audit'; X=B/'DriveScene_Phase9_Evidence'/'9X'; R=Path('/home/michael/DriveScene-phase9')
print('portable:',[p.name for p in (A/'portable_metric_reproduction').iterdir()])
print('visual:',[p.name for p in (A/'11A/failure_visual_review').iterdir()])
q=X/'collection/attempts/fresh_occlusion_reappearance_02_challenge_partial_1797527319966735300'
print('attempt:',[p.name for p in q.iterdir()]);print('summary:',json.loads((q/'summary.json').read_text()).keys())
for p in (R/'src/v2').glob('phase9_X*.py'):
 for i,line in enumerate(p.read_text().splitlines()):
  if any(k in line for k in ['reference_gate','integrity.csv','audit.json','promotion','fresh_gate']):
   print(p.name,i+1,line[:300])
print('capture spec file', (B/'DriveScene_Phase9_Preparation/phase9_X_capture.py').stat().st_size)
print('repair manifest present:', (X/'collection/infrastructure_repair.json').exists())
print('fresh prediction directories:', (X/'adapted/9C/holdout').exists(), (X/'original/9C/holdout').exists())
