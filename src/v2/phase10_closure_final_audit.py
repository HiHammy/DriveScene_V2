"""Independent post-interruption closure audit; no experimental changes."""
from pathlib import Path
import csv, json, hashlib, time, shutil
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
O=B/'Phase10_FinalClosure_20261218'
def load(p): return json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f: return list(csv.DictReader(f))
def put(p,x):
    temp=p.with_suffix('.tmp');temp.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');temp.replace(p)
checks=[]
def check(group,p,h):
    p=p.resolve();assert B.resolve() in p.parents
    actual=sha(p) if p.is_file() else 'MISSING'
    checks.append(dict(group=group,file=str(p.relative_to(B)),expected=h,actual=actual,status='PASS' if h==actual else 'FAIL'))
    assert actual==h,(group,str(p),h,actual)
baseline=load(O/'baseline_receipt_audit.json')
assert baseline['status']=='PASS'
check('baseline_receipt',O/'baseline_receipt_audit.csv',baseline['audit_sha'])
rows=read(O/'baseline_receipt_audit.csv');assert len(rows)==39
for r in rows:check('baseline_recheck',B/r['file'],r['expected_sha'])
runs={'A_reference':'Phase10_Closure_ReferenceValidation_v1','B_metric_forecast':'Phase10_Closure_Forecast_v2','B_Tesla_coordinate':'Phase10_Closure_Forecast_TeslaCoordinate_v2','C_adaptive_cadence':'Phase10_Closure_AdaptiveCadence_v1'}
run_receipts={}
for label,n in runs.items():
    p=B/n;r=load(p/'result.json');assert r['status'].startswith('COMPLETE') and not (p/'blocked.json').exists()
    for f,h in r['hashes'].items():check(label,p/f,h)
    run_receipts[label]=dict(folder=n,status='VERIFIED_COMPLETE',result_status=r['status'],result_sha=sha(p/'result.json'),verified_files=len(r['hashes']),total_files=len(r['hashes']))
v1=B/'Phase10_Closure_Forecast_TeslaCoordinate_v1';v2=B/runs['B_Tesla_coordinate']
assert load(v1/'blocked.json')['error']=="TypeError('Object of type int64 is not JSON serializable')"
for n in ('matched_anchor_metrics.csv','coverage.csv','summary.csv','per_clip_summary.csv','paired_deltas.csv','coordinate_robust_comparison.png'):
    check('B_serialization_only_reproduction',v2/n,sha(v1/n))
br=load(v2/'result.json');assert br['matched']==15941 and br['replay_values_checked']==127528 and br['max_replay_diff_px']==0.0
c=B/runs['C_adaptive_cadence'];schedule=load(c/'schedule_frozen.json')
assert len(schedule['cue_file_hashes'])==73
for n,h in schedule['cue_file_hashes'].items():check('C_cues',c/'cues'/n,h)
replay=load(c/'replay_result.json');assert len(replay['clip_marker_sha'])==73 and replay['verified_dense_associations']
for clip,h in replay['clip_marker_sha'].items():
    p=c/'replay'/clip;check('C_replay_markers',p/'complete.json',h)
    for n,h2 in load(p/'complete.json')['hashes'].items():check('C_replay_rows',p/n,h2)
blocks=sorted((c/'timing_blocks').glob('run_*.csv'));assert len(blocks)==32
frames=read(c/'timing_frames.csv');assert len(frames)==32*56
block_rows=[r for p in blocks for r in read(p)]
assert block_rows==frames,'timing row order/content mismatch'
timing=read(c/'timing_runs.csv');assert len(timing)==32 and sum(int(r['timed_samples']) for r in timing)==1536
for p in blocks:check('C_timing_blocks_integrity_snapshot',p,sha(p))
csvpath=O/'final_integrity_checks.csv'
assert not csvpath.exists()
with csvpath.open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(checks[0]));w.writeheader();w.writerows(checks)
counts={k:sum(q['group']==k for q in checks) for k in sorted({q['group'] for q in checks})}
old=O/'closure_status.json';arch=O/'closure_status_pre_repair.json'
if old.exists() and not arch.exists():shutil.copy2(old,arch)
receipt=dict(status='TECHNICAL_RUNS_VERIFIED_RESEARCH_CLOSEOUT',updated_unix=time.time(),baseline=baseline,runs=run_receipts,verified_checks=len(checks),check_counts=counts,checks_csv_sha=sha(csvpath),timing_blocks_rows=len(block_rows),scientific_disposition='NO_PROMOTION; Tesla human reference and independent-drive split absent; no eligible candidate passed frozen performance gates. Research closure with explicit scientific limitations.',publication='DEFERRED')
put(O/'aggregate_closure_receipt.json',receipt);put(old,receipt)
print(json.dumps(receipt,indent=2))
