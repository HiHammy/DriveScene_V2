from pathlib import Path
import shutil,hashlib,json,subprocess,py_compile,time
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage');R=Path('/home/michael/DriveScene-phase10');O=B/'Phase10_Expanded_Evidence';A=B/'Phase10_Automation';M=Path('/home/michael/DriveScene')
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
assert json.loads((O/'status.json').read_text())['status']=='IDLE_QUEUE_EXHAUSTED'
assert shutil.disk_usage(O).free>20*1024**3
src='src/v2/phase10_J_perception_cache.py';shutil.copy2(A/Path(src).name,R/src);py_compile.compile(str(R/src),doraise=True)
jid='10J_perception_cache';dest=O/jid;dest.mkdir(exist_ok=False)
weights={M/'models/v1/yolov8m.pt':'5d4a90cdc7a21786cc59cd19778e9eafff836df9e2da32524737c7ee6efe4fe5',M/'models/v2/segformer_b2_8k_recovered_20261214_best.pt':'6d83858a79d58052ee045165d0308faa69cf6c50517fa4579a1ebdbdc99f9f79',Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'):'f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec'}
for p,h in weights.items():assert sha(p)==h,p
files=list(weights)+[R/'configs/v2/phase4_detector_smoke.json',R/'src/v2/evaluate_phase3_semantic_gated_free_space.py',O/'10H_relative_depth_cache/protocol.json']
for run in ('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1'):
 files.extend(B/run/'freeze'/f for f in ('clip_manifest_private.csv','frame_schedule.csv'))
put(dest/'protocol.json',dict(status='FROZEN_BEFORE_INFERENCE',script_sha=sha(R/src),hashes={str(p):sha(p) for p in files},scope='Exact 5910 frames from 10H depth cache; original frozen detector configuration and segmentation/appearance checkpoints; preserve full masks and features; 0.35 display-only threshold, raw cache 0.1; nominal 8Hz combined videos, no label/accuracy claim.'))
q=json.loads((O/'queue.json').read_text());q['jobs'].append(dict(id=jid,script=src,sha256=sha(R/src),timeout_seconds=21600));put(O/'queue.json',q);put(O/'status.json',dict(status='QUEUED',job=jid));put(O/'heartbeat.json',dict(job=jid,unix=time.time()))
p=R/'docs/V2/phase10_project_log.md'
with p.open('a') as f:f.write('\n10H relative-depth cache completed. 10J matched-cadence frozen detection, segmentation, appearance and integrated depth/segmentation/box video cache queued (5910 frames; no ground truth). Downstream association ablation remains pending.\n')
subprocess.run(['git','-C',str(R),'add','--',src,'docs/V2/phase10_project_log.md'],check=True);subprocess.run(['git','-C',str(R),'commit','-m','Queue frozen matched-cadence perception cache and combined videos'],check=True)
