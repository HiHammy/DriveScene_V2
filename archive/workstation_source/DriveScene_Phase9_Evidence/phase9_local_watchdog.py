"""Low overhead watchdog: read-only observations; never restarts or edits model runs."""
from pathlib import Path
import json,time,datetime,os,shutil
B=Path('/mnt/c/Users/Michael/Downloads')
X=B/'DriveScene_Phase9_Evidence/9X'
I=B/'DriveScene_Phase11_Audit/phase9_integration'
W=X/'watchdog';W.mkdir(exist_ok=True)
DONE='NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING'
SUCCESS={'PASS','PASS_EXECUTION','COMPLETE_REVIEW_PENDING',DONE}
FAIL={'STOPPED_WITH_ERROR','BLOCKED_UPSTREAM','FAILED','FAILED_ATTEMPT'}
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):
 try:return json.loads(p.read_text())
 except (OSError,ValueError):return None
def dump(p,x):
 q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=2)+'\n');q.replace(p)
def age(p):
 try:return max(0,time.time()-p.stat().st_mtime)
 except OSError:return None
def alive(pid,expected):
 try:return expected.encode() in (Path('/proc')/str(pid)/'cmdline').read_bytes()
 except OSError:return False
def pid_info(lock,expected):
 try:return alive(int(lock.read_text().strip()),expected)
 except (OSError,ValueError):return False
def inspect():
 specs={'supervisor':(X/'supervisor/status.json',X/'supervisor/lock','phase9_X_supervisor.py'),
        'stress':(X/'stress/status.json',X/'stress/lock','phase9_X_stress.py'),
        'visibility_guard':(X/'visibility_guard/status.json',X/'visibility_guard/lock','phase9_X_visibility_guard.py'),
        'phase11_integration':(I/'status.json',I/'lock','phase11_E_phase9_integration.py')}
 jobs={};issues=[];warnings=[]
 for k,(path,lock,expected) in specs.items():
  s=read(path)
  if s is None:
   warnings.append(k+': status file unreadable/missing');jobs[k]={'status':'UNKNOWN'};continue
  st=s.get('status','UNKNOWN');stage=s.get('stage',k)
  live=alive(s['pid'],expected) if 'pid' in s else pid_info(lock,expected)
  jobs[k]=dict(status=st,stage=stage,live=live,updated=s.get('utc'),status_age_s=round(age(path) or 0))
  if st in FAIL:issues.append(k+': '+st+' '+str(s.get('error','')))
  elif st not in SUCCESS and not live:issues.append(k+': nonterminal marker but expected process not alive')
  elif k=='supervisor' and st=='RUNNING':
   # Supervisor status timestamps only change by stage. Consult the stage's log, not the old marker alone.
   logs=list((X/'supervisor').glob(stage+'_attempt*.log'))
   recent=min([age(q) for q in logs if age(q) is not None]+[age(path) or 0])
   jobs[k]['stage_log_age_s']=round(recent)
   # Integrity audit and manifest can spend minutes on disk/hash I/O without log output. Conservative limit.
   threshold=45*60 if stage in ('integrity_audit','manifest') else 20*60
   if recent>threshold:warnings.append(k+': no status/log change for '+str(round(recent/60,1))+' minutes; inspect before calling a hang')
  elif k in ('stress','visibility_guard') and st=='RUNNING':
   candidates=[p for p in ((X/k/'status.json'),(X/k/'summary.json')) if p.exists()]
   if min(age(p) for p in candidates)>35*60:warnings.append(k+': no recent stage marker; check activity')
 free=shutil.disk_usage(X).free
 if free<80*1024**3:issues.append('Workspace free disk below the experiment 80 GiB safeguard')
 c=read(X/'collection/progress.json') or {}
 p=read(X/'adapted/9C/holdout/predictions/progress.json') or {}
 summary=read(X/'summary.json') or {}
 completed=all(jobs[k].get('status') in SUCCESS for k in specs)
 state='COMPLETE_REVIEW_PENDING' if completed else ('ACTION_REQUIRED' if issues else ('CHECK_RECOMMENDED' if warnings else 'HEALTHY'))
 return dict(status=state,utc=utc(),jobs=jobs,collection_episodes=c.get('episodes'),collection_planned=c.get('planned'),rgb_predictions=p.get('frames'),rgb_status=p.get('status'),phase9_promotion=summary.get('promotion'),free_disk_gib=round(free/1024**3,1),issues=issues,warnings=warnings,monitor='read-only local 60-second polling, no AI or GPU use; status timestamps can be stale during long computations')
def main():
 lock=W/'watchdog.lock'
 if lock.exists() and pid_info(lock,'phase9_local_watchdog.py'):raise RuntimeError('watchdog already active')
 lock.write_text(str(os.getpid()));start=time.monotonic();last=None
 try:
  while True:
   z=inspect();dump(W/'status.json',z)
   token=(z['status'],tuple(z['issues']),tuple(z['warnings']),tuple((k,j['status'],j['stage']) for k,j in z['jobs'].items()))
   if token!=last:
    with (W/'events.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(z['utc'],z['status'],z['issues'],z['warnings'],flush=True);last=token
   if z['status']=='COMPLETE_REVIEW_PENDING':break
   if time.monotonic()-start>12*3600:
    z['status']='MONITOR_WINDOW_EXPIRED';z['utc']=utc();dump(W/'status.json',z);break
   time.sleep(60)
 finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
