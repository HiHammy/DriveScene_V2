from pathlib import Path
import json,sys,subprocess,time,socket,shutil,hashlib,traceback,csv
P=Path(__file__).parent
ROOT=Path(r"C:\Users\Michael\CARLA_0.9.16")
E=P.parent/'DriveScene_Phase9_Evidence'/'9B'; R=E/'collection_v1';D=R/'holdout'
CAP=20*1024**3
cfg=ROOT/'CarlaUE4'/'Config'/'DefaultEngine.ini'
original=cfg.read_bytes()
assert b'Town01_Opt.Town01_Opt' in original
plan=json.loads((R/'holdout_plan_rev2.json').read_text())
protocol=json.loads((R/'protocol_rev2.json').read_text())
assert hashlib.sha256((R/'holdout_plan_rev2.json').read_bytes()).hexdigest()==protocol['plan_hash']['holdout']
audit=json.loads((R/'development_audit_rev2.json').read_text());assert audit['status']=='PASS' and audit['episodes']==40 and audit['plan_hash']==protocol['plan_hash'];assert len(plan)==80 and all(x['split']=='holdout' for x in plan);D.mkdir(exist_ok=True)
a=R/'holdout_attempts_rev2';a.mkdir(exist_ok=True);(R/'config_before_collection.ini').write_bytes(original)
def dump(p,obj):
 tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2));tmp.replace(p)
def total_bytes():return sum(p.stat().st_size for p in E.rglob('*') if p.is_file())
def port_closed():
 with socket.socket() as s:s.settimeout(.3);return s.connect_ex(('127.0.0.1',2000))!=0
def weather_pair_check(spec):
 if spec['family']!='weather' or spec['challenge']:return
 prior=D/(spec['pair_id']+'_challenge')/'reference'/'actor_states.csv'
 curr=D/spec['id']/'reference'/'actor_states.csv'
 aa=list(csv.DictReader(prior.open(newline='')));bb=list(csv.DictReader(curr.open(newline='')))
 assert len(aa)==len(bb)
 err=max(abs(float(x[k])-float(y[k])) for x,y in zip(aa,bb) for k in ('world_x','world_y','world_z'));assert err<1e-3,('weather trajectory mismatch',err)
 dump(D/spec['id']/'weather_pair_gate.json',dict(status='PASS',max_position_diff_m=err))
results=[];started=time.monotonic()
try:
 for spec in plan:
  name=spec['id'];out=D/name
  if (out/'reference_gate.json').exists():
   results.append(json.loads((out/'reference_gate.json').read_text())['raw_result']);continue
  assert not out.exists(),('unreviewed partial data',out)
  used=total_bytes();assert used+512*1024**2<CAP,('storage cap reserve',used)
  assert shutil.disk_usage(E).free>80*1024**3
  okay=False
  for attempt in range(2):
   assert port_closed(), 'RPC port occupied, no unrelated process touched'
   cfg.write_bytes(original.replace(b'Town01_Opt.Town01_Opt',(spec['map']+'.'+spec['map']).encode()))
   f=a/f'{name}_attempt{attempt}.json';dump(f,spec)
   log=a/f'{name}_attempt{attempt}.log'
   proc=subprocess.Popen([str(ROOT/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=ROOT)
   try:
    with log.open('w') as stream:
     completed=subprocess.run([sys.executable,'-u',str(P/'phase9_B_capture_worker_rev2.py'),str(f),str(out)],stdout=stream,stderr=subprocess.STDOUT,timeout=180)
    okay=completed.returncode==0 and (out/'reference_gate.json').exists()
   except subprocess.TimeoutExpired:okay=False
   finally:
    subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=30)
    cfg.write_bytes(original);time.sleep(3)
   if okay:break
   if out.exists():out.rename(a/f'{name}_attempt{attempt}_partial')
   used=total_bytes()
   if used+512*1024**2>=CAP:break
  assert okay,('collection gate failed after retry',name)
  weather_pair_check(spec)
  results.append(json.loads((out/'reference_gate.json').read_text())['raw_result'])
  used=total_bytes();assert used<CAP,('cap exceeded',used)
  status=dict(status='RUNNING',completed=len(results),planned=80,current=name,total_9B_bytes=used,rgb_frames=sum(v['rgb_frames'] for v in results),keyframes=sum(v['primary_rgb_depth_pairs'] for v in results),elapsed_wall_seconds=time.monotonic()-started,results=results)
  dump(R/'holdout_progress_rev2.json',status);print(name,len(results),'/80',used,'bytes',flush=True)
 dump(R/'holdout_summary_rev2.json',dict(status='PASS',completed=80,results=results,holdout_started=True,elapsed_wall_seconds=time.monotonic()-started,total_9B_bytes=total_bytes()))
except BaseException as e:
 traceback.print_exc();dump(R/'holdout_failure_rev2.json',dict(status='STOPPED',completed=len(results),reason=repr(e),results=results,total_9B_bytes=total_bytes()));raise
finally:cfg.write_bytes(original)


