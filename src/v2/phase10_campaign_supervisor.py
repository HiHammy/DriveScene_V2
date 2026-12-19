"""Bounded Phase10 local campaign, parallel CPU/GPU lanes, frozen job definitions."""
import os,sys,time,json,hashlib,subprocess,signal,threading,fcntl,shutil,datetime
from pathlib import Path
R=Path('/home/michael/DriveScene-phase10');PY='/home/michael/DriveScene/.venv-phase2/bin/python'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
O=Path(sys.argv[1]);JOBS=[('A_intake','cpu','A',[]),('B_audit','cpu','B',[]),('C_nuscenes','cpu','C',[]),('D_carla','cpu','D',[]),('B_frozen_dev','gpu','B',['B_audit']),('E_tesla','gpu','E',['A_intake'])]
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def put(p,x):
 p=Path(p);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False,default=str)+'\n');t.replace(p)
def read(p):return json.loads(Path(p).read_text())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def prepare():
 O.mkdir(exist_ok=False)
 scripts={kind:R/'src/v2'/f'phase10_campaign_{kind}.py' for kind in ['cpu','gpu','supervisor']}
 files=[*scripts.values(),R/'docs/V2/phase10_next_work_plan.md',R/'docs/V2/phase10_post_pilot_decision_record.md',R/'configs/v2/phase67_scaling_split.json',R/'configs/v2/phase4_detector_smoke.json']
 for j in JOBS:(O/j[0]).mkdir()
 q=dict(authorized='Michael explicit GO, 2026-12-18 Central',created_utc=now(),created_unix=time.time(),deadline_unix=time.time()+8*3600,run_id=O.name,baseline_commit='a03de42f94a99b2d7c909eda71af6f35eef1cb19',source_commit=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD'],text=True).strip(),hashes={str(p):sha(p) for p in files},jobs=JOBS,scope='Private local development research only. Preserve original evidence; no public Tesla data, road deployment, or unverified metric claims. 8h ceiling, CPU workers 2; one GPU job at a time. No new 16k BDD split or Tesla supervised training without prerequisites.')
 put(O/'protocol.json',q);put(O/'status.json',dict(status='READY',unix=time.time(),jobs={j[0]:dict(status='PENDING',attempts=0) for j in JOBS}))
 print('Prepared',O,flush=True)
def run():
 lock=(O/'supervisor.lock').open('a')
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:return
 p=read(O/'protocol.json')
 for file,h in p['hashes'].items():assert sha(file)==h,(file,'frozen source drift')
 assert p['jobs']==[list(j) for j in JOBS]
 deadline=p['deadline_unix'];state=read(O/'status.json');guard=threading.RLock()
 state['status']='RUNNING';state['run_id']=O.name
 for k,v in state['jobs'].items():
  if v['status']=='RUNNING':
   v['status']='PENDING' if v['attempts']<3 else 'BLOCKED_RESTART_LIMIT'
 def update(k=None,**fields):
  with guard:
   if k:state['jobs'][k].update(fields)
   else:state.update(fields)
   state['unix']=time.time();state['updated_utc']=now();put(O/'status.json',state)
 def event(k,x):
  with guard:
   with (O/'campaign_events.jsonl').open('a') as f:f.write(json.dumps(dict(utc=now(),job=k,**x),default=str)+'\n')
 def terminate(proc):
  if proc.poll() is None:
   os.killpg(proc.pid,signal.SIGTERM)
   try:proc.wait(timeout=30)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
 def job(spec):
  jid,kind,mode,deps=spec;dest=O/jid;rec=dest/'receipt.json';res=dest/'result.json';src=R/'src/v2'/f'phase10_campaign_{kind}.py'
  if rec.exists():
   rr=read(rec);assert rr['result_sha']==sha(res) and rr['script_sha']==sha(src)
   update(jid,status='COMPLETE',receipt=str(rec));return
  if state['jobs'][jid]['status'].startswith('BLOCKED'):return
  if state['jobs'][jid]['status']=='DEADLINE':return
  while time.time()<deadline:
   with guard:statuses=[state['jobs'][d]['status'] for d in deps]
   if all(t=='COMPLETE' for t in statuses):break
   if any(t.startswith(('BLOCKED','DEADLINE','SKIPPED')) for t in statuses):
    update(jid,status='SKIPPED_DEPENDENCY',dependency_states=statuses);return
   time.sleep(5)
  else:update(jid,status='DEADLINE');return
  attempt=state['jobs'][jid]['attempts']
  while attempt<3 and time.time()<deadline:
   attempt+=1;log=dest/f'attempt_{attempt}_{int(time.time())}.log'
   update(jid,status='RUNNING',attempts=attempt,log=str(log),start_utc=now());event(jid,dict(event='START',attempt=attempt,log=str(log)))
   start=time.monotonic();lastsize=-1;lastchange=time.monotonic()
   with log.open('w') as f:
    env=os.environ.copy();env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    cmd=[PY,'-u',str(src),mode,str(dest)]
    if kind=='cpu':cmd=['nice','-n','8']+cmd
    proc=subprocess.Popen(cmd,cwd=R,stdout=f,stderr=subprocess.STDOUT,start_new_session=True,env=env)
    update(jid,pid=proc.pid)
    deadline_hit=False;stall=False
    while proc.poll() is None:
     sz=log.stat().st_size
     if sz!=lastsize:lastsize=sz;lastchange=time.monotonic()
     if time.time()>=deadline or (O/'STOP').exists():
      deadline_hit=True;terminate(proc);break
     if shutil.disk_usage(B).free<80*2**30:
      terminate(proc);update(jid,status='BLOCKED_DISK_RESERVE');return
     # Log silence threshold generous enough for fitting/hash/compression. BDD has nested logs.
     children=[x.stat().st_mtime for x in dest.rglob('*.log')]
     if children and time.time()-max(children)<900:lastchange=time.monotonic()
     if time.monotonic()-lastchange>1800:
      stall=True;terminate(proc);break
     update(jid,elapsed_s=round(time.monotonic()-start),last_output_age_s=round(time.monotonic()-lastchange))
     time.sleep(10)
   if deadline_hit:update(jid,status='DEADLINE',reason='Budget or STOP requested',elapsed_s=time.monotonic()-start);event(jid,dict(event='STOP'));return
   if proc.returncode==0 and res.exists() and read(res).get('status')=='PASS':
    put(rec,dict(job=jid,source_commit=p['source_commit'],script_sha=sha(src),result_sha=sha(res),attempt=attempt,elapsed_s=time.monotonic()-start,utc=now()))
    update(jid,status='COMPLETE',elapsed_s=time.monotonic()-start,receipt=str(rec));event(jid,dict(event='COMPLETE',attempt=attempt));return
   tail=log.read_text(errors='replace')[-12000:]
   # Only known transient infrastructure signals retried. Assertions/config/metric errors persist as blockers.
   transient=stall or any(t in tail for t in ['Resource temporarily unavailable','Input/output error','Connection reset by peer','CUDA error: unknown error','CUDA driver initialization failed'])
   event(jid,dict(event='FAIL',returncode=proc.returncode,transient=transient,attempt=attempt,log=str(log)))
   if not transient or attempt>=3:
    update(jid,status='BLOCKED_REQUIRES_DIAGNOSIS',returncode=proc.returncode,reason='persistent or scientific failure; no blind auto-repair',tail=tail[-2000:]);return
   update(jid,status='PENDING_RETRY',reason='transient infrastructure or prolonged silence');time.sleep(30)
  update(jid,status='DEADLINE' if time.time()>=deadline else 'BLOCKED_RESTART_LIMIT')
 def lane(kind):
  for spec in JOBS:
   if spec[1]!=kind:continue
   try:job(spec)
   except Exception as e:
    update(spec[0],status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e));event(spec[0],dict(event='EXCEPTION',error=repr(e)))
 threads=[threading.Thread(target=lane,args=(k,),daemon=False) for k in ['cpu','gpu']]
 update()
 for t in threads:t.start()
 while any(t.is_alive() for t in threads):
  with guard:put(O/'heartbeat.json',dict(unix=time.time(),status=state['status'],jobs={k:v['status'] for k,v in state['jobs'].items()}))
  time.sleep(15)
 for t in threads:t.join()
 with guard:
  statuses={k:v['status'] for k,v in state['jobs'].items()}
  final='COMPLETE' if all(v=='COMPLETE' for v in statuses.values()) else 'CHECKPOINTED_WITH_BLOCKERS'
  update(status=final,finished_utc=now())
  put(O/'heartbeat.json',dict(unix=time.time(),status=final,jobs=statuses))
  put(O/'campaign_summary.json',dict(status=final,source_commit=p['source_commit'],baseline_commit=p['baseline_commit'],jobs=state['jobs'],receipts={k:sha(O/k/'receipt.json') for k,v in statuses.items() if v=='COMPLETE'},scope=p['scope']))
  print(final,statuses,flush=True)
if __name__=='__main__':
 if len(sys.argv)>2 and sys.argv[2]=='prepare':prepare()
 else:run()
