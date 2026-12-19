from pathlib import Path
import json,hashlib,time,subprocess,sys,os
R=Path('/home/michael/DriveScene-phase10')
D=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_Campaign_20261218_1045/C_nuscenes_repair_v2')
source=R/'src/v2/phase10_campaign_cpu_c_v2.py'
p=json.loads((D/'protocol.json').read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def put(n,x):
 f=D/n;tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(x,indent=2,allow_nan=False));tmp.replace(f)
assert sha(source)==p['source_new_sha'] and sha(R/'configs/v2/phase67_scaling_split.json')==p['split_sha']
limit=min(1800,p['deadline_unix']-time.time());assert limit>0 and not (D/'receipt.json').exists()
start=time.time()
put('repair_status.json',dict(status='RUNNING',unix=start,source_sha=sha(source)))
with (D/'attempt_1.log').open('x') as log:
 try:r=subprocess.run(['nice','-n','8',sys.executable,'-u',str(source),'C',str(D)],cwd=R,stdout=log,stderr=subprocess.STDOUT,timeout=limit)
 except subprocess.TimeoutExpired:
  put('repair_status.json',dict(status='BLOCKED_TIMEOUT',unix=time.time()));raise
if r.returncode or not (D/'result.json').exists() or json.loads((D/'result.json').read_text())['status']!='PASS':
 put('repair_status.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',returncode=r.returncode,unix=time.time()));sys.exit(2)
put('receipt.json',dict(status='PASS',source_sha=sha(source),result_sha=sha(D/'result.json'),protocol_sha=sha(D/'protocol.json'),elapsed_s=time.time()-start))
put('repair_status.json',dict(status='COMPLETE',unix=time.time(),receipt='receipt.json'))
