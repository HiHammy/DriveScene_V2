from pathlib import Path
import json,hashlib,subprocess,shutil
R=Path('/home/michael/DriveScene-phase6');C=R/'configs/v2';V=R/'results/v2';A=R/'docs/V2/artifacts/phase6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
selection=js(C/'phase6_geometry_train_selection.json');assert selection['candidate']=='hgb_l1'
assert sha(V/'phase6_geometry_train/hgb_l1.joblib')==selection['model_sha']
dev=js(V/'phase6_geometry_development/summary.json');assert selection['candidate'] in dev['qualified']
for co in ['train','development']:
 p=V/('phase6_geometry_'+co)
 q=js(p/'summary.json')
 for n,h in q['sha256'].items():assert sha(p/n)==h
 for n in ['summary.json','metrics.csv','feature_schema.json']:shutil.copy2(p/n,A/('geometry_'+co+'_'+n))
sources=['src/v2/cache_phase6_sealed_test.py','src/v2/phase6_replay_test.py','src/v2/phase6_motion_test.py','src/v2/phase6_geometry_motion.py','src/v2/phase6_gap_test.py','src/v2/phase5_actor_pilot.py','src/v2/phase5_actor_development.py','src/v2/phase6_motion_pilot.py','src/v2/run_phase4_iteration3_final_holdout.py']
f=dict(candidate=selection['candidate'],model_sha=selection['model_sha'],split_sha=sha(C/'phase6_frozen_split.json'),protocol_sha=sha(C/'phase6_geometry_protocol.json'),train_selection_sha=sha(C/'phase6_geometry_train_selection.json'),development_summary_sha=sha(V/'phase6_geometry_development/summary.json'),source_sha={p:sha(R/p) for p in sources},radial_proxy_sha=sha(Path('/home/michael/DriveScene-phase5/results/v2/phase5_actor_pilot/radial_proxy.json')),test_scenes=[r['name'] for r in js(C/'phase6_frozen_split.json')['test']],scope='Freeze before any Phase6 test inference or scoring. Candidate hgb_l1 passes training OOF and exploratory dev gates; compare frozen zero/CVKF/HGB. Gap hold vs fixed full and .25 CV on TTL2 pool separate diagnostic, no promotion criteria for gap. No post-test tuning.')
p=C/'phase6_frozen_test_selection.json';assert not p.exists();p.write_text(json.dumps(f,indent=2)+'\n')
with (R/'docs/V2/phase6_project_log.md').open('a') as l:l.write('\n6E geometry regressors: 45? see feature_schema exact count; eight log-out-of-fold train, four estimators. ExtraTrees and HGB absolute loss qualified; HGB chosen by lower pooled error. Train HGB 1.90006 vs zero 2.11704, closing 1.74309 vs 1.96624. Development HGB 1.93985 vs zero 3.22895 and closing 1.82075 vs 3.00980; moving 4.41484 vs stationary-assumption 8.33928; stationary .39863. All four gates pass. Dev had already been accessed in 6C/6D; explicitly exploratory. MLP fixed 100 epochs convergence warning, not selected. Freeze HGB model, code, split and gate before new test.\n'.replace('45? see feature_schema exact count',str(len(selection['features']))+' causal features'))
cmd=['git','-C',str(R)];subprocess.run(cmd+['add','configs/v2/phase6_frozen_test_selection.json','docs/V2/phase6_project_log.md','docs/V2/artifacts/phase6']+sources[:5],check=True);subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Freeze-Phase-6-geometry-estimator-and-sealed-test'],check=True)
print('SEALED',len(f['test_scenes']), 'features',len(selection['features']), 'selection hash',sha(p),flush=True)
