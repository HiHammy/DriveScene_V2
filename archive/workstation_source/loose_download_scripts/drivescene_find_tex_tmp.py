from pathlib import Path
import os
for p in Path('/tmp').iterdir():
 if any(x in p.name.lower() for x in ['tex','phase7','latex','math']): print(p)
for p in [Path('/tmp'),Path('/home/michael/.local'),Path('/opt')]:
 for root,ds,fs in os.walk(p):
  ds[:]=[x for x in ds if x not in ['site-packages','node_modules','.git']]
  for f in fs:
   if f in ['pdflatex','tectonic','xelatex','lualatex','equations.pdf','equations.log']:print(Path(root)/f)
