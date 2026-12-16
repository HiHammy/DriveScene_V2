"""Preserve development diagnostics and explicit negative results."""
from pathlib import Path
import json,csv,hashlib,shutil,subprocess
R=Path(__file__).resolve().parents[2];V=R/'results/v2';A=R/'docs/V2/artifacts/phase6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
for folder,prefix,files in [('phase6_motion_development','development',['summary.json','comparison.csv','selftest.json','source_manifest.csv']),('phase6_adaptive_development','adaptive_development',['summary.json','metrics.csv']),('phase6_gap_development','gap_development',['summary.json','comparison.csv','source_manifest.csv'])]:
 p=V/folder;q=js(p/'summary.json')
 for n,h in q.get('sha256',{}).items():assert sha(p/n)==h
 for n in files:shutil.copy2(p/n,A/(prefix+'_'+n))
p=V/'phase6_adaptive_train';assert sha(p/'motion_gate.joblib')==js(R/'configs/v2/phase6_adaptive_frozen_train_selection.json')['model_sha']
q=js(V/'phase6_adaptive_development/summary.json');assert not q['qualified']
g=js(V/'phase6_gap_development/summary.json')
assert g['counts']['supported_with_history']==1656
# Compact raw evidence remains in the WSL phase6 worktree; record every file hash.
roots=['phase6_motion_pilot','phase6_motion_train','phase6_adaptive_train','phase6_motion_development','phase6_adaptive_development','phase6_gap_development']
inv=[]
for folder in roots:
 for p in sorted((V/folder).rglob('*')):
  if p.is_file():inv.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
with (A/'development_raw_inventory.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(inv[0]),lineterminator='\n');w.writeheader();w.writerows(inv)
p=R/'docs/V2/phase6_project_log.md'
with p.open('a') as f:f.write('\nDevelopment diagnostics completed, frozen 19 scenes / 768 frames, 1727 common labeled velocity rows. Zero 3.22895, CVKF 3.00996, fixed .25 scale 2.99745, learned hard .7 2.65468 m/s vector MAE. Learned closing MAE 2.43502 vs zero 3.00980, AUC .83771. Learned pooled and stationary gates pass but moving error 6.65286 exceeds required 5.98932 (half of CVKF improvement); no adaptive candidate passes, no promotion. Train-only learner is logistic, not neural. Phase6D diagnostic on 19 dev scenes, natural and masked gaps: 7336 hypotheses, 6178 with velocity history, 1656 projected-supported common hypotheses (199 natural, 1457 masked), 14437 genuine metric updates; no hypothesis treated as measurement. Hold 6.12140 m, CV raw anchor 6.03251, .25 scaled CV 5.84357 mean surface-to-centroid error, 4.54% reduction for scaled versus hold. Not a final test or promoted predictor. Covariance proxy computed from KF is not calibrated nor a covariance of raw-anchored position. Next investigate image-plane temporal cues, ego compensated bearing and depth stability using training only; development already consumed, keep frozen Phase6 test untouched. Raw per-row predictions, model, source hashes and compact inventory retained. No PDF.\n')
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase6_gap_development.py','src/v2/phase6_preserve_development.py','docs/V2/phase6_project_log.md','docs/V2/artifacts/phase6'],check=True)
subprocess.run(cmd+['diff','--cached','--check'],check=True)
subprocess.run(cmd+['commit','-m','Preserve-Phase-6-development-and-missing-observation-diagnostics'],check=True)
print('RAW FILES',len(inv),'BYTES',sum(r['bytes'] for r in inv));print(subprocess.check_output(cmd+['status','--short','--branch'],text=True));print(subprocess.check_output(cmd+['rev-parse','--short','HEAD'],text=True))
