# Phase 6 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Extract motion geometry and causal velocity features, construct development and sealed test selections, compare candidate velocity estimators and gap handling, then preserve and evaluate the Phase 6/7 scaling replay.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_models.py](../../../src/v2/phase67_scaling_models.py) | Fixed-size learning curves, full log-OOF diagnostics, and frozen confirmation evaluation. No retraining after opening confirmation. Model definitions/hyperparameters match original phases. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase67_scaling_model_protocol.json, phase67_scaling_split.json, feature_index.csv, original32_parity.json, train_oof_predictions.npz, learning_curve_velocity.csv, learning_curve_t |
| [phase6_adaptive_motion.py](../../../src/v2/phase6_adaptive_motion.py) | Phase6 adaptive motion estimator: train-only grouped out-of-fold selection. All model inputs are causal; evaluation reference is joined after feature extraction. | Symbols: read, write, js, dump, sha; CLI: --cohort; File literals: phase6_frozen_split.json, phase6_adaptive_protocol.json, metrics.csv, predictions.csv, features.csv, summary.json, measurement_rows.csv, motion_rows.csv, folds.json, phase6_adaptiv |
| [phase6_geometry_motion.py](../../../src/v2/phase6_geometry_motion.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase6_frozen_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, metrics.csv, predictions.csv, source_manifest.csv, features.npz, feature_index.csv, feature_schema |
| [drivescene_dataset_rationale_tmp.py](report_source/historical_addendum/drivescene_dataset_rationale_tmp.py) | Implements or defines drivescene dataset rationale tmp. | Imports: pathlib |

## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_geometry_train.py](../../../src/v2/phase67_scaling_geometry_train.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; File literals: phase67_scaling_feature_protocol.json, phase67_scaling_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, features.npz, feature_index.csv, source_manifest.csv, fea |
| [phase67_scaling_motion_train.py](../../../src/v2/phase67_scaling_motion_train.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [cache_phase67_scaling_confirmation.py](../../../src/v2/cache_phase67_scaling_confirmation.py) | Compact resumable front-camera cache. Independent test only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase67_scaling_split.json, pha |
| [cache_phase6_sealed_test.py](../../../src/v2/cache_phase6_sealed_test.py) | Compact resumable front-camera cache. Independent test only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase6_frozen_split.json, phase |
| [phase67_scaling_data.py](../../../src/v2/phase67_scaling_data.py) | Construct exact Phase6 velocity and Phase7 trajectory targets on scaling cohorts. Original causal feature schema and future-chain eligibility; no fit, no test read unless explicitly called after frozen selection. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase67_scaling_split.json, feature_index.csv, features.npz, velocity.npz, velocity_index.csv, measurement_rows.csv, frames.csv, trajectory.npz |
| [phase6_prepare_development.py](../../../src/v2/phase6_prepare_development.py) | Prepare a separate diagnostic development runner. Does not access test data. | Symbols: sha; File literals: phase6_adaptive_frozen_train_selection.json, summary.json, metrics.csv, folds.json, proposed_selection.json, phase6_adaptive_protocol.json, phase6_frozen_split.json |
| [phase6_prepare_test_runners.py](../../../src/v2/phase6_prepare_test_runners.py) | Generate Phase6 test runners from already-audited upstream replay. No test inference here. | Imports: pathlib |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_run.sh](../../../src/v2/phase67_scaling_run.sh) | Runs on Michael's machine. Never writes the original Phase6/7 result folders. | See source |
| [phase6_gap_development.py](../../../src/v2/phase6_gap_development.py) | Phase6D diagnostic: propagate prior metric state across missing observations. Uses development replay only. No reference data enters estimation; no final test access. | Symbols: read, js, sha, write, dump; File literals: predictions.csv, source_manifest.csv, comparison.csv, summary.json, sample_annotation.json, frames.csv |
| [phase6_motion_development.py](../../../src/v2/phase6_motion_development.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase6_motion_pilot.py](../../../src/v2/phase6_motion_pilot.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_geometry_test.py](../../../src/v2/phase67_scaling_geometry_test.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; File literals: phase67_scaling_confirmation_selection.json, phase67_scaling_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, features.npz, feature_index.csv, source_manifest.cs |
| [phase67_scaling_motion_test.py](../../../src/v2/phase67_scaling_motion_test.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase67_scaling_replay.py](../../../src/v2/phase67_scaling_replay.py) | Replay frozen DS-A and TTL2 on scaling training scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase67_scaling_split.json, phase67_scaling_replay_protocol.json, motion.csv |
| [phase67_scaling_replay_test.py](../../../src/v2/phase67_scaling_replay_test.py) | Replay frozen DS-A and TTL2 on Phase7 reserved scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase67_scaling_split.json, phase67_scaling_confirmation_selection.json, motion.csv, test_summary.json |
| [phase6_audit_test.py](../../../src/v2/phase6_audit_test.py) | Phase6F independent saved-output audit, no parameter changes. Recalculate scores from raw saved predictions/targets, verify provenance and log bootstrap. | Symbols: read, js, sha, write, dump; File literals: phase6_frozen_test_selection.json, phase6_frozen_split.json, feature_index.csv, features.npz, predictions.csv, verified_rows.csv, verified_comparison.csv, metrics.csv, log_paired_c |
| [phase6_gap_test.py](../../../src/v2/phase6_gap_test.py) | Phase6D diagnostic: propagate prior metric state across missing observations. Uses development replay only. No reference data enters estimation; no final test access. | Symbols: read, js, sha, write, dump; File literals: predictions.csv, source_manifest.csv, comparison.csv, summary.json, sample_annotation.json, frames.csv |
| [phase6_motion_test.py](../../../src/v2/phase6_motion_test.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase6_replay_test.py](../../../src/v2/phase6_replay_test.py) | Replay frozen DS-A and TTL2 on Phase6 reserved scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase6_frozen_split.json, phase6_frozen_test_selection.json, motion.csv, test_summary.json |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_audit_run.sh](../../../src/v2/phase67_scaling_audit_run.sh) | Checks or diagnoses phase67 scaling audit run. | See source |
| [phase6_audit_reference.py](../../../src/v2/phase6_audit_reference.py) | Independent timestamp/reference consistency check for Phase6 sealed test. No training, threshold selection or prediction alterations. | Symbols: read, js, velocity, eq; File literals: summary.json, frames.csv, sample.json, sample_annotation.json |
| [phase6_geometry_diagnostics.py](../../../src/v2/phase6_geometry_diagnostics.py) | Summarize frozen geometry estimator errors on training OOF and development. No new fits, no model or threshold change. | Symbols: read, write; File literals: stratified_metrics.csv, scene_metrics.csv, summary.json, measurement_rows.csv, predictions.csv |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase6_approved_study_guide.py](../../../src/v2/export_phase6_approved_study_guide.py) | Phase 6 approved study guide. Exact prior renderer; every manifest ID required. | Symbols: read, js, sha, write, dump; File literals: DriveScene_V2_Phase6_Technical_Study_Guide.pdf, candidate.pdf, pdf_inclusion_checklist.csv, guide_summary.json, review_asset_manifest.json |
| [export_phase6_chat_review.py](../../../src/v2/export_phase6_chat_review.py) | Phase6 approved chat review preservation. No PDF, no experimental changes. | Symbols: read, js, sha, write, dump; File literals: comparison.csv, metrics.csv, verified_comparison.csv, verified_gap_comparison.csv, summary.json, camera_manifest.csv, predictions.csv, measurement_rows.csv, review_asset_manifest.c |
| [phase6_review_camera_draft.py](../../../src/v2/phase6_review_camera_draft.py) | Phase6G measured camera review candidates. No training/tuning, no PDF. Scene selection is descriptive by held-out pooled HGB error, not a new evaluation. | Symbols: read, sha, write, txt, arrow; File literals: camera_manifest.csv, frames.csv, actors_gap0.csv, frame_geometry.json, summary.json |
| [phase6_review_draft_qa.py](../../../src/v2/phase6_review_draft_qa.py) | Generates, reviews or packages documentation/visual evidence for phase6 review draft qa. | File literals: draft_inventory.csv |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_audit_archive.py](../../../src/v2/phase67_scaling_audit_archive.py) | Scaling evidence verification and archival. Runs only after complete sealed confirmation. | Symbols: read, js, sha, dump, write; File literals: summary.json, velocity_metrics.csv, trajectory_metrics.csv, paired_log_bootstrap.csv, phase67_scaling_model_protocol.json, phase67_scaling_confirmation_selection.json, phase67_scal |
| [phase67_scaling_freeze.py](../../../src/v2/phase67_scaling_freeze.py) | Freeze all full-fit candidates and the confirmation protocol before new inference. | Symbols: sha, js; File literals: phase67_scaling_confirmation_selection.json, train_selection.json, learning_curve_velocity.csv, learning_curve_trajectory.csv, training_history.csv, sample_counts.csv, original32_p |
| [phase6_closeout_ef.py](../../../src/v2/phase6_closeout_ef.py) | Record Phase6 E/F completion with verified compact evidence, no guide or Phase7. | Symbols: js, sha, dump; File literals: phase6_frozen_test_selection.json, reference_audit_summary.json, phase6_research_disposition.json, archive_summary.json, ef_archive_summary.json, summary.json, comparison.csv, self |
| [phase6_finalize_review.py](../../../src/v2/phase6_finalize_review.py) | Coordinates or preserves phase6 finalize review. | Symbols: sha, read, write, redraw; File literals: summary.json, review_asset_manifest.csv, pdf_inclusion_checklist.csv, inventory.csv, chat_review_archive_summary.json |
| [phase6_freeze_geometry_protocol.py](../../../src/v2/phase6_freeze_geometry_protocol.py) | Coordinates or preserves phase6 freeze geometry protocol. | Imports: json, pathlib, subprocess |
| [phase6_freeze_test.py](../../../src/v2/phase6_freeze_test.py) | Coordinates or preserves phase6 freeze test. | Symbols: sha, js; File literals: phase6_frozen_test_selection.json, phase6_geometry_train_selection.json, summary.json, metrics.csv, feature_schema.json, phase6_frozen_split.json, phase6_geometry_protocol.json |
| [phase6_preserve_development.py](../../../src/v2/phase6_preserve_development.py) | Preserve development diagnostics and explicit negative results. | Symbols: sha, js; File literals: summary.json, comparison.csv, selftest.json, source_manifest.csv, metrics.csv, development_raw_inventory.csv |
| [phase6_publish_guide.py](../../../src/v2/phase6_publish_guide.py) | Coordinates or preserves phase6 publish guide. | Symbols: sha, read, dump; File literals: DriveScene_V2_Phase6_Technical_Study_Guide.pdf, candidate.pdf, guide_summary.json, pdf_inclusion_checklist.csv, prior_guides_manifest.json, inventory.csv, prior_guides.json, approv |
| [phase6_update_closeout.py](../../../src/v2/phase6_update_closeout.py) | Coordinates or preserves phase6 update closeout. | Imports: hashlib, json, pathlib |
| [drivescene_a6_patch_tmp.py](report_source/historical_addendum/drivescene_a6_patch_tmp.py) | Coordinates or preserves drivescene a6 patch tmp. | Imports: pathlib |
| [drivescene_a6_publish_tmp.py](report_source/historical_addendum/drivescene_a6_publish_tmp.py) | Coordinates or preserves drivescene a6 publish tmp. | Symbols: sha, dump; File literals: DriveScene_V2_Phase6_Technical_Study_Guide.pdf, A6_appendix.pdf, A6_pdf_inclusion_checklist.csv, A6_pdf_verification.json, guide_summary.json |

## Configuration

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_confirmation_selection.json](../../../configs/v2/phase67_scaling_confirmation_selection.json) | Defines settings and frozen protocol for phase67 scaling confirmation selection. | Keys: scope, split_sha, test_scenes, source_sha, model_hashes |
| [phase67_scaling_disposition.json](../../../configs/v2/phase67_scaling_disposition.json) | Defines settings and frozen protocol for phase67 scaling disposition. | Keys: scope, velocity_point_gates_pass, trajectory_point_gates_pass, trajectory_candidate, old_baseline_gates |
| [phase67_scaling_feature_protocol.json](../../../configs/v2/phase67_scaling_feature_protocol.json) | Defines settings and frozen protocol for phase67 scaling feature protocol. | Keys: scope, split_sha, source_sha, old_phase6_geometry_sha, old_phase7_baseline_sha |
| [phase67_scaling_model_protocol.json](../../../configs/v2/phase67_scaling_model_protocol.json) | Defines settings and frozen protocol for phase67 scaling model protocol. | Keys: scope, split_sha, source_sha, data_source_sha, original_temporal_source_sha |
| [phase67_scaling_replay_protocol.json](../../../configs/v2/phase67_scaling_replay_protocol.json) | Defines settings and frozen protocol for phase67 scaling replay protocol. | Keys: scope, split_sha, source_sha, radial_proxy_sha, previous_phase7_test_selection_sha |
| [phase67_scaling_split.json](../../../configs/v2/phase67_scaling_split.json) | Defines settings and frozen protocol for phase67 scaling split. | Keys: scope, train, development, test, nested_sizes |
| [phase6_adaptive_frozen_train_selection.json](../../../configs/v2/phase6_adaptive_frozen_train_selection.json) | Defines settings and frozen protocol for phase6 adaptive frozen train selection. | Keys: variants, model_sha, train_summary_sha, train_qualified, scope |
| [phase6_adaptive_protocol.json](../../../configs/v2/phase6_adaptive_protocol.json) | Defines settings and frozen protocol for phase6 adaptive protocol. | Keys: scope, features, candidates, learning, selection |
| [phase6_frozen_split.json](../../../configs/v2/phase6_frozen_split.json) | Defines settings and frozen protocol for phase6 frozen split. | Keys: scope, seed, train, development, test |
| [phase6_frozen_test_selection.json](../../../configs/v2/phase6_frozen_test_selection.json) | Defines settings and frozen protocol for phase6 frozen test selection. | Keys: candidate, model_sha, split_sha, protocol_sha, train_selection_sha |
| [phase6_geometry_protocol.json](../../../configs/v2/phase6_geometry_protocol.json) | Defines settings and frozen protocol for phase6 geometry protocol. | Keys: scope, features, models, selection, gates |
| [phase6_geometry_train_selection.json](../../../configs/v2/phase6_geometry_train_selection.json) | Defines settings and frozen protocol for phase6 geometry train selection. | Keys: candidate, model_sha, features, train_qualified |
| [phase6_pilot_protocol.json](../../../configs/v2/phase6_pilot_protocol.json) | Defines settings and frozen protocol for phase6 pilot protocol. | Keys: scope, upstream_commit, phase5_selection_sha, phase5_split_sha, train_scenes |
| [phase6_research_disposition.json](../../../configs/v2/phase6_research_disposition.json) | Defines settings and frozen protocol for phase6 research disposition. | Keys: scope, frozen_candidate, test_gates, test_pass, cluster_intervals_clear_primary_gates |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [append_phase6_scaling_guide.py](../../../src/v2/append_phase6_scaling_guide.py) | Supports append phase6 scaling guide. | Symbols: sha, rows, dump, txt, line; File literals: A6_appendix.pdf, inventory.csv, A6_pdf_verification.json, review_asset_manifest.csv, A6_pdf_inclusion_checklist.csv |
| [export_phase6_scaling_review.py](../../../src/v2/export_phase6_scaling_review.py) | Phase6 append-only scaling review graphics and raw sources. No PDF changes. | Symbols: read, write, sha, save, table; File literals: sample_counts.csv, phase67_scaling_model_protocol.json, learning_curve_velocity.csv, phase67_scaling_split.json, velocity_metrics.csv, range_metrics.csv, error_percentiles.csv, log |
| [phase6_review_prior_guides.py](../../../src/v2/phase6_review_prior_guides.py) | Supports phase6 review prior guides. | File literals: prior_guides.json |
| [drivescene_a6_append_tmp.py](report_source/historical_addendum/drivescene_a6_append_tmp.py) | Supports drivescene a6 append tmp. | Symbols: sha, rows, dump, txt, line; File literals: A6_appendix.pdf, inventory.csv, A6_pdf_verification.json, review_asset_manifest.csv, A6_pdf_inclusion_checklist.csv |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
