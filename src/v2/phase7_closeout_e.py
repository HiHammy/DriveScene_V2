"""Phase7E archive and GitHub milestone after final audit."""
from pathlib import Path
import csv,json,hashlib,shutil,subprocess
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=R/'docs/V2/artifacts/phase7';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def js(p):return json.loads(p.read_text())
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
O=V/'phase7_final_audit';q=js(O/'summary.json')
for n,h in q['sha256'].items():assert sha(O/n)==h
assert q['scenes']==25 and q['frames']==997
f=js(C/'phase7_frozen_test_selection.json');assert not f['test_promotion_allowed']
roots=['phase7_test_cache','phase7_actor_test','phase7_motion_test','phase7_geometry_test','phase7_kinematic_test','phase7_temporal_test','phase7_refinement_test','phase7_final_audit']
# Preserve original archive inventories and ensure no earlier evidence was changed.
old=[]
for p in sorted(W.glob('*inventory.csv')):
 for r in read(p):
  assert sha(W/r['path'])==r['sha256'],r['path'];old.append(r)
inv=[]
for name in roots:
 for p in sorted((V/name).rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(R);t=W/rel;t.parent.mkdir(parents=True,exist_ok=True);assert not t.exists();shutil.copy2(p,t);h=sha(p);assert sha(t)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(W/'final_test_inventory.csv',inv)
# Keep the compact decision evidence in Git, not the full cache.
for name in roots:
 for p in sorted((V/name).iterdir()):
  if p.is_file() and p.name in ['summary.json','test_summary.json','comparison.csv','metrics.csv','verified_metrics.csv','subgroups.csv','paired_log_bootstrap.csv','log_paired_counts.csv','source_manifest.csv','provenance.json','scene_counts.csv','feature_schema.json']:shutil.copy2(p,A/(name.removeprefix('phase7_')+'_'+p.name))
archive=dict(new_files=len(inv),new_bytes=sum(int(r['bytes']) for r in inv),previous_files=len(old),previous_bytes=sum(int(r['bytes']) for r in old),total_files=len(inv)+len(old),total_bytes=sum(int(r['bytes']) for r in inv+old),inventory_sha=sha(W/'final_test_inventory.csv'),scope='SHA-verified WSL/Windows local mirror; no full off-device raw evidence backup.')
dump(A/'final_archive_summary.json',archive)
d=dict(scope='Phase7 experimental closure, no learned promotion. Phase7F technical review and PDF pending.',selected='cv_hgb',selection_status='Retain Phase6 constant-velocity HGB as provisional research kinematic default, not a learned trajectory predictor; diagnostic final test does not override predeclared promotion rule.',test_consumed=True,test_promotion_allowed=False,learned_candidates=['lstm','blend'],gates=q['gates'],test_audit_sha=sha(O/'summary.json'),frozen_selection_sha=sha(C/'phase7_frozen_test_selection.json'),limitations='Current observed valid metric point and sufficient genuine measurement history only; no missing-actor forecasting, multimodal or map/interaction conditioning, calibrated uncertainty or collision probability. Absolute forecast inherits surface anchor bias. Common complete future label cohort conditional on support. Five logs, earlier project recording-log exposure. Test cannot be used to retune. Phase8 must calibrate uncertainty on appropriate data separately.',archive=archive)
dump(C/'phase7_research_disposition.json',d)
with (R/'docs/V2/phase7_project_log.md').open('a') as fp:
 fp.write('\n7E sealed diagnostic test complete. Frozen Phase6 HGB velocity and Phase7 LSTM/direct blend compared with stationary and classical kinematic methods on 25 reserved scenes / 997 frames. No learned promotion, no test tuning. '+json.dumps({k:q[k] for k in ['counts','supported','anchor_mae_m','three_second_metrics','gates','bootstrap','max_replay_difference_m']})+'\n'+json.dumps(d)+'\nPhase7F pending; no PDF or Phase8 started.\\n'.replace('\\n','\n'))
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase7_closeout_e.py','configs/v2/phase7_research_disposition.json','docs/V2/phase7_project_log.md','docs/V2/artifacts/phase7'],check=True)
subprocess.run(cmd+['commit','-m','Close-Phase-7E-sealed-diagnostic-evaluation-and-archive'],check=True);subprocess.run(cmd+['push','origin','phase7-work'],check=True)
local=subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip();assert local==subprocess.check_output(cmd+['ls-remote','--heads','origin','phase7-work'],text=True).split()[0]
print('ARCHIVE',json.dumps(archive),'REMOTE VERIFIED',local,flush=True)
print(subprocess.check_output(cmd+['status','--short','--branch'],text=True),flush=True)
