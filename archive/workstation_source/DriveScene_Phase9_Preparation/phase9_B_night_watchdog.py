from pathlib import Path
import ctypes,sys,time,json,subprocess,socket,shutil,hashlib,datetime,traceback
P=Path(__file__).parent
E=P.parent/'DriveScene_Phase9_Evidence'/'9B';R=E/'collection_v1'
CAP=20*1024**3;INTERVAL=600
PID_FILE=R/'holdout_controller_rev2.pid'
CONTROLLER=P/'phase9_B_holdout_controller_rev2.py'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(p.read_text()) if p.is_file() else {}
def atomic(p,x):
 q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=2));q.replace(p)
def log(status,**fields):
 x=dict(utc=now(),status=status,**fields)
 with (R/'night_watchdog_rev2.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 atomic(R/'night_watchdog_status_rev2.json',x)
 print(json.dumps(x),flush=True)
def matching_process(pid):
 r=subprocess.run(['powershell.exe','-NoProfile','-Command',f"(Get-CimInstance Win32_Process -Filter 'ProcessId = {pid}').CommandLine"],capture_output=True,text=True,timeout=20)
 return 'phase9_B_holdout_controller_rev2.py' in r.stdout
def port_closed():
 with socket.socket() as s:s.settimeout(.5);return s.connect_ex(('127.0.0.1',2000))!=0
def restart_if_transient(failure,plan):
 # A deterministic spawn, timestamp, geometry, reference or storage assertion requires attention.
 if not failure or 'collection gate failed after retry' not in failure.get('reason',''):return False
 n=failure.get('completed',-1)
 if not isinstance(n,int) or not 0<=n<80:return False
 target=plan[n]['id'];attempts=R/'holdout_attempts_rev2'
 logs=sorted(attempts.glob(target+'_attempt*.log'))
 if len(logs)!=2:return False
 for f in logs:
  txt=f.read_text(errors='replace').lower()
  if any(x in txt for x in ('assertionerror','spawn failed','event support','occlusion support','reference_gate','storage cap','camera support','cadence loss')):return False
  if not any(x in txt for x in ('time-out','timeout','connection refused','connection failed','actively refused','connection reset')):return False
 if (R/'holdout'/target).exists() or not port_closed():return False
 valid=set()
 for s in plan[:n]:
  path=R/'holdout'/s['id'];g=read(path/'reference_gate.json')
  if g.get('status')!='PASS' or g.get('raw_result',{}).get('spec')!=s:return False
  if s['family']=='weather' and not s['challenge'] and read(path/'weather_pair_gate.json').get('status')!='PASS':return False
  valid.add(s['id'])
 if {p.name for p in (R/'holdout').iterdir() if p.is_dir()}!=valid:return False
 used=sum(p.stat().st_size for p in E.rglob('*') if p.is_file())
 if used+512*1024**2>=CAP or shutil.disk_usage(E).free<=80*1024**3:return False
 # Preserve prior logs and partials before retrying the identical frozen plan; no plan or threshold changes.
 archive=R/('night_transient_retry_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));archive.mkdir()
 for f in ('holdout_attempts_rev2','holdout_failure_rev2.json','holdout_controller_rev2_stdout.log','holdout_controller_rev2_stderr.log'):
  q=R/f
  if q.exists():shutil.move(str(q),str(archive/f))
 with (R/'holdout_controller_rev2_stdout.log').open('w') as o,(R/'holdout_controller_rev2_stderr.log').open('w') as e:
  proc=subprocess.Popen([sys.executable,'-u',str(CONTROLLER)],cwd=P,stdout=o,stderr=e,creationflags=subprocess.CREATE_NO_WINDOW)
 PID_FILE.write_text(str(proc.pid))
 log('RESTARTED_TRANSIENT',pid=proc.pid,completed=n,reason='same frozen scenario; retry once; prior evidence archived')
 (R/'night_transient_retry_used.flag').write_text(now())
 return True
def main():
 protocol=read(R/'protocol_rev2.json');plan=read(R/'holdout_plan_rev2.json')
 assert len(plan)==80 and hashlib.sha256((R/'holdout_plan_rev2.json').read_bytes()).hexdigest()==protocol['plan_hash']['holdout']
 assert read(R/'development_audit_rev2.json').get('status')=='PASS'
 # Temporary system-awake request only while watchdog runs; no persistent power setting edits.
 k=ctypes.windll.kernel32;k.SetThreadExecutionState.argtypes=[ctypes.c_uint];k.SetThreadExecutionState.restype=ctypes.c_uint
 awake=bool(k.SetThreadExecutionState(0x80000001))
 deadline=time.monotonic()+8*3600
 try:
  while time.monotonic()<deadline:
   pid=int(PID_FILE.read_text().strip());alive=matching_process(pid)
   progress=read(R/'holdout_progress_rev2.json');summary=read(R/'holdout_summary_rev2.json');failure=read(R/'holdout_failure_rev2.json')
   count=progress.get('completed',0)
   used=sum(p.stat().st_size for p in E.rglob('*') if p.is_file());free=shutil.disk_usage(E).free
   last=R/'holdout_progress_rev2.json';age=(time.time()-last.stat().st_mtime) if last.exists() else None
   if summary.get('status')=='PASS' and summary.get('completed')==80 and not alive:
    log('AUDITING_COMPLETED_HOLDOUT',completed=80,storage_bytes=used,awake=awake)
    with (R/'night_holdout_audit.log').open('w') as f:
     check=subprocess.run([sys.executable,'-u',str(P/'phase9_B_holdout_audit.py')],stdout=f,stderr=subprocess.STDOUT,timeout=600)
    audit=read(R/'holdout_audit_rev2.json')
    if check.returncode==0 and audit.get('status')=='PASS':
     log('9B_COMPLETE_READY_FOR_9C',completed=80,checksums_verified=audit['all_sha256_verified'],storage_bytes=audit['total_9B_bytes'],awake=awake)
     atomic(R/'READY_FOR_9C.json',{'status':'READY','utc':now(),'development_audit':'PASS','holdout_audit':'PASS','plan_hash':protocol['plan_hash'],'no_model_scoring':True})
    else:log('NEEDS_ATTENTION',reason='Holdout integrity audit failed',completed=80)
    return
   if not alive:
    if not (R/'night_transient_retry_used.flag').exists() and restart_if_transient(failure,plan):time.sleep(INTERVAL);continue
    log('NEEDS_ATTENTION',reason=failure.get('reason','controller not running without completion'),completed=count,storage_bytes=used,free_bytes=free);return
   if used>=CAP or free<=80*1024**3:
    log('STORAGE_WARNING',completed=count,storage_bytes=used,free_bytes=free,awake=awake,reason='controller owns existing cap gate; no destructive action')
   elif age is not None and age>900:
    log('STALL_WARNING',completed=count,seconds_since_progress=round(age),storage_bytes=used,awake=awake,reason='controller is alive but no accepted episode in >15 minutes; no forced termination')
   else:log('RUNNING',completed=count,planned=80,storage_bytes=used,free_bytes=free,pid=pid,seconds_since_progress=round(age) if age is not None else None,awake=awake)
   time.sleep(INTERVAL)
  log('NEEDS_ATTENTION',reason='8 hour watchdog deadline reached')
 finally:k.SetThreadExecutionState(0x80000000)
if __name__=='__main__':
 try:main()
 except BaseException as e:
  traceback.print_exc();log('NEEDS_ATTENTION',reason=repr(e));raise
