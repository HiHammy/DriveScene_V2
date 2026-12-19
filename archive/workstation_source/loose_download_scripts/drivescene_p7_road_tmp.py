from pathlib import Path
import fitz
p=next(Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Graphics/09_technical_study_guide').glob('*.pdf'))
d=fitz.open(p)
for k in [1,2]:print(d[k].get_text())
p=Path('/home/michael/DriveScene-phase7/docs/V2/DriveScene_v2_Assignment.pdf')
d=fitz.open(p)
for page in d:
 t=page.get_text()
 for line in t.splitlines():
  if 'Phase ' in line or 'PHASE ' in line:print(line[:180])
