"""Freeze 9C after development QA; launch one immutable holdout replay and evaluator."""
import argparse, datetime, hashlib, importlib.metadata as md, json, os, subprocess, sys
from pathlib import Path
from phase9_C_predict import DATA, OUT, ROOT, WEIGHTS, sha, dump
FROZEN=ROOT/'docs/V2/phase9_C_frozen_protocol.json'
DEPTH=Path('/home/michael/DriveScene/third_party/Depth-Anything-V2')
DEV_HASH='d4e16092cb99c338aa7b65f1d97535a62dfd5cc56f688c0b13847bcb90f91ad9'
HOLD_HASH='af5a591a9ec61ca24cd6d832d43c6d22755270c48ff8ce126021bacb8632ceda'
def git(*args,cwd=ROOT):return subprocess.check_output(['git',*args],cwd=cwd,text=True).strip()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def version():
    return {k:md.version(k) for k in ['torch','torchvision','numpy','scipy','opencv-python','transformers','ultralytics','pyquaternion','nuscenes-devkit']}
def gates():
    assert sha(DATA/'development_plan_rev2.json')==DEV_HASH
    assert sha(DATA/'holdout_plan_rev2.json')==HOLD_HASH
    a=json.loads((DATA/'holdout_audit_rev2.json').read_text())
    ready=json.loads((DATA/'READY_FOR_9C.json').read_text())
    assert a['status']=='PASS' and a['episodes']==80 and a['keyframes']==3200
    assert a['all_sha256_verified']==19680 and a['total_9B_bytes']<=a['cap_bytes']==21474836480
    assert ready['status']=='READY' and ready['development_audit']==ready['holdout_audit']=='PASS'
    assert ready['plan_hash']==a['plan_hash']==dict(development=DEV_HASH,holdout=HOLD_HASH)
    for p,h in WEIGHTS.items():assert sha(p)==h,p
def freeze():
    gates()
    assert git('branch','--show-current')=='phase9-work' and not git('status','--porcelain')
    assert not FROZEN.exists() and not (OUT/'holdout').exists() and not (OUT/'holdout_run_status.json').exists()
    dev=OUT/'development'
    pred=json.loads((dev/'predictions/progress.json').read_text())
    qa=json.loads((dev/'qa.json').read_text())
    score=json.loads((dev/'evaluation/summary.json').read_text())
    assert pred['status']=='PASS' and pred['frames']==1600 and pred['episodes']==40
    assert qa['status']=='PASS' and qa['frames']==1600 and qa['review_images']==200
    assert score['status']=='PASS_EXECUTION' and score['overall']['frames']==1600
    assert len(score['per_episode'])==40
    sources={n:sha(ROOT/n) for n in git('ls-files','src/v2','configs/v2').splitlines() if Path(n).suffix in ('.py','.json','.sh')}
    assert not git('diff','HEAD','--',cwd=DEPTH)
    external={str(p.relative_to(DEPTH)):sha(p) for p in sorted((DEPTH/'metric_depth/depth_anything_v2').rglob('*.py'))}
    frozen=dict(
      status='FROZEN_BEFORE_HOLDOUT_MODEL_PREDICTIONS',utc=now(),repo_commit_pre_freeze=git('rev-parse','HEAD'),branch='phase9-work',
      development_plan_sha256=DEV_HASH,holdout_plan_sha256=HOLD_HASH,audit_sha256=sha(DATA/'holdout_audit_rev2.json'),ready_sha256=sha(DATA/'READY_FOR_9C.json'),
      predict_sha256=sources['src/v2/phase9_C_predict.py'],score_sha256=sources['src/v2/phase9_C_score.py'],qa_sha256=sources['src/v2/phase9_C_qa.py'],
      source_sha256=sources,depth_repo_commit=git('rev-parse','HEAD',cwd=DEPTH),external_depth_python_sha256=external,weights_sha256={str(p):h for p,h in WEIGHTS.items()},python=sys.version,packages=version(),
      development_evidence_sha256={s:sha(dev/s) for s in ['predictions/progress.json','evaluation/summary.json','qa.json','sha256_manifest.csv']},
      scope='All 80 frozen holdout episodes x40 original PNG keyframes at 2Hz; no use of high-rate JPEG as primary, no per-frame independence assumption; no training or model selection on CARLA.',
      prediction='Original Phase3 current-frame surface_1 gates and checkpoints; camera RGB plus K, ego and camera pose only. Quaternion conversion from audited CARLA camera/ego transforms; exact reference inaccessible to prediction code. No confidence/threshold alterations. Preserve depth sampled stride 4, full segmentation, detection JSON, tri-state grid, conflict mask and selected overlays.',
      evaluation='Decoded simulator RGB24 depth interpreted as optical-axis Z based on development-only lower-image ground check. Sample stride 4 (pixel centers 2::4), truth depth [1,80) m, MAE/RMSE/AbsRel and fixed range bands 1-10/10-20/20-40/40-60/60-80. Near ego z +/-0.25m ground return proxy; exact oriented actor cuboids plus visible depth overlap +/-0.15m identify supported surface points, not exact instance masks. Grid 0-80m forward, +/-25m lateral, 0.5m resolution. Ground and surface disjoint, remaining cells unknown. Predicted FREE/OCCUPIED vs known support only; no hidden/unknown cell treated as negative. Detection eligible when >=9 sampled depth-supported pixels, class compatibility and projected sampled full cuboid IoU>=0.5 one-to-one association. Position error: nearest visible sampled surface XY distance for matched valid predictions; center XY offset separately and not interpreted as surface error. Report counts, per-frame/actor/episode/family-condition and depth range summaries; no IID confidence intervals.',
      limitations=['No exact semantic lane or road masks in frozen 9B data, hence no lane IoU or drivable accuracy; semantic ground support proxy only.','No dense traversable FREE labels, exact occlusion masks, or full occupied footprint claim. Unmodeled actors and static surfaces may contribute to detections; unmatched detection count is not a global false-positive label.','Depth convention empirical support, not formal rendering proof. Ground proxy assumes near-ego level terrain; CARLA domain shift and perspective differ from training.','Detection support based on rendered depth/cuboid overlap, not semantic instance truth. Frame and cell counts are correlated.','Execution and integrity QA are not performance acceptance. Poor results will be preserved; no holdout tuning, no safety or real-world validation claim.'])
    dump(FROZEN,frozen);dump(OUT/'phase9_C_frozen_protocol.json',frozen)
    print('FROZEN',sha(FROZEN),flush=True)
def verify():
    gates();f=json.loads(FROZEN.read_text())
    assert f['status']=='FROZEN_BEFORE_HOLDOUT_MODEL_PREDICTIONS'
    assert git('branch','--show-current')==f['branch'] and not git('status','--porcelain')
    assert git('show','HEAD:docs/V2/phase9_C_frozen_protocol.json')==FROZEN.read_text().strip()
    assert sha(FROZEN)==sha(OUT/'phase9_C_frozen_protocol.json')
    assert sha(DATA/'holdout_audit_rev2.json')==f['audit_sha256'] and sha(DATA/'READY_FOR_9C.json')==f['ready_sha256']
    for n,h in f['source_sha256'].items():assert sha(ROOT/n)==h,n
    for n,h in f['external_depth_python_sha256'].items():assert sha(DEPTH/n)==h,n
    assert git('rev-parse','HEAD',cwd=DEPTH)==f['depth_repo_commit']
    assert sys.version==f['python'] and version()==f['packages']
    for n,h in f['development_evidence_sha256'].items():assert sha(OUT/'development'/n)==h,n
def run():
    verify();assert not (OUT/'holdout').exists()
    status=OUT/'holdout_run_status.json'
    # Atomic exclusive lock: do not launch duplicate or overwrite any failed evidence.
    with status.open('x') as f:json.dump(dict(status='RUNNING',stage='predict',utc=now(),pid=os.getpid(),protocol_sha=sha(FROZEN)),f)
    try:
        for stage in ('predict','score','qa'):
            verify()
            dump(status,dict(status='RUNNING',stage=stage,utc=now(),pid=os.getpid(),protocol_sha=sha(FROZEN)))
            with (OUT/('holdout_'+stage+'.log')).open('x') as log:
                subprocess.run([sys.executable,'-u',str(ROOT/'src/v2'/('phase9_C_'+stage+'.py')),'holdout'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
        verify()
        q=json.loads((OUT/'holdout/qa.json').read_text());s=json.loads((OUT/'holdout/evaluation/summary.json').read_text())
        assert q['status']=='PASS' and q['frames']==3200 and q['review_images']==400
        assert s['status']=='PASS_EXECUTION' and s['overall']['frames']==3200 and len(s['per_episode'])==80
        dump(status,dict(status='MEASURED_AND_QA_PASS_REVIEW_PENDING',stage='review',utc=now(),protocol_sha=sha(FROZEN),qa_sha=sha(OUT/'holdout/qa.json'),summary_sha=sha(OUT/'holdout/evaluation/summary.json')))
    except BaseException as e:
        dump(status,dict(status='FAIL_PRESERVED',stage=stage,utc=now(),error=repr(e),protocol_sha=sha(FROZEN)))
        raise
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','run']);a=p.parse_args()
    (freeze if a.action=='freeze' else run)()
