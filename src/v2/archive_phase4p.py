from pathlib import Path
import csv,json,shutil,hashlib,subprocess
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';D=R/'docs/V2';A=D/'artifacts/phase4_comprehensive_review_20261215';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/12_phase4p_dataset_scaling')
assert not W.exists();W.mkdir()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
folders=['phase4p_compact_cache','phase4p_pairs','phase4p_training','phase4p_online_development','phase4p_test_cache','phase4p_test_pairs','phase4p_online_test','phase4p_audit','phase4p_review_graphics']
rows=[]
for name in folders:
 p=V/name;assert p.is_dir()
 for x in sorted(p.rglob('*')):
  if not x.is_file():continue
  assert '.partial' not in str(x.relative_to(p))
  rel=x.relative_to(V);y=W/rel;y.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(x,y);h=sha(x);assert sha(y)==h;rows.append(dict(path=str(rel),bytes=x.stat().st_size,sha256=h))
 print('ARCHIVED',name,flush=True)
for x in sorted(V.glob('phase4p*.log')):
 y=W/x.name;shutil.copy2(x,y);h=sha(x);assert sha(y)==h;rows.append(dict(path=x.name,bytes=x.stat().st_size,sha256=h))
for sub,glob in [('src/v2','*phase4p*.py'),('configs/v2','phase4p*.json')]:
 for x in sorted((R/sub).glob(glob)):
  rel=x.relative_to(R);y=W/rel;y.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(x,y);h=sha(x);assert sha(y)==h;rows.append(dict(path=str(rel),bytes=x.stat().st_size,sha256=h))
write(W/'inventory.csv',rows)
q=dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),sha256_verified=True,scope='WSL to Windows local mirror; not off-device backup. Existing archives not modified.')
(W/'summary.json').write_text(json.dumps(q,indent=2)+'\n')
shutil.copy2(W/'inventory.csv',A/'phase4p_archive_inventory.csv');shutil.copy2(W/'summary.json',A/'phase4p_archive_summary.json')
for name in ['verified_test_single.csv','verified_test_cross.csv','scene_metrics.csv','metric_differences.csv','class_counts.csv','duplicate_events.csv','summary.json']:
 shutil.copy2(V/'phase4p_audit'/name,A/('phase4p_audit_'+name))
for name in ['single_comparison.csv','cross_comparison.csv','gate_results.json','summary.json']:
 shutil.copy2(V/'phase4p_online_test'/name,A/('phase4p_test_'+name))
shutil.copy2(V/'phase4p_training/comparison.csv',A/'phase4p_training_comparison.csv')
shutil.copy2(V/'phase4p_pairs/summary.json',A/'phase4p_pair_summary.json')
g=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Review_Graphics/10_dataset_scaling');assert not g.exists();shutil.copytree(V/'phase4p_review_graphics',g)
for p in (V/'phase4p_review_graphics').rglob('*'):
 if p.is_file():assert sha(p)==sha(g/p.relative_to(V/'phase4p_review_graphics'))
note='2026-12-15 Phase 4P complete as research experiment. Expanded 257/55/46 train/dev/test scenes; 24 learned runs. Independent audit: 552 single-camera HOTA packets and 506 cross-camera count packets reproduced; 52 per-scene MOT field differences, independent motmetrics small full 115 switches vs DS-A 216, HOTA +0.8024 pp (<1 pp gate), 5-log bootstrap CI [-0.0038969,0.0251182]. Larger overlap 247/360 shared but 4 duplicates; handoff 10/28, verified precision 76.09%, 12 duplicates. No promotion; DS-A and prior narrow DS-X retained with explicit 4P limitations. No test tuning. Original 14.72 GB archive unchanged. New 4P evidence Windows folder 12_phase4p_dataset_scaling, '+str(q['files'])+' files / '+str(q['bytes'])+' bytes SHA256 verified; local mirror only, external backup outstanding.'
for name in ['phase4_project_log.md','phase4_architecture_selection.md','final_report_context_notes.md','user_requirements_and_continuity.md']:
 p=D/name;p.write_text(p.read_text().rstrip()+'\n\n'+note+'\n')
cmd=['git','-C',str(R)];subprocess.run(cmd+['add','docs/V2','src/v2/verify_phase4p_test.py','src/v2/export_phase4p_review_graphics.py','src/v2/archive_phase4p.py'],check=True);subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Audit-and-preserve-Phase-4P-scaling-results'],check=True)
print('ARCHIVE VERIFIED',json.dumps(q),flush=True)
