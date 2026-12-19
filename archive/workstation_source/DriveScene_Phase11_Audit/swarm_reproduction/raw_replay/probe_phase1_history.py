from pathlib import Path
import subprocess,hashlib,json,os
h=Path('/home/michael');r=h/'DriveScene-phase3'
cp=subprocess.run(['git','-C',str(r),'grep','-n','-E','recovery_verified_dev|segformer_b2_8k_recovered_20261214_best.pt'],capture_output=True,text=True)
print('git grep',cp.stdout[-10000:])
p=r/'results/v2/segformer_b2_8k_recovery_20261214_console.log'; print('console tail', '\n'.join(p.read_text(errors='replace').splitlines()[-18:]))
for p in [h/'.cache/huggingface/hub/models--nvidia--segformer-b2-finetuned-ade-512-512',h/'DriveScene/.venv-phase2',r/'.venv-phase2']:
 print('cache/env',str(p),p.exists())
 if p.is_dir() and 'huggingface' in str(p):
  print([(str(x.relative_to(p)),x.stat().st_size) for x in p.glob('snapshots/*/*') if x.is_file()])
for p in ['DriveScene_Phase9_Evidence/9X/supervisor/status.json','DriveScene_Phase9_Evidence/9X/stress/status.json','DriveScene_Phase9_Evidence/9X/visibility_guard/status.json','DriveScene_Phase11_Audit/phase9_integration/status.json']:
 q=Path('/mnt/c/Users/Michael/Downloads')/p; print(p, q.read_text()[:600] if q.exists() else 'MISSING')
