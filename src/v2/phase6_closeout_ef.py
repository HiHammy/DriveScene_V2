"""Record Phase6 E/F completion with verified compact evidence, no guide or Phase7."""
from pathlib import Path
import csv,json,hashlib,shutil,subprocess
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';D=R/'docs/V2';A=D/'artifacts/phase6'
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
q=js(V/'phase6_final_audit/summary.json');f=js(C/'phase6_frozen_test_selection.json');ref=js(V/'phase6_reference_audit/summary.json');shutil.copy2(V/'phase6_reference_audit/summary.json',A/'reference_audit_summary.json')
assert q['candidate']==f['candidate']
for folder,prefix,files in [('phase6_motion_test','test',['summary.json','comparison.csv','selftest.json','source_manifest.csv']),('phase6_geometry_test','geometry_test',['summary.json','metrics.csv','feature_schema.json']),('phase6_gap_test','gap_test',['summary.json','comparison.csv']),('phase6_final_audit','audit',['summary.json','verified_comparison.csv','verified_gap_comparison.csv','log_paired_counts.csv']),('phase6_test_cache','cache',['test_summary.json','provenance.json']),('phase6_actor_test','actor_test',['summary.json','scene_counts.csv'])]:
 for n in files:shutil.copy2(V/folder/n,A/(prefix+'_'+n))
# A test pass is a research decision; report cluster uncertainty separately.
passed=q['all_gates_pass'];robust=passed and q['vector_improvement_ci95'][0]>=.05 and q['closing_improvement_ci95'][0]>=.05
disposition=dict(scope='Phase6 E/F completed. Research disposition only, no production claim. Phase6G chat review, figures and PDF pending.',frozen_candidate=f['candidate'],test_gates=q['gates'],test_pass=passed,cluster_intervals_clear_primary_gates=robust,selected_for_research_integration=bool(passed),output='Causal world XY velocity and radial closing rate on current metric observations with sufficient history; return unavailable without valid velocity history. Do not change observed position, Phase5 memory, identity or current occupancy.',gap_propagation='Separate frozen hold vs CV and .25 CV diagnostic on TTL2 candidate pool; no change to Phase5 persistence. Not a promoted learned-gap predictor.',limits=q['scope'],test_selection_sha=sha(C/'phase6_frozen_test_selection.json'),audit_sha=sha(V/'phase6_final_audit/summary.json'))
dump(C/'phase6_research_disposition.json',disposition)
note='\n6F held-out audit complete: '+json.dumps(q,separators=(',',':'))+'\nDisposition: '+json.dumps(disposition,separators=(',',':'))+'\nReference audit: '+json.dumps(ref,separators=(',',':'))+'\nAll test results fixed; no post-test tuning. Phase6G requires review-first workflow, no PDF or Phase7.\n'
with (D/'phase6_project_log.md').open('a') as l:l.write(note)
with (D/'final_report_context_notes.md').open('a') as l:l.write('\nPhase6 E/F final audit and disposition: docs/V2/phase6_project_log.md and configs/v2/phase6_research_disposition.json. Phase6G pending.\n')
# Copy exactly once to Windows; upstream data remain referenced, not duplicated.
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Evidence');assert not W.exists();W.mkdir()
files=[]
for p in sorted(V.glob('phase6_*')):
 if p.is_dir():files.extend(x for x in sorted(p.rglob('*')) if x.is_file())
files.extend(sorted((R/'src/v2').glob('phase6*.py')));files.extend(sorted((R/'src/v2').glob('cache_phase6*.py')))
files.extend(sorted(C.glob('phase6*.json')));files.extend(sorted(A.glob('*')))
files.extend([D/'phase6_architecture_plan.md',D/'phase6_project_log.md',D/'final_report_context_notes.md'])
files=sorted(set(p for p in files if p.is_file()))
inv=[]
for p in files:
 rel=p.relative_to(R);t=W/rel;t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,t);h=sha(p);assert sha(t)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
with (W/'inventory.csv').open('w',newline='') as l:
 w=csv.DictWriter(l,fieldnames=list(inv[0]),lineterminator='\n');w.writeheader();w.writerows(inv)
archive=dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),sha256_verified=True,inventory_sha256=sha(W/'inventory.csv'),scope='Local WSL and Windows copies. Compact cache and raw outputs, model checkpoints, feature arrays, scripts, configs, summaries and source hashes. Upstream models/shared dataset and raw Phase5 cache referenced rather than duplicated. Not independent off-device backup. Phase6G review and representative images/videos pending.')
dump(W/'archive_summary.json',archive);dump(A/'ef_archive_summary.json',archive)
with (D/'phase6_project_log.md').open('a') as l:l.write('\nE/F archive verified: '+json.dumps(archive)+'\n')
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase6_audit_test.py','src/v2/phase6_audit_reference.py','src/v2/phase6_freeze_test.py','src/v2/phase6_closeout_ef.py','configs/v2/phase6_research_disposition.json','docs/V2/phase6_project_log.md','docs/V2/final_report_context_notes.md','docs/V2/artifacts/phase6'],check=True)
subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Close-Phase-6E-F-with-sealed-test-audit-and-evidence'],check=True)
print('CLOSEOUT',json.dumps(archive),flush=True);print(subprocess.check_output(cmd+['status','--short','--branch'],text=True));print(subprocess.check_output(cmd+['rev-parse','--short','HEAD'],text=True))
