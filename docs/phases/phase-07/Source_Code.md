# Phase 7 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Use sealed motion inputs and causal history; evaluate constant-motion and learned forecasting baselines, train temporal variants, test refinements, then compare trajectory errors and scene examples using frozen selection.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_models.py](../../../src/v2/phase67_scaling_models.py) | Fixed-size learning curves, full log-OOF diagnostics, and frozen confirmation evaluation. No retraining after opening confirmation. Model definitions/hyperparameters match original phases. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase67_scaling_model_protocol.json, phase67_scaling_split.json, feature_index.csv, original32_parity.json, train_oof_predictions.npz, learning_curve_velocity.csv, learning_curve_t |
| [phase7_kinematic_baselines.py](../../../src/v2/phase7_kinematic_baselines.py) | Phase 7 initial causal kinematic baseline, training partition only. Future sample timestamps are offline forecast query times; future positions are scoring labels. No Phase 7 development/test data access, no reference position as forecast input. | Symbols: read, js, sha, write, dump; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase7_baseline_protocol.json, phase7_frozen_split.json, summary.json, measurement_rows.csv, motion_rows.csv, predictions.csv, frame_timing.csv |
| [phase7_refinement.py](../../../src/v2/phase7_refinement.py) | Phase7D train-only refinement, then frozen candidate development comparison. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase7_development_protocol.json, features.npz, feature_index.csv, metrics.csv, predictions.csv, summary.json, phase7_frozen_split.json, feature_schema.json, phase7_refinement_sele |

## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_geometry_train.py](../../../src/v2/phase67_scaling_geometry_train.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; File literals: phase67_scaling_feature_protocol.json, phase67_scaling_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, features.npz, feature_index.csv, source_manifest.csv, fea |
| [phase67_scaling_motion_train.py](../../../src/v2/phase67_scaling_motion_train.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase7_audit_temporal_train.py](../../../src/v2/phase7_audit_temporal_train.py) | Verify Phase7C saved predictions and fold isolation; archive without dev/test access. | Symbols: read, js, sha, write, dump; File literals: phase7_temporal_train_selection.json, summary.json, metrics.csv, training_history.csv, proposed_selection.json, feature_schema.json, audit.json, phase7_temporal_protocol.json, feat |
| [phase7_temporal_train.py](../../../src/v2/phase7_temporal_train.py) | Phase7C: causal supervised future displacement models, grouped training OOF only. | Symbols: read, js, sha, dump, write; File literals: phase7_temporal_protocol.json, feature_index.csv, feature_schema.json, measurement_rows.csv, trajectory_points.csv, features.npz, comparison.csv, metrics.csv, predictions.csv, trai |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [cache_phase67_scaling_confirmation.py](../../../src/v2/cache_phase67_scaling_confirmation.py) | Compact resumable front-camera cache. Independent test only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase67_scaling_split.json, pha |
| [cache_phase7_sealed_test.py](../../../src/v2/cache_phase7_sealed_test.py) | Compact resumable front-camera cache. Independent test only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase7_frozen_split.json, phase |
| [phase67_scaling_data.py](../../../src/v2/phase67_scaling_data.py) | Construct exact Phase6 velocity and Phase7 trajectory targets on scaling cohorts. Original causal feature schema and future-chain eligibility; no fit, no test read unless explicitly called after frozen selection. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase67_scaling_split.json, feature_index.csv, features.npz, velocity.npz, velocity_index.csv, measurement_rows.csv, frames.csv, trajectory.npz |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_run.sh](../../../src/v2/phase67_scaling_run.sh) | Runs on Michael's machine. Never writes the original Phase6/7 result folders. | See source |
| [phase7_kinematic_development.py](../../../src/v2/phase7_kinematic_development.py) | Phase 7 initial causal kinematic baseline, training partition only. Future sample timestamps are offline forecast query times; future positions are scoring labels. No Phase 7 development/test data access, no reference position as forecast input. | Symbols: read, js, sha, write, dump; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase7_baseline_protocol.json, phase7_frozen_split.json, summary.json, measurement_rows.csv, motion_rows.csv, predictions.csv, frame_timing.csv |
| [phase7_temporal_development.py](../../../src/v2/phase7_temporal_development.py) | Phase7C: causal supervised future displacement models, grouped training OOF only. | Symbols: read, js, sha, dump, write; File literals: lstm_full.pt, phase7_temporal_protocol.json, feature_index.csv, feature_schema.json, measurement_rows.csv, trajectory_points.csv, features.npz, phase7_temporal_train_selection.json |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_geometry_test.py](../../../src/v2/phase67_scaling_geometry_test.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; File literals: phase67_scaling_confirmation_selection.json, phase67_scaling_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, features.npz, feature_index.csv, source_manifest.cs |
| [phase67_scaling_motion_test.py](../../../src/v2/phase67_scaling_motion_test.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase67_scaling_replay.py](../../../src/v2/phase67_scaling_replay.py) | Replay frozen DS-A and TTL2 on scaling training scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase67_scaling_split.json, phase67_scaling_replay_protocol.json, motion.csv |
| [phase67_scaling_replay_test.py](../../../src/v2/phase67_scaling_replay_test.py) | Replay frozen DS-A and TTL2 on Phase7 reserved scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase67_scaling_split.json, phase67_scaling_confirmation_selection.json, motion.csv, test_summary.json |
| [phase7_geometry_test.py](../../../src/v2/phase7_geometry_test.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase7_frozen_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, metrics.csv, predictions.csv, source_manifest.csv, features.npz, feature_index.csv, feature_schema |
| [phase7_kinematic_test.py](../../../src/v2/phase7_kinematic_test.py) | Phase 7 initial causal kinematic baseline, training partition only. Future sample timestamps are offline forecast query times; future positions are scoring labels. No Phase 7 development/test data access, no reference position as forecast input. | Symbols: read, js, sha, write, dump; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase7_baseline_protocol.json, phase7_frozen_split.json, summary.json, measurement_rows.csv, motion_rows.csv, predictions.csv, frame_timing.csv |
| [phase7_motion_test.py](../../../src/v2/phase7_motion_test.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase7_refinement_test.py](../../../src/v2/phase7_refinement_test.py) | Phase7D train-only refinement, then frozen candidate development comparison. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: phase7_development_protocol.json, features.npz, feature_index.csv, metrics.csv, predictions.csv, summary.json, phase7_frozen_split.json, feature_schema.json, phase7_refinement_sele |
| [phase7_replay_test.py](../../../src/v2/phase7_replay_test.py) | Replay frozen DS-A and TTL2 on Phase7 reserved scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase7_frozen_split.json, phase7_frozen_test_selection.json, motion.csv, test_summary.json |
| [phase7_temporal_test.py](../../../src/v2/phase7_temporal_test.py) | Phase7C: causal supervised future displacement models, grouped training OOF only. | Symbols: read, js, sha, dump, write; File literals: lstm_full.pt, phase7_temporal_protocol.json, feature_index.csv, feature_schema.json, measurement_rows.csv, trajectory_points.csv, features.npz, phase7_temporal_train_selection.json |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [audit_phase7_review_and_multi_actor_video.py](../../../src/v2/audit_phase7_review_and_multi_actor_video.py) | Checks or diagnoses audit phase7 review and multi actor video. | Symbols: read, write, sha, save, subgroup; File literals: camera_only.mp4, camera_and_forecasts.mp4, real_scene_multi_actor_panel.png, inventory.csv, trajectory.npz, predictions.npz, trajectory_index.csv, confirmation_trajectory_metrics.c |
| [phase67_scaling_audit_run.sh](../../../src/v2/phase67_scaling_audit_run.sh) | Checks or diagnoses phase67 scaling audit run. | See source |
| [phase7_audit_final.py](../../../src/v2/phase7_audit_final.py) | Phase7E sealed-test scoring audit, no fitting or architecture changes. | Symbols: read, js, sha, dump, write; File literals: phase7_frozen_test_selection.json, phase7_frozen_split.json, summary.json, features.npz, feature_index.csv, comparison.csv, metrics.csv, verified_metrics.csv, window_metrics.csv, s |
| [phase7_audit_initial.py](../../../src/v2/phase7_audit_initial.py) | Audit initial kinematic baseline outputs, preserve raw evidence, and record milestone. | Symbols: read, js, sha, write, dump; File literals: summary.json, comparison.csv, source_manifest.csv, kinematic_audit_summary.json, initial_inventory.csv, initial_archive_summary.json, trajectory_points.csv, window_metrics.csv |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase7_approved_study_guide.py](../../../src/v2/export_phase7_approved_study_guide.py) | Generates, reviews or packages documentation/visual evidence for export phase7 approved study guide. | Symbols: read, sha, write, txt, line; File literals: DriveScene_V2_Phase7_Technical_Study_Guide.pdf, inventory.csv, phase7_equations_vector.pdf, pdf_inclusion_checklist.csv, guide_summary.json, review_asset_manifest.csv, phase7_equat |
| [export_phase7_chat_review.py](../../../src/v2/export_phase7_chat_review.py) | Generates, reviews or packages documentation/visual evidence for export phase7 chat review. | Symbols: sha, read, write, save, source; File literals: train_comparison.csv, temporal_train_metrics.csv, refinement_development_metrics.csv, refinement_train_metrics.csv, final_audit_verified_metrics.csv, final_audit_paired_log_bootstr |
| [export_phase7_real_scene_videos.py](../../../src/v2/export_phase7_real_scene_videos.py) | Generates, reviews or packages documentation/visual evidence for export phase7 real scene videos. | Symbols: read, write, sha, trajectories, text; File literals: inventory.csv, trajectory.npz, predictions.npz, trajectory_index.csv, review_asset_manifest.csv, camera_only.mp4, camera_and_forecasts.mp4, video_manifest.csv, frame_manifest.csv, |
| [export_phase7_scene_overviews.py](../../../src/v2/export_phase7_scene_overviews.py) | Generates, reviews or packages documentation/visual evidence for export phase7 scene overviews. | Symbols: read, write, sha, color, txt; File literals: video_manifest.csv, inventory.csv, actors_gap0.csv, _all_actor_CV_HGB.mp4, _all_actor_CV_HGB.png, frames.csv |
| [export_phase7_scene_videos.py](../../../src/v2/export_phase7_scene_videos.py) | Generates, reviews or packages documentation/visual evidence for export phase7 scene videos. | Symbols: read, write, sha, font, text; File literals: video_manifest.csv, inventory.csv, actors_gap0.csv, frames.csv, _CAM_FRONT.mp4, _forecast_review.mp4, _frame_manifest.csv, _actors_gap0.csv, _forecast.png |
| [finalize_phase7_chat_review.py](../../../src/v2/finalize_phase7_chat_review.py) | Generates, reviews or packages documentation/visual evidence for finalize phase7 chat review. | Symbols: read, write, sha, save, table; File literals: DriveScene_v2_Assignment.pdf, temporal_train_summary.json, train_summary.json, temporal_train_feature_schema.json, final_audit_summary.json, final_archive_summary.json, temporal_tr |
| [reconstruct_phase7_latex_vectors.py](../../../src/v2/reconstruct_phase7_latex_vectors.py) | Generates, reviews or packages documentation/visual evidence for reconstruct phase7 latex vectors. | Symbols: Reader; File literals: .clips.json |
| [export_phase7_approved_study_guide.py](report_source/export_phase7_approved_study_guide.py) | Generates, reviews or packages documentation/visual evidence for export phase7 approved study guide. | Symbols: read, sha, write, txt, line; File literals: DriveScene_V2_Phase7_Technical_Study_Guide.pdf, inventory.csv, phase7_equations_vector.pdf, pdf_inclusion_checklist.csv, guide_summary.json, review_asset_manifest.csv, phase7_equat |
| [phase7_equations_vector.tex](report_source/phase7_equations_vector.tex) | Generates, reviews or packages documentation/visual evidence for phase7 equations vector. | See source |
| [reconstruct_phase7_latex_vectors.py](report_source/reconstruct_phase7_latex_vectors.py) | Generates, reviews or packages documentation/visual evidence for reconstruct phase7 latex vectors. | Symbols: Reader; File literals: .clips.json |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_audit_archive.py](../../../src/v2/phase67_scaling_audit_archive.py) | Scaling evidence verification and archival. Runs only after complete sealed confirmation. | Symbols: read, js, sha, dump, write; File literals: summary.json, velocity_metrics.csv, trajectory_metrics.csv, paired_log_bootstrap.csv, phase67_scaling_model_protocol.json, phase67_scaling_confirmation_selection.json, phase67_scal |
| [phase67_scaling_freeze.py](../../../src/v2/phase67_scaling_freeze.py) | Freeze all full-fit candidates and the confirmation protocol before new inference. | Symbols: sha, js; File literals: phase67_scaling_confirmation_selection.json, train_selection.json, learning_curve_velocity.csv, learning_curve_trajectory.csv, training_history.csv, sample_counts.csv, original32_p |
| [phase7_closeout_development.py](../../../src/v2/phase7_closeout_development.py) | Phase7D closeout: independent saved-output audit and descriptive subgroup slices. | Symbols: read, js, sha, dump, write; File literals: phase7_refinement_selection.json, subgroups.csv, summary.json, phase7_development_disposition.json, development_inventory.csv, development_archive_summary.json, features.npz, featu |
| [phase7_closeout_e.py](../../../src/v2/phase7_closeout_e.py) | Phase7E archive and GitHub milestone after final audit. | Symbols: sha, js, dump, read, write; File literals: summary.json, phase7_frozen_test_selection.json, final_test_inventory.csv, final_archive_summary.json, phase7_research_disposition.json, test_summary.json, comparison.csv, metrics. |

## Configuration

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase67_scaling_confirmation_selection.json](../../../configs/v2/phase67_scaling_confirmation_selection.json) | Defines settings and frozen protocol for phase67 scaling confirmation selection. | Keys: scope, split_sha, test_scenes, source_sha, model_hashes |
| [phase67_scaling_disposition.json](../../../configs/v2/phase67_scaling_disposition.json) | Defines settings and frozen protocol for phase67 scaling disposition. | Keys: scope, velocity_point_gates_pass, trajectory_point_gates_pass, trajectory_candidate, old_baseline_gates |
| [phase67_scaling_feature_protocol.json](../../../configs/v2/phase67_scaling_feature_protocol.json) | Defines settings and frozen protocol for phase67 scaling feature protocol. | Keys: scope, split_sha, source_sha, old_phase6_geometry_sha, old_phase7_baseline_sha |
| [phase67_scaling_model_protocol.json](../../../configs/v2/phase67_scaling_model_protocol.json) | Defines settings and frozen protocol for phase67 scaling model protocol. | Keys: scope, split_sha, source_sha, data_source_sha, original_temporal_source_sha |
| [phase67_scaling_replay_protocol.json](../../../configs/v2/phase67_scaling_replay_protocol.json) | Defines settings and frozen protocol for phase67 scaling replay protocol. | Keys: scope, split_sha, source_sha, radial_proxy_sha, previous_phase7_test_selection_sha |
| [phase67_scaling_split.json](../../../configs/v2/phase67_scaling_split.json) | Defines settings and frozen protocol for phase67 scaling split. | Keys: scope, train, development, test, nested_sizes |
| [phase7_baseline_protocol.json](../../../configs/v2/phase7_baseline_protocol.json) | Defines settings and frozen protocol for phase7 baseline protocol. | Keys: scope, base_commit, split_sha, phase6_disposition_sha, phase6_hgb_sha |
| [phase7_development_disposition.json](../../../configs/v2/phase7_development_disposition.json) | Defines settings and frozen protocol for phase7 development disposition. | Keys: scope, learned_candidates, gates, development_summary_sha, audit_sha |
| [phase7_development_protocol.json](../../../configs/v2/phase7_development_protocol.json) | Defines settings and frozen protocol for phase7 development protocol. | Keys: scope, split_sha, initial_selection_sha, refinements, training |
| [phase7_frozen_split.json](../../../configs/v2/phase7_frozen_split.json) | Defines settings and frozen protocol for phase7 frozen split. | Keys: scope, seed, train, development, test |
| [phase7_frozen_test_selection.json](../../../configs/v2/phase7_frozen_test_selection.json) | Defines settings and frozen protocol for phase7 frozen test selection. | Keys: scope, split_sha, test_scenes, source_sha, model_sha |
| [phase7_refinement_selection.json](../../../configs/v2/phase7_refinement_selection.json) | Defines settings and frozen protocol for phase7 refinement selection. | Keys: candidate, qualified, gates, model_sha, scope |
| [phase7_research_disposition.json](../../../configs/v2/phase7_research_disposition.json) | Defines settings and frozen protocol for phase7 research disposition. | Keys: scope, selected, selection_status, test_consumed, test_promotion_allowed |
| [phase7_temporal_protocol.json](../../../configs/v2/phase7_temporal_protocol.json) | Defines settings and frozen protocol for phase7 temporal protocol. | Keys: scope, split_sha, baseline_protocol_sha, source_sha, models |
| [phase7_temporal_train_selection.json](../../../configs/v2/phase7_temporal_train_selection.json) | Defines settings and frozen protocol for phase7 temporal train selection. | Keys: candidate, qualified, gates, model_sha, scope |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [append_phase6_scaling_guide.py](../../../src/v2/append_phase6_scaling_guide.py) | Supports append phase6 scaling guide. | Symbols: sha, rows, dump, txt, line; File literals: A6_appendix.pdf, inventory.csv, A6_pdf_verification.json, review_asset_manifest.csv, A6_pdf_inclusion_checklist.csv |
| [export_phase6_scaling_review.py](../../../src/v2/export_phase6_scaling_review.py) | Phase6 append-only scaling review graphics and raw sources. No PDF changes. | Symbols: read, write, sha, save, table; File literals: sample_counts.csv, phase67_scaling_model_protocol.json, learning_curve_velocity.csv, phase67_scaling_split.json, velocity_metrics.csv, range_metrics.csv, error_percentiles.csv, log |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [supplement_phase7_review.py](../../../archive/workstation_source/DriveScene-phase7/src/v2/supplement_phase7_review.py) | Supports supplement phase7 review. | Symbols: read, write, sha, save, box; File literals: phase7_temporal_protocol.json, DriveScene_v2_Assignment.pdf, inventory.csv, review_asset_manifest.csv, confirmation_trajectory_metrics.csv |
| [drivescene_phase7_pdf_tmp.py](../../../archive/workstation_source/loose_download_scripts/drivescene_phase7_pdf_tmp.py) | Generates, reviews or packages documentation/visual evidence for drivescene phase7 pdf tmp. | Symbols: read, sha, write, txt, line; File literals: DriveScene_V2_Phase7_Technical_Study_Guide.pdf, inventory.csv, phase7_equations_vector.pdf, pdf_inclusion_checklist.csv, guide_summary.json, review_asset_manifest.csv |
| [drivescene_phase7_publish_tmp.py](../../../archive/workstation_source/loose_download_scripts/drivescene_phase7_publish_tmp.py) | Coordinates or preserves drivescene phase7 publish tmp. | Symbols: sha; File literals: DriveScene_V2_Phase7_Technical_Study_Guide.pdf, guide_summary.json, pdf_inclusion_checklist.csv, phase7_equations_vector.clips.json, phase7_equations_vector.pdf, closeout.json |
| [phase7_chat_preview.py](../../../archive/workstation_source/loose_download_scripts/phase7_chat_preview.py) | Supports phase7 chat preview. | Imports: base64, cv2, pathlib |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
