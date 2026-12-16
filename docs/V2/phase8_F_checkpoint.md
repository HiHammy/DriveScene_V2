# Phase 8F — development-only ablation checkpoint and Phase 8G readiness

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
