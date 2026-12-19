from pathlib import Path
import hashlib,json,shutil,py_compile
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
PREP=BASE.parent/'DriveScene_Phase9_Preparation';ROOT=Path('/home/michael/DriveScene-phase9/src/v2')
X=BASE/'9X';R=X/'collection'
assert json.loads((X/'supervisor/status.json').read_text())['status']=='STOPPED_WITH_ERROR'
assert not (X/'supervisor/lock').exists()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
orig=PREP/'phase9_B_capture.py'
s=orig.read_text(encoding='utf-8-sig')
block="  settings=world.get_settings();settings.synchronous_mode=True;settings.fixed_delta_seconds=DT;settings.no_rendering_mode=False\n  world.apply_settings(settings)\n"
assert s.count(block)==1
s=s.replace(block,'')
target=' try:\n  for role in roles:\n'
assert s.count(target)==1
s=s.replace(target,' try:\n'+block+'  print("SYNC INIT: configured fixed timestep before actor spawn",flush=True)\n  for role in roles:\n')
b=PREP/'phase9_X_capture_sync_base.py';b.write_text(s)
worker=PREP/'phase9_X_capture_sync_worker.py'
old=PREP/'phase9_B_capture_worker_rev2.py';s=old.read_text(encoding='utf-8-sig');assert s.count('import phase9_B_capture as b')==1
worker.write_text(s.replace('import phase9_B_capture as b','import phase9_X_capture_sync_base as b'))
p=PREP/'phase9_X_capture.py';backup=R/'attempts'/'controller_pre_sync_revision.py'
assert not backup.exists()
shutil.copy2(p,backup)
s=p.read_text(encoding='utf-8-sig')
needle='   success=False\n   for attempt in range(2):\n'
assert s.count(needle)==1
s=s.replace(needle,'''   success=False
   # Reuse identical frozen spec. Fall back only for documented pre-capture RPC failure.
   def infra_failure(log):
    t=log.read_text(errors='replace')
    return 'time-out of 30000ms' in t and 'world.apply_settings(settings)' in t and 'camera pairs' not in t
   prior=[q for q in A.glob(name+'_*.log') if infra_failure(q)]
   modes=['sync','sync'] if len(prior)>=2 else ['original','original','sync','sync']
   for attempt,mode in enumerate(modes):
    if mode=='sync' and len([q for q in A.glob(name+'_*.log') if infra_failure(q)])<2:break
    worker=P/('phase9_X_capture_sync_worker.py' if mode=='sync' else 'phase9_B_capture_worker_rev2.py')
    if mode=='sync':
     revision=read(R/'infrastructure_repair.json')
     assert sha(worker)==revision['sync_worker_sha256'] and sha(P/'phase9_X_capture_sync_base.py')==revision['sync_base_sha256']
''')
s=s.replace("str(P/'phase9_B_capture_worker_rev2.py'),str(f),str(out)","str(worker),str(f),str(out)")
s=s.replace("raw=gate(spec,out);success=True","raw=gate(spec,out);success=True\n      dump(out/'capture_engine_revision.json',dict(worker=worker.name,mode=mode,worker_sha256=sha(worker),scenario_unchanged=True))")
p.write_text(s)
for f in (p,b,worker):
 py_compile.compile(str(f),doraise=True)
 shutil.copy2(f,ROOT/f.name)
x=dict(status='FROZEN_INFRASTRUCTURE_REPAIR',reason='CARLA engine NULL access violation before first captured tick; repeated exact-spec retries failed while initial actors were being created. Hypothesis: timing of asynchronous actor initialization. Enable exact same fixed-delta synchronous settings before spawning actors. No changes to scenario specs, maps, seed, actor selection, paths, camera, weather, capture cadence, reference gates, or model.',limitation='Initialization ordering differs for repaired episodes only; compare and disclose provenance. No claim source of engine crash conclusively identified. No outcome-based exclusions.',original_controller_sha256=sha(backup),original_worker_sha256=sha(old),original_base_sha256=sha(orig),sync_base_sha256=sha(b),sync_worker_sha256=sha(worker),revised_controller_sha256=sha(p),fresh_plan_sha256=sha(R/'fresh_plan.json'))
(R/'infrastructure_repair.json').write_text(json.dumps(x,indent=2))
print('FROZEN SYNC REPAIR',json.dumps(x,indent=2))
