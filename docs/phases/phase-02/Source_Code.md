# Phase 2 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Construct nuScenes scene splits and calibrated camera geometry; evaluate relative and metric depth, train/adapt the metric head, compare point-weighted and depth-bin results, project and diagnose object geometry, and export validation figures.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [train_metric_depth_head_nuscenes.py](../../../src/v2/train_metric_depth_head_nuscenes.py) | Trains or adapts train metric depth head nuscenes. | Symbols: silog_values, depth_balanced_silog, make_model, prepare_sample, predict_original_resolution; File literals: nuscenes_metric_calibration_split.json, training_history.json |
| [train_metric_depth_head_nuscenes_run2.py](../../../src/v2/train_metric_depth_head_nuscenes_run2.py) | Trains or adapts train metric depth head nuscenes run2. | Symbols: purely_balanced_silog, train_epoch; File literals: training_history.json |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [create_nuscenes_metric_calibration_split.py](../../../src/v2/create_nuscenes_metric_calibration_split.py) | Prepares or caches inputs for create nuscenes metric calibration split. | File literals: nuscenes_mini_scene_split.json, nuscenes_metric_calibration_split.json |
| [create_nuscenes_phase2_split.py](../../../src/v2/create_nuscenes_phase2_split.py) | Prepares or caches inputs for create nuscenes phase2 split. | Imports: json, nuscenes, pathlib, random |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [reproduce_metric_depth_run2_epoch1.py](../../../src/v2/reproduce_metric_depth_run2_epoch1.py) | Runs experiment/inference for reproduce metric depth run2 epoch1. | File literals: epoch1_range_balanced_results.json |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [compare_object_depth_sampling.py](../../../src/v2/compare_object_depth_sampling.py) | Evaluates or compares compare object depth sampling. | Symbols: predict_depth, project_box_to_2d, valid_values, sample_methods, summarize; File literals: nuscenes_metric_calibration_split.json, object_depth_sampling_comparison.json |
| [evaluate_metric_depth_calibration.py](../../../src/v2/evaluate_metric_depth_calibration.py) | Evaluates or compares evaluate metric depth calibration. | Symbols: collect_pairs, print_metrics, depth_bin_metrics; File literals: nuscenes_metric_calibration_split.json, metric_calibration_results.json |
| [evaluate_metric_depth_development_lidar.py](../../../src/v2/evaluate_metric_depth_development_lidar.py) | Evaluates or compares evaluate metric depth development lidar. | Symbols: rotate_translate, inverse_rotate_translate, project_lidar_to_camera, calculate_metrics; File literals: nuscenes_mini_scene_split.json, development_frame_summary.csv, development_depth_bin_summary.csv, development_summary.json |
| [evaluate_metric_depth_final_holdout.py](../../../src/v2/evaluate_metric_depth_final_holdout.py) | Evaluates or compares evaluate metric depth final holdout. | Symbols: print_result, macro_bin_mae; File literals: final_holdout_results.json |
| [evaluate_metric_depth_lidar_single_frame.py](../../../src/v2/evaluate_metric_depth_lidar_single_frame.py) | Evaluates or compares evaluate metric depth lidar single frame. | Symbols: rotate_translate, inverse_rotate_translate; File literals: single_frame_lidar_metric_depth.csv, single_frame_lidar_projected_overlay.jpg |
| [evaluate_metric_depth_monotonic_calibration.py](../../../src/v2/evaluate_metric_depth_monotonic_calibration.py) | Evaluates or compares evaluate metric depth monotonic calibration. | Symbols: collect_pairs, weighted_pava, fit_monotonic_mapping, apply_mapping, print_metrics; File literals: nuscenes_metric_calibration_split.json, monotonic_calibration_knots.csv, monotonic_calibration_results.json |
| [evaluate_metric_depth_monotonic_tails.py](../../../src/v2/evaluate_metric_depth_monotonic_tails.py) | Evaluates or compares evaluate metric depth monotonic tails. | Symbols: apply_tail_safe_mapping, print_metrics, bin_metrics; File literals: monotonic_tail_safe_results.json |
| [evaluate_metric_depth_single_frame.py](../../../src/v2/evaluate_metric_depth_single_frame.py) | Evaluates or compares evaluate metric depth single frame. | Symbols: patch_median |
| [evaluate_metric_depth_surface_single_frame.py](../../../src/v2/evaluate_metric_depth_surface_single_frame.py) | Evaluates or compares evaluate metric depth surface single frame. | Symbols: patch_median, ray_box_entry_z |
| [evaluate_object_metric_xyz.py](../../../src/v2/evaluate_object_metric_xyz.py) | Evaluates or compares evaluate object metric xyz. | Symbols: predict_depth, project_box_to_2d, robust_object_depth, summarize; File literals: nuscenes_metric_calibration_split.json, object_metric_xyz_samples.csv, object_metric_xyz_summary.json |
| [evaluate_relative_depth_development.py](../../../src/v2/evaluate_relative_depth_development.py) | Evaluates or compares evaluate relative depth development. | Symbols: project_point, median_center_patch, projected_box_size, pairwise_accuracy; File literals: nuscenes_mini_scene_split.json, development_vehicle_depth_samples.csv, development_frame_summary.csv |
| [evaluate_relative_depth_single_frame.py](../../../src/v2/evaluate_relative_depth_single_frame.py) | Evaluates or compares evaluate relative depth single frame. | Symbols: sample_patch_median; File literals: single_frame_vehicle_relative_depth.csv, single_frame_vehicle_relative_depth.jpg |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [audit_metric_depth_sparse_supervision.py](../../../src/v2/audit_metric_depth_sparse_supervision.py) | Checks or diagnoses audit metric depth sparse supervision. | File literals: nuscenes_metric_calibration_split.json, training_frame_supervision.csv, training_supervision_summary.json |
| [diagnose_finetuned_metric_depth_residuals.py](../../../src/v2/diagnose_finetuned_metric_depth_residuals.py) | Checks or diagnoses diagnose finetuned metric depth residuals. | Symbols: summarize, predict_original_resolution; File literals: nuscenes_metric_calibration_split.json, best_epoch2_signed_residuals.json |
| [diagnose_metric_depth_residuals.py](../../../src/v2/diagnose_metric_depth_residuals.py) | Checks or diagnoses diagnose metric depth residuals. | Symbols: summarize_residuals, collect_split, print_range_table, print_scene_table; File literals: nuscenes_metric_calibration_split.json, signed_residual_diagnostic.json |
| [diagnose_object_surface_anchor.py](../../../src/v2/diagnose_object_surface_anchor.py) | Checks or diagnoses diagnose object surface anchor. | Symbols: summarize, lidar_to_camera; File literals: object_metric_xyz_samples.csv, nuscenes_metric_calibration_split.json, object_surface_anchor_samples.csv, object_surface_anchor_summary.json |
| [diagnose_object_xyz_error_decomposition.py](../../../src/v2/diagnose_object_xyz_error_decomposition.py) | Checks or diagnoses diagnose object xyz error decomposition. | Symbols: mae, mean_norm, median_norm; File literals: object_metric_xyz_samples.csv, object_xyz_error_decomposition_samples.csv, object_xyz_error_decomposition_summary.json |
| [inspect_nuscenes_camera.py](../../../src/v2/inspect_nuscenes_camera.py) | Checks or diagnoses inspect nuscenes camera. | Symbols: draw_cross; File literals: cam_front_principal_point.jpg |
| [validate_nuscenes_projection.py](../../../src/v2/validate_nuscenes_projection.py) | Checks or diagnoses validate nuscenes projection. | File literals: cam_front_manual_projection.jpg |
| [validate_nuscenes_transform_against_devkit.py](../../../src/v2/validate_nuscenes_transform_against_devkit.py) | Checks or diagnoses validate nuscenes transform against devkit. | Symbols: global_to_camera |
| [validate_nuscenes_transforms_multiscene.py](../../../src/v2/validate_nuscenes_transforms_multiscene.py) | Checks or diagnoses validate nuscenes transforms multiscene. | Symbols: global_to_camera |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase2_review_graphics.py](../../../src/v2/export_phase2_review_graphics.py) | Generates, reviews or packages documentation/visual evidence for export phase2 review graphics. | Symbols: load, read, datum, slug, finish; File literals: verification.json, review_plot_data.csv, derived_calculations.csv, manifest.csv |
| [export_phase2_study_guide.py](../../../src/v2/export_phase2_study_guide.py) | Standalone Phase 2 technical study guide. Uses saved measured outputs, no new inference. | Symbols: P, E, K, F, D; File literals: DriveScene_V2_Phase2_Technical_Study_Guide.pdf, cam_front_principal_point.jpg, cam_front_manual_3d_box.jpg, cam_front_official_3d_boxes.png, cam_front_manual_projection.jpg, single |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [verify_phase1_2_3_document_closeout.py](../../../src/v2/verify_phase1_2_3_document_closeout.py) | Coordinates or preserves verify phase1 2 3 document closeout. | Symbols: sha; File literals: _Technical_Study_Guide.pdf, final_pdf_contact_sheet.jpg, original_file_inventory.csv |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [create_phase2_visual_validation_packet.py](../../../src/v2/create_phase2_visual_validation_packet.py) | Supports create phase2 visual validation packet. | Symbols: add_title, depth_to_color, predict_depth, lidar_to_camera, create_lidar_overlay; File literals: nuscenes_metric_calibration_split.json, object_metric_xyz_samples.csv, phase2_visual_validation_contact_sheet.jpg, visual_validation_selection.json |
| [project_nuscenes_box_manually.py](../../../src/v2/project_nuscenes_box_manually.py) | Supports project nuscenes box manually. | Symbols: global_to_camera, make_box_corners, project_camera_points; File literals: cam_front_manual_3d_box.jpg |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
