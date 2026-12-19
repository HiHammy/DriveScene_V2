#!/usr/bin/env python3
"""Locally queued Phase10 jobs. Queue only source-reviewed jobs; no scientific auto-tuning."""
import pathlib, json, time, hashlib, subprocess, sys, os, signal, fcntl
R=pathlib.Path('/home/michael/DriveScene-phase10')
O=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Expanded_Evidence')
P='/home/michael/DriveScene/.venv-phase2/bin/python'
def put(p,v):
 p.parent.mkdir(parents=True,exist_ok=True); t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(v,indent=2));t.replace(p)
def read(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def state(status,**k):
 put(O/'status.json',dict(status=status,unix=time.time(),**k))
def beat(job,attempt):
 put(O/'heartbeat.json',dict(job=job,attempt=attempt,unix=time.time()))
def run():
 O.mkdir(exist_ok=True);lock=(O/'supervisor.lock').open('w')
 try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 except BlockingIOError:return
 jobs=read(O/'queue.json')['jobs']
 assert len({j['id'] for j in jobs})==len(jobs)
 for j in jobs:
  jid=j['id'];assert jid.replace('_','').isalnum()
  src=(R/j['script']).resolve();assert src.is_relative_to(R/'src/v2') and src.suffix=='.py'
  assert sha(src)==j['sha256'],f'Frozen script hash mismatch: {jid}'
  dest=O/jid;dest.mkdir(exist_ok=True); receipt=dest/'receipt.json'; result=dest/'result.json'
  if receipt.exists():
   prev=read(receipt);assert prev['script_sha']==j['sha256'] and prev['result_sha']==sha(result)
   continue
  timeout=int(j['timeout_seconds']);assert 60<=timeout<=43200
  for attempt in range(1,4):
   log=dest/f'attempt_{int(time.time())}_{attempt}.log';state('RUNNING',job=jid,attempt=attempt,log=str(log));beat(jid,attempt)
   with log.open('w') as f:
    proc=subprocess.Popen([P,'-u',str(src),str(dest),jid],cwd=R,stdout=f,stderr=subprocess.STDOUT,start_new_session=True);start=time.monotonic()
    while proc.poll() is None:
     beat(jid,attempt)
     if time.monotonic()-start>timeout:
      f.write('\nSUPERVISOR TIMEOUT\n');f.flush();os.killpg(proc.pid,signal.SIGTERM)
      try:proc.wait(30)
      except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
      break
     time.sleep(5)
   if proc.returncode==0 and result.exists() and read(result).get('status')=='PASS' and read(result).get('job_id')==jid:
    put(receipt,dict(job_id=jid,script_sha=j['sha256'],result_sha=sha(result),attempt=attempt,unix=time.time()));break
   print('job failed',jid,attempt,log,flush=True)
  else:state('BLOCKED_REQUIRES_DIAGNOSIS',job=jid,log=str(log));return
 state('IDLE_QUEUE_EXHAUSTED',verified_jobs=[j['id'] for j in jobs],note='Implement next research job before enqueue; not complete Phase10.')
if __name__=='__main__':
 try:run()
 except Exception as e:
  state('BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e));raise
