"""Prepare a separate diagnostic development runner. Does not access test data."""
from pathlib import Path
import json, hashlib, shutil, subprocess
R=Path(__file__).resolve().parents[2]
C=R/'configs/v2'
V=R/'results/v2'
A=R/'docs/V2/artifacts/phase6'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
q=json.loads((V/'phase6_adaptive_train/proposed_selection.json').read_text())
assert not q['train_qualified']
assert q['model_sha']==sha(V/'phase6_adaptive_train/motion_gate.joblib')
assert q['train_summary_sha']==sha(V/'phase6_adaptive_train/summary.json')
q['scope']='Diagnostic only; no training gate passed. Freeze before development evaluation.'
q['protocol_sha']=sha(C/'phase6_adaptive_protocol.json')
q['split_sha']=sha(C/'phase6_frozen_split.json')
p=C/'phase6_adaptive_frozen_train_selection.json'
assert not p.exists()
p.write_text(json.dumps(q,indent=2)+'\n')
src=R/'src/v2/phase6_motion_pilot.py'
t=src.read_text()
t=t.replace("choices=['pilot','train'],default='pilot'","choices=['development'],default='development'")
t=t.replace("('phase6_motion_pilot' if args.cohort=='pilot' else 'phase6_motion_train')","'phase6_motion_development'")
t=t.replace("names=protocol['pilot_scenes'] if args.cohort=='pilot' else protocol['train_scenes'];assert set(names)<=set(protocol['train_scenes'])","names=protocol['development_scenes'];assert set(names).isdisjoint(protocol['train_scenes'])")
t=t.replace("base=P/'results/v2/phase5_learned_train'/n;cache=K/n","base=P/'results/v2/phase5_actor_development'/n;cache=K/n")
t=t.replace("rows[n]=read(base/'actors_gap0.csv')","rows[n]=[r for r in read(base/'actors_gap0.csv') if r['variant']=='ttl_20']")
t=t.replace("Training partition only, pilot or full train cohort as selected.","Phase6 development diagnostic only.")
assert "names=protocol['development_scenes']" in t and "phase5_actor_development" in t
runner=R/'src/v2/phase6_motion_development.py'
runner.write_text(t)
for n in ['summary.json','metrics.csv','folds.json','proposed_selection.json']:
 shutil.copy2(V/'phase6_adaptive_train'/n,A/('adaptive_train_'+n))
log=R/'docs/V2/phase6_project_log.md'
with log.open('a') as f:
 f.write('\nAdaptive train evaluation: 8 log-out-of-fold splits, AUC .77215. No candidate passes the predefined gates. Freeze diagnostic comparison of zero, CVKF, fixed scale .25 and learned gate .7, which achieves .53% pooled improvement over stationary on train only. No final-test access.\n')
subprocess.run(['git','-C',str(R),'add',str(p.relative_to(R)),str(runner.relative_to(R)),'src/v2/phase6_prepare_development.py','docs/V2/phase6_project_log.md','docs/V2/artifacts/phase6'],check=True)
subprocess.run(['git','-C',str(R),'diff','--cached','--check'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Freeze-diagnostic-development-comparison'],check=True)
print('Development candidates frozen',q['variants'],flush=True)
