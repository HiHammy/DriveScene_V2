from pathlib import Path
import json,hashlib,subprocess,csv
p7=Path('/home/michael/DriveScene-phase7'); p8=Path('/home/michael/DriveScene-phase8')
assert not p8.exists(), 'Existing Phase 8 worktree; inspect before modifying.'
subprocess.run(['git','-C',str(p7),'worktree','add','-b','phase8-work',str(p8),'HEAD'],check=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
V=p7/'results/v2'; inputs={}
for part in ['train','development']:
 root=V/f'phase67_scaling_data_{part}'
 meta=json.loads((root/'summary.json').read_text())
 for name,h in meta['sha256'].items():
  path=root/name; assert sha(path)==h,(path,h)
  inputs[str(path.relative_to(p7))]=h
for name in ['train_oof_predictions.npz','development_predictions_194.npz','velocity_194.joblib']:
 path=V/'phase67_scaling_models'/name;inputs[str(path.relative_to(p7))]=sha(path)
for name in ['phase67_scaling_split.json','phase67_scaling_disposition.json','phase67_scaling_model_protocol.json','phase7_research_disposition.json']:
 path=p7/'configs/v2'/name;inputs[str(path.relative_to(p7))]=sha(path)
plan="""# Phase 8 — Uncertainty propagation, TTC and predicted path conflicts

Status: initiated 2026-12-16. Proposed research roadmap, not a frozen numerical acceptance protocol. No confirmation labels accessed for Phase 8 and no new model fitting. Source: V2 assignment sections 9, 11, 12 and build sequence, plus Phase 6/7 dispositions.

| Stage | Scope | Evidence / exit condition |
|---|---|---|
| 8A | Frozen input contract, causal eligibility, split and unit tests | Validate coordinate conventions, timestamps, model identity and hashes; enumerate reference-supported vs unsupported windows; metadata-only audit of available new recording logs before selecting final split. |
| 8B | Current-state uncertainty | Estimate empirical position and velocity uncertainty using causal predictors and OOF residuals; compare fixed-scale and feature-conditioned intervals; separate surface-to-center bias, velocity error and proxy uncertainty. Preserve missing/occluded uncertainty as a separate status; test growth with age, never silently fabricate metric points. |
| 8C | Future trajectory uncertainty | Use expanded CV-HGB as frozen research comparator; compare propagated covariance with empirical horizon-dependent residual radii/ellipses, including covariance cross-terms or explicit independence approximation. Calibrate separately, measure pointwise and simultaneous coverage, width/area and subgroup support. LSTM diagnostic only, not silently promoted. |
| 8D | Relative geometry and TTC | Implement constant-relative-velocity TTC only for defensible closing and footprint/corridor assumptions; distinguish radial proxy, footprint conflict time, non-closing and unknown; synthetic analytic tests plus supported real-data proxy error. No braking decisions. |
| 8E | Ego-corridor conflict | Causal projected ego path and explicitly assumed footprints, synchronized actor future positions; compare deterministic overlap to uncertainty-aware potential conflict/unknown. Observed future ego pose and reference labels used only for scoring, never forecast inputs. Separate corridor/path overlap from simultaneous physical contact. |
| 8F | Development comparison and uncertainty ablation | Fixed-vs-conditioned uncertainty, with-vs-without uncertainty gating, coverage/width tradeoffs, false/missed proxy conflicts and abstention; grouped recording-log diagnostics, no confirmation tuning. Freeze method, thresholds and acceptance gates before independent evaluation. |
| 8G | Independent confirmation and disposition | Seek new recording-log-disjoint cohort excluding all documented consumed test logs. If not available, explicitly report limited public-data evidence and reserve stronger ground-truth TTC/conflict evaluation for Phase 9 CARLA. Report point and log-cluster uncertainty, failures and support. |
| 8H | Technical review and closeout | Real camera and BEV overlays, uncertainty graphics, representative good/typical/poor clips, raw CSV/NPZ, scripts and provenance. Full in-chat review before separately approved PDF. No Phase 9 implementation without authorization. |

Baseline: expanded Phase 6 HGB propagated as CV-HGB is preferred research candidate, not a deployed runtime promotion. Prior LSTM failed frozen gates. Prior Phase 7 tests are consumed and may be used only as labeled historical diagnostic data, not fresh confirmation. Existing 194-scene train OOF and 19-scene development archives are usable for design; upstream exposure and OOF dependence prevent claiming strict independent conformal guarantees. Any formal calibration claim requires a separate appropriate calibration cohort, with dependence addressed. Do not use future reference features or tune on held-out test. Numerical thresholds, corridor geometry and TTC definitions must be frozen before confirmation.

Assignment boundary: uncertainty/coverage rather than collision probability; Phase 9 evaluates exact simulator ground truth, false alarms, missed conflicts and alert timing. No safety-certified outputs or closed-loop controls.

8A first checkpoint: verified prior train and development archive input hashes and recorded frozen comparator source hashes. Worktree separate from Phase 7; upstream arrays remain read-only in Phase 7. Full eligibility, occlusion contract, feature/schema checks and new log audit remain to be completed.
"""
(p8/'docs/V2/phase8_architecture_plan.md').write_text(plan)
(p8/'docs/V2/phase8_project_log.md').write_text('# Phase 8 project log\n\n2026-12-16: initiated Phase 8, read original assignment, recovered frozen Phase 6/7 interfaces, created separate phase8-work worktree and verified initial train/development sources. 8A input contract in progress; roadmap 8A–8H recorded. No confirmation labels accessed, no new training or evaluation yet. Existing unrelated Phase 7 untracked supplemental script left untouched.\n')
(p8/'configs/v2/phase8_initial_input_manifest.json').write_text(json.dumps({'status':'8A_initial_hash_check_only','source_worktree':str(p7),'source_commit':subprocess.check_output(['git','-C',str(p7),'rev-parse','HEAD'],text=True).strip(),'inputs':inputs,'phase8_confirmation_accessed':False},indent=2)+'\n')
print('VERIFIED',len(inputs),'input hashes; worktree',p8,flush=True)
subprocess.run(['git','-C',str(p8),'add','docs/V2/phase8_architecture_plan.md','docs/V2/phase8_project_log.md','configs/v2/phase8_initial_input_manifest.json'],check=True)
subprocess.run(['git','-C',str(p8),'commit','-m','Initialize-Phase8-roadmap-and-frozen-input-audit'],check=True)
subprocess.run(['git','-C',str(p8),'push','-u','origin','phase8-work'],check=True)
subprocess.run(['git','-C',str(p8),'status','-sb'],check=True)
