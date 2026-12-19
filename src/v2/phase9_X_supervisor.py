"""Queue 9X behind the existing 9Dâ€“H supervisor; persistent independent local job."""
import datetime,hashlib,json,os,sys,time,subprocess,shutil,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'src/v2';DOC=ROOT/'docs/V2'
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
X=BASE/'9X';S=X/'supervisor';S.mkdir(parents=True,exist_ok=True)
PREP=BASE.parent/'DriveScene_Phase9_Preparation'
WINPY='/mnt/c/Users/Michael/CARLA-client-bundled-3.12/python.exe'
WINCAP=r'C:\Users\Michael\Downloads\DriveScene_Phase9_Preparation\phase9_X_capture.py'
def read(p):return json.loads(p.read_text())
def dump(p,x):
 q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');q.replace(p)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def status(stage,state,**kw):
 t=dict(stage=stage,status=state,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pid=os.getpid(),elapsed_s=time.monotonic()-start,**kw);dump(S/'status.json',t)
 with (S/'events.jsonl').open('a') as f:f.write(json.dumps(t)+'\n')
 print(json.dumps(t),flush=True)
def archive(p,stage):
 if p.exists():
  a=S/'failed_attempts'/stage/str(time.time_ns());a.mkdir(parents=True);shutil.move(str(p),str(a/p.name))
def run(stage,script,args,marker,cleanup=(),variant=None,capture=False):
 target=X/marker
 if target.exists() and read(target).get('status') in ('PASS','PASS_EXECUTION','FROZEN_BEFORE_FRESH_PREDICTION'):
  if stage!='fit' or (X/'fit/protocol.json').exists():status(stage,'RECOVERED_COMPLETE');return
 for a in range(1,2 if capture else 3):
  assert shutil.disk_usage(BASE).free>80*1024**3
  rem=deadline-time.monotonic()
  if rem<=0:raise TimeoutError('8-hour expansion budget exhausted')
  status(stage,'RUNNING',attempt=a)
  env=os.environ.copy();env['PYTHONPATH']='/home/michael/.cache/drivescene-yolo-py:/home/michael/.cache/drivescene-segformer-py'+(':'+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
  if variant:env['PHASE9_X_VARIANT']=variant
  cmd=[WINPY,'-u',WINCAP] if capture else [sys.executable,'-u',str(SRC/script),*args]
  with (S/(stage+'_attempt'+str(a)+'.log')).open('a') as log:
   # Windows controller has its own per-episode timeouts; do not kill it mid config restoration.
   rc=subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=None if capture else rem).returncode
  if rc==0 and target.exists() and read(target).get('status') in ('PASS','PASS_EXECUTION','FROZEN_BEFORE_FRESH_PREDICTION'):
   dump(S/(stage+'.done'),dict(marker=marker,sha256=sha(target)));status(stage,'PASS_EXECUTION');return
  status(stage,'FAILED_ATTEMPT',attempt=a,returncode=rc)
  if capture or a==2:raise RuntimeError('stage failed: '+stage)
  for p in cleanup:
   for f in X.glob(p):archive(f,stage)
def finalize():
 evidence=DOC/'phase9_X_evidence';evidence.mkdir(exist_ok=True)
 for rel in ['collection/fresh_plan.json','collection/protocol.json','collection/audit.json','fit/summary.json','fit/protocol.json','summary.json']:
  if (X/rel).exists():shutil.copy2(X/rel,evidence/(rel.replace('/','_')))
 with (evidence/'manifest.csv').open('w') as f:
  f.write('relative_path,bytes,sha256\n')
  for p in sorted(X.rglob('*')):
   if p.is_file() and S not in p.parents:f.write(str(p.relative_to(X))+','+str(p.stat().st_size)+','+sha(p)+'\n')
 note=DOC/'phase9_X_expansion.md'
 note.write_text('''# Phase 9X â€“ expanded CARLA confirmation
Two compact supervised residual MLP metric-depth adapters trained on existing development pair 00/01 only; paired 02/03 used to select a checkpoint and candidate. Fresh 80 scenarios (40 matched challenge/control pairs, 3200 primary RGB/depth frames) froze new seeds, route starts and parameter draws before capture. The exact frozen Phase 9C evaluator and original/modified geometry downstream 9Dâ€“9F were compared. Pair-level bootstrap, family/condition breakdowns, CSVs, and PNGs are stored in Windows 9X evidence. New scenarios reuse maps/assets; no real-world safety claim. Promotion is governed by development and fresh gates and requires human review; execution PASS alone is not performance acceptance. See summary and manifest.
''')
 with (DOC/'phase9_project_log.md').open('a') as f:f.write('\n'+note.read_text())
 subprocess.run(['git','-C',str(ROOT),'add',str(note),str(evidence),str(DOC/'phase9_project_log.md')],check=True)
 subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase 9X fresh confirmation evidence and limitations'],check=True)
def main():
 global start,deadline
 start=time.monotonic();lock=S/'lock'
 if lock.exists():
  p=Path('/proc')/lock.read_text().strip()/'cmdline'
  if p.exists() and b'phase9_X_supervisor.py' in p.read_bytes():raise RuntimeError('expansion already active')
  lock.rename(S/('stale_lock_'+str(time.time_ns())))
 lock.write_text(str(os.getpid()))
 try:
  previous=BASE/'phase9_supervisor/status.json'
  status('wait_9H','QUEUED',dependency=str(previous))
  while True:
   q=read(previous);state=q['status']
   if state in ('NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING','STOPPED_WITH_ERROR') and not (BASE/'phase9_supervisor/supervisor.lock').exists():break
   if time.monotonic()-start>8*3600:raise TimeoutError('original supervisor not finished within eight hours')
   time.sleep(30)
  deadline=time.monotonic()+8*3600
  status('prepare','RUNNING',previous_state=state,previous_stage=q['stage'])
  assert sha(PREP/'phase9_X_capture.py')==sha(SRC/'phase9_X_capture.py')
  assert read(X/'collection/protocol.json')['plan_sha256']==sha(X/'collection/fresh_plan.json')
  paths=sorted(SRC.glob('phase9_X_*.py'))
  dump(S/'source_lock.json',{p.name:sha(p) for p in paths})
  subprocess.run(['git','-C',str(ROOT),'add',*[str(p) for p in paths]],check=True)
  if subprocess.run(['git','-C',str(ROOT),'diff','--cached','--quiet']).returncode:subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase 9X isolated queued expansion protocol and scripts'],check=True)
  run('fit','phase9_X_adapt.py',['train'],'fit/protocol.json',['fit'])
  run('capture','',[],'collection/summary.json',capture=True)
  run('integrity_audit','phase9_X_analysis.py',['audit'],'collection/audit.json')
  run('rgb_replay','phase9_X_adapt.py',['predict'],'adapted/9C/holdout/predictions/progress.json')
  for v in ('original','adapted'):
   run(v+'_geometry_score','phase9_X_score.py',['holdout'],v+'/9C/holdout/evaluation/summary.json',[v+'/9C/holdout/evaluation'],variant=v)
   run(v+'_tracking_predict','phase9_X_downstream.py',[v,'tracking_predict'],v+'/9D/holdout/predictions/progress.json',[v+'/9D/holdout/predictions/*.partial'])
   run(v+'_tracking_score','phase9_X_downstream.py',[v,'tracking_score'],v+'/9D/holdout/evaluation/summary.json',[v+'/9D/holdout/evaluation'])
   run(v+'_motion_predict','phase9_X_downstream.py',[v,'motion_predict'],v+'/9E/holdout/predictions/summary.json',[v+'/9E/holdout/predictions'])
   run(v+'_motion_uncertainty_score','phase9_X_downstream.py',[v,'motion_score'],v+'/9E/holdout/evaluation/summary.json',[v+'/9E/holdout/evaluation',v+'/9F/holdout'])
  run('paired_analysis','phase9_X_analysis.py',['analyze'],'summary.json',['summary.json'])
  status('manifest','RUNNING');finalize()
  status('9X','NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING',promotion=read(X/'summary.json')['promotion'],original_9H_status=state)
 except BaseException as e:
  traceback.print_exc();status('supervisor','STOPPED_WITH_ERROR',error=repr(e));raise
 finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
