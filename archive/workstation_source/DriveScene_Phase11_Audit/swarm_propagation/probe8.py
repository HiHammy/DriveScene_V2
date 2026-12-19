from pathlib import Path
p=Path('/home/michael/DriveScene-phase8/results/v2/phase8_G')
for x in p.iterdir():
 print(x.name,x.stat().st_size)
 if x.suffix=='.csv':
  with x.open() as f:print(f.readline().strip()[:500])
 if x.name=='summary.json':print(x.read_text()[:3500])
