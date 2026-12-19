from pathlib import Path
import fitz, shutil, sys, importlib.util, os
r=Path.home()/'DriveScene-phase8'
p=fitz.open(r/'docs/V2/DriveScene_v2_Assignment.pdf')
for i,page in enumerate(p):
 t=page.get_text()
 if any(q in t.lower() for q in ['phase 9','phase9','carla']):
  print(f'=== ASSIGNMENT PAGE {i+1} ===\n{t}')
print('=== Readonly readiness audit ===')
for x in [Path.home(),Path('/mnt/c'),Path('/mnt/d'),Path('/mnt/e')]:
 if x.exists():
  s=shutil.disk_usage(x);print(x,'free GiB',round(s.free/2**30,2),'total',round(s.total/2**30,2))
print('Python',sys.version)
print('carla package',importlib.util.find_spec('carla'))
print('Existing CARLA directories')
for x in [Path.home(),Path('/mnt/c/Users/Michael/Downloads'),Path('/mnt/c/Users/Michael/Desktop'),Path('/mnt/c/'),Path('/mnt/d/')]:
 if x.exists():
  try:
   for y in x.iterdir():
    if 'carla' in y.name.lower(): print(y)
  except PermissionError: pass
