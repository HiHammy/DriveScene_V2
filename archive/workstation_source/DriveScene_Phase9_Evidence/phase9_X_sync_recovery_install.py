"""Pre-inference infrastructure-only recovery after repeated pre-first-tick CARLA RPC failure."""
from pathlib import Path
import json, hashlib, shutil, py_compile
B=Path('/mnt/c/Users/Michael/Downloads');P=B/'DriveScene_Phase9_Preparation';E=B/'DriveScene_Phase9_Evidence';X=E/'9X';C=X/'collection';A=C/'attempts';R=Path('/home/michael/DriveScene-phase9/src/v2')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,z):p.write_text(json.dumps(z,indent=2)+'\n')
assert read(X/'supervisor/status.json')['status']=='STOPPED_WITH_ERROR' and not (X/'supervisor/lock').exists()
assert not (X/'adapted/9C/holdout').exists() and not (X/'original/9C/holdout').exists()
assert read(C/'progress.json')['episodes']==50
plan=sha(C/'fresh_plan.json');assert plan==read(C/'protocol.json')['plan_sha256']
name='fresh_merge_cut_in_01_challenge';logs=sorted(A.glob(name+'_*.log'))
assert len(logs)>=2
def infra(p):
 s=p.read_text(errors='replace')
 return 'phase9_B_capture.py' in s and 'world.apply_settings(settings)' in s and 'time-out of 30000ms' in s and 'camera pairs' not in s and 'EPISODE PASS' not in s
assert all(infra(p) for p in logs[-2:]),[p.name for p in logs]
backup=C/'infrastructure_sync_recovery_original';backup.mkdir(exist_ok=False)
old=P/'phase9_B_capture.py';ow=P/'phase9_X_capture_support_worker.py';controller=P/'phase9_X_capture.py';analysis=R/'phase9_X_analysis.py'
for f in (old,ow,controller,analysis):shutil.copy2(f,backup/f.name)
# Same fixed delta, render settings, scene specs, trajectories, camera, labels and gate.
# Change only when synchronous mode becomes active, before scripted actor initialization.
base=P/'phase9_X_capture_sync_support_base.py'
s=old.read_text(encoding='utf-8-sig')
block="  settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=DT;settings.no_rendering_mode=False\n  world.apply_settings(settings)\n"
assert s.count(block)==1
s=s.replace(block,'');needle=' try:\n  for role in roles:\n'
assert s.count(needle)==1
s=s.replace(needle,' try:\n'+block+'  print("SYNC INIT: fixed timestep configured before actor spawn",flush=True)\n  for role in roles:\n')
base.write_text(s)
worker=P/'phase9_X_capture_sync_support_worker.py'
s=ow.read_text(encoding='utf-8-sig');assert s.count('import phase9_B_capture as b')==1
worker.write_text(s.replace('import phase9_B_capture as b','import phase9_X_capture_sync_support_base as b'))
s=controller.read_text(encoding='utf-8-sig')
needle="assert sha(P/'phase9_X_capture_support_worker.py')==read(R/'semantic_support_revision.json')['worker_sha256']"
assert s.count(needle)==1
s=s.replace(needle,needle+"""
 revision=read(R/'infrastructure_sync_recovery.json')
 assert revision['fresh_plan_sha256']==sha(R/'fresh_plan.json')
 assert revision['original_support_worker_sha256']==sha(P/'phase9_X_capture_support_worker.py')
 assert revision['original_base_sha256']==sha(P/'phase9_B_capture.py')
 assert revision['sync_base_sha256']==sha(P/'phase9_X_capture_sync_support_base.py')
 assert revision['sync_worker_sha256']==sha(P/'phase9_X_capture_sync_support_worker.py')
 assert revision['revised_controller_sha256']==sha(Path(__file__))""")
needle="   success=False\n   for attempt in range(2):"
assert s.count(needle)==1
s=s.replace(needle,"""   success=False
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
    engine=P/('phase9_X_capture_sync_support_worker.py' if mode=='sync' else 'phase9_X_capture_support_worker.py')""")
needle="str(P/'phase9_X_capture_support_worker.py'),str(f),str(out)"
assert s.count(needle)==1
s=s.replace(needle,"str(engine),str(f),str(out)")
needle='      raw=gate(spec,out);success=True'
assert s.count(needle)==1
s=s.replace(needle,"""      raw=gate(spec,out)
      dump(out/'capture_engine_revision.json',dict(mode=mode,worker_sha256=sha(engine),base_sha256=sha(P/('phase9_X_capture_sync_support_base.py' if mode=='sync' else 'phase9_B_capture.py')),scenario_unchanged=True,plan_sha256=sha(R/'fresh_plan.json')))
      success=True""")
s=s.replace("assert success,('two attempts failed',name)","assert success,('bounded infrastructure recovery attempts exhausted',name)")
needle="  dump(R/'summary.json',dict(status='PASS',episodes=80,primary_frames=3200,bytes=size(),plan_sha256=sha(R/'fresh_plan.json'),results=results))"
assert s.count(needle)==1
s=s.replace(needle,"""  modes={}
  for spec in specs:
   p=D/spec['id']/'capture_engine_revision.json'
   modes[spec['id']]=read(p)['mode'] if p.exists() else 'original_pre_recovery'
  dump(R/'summary.json',dict(status='PASS',episodes=80,primary_frames=3200,bytes=size(),plan_sha256=sha(R/'fresh_plan.json'),capture_modes=modes,sync_repaired_episodes=[e for e,m in modes.items() if m=='sync'],results=results))""")
controller.write_text(s)
# Validates syntax before installing while preserving the frozen plan and originals.
for f in (base,worker,controller):
 py_compile.compile(str(f),doraise=True);shutil.copy2(f,R/f.name)
dump(C/'infrastructure_sync_recovery.json',dict(status='FROZEN_BEFORE_FRESH_INFERENCE',reason='Two exact-spec pre-first-camera failures at world.apply_settings with simulator connection refused. Hypothesis: asynchronous actor initialization is implicated; configure same synchronous fixed-step settings before actor spawn. No change to scene seed, plan, frames, weather, trajectory, camera, labels, gate or model. Only use revised ordering after two documented equivalent infrastructure failures. Maximum two recovery attempts; no random replacements.',trigger=name,trigger_logs=[dict(name=p.name,sha256=sha(p)) for p in logs[-2:]],fresh_plan_sha256=plan,original_controller_sha256=sha(backup/controller.name),original_support_worker_sha256=sha(ow),original_base_sha256=sha(old),sync_base_sha256=sha(base),sync_worker_sha256=sha(worker),revised_controller_sha256=sha(controller),limitation='Initialization order differs on explicitly repaired episodes; disclose this separately and retain original unsupported-scenario rules. Root cause of simulator crash not proven. No learned inference run yet.'))
print('FROZEN recovery',name,'plan',plan,'current saved episodes',read(C/'progress.json')['episodes'])
