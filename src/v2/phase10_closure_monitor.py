"""Bounded read-only closure monitor: verify exact result hashes; never starts or changes experiments."""
from pathlib import Path
import csv,fcntl,hashlib,json,time,sys
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=B/'Phase10_FinalClosure_20261218'
RUNS={'A_reference':'Phase10_Closure_ReferenceValidation_v1','B_metric_forecast':'Phase10_Closure_Forecast_v2','B_Tesla_coordinate':'Phase10_Closure_Forecast_TeslaCoordinate_v1','C_adaptive_cadence':'Phase10_Closure_AdaptiveCadence_v1'}
def load(p):return json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def put(p,j):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(j,indent=2,allow_nan=False)+'\n');t.replace(p)
def inspect(label,folder):
    p=B/folder
    b=p/'blocked.json';r=p/'result.json';q=p/'progress.json'
    if b.exists():
        return dict(folder=folder,status='BLOCKED_REQUIRES_DIAGNOSIS',details=load(b))
    if not r.exists():
        return dict(folder=folder,status='RUNNING' if p.exists() else 'PENDING',progress=load(q) if q.exists() else None)
    x=load(r);status=str(x.get('status','UNKNOWN'))
    if not (status.startswith('COMPLETE') or status=='PASS'):
        return dict(folder=folder,status='BLOCKED_REQUIRES_DIAGNOSIS',result_status=status)
    hashes=x.get('hashes',{})
    # Require exact declared artifact map; if absent, do not pretend this is independently verified.
    if not isinstance(hashes,dict) or not hashes:
        return dict(folder=folder,status='COMPLETE_RECEIPT_NOT_HASH_VERIFIED',result_status=status,result_sha=sha(r))
    checks={}
    for n,h in hashes.items():
        f=(p/n).resolve()
        assert p.resolve() in f.parents and isinstance(h,str) and len(h)==64,(label,n,'invalid receipt hash path')
        checks[n]=dict(expected=h,actual=sha(f) if f.is_file() else 'MISSING')
    good=all(z['expected']==z['actual'] for z in checks.values())
    return dict(folder=folder,status='VERIFIED_COMPLETE' if good else 'HASH_MISMATCH',result_status=status,result_sha=sha(r),verified_files=sum(z['expected']==z['actual'] for z in checks.values()),total_files=len(checks),checks=checks)
def main():
    lock=(OUT/'aggregate_monitor.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (OUT/'aggregate_closure_receipt.json').exists()
    baseline=load(OUT/'baseline_receipt_audit.json');assert baseline['status']=='PASS' and sha(OUT/'baseline_receipt_audit.csv')==baseline['audit_sha']
    deadline=time.monotonic()+135*60
    done={}
    while time.monotonic()<deadline and not (OUT/'STOP_MONITOR').exists():
        for label,folder in RUNS.items():
            if done.get(label,{}).get('status')=='VERIFIED_COMPLETE':continue
            done[label]=inspect(label,folder)
        ss=[j['status'] for j in done.values()]
        terminal=all(z=='VERIFIED_COMPLETE' for z in ss)
        blocked=any(z in ('BLOCKED_REQUIRES_DIAGNOSIS','HASH_MISMATCH','COMPLETE_RECEIPT_NOT_HASH_VERIFIED') for z in ss)
        state=dict(status='TECHNICAL_RUNS_VERIFIED_REVIEW_PENDING' if terminal else 'REQUIRES_DIAGNOSIS' if blocked else 'RUNNING',updated_unix=time.time(),baseline=baseline,runs={k:{n:v for n,v in x.items() if n!='checks'} for k,x in done.items()},scientific_disposition='NO_PROMOTION; no independent Tesla human identity/depth/pose reference or sealed drive split. Final human interpretation and report review pending.',publication='DEFERRED')
        put(OUT/'closure_status.json',state)
        print(state['status'],[(k,v['status']) for k,v in done.items()],flush=True)
        if terminal:
            put(OUT/'aggregate_closure_receipt.json',dict(**state,artifact_checks={k:x['checks'] for k,x in done.items()},scope='Receipt integrity only; does not declare algorithm improvement or independent Tesla scientific validation.'))
            return
        if blocked:return
        time.sleep(45)
    put(OUT/'monitor_stopped.json',dict(status='DEADLINE_OR_STOP',updated_unix=time.time(),scope='Monitor only; does not terminate or restart research jobs.'))
if __name__=='__main__':main()
