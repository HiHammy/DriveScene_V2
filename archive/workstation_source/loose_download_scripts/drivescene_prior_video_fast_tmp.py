from pathlib import Path
import re,os
h=Path('/home/michael');r=h/'DriveScene-phase7';w=Path('/mnt/c/Users/Michael/Downloads')
for n in [4,5,6,7]:
 print('=== PHASE',n,flush=True)
 log=r/f'docs/V2/phase{n}_project_log.md'
 if n in (5,6):
  for i,l in enumerate(log.read_text().splitlines(),1):
   if re.search(r'video|mp4|footage|camera overlay',l,re.I):print(i,l[:650])
 root=h/f'DriveScene-phase{n}'/'results/v2'
 vs=[]
 for a,b,c in os.walk(root):
  b[:]=[x for x in b if not x.startswith('.')]
  vs.extend(Path(a)/f for f in c if f.lower().endswith(('.mp4','.avi','.mov','.mkv','.webm')))
 print('WSL video count',len(vs))
 for v in vs[:60]:print(str(v.relative_to(root)),v.stat().st_size)
 print('Windows top directories',[x.name for x in w.iterdir() if x.is_dir() and re.search(fr'DriveScene.*Phase{n}(?:\D|$)',x.name,re.I)],flush=True)
