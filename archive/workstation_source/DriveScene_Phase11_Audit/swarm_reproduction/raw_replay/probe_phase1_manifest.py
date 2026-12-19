from pathlib import Path
import csv,json,subprocess,hashlib,os
h=Path('/home/michael')
for r in [h/'DriveScene',h/'DriveScene-phase3']:
 print('ROOT',r);m=r/'data/manifests/v2/bdd100k_lane_split.csv'
 print('manifest',m.exists(),m.resolve())
 if m.exists():
  rr=[z for z in csv.DictReader(m.open()) if z['split']=='dev'];print('dev',len(rr),rr[0])
  for z in rr[::499]:
   print('input existence',[(k,str(r/z[k]),(r/z[k]).exists()) for k in ['image_path','label_path']])
 print('data children',[(p.name,p.resolve()) for p in (r/'data').iterdir()] if (r/'data').exists() else [])
 for rel in ['src/v2/evaluate_segformer_b2.py','src/v2/train_segformer_b2.py','src/v2/lane_segmentation_dataset.py','src/build_road_masks.py']:
  p=r/rel
  print(rel,hashlib.sha256(p.read_bytes()).hexdigest(),subprocess.run(['git','-C',str(r),'log','-1','--format=%H %cI %s','--',rel],stdout=subprocess.PIPE,text=True).stdout.strip())
 for path in [r/'results/v2',r/'docs/V2/artifacts',r/'docs/V2/midpoint_backup']:
  if path.is_dir():
   print('recovery named artifacts',[(p.name,p.stat().st_size if p.is_file() else None) for p in path.iterdir() if 'segformer' in p.name.lower() or 'recovery' in p.name.lower()])
 for rel in ['src/v2/train_segformer_b2.py','src/build_road_masks.py']:
  p=r/rel; print('imports',rel,[x for x in p.read_text().splitlines() if x.startswith('import ') or x.startswith('from ')][:30])
