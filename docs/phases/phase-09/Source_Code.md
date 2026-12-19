# Phase 9 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Capture controlled CARLA scenarios with separate references, inspect depth/projection conventions, run frozen perception and downstream components, stress behavior across scenarios, repair infrastructure and measure guarded occupancy/trajectory uncertainty.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_X_visibility_guard.py](../../../src/v2/phase9_X_visibility_guard.py) | Deliberately designed conservative visibility guard; independent diagnostic. Hypothesis: false FREE on actor surfaces can be reduced by local occupied clearance and camera-ray shadow veto. Never infer OCCUPIED from a veto; withdraw FREE to UNKNOWN. Preregiste… | Symbols: preregister, status, get_guards, summarize, gate; File literals: design.json, status.json, development_summary.json, frozen.json, selection.json, fresh_per_frame.csv, summary.json, guard_tradeoff.png, protocol.json, _per_frame.csv, progress.json |
| [phase9_X_visibility_guard_json_recovery.py](../../../src/v2/phase9_X_visibility_guard_json_recovery.py) | Execution-only recovery for frozen Phase 9X visibility guard. Original source, design, selection, thresholds and frozen evidence are unchanged. The only change in execution is making the standard-library json module available in the guard's module namespace.… | File literals: status.json, visibility_guard_failure.json, phase11_blocked.json, design.json, selection.json, frozen.json, fresh_plan.json, manifest.json, fresh_per_frame.csv, summary.json |
| [phase9_carla_geometry.py](../../../src/v2/phase9_carla_geometry.py) | CARLA-to-DriveScene calibrated coordinate adapter (no actor truth in inference). | Symbols: as_transform, calibration_matrix, ds_world_from_ego, ds_world_from_optical, ds_ego_from_optical |

## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_X_adapt.py](../../../src/v2/phase9_X_adapt.py) | Phase 9X development-only supervised metric adaptation + RGB-only fresh prediction. | Symbols: sha, ratio, save_csv, features, model; File literals: depth_xy.pt, semantic_geometry.pt, validation_per_frame.csv, training_history.csv, summary.json, protocol.json, progress.json, fresh_plan.json, complete.json |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_B_capture.py](../../../src/v2/phase9_B_capture.py) | Prepares or caches inputs for phase9 B capture. | See source |
| [phase9_B_capture_worker.py](../../../src/v2/phase9_B_capture_worker.py) | Prepares or caches inputs for phase9 B capture worker. | Symbols: smooth, role_pose; File literals: reference_gate.json |
| [phase9_B_capture_worker_rev2.py](../../../src/v2/phase9_B_capture_worker_rev2.py) | Prepares or caches inputs for phase9 B capture worker rev2. | See source |
| [phase9_B_map_survey.py](../../../src/v2/phase9_B_map_survey.py) | Prepares or caches inputs for phase9 B map survey. | Symbols: ready; File literals: phase9_B_map_survey.json |
| [phase9_B_multilane_survey.py](../../../src/v2/phase9_B_multilane_survey.py) | Prepares or caches inputs for phase9 B multilane survey. | See source |
| [phase9_X_capture.py](../../../src/v2/phase9_X_capture.py) | New paired CARLA confirmation cohort; never modifies 9B. | Symbols: dump, sha, read, port_closed, size; File literals: fresh_plan.json, holdout_plan_rev2.json, protocol.json, reference_gate.json, infrastructure_sync_recovery.json, development_plan_rev2.json, weather_pair_gate.json, capture_engine_r |
| [phase9_X_capture_support_worker.py](../../../src/v2/phase9_X_capture_support_worker.py) | Prepares or caches inputs for phase9 X capture support worker. | Symbols: smooth, role_pose; File literals: reference_gate.json |
| [phase9_X_capture_sync_support_base.py](../../../src/v2/phase9_X_capture_sync_support_base.py) | Phase 9B pilot: controlled CARLA kinematic actor scripts, exact recorded poses, 10 Hz camera stream and 2 Hz lossless RGB/depth keyframes. No DriveScene inference. Actual collision physics is NOT validated; footprint intersections are geometric reference. | Symbols: sha, dump, write, mat, loc; File literals: sensor_frames.csv, reference_sensor_index.csv, actor_states.csv, events.csv, calibration.json, scenario.json, summary.json, pilot_plan.json, progress.json, failure.json |
| [phase9_X_capture_sync_support_worker.py](../../../src/v2/phase9_X_capture_sync_support_worker.py) | Prepares or caches inputs for phase9 X capture sync support worker. | Symbols: smooth, role_pose; File literals: reference_gate.json |
| [build_guide.py](report_source/build_guide.py) | Prepares or caches inputs for build guide. | Symbols: sha, wrap, put, text_height, drawbody; File literals: DriveScene_V2_Phase9_Technical_Study_Guide.pdf, phase9_equations_vector.pdf, guide_summary.json, guide_pages.json, pdf_inclusion_checklist.csv, phase9_manifest.json, figure_manifes |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_B_pilot.py](../../../src/v2/phase9_B_pilot.py) | Phase 9B pilot: controlled CARLA kinematic actor scripts, exact recorded poses, 10 Hz camera stream and 2 Hz lossless RGB/depth keyframes. No DriveScene inference. Actual collision physics is NOT validated; footprint intersections are geometric reference. | Symbols: sha, dump, write, mat, loc; File literals: sensor_frames.csv, reference_sensor_index.csv, actor_states.csv, events.csv, calibration.json, scenario.json, summary.json, pilot_plan.json, progress.json, failure.json |
| [phase9_B_pilot_retry.py](../../../src/v2/phase9_B_pilot_retry.py) | Runs experiment/inference for phase9 B pilot retry. | See source |
| [phase9_B_pilot_retry2.py](../../../src/v2/phase9_B_pilot_retry2.py) | Runs experiment/inference for phase9 B pilot retry2. | See source |
| [phase9_C_predict.py](../../../src/v2/phase9_C_predict.py) | Phase 9C RGB-only replay. No reference reads. Development first. | Symbols: sha, rows, dump, calibration; CLI: split, --smoke; File literals: progress.json, holdout_plan_rev2.json, sensor_frames.csv, calibration.json |
| [phase9_D_transfer.py](../../../src/v2/phase9_D_transfer.py) | Runs experiment/inference for phase9 D transfer. | See source |
| [phase9_EFG_transfer.py](../../../src/v2/phase9_EFG_transfer.py) | Runs experiment/inference for phase9 EFG transfer. | See source |
| [phase9_X_stress.py](../../../src/v2/phase9_X_stress.py) | Additional frozen measurement robustness experiment after 9X. No new training, no fresh reference used to design corruptions or select methods. | Symbols: stable, prepare, status, make_inputs, analyze; File literals: protocol.json, status.json, stress_counts.json, matched_error_propagation.csv, stress_propagation.png, summary.json, fresh_plan.json |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_C_score.py](../../../src/v2/phase9_C_score.py) | Phase 9C evaluator. Reference-only depth/cuboids; cannot enter predictor. | Symbols: raster, decode, ray_box, box, iou; CLI: split, --smoke; File literals: per_frame.csv, per_actor.csv, depth_ranges.csv, summary.json, actor_states.csv, holdout_plan_rev2.json, progress.json, reference_sensor_index.csv, sensor_frames.csv, calibration.js |
| [phase9_X_score.py](../../../src/v2/phase9_X_score.py) | Phase 9C evaluator. Reference-only depth/cuboids; cannot enter predictor. | Symbols: raster, decode, ray_box, box, iou; CLI: split, --smoke; File literals: per_frame.csv, per_actor.csv, depth_ranges.csv, summary.json, actor_states.csv, progress.json, fresh_plan.json, protocol.json, reference_sensor_index.csv, sensor_frames.csv, calibr |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_A_dual_audit.py](../../../src/v2/phase9_A_dual_audit.py) | 9A paired live RGB + simulator-depth reference audit; development smoke only. | Symbols: mat, ready; File literals: paired_calibration.npz, summary.json, paired_sync.csv |
| [phase9_A_live_audit.py](../../../src/v2/phase9_A_live_audit.py) | Phase 9A live CARLA camera, timing and coordinate integration audit. Static development smoke scene, never included in 9B/9G evaluation. Requires a ready, owned CARLA 0.9.16 local server. | Symbols: mat, loc, rounded; File literals: calibration_and_reference.npz, summary.json, synchronization_and_projection.csv |
| [phase9_A_offline_transform_audit.py](../../../src/v2/phase9_A_offline_transform_audit.py) | Offline SDK transform and pinhole projection validation. No CARLA server required. | Symbols: tf, sdk_transform; File literals: phase9_A_offline_transform_audit.csv, phase9_A_offline_transform_summary.json |
| [phase9_A_rgb_audit.py](../../../src/v2/phase9_A_rgb_audit.py) | 9A native server and single-camera synchronous capture validation. Uses fresh SDK connection only after raw version RPC confirms readiness. Creates only short development smoke material, not scientific evaluation dataset. | Symbols: mat, raw_version; File literals: calibration.npz, summary.json, rgb_sync.csv |
| [phase9_B_development_audit.py](../../../src/v2/phase9_B_development_audit.py) | Checks or diagnoses phase9 B development audit. | Symbols: rd, rows, sha, group; File literals: protocol_rev2.json, development_plan_rev2.json, holdout_plan_rev2.json, summary.json, reference_gate.json, development_audit_rev2.json, development_summary_rev2.json, weather_pair_ |
| [phase9_B_storage_audit.py](../../../src/v2/phase9_B_storage_audit.py) | Checks or diagnoses phase9 B storage audit. | File literals: storage_audit.json, summary.json |
| [phase9_CB_diagnose.py](../../../src/v2/phase9_CB_diagnose.py) | 9C-B development-only geometry attribution. No consumed holdout access. Cached 2Hz predictions; matched sampling lattice. Oracle variants are diagnostic only. | Symbols: read, rows, dump, raster, source; File literals: fit.json, summary.json, progress.json, per_frame.csv |
| [phase9_C_depth_check.py](../../../src/v2/phase9_C_depth_check.py) | Development-only CARLA encoded depth convention check; no learned predictions. | File literals: development_depth_convention.json |
| [phase9_C_qa.py](../../../src/v2/phase9_C_qa.py) | Independent integrity QA for 9C measured outputs, not performance acceptance. | CLI: split, --smoke; File literals: per_frame.csv, qa.json, summary.json, depth_ranges.csv, sha256_manifest.csv |
| [phase9_remaining_smoke.py](../../../src/v2/phase9_remaining_smoke.py) | Isolated single-development-episode smoke for staged 9D scorer and 9E/F adapter. | File literals: progress.json, manifest.json |
| [phase9_qa_montage.py](../../../src/v2/phase9_review/phase9_qa_montage.py) | Compact visual inspection sheet, not a report plate. | File literals: uncertainty_coverage_correction.png, 9H_weather_raw_tracking.png, qa_downstream_montage.png |
| [phase9_uncertainty_all_cohorts_audit.py](../../../src/v2/phase9_review/phase9_uncertainty_all_cohorts_audit.py) | Checks or diagnoses phase9 uncertainty all cohorts audit. | Symbols: rows, key, write; File literals: uncertainty_coverage_all_cohorts_per_window.csv, uncertainty_coverage_all_cohorts_summary.csv, uncertainty_coverage_correction.png, future_geometry.csv, coverage_risk.csv |
| [phase9_uncertainty_membership_audit.py](../../../src/v2/phase9_review/phase9_uncertainty_membership_audit.py) | Checks or diagnoses phase9 uncertainty membership audit. | Symbols: rows, key; File literals: future_geometry.csv, uncertainty_membership_audit.csv, coverage_risk.csv |
| [phase9_review_qa.py](../../../src/v2/phase9_review_qa.py) | Read-only numerical reconciliation and bounded research disposition. No thresholds modified, no new fitting; comparison gates are diagnostic transfer checks. | Symbols: review; File literals: numerical_qa.json, coverage_risk.csv, future_geometry.csv, summary.json, manifest.json |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_equations_vector.tex](report_source/pdf_qa/phase9_equations_vector.tex) | E01 Cell-level false-free fraction for this frame E02 Temporal sampling and counts per 20-second episode | See source |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [finalize_phase9_A.py](../../../src/v2/finalize_phase9_A.py) | Coordinates or preserves finalize phase9 A. | Symbols: sha, js, visual, make_video; File literals: phase9_A_offline_transform_audit.csv, phase9_A_offline_transform_summary.json, carla_install_manifest.json, carla_install_smoke_report_attempt1.json, carla_install_smoke_report_att |
| [phase9_B_dev_controller.py](../../../src/v2/phase9_B_dev_controller.py) | Coordinates or preserves phase9 B dev controller. | Symbols: dump, total_bytes, port_closed, weather_pair_check; File literals: actor_states.csv, weather_pair_gate.json, development_summary.json, development_plan.json, protocol.json, development_progress.json, development_failure.json, reference_gate.json |
| [phase9_B_dev_controller_rev2.py](../../../src/v2/phase9_B_dev_controller_rev2.py) | Coordinates or preserves phase9 B dev controller rev2. | See source |
| [phase9_B_holdout_controller_rev2.py](../../../src/v2/phase9_B_holdout_controller_rev2.py) | Coordinates or preserves phase9 B holdout controller rev2. | See source |
| [phase9_B_merge_control_retry.py](../../../src/v2/phase9_B_merge_control_retry.py) | Coordinates or preserves phase9 B merge control retry. | See source |
| [phase9_B_merge_pilot.py](../../../src/v2/phase9_B_merge_pilot.py) | Coordinates or preserves phase9 B merge pilot. | Symbols: merge_pose; File literals: plan.json, summary.json, failure.json, phase9_B_multilane_survey.json, progress.json |
| [phase9_X_supervisor.py](../../../src/v2/phase9_X_supervisor.py) | Queue 9X behind the existing 9Dâ€“H supervisor; persistent independent local job. | Symbols: read, dump, sha, status, archive; File literals: summary.json, status.json, source_lock.json, events.jsonl, manifest.csv |
| [phase9_remaining_supervisor.py](../../../src/v2/phase9_remaining_supervisor.py) | Persistent, bounded 9D–9H supervisor. No API/ChatGPT dependency. Local process can finish fixed authorized numerical stages after chat interruption. | Symbols: dump, read, sha, status, artifact; File literals: status.json, summary.json, fit.json, events.jsonl, _manifest.csv, 9CB_summary.json, 9CB_fit.json, 9CB_attempt2_summary.json |
| [phase9_final_archive_audit.py](../../../src/v2/phase9_review/phase9_final_archive_audit.py) | Final read-only 9X archive SHA-256 reconciliation. Run with native Windows Python 3.11. Preserves the historical manifest. Records complete current snapshot and differences separately. | Symbols: hash_file; File literals: phase9_9X_final_snapshot.csv, phase9_9X_final_snapshot_summary.json |
| [phase9_final_closeout_update.py](../../../src/v2/phase9_review/phase9_final_closeout_update.py) | Apply final technical disposition to repo AFTER archive audit pass. Does not modify frozen evidence. | File literals: phase9_9X_final_snapshot_summary.json, review_manifest.csv |
| [closeout_review.py](../../V2/phase9_C_evidence/closeout_review.py) | Read-only post-run evidence review; no model scoring or protocol changes. | Symbols: sha, read; File literals: sha256_manifest.csv, qa.json, phase9_C_frozen_protocol.json, holdout_closeout_review.json, holdout_run_status.json |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase9_B_generate_plan.py](../../../src/v2/phase9_B_generate_plan.py) | Supports phase9 B generate plan. | See source |
| [phase9_B_occlusion_revision.py](../../../src/v2/phase9_B_occlusion_revision.py) | Supports phase9 B occlusion revision. | Symbols: read, dump; File literals: development_progress.json, development_failure.json, protocol.json, protocol_rev2.json, _plan.json, _plan_rev2.json, reference_gate.json, phase9_B_multilane_survey.json |
| [phase9_B_review.py](../../../src/v2/phase9_B_review.py) | Supports phase9 B review. | See source |
| [phase9_CB_attempt2.py](../../../src/v2/phase9_CB_attempt2.py) | Second 9C-B attempt: causal flat-ground and detection bottom-contact cues. Development only, no claim of true traversability or deployable safety. | File literals: summary.json, per_frame.csv |
| [phase9_C_frozen_runner.py](../../../src/v2/phase9_C_frozen_runner.py) | Freeze 9C after development QA; launch one immutable holdout replay and evaluator. | Symbols: git, now, version, gates, freeze; CLI: action; File literals: holdout_run_status.json, phase9_C_frozen_protocol.json, development_plan_rev2.json, holdout_plan_rev2.json, holdout_audit_rev2.json, READY_FOR_9C.json, qa.json, sha256_manifest.csv |
| [phase9_H_review.py](../../../src/v2/phase9_H_review.py) | Supports phase9 H review. | See source |
| [phase9_X_analysis.py](../../../src/v2/phase9_X_analysis.py) | Paired scenario-group bootstrap and propagation study, no adaptation or selection. | Symbols: audit, metric_rows; File literals: fresh_plan.json, protocol.json, integrity.csv, audit.json, paired_geometry.csv, paired_deltas.csv, summary.json, reference_gate.json, _paired.png, weather_pair_gate.json |
| [phase9_X_downstream.py](../../../src/v2/phase9_X_downstream.py) | Fresh cohort transfer of the frozen tracking, motion and uncertainty stack. | Imports: phase9_D_transfer, phase9_EFG_transfer, phase9_X_adapt, sys |
| [phase9_X_export_all_raw_clips.py](../../../src/v2/phase9_X_export_all_raw_clips.py) | Export all 80 frozen 9X camera episodes from the original capture ledger. Visualization only: no model inference or recollection, no edits to raw inputs. | Symbols: read, sha, dump, verify; File literals: fresh_plan.json, status.json, manifest.json, summary.json, .partial.mp4 |
| [phase9_case_contact_sheets.py](../../../src/v2/phase9_review/phase9_case_contact_sheets.py) | Supports phase9 case contact sheets. | File literals: case_inventory.csv, _case_contact_sheet.png |
| [phase9_case_review.py](../../../src/v2/phase9_review/phase9_case_review.py) | Supports phase9 case review. | Symbols: read_csv, read_json, key, idx, num; File literals: case_inventory.csv |
| [phase9_downstream_visual_review.py](../../../src/v2/phase9_review/phase9_downstream_visual_review.py) | Supports phase9 downstream visual review. | Symbols: read, js, key, save, epdir; File literals: tracking_id_switch.png, tracking_id_switch_frames.csv, detector_unmatched_target.png, detector_unmatched_target.csv, trajectory_error_cancellation.png, trajectory_error_cancellatio |
| [phase9_repo_log_update.py](../../../src/v2/phase9_review/phase9_repo_log_update.py) | Apply this milestone to the current repository; only modifies the three named docs and copies review evidence. | File literals: uncertainty_coverage_all_cohorts_summary.csv, review_source_manifest.csv, review_manifest.csv |
| [phase9_review_integrity.py](../../../src/v2/phase9_review/phase9_review_integrity.py) | Repeatable integrity audit; report per-path outcome, never rewrite historical input manifests. | Symbols: digest, rows; File literals: review_integrity_ledger.csv |
| [phase9_review_inventory.py](../../../src/v2/phase9_review/phase9_review_inventory.py) | Verify decode of all report PNGs and hash the finalized review folder. | Symbols: digest; File literals: review_manifest.csv |
| [phase9_review_source_inventory.py](../../../src/v2/phase9_review/phase9_review_source_inventory.py) | Hash principal direct review inputs; historical manifests remain unchanged. This is a new scoped provenance manifest, not a full hash of the raw dataset. | Symbols: rows; File literals: detector_unmatched_target.csv, tracking_id_switch_frames.csv, trajectory_error_cancellation_metrics.csv, risk_representative_cases.csv, per_frame.csv, per_actor.csv, coverage_risk. |
| [phase9_visual_review.py](../../../src/v2/phase9_review/phase9_visual_review.py) | Supports phase9 visual review. | Symbols: frame, strip, write; File literals: _all_pairs.png, _raw_tracking.png |
| [guide_content.py](report_source/guide_content.py) | Supports guide content. | Symbols: section, f, e, t, p; File literals: guide_pages.json, phase9_manifest.json, figure_manifest.json |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [phase9_documentation_inventory.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/phase9_documentation_inventory.py) | Supports phase9 documentation inventory. | Imports: collections, csv, json, pathlib, subprocess |
| [record_phase9_live_worklog.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/record_phase9_live_worklog.py) | Supports record phase9 live worklog. | Symbols: read, sha, pct |
| [carla_client_probe.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9A/carla_client_probe.py) | Checks or diagnoses carla client probe. | Imports: carla, sys, time |
| [carla_rpc_probe_valid.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9A/carla_rpc_probe_valid.py) | Checks or diagnoses carla rpc probe valid. | See source |
| [phase9_X_capture.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X/collection/infrastructure_sync_recovery_original/phase9_X_capture.py) | New paired CARLA confirmation cohort; never modifies 9B. | Symbols: dump, sha, read, port_closed, size; File literals: fresh_plan.json, holdout_plan_rev2.json, protocol.json, reference_gate.json, development_plan_rev2.json, weather_pair_gate.json, summary.json, semantic_support_revision.json, progr |
| [phase9_X_analysis.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X/collection/semantic_support_revision_original/phase9_X_analysis.py) | Paired scenario-group bootstrap and propagation study, no adaptation or selection. | Symbols: audit, metric_rows; File literals: fresh_plan.json, protocol.json, integrity.csv, audit.json, paired_geometry.csv, paired_deltas.csv, summary.json, reference_gate.json, _paired.png, weather_pair_gate.json |
| [phase9_X_capture.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X/collection/semantic_support_revision_original/phase9_X_capture.py) | Prepares or caches inputs for phase9 X capture. | See source |
| [phase9_X_visibility_guard.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X/collection/semantic_support_revision_original/phase9_X_visibility_guard.py) | Deliberately designed conservative visibility guard; independent diagnostic. Hypothesis: false FREE on actor surfaces can be reduced by local occupied clearance and camera-ray shadow veto. Never infer OCCUPIED from a veto; withdraw FREE to UNKNOWN. Preregiste… | Symbols: preregister, status, get_guards, summarize, gate; File literals: design.json, status.json, development_summary.json, frozen.json, selection.json, fresh_per_frame.csv, summary.json, guard_tradeoff.png, protocol.json, _per_frame.csv, progress.json |
| [9X_probe.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X_probe.py) | Checks or diagnoses 9X probe. | Imports: importlib, sys |
| [9X_visibility_smoke.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/9X_visibility_smoke.py) | Checks or diagnoses 9X visibility smoke. | Imports: export_phase3_candidate_interface, phase9_X_visibility_guard, sys |
| [patch_phase9_supervisor_restart.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/patch_phase9_supervisor_restart.py) | Update supervisor source for explicit restart recovery, preserving live process. | Imports: pathlib |
| [phase9_X_adapt.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_adapt.py) | Phase 9X development-only supervised metric adaptation + RGB-only fresh prediction. | Symbols: sha, ratio, save_csv, features, model; File literals: depth_xy.pt, semantic_geometry.pt, validation_per_frame.csv, training_history.csv, summary.json, protocol.json, progress.json, fresh_plan.json, complete.json |
| [phase9_X_capture_repair_install.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_capture_repair_install.py) | Coordinates or preserves phase9 X capture repair install. | Symbols: sha; File literals: infrastructure_repair.json, fresh_plan.json |
| [phase9_X_guard_provenance_revision.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_guard_provenance_revision.py) | Supports phase9 X guard provenance revision. | Symbols: sha, read; File literals: guard_support_reporting_revision.json, design.json, frozen.json, fresh_per_frame.csv, semantic_support_revision.json |
| [phase9_X_install.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_install.py) | Coordinates or preserves phase9 X install. | Imports: ast, pathlib, phase9_C_predict, phase9_X_adapt, py_compile, shutil, sys |
| [phase9_X_interop.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_interop.py) | Supports phase9 X interop. | Imports: subprocess |
| [phase9_X_semantic_repair.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_semantic_repair.py) | Supports phase9 X semantic repair. | Symbols: read, sha, dump; File literals: fresh_plan.json, summary.json, reference_gate.json, semantic_support_revision.json, protocol.json |
| [phase9_X_sync_recovery_install.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_X_sync_recovery_install.py) | Pre-inference infrastructure-only recovery after repeated pre-first-tick CARLA RPC failure. | Symbols: sha, read, dump, infra; File literals: fresh_plan.json, infrastructure_sync_recovery.json, progress.json, protocol.json |
| [phase9_local_watchdog.py](../../../archive/workstation_source/DriveScene_Phase9_Evidence/phase9_local_watchdog.py) | Low overhead watchdog: read-only observations; never restarts or edits model runs. | Symbols: utc, read, dump, age, alive; File literals: status.json, summary.json, events.jsonl |
| [carla_rpc_probe.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/carla_rpc_probe.py) | Checks or diagnoses carla rpc probe. | Imports: socket, time |
| [download_install_carla.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/download_install_carla.py) | Coordinates or preserves download install carla. | Symbols: download, status; File literals: range_plan.json, carla_install_manifest.json |
| [phase9_B_chat_contact_sheet.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/phase9_B_chat_contact_sheet.py) | Supports phase9 B chat contact sheet. | File literals: phase9_B_actual_CARLA_pilot_contact_sheet.jpg |
| [phase9_B_holdout_audit.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/phase9_B_holdout_audit.py) | Checks or diagnoses phase9 B holdout audit. | See source |
| [phase9_B_night_watchdog.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/phase9_B_night_watchdog.py) | Coordinates or preserves phase9 B night watchdog. | Symbols: now, read, atomic, log, matching_process; File literals: holdout_failure_rev2.json, night_watchdog_status_rev2.json, protocol_rev2.json, holdout_plan_rev2.json, reference_gate.json, holdout_progress_rev2.json, night_watchdog_rev2.jsonl, |
| [phase9_X_plan_qa.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/phase9_X_plan_qa.py) | Checks or diagnoses phase9 X plan qa. | Imports: pathlib, phase9_X_capture, sys |
| [smoke_test_carla.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/smoke_test_carla.py) | Evaluates or compares smoke test carla. | File literals: carla_install_manifest.json, carla_install_smoke_report.json, carla_install_smoke_rgb.png |
| [smoke_test_carla_bundled.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/smoke_test_carla_bundled.py) | Evaluates or compares smoke test carla bundled. | See source |
| [smoke_test_carla_retry.py](../../../archive/workstation_source/DriveScene_Phase9_Preparation/smoke_test_carla_retry.py) | Evaluates or compares smoke test carla retry. | See source |
| [.inspect_prior_guides.py](../../../archive/workstation_source/DriveScene_Phase9_Review_Graphics/.inspect_prior_guides.py) | Supports .inspect prior guides. | File literals: _Technical_Study_Guide.pdf |
| [phase9_chart_helpers.py](../../../archive/workstation_source/DriveScene_Phase9_Review_Graphics/plot_sources/phase9_chart_helpers.py) | Supports phase9 chart helpers. | Symbols: fig, save, tx, box, arr |
| [phase9_readiness_audit.py](../../../archive/workstation_source/loose_download_scripts/phase9_readiness_audit.py) | Checks or diagnoses phase9 readiness audit. | Imports: fitz, importlib, os, pathlib, shutil, sys |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
