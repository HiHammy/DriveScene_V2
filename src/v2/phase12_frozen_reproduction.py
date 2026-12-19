"""Run original frozen Phase7 confirmation evaluator, separate output, no fit."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,os,csv,time,platform
import numpy as np
import sklearn,joblib,torch
H=Path('/home/michael');R=H/'DriveScene-phase7';S=H/'DriveScene-phase12-frozen-reproduction';B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/phase12_frozen_reproduction');B.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(p.read_text())
assert not S.exists();(S/'src/v2').mkdir(parents=True);(S/'configs').mkdir();(S/'results/v2').mkdir(parents=True)
# No original output path writable via the replay directory; evaluator creates its own new output.
for n in ['phase67_scaling_models.py','phase7_temporal_train.py']:
 shutil.copy2(R/'src/v2'/n,S/'src/v2'/n)
(S/'configs/v2').symlink_to(R/'configs/v2',target_is_directory=True)
for n in ['phase67_scaling_models','phase67_scaling_data_test','phase7_temporal_train','phase7_refinement_train']:
 (S/'results/v2'/n).symlink_to(R/'results/v2'/n,target_is_directory=True)
f=read(R/'configs/v2/phase67_scaling_confirmation_selection.json')
old=R/'results/v2/phase67_scaling_confirmation';out=S/'results/v2/phase67_scaling_confirmation'
archived={p.name:sha(p) for p in old.iterdir() if p.is_file()}
env=os.environ.copy();env.update(OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
cmd=['nice','-n','10',sys.executable,'-u',str(S/'src/v2/phase67_scaling_models.py'),'--cohort','test']
dump(B/'protocol.json',dict(status='FROZEN_BEFORE_REPLAY',source_sha256=sha(S/'src/v2/phase67_scaling_models.py'),selection_sha256=sha(S/'configs/v2/phase67_scaling_confirmation_selection.json'),archived_hashes=archived,command=cmd,environment=dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,scikit_learn=sklearn.__version__,torch=torch.__version__,joblib=joblib.__version__,cpu_threads=1),tolerances=dict(prediction_atol=1e-6,prediction_rtol=1e-7,metric_atol=1e-8,metric_rtol=1e-7),scope='Full original frozen Phase7 confirmation evaluation from retained causal features and frozen checkpoints, not RGB-perception replay. No training, independent output, original archive immutable.'))
dump(B/'status.json',dict(status='RUNNING',scenes=len(f['test_scenes']),threads=1));start=time.monotonic()
with (B/'replay.log').open('w') as h:rc=subprocess.run(cmd,cwd=S,env=env,stdout=h,stderr=subprocess.STDOUT).returncode
if rc:
 dump(B/'status.json',dict(status='STOPPED_WITH_ERROR',returncode=rc,elapsed_s=time.monotonic()-start));raise SystemExit(rc)
pred=[]
with np.load(old/'predictions.npz') as a,np.load(out/'predictions.npz') as b:
 assert sorted(a.files)==sorted(b.files)
 for k in sorted(a.files):
  x,y=a[k],b[k];assert x.shape==y.shape and np.array_equal(np.isfinite(x),np.isfinite(y)) and np.array_equal(np.isnan(x),np.isnan(y))
  ok=np.isfinite(x);diff=float(np.max(np.abs(x[ok]-y[ok]))) if ok.any() else 0.
  pred.append(dict(name=k,shape=list(x.shape),finite=int(ok.sum()),max_abs_difference=diff,exact=bool(np.array_equal(x[ok],y[ok])),within_tolerance=bool(np.allclose(x[ok],y[ok],atol=1e-6,rtol=1e-7))))
metrics=[]
for name in ['velocity_metrics.csv','trajectory_metrics.csv','paired_log_bootstrap.csv']:
 a=list(csv.DictReader((old/name).open()));b=list(csv.DictReader((out/name).open()));assert len(a)==len(b)
 n=0;mx=0.;fails=[]
 for i,(x,y) in enumerate(zip(a,b)):
  assert x.keys()==y.keys()
  for k,v in x.items():
   try:u=float(v);w=float(y[k])
   except ValueError:
    assert v==y[k],(name,i,k,v,y[k]);continue
   assert np.isfinite(u) and np.isfinite(w)
   n+=1;mx=max(mx,abs(u-w))
   if not np.isclose(u,w,rtol=1e-7,atol=1e-8):fails.append(dict(row=i,field=k,original=u,replay=w))
 metrics.append(dict(file=name,rows=len(a),numeric_fields_checked=n,max_absolute_difference=mx,failures=fails))
z=read(old/'summary.json');v=read(out/'summary.json')
gates={k:z[k]==v[k] for k in ['velocity_pass','velocity_gates','trajectory_pass','trajectory_gates','trajectory_candidate']}
assert all(sha(old/n)==h for n,h in archived.items())
for f in out.iterdir():
 if f.is_file():shutil.copy2(f,B/f.name)
passed=all(x['within_tolerance'] for x in pred) and all(not m['failures'] for m in metrics) and all(gates.values())
q=dict(status='PASS_FROZEN_EVALUATOR_REPRODUCTION' if passed else 'DISCREPANCY_REVIEW_REQUIRED',scenes=len(read(R/'configs/v2/phase67_scaling_confirmation_selection.json')['test_scenes']),predictions=pred,metrics=metrics,gate_parity=gates,original_archive_unchanged=True,elapsed_s=time.monotonic()-start,limits='Original full feature-to-trajectory confirmation was independently replayed on same host and software environment from saved causal features; not clean machine validation, not raw RGB replay, no new model fit.')
dump(B/'verification.json',q);dump(B/'status.json',dict(status=q['status'],elapsed_s=q['elapsed_s']));print(json.dumps(q,indent=2))
