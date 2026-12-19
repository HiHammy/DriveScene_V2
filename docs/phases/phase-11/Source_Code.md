# Phase 11 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Inventory provenance and reconcile controlled ablations and failure evidence across phases; replay sufficient-statistics and frozen experiments; audit downstream propagation, reference sensitivity and compute cost; synthesize defensible conclusions without new model promotion.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [21_p10cadence.tex](report_source/sections/21_p10cadence.tex) | Implements or defines 21 p10cadence. | See source |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [reproduce_phase11_ab08.py](../../../scripts/reproduce_phase11_ab08.py) | Portable replay of recorded AB08 fractions; no model inference or private data. | Imports: csv, math, pathlib |
| [29_reproduce.tex](report_source/sections/29_reproduce.tex) | Runs experiment/inference for 29 reproduce. | See source |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase11_swarm_benchmark.py](../../../src/v2/phase11_swarm_benchmark.py) | Stage-7 forecast-head CPU benchmark; not end-to-end, no training or GPU. | Symbols: sha, read, dump, write, batch; File literals: phase67_scaling_confirmation_selection.json, phase67_scaling_model_protocol.json, protocol.json, status.json, timings.csv, benchmark_summary.csv, forecast_latency.png, phase67_scal |
| [phase11_swarm_run_motion_replay.py](../../../src/v2/phase11_swarm_run_motion_replay.py) | Reproduce the sealed 58-scene Phase67 causal motion evaluator from retained actor inputs. Run unchanged original code in an isolated output root. One CPU thread, low priority. | Symbols: sha, read, rows, dump, status; File literals: motion_rows.csv, measurement_rows.csv, frame_timing.csv, comparison.csv, phase67_scaling_confirmation_selection.json, summary.json, source_manifest.csv, protocol.json, selftest.jso |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase11_A_evidence_audit.py](../../../src/v2/phase11_A_evidence_audit.py) | Phase11A: retrospective paired evidence verification, not new model tuning. CPU-only. Read immutable Phase3-8 results, do not access unfinished Phase9. | Symbols: root, rows, read, sha, dump; File literals: predictions.csv, status.json, paired_ablation_metrics.csv, paired_cluster_inputs.csv, failure_database.csv, numeric_parity_checks.csv, input_provenance.csv, failure_counts.csv, sum |
| [phase11_D_early_phase_audit.py](../../../src/v2/phase11_D_early_phase_audit.py) | Descriptive archival P1/P2 audit. No inference or model changes. | Symbols: read, dump, write, aggregate; File literals: phase1_lane_support_strata.csv, phase1_lane_flagged_images.csv, phase2_holdout_depth_bin_comparison.csv, phase2_aggregation_parity.csv, phase2_development_calibration_comparison.cs |
| [check_dark_masks.py](report_source/check_dark_masks.py) | Checks or diagnoses check dark masks. | File literals: figure_manifest.csv |
| [verify.py](../../V2/phase11_A_preliminary/portable_metric_reproduction/verify.py) | Portable Phase 11A numerical reproduction from sufficient statistics. Does not require CARLA, GPU, datasets, model weights or personal footage. Does not claim independent raw-label verification. | Symbols: rows; File literals: paired_ablation_metrics.csv, paired_cluster_inputs.csv, verification.json |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [build_phase11_report.py](report_source/build_phase11_report.py) | Generates, reviews or packages documentation/visual evidence for build phase11 report. | Symbols: sha, rows, csvout, jwrite, esc; File literals: manifest.csv, verification_receipt.json, quantitative_manifest.csv, figure_manifest.csv, atlas_verification.json, phase11_report_content.json |
| [compile_report.sh](report_source/compile_report.sh) | Generates, reviews or packages documentation/visual evidence for compile report. | See source |
| [99_evidence_appendix.tex](report_source/sections/99_evidence_appendix.tex) | Generates, reviews or packages documentation/visual evidence for 99 evidence appendix. | See source |
| [verify_phase11_pdf.py](report_source/verify_phase11_pdf.py) | Generates, reviews or packages documentation/visual evidence for verify phase11 pdf. | Symbols: sha; File literals: DriveScene_V2_Phase11_Technical_Report.pdf, pdf_figure_page_index.csv, figure_manifest.csv, pdf_verification_receipt.json, page_checks.csv |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase11_package.py](../../../src/v2/phase11_package.py) | Coordinates or preserves phase11 package. | File literals: paired_cluster_inputs.csv, numeric_parity_checks.csv, failure_counts.csv, manifest.json, paired_ablation_metrics.csv |
| [finalize_phase11_delivery.py](report_source/finalize_phase11_delivery.py) | Coordinates or preserves finalize phase11 delivery. | File literals: phase11_final_delivery_receipt.json, pdf_verification_receipt.json, pdf_figure_page_index.csv, atlas_verification.json, DriveScene_V2_Phase11_Technical_Report.pdf |
| [phase11_finalize_checkpoint.py](../../V2/phase11_final_synthesis_source/phase11_finalize_checkpoint.py) | Phase 11 final analysis checkpoint: cross-phase failure register, verification, local source archive. | Symbols: sha, rd, write, csvout, row; File literals: historical_failure_flags.csv, phase10_reference_frame_diagnostics.csv, tesla_forecast_per_clip_reconciled.csv, cadence_paired_clip_quality.csv, cross_phase_failure_evidence_registe |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase11_B_failure_triage.py](../../../src/v2/phase11_B_failure_triage.py) | Diverse, deterministic failure review shortlist. Not a new metric or causal proof. | File literals: triage_summary.json, failure_database.csv, failure_review_shortlist.csv |
| [phase11_C_visual_evidence.py](../../../src/v2/phase11_C_visual_evidence.py) | Exact-frame failure review graphics from retained data, no new model inference. | Symbols: read, sha, txt, frame; File literals: frames.csv, failure_review_shortlist.csv, trajectory_index.csv, trajectory.npz, summary.json, visual_provenance.csv |
| [phase11_E_phase9_integration.py](../../../src/v2/phase11_E_phase9_integration.py) | Phase 11: independent post-Phase9 numerical audit. Never consumes partial data. | Symbols: read, rows, sha, dump, status; File literals: protocol.json, status.json, geometry_all_and_supported.csv, guard_metric_parity.csv, stress_all_method_ade_checks.csv, numeric_parity_checks.csv, input_provenance.csv, summary.json |
| [phase11_propagation.py](../../../src/v2/phase11_propagation.py) | Descriptive cross-stage paired error decomposition; no model fit or inference. | Symbols: read, js, sha, dump, write; File literals: protocol.json, predictions.npz, trajectory_metrics.csv, frozen_predictions.npz, trajectory_window_errors.csv, trajectory_strata.csv, paired_log_bootstrap.csv, phase8_uncertainty_wi |
| [phase11_swarm_original_carla.py](../../../src/v2/phase11_swarm_original_carla.py) | Original CARLA holdout: fixed-cohort actor continuity and uncertainty tradeoff audit. Not a new evaluation, not a causal attribution, and never uses unfinished fresh data. | Symbols: read, rows, sha, dump, write; File literals: matched_actor_funnel.csv, actor_funnel_by_condition.csv, decision_tradeoff.csv, paired_scenario_contrasts.csv, input_provenance.csv, protocol.json, actor_support_funnel.png, risk_d |
| [generate_quantitative.py](report_source/atlas_source/new_quantitative/generate_quantitative.py) | Phase 11 expanded quantitative figures. No model inference or training. | Symbols: hashfile, human, short, wrap, titlefig; File literals: master_ablation_matrix.csv, cross_phase_failure_evidence_register.csv, cross_phase_failure_register_counts.csv, measurement_truth_per_log.csv, measurement_truth_log_bootstrap.csv, |
| [compact_review.py](report_source/compact_review.py) | Supports compact review. | Imports: PIL, pathlib |
| [fix_page_number.py](report_source/fix_page_number.py) | Supports fix page number. | Imports: pathlib |
| [main.tex](report_source/main.tex) | Supports main. | See source |
| [preamble.tex](report_source/preamble.tex) | Supports preamble. | See source |
| [reflow_tex.py](report_source/reflow_tex.py) | Supports reflow tex. | Imports: pathlib |
| [01_context.tex](report_source/sections/01_context.tex) | Supports 01 context. | See source |
| [02_roadmap.tex](report_source/sections/02_roadmap.tex) | Supports 02 roadmap. | See source |
| [03_executive.tex](report_source/sections/03_executive.tex) | Supports 03 executive. | See source |
| [04_method.tex](report_source/sections/04_method.tex) | Supports 04 method. | See source |
| [05_integrity.tex](report_source/sections/05_integrity.tex) | Supports 05 integrity. | See source |
| [06_matrix.tex](report_source/sections/06_matrix.tex) | Supports 06 matrix. | See source |
| [07_p1.tex](report_source/sections/07_p1.tex) | Supports 07 p1. | See source |
| [08_p2.tex](report_source/sections/08_p2.tex) | Supports 08 p2. | See source |
| [09_p3.tex](report_source/sections/09_p3.tex) | Supports 09 p3. | See source |
| [10_p4.tex](report_source/sections/10_p4.tex) | Supports 10 p4. | See source |
| [11_p5.tex](report_source/sections/11_p5.tex) | Supports 11 p5. | See source |
| [12_p6.tex](report_source/sections/12_p6.tex) | Supports 12 p6. | See source |
| [13_p7.tex](report_source/sections/13_p7.tex) | Supports 13 p7. | See source |
| [14_p8.tex](report_source/sections/14_p8.tex) | Supports 14 p8. | See source |
| [15_p9transfer.tex](report_source/sections/15_p9transfer.tex) | Supports 15 p9transfer. | See source |
| [16_p9guard.tex](report_source/sections/16_p9guard.tex) | Supports 16 p9guard. | See source |
| [17_p9correction.tex](report_source/sections/17_p9correction.tex) | Supports 17 p9correction. | See source |
| [18_p10truth.tex](report_source/sections/18_p10truth.tex) | Supports 18 p10truth. | See source |
| [19_p10metric.tex](report_source/sections/19_p10metric.tex) | Supports 19 p10metric. | See source |
| [20_p10coordinate.tex](report_source/sections/20_p10coordinate.tex) | Supports 20 p10coordinate. | See source |
| [22_history.tex](report_source/sections/22_history.tex) | Supports 22 history. | See source |
| [23_failures.tex](report_source/sections/23_failures.tex) | Supports 23 failures. | See source |
| [24_propagation.tex](report_source/sections/24_propagation.tex) | Supports 24 propagation. | See source |
| [25_p9cancel.tex](report_source/sections/25_p9cancel.tex) | Supports 25 p9cancel. | See source |
| [26_robustness.tex](report_source/sections/26_robustness.tex) | Supports 26 robustness. | See source |
| [27_architecture.tex](report_source/sections/27_architecture.tex) | Supports 27 architecture. | See source |
| [28_gaps.tex](report_source/sections/28_gaps.tex) | Supports 28 gaps. | See source |
| [phase11_final_synthesis_v4.py](../../V2/phase11_final_synthesis_source/phase11_final_synthesis_v4.py) | Phase 11 synthesis: frozen archive reconciliation, no new model training or tuning. | Symbols: dump, status, read, sha, csvout; File literals: historical_hash_rechecks.csv, 11A_integrity_summary.json, experiment_artifact_inventory.csv, master_ablation_matrix.csv, measurement_truth_per_log.csv, measurement_truth_leave_one_ |
| [phase11_editorial_evidence.py](../../V2/phase11_final_synthesis_source/phase11_editorial_evidence.py) | Add controlled phase10 history, decision register and locally saved individual figures. | Symbols: sha, read, out, js, add; File literals: phase10_historical_summary_index.csv, phase10_historical_matched_contrasts.csv, selected_controlled_ablation_register.csv, architecture_decision_register.csv, research_gap_register |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [collect_verified_media.py](../../../archive/workstation_source/DriveScene_Phase11_Atlas_Media_20261218/collect_verified_media.py) | Phase11 preserved individual media collection. Local only; no inference or image fabrication. | Symbols: sha, read, valid, clean, add; File literals: figure_manifest.csv, analysis_input_manifest.csv, manifest.csv, targeted_case_review_register.csv, review_manifest.csv, detector_unmatched_target.png, detector_unmatched_target.csv |
| [checkpoint_early.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/checkpoint_early.py) | Supports checkpoint early. | Imports: PIL, json, pathlib, shutil, subprocess |
| [checkpoint_phase11.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/checkpoint_phase11.py) | Supports checkpoint phase11. | Symbols: copy; File literals: summary.json, status.json, triage_summary.json, failure_review_shortlist.csv, input_provenance.csv, visual_provenance.csv, visual_file_integrity.json |
| [checkpoint_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/checkpoint_probe.py) | Checks or diagnoses checkpoint probe. | File literals: integrity.csv, audit.json, summary.json |
| [checkpoint_reproduction.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/checkpoint_reproduction.py) | Supports checkpoint reproduction. | Symbols: cp; File literals: protocol.json, verification.json, status.json, velocity_metrics.csv, trajectory_metrics.csv, paired_log_bootstrap.csv, guard_support_reporting_revision.json |
| [checkpoint_swarm.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/checkpoint_swarm.py) | Supports checkpoint swarm. | Symbols: read, rows, sha, cp; File literals: checkpoint_status.json, summary.json, status.json, local_manifest.json, protocol.json, actor_funnel_by_condition.csv, paired_scenario_contrasts.csv, decision_tradeoff.csv, actor_su |
| [phase11_archive_checkpoint.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_archive_checkpoint.py) | Coordinates or preserves phase11 archive checkpoint. | Symbols: sha; File literals: phase11_checkpoint_receipt.json, key_synthesis_findings.json, analysis_summary.json, 11A_integrity_summary.json, experiment_artifact_inventory.csv, master_ablation_matrix.csv, anal |
| [phase11_final_synthesis.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_final_synthesis.py) | Phase 11 synthesis: frozen archive reconciliation, no new model training or tuning. | Symbols: dump, status, read, sha, csvout; File literals: historical_hash_rechecks.csv, 11A_integrity_summary.json, experiment_artifact_inventory.csv, master_ablation_matrix.csv, measurement_truth_per_log.csv, measurement_truth_leave_one_ |
| [phase11_final_synthesis_v2.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_final_synthesis_v2.py) | Phase 11 synthesis: frozen archive reconciliation, no new model training or tuning. | Symbols: dump, status, read, sha, csvout; File literals: historical_hash_rechecks.csv, 11A_integrity_summary.json, experiment_artifact_inventory.csv, master_ablation_matrix.csv, measurement_truth_per_log.csv, measurement_truth_leave_one_ |
| [phase11_final_synthesis_v3.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_final_synthesis_v3.py) | Phase 11 synthesis: frozen archive reconciliation, no new model training or tuning. | Symbols: dump, status, read, sha, csvout; File literals: historical_hash_rechecks.csv, 11A_integrity_summary.json, experiment_artifact_inventory.csv, master_ablation_matrix.csv, measurement_truth_per_log.csv, measurement_truth_leave_one_ |
| [phase11_p12_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_p12_probe.py) | Checks or diagnoses phase11 p12 probe. | File literals: summary.json |
| [phase11_p12_probe2.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_p12_probe2.py) | Supports phase11 p12 probe2. | File literals: summary.csv, per_image_lane_iou.csv |
| [phase11_swarm_p9_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_swarm_p9_probe.py) | Checks or diagnoses phase11 swarm p9 probe. | Imports: pathlib |
| [phase11_swarm_p9_probe2.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_swarm_p9_probe2.py) | Supports phase11 swarm p9 probe2. | File literals: summary.json |
| [phase11_visual_probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_visual_probe.py) | Checks or diagnoses phase11 visual probe. | Imports: csv, pathlib |
| [phase11_visual_probe2.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase11_visual_probe2.py) | Supports phase11 visual probe2. | Imports: csv, numpy, pathlib |
| [record_closeout_checklist.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/record_closeout_checklist.py) | Coordinates or preserves record closeout checklist. | Imports: pathlib, subprocess |
| [record_text_first_requirement.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/record_text_first_requirement.py) | Supports record text first requirement. | Imports: pathlib, subprocess |
| [failure_review.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/failure_review.py) | Targeted, read-only review of the frozen Phase11 shortlist; no model inference. | Symbols: root, sha, reg, rows, read; File literals: phase3_grid_causal_diagnostic.csv, phase3_same_frame_variant_counts.csv, phase4_duplicate_identity_cases.csv, phase4_scene_switch_reconciliation.csv, phase5_annotation_absent_event |
| [patch_local_review.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/patch_local_review.py) | Coordinates or preserves patch local review. | Imports: pathlib |
| [probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/probe.py) | Checks or diagnoses probe. | File literals: failure_review_shortlist.csv |
| [probe2.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/probe2.py) | Supports probe2. | File literals: conditioned_propagated_ellipse_geometry.npz, feature_schema.json, failure_review_shortlist.csv, conditioned_propagated_ellipse_rows.csv, predictions.csv |
| [probe3.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/probe3.py) | Supports probe3. | Imports: pathlib |
| [render_verify.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_failure_review/render_verify.py) | Create summary figures and independently check output completeness. | Symbols: rows, sha; File literals: case_assessments.csv, phase3_grid_causal_diagnostic.csv, phase6_velocity_outlier_cases.csv, phase8_region_miss_cases.csv, targeted_failure_diagnostics.png, phase7_oracle_anchor_cas |
| [patch_schema.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_propagation/patch_schema.py) | Coordinates or preserves patch schema. | Imports: pathlib |
| [probe.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_propagation/probe.py) | Checks or diagnoses probe. | Imports: numpy, pathlib |
| [probe8.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_propagation/probe8.py) | Supports probe8. | File literals: summary.json |
| [probe8_transfer.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_propagation/probe8_transfer.py) | Runs experiment/inference for probe8 transfer. | File literals: trajectory_index.csv, conditioned_propagated_ellipse_rows.csv, input_hashes.json, summary.json, frozen_predictions.npz, trajectory.npz |
| [probe_link.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_propagation/probe_link.py) | Checks or diagnoses probe link. | File literals: source_manifest.csv, measurement_rows.csv, summary.json |
| [test.tex](../../../archive/workstation_source/DriveScene_Phase11_Final_Report_20261218/compiler_test/test.tex) | Evaluates or compares test. | See source |
| [inspect_cohorts.py](../../../archive/workstation_source/DriveScene_Phase11_Quantitative_QA_20261218/inspect_cohorts.py) | Checks or diagnoses inspect cohorts. | File literals: master_ablation_matrix.csv, historical_hash_rechecks.csv, targeted_case_review_register.csv |
| [inspect_sources.py](../../../archive/workstation_source/DriveScene_Phase11_Quantitative_QA_20261218/inspect_sources.py) | Checks or diagnoses inspect sources. | File literals: measurement_truth_per_log.csv, measurement_truth_log_bootstrap.csv, metric_forecast_leave_one_log_out.csv, targeted_case_review_register.csv, phase10_reference_frame_diagnostics.cs |
| [qa_sheets.py](../../../archive/workstation_source/DriveScene_Phase11_Quantitative_QA_20261218/qa_sheets.py) | Checks or diagnoses qa sheets. | Imports: PIL, pathlib |
| [phase11_probe.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe.py) | Checks or diagnoses phase11 probe. | Imports: pathlib |
| [phase11_probe2.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe2.py) | Supports phase11 probe2. | Imports: pathlib |
| [phase11_probe3.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe3.py) | Supports phase11 probe3. | Imports: csv, json, pathlib |
| [phase11_probe4.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe4.py) | Supports phase11 probe4. | Imports: csv, json, numpy, pathlib |
| [phase11_probe5.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe5.py) | Supports phase11 probe5. | Imports: csv, json, pathlib |
| [phase11_probe6.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase11_probe6.py) | Supports phase11 probe6. | File literals: _index.csv |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
