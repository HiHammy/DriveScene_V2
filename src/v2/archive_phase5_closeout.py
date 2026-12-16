"""Archive Phase5 evidence; preserve all existing phase archives."""
from pathlib import Path
import csv,json,hashlib,shutil,subprocess
R=Path('/home/michael/DriveScene-phase5');V=R/'results/v2';D=R/'docs/V2';A=D/'artifacts/phase5';W=Path('/mnt/c/Users/Michael/Downloads');E=W/'DriveScene_Phase5_Evidence';G=W/'DriveScene_Phase5_Review_Graphics'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def mirror(src,dst,roots):
 assert not dst.exists();dst.mkdir()
 inv=[]
 for path in roots:
  files=sorted(path.rglob('*')) if path.is_dir() else [path]
  for p in files:
   if not p.is_file():continue
   rel=p.relative_to(src);target=dst/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);h=sha(p);assert h==sha(target);inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
  print('VERIFIED',path.name,len(inv),flush=True)
 with (dst/'inventory.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);w.writeheader();w.writerows(inv)
 q=dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),sha256_verified=True,scope='Local Windows mirror, not independent off-device backup.')
 dump(dst/'archive_summary.json',q);return q
assert (V/'phase5_final_audit/summary.json').exists() and (V/'phase5_review_graphics/summary.json').exists()
# Preserve exact raw phase5 outputs, source code and configs, plus all input shards actually used.
# P4 cache remains preserved in Phase4 evidence; document exact external paths and hashes, do not duplicate it.
split=json.loads((R/'configs/v2/phase5_frozen_split.json').read_text());P4=Path('/home/michael/DriveScene-phase4/results/v2/phase4p_compact_cache')
source_refs=[]
for s in split['train']+split['development']:
 p=P4/s['name']/'summary.json';q=json.loads(p.read_text());source_refs.append(dict(scene=s['name'],path=str(p),summary_sha=sha(p),sha256=q['sha256']))
dump(V/'phase5_final_audit/reused_phase4_cache_manifest.json',source_refs)
for folder,names in [('phase5_actor_test',['summary.json','comparison.csv','delayed_reacquisition.csv']),('phase5_final_audit',['summary.json','verified_comparison.csv','sparse_grid_counts.csv','delayed_recovery.csv','reused_phase4_cache_manifest.json']),('phase5_review_graphics',['summary.json','plot_index.csv','measured_examples_index.csv','selected_scenes.csv']),('phase5_bev_test',['summary.json','provenance.json']),('phase5_test_cache',['test_summary.json'])]:
 for n in names:shutil.copy2(V/folder/n,A/(folder+'_'+n))
q=json.loads((V/'phase5_final_audit/summary.json').read_text());s=json.loads((V/'phase5_actor_test/summary.json').read_text());review=json.loads((V/'phase5_review_graphics/summary.json').read_text())
# Mirror review graphics separately for accessible visuals.
g=mirror(V/'phase5_review_graphics',G,list((V/'phase5_review_graphics').iterdir()))
# Include all phase5 generated results, logs, scripts and frozen configs. Review bundle already mirrored.
roots=[p for p in sorted(V.glob('phase5*')) if p.name!='phase5_review_graphics']+sorted((R/'src/v2').glob('*phase5*.py'))+sorted((R/'configs/v2').glob('phase5*.json'))+list((R/'docs/V2/artifacts/phase5').glob('*'))+[D/'phase5_architecture_plan.md',D/'drivescene_v3_research_direction.md']
e=mirror(R,E,roots)
p=D/'phase5_project_log.md';note='''

## Phase5H final research disposition
Frozen MLP relevance gate, threshold 0.2, passes held-out point-estimate criteria: 1401/1505 supported emissions retained (93.0897%), annotation absent plus unanchored emissions 2558 to1850 (27.6779% reduction), outside projection 1794 to672, AUC .911077, AP .887876. 25 scene-specific held-out scenes, 1000 keyframes, 5 previously exposed project logs. Bootstrap CIs retention [86.40,96.18]% and reduction [12.99,34.34]% cross required gates. Select for research integration, not proven robust or calibrated. No alternative threshold testing. All observed 9129 outputs exact parity, zero duplicate per frame IDs; does not solve cross-track identity or long-gap reassignment. Audit 500 scene/scenario/variant packets, 5857 score decisions, 1500 hashed shard files, 1000 grids; consistency audit, not independent re-inference or ground-truth reconstruction. BEV point layers separate from observed occupancy, 717 hypothesis cells, 108 ref occupied,12 ref free,597 unknown. No dense truth or persistent static free-space map claimed. Physical extent proxy not promoted. Original pilot/test BEV stills lateral axis display reversed; curated examples correct this without altering underlying data. No Phase6 implementation.
'''
p.write_text(p.read_text().rstrip()+note+'\nWindows evidence '+str(E)+' '+json.dumps(e)+'; review '+str(G)+' '+json.dumps(g)+'. Source cache references saved; source images, model checkpoints and reused Phase4 cache not duplicated. Off-device backup pending. Technical study guide PDF deferred to user review.\n')
d=D/'final_report_context_notes.md';d.write_text(d.read_text().rstrip()+note+'\nRaw evidence and review graphics hash-verified local Windows mirrors; see phase5_project_log.md. V3 research direction saved separately.\n')
p2=R/'configs/v2/phase5_research_disposition.json';dump(p2,dict(selected='Phase5 actor-centric TTL2 + MLP relevance gate',threshold=.2,selection_sha=sha(R/'configs/v2/phase5_frozen_test_selection.json'),test_audit_sha=sha(V/'phase5_final_audit/summary.json'),point_estimate_gate_pass=True,qualification='Promising research integration only; both 5-log bootstrap CIs cross thresholds. No production, calibrated existence, physical centroid, full footprint, independent-project-log or reidentification claims.',phase6_input='Keep current observed metric point and metric age/source separate from hypotheses. Never treat memory points as current measurements. DS-A remains frozen, phase3 grid unchanged.',test_consumed=True,phase6_started=False,evidence=e,graphics=g))
for p in [D/'phase5_project_log.md',D/'final_report_context_notes.md',p2]:
 target=E/p.relative_to(R);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target);assert sha(p)==sha(target)
# Closeout metadata files separately inventoried, no modification of earlier inventory.
meta=[D/'phase5_project_log.md',D/'final_report_context_notes.md',p2]
dump(E/'closeout_metadata.json',[dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)) for p in meta])
subprocess.run(['git','-C',str(R),'add','src/v2/audit_phase5_final.py','src/v2/export_phase5_review_graphics.py','src/v2/export_phase5_equations.py','src/v2/archive_phase5_closeout.py','docs/V2','configs/v2/phase5_research_disposition.json'],check=True)
subprocess.run(['git','-C',str(R),'diff','--cached','--check'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Close-Phase-5-with-audited-research-disposition-and-evidence'],check=True)
subprocess.run(['git','-C',str(R),'status','--short','--branch'],check=True)
print('PHASE5 CLOSEOUT COMPLETE',json.dumps(dict(evidence=e,review=g,review_counts=review)),flush=True)
