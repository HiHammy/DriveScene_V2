from pathlib import Path
import hashlib,json,shutil,subprocess,py_compile
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage');A=B/'Phase10_Automation';R=Path('/home/michael/DriveScene-phase10');O=B/'Phase10_Expanded_Evidence'
O.mkdir(exist_ok=True)
files={'src/v2/phase10_expanded_supervisor.py','src/v2/phase10_G_metadata_preflight.py','docs/V2/phase10_expanded_research_plan.md','scripts/phase10_expanded_watchdog.ps1','scripts/register_expanded_watchdog.ps1'}
for s in files:
 p=A/Path(s).name
 if s.endswith('.py'):
  t=p.read_text()
  t=t.replace("def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()","def sha(p):\n h=hashlib.sha256()\n with p.open('rb') as f:\n  for block in iter(lambda:f.read(1048576),b''):h.update(block)\n return h.hexdigest()").replace(" with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()"," h=hashlib.sha256()\n with p.open('rb') as f:\n  for block in iter(lambda:f.read(1048576),b''):h.update(block)\n return h.hexdigest()")
  p.write_text(t)
 shutil.copy2(p,R/s)
 if s.endswith('.py'):py_compile.compile(str(R/s),doraise=True)
j='src/v2/phase10_G_metadata_preflight.py'
q={'jobs':[{'id':'10G_metadata_preflight','script':j,'sha256':hashlib.sha256((R/j).read_bytes()).hexdigest(),'timeout_seconds':900}]}
assert not (O/'queue.json').exists(), 'Existing queue: do not overwrite'
(O/'queue.json').write_text(json.dumps(q,indent=2))
(O/'status.json').write_text(json.dumps({'status':'QUEUED','job':'10G_metadata_preflight'}))
import time
(O/'heartbeat.json').write_text(json.dumps({'job':'10G_metadata_preflight','unix':time.time()}))
check=R/'docs/V2/phase9_to_12_closeout_checklist.md'
t=check.read_text().replace('Technical research execution is closed with NO_PROMOTION; see [Phase 10 scientific disposition](phase10_F_scientific_disposition.md). Phase 11 is not started here.','10A–F technical baseline closed with NO_PROMOTION; Michael reopened Phase10 experimental scope 10G–N, see [expanded plan](phase10_expanded_research_plan.md). Phase 10 overall technical closure pending. Phase 11 is not started here.')
check.write_text(t)
log=R/'docs/V2/phase10_project_log.md'
with log.open('a') as f:f.write('\n## Expanded Phase 10 reopening\nMichael requested deeper real-world study 10G–10N before PDF. Baseline 10A–F preserved verbatim; see [expanded plan](phase10_expanded_research_plan.md). Initial 10G metadata preflight queued; no independent calibration or truth claimed. Detached sequential job supervisor and Windows watchdog with bounded retry and checkpoints, scheduled continuations subject to normal model availability.\n')
files.update(['docs/V2/phase9_to_12_closeout_checklist.md','docs/V2/phase10_project_log.md'])
subprocess.run(['git','-C',str(R),'add','--',*sorted(files)],check=True)
subprocess.run(['git','-C',str(R),'diff','--cached','--check'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Reopen Phase 10 G-N with resumable local research queue'],check=True)
print('queue ready')
