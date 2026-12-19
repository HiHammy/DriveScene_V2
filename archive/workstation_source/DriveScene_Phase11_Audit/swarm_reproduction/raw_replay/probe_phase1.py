from pathlib import Path
import shutil
h=Path('/home/michael')
for r in [h/'DriveScene',h/'DriveScene-phase3',h/'DriveScene-phase9']:
 print('REPO',r,'exists',r.exists())
 src=r/'src/v2'
 print('phase1 candidates:',[p.name for p in src.iterdir() if any(s in p.name.lower() for s in ['segformer','lane','recover','bdd','phase1'])])
 p=r/'results/v2/segformer_b2_8k_recovery_verified_dev'
 if p.is_dir():print('verified_dev',[(x.name,x.stat().st_size) for x in p.iterdir() if x.is_file()])
 q=r/'models/v2'
 if q.exists():print('recovery model candidates:',[(p.name,p.stat().st_size) for p in q.iterdir() if 'recover' in p.name])
 for doc in ['phase1_project_log.md','phase1_2_3_closeout.md','phase1_7_real_scene_media_audit.md']:
  p=r/'docs/V2'/doc
  if p.exists():
   print(doc)
   for i,l in enumerate(p.read_text(errors='replace').splitlines()):
    if 'recover' in l.lower() or 'verified_dev' in l.lower() or ('python' in l.lower() and any(t in l.lower() for t in ['segformer','lane','eval'])):
      print(i+1,l[:450])
print('datasets relevant', [str(p) for p in (h/'datasets').iterdir() if 'bdd' in p.name.lower()])
print('free',shutil.disk_usage(h).free,shutil.disk_usage('/mnt/c').free)
