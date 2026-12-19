# Phase 3 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Build a sparse occupancy reference and metric grid; test depth-only, semantic-gated and actor-surface evidence; measure false-free and occupied-cell behavior, stress geometry/reference sensitivity, then review final independent cases.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase3_occupancy_grid.py](../../../src/v2/phase3_occupancy_grid.py) | Shared ego-centric occupancy-grid geometry for DriveScene V2 Phase 3. | Symbols: OccupancyState, OccupancyGridSpec |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [build_phase3_sparse_occupancy_reference.py](../../../src/v2/build_phase3_sparse_occupancy_reference.py) | Build a conservative nuScenes Phase 3 occupancy/free-space reference. | Symbols: load_config, make_grid_spec, rotate_translate, inverse_rotate_translate, global_to_ego; File literals: phase3_occupancy.json, per_frame_reference_summary.csv, reference_summary.json, reference_review.png |
| [prepare_phase3_trainval_keyframes.py](../../../src/v2/prepare_phase3_trainval_keyframes.py) | Install official nuScenes keyframe archives and verify split coverage. | Symbols: read_json; File literals: scene.json, sample.json, sample_data.json, sensor.json, calibrated_sensor.json, dataset_verification.json, frozen_independent_validation_scenes.json |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [run_phase3_after_verification.py](../../../src/v2/run_phase3_after_verification.py) | Start approved independent evaluation only after verified extraction. | Symbols: status; File literals: handoff_status.json, dataset_verification.json, frozen_independent_validation_scenes.json, summary.json |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [evaluate_phase3_actor_occupied_measurements.py](../../../src/v2/evaluate_phase3_actor_occupied_measurements.py) | Phase 3 Gate 3A: actor-associated OCCUPIED measurement baseline. | Symbols: project_camera_box_to_2d, robust_object_depth, camera_measurement_to_ego, global_to_ego, actor_polygon_ego; File literals: per_actor_measurements.csv, per_frame_occupied_measurements.csv, actor_occupied_measurement_summary.json |
| [evaluate_phase3_actor_surface_evidence.py](../../../src/v2/evaluate_phase3_actor_surface_evidence.py) | Phase 3 multi-pixel actor surface evidence ablation (development only). Compare frozen point baseline to backprojected inner-box non-road elevated pixels, with and without depth coherence. No annotation fields enter inference. A cell hit is surface evidence,… | Symbols: ratio, score; File literals: summary.json, per_frame.csv |
| [evaluate_phase3_depth_only_free_space.py](../../../src/v2/evaluate_phase3_depth_only_free_space.py) | Phase 3 Gate 2B: depth-only single-frame FREE-space baseline. | Symbols: parse_args, load_config, make_grid_spec, make_depth_model, predict_depth; CLI: --asset-root, --limit, --pixel-stride, --ground-z-max-m, --min-depth-m, --max-depth-m, --review-count; File literals: phase3_occupancy.json |
| [evaluate_phase3_expanded_mini.py](../../../src/v2/evaluate_phase3_expanded_mini.py) | Frozen Phase 3 expanded mini diagnostic, with explicit scene provenance. Run the exact selected rules without fitting or using the consumed holdout. | Symbols: detect, surface, summarize; File literals: summary.json, per_frame_range_metrics.csv |
| [evaluate_phase3_independent_validation.py](../../../src/v2/evaluate_phase3_independent_validation.py) | One-time independent Phase 3 evaluation, frozen candidate a8764db. All mini scenes excluded; official validation only. No training or tuning. Per-scene CSV checkpoints make an interrupted run resumable. | Symbols: write_json, write_csv, sha; File literals: frozen_independent_validation_scenes.json, summary.json, provenance.json, dataset_verification.json |
| [evaluate_phase3_integrated_evidence.py](../../../src/v2/evaluate_phase3_integrated_evidence.py) | Phase 3 integrated evidence prototype and one-step ego-motion ablation. Dev only. Detector CSV is inference cache; annotation-derived columns never read for prediction. Predicted occupied points are evidence, not confirmed footprints. Temporal candidates are… | Symbols: transform_previous, projection_veto, detection_evidence, image_panel, bev; File literals: per_frame_metrics.csv, actor_evidence.csv, summary.json, occupancy_evidence_sequence.mp4 |
| [evaluate_phase3_semantic_gated_free_space.py](../../../src/v2/evaluate_phase3_semantic_gated_free_space.py) | Phase 3 Gate 2C: semantic-gated FREE-space ablation. | Symbols: parse_args, load_segformer, predict_semantics, predict_free_variant, known_space_f1; CLI: --checkpoint, --asset-root, --limit, --review-count; File literals: segformer_b2_8k_recovered_20261214_best.pt, per_frame_semantic_gate_ablation.csv, semantic_gate_ablation_summary.json, semantic_gate_review.jpg |
| [evaluate_phase3_yolo_actor_occupancy.py](../../../src/v2/evaluate_phase3_yolo_actor_occupancy.py) | Phase 3 Gate 3B: YOLOv8m-driven actor OCCUPIED measurements. | Symbols: class_compatible, bbox_iou, associate_detections, safe_div, summarize; File literals: per_detection_measurements.csv, per_frame_actor_occupancy.csv, yolo_actor_occupancy_summary.json |
| [sweep_phase3_depth_only_ground_threshold.py](../../../src/v2/sweep_phase3_depth_only_ground_threshold.py) | Controlled Phase 3 depth-only ground-height sensitivity sweep. | Symbols: f1, range_metrics, aggregate; File literals: per_frame_threshold_sweep.csv, per_frame_range_sweep.csv, ground_threshold_sweep_summary.json |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [audit_phase3_actor_uncertainty.py](../../../src/v2/audit_phase3_actor_uncertainty.py) | Cross-scene spatial uncertainty audit for Phase 3 actor points. | Symbols: pose, test_warp, band, valid, matched; File literals: summary.json, per_frame_metrics.csv, per_frame_regions.csv |
| [audit_phase3_evidence_artifacts.py](../../../src/v2/audit_phase3_evidence_artifacts.py) | Validate stored Phase 3 evidence contract and select reproducible review frames. | File literals: summary.json, per_frame_metrics.csv, review_manifest.csv |
| [audit_phase3_reference_sensitivity.py](../../../src/v2/audit_phase3_reference_sensitivity.py) | Phase 3 reference-sensitivity audit. | Symbols: rotate_translate, inverse_rotate_translate, global_to_ego, visible_lidar_points_ego, grid_shape; File literals: per_frame_sensitivity.csv, candidate_range_breakdown.csv, sensitivity_summary.json |
| [diagnose_phase3_actor_ground_contact.py](../../../src/v2/diagnose_phase3_actor_ground_contact.py) | Phase 3 actor localization diagnostic; dev only, oracle box scaffolding. | Symbols: patch_depth, ground_ray, stats; File literals: summary.json, measurements.csv |
| [diagnose_phase3_depth_only_conflicts.py](../../../src/v2/diagnose_phase3_depth_only_conflicts.py) | Diagnose depth-only FREE conflicts against visible nuScenes object footprints. | Symbols: global_to_ego, footprint_mask, range_label, safe_div, aggregate; File literals: per_box_conflicts.csv, conflict_summary.json |
| [diagnose_phase3_root_cause.py](../../../src/v2/diagnose_phase3_root_cause.py) | Development-only Phase 3 root cause diagnostic. No fitting, no test access. Oracle boxes/ray intersections and LiDAR are evaluation scaffolding only. | Symbols: footprint, uv_grid, rays, oracle_z, raster; File literals: per_frame.csv, per_actor.csv, summary.json |
| [validate_phase3_grid_geometry.py](../../../src/v2/validate_phase3_grid_geometry.py) | Phase 3 Gate 1: validate the ego-centric occupancy-grid geometry contract. | Symbols: load_config, make_grid_spec, global_to_ego, synthetic_contract_tests, category_color; File literals: phase3_occupancy.json, grid_geometry_summary.json, mapped_annotation_centers.csv, first_frame_exact_geometry_bev.png |
| [verify_phase3_grid_to_metric.py](../../../src/v2/verify_phase3_grid_to_metric.py) | Checks or diagnoses verify phase3 grid to metric. | File literals: provenance.json, summary.json |
| [verify_phase3_review_chart_values.py](../../../src/v2/verify_phase3_review_chart_values.py) | Checks or diagnoses verify phase3 review chart values. | Symbols: load, chk; File literals: phase3_chart_value_verification.csv, ground_threshold_sweep_summary.json, semantic_gate_ablation_summary.json |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase3_plot_source_data.py](../../../src/v2/export_phase3_plot_source_data.py) | Generates, reviews or packages documentation/visual evidence for export phase3 plot source data. | Symbols: load, emit; File literals: exact_source_values.csv |
| [export_phase3_representative_videos.py](../../../src/v2/export_phase3_representative_videos.py) | Phase 3 post-test audit and local visual review; no model fitting or policy changes. | Symbols: dump, csvout, rate; File literals: phase3_final_measured_sequences.mp4, 01_better_scene-0104.mp4, selection_and_verification.json, visual_verification.json, scene_failure_rankings.csv, frozen_independent_validation_ |
| [export_phase3_review_graphics.py](../../../src/v2/export_phase3_review_graphics.py) | Generates, reviews or packages documentation/visual evidence for export phase3 review graphics. | Symbols: save, diagram, rect, txt, line; File literals: manifest.csv |
| [export_phase3_study_guide.py](../../../src/v2/export_phase3_study_guide.py) | Standalone Phase 3 technical study guide. Uses saved measured outputs, no new inference. | Symbols: P, E, K, F, D; File literals: DriveScene_V2_Phase3_Technical_Study_Guide.pdf, contact_sheet.jpg, visual_evidence_inventory.csv |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [closeout_phase3_independent.py](../../../src/v2/closeout_phase3_independent.py) | Phase 3 post-test audit and local visual review; no model fitting or policy changes. | Symbols: dump, csvout, rate; File literals: summary.json, provenance.json, handoff_status.json, dataset_verification.json, frozen_independent_validation_scenes.json, audit.json, scene_failure_rankings.csv, near_field_failure |
| [verify_phase1_2_3_document_closeout.py](../../../src/v2/verify_phase1_2_3_document_closeout.py) | Coordinates or preserves verify phase1 2 3 document closeout. | Symbols: sha; File literals: _Technical_Study_Guide.pdf, final_pdf_contact_sheet.jpg, original_file_inventory.csv |

## Configuration

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase3_occupancy.json](../../../configs/v2/phase3_occupancy.json) | Defines settings and frozen protocol for phase3 occupancy. | Keys: dataset, dataroot, development_scenes, consumed_phase2_holdout_scenes, grid |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase3_candidate_interface.py](../../../src/v2/export_phase3_candidate_interface.py) | Phase 3 candidate evidence interface, conflict ablation and artifact export. Prediction uses only cached inference masks. Reference arrays are scoring only. State codes: 0 unknown/abstain, 1 free evidence, 2 occupied surface evidence. Neither evidence label i… | Symbols: div, state_for, metrics, bev; File literals: per_frame.csv, review_manifest.csv, phase3_candidate_sequence.mp4, summary.json, per_frame_metrics.csv |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [print_diagnostic.py](../../../archive/workstation_source/DriveScene_V2_Raw_Evidence/01_original_project_files/DriveScene-phase3/results/v2/phase3_expanded_mini_diagnostic/print_diagnostic.py) | Checks or diagnoses print diagnostic. | Symbols: compact |
| [export_phase3_plot_source_data.py](../../../archive/workstation_source/DriveScene_V2_Raw_Evidence/01_original_project_files/DriveScene-phase3/src/v2/export_phase3_plot_source_data.py) | Generates, reviews or packages documentation/visual evidence for export phase3 plot source data. | Symbols: load, emit; File literals: exact_source_values.csv |
| [export_phase3_study_guide.py](../../../archive/workstation_source/DriveScene_V2_Raw_Evidence/01_original_project_files/DriveScene-phase3/src/v2/export_phase3_study_guide.py) | Standalone Phase 3 technical study guide. Uses saved measured outputs, no new inference. | Symbols: P, E, K, F, D; File literals: DriveScene_V2_Phase3_Technical_Study_Guide.pdf, contact_sheet.jpg, visual_evidence_inventory.csv |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
