from pathlib import Path
import csv,json,hashlib,subprocess
R=Path.home()/'DriveScene-phase8'; P=R.parent/'DriveScene-phase7';C=R/'configs/v2';S=R/'src/v2';V=R/'results/v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
f=js(C/'phase8G_frozen_protocol.json'); assert f['eligible_logs']==0 and not f['confirmation_accessed']
assert f['parameter_sha']==sha(V/'phase8_F/fitted_uncertainty_parameters.json')
with (V/'phase8_F/8G_recording_log_exposure_audit.csv').open() as fh:rows=list(csv.DictReader(fh))
logs={r['log'] for r in rows if r['unallocated_candidate']=='True'}
assert len(logs)==14 and all(r['phase3_independent']=='True' and r['official_val']=='True' and r['prior_allocation']=='False' for r in rows if r['log'] in logs)
meta=R.parent/'datasets/nuscenes_trainval/v1.0-trainval/scene.json'
sc=js(meta);test=sorted([s for s in sc if s['log_token'] in logs],key=lambda x:x['name'])
assert len(test)==113 and len({s['log_token'] for s in test})==14
old=js(P/'configs/v2/phase67_scaling_split.json')
assert not logs&{s['log_token'] for k in ['train','development','test'] for s in old[k]}
split=C/'phase8G_transfer_split.json';dump(split,dict(scope='All 113 available Phase6/7 log-disjoint scenes across 14 logs. Earlier Phase3 independent validation exposure; NOT new end-to-end independent confirmation. Approved cross-phase transfer evaluation. No sample selection by outcome.',scene_metadata_sha=sha(meta),test=test,train=old['train'],development=old['development']))
prior=js(P/'configs/v2/phase67_scaling_confirmation_selection.json'); renamed={
 'cache_phase67_scaling_confirmation.py':'cache_phase8G_transfer.py',
 'phase67_scaling_replay_test.py':'phase8G_transfer_replay.py',
 'phase67_scaling_motion_test.py':'phase8G_transfer_motion.py',
 'phase67_scaling_geometry_test.py':'phase8G_transfer_geometry.py',
 'phase67_scaling_data.py':'phase8G_transfer_data.py'}
source_hash={};orig_hash={}
for oldname,new in renamed.items():
 file=P/'src/v2'/oldname;orig_hash[oldname]=sha(file)
 if 'src/v2/'+oldname in prior['source_sha']:assert sha(file)==prior['source_sha']['src/v2/'+oldname]
 text=file.read_text()
 text=text.replace('phase67_scaling_confirmation_selection.json','phase8G_transfer_selection.json').replace('phase67_scaling_split.json','phase8G_transfer_split.json')
 for oldp,newp in renamed.items():text=text.replace(oldp,newp)
 for label in ['test_cache','actor_test','motion_test','geometry_test','data_']:
  text=text.replace('phase67_scaling_'+label,'phase8G_transfer_'+label)
 text=text.replace('Independent test only','Cross-phase transfer only').replace('Phase7 sealed test','Phase8G transfer evaluation').replace('Phase7 reserved scenes','Phase8G cross-phase transfer scenes')
 dest=S/new;dest.write_text(text);source_hash['src/v2/'+new]=sha(dest)
sel=C/'phase8G_transfer_selection.json'
model=P/'results/v2/phase67_scaling_models/velocity_194.joblib';assert sha(model)==prior['model_hashes']['velocity_194.joblib']
dump(sel,dict(scope='Frozen CV-HGB and uncertainty parameters. Limited transfer experiment only. All 113 scenes; no retuning, no holdout independence claim, no collision probability claim.',split_sha=sha(split),test_scenes=[s['name'] for s in test],source_sha=source_hash,original_source_sha=orig_hash,radial_proxy_sha=prior['radial_proxy_sha'],model_path=str(model),model_sha=sha(model),frozen_G_sha=sha(C/'phase8G_frozen_protocol.json'),fitted_parameter_sha=f['parameter_sha'],n_scenes=len(test),n_recording_logs=len(logs),n_keyframes=sum(s['nbr_samples'] for s in test),prior_exposure='Phase3 validation, official val protection explicitly revised for this transfer-only diagnostic; no Phase6/7 fit/dev/test log overlap.',excluded='No old Phase6/7 test rerun.',label_access='Authorized only after this manifest and wrapper scripts are committed.'))
runner=S/'phase8G_transfer_run.sh'
runner.write_text("""#!/usr/bin/env bash
set -Eeuo pipefail
cd /home/michael/DriveScene-phase8
export PYTHONPATH=/home/michael/DriveScene-phase4/.deps-phase4:/tmp/drivescene_pdf_qa:/home/michael/.cache/drivescene-segformer-py:/home/michael/.cache/drivescene-yolo-py
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/michael/DriveScene/.venv-phase2/bin/python
trap 'echo "TRANSFER PIPELINE FAILED line $LINENO exit $?"' ERR
echo "STAGE 1/5: frozen perception cache, all 113 scenes"
"$PY" -u src/v2/cache_phase8G_transfer.py --cohort test
echo "STAGE 2/5: frozen DS-A and TTL2 replay"
"$PY" -u src/v2/phase8G_transfer_replay.py
echo "STAGE 3/5: causal motion"
"$PY" -u src/v2/phase8G_transfer_motion.py
echo "STAGE 4/5: causal geometry"
"$PY" -u src/v2/phase8G_transfer_geometry.py
echo "STAGE 5/5: exact reference eligibility and input arrays"
"$PY" -u src/v2/phase8G_transfer_data.py --cohort test
echo "TRANSFER INPUTS READY; frozen scoring next"
""")
with (R/'docs/V2/phase8_project_log.md').open('a') as o:o.write('\n2026-12-16: User authorized 8G cross-phase transfer and requested sufficient data size. All 113 candidate scenes, 14 logs, '+str(sum(s['nbr_samples'] for s in test))+' keyframes frozen by metadata before run. Earlier Phase3 validation recording-log exposure explicit; no strict end-to-end independent confirmation. No sample selection by labels, no model fit, no threshold changes. Original 8G independence blocker remains documented; frozen comparator and gates preserved, assess descriptively.\\n'.replace('\\n','\n'))
files=[split,sel,runner,R/'docs/V2/phase8_project_log.md']+[S/n for n in renamed.values()]
subprocess.run(['git','-C',str(R),'add',*map(str,files)],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Freeze-all-113-scenes-for-Phase8G-cross-phase-transfer'],check=True)
print('FROZEN',len(test),'scenes',len(logs),'logs',sum(s['nbr_samples'] for s in test),'keyframes',flush=True)
