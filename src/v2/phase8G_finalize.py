"""Archive finished transfer diagnostic; runs only after verified scoring succeeds."""
from pathlib import Path
import json,hashlib,shutil,subprocess
R=Path.home()/'DriveScene-phase8';V=R/'results/v2';O=V/'phase8_G';C=R/'configs/v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
x=js(O/'summary.json');assert x['scenes']==113 and x['logs']==14 and x['keyframes']==4538
for n,h in js(O/'output_hashes.json').items():assert sha(O/n)==h,n
assert x['trajectory_labeled']>0 and not x['gates']['strict_independence']
def pct(v):return f'{100*v:.2f}%'
z=next(q for q in x['geometry2'] if q['method']==x['candidate'] and q['decision']=='exact_region')
b=next(q for q in x['geometry2'] if q['method']==x['candidate'] and q['decision']=='nominal')
doc=f"""# Phase 8G — frozen cross-phase transfer evaluation

All 113 eligible-for-transfer scenes across 14 logs and 4,538 CAM_FRONT keyframes processed, not a small pilot. Prior Phase3 validation recording-log exposure (all 14 logs) explicitly prevents strict end-to-end independent confirmation. No Phase6/7 train/development/test log overlap, no new fitting, no threshold changes, no replacement selection. Original frozen independent protocol remains blocked and the separate transfer cohort was committed before label access. No actual collision or deployment claim.

## Evidence
- {x['velocity_windows']:,} velocity histories, {x['velocity_labeled']:,} velocity labels, {x['position_labeled']:,} position labels.
- {x['trajectory_windows']:,} complete six-query windows, {x['trajectory_labeled']:,} reference-supported, {x['unlabeled_windows']:,} without complete reference; {x['unique_reference_trajectory_tracks']:,} distinct scene/actor pairs with reference-supported windows.
- Frozen conditioned propagated ellipse coverage {pct(x['selected_joint_coverage'])}, mean area {x['selected_area_m2']:.2f} m²; fixed propagated ellipse coverage {pct(x['fixed_joint_coverage'])}, area {x['fixed_area_m2']:.2f} m²; ratio {x['area_ratio']:.4f}. Worst supported group coverage {pct(x['min_supported_subgroup_coverage'])}. Numeric uncertainty gates pass: {x['all_numeric_uncertainty_gates_pass']}. See per-log counts and 14-log cluster bootstrap descriptive bounds.
- Frozen 2 m combined disk, time-matched conflict proxy: {z['positive']} positive windows, {z['positive_unique_tracks']} unique positive scene/actor pairs across {z['positive_logs']} logs. Nominal TP {b['tp']}, FP {b['fp']}, FN {b['fn']}; exact region potential TP {z['tp']}, FP {z['fp']}, FN {z['fn']}. No affirmative conflict decision promoted. Potential is ambiguity, not probability; unmatched reference is excluded, not negative; stale and missing metric state remain unknown.
- Preserved TTL2 replay, causal Phase6 geometry, frozen HGB prediction, archived query times as evaluation grid, fixed causal ego projection, geometry ablations and TTC results. No vehicle-control action or physical true collision assessment.
- Gates: {json.dumps(x['gates'])}
- Full source/raw evidence in results/v2/phase8G_transfer_* and results/v2/phase8_G. Windows evidence folder Downloads/DriveScene_Phase8_Evidence/8G. Four generated PNGs plus CSV/NPZ, exact hash manifests. No PDF generated; 8H in-chat technical review and videos next.

"""
(R/'docs/V2/phase8_G_checkpoint.md').write_text(doc)
with (R/'docs/V2/phase8_project_log.md').open('a') as out:out.write('\n8G transfer evaluation finished: 113 scenes, 14 logs, 4538 keyframes. '+str(x['trajectory_labeled'])+' reference-supported windows. Numeric uncertainty gates pass='+str(x['all_numeric_uncertainty_gates_pass'])+'; no strict independent claim or affirmative conflict promotion. Full evidence in phase8_G_checkpoint.md. 8H pending.\n')
with (R/'docs/V2/phase8_architecture_plan.md').open('a') as out:out.write('\n8G revised transfer diagnostic executed on all 113 scenes/14 logs; strict independence remains blocked. See phase8_G_checkpoint.md. 8H pending.\n')
compact=R/'docs/V2/phase8_G_evidence';compact.mkdir(exist_ok=True)
for n in ['summary.json','8G_current_coverage.csv','8G_future_coverage.csv','8G_geometry_conflicts.csv','8G_conflicts_by_log.csv','8G_log_cluster_coverage.csv','8G_TTC_metrics.csv','input_hashes.json','output_hashes.json']:
 shutil.copy2(O/n,compact/n)
dest=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8G')
for p in [R/'docs/V2/phase8_G_checkpoint.md',R/'src/v2/phase8G_finalize.py',V/'phase8G_transfer_pipeline.log']:shutil.copy2(p,dest/p.name)
# Raw inputs preserved and mirrored, compact shards rather than raw images.
rawdest=dest/'raw_inputs';rawdest.mkdir(exist_ok=True)
for s in ['data_test','motion_test','geometry_test','actor_test','test_cache']:
 source=V/('phase8G_transfer_'+s); target=rawdest/source.name;shutil.copytree(source,target,dirs_exist_ok=True)
 for p in source.rglob('*'):
  if p.is_file():assert sha(p)==sha(target/p.relative_to(source)),p
print(doc,flush=True)
subprocess.run(['git','-C',str(R),'add','docs/V2/phase8_G_checkpoint.md','docs/V2/phase8_G_evidence','docs/V2/phase8_project_log.md','docs/V2/phase8_architecture_plan.md'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Complete-Phase8G-large-cross-phase-transfer-diagnostic'],check=True)
subprocess.run(['git','-C',str(R),'push','origin','phase8-work'],check=True)
print('G FINALIZED AND PUSHED; 8H pending',flush=True)
