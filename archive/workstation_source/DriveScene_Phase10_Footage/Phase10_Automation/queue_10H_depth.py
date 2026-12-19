from pathlib import Path
import shutil,hashlib,json,subprocess,py_compile,time
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage');R=Path('/home/michael/DriveScene-phase10');O=B/'Phase10_Expanded_Evidence';A=B/'Phase10_Automation';D=Path('/home/michael/DriveScene/third_party/Depth-Anything-V2')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
assert json.loads((O/'status.json').read_text())['status']=='IDLE_QUEUE_EXHAUSTED'
assert shutil.disk_usage(O).free>12*1024**3
src='src/v2/phase10_H_depth_cache.py'
shutil.copy2(A/Path(src).name,R/src);py_compile.compile(str(R/src),doraise=True)
files=[D/'checkpoints/depth_anything_v2_vits.pth',*sorted((D/'depth_anything_v2').rglob('*.py'))]
for n in ('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1'):
 files.extend(B/n/'freeze'/f for f in ('clip_manifest_private.csv','frame_schedule.csv','protocol.json'))
jid='10H_relative_depth_cache';dest=O/jid;dest.mkdir(exist_ok=False)
proto=dict(status='FROZEN_BEFORE_INFERENCE',script_sha256=sha(R/src),frozen_files={str(p):sha(p) for p in files},scope='All 30 original windows; original 2Hz endpoints plus four equal subdivisions of each source-frame interval nominal 8Hz; 197 unique frames per window; 5910 total; Depth Anything V2 relative ViTS existing frozen model; RGB only; input size 518, full resolution float32 then center stride4 cache. No metric distance, independent ground truth, calibration or temporal accuracy claim.',purpose='Precompute fixed relative depth predictions for subsequent matched temporal consistency and error analysis; no tuning.')
put(dest/'protocol.json',proto)
q=json.loads((O/'queue.json').read_text());q['jobs'].append(dict(id=jid,script=src,sha256=sha(R/src),timeout_seconds=21600));put(O/'queue.json',q)
put(O/'status.json',dict(status='QUEUED',job=jid));put(O/'heartbeat.json',dict(job=jid,unix=time.time()))
p=R/'docs/V2/phase10_project_log.md'
with p.open('a') as f:f.write('\n10H fixed relative depth cache queued ahead of full 10G calibration feasibility analysis to use idle GPU. 5910 frames (1500 original 2Hz plus nested nominal 8Hz source frames), 30 frozen clips, existing Depth Anything V2 ViTS weights, no metric claim. Protocol and exact code/weight/input hashes frozen before prediction; raw stride4 maps, frame CSV and visual samples saved privately. Separate GPU workload, no dependency on verified intrinsics.\n')
subprocess.run(['git','-C',str(R),'add','--',src,'docs/V2/phase10_project_log.md'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Queue frozen Tesla relative depth inference at matched cadence'],check=True)
print('QUEUED',jid)
