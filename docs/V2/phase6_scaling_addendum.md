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


2026-12-16: User explicitly authorized finishing append-only A6 after previous chat timed out. Existing Phase6 89-page guide preserved byte-for-byte in the preappend backup; updated canonical guide is 116 pages (27 appended), with all 89 original pages text-identical and raster-identical at 72 dpi. All 46 registered A6 visual assets and 78 original review inventory hashes verified. 176 total visual items across original and A6 checklists; new pages rendered, representative plots/tables/camera pages inspected. Original Phase6 and Phase7 experiments unchanged; no model promotion/integration, new training, or Phase7 PDF. A6 PDF, standalone appendix, QA checklist, original backup, and plot sources locally retained. Current PDF SHA256 67b97954c5e75e551b933a0575e9490880471196365db11ea0ef1c67b27944a1. Original PDF SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e. Phase7 must be presented in THIS chat as a complete standalone technical review with figures, equations, measured examples, original and expanded results, saved locally with exact inputs before separate explicit PDF approval. User will greenlight the Phase7 chat review; do not start it prematurely. External independent backup remains outstanding.
