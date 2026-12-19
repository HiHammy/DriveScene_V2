from pathlib import Path
import hashlib,json,shutil,py_compile
B=Path('/mnt/c/Users/Michael/Downloads'); P=B/'DriveScene_Phase9_Preparation'; X=B/'DriveScene_Phase9_Evidence/9X'; C=X/'collection'; A=C/'attempts'; D=C/'holdout'; R=Path('/home/michael/DriveScene-phase9/src/v2')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
assert read(X/'supervisor/status.json')['status']=='STOPPED_WITH_ERROR'
assert not (X/'supervisor/lock').exists()
assert not (X/'adapted/9C/holdout').exists() and not (X/'original/9C/holdout').exists()
plan=read(C/'fresh_plan.json'); plan_hash=sha(C/'fresh_plan.json')
assert plan_hash==read(C/'protocol.json')['plan_sha256']
backup=C/'semantic_support_revision_original';backup.mkdir(exist_ok=False)
controller=P/'phase9_X_capture.py';oldworker=P/'phase9_B_capture_worker_rev2.py';analysis=R/'phase9_X_analysis.py';guard=R/'phase9_X_visibility_guard.py'
for p in (controller,oldworker,analysis,guard):shutil.copy2(p,backup/p.name)
worker=P/'phase9_X_capture_support_worker.py'
s=oldworker.read_text(encoding='utf-8-sig')
a=s.index("if f in ('lead_braking','pedestrian_crossing','merge_cut_in'):assert positive")
s=s[:a]+"""supported=True
if f in ('lead_braking','pedestrian_crossing','merge_cut_in'):supported=positive==spec['challenge']
if f=='occlusion_reappearance':
 n=result['occlusion_proxy_rgb_frames'];supported=(0<n<result['rgb_frames']) if spec['challenge'] else n==0
if f=='weather':supported=not positive
b.dump(out/'reference_gate.json',{'status':'PASS','raw_result':result,'event_supported':bool(supported),'scope':'Sensor integrity only; event support evaluated separately. No learned inference or exclusion.'})
"""
worker.write_text(s)
s=controller.read_text(encoding='utf-8-sig')
needle="assert sha(P/'phase9_B_capture_worker_rev2.py')==read(R/'protocol.json')['capture_worker_sha']"
assert s.count(needle)==1
s=s.replace(needle,needle+"\n assert sha(P/'phase9_X_capture_support_worker.py')==read(R/'semantic_support_revision.json')['worker_sha256']")
s=s.replace("str(P/'phase9_B_capture_worker_rev2.py'),str(f),str(out)","str(P/'phase9_X_capture_support_worker.py'),str(f),str(out)")
controller.write_text(s)
s=analysis.read_text()
old="""  if spec['family'] in ('lead_braking','pedestrian_crossing','merge_cut_in'):assert (overlap>0)==spec['challenge']
  if spec['family']=='occlusion_reappearance':assert (0<occ<200) if spec['challenge'] else occ==0
  if spec['family']=='weather':
   assert overlap==0
"""
new="""  support=True
  if spec['family'] in ('lead_braking','pedestrian_crossing','merge_cut_in'):support=(overlap>0)==spec['challenge']
  if spec['family']=='occlusion_reappearance':support=(0<occ<200) if spec['challenge'] else occ==0
  if spec['family']=='weather':
   support=overlap==0
"""
assert s.count(old)==1
s=s.replace(old,new).replace("  out.append(dict(episode=spec['id'],family=spec['family'],challenge=spec['challenge'],overlap_ticks=overlap,occluded_rgb_frames=occ))","  assert bool(g.get('event_supported',True))==bool(support)\n  out.append(dict(episode=spec['id'],pair=spec['pair_id'],family=spec['family'],challenge=spec['challenge'],overlap_ticks=overlap,occluded_rgb_frames=occ,event_supported=bool(support)))")
s=s.replace("scope='Generation integrity only; no learned predictions or model selection'","unsupported_episodes=[r['episode'] for r in out if not r['event_supported']],unsupported_pairs=sorted({r['pair'] for r in out if not r['event_supported']}),supported_episodes=sum(r['event_supported'] for r in out),scope='Sensor integrity only; scenario support separately reported. No learned predictions or model selection'")
s=s.replace(" gate=read(X/'fit/summary.json')['development_gate'];sel=check()['selected']",""" support_audit=read(COLLECTION/'audit.json')
 unsupported=set(support_audit['unsupported_pairs'])
 support_boot={}
 for group in ['overall',*sorted({s['family'] for s in plan.values()})]:
  ds=[r for r in deltas if r['pair'] not in unsupported and (group=='overall' or r['family']==group)]
  support_boot[group]={}
  for m in ('mae','free','occupied','false_free'):
   q=np.array([np.mean([r[m] for r in ds if r['pair']==pair and r[m] is not None]) for pair in sorted({r['pair'] for r in ds}) if all(r[m] is not None for r in ds if r['pair']==pair)])
   if len(q):
    draws=q[rng.integers(0,len(q),(5000,len(q)))].mean(1)
    support_boot[group][m]=dict(pairs=len(q),mean_delta=float(q.mean()),ci95=[float(x) for x in np.quantile(draws,[.025,.975])])
 gate=read(X/'fit/summary.json')['development_gate'];sel=check()['selected']""")
s=s.replace("accepted=bool(gate[sel] and","accepted=bool(not unsupported and gate[sel] and")
s=s.replace("pair_bootstrap=boot,challenge_control=differences,results=results","pair_bootstrap=boot,challenge_control=differences,results=results,scenario_support=support_audit,supported_pairs_sensitivity=support_boot,promotion_requires_all_preregistered_scenario_support=True")
analysis.write_text(s)
s=guard.read_text()
needle="disposition='CANDIDATE_FOR_REVIEW' if devpass and freshpass else 'NO_PROMOTION'"
assert s.count(needle)==1
s=s.replace(needle,"scenario_support=read(X/'collection/audit.json'),disposition='CANDIDATE_FOR_REVIEW' if devpass and freshpass and not read(X/'collection/audit.json')['unsupported_pairs'] else 'NO_PROMOTION'")
guard.write_text(s)
# First sensor-complete attempt; original semantic gate failed, but do not choose on model performance.
name='fresh_occlusion_reappearance_02_challenge'; first=A/(name+'_partial_1797527319966735300')
raw=read(first/'summary.json');spec=next(t for t in plan if t['id']==name)
assert raw['spec']==spec and raw['status']=='PASS' and raw['ticks']==400 and raw['rgb_frames']==200 and raw['primary_rgb_depth_pairs']==40 and raw['occlusion_proxy_rgb_frames']==200
for rel,h in raw['sha256'].items():assert sha(first/rel)==h,(rel,'checksum mismatch')
assert not (D/name).exists()
rawcopy=dict(raw);rawcopy.pop('sha256')
dump(first/'reference_gate.json',dict(status='PASS',raw_result=rawcopy,event_supported=False,scope='First hash-verified sensor-complete capture. All frames occluded; intended reappearance absent. Not excluded from all-scenario analysis. Original gate failure logs retained.'))
first.rename(D/name)
for p in (controller,worker,analysis,guard):
 py_compile.compile(str(p),doraise=True)
 if p.parent==P:shutil.copy2(p,R/p.name)
dump(C/'semantic_support_revision.json',dict(status='FROZEN_BEFORE_FRESH_INFERENCE',plan_sha256=plan_hash,original_controller_sha256=sha(backup/controller.name),original_worker_sha256=sha(oldworker),worker_sha256=sha(worker),revised_controller_sha256=sha(controller),analysis_sha256=sha(analysis),guard_sha256=sha(guard),trigger=name,first_capture_provenance=str(first),reason='Two complete exact-spec captures had 200/200 occlusion proxy frames; the intended reappearance scenario did not occur. No third reroll, no scenario replacement, no threshold tuning. Preserve first integrity-valid capture; retain all fixed scenarios in overall estimates, report supported complete-pair subset separately, withhold all performance promotion if a preregistered scenario lacks support.',original_gate_logs_retained=True))
print('FROZEN: no changes to plan or model; first complete capture retained; strict promotion gate preserved')
