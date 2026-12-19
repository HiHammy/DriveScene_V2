from pathlib import Path
import csv,json
P=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
for p in [P/'9C/holdout/evaluation',P/'9D/holdout/evaluation',P/'9E/holdout/evaluation',P/'9F/holdout',P/'9G',P/'9H']:
 print('\n',p.relative_to(P))
 for f in sorted(p.iterdir()):
  if not f.is_file():continue
  print(f.name, f.stat().st_size)
  if f.suffix=='.csv':
   with f.open() as h:print(h.readline()[:700].strip(),h.readline()[:500].strip())
  if f.name=='summary.json':
   x=json.loads(f.read_text());print('keys',list(x))
   for key in ['status','scope','overall','methods','variants','results','uncertainty']:
    if key in x: print(key,str(x[key])[:1800])
