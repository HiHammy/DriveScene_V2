"""Phase 11: independent post-Phase9 numerical audit. Never consumes partial data."""
import collections,csv,datetime,hashlib,json,math,os,time,traceback
from pathlib import Path
import numpy as np
B=Path('/mnt/c/Users/Michael/Downloads');X=B/'DriveScene_Phase9_Evidence/9X';O=B/'DriveScene_Phase11_Audit/phase9_integration';O.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open(newline='')))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,z):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(z,indent=2,allow_nan=False));t.replace(p)
def status(s,**kw):
 z=dict(status=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw);dump(O/'status.json',z);print(z,flush=True)
def write(name,rr):
 with (O/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def main():
 protocol=O/'protocol.json'
 if not protocol.exists():
  dump(protocol,dict(status='FROZEN_BEFORE_FRESH_RESULTS',plan_sha256=sha(X/'collection/fresh_plan.json'),source_sha256=sha(Path(__file__)),design='Audit all geometric sufficient statistics against summaries on identical episode-frame sets; count event support failures; descriptive pair-level contrast and supported-pair sensitivity, no exclusions from primary cohort. Independently verify stress matched actor history counts and ADE error for every method and condition; contrast guard retention / false FREE. No fitting, no threshold tuning, no new predictions.',limits='Scenario pairs reuse CARLA maps/assets; no real-world safety claim; report unlike metrics separately. Audit stops on upstream failures.'))
 assert read(protocol)['source_sha256']==sha(Path(__file__))
 lock=O/'lock'
 with lock.open('x') as f:f.write(str(os.getpid()))
 try:
  start=time.monotonic();status('QUEUED',dependency='9X,stress,visibility_guard')
  names=['supervisor','stress','visibility_guard']
  while True:
   states={k:read(X/k/'status.json')['status'] for k in names}
   if all(s=='NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING' for s in states.values()):break
   if any(s=='STOPPED_WITH_ERROR' for s in states.values()):
    status('BLOCKED_UPSTREAM',upstream=states);return
   if time.monotonic()-start>12*3600:raise TimeoutError('12 hour wait limit reached')
   time.sleep(60)
  status('RUNNING');p=X/'collection/fresh_plan.json';assert sha(p)==read(protocol)['plan_sha256'];plan={r['id']:r for r in read(p)}
  assert len(plan)==80 and len({r['pair_id'] for r in plan.values()})==40
  audit=read(X/'collection/audit.json');excluded=set(audit['unsupported_pairs']);provenance=[p,X/'collection/audit.json',X/'summary.json',X/'visibility_guard/summary.json',X/'stress/summary.json']
  checks=[];data={};result=[]
  def check(name,a,b):
   a=float(a);b=float(b);delta=abs(a-b);ok=math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-10)
   checks.append(dict(check=name,recomputed=a,archived=b,absolute_difference=delta,passed=ok));assert ok,(name,a,b)
  def idx(rr):return {(r['episode'],r['frame']):r for r in rr}
  def ratio(rr,n,d):den=sum(float(r[d]) for r in rr);return sum(float(r[n]) for r in rr)/den if den else None
  metrics={'depth_mae_m':('abs_sum','depth_n'),'free_recall':('free_tp','ground_ref'),'occupied_surface_recall':('occ_tp','surface_ref'),'false_free_visible_surface':('false_free_surface','surface_ref')}
  for v in ['original','adapted']:
   f=X/v/'9C/holdout/evaluation/per_frame.csv';s=f.parent/'summary.json';provenance +=[f,s];rr=rows(f);ix=idx(rr);assert len(rr)==len(ix)==3200 and set(r['episode'] for r in rr)==set(plan);data[v]=ix
   for k,(n,d) in metrics.items():check(v+':'+k,ratio(rr,n,d),read(s)['overall'][k])
  assert data['original'].keys()==data['adapted'].keys()
  for v,ix in data.items():
   for group in ['all_frozen','supported_pairs_only']:
    for family in ['all',*sorted({r['family'] for r in plan.values()})]:
     rr=[r for (e,_),r in ix.items() if (group=='all_frozen' or plan[e]['pair_id'] not in excluded) and (family=='all' or plan[e]['family']==family)]
     for k,(n,d) in metrics.items():result.append(dict(variant=v,cohort=group,family=family,metric=k,frames=len(rr),episodes=len({r['episode'] for r in rr}),denominator=sum(float(r[d]) for r in rr),value=ratio(rr,n,d)))
  write('geometry_all_and_supported.csv',result)
  f=X/'visibility_guard/fresh_per_frame.csv';provenance.append(f);rr=rows(f);guard=read(X/'visibility_guard/summary.json');groups=collections.defaultdict(list)
  for r in rr:groups[r['variant']].append(r)
  assert set(groups)=={'none','clearance','shadow','combined'}
  gg=[]
  for v,g in groups.items():
   assert idx(g).keys()==data['adapted'].keys() and len(g)==3200
   for metric,n,d in [('free_recall','free_tp','free_ref'),('occ_recall','occ_tp','occ_ref'),('false_free','free_false','occ_ref')]:
    check('guard:'+v+':'+metric,ratio(g,n,d),guard['overall'][v][metric])
   gg.append(dict(variant=v,free_recall=ratio(g,'free_tp','free_ref'),false_free=ratio(g,'free_false','occ_ref'),occupied_recall=ratio(g,'occ_tp','occ_ref')))
  baseline=idx(groups['none'])
  for v,g in groups.items():
   for r in g:
    b=baseline[r['episode'],r['frame']]
    assert all(r[k]==b[k] for k in ('occ_tp','occ_ref','occ_pred','occ_false','occ_unknown'))
    assert int(r['free_tp'])<=int(b['free_tp']) and int(r['free_pred'])<=int(b['free_pred'])
  write('guard_metric_parity.csv',gg)
  if excluded:assert read(X/'summary.json')['promotion']=='NO_PROMOTION' and guard['disposition']=='NO_PROMOTION'
  f=X/'stress/matched_error_propagation.csv';provenance.append(f);ss=rows(f);scored=[]
  def actoridx(rr):return {(r['episode'],r['keyframe'],r['reference_id'],r['method']):r for r in rr}
  for variant in ['original','adapted']:
   f=X/variant/'9E/holdout/evaluation/scored.csv';provenance.append(f);a=actoridx(rows(f))
   for cond in ['iid20','burst2s','depth_bias20']:
    f=X/'stress'/variant/cond/'9E/holdout/evaluation/scored.csv';provenance.append(f);b=actoridx(rows(f))
    for s in [r for r in ss if r['variant']==variant and r['condition']==cond and r['family']=='all' and r['metric']=='ade']:
     method=s['method'];aa={k for k in a if k[-1]==method};bb={k for k in b if k[-1]==method};common=aa&bb;keys=[k for k in common if a[k]['ade'] and b[k]['ade']]
     tag=variant+':'+cond+':'+method
     for k,v in [('baseline_rows',len(aa)),('stress_rows',len(bb)),('intersection_rows',len(common)),('metric_matched_rows',len(keys))]:check(tag+':'+k,v,s[k])
     if aa:check(tag+':retained_fraction',len(common)/len(aa),s['retained_fraction'])
     if keys:check(tag+':mean_delta',np.mean([float(b[k]['ade'])-float(a[k]['ade']) for k in keys]),s['mean_delta'])
     scored.append(s)
  write('stress_all_method_ade_checks.csv',scored);write('numeric_parity_checks.csv',checks)
  write('input_provenance.csv',[dict(path=str(f),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(set(provenance))])
  dump(O/'summary.json',dict(status='PASS_NUMERICAL_AUDIT_REVIEW_PENDING',checks=len(checks),failed=0,planned_pairs=40,supported_pairs=40-len(excluded),unsupported_pairs=sorted(excluded),geometry_contrasts=result,guard=gg,scope='Numerical archive verification and descriptive sensitivity; not phase closure, independent inference reproduction, or safety validation. Stress matched history attrition retained. All original planned scenarios retained.'))
  status('COMPLETE_REVIEW_PENDING',checks=len(checks),unsupported_pairs=len(excluded))
 except BaseException as e:traceback.print_exc();status('STOPPED_WITH_ERROR',error=repr(e));raise
 finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
