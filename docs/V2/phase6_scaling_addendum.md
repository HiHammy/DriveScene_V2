# Phase 6 scaling addendum (joint Phase 6/7 study)
Original Phase6 guide remains unchanged pending explicit review and PDF approval.

## Expanded dataset
| Partition | Scenes | Frames | Logs | Labeled velocity | Labeled trajectory |
|---|---:|---:|---:|---:|---:|
| train | 194 | 7818 | 12 | 18846 | 15238 |
| development | 19 | 768 | 4 | 1727 | 1398 |
| test | 58 | 2327 | 7 | 4089 | 3370 |

## Phase6 confirmation velocity results
| Method | Vector MAE (m/s) | Closing MAE (m/s) |
|---|---:|---:|
| zero | 1.510824 | 1.382064 |
| cv_kf | 2.325183 | 2.154546 |
| old_hgb | 1.366912 | 1.248407 |
| hgb | 1.075823 | 0.973595 |

## Interpretation
Predeclared velocity point gates: True. Prior qualification: True. See learning_curve_velocity.csv and confirmation_paired_log_bootstrap.csv for full results. No final integration before review; 7 recording logs, earlier project exposure, conditional reference support. Original Phase6 metrics remain separate.

## Evidence
{"scope": "Hash checks, saved feature model replay, fold normalization and independently reconstructed final future annotations and velocity targets. Does not independently rerun perception/tracker or feature extraction. No tuning.", "verified_source_files": 1090, "forecast_points_replayed": 1723056, "max_model_replay_difference_m": 0.0, "confirmation_frames": 2327, "confirmation_velocity_labeled": 4089, "confirmation_trajectory_labeled": 3370, "old_kinematic_candidate_gates": {"displacement_ade": true, "displacement_fde": true, "absolute_ade": true, "absolute_fde": true, "moving": true}}

{"files": 1520, "bytes": 225063759, "inventory_sha256": "86321c751289bf5671f4c8dba09482aff08b755e45365f29d33b5c6e6a494c3f", "scope": "SHA-verified WSL and Windows copies, independent external backup pending"}
