"""New paired CARLA confirmation cohort; never modifies 9B."""
from pathlib import Path
import json,sys,subprocess,time,socket,shutil,hashlib,traceback,csv,random,math
import carla
sys.path.insert(0,str(Path(__file__).parent))
import phase9_B_pilot_retry2 as b
P=Path(__file__).parent
ROOT=Path.home()/'CARLA_0.9.16'
OLD=P.parent/'DriveScene_Phase9_Evidence'/'9B'/'collection_v1'
X=P.parent/'DriveScene_Phase9_Evidence'/'9X'
R=X/'collection';D=R/'holdout';A=R/'attempts'
CAP=18*1024**3
def dump(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def port_closed():
 with socket.socket() as s:s.settimeout(.3);return s.connect_ex(('127.0.0.1',2000))!=0
def size():return sum(p.stat().st_size for p in R.rglob('*') if p.is_file())
def plan():
 R.mkdir(parents=True,exist_ok=True)
 dest=R/'fresh_plan.json'
 if dest.exists():
  pr=read(R/'protocol.json');assert sha(dest)==pr['plan_sha256'];return read(dest)
 old=read(OLD/'development_plan_rev2.json')+read(OLD/'holdout_plan_rev2.json')
 templates=read(OLD/'holdout_plan_rev2.json')
 used={(s['map'],tuple(s['route']),s['start_index']) for s in old}
 base=ROOT/'CarlaUE4'/'Content'/'Carla'/'Maps'/'OpenDrive'
 catalog={town:b.path_catalog(carla.Map(town,(base/(town+'.xodr')).read_text())) for town in {s['map'] for s in templates}}
 fresh=[];pairs={}
 for s in templates:
  if s['pair_id'] not in pairs:
   seed=9261700+len(pairs);rng=random.Random(seed);route=tuple(s['route']);pts=catalog[s['map']][route]
   choices=[i for i in range(12,min(100,len(pts)-125)+1) if (s['map'],route,i) not in used and abs(i-s['start_index'])>=5]
   assert choices,('no fresh route start',s['pair_id'])
   start=rng.choice(choices);used.add((s['map'],route,start))
   pairs[s['pair_id']]=dict(seed=seed,start_index=start,ego_speed_mps=round(rng.uniform(3.8,4.3),3),lead_gap_m=round(rng.uniform(16.5,19),3),brake_start_s=round(rng.uniform(2.7,3.5),3),crossing_x_m=round(rng.uniform(23,29),3),occluder_gap_m=round(rng.uniform(11,13),3),target_gap_m=round(rng.uniform(22.5,24.5),3),incursion_onset_s=round(rng.uniform(2.6,3.4),3))
  q=dict(s,**{}) ; q.update(pairs[s['pair_id']]);q['pair_id']=s['pair_id'].replace('holdout_','fresh_',1);q['id']=q['pair_id']+('_challenge' if s['challenge'] else '_control');fresh.append(q)
 assert len(fresh)==80 and len(pairs)==40
 assert not ({s['seed'] for s in fresh}&{s['seed'] for s in old})
 dump(dest,fresh);dump(R/'protocol.json',dict(status='FROZEN_BEFORE_COLLECTION',plan_sha256=sha(dest),episodes=80,pairs=40,source_template_sha=sha(OLD/'holdout_plan_rev2.json'),capture_worker_sha=sha(P/'phase9_B_capture_worker_rev2.py'),limitations='Fresh scenarios: new seeds, unique route starts, re-randomized scripted event parameters, reused CARLA maps and route families. Not independent maps or real-world validation. Gate failures preserved; no model-based exclusions.'))
 return fresh
def gate(spec,out):
 g=read(out/'reference_gate.json');raw=g['raw_result'];assert raw['rgb_frames']==200 and raw['primary_rgb_depth_pairs']==40
 # All actual sensor hashes checked again independently in WSL scorer or manifest.
 if spec['family']=='weather' and not spec['challenge']:
  aa=list(csv.DictReader((D/(spec['pair_id']+'_challenge')/'reference'/'actor_states.csv').open(newline='')))
  bb=list(csv.DictReader((out/'reference'/'actor_states.csv').open(newline='')))
  assert len(aa)==len(bb)
  err=max(abs(float(x[k])-float(y[k])) for x,y in zip(aa,bb) for k in ('world_x','world_y','world_z'));assert err<1e-3
  dump(out/'weather_pair_gate.json',dict(status='PASS',max_position_diff_m=err))
 return raw
def main():
 specs=plan()
 if '--plan-only' in sys.argv:print('Frozen',len(specs),flush=True);return
 D.mkdir(exist_ok=True);A.mkdir(exist_ok=True)
 cfg=ROOT/'CarlaUE4'/'Config'/'DefaultEngine.ini';original=cfg.read_bytes()
 assert b'Town01_Opt.Town01_Opt' in original
 assert sha(P/'phase9_B_capture_worker_rev2.py')==read(R/'protocol.json')['capture_worker_sha']
 assert sha(P/'phase9_X_capture_support_worker.py')==read(R/'semantic_support_revision.json')['worker_sha256']
 revision=read(R/'infrastructure_sync_recovery.json')
 assert revision['fresh_plan_sha256']==sha(R/'fresh_plan.json')
 assert revision['original_support_worker_sha256']==sha(P/'phase9_X_capture_support_worker.py')
 assert revision['original_base_sha256']==sha(P/'phase9_B_capture.py')
 assert revision['sync_base_sha256']==sha(P/'phase9_X_capture_sync_support_base.py')
 assert revision['sync_worker_sha256']==sha(P/'phase9_X_capture_sync_support_worker.py')
 assert revision['revised_controller_sha256']==sha(Path(__file__))
 results=[];start=time.monotonic()
 try:
  for spec in specs:
   name=spec['id'];out=D/name
   if (out/'reference_gate.json').exists():
    results.append(gate(spec,out));continue
   if out.exists():out.rename(A/(name+'_interrupted_'+str(time.time_ns())))
   success=False
   # Only infrastructure failures before the first recorded camera pair justify a
   # change in initialization ordering; semantic scenario support never triggers retries.
   def infra_failure(log):
    t=log.read_text(errors='replace')
    return ('phase9_B_capture.py' in t and 'world.apply_settings(settings)' in t
       and 'time-out of 30000ms' in t and 'camera pairs' not in t and 'EPISODE PASS' not in t)
   def has_repair_evidence():
    return sum(infra_failure(q) for q in A.glob(name+'_*.log'))>=2
   modes=['sync','sync'] if has_repair_evidence() else ['original','original','sync','sync']
   for attempt,mode in enumerate(modes):
    if mode=='sync' and not has_repair_evidence():break
    engine=P/('phase9_X_capture_sync_support_worker.py' if mode=='sync' else 'phase9_X_capture_support_worker.py')
    assert shutil.disk_usage(R).free>80*1024**3 and size()+512*1024**2<CAP
    assert port_closed(),'port 2000 occupied; preserving unrelated process'
    stamp=str(time.time_ns());f=A/(name+'_'+stamp+'.json');dump(f,spec)
    cfg.write_bytes(original.replace(b'Town01_Opt.Town01_Opt',(spec['map']+'.'+spec['map']).encode()))
    proc=None
    try:
     proc=subprocess.Popen([str(ROOT/'CarlaUE4.exe'),'-quality-level=Low','-windowed','-ResX=640','-ResY=360','-nosound','-carla-rpc-port=2000','-fps=20'],cwd=ROOT)
     with (A/(name+'_'+stamp+'.log')).open('w') as log:
      r=subprocess.run([sys.executable,'-u',str(engine),str(f),str(out)],stdout=log,stderr=subprocess.STDOUT,timeout=180)
     if r.returncode==0 and (out/'reference_gate.json').exists():
      raw=gate(spec,out)
      dump(out/'capture_engine_revision.json',dict(mode=mode,worker_sha256=sha(engine),base_sha256=sha(P/('phase9_X_capture_sync_support_base.py' if mode=='sync' else 'phase9_B_capture.py')),scenario_unchanged=True,plan_sha256=sha(R/'fresh_plan.json')))
      success=True
    except (subprocess.TimeoutExpired,AssertionError):traceback.print_exc()
    finally:
     if proc is not None and proc.poll() is None:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True,timeout=30)
     cfg.write_bytes(original);time.sleep(3)
    if success:break
    if out.exists():out.rename(A/(name+'_partial_'+stamp))
   assert success,('bounded infrastructure recovery attempts exhausted',name)
   results.append(raw);dump(R/'progress.json',dict(status='RUNNING',episodes=len(results),planned=80,bytes=size(),elapsed_s=time.monotonic()-start));print(name,len(results),'/80',flush=True)
  assert len(results)==80
  modes={}
  for spec in specs:
   p=D/spec['id']/'capture_engine_revision.json'
   modes[spec['id']]=read(p)['mode'] if p.exists() else 'original_pre_recovery'
  dump(R/'summary.json',dict(status='PASS',episodes=80,primary_frames=3200,bytes=size(),plan_sha256=sha(R/'fresh_plan.json'),capture_modes=modes,sync_repaired_episodes=[e for e,m in modes.items() if m=='sync'],results=results))
 finally:cfg.write_bytes(original)
if __name__=='__main__':main()


