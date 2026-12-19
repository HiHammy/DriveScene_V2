from pathlib import Path
import fitz,json,csv
R=Path('/home/michael/DriveScene-phase7')
p=R/'docs/V2/DriveScene_v2_Assignment.pdf'
for i,pg in enumerate(fitz.open(p)):
 t=pg.get_text()
 if 'Phase 8' in t or 'PHASE 8' in t:
  print('ASSIGNMENT PAGE',i+1,t[:10000])
print('CONFIG')
for n in ['phase67_scaling_disposition.json','phase67_scaling_model_protocol.json','phase7_research_disposition.json']:
 p=R/'configs/v2'/n
 if p.exists(): print(n,p.read_text()[:8500])
print('RESULTS')
for p in sorted((R/'results/v2').glob('phase67_scaling*')):print(p.name)
print('DOCS', [p.name for p in (R/'docs/V2').glob('*phase8*')])
print('SRC', [p.name for p in (R/'src/v2').glob('*phase8*')])
