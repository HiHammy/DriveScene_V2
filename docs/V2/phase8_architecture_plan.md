# Phase 8 — Uncertainty propagation, TTC and predicted path conflicts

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

2026-12-16 A–E execution checkpoint complete; evidence and limitations in phase8_AE_checkpoint.md. No final acceptance or confirmation. Metadata-only candidate inventory needs further exposure audit.

2026-12-16: 8F complete. 8G frozen but blocked pending a genuinely new dataset/log-disjoint cohort or explicitly revised scientific scope. No confirmation accessed; 8H and report pending.

8G revised transfer diagnostic executed on all 113 scenes/14 logs; strict independence remains blocked. See phase8_G_checkpoint.md. 8H pending.

8H review draft/assets assembled; PDF and closure await user approval.

2026-12-16: 8H final study guide approved and archived; Phase 8 research milestone/documentation closed. Scientific restrictions from 8G remain unchanged; strict independent validation and affirmative physical-conflict use are not approved. Phase 9 not started.
