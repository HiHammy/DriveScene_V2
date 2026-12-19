from pathlib import Path
from collections import Counter
import re
home=Path('/home/michael'); win=Path('/mnt/c/Users/Michael/Downloads'); r=home/'DriveScene-phase7'
for n in range(1,8):
 print('\n=== PHASE',n,flush=True)
 log=r/f'docs/V2/phase{n}_project_log.md'
 if log.exists():
  ls=log.read_text(errors='replace').splitlines()
  hits=[(i+1,l) for i,l in enumerate(ls) if re.search(r'video|mp4|footage|camera (?:frame|photo|image|overlay)|keyframe export',l,re.I)]
  print('LOG hits',len(hits))
  for i,l in hits[-14:]:print(i,l[:550])
 else:print('no log')
 folders=[p for p in win.iterdir() if p.is_dir() and re.search(fr'drivescene.*phase{n}(?:\D|$)',p.name,re.I)]
 for p in folders:
  fs=[x for x in p.rglob('*') if x.is_file()];vs=[x for x in fs if x.suffix.lower() in ('.mp4','.avi','.mov','.mkv','.webm','.gif')]
  print('WIN',p.name,'files',len(fs),'videos',len(vs),'ext',dict(Counter(x.suffix.lower() for x in vs)))
  for v in vs[:8]: print('  ',v.relative_to(p),v.stat().st_size)
  for name in ('camera_originals','camera_overlays','camera_frames','annotated_frames'):
   ds=[x for x in p.rglob(name) if x.is_dir()]
   if ds:print('  ',name,len(ds),'files',sum(sum(y.is_file() for y in x.iterdir()) for x in ds))
 paths=[home/'DriveScene',home/f'DriveScene-phase{n}']
 for b in paths:
  if not (b/'results/v2').exists():continue
  vs=[v for v in (b/'results/v2').rglob('*') if v.is_file() and v.suffix.lower() in ('.mp4','.avi','.mov','.mkv','.webm','.gif') and (b.name==f'DriveScene-phase{n}' or re.search(fr'phase[_-]?{n}(?:\D|$)',str(v.relative_to(b)),re.I))]
  print('WSL',b.name,'videos',len(vs))
  for v in vs[:12]:print('  ',v.relative_to(b),v.stat().st_size)
print('\nOTHER WIN folders', [p.name for p in win.iterdir() if p.is_dir() and 'drivescene' in p.name.lower()])
