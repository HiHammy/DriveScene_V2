"""Reproduce the sealed 58-scene Phase67 causal motion evaluator from retained actor inputs.
Run unchanged original code in an isolated output root. One CPU thread, low priority."""
from pathlib import Path
import csv,json,hashlib,shutil,subprocess,sys,os,time,platform,datetime,math
import numpy as np
import pyquaternion
from importlib.metadata import version
H=Path('/home/michael'); R=H/'DriveScene-phase7'; D=H/'datasets/nuscenes_trainval/v1.0-trainval'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/swarm_reproduction')
B.mkdir(exist_ok=True)
assert not (B/'verification.json').exists(), 'Refusing to overwrite verified evidence'
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S')
S=H/('DriveScene-phase12-motion-replay-'+stamp)
O=R/'results/v2/phase67_scaling_motion_test'
C=R/'configs/v2'
SOURCE=R/'src/v2/phase67_scaling_motion_test.py'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def read(p): return json.loads(p.read_text())
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def dump(p,x):
 tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');tmp.replace(p)
def status(s,**kw):dump(B/'status.json',dict(status=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw));print(s,kw,flush=True)
def filehashes(p):return {f.name:sha(f) for f in p.iterdir() if f.is_file()}
selection=read(C/'phase67_scaling_confirmation_selection.json')
assert sha(SOURCE)==selection['source_sha']['src/v2/phase67_scaling_motion_test.py']
archived=read(O/'summary.json')
orig_hashes=filehashes(O)
for n,h in archived['sha256'].items():assert orig_hashes[n]==h,(n,'archived output checksum invalid')
assert archived['scenes']==selection['test_scenes'] and len(selection['test_scenes'])==58
(S/'src/v2').mkdir(parents=True);(S/'configs').mkdir();(S/'results/v2').mkdir(parents=True)
shutil.copy2(SOURCE,S/'src/v2'/SOURCE.name)
assert sha(S/'src/v2'/SOURCE.name)==sha(SOURCE)
(S/'configs/v2').symlink_to(C,target_is_directory=True)
for n in ['phase67_scaling_actor_test','phase67_scaling_test_cache']:
 (S/'results/v2'/n).symlink_to(R/'results/v2'/n,target_is_directory=True)
# Validate the old input manifest against physically retained input bytes; source checks all
# additional files from actor/cache summary manifests when replaying.
oldmanifest=rows(O/'source_manifest.csv')
for r in oldmanifest:assert sha(Path(r['path']))==r['sha256'],r['path']
# Metadata was read from these files in the frozen script, but was not explicitly included
# in the original source_manifest; record present hashes and confirm no write in this run.
metadata={str(D/n):sha(D/n) for n in ['sample.json','sample_annotation.json']}
env=os.environ.copy()
env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
cmd=['nice','-n','15',sys.executable,'-u',str(S/'src/v2'/SOURCE.name),'--cohort','test']
dump(B/'protocol.json',dict(status='FROZEN_REPLAY_BEFORE_EXECUTION',scope='Original sealed Phase67 motion evaluation from frozen actor observations, ego pose and nuScenes metadata; five classical estimators. No new fitting, no re-derived perception observations, no GPU, no modification of archived outputs.',source_sha=sha(SOURCE),confirmation_selection_sha=sha(C/'phase67_scaling_confirmation_selection.json'),pilot_protocol_sha=sha(C/'phase6_pilot_protocol.json'),archived_output_sha=orig_hashes,metadata_current_sha=metadata,metadata_prior_hash_limitation='Original run did not include these two metadata hashes in source_manifest; identical output provides retrospective consistency evidence only.',input_files_original_manifest=len(oldmanifest),test_scenes=selection['test_scenes'],isolated_root=str(S),cmd=cmd,environment=dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,pyquaternion=version('pyquaternion'),threads=1,niceness=15),numeric_tolerance=dict(atol=1e-10,rtol=1e-9)))
status('RUNNING',scenes=58,manifest_files=len(oldmanifest))
start=time.monotonic()
with (B/'replay.log').open('w') as f:
 rc=subprocess.run(cmd,cwd=S,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
if rc:status('FAILED_EXECUTION',returncode=rc,elapsed_s=time.monotonic()-start);raise SystemExit(rc)
P=S/'results/v2/phase67_scaling_motion_test'
actual=read(P/'summary.json'); made_hashes=filehashes(P)
for n,h in actual['sha256'].items():assert made_hashes[n]==h,(n,'replay output checksum invalid')
assert set(orig_hashes)==set(made_hashes)
assert orig_hashes==filehashes(O),'Original output changed'
assert all(sha(Path(n))==h for n,h in metadata.items()),'Dataset metadata changed'
# Both manifests should describe the same contents, although path roots differ by design.
newmanifest=rows(P/'source_manifest.csv')
expected=[(str(Path(r['path']).relative_to(R)),r['sha256']) for r in oldmanifest]
observed=[(str(Path(r['path']).relative_to(S)),r['sha256']) for r in newmanifest]
assert expected==observed
csvcheck=[]
for n in ['motion_rows.csv','measurement_rows.csv','frame_timing.csv','comparison.csv']:
 a=rows(O/n);b=rows(P/n);assert len(a)==len(b)
 count=0;maxdiff=0.;mismatches=[]
 for i,(x,y) in enumerate(zip(a,b)):
  assert set(x)==set(y)
  for k,v in x.items():
   w=y[k]
   if v==w:
    try:float(v);count+=1
    except ValueError:pass
    continue
   try:
    u,z=float(v),float(w)
   except ValueError:
    mismatches.append(dict(row=i,field=k,reason='non-numeric mismatch'));continue
   count+=1
   if math.isfinite(u) and math.isfinite(z):maxdiff=max(maxdiff,abs(u-z))
   if not math.isclose(u,z,abs_tol=1e-10,rel_tol=1e-9):
    if not (math.isnan(u) and math.isnan(z)):mismatches.append(dict(row=i,field=k,reason='tolerance failure'))
 csvcheck.append(dict(file=n,rows=len(a),numeric_checks=count,byte_identical=orig_hashes[n]==made_hashes[n],max_abs_difference=maxdiff,failures=len(mismatches),first_failures=mismatches[:10]))
semantics={k:archived[k]==actual[k] for k in ['scope','counts','scenes','frames','comparison','timing_abs_max_s']}
selftest_identical=orig_hashes['selftest.json']==made_hashes['selftest.json']
passed=all(x['failures']==0 for x in csvcheck) and all(semantics.values()) and selftest_identical
dst=B/'replay_outputs';dst.mkdir(exist_ok=False)
for n in made_hashes:shutil.copy2(P/n,dst/n)
checks=dict(status='PASS_SEALED_MOTION_REPRODUCTION' if passed else 'FAIL_REVIEW_REQUIRED',
 scenes=len(actual['scenes']),frames=actual['frames'],counts=actual['counts'],comparison=actual['comparison'],output_checks=csvcheck,summary_parity=semantics,selftest_identical=selftest_identical,input_manifest_rows_verified=len(expected),input_manifest_path_normalized_equal=True,archived_outputs_unchanged=True,current_metadata_unchanged=True,original_archive_hashes=orig_hashes,replay_output_hashes=made_hashes,elapsed_s=time.monotonic()-start,limitations=['Same host and retained software environment, not an independent clean-machine run.','Inputs begin at the archived 3-D actor observation ledger and poses; this is not raw-camera replay.','The two nuScenes metadata files were not hashed in the historical manifest; current hashes are recorded and unchanged, but historical byte identity cannot be asserted.','Five fixed estimators evaluated on identical reference-valid common-history support; no new fit, candidate selection, or test tuning.'])
dump(B/'verification.json',checks);status(checks['status'],elapsed_s=checks['elapsed_s'],scenes=checks['scenes'],frames=checks['frames'],total_numeric_checks=sum(x['numeric_checks'] for x in csvcheck),all_primary_files_byte_identical=all(x['byte_identical'] for x in csvcheck));print(json.dumps(checks,indent=2),flush=True)
