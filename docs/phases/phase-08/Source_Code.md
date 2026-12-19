# Phase 8 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Construct uncertainty regions and age/horizon reliability, calibrate conditioned regions, test risk/TTC proxies and transfer on held-out inputs, and archive coverage/area and failure evidence. These are regional evidence diagnostics, not a guaranteed collision predictor.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [cache_phase8G_transfer.py](../../../src/v2/cache_phase8G_transfer.py) | Compact resumable front-camera cache. Cross-phase transfer only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase8G_transfer_split.json, ph |
| [phase8G_transfer_data.py](../../../src/v2/phase8G_transfer_data.py) | Construct exact Phase6 velocity and Phase7 trajectory targets on scaling cohorts. Original causal feature schema and future-chain eligibility; no fit, no test read unless explicitly called after frozen selection. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: sample.json, sample_annotation.json, phase8G_transfer_split.json, feature_index.csv, features.npz, velocity.npz, velocity_index.csv, measurement_rows.csv, frames.csv, trajectory.np |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase8F_run.py](../../../src/v2/phase8F_run.py) | Phase 8F frozen development-only ablations. No confirmation data or numerical labels read outside train/development. | Symbols: sha, js, dump, save, norm; File literals: fit_bin_support.csv, ellipse_analytic_tests.csv, coverage_ablation.csv, conflict_geometry_ablation.csv, conflict_grouped_by_log.csv, log_cluster_coverage.csv, selection_gates.csv, |
| [phase8G_predict.py](../../../src/v2/phase8G_predict.py) | Frozen CV-HGB inference for the transfer cohort, no fit or selection. | Symbols: sha, js; File literals: phase8G_transfer_selection.json, frozen_predictions.npz, velocity.npz, trajectory.npz, summary.json |
| [phase8G_transfer_geometry.py](../../../src/v2/phase8G_transfer_geometry.py) | Phase 6E: causal camera-geometry velocity regression; no final test during fit. All references are scoring/training targets only. Fit across recording logs. | Symbols: read, js, sha, dump, write; File literals: phase8G_transfer_selection.json, phase8G_transfer_split.json, measurement_rows.csv, motion_rows.csv, actors_gap0.csv, features.npz, feature_index.csv, source_manifest.csv, feature_ |
| [phase8G_transfer_motion.py](../../../src/v2/phase8G_transfer_motion.py) | Phase6 train-only pilot; causal motion estimates, evaluation labels kept separate. | Symbols: read, js, sha, dump, write; CLI: --cohort; File literals: selftest.json, motion_rows.csv, measurement_rows.csv, frame_timing.csv, source_manifest.csv, comparison.csv, summary.json, actors_gap0.csv, frames.csv, frame_geometry.json, sample. |
| [phase8G_transfer_run.sh](../../../src/v2/phase8G_transfer_run.sh) | Runs experiment/inference for phase8G transfer run. | See source |
| [phase8_AE_run.py](../../../src/v2/phase8_AE_run.py) | Phase 8A-E: exploratory uncertainty and geometric conflict proxies, no confirmation access. | Symbols: js, sha, dump, tab, df; File literals: 8A_contract.json, 8B_age_growth_synthetic.csv, 8B_parameters.json, 8C_parameters.json, 8B_coverage.csv, 8C_coverage.csv, 8D_analytic_tests.csv, 8D_proxy_metrics.csv, 8E_proxy_metri |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase8G_score.py](../../../src/v2/phase8G_score.py) | Phase8G transfer-only evaluation. Frozen parameters, no fitting, no new selection. | Symbols: sha, js, dump, save, norm; File literals: 8G_current_coverage.csv, 8G_TTC_metrics.csv, 8G_future_coverage.csv, 8G_geometry_conflicts.csv, 8G_conflicts_by_log.csv, 8G_log_cluster_coverage.csv, 8G_reliability_area.png, 8G_lo |
| [phase8G_score_when_ready.sh](../../../src/v2/phase8G_score_when_ready.sh) | Evaluates or compares phase8G score when ready. | See source |
| [phase8G_transfer_replay.py](../../../src/v2/phase8G_transfer_replay.py) | Replay frozen DS-A and TTL2 on Phase8G cross-phase transfer scenes; no model fitting. | File literals: scene_counts.csv, summary.json, phase8G_transfer_split.json, phase8G_transfer_selection.json, motion.csv, test_summary.json |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase8_study_guide.py](../../../src/v2/export_phase8_study_guide.py) | Generates, reviews or packages documentation/visual evidence for export phase8 study guide. | Symbols: sha, csvdf, pc, dec, integers; File literals: DriveScene_V2_Phase8_Technical_Study_Guide.pdf, current_state_90_ablation.csv, 8G_current_coverage.csv, selection_gates.csv, 8D_proxy_metrics.csv, 8G_TTC_metrics.csv, 8E_proxy_metr |
| [phase8H_camera_formula_supplement.py](../../../src/v2/phase8H_camera_formula_supplement.py) | Append standalone actual camera captures and complete formula/figure ledger; no report PDF. | Symbols: sha, js, log, finish; File literals: 8H_recording_log_allocation.png, 8H_transfer_eligibility.png, 8H_actor_state_uncertainty.png, 8H_forecast_uncertainty_concept.png, 8H_ego_corridor_concept.png, 8H_radial_ttc_exampl |
| [phase8H_review_assets.py](../../../src/v2/phase8H_review_assets.py) | Frozen Phase 8H visuals and actual camera clips, no new inference. | Symbols: js, sha, save, log, finish; File literals: 8H_architecture.png, 8H_TTC_geometry.png, 8H_ellipse_geometry.png, 8H_pointwise_vs_joint.png, conditioned_propagated_ellipse_rows.csv, case_selection.csv, camera_only.mp4, camera_a |
| [export_phase8_study_guide.py](report_source/export_phase8_study_guide.py) | Generates, reviews or packages documentation/visual evidence for export phase8 study guide. | Symbols: sha, csvdf, pc, dec, integers; File literals: DriveScene_V2_Phase8_Technical_Study_Guide.pdf, current_state_90_ablation.csv, 8G_current_coverage.csv, selection_gates.csv, 8D_proxy_metrics.csv, 8G_TTC_metrics.csv, 8E_proxy_metr |
| [phase8_equations_vector.tex](report_source/phase8_equations_vector.tex) | Generates, reviews or packages documentation/visual evidence for phase8 equations vector. | See source |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase8F_finalize.py](../../../src/v2/phase8F_finalize.py) | Coordinates or preserves phase8F finalize. | Symbols: sha, js, dump; File literals: 8G_cohort_audit.json, 8G_recording_log_exposure_audit.csv, coverage_ablation.csv, conflict_geometry_ablation.csv, conflict_grouped_by_log.csv, current_state_90_ablation.csv, ellips |
| [phase8G_finalize.py](../../../src/v2/phase8G_finalize.py) | Archive finished transfer diagnostic; runs only after verified scoring succeeds. | Symbols: sha, js, pct; File literals: summary.json, 8G_current_coverage.csv, 8G_future_coverage.csv, 8G_geometry_conflicts.csv, 8G_conflicts_by_log.csv, 8G_log_cluster_coverage.csv, 8G_TTC_metrics.csv, input_hashes.jso |
| [phase8_AE_finalize.py](../../../src/v2/phase8_AE_finalize.py) | Coordinates or preserves phase8 AE finalize. | Symbols: sha; File literals: 8E_development_empirical_circle_rows.csv, 8A_contract.json, 8B_parameters.json, 8B_coverage.csv, 8B_actor_status_summary.csv, 8B_paired_age_growth.csv, 8B_proxy_scale.csv, 8C_cover |

## Configuration

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase8F_protocol.json](../../../configs/v2/phase8F_protocol.json) | Defines settings and frozen protocol for phase8F protocol. | Keys: status, data, candidates, features, geometry |
| [phase8G_frozen_protocol.json](../../../configs/v2/phase8G_frozen_protocol.json) | Defines settings and frozen protocol for phase8G frozen protocol. | Keys: status, uncertainty_candidate, qualified_on_dev, conflict_decision, scientific_limit |
| [phase8G_transfer_selection.json](../../../configs/v2/phase8G_transfer_selection.json) | Defines settings and frozen protocol for phase8G transfer selection. | Keys: scope, split_sha, test_scenes, source_sha, original_source_sha |
| [phase8G_transfer_split.json](../../../configs/v2/phase8G_transfer_split.json) | Defines settings and frozen protocol for phase8G transfer split. | Keys: scope, scene_metadata_sha, test, train, development |
| [phase8_initial_input_manifest.json](../../../configs/v2/phase8_initial_input_manifest.json) | Defines settings and frozen protocol for phase8 initial input manifest. | Keys: status, source_worktree, source_commit, inputs, phase8_confirmation_accessed |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [finalize_phase8_pdf.py](../../../archive/workstation_source/DriveScene_Phase8_Evidence/pdf_qa/finalize_phase8_pdf.py) | Generates, reviews or packages documentation/visual evidence for finalize phase8 pdf. | Symbols: sha, append; File literals: DriveScene_V2_Phase8_Technical_Study_Guide.pdf, guide_summary.json, guide_tables.json, pdf_inclusion_checklist.csv, phase8_study_guide_pages.json, prior_guides_manifest.json |
| [drivescene_phase8_inputs_tmp.py](../../../archive/workstation_source/loose_download_scripts/drivescene_phase8_inputs_tmp.py) | Supports drivescene phase8 inputs tmp. | File literals: trajectory.npz, trajectory_index.csv |
| [drivescene_phase8_inspect_tmp.py](../../../archive/workstation_source/loose_download_scripts/drivescene_phase8_inspect_tmp.py) | Checks or diagnoses drivescene phase8 inspect tmp. | File literals: phase67_scaling_disposition.json, phase67_scaling_model_protocol.json, phase7_research_disposition.json |
| [drivescene_phase8_schema_tmp.py](../../../archive/workstation_source/loose_download_scripts/drivescene_phase8_schema_tmp.py) | Supports drivescene phase8 schema tmp. | File literals: phase67_scaling_split.json, phase7_frozen_split.json, trajectory.npz, velocity.npz, trajectory_index.csv, velocity_index.csv |
| [phase8G_prepare.py](../../../archive/workstation_source/loose_download_scripts/phase8G_prepare.py) | Prepares or caches inputs for phase8G prepare. | Symbols: sha, js, dump; File literals: phase8G_transfer_split.json, phase8G_transfer_selection.json, phase8G_frozen_protocol.json, phase67_scaling_split.json, phase67_scaling_confirmation_selection.json |
| [phase8H_finalize.py](../../../archive/workstation_source/loose_download_scripts/phase8H_finalize.py) | Coordinates or preserves phase8H finalize. | Symbols: sha; File literals: inventory.csv, case_selection.csv |
| [phase8_previews.py](../../../archive/workstation_source/loose_download_scripts/phase8_previews.py) | Supports phase8 previews. | File literals: 8H_actual_camera_preview.jpg, 8H_camera_overlay_preview.jpg |
| [phase8_prior_guide_audit.py](../../../archive/workstation_source/loose_download_scripts/phase8_prior_guide_audit.py) | Checks or diagnoses phase8 prior guide audit. | File literals: previous_guides_contact.jpg, prior_guides_manifest.json |
| [phase8_split_inspect.py](../../../archive/workstation_source/loose_download_scripts/phase8_split_inspect.py) | Prepares or caches inputs for phase8 split inspect. | Imports: json, pathlib |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
