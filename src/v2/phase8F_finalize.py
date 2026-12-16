from pathlib import Path
import hashlib,json,shutil
import pandas as pd
import numpy as np
R=Path.home()/'DriveScene-phase8';O=R/'results/v2/phase8_F'; C=R/'configs/v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,indent=2,allow_nan=False)+'\n')
sources=js(O/'input_hashes.json')
for name,h in sources.items():assert sha(Path(name))==h,name
f=js(C/'phase8G_frozen_protocol.json');assert f['parameter_sha']==sha(O/'fitted_uncertainty_parameters.json');assert f['source_code_sha']==sha(R/'src/v2/phase8F_run.py');assert f['protocol_sha']==sha(C/'phase8F_protocol.json')
assert f['cohort_audit_sha']==sha(O/'8G_cohort_audit.json') and f['confirmation_accessed'] is False
x=pd.read_csv(O/'selection_gates.csv');c=pd.read_csv(O/'conflict_geometry_ablation.csv')
assert len(x)==5 and x.qualified.sum()==2
assert ((c.tp+c.fp+c.fn+c.tn)==c.n).all()
assert ((c.tp+c.fn)==c.positive).all()
assert f['uncertainty_candidate']==x[x.qualified].sort_values('mean_area_m2').iloc[0].method
assert len(pd.read_csv(O/'8G_recording_log_exposure_audit.csv'))==68
assert len(pd.read_csv(O/'conditioned_propagated_ellipse_development_rows.csv'))==2568
assert len(pd.read_csv(O/'conditioned_propagated_ellipse_calibration_rows.csv'))==24812 # includes all train rows, explicit partition flags
for p in O.glob('*.png'):assert p.stat().st_size>10000,p
doc="""# Phase 8F — development-only ablation checkpoint and Phase 8G readiness

Executed 2026-12-16 on phase8-work. Protocol committed before run (9ea5cd4). Source inputs and previous A–E outputs verified. Frozen 8-fit-log / 4-calibration-log / 4-reused-development-log design unchanged. No Phase 8G test/confirmation access, no PDF, no new perception/trajectory training, no operational risk claim.

## Uncertainty comparison at 90% simultaneous (all six query points)
| Method | Development coverage | Mean region area (m²) | Worst supported subgroup coverage | Passed preregistered improvement gates |
|---|---:|---:|---:|---|
| Fixed circle | 93.56% | 1513.15 | 80.14% | No |
| Fixed propagated ellipse | 94.21% | 743.12 | 87.80% | Reference |
| Conditioned circle | 90.70% | 1290.35 | 77.78% | No |
| Conditioned propagated ellipse | 93.20% | 603.68 | 88.89% | Yes |
| Conditioned empirical ellipse | 93.06% | 610.35 | 88.89% | Yes |

Chosen research comparator: conditioned propagated ellipse, minimum mean area among two gate-qualified candidates. Conditioning uses causal range bins [0–15,15–30,30–50,50+] m and history <4 vs >=4; second moments shrunk toward global state residual second moment with 100 pseudo-rows; position-velocity cross terms retained. No bias correction, no explicit independently estimated process-noise term. Joint max score uses the frozen fit-log normalization and calibration-log empirical quantile. No formal independent conformal guarantees due to same-base OOF fit dependencies and repeated windows. 18.76% mean area improvement relative to fixed propagated ellipse at 1.00 percentage point lower coverage. Descriptive four-log cluster resampling interval 90.72–94.95%, minimum log 90.49%; only four logs, no inferential claim. Candidate not promoted as deployment model.

## Geometry ablation (2 m assumed combined disk, six archived query instants)
Numerically solve exact distance from the projected ego center to each covariance-shaped ellipse; compared with a circumscribing circle. Five analytic tests passed. Development 1398 supported windows, one positive in one unique actor track / one log, 1170 reference-unsupported complete windows:
- Nominal: TP 1, FP 2, FN 0.
- Fixed propagated ellipse outer disk: TP 1, FP 1056, FN 0; exact ellipse: TP 1, FP 889, FN 0.
- Chosen conditioned propagated ellipse outer disk: TP 1, FP 1033, FN 0; exact ellipse: TP 1, FP 839, FN 0. Reduces outer-circle errors 18.78%, remains 60.06% of reference negatives. Sufficient containment: TP 0, FP 0, FN 1; no guarantees from absence.
- Calibration: 8770 supported windows, 14 positives / 10 unique tracks / 4 logs; nominal TP11 FP25 FN3; selected exact TP14 FP4475 FN0. Rare proxy positives prevent affirmative conflict-rule selection. All methods, radii 1/2/3/4 m, group-by-log and per-window statuses preserved. Missing metric/history remains unknown; missing truth excludes scoring rather than implying negative. Future timestamps are an evaluation grid, not causal model features. No actual collision or braking claims.
- 90% current-state fixed vs conditioned ablation copied from A–E; no re-fit. The calibration-row CSVs contain all training archive rows with membership flags so source row order is retained; only calibration rows contribute to calibration results. Potential region intersection is ambiguity, not a warning probability or physical conflict.

## G readiness and hard blocker
All 850 nuScenes train/validation scenes across 68 recording logs audited from scene metadata and project allocation manifests. The 14 superficially unallocated logs/113 scenes all overlap the protected official validation and Phase 3 independent allocation at recording-log level. No eligible new recording log remains under the frozen requirements; 1445 prior scene directory entries inspected by path only. No new recording log selected, no confirmation labels opened, no numerical claim based on protected logs. Do not silently relax split or rerun old test as independent.

Frozen G protocol: configs/v2/phase8G_frozen_protocol.json and fitted_uncertainty_parameters.json. Confirm all-six >=88% aggregate, >=80% eligible supported subgroup (n>=100), area ratio <=0.90 vs fixed baseline, >=4 distinct fresh recording logs. Conflict sensitivity/precision promotion requires >=30 positive unique tracks across >=4 logs; otherwise descriptive only, no threshold changes after accessing confirmation. This gate is necessary but not sufficient for physical risk validation. Acquire genuinely new labeled/log-disjoint data compatible with the input pipeline, or explicitly revise the G experiment as a limited cross-phase transfer check with prior perception exposure. Synthetic exact safety ground truth is separate Phase 9 work, not a replacement for independent real-world confirmation. Wait for user decision before G.

Files: results/v2/phase8_F, Windows Downloads/DriveScene_Phase8_Evidence/8F and compact docs/V2/phase8_F_evidence. Reproduce with ~/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8F_run.py. 8H visual review and PDF deferred.
"""
(R/'docs/V2/phase8_F_checkpoint.md').write_text(doc)
with (R/'docs/V2/phase8_project_log.md').open('a') as p:p.write('\n2026-12-16: 8F executed under precommitted development-only protocol. Conditioned propagated ellipse selected as uncertainty research candidate (93.20% joint coverage, 18.76% smaller area). Exact ellipse intersection improves geometry but 839 false positive proxies remain on dev; no conflict rule promoted. G frozen, blocked on zero genuinely fresh logs; all 14 candidate logs overlap protected official val and the Phase3 independent allocation. No 8G labels accessed. See phase8_F_checkpoint.md.\n')
with (R/'docs/V2/phase8_architecture_plan.md').open('a') as p:p.write('\n2026-12-16: 8F complete. 8G frozen but blocked pending a genuinely new dataset/log-disjoint cohort or explicitly revised scientific scope. No confirmation accessed; 8H and report pending.\n')
compact=R/'docs/V2/phase8_F_evidence';compact.mkdir(exist_ok=True)
for name in ['8G_cohort_audit.json','8G_recording_log_exposure_audit.csv','coverage_ablation.csv','conflict_geometry_ablation.csv','conflict_grouped_by_log.csv','current_state_90_ablation.csv','ellipse_analytic_tests.csv','fit_bin_support.csv','fitted_uncertainty_parameters.json','log_cluster_coverage.csv','selection_gates.csv','input_hashes.json','summary.json']:
 shutil.copy2(O/name,compact/name)
outs={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='output_hashes.json'}
dump(O/'output_hashes.json',outs);shutil.copy2(O/'output_hashes.json',compact/'output_hashes.json')
dest=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8F');dest.mkdir(parents=True,exist_ok=True)
for p in O.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
for p in [C/'phase8F_protocol.json',C/'phase8G_frozen_protocol.json',R/'src/v2/phase8F_run.py',R/'src/v2/phase8F_finalize.py',R/'docs/V2/phase8_F_checkpoint.md']:shutil.copy2(p,dest/p.name)
for n,h in outs.items():assert sha(dest/n)==h,n
print('VERIFIED',len(sources),'source hashes',len(outs),'output hashes',sum(p.stat().st_size for p in O.iterdir() if p.is_file()),'bytes;',len(list(O.glob('*.png'))),'PNG figures; Windows mirror',dest,flush=True)
