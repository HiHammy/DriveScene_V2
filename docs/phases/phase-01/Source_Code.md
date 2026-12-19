# Phase 1 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Build the BDD lane/road datasets, train and evaluate segmentation models (including SegFormer and DeepLabV3), investigate the CLRerNet representation mismatch, then retain the measured comparison and figures. The lane geometry/adaptation files are experiments, not automatically the selected model.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Algorithm / model

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [road_segmentation_dataset.py](../../../src/road_segmentation_dataset.py) | Implements or defines road segmentation dataset. | Symbols: RoadSegmentationDataset; CLI: --manifest, --batch-size, --height, --width |
| [road_segmentation_model.py](../../../src/road_segmentation_model.py) | Implements or defines road segmentation model. | Symbols: DoubleConv, SmallUNet, get_device |
| [road_segmentation_pretrained_model.py](../../../src/road_segmentation_pretrained_model.py) | Implements or defines road segmentation pretrained model. | Symbols: PretrainedDeepLabV3 |
| [bdd_lane_geometry.py](../../../src/v2/bdd_lane_geometry.py) | Shared BDD100K lane-geometry utilities for DriveScene V2. | Symbols: RowIntersection, build_bdd_mpl_path, densify_bdd_poly2d, scale_xy, fixed_rows |
| [clrernet_bdd_adapter.py](../../../src/v2/clrernet_bdd_adapter.py) | DriveScene BDD100K -&gt; CLRerNet lane-target sampling utilities. | Symbols: SampledLanePoint, sample_lane_linear_with_rows, sample_lane_linear |
| [clrernet_bdd_model.py](../../../src/v2/clrernet_bdd_model.py) | DriveScene CLRerNet model construction for BDD100K training. | Symbols: build_bdd_training_model |
| [lane_segmentation_dataset.py](../../../src/v2/lane_segmentation_dataset.py) | Implements or defines lane segmentation dataset. | Symbols: V2LaneSegmentationDataset; CLI: --manifest, --split, --batch-size, --height, --width, --limit |

## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [train_clrernet_bdd_pretrained_subset.py](../../../src/v2/train_clrernet_bdd_pretrained_subset.py) | DriveScene CLRerNet pretrained subset/overfit trainer. | Symbols: parse_args, load_training_rows, make_batch; CLI: --num-train, --epochs, --batch-size, --lr, --seed, --device, --min-encoded-lanes, --scheduler, --no-pretrained, --output-dir; File literals: training_history.csv, checkpoint_last.pt, selected_training_samples.csv |
| [train_clrernet_bdd_subset.py](../../../src/v2/train_clrernet_bdd_subset.py) | First real multi-image DriveScene CLRerNet training run on BDD100K. | Symbols: parse_args, load_training_rows, make_batch; CLI: --num-train, --epochs, --batch-size, --lr, --seed, --device, --output-dir; File literals: training_history.csv, checkpoint_last.pt |
| [train_deeplabv3_data_scale.py](../../../src/v2/train_deeplabv3_data_scale.py) | Trains or adapts train deeplabv3 data scale. | Symbols: parse_args, set_seed, count_class_pixels, calculate_class_weights, foreground_dice_loss; CLI: --manifest, --image-height, --image-width, --batch-size, --head-epochs, --finetune-epochs, --head-learning-rate, --finetune-learning-rate, --dice-weight, --gradient-clip, --patienc |
| [train_segformer_b2.py](../../../src/v2/train_segformer_b2.py) | Trains or adapts train segformer b2. | Symbols: parse_args, set_seed, get_device, DriveSceneSegFormerB2, configure_training_stage; CLI: --manifest, --image-height, --image-width, --batch-size, --head-epochs, --finetune-epochs, --head-learning-rate, --finetune-learning-rate, --dice-weight, --gradient-clip, --patienc |
| [visualize_clrernet_bdd_overfit_train.py](../../../src/v2/visualize_clrernet_bdd_overfit_train.py) | Visualize the exact 8 training images used by the CLRerNet overfit test. | Symbols: parse_args, load_same_training_rows, lane_tensor_to_pixels, draw_gt, draw_predictions; CLI: --checkpoint, --num-train, --seed, --conf-threshold, --output-dir; File literals: train_prediction_summary.csv |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [build_road_masks.py](../../../src/build_road_masks.py) | Prepares or caches inputs for build road masks. | Symbols: load_json, get_poly_items, extract_vertices, clean_points, build_mask_for_sample; CLI: --image-dir, --label-dir, --mask-dir, --preview-dir, --summary-csv, --lane-width, --limit, --preview; File literals: _road_mask.png, _road_mask_overlay.jpg |
| [build_lane_manifest.py](../../../src/v2/build_lane_manifest.py) | Prepares or caches inputs for build lane manifest. | Imports: collections, csv, json, pathlib |
| [clrernet_bdd_linear_pack.py](../../../src/v2/clrernet_bdd_linear_pack.py) | DriveScene CLRerNet packing transform for BDD100K lane polylines. | Symbols: DriveScenePackCLRNetInputs |
| [clrernet_bdd_segment_pack.py](../../../src/v2/clrernet_bdd_segment_pack.py) | BDD segment-aware CLRerNet target packer for DriveScene V2. | Symbols: sample_visible_segment_rows, DriveScenePackCLRNetInputs |
| [create_lane_split.py](../../../src/v2/create_lane_split.py) | Prepares or caches inputs for create lane split. | Symbols: load_manifest, load_v1_sample_ids, raw_stratum, build_strata, print_distribution |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [compare_clrernet_cubic_linear.py](../../../src/v2/compare_clrernet_cubic_linear.py) | Evaluates or compares compare clrernet cubic linear. | Symbols: get_objects, is_painted_lane, get_points, make_descending_y, sample_preserving_rows; File literals: _cubic_vs_linear.jpg |
| [evaluate_segformer_b2.py](../../../src/v2/evaluate_segformer_b2.py) | Evaluates or compares evaluate segformer b2. | Symbols: parse_args, get_device, update_confusion_matrix, calculate_metrics, lane_iou_for_image; CLI: --checkpoint, --manifest, --output-dir, --batch-size, --num-visualizations-per-group; File literals: summary.csv, per_image_lane_iou.csv |
| [evaluate_v1_lane_baseline.py](../../../src/v2/evaluate_v1_lane_baseline.py) | Evaluates or compares evaluate v1 lane baseline. | Symbols: V1BaselineDataset, update_confusion_matrix, calculate_metrics |
| [smoke_test_clrernet_bdd.py](../../../src/v2/smoke_test_clrernet_bdd.py) | One-step CLRerNet training smoke test on a real DriveScene BDD sample. | Symbols: install_nms_import_shim_if_needed, parse_args, register_clrernet_modules, get_objects, is_painted_lane; CLI: --sample-id, --device |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [audit_bdd_clrernet_row_coverage.py](../../../src/v2/audit_bdd_clrernet_row_coverage.py) | Audit whether raw BDD lane-marking spans fit CLRerNet's fixed row grid. | Symbols: get_objects, is_painted_parallel_lane, fixed_rows, percentile |
| [audit_bdd_clrernet_true_geometry_fast.py](../../../src/v2/audit_bdd_clrernet_true_geometry_fast.py) | Fast audit of BDD -&gt; CLRerNet row compatibility using decoded BDD path geometry. | Symbols: resolve, get_objects, is_painted_parallel_lane, percentile, bucket |
| [audit_clrernet_bdd_geometry.py](../../../src/v2/audit_clrernet_bdd_geometry.py) | Checks or diagnoses audit clrernet bdd geometry. | Symbols: get_objects, is_candidate, get_points, classify |
| [audit_ufld_boundary_groups.py](../../../src/v2/audit_ufld_boundary_groups.py) | Checks or diagnoses audit ufld boundary groups. | Symbols: get_objects, get_vertices, is_candidate, interpolate_x, lane_distance |
| [diagnose_clrernet_bdd_extrapolation.py](../../../src/v2/diagnose_clrernet_bdd_extrapolation.py) | Diagnose BDD -&gt; CLRerNet bottom extrapolation on one sample. | Symbols: parse_args, get_objects, is_painted_parallel_lane, descending_xy; CLI: --sample-id, --output |
| [diagnose_clrernet_synthetic_matched_prior.py](../../../src/v2/diagnose_clrernet_synthetic_matched_prior.py) | Inspect the exact CLRerNet priors matched to the synthetic GT lane. | Symbols: parse_args, scalar, summarize_stage, decode_only_matched_prior; CLI: --run-dir; File literals: checkpoint_last.pt |
| [diagnose_clrernet_target.py](../../../src/v2/diagnose_clrernet_target.py) | Checks or diagnoses diagnose clrernet target. | Symbols: get_objects, is_painted_lane, get_points, make_descending_y, reproduce_preserving_rows |
| [inspect_bdd_lane_slots.py](../../../src/v2/inspect_bdd_lane_slots.py) | Checks or diagnoses inspect bdd lane slots. | Symbols: parse_args, load_manifest, get_objects, get_lane_vertices, classify_lane; CLI: --manifest, --split, --count, --seed, --output-dir |
| [validate_bdd_poly2d_semantics.py](../../../src/v2/validate_bdd_poly2d_semantics.py) | Validate BDD100K poly2d path semantics on a real DriveScene sample. | Symbols: parse_args, resolve, get_objects, is_painted_parallel_lane, load_manifest_row; CLI: --sample-id, --curve-steps, --output; File literals: _poly2d_semantics.png |
| [validate_clrernet_bdd_adapter.py](../../../src/v2/validate_clrernet_bdd_adapter.py) | Validate DriveScene's linear BDD -&gt; CLRerNet target sampler. | Symbols: parse_args, get_objects, is_painted_lane, get_points, make_descending_y; CLI: --manifest, --limit, --preview-count, --output-dir; File literals: _linear_preview.jpg |
| [validate_clrernet_bdd_segment_roundtrip.py](../../../src/v2/validate_clrernet_bdd_segment_roundtrip.py) | Round-trip validation for DriveScene BDD segment-aware CLRerNet targets. | Symbols: parse_args, fixed_rows, draw_lane, validate_one; CLI: --max-images, --sample-id; File literals: _roundtrip.png |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase1_review_graphics.py](../../../src/v2/export_phase1_review_graphics.py) | Generates, reviews or packages documentation/visual evidence for export phase1 review graphics. | Symbols: fig, poly, scene, panel, data; File literals: manifest.csv, per_image_lane_iou.csv, review_plot_data.csv, derived_calculations.csv |
| [export_phase1_study_guide.py](../../../src/v2/export_phase1_study_guide.py) | Standalone Phase 1 technical study guide. Uses saved measured outputs, no new inference. | Symbols: P, E, K, F, D; File literals: DriveScene_V2_Phase1_Technical_Study_Guide.pdf, contact_sheet.jpg |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [verify_phase1_2_3_document_closeout.py](../../../src/v2/verify_phase1_2_3_document_closeout.py) | Coordinates or preserves verify phase1 2 3 document closeout. | Symbols: sha; File literals: _Technical_Study_Guide.pdf, final_pdf_contact_sheet.jpg, original_file_inventory.csv |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [clrernet_synthetic_native_memorization.py](../../../src/v2/clrernet_synthetic_native_memorization.py) | Final CLRerNet isolation test for DriveScene V2. | Symbols: parse_args, make_synthetic_geometry, theta_from_xs, make_native_target, make_image; CLI: --steps, --batch-size, --lr, --seed, --conf-threshold, --output-dir; File literals: training_history.csv, checkpoint_last.pt, synthetic_before_after.jpg, synthetic_training_image.jpg, synthetic_native_lane.png |
| [visualize_clrernet_bdd_dev.py](../../../src/v2/visualize_clrernet_bdd_dev.py) | Visualize CLRerNet predictions on unseen BDD100K V2 dev images. | Symbols: parse_args, load_dev_rows, lane_tensor_to_pixels, draw_gt, draw_predictions; CLI: --checkpoint, --num-images, --seed, --conf-threshold, --output-dir; File literals: dev_prediction_summary.csv |
| [visualize_clrernet_bdd_refine_stages.py](../../../src/v2/visualize_clrernet_bdd_refine_stages.py) | Final bounded CLRerNet diagnostic for DriveScene V2. | Symbols: parse_args, lane_to_pixels, draw_polyline, draw_gt, inspect_stage; CLI: --run-dir; File literals: checkpoint_last.pt, selected_training_samples.csv |
| [visualize_clrernet_pretrained_overfit8.py](../../../src/v2/visualize_clrernet_pretrained_overfit8.py) | Visualize exact training samples from pretrained CLRerNet overfit diagnostic. | Symbols: parse_args, lane_to_pixels; CLI: --run-dir, --conf-threshold; File literals: checkpoint_last.pt, selected_training_samples.csv |
| [visualize_clrernet_segment_overfit8.py](../../../src/v2/visualize_clrernet_segment_overfit8.py) | Visualize exact training samples from pretrained CLRerNet overfit diagnostic. | Symbols: parse_args, lane_to_pixels; CLI: --run-dir, --conf-threshold; File literals: checkpoint_last.pt, selected_training_samples.csv |
| [visualize_clrernet_targets.py](../../../src/v2/visualize_clrernet_targets.py) | Supports visualize clrernet targets. | Symbols: get_objects, is_painted_lane, get_points, make_descending_y |
| [visualize_ufld_anchor_targets.py](../../../src/v2/visualize_ufld_anchor_targets.py) | Supports visualize ufld anchor targets. | Symbols: parse_args, load_rows, get_objects, get_vertices, is_candidate; CLI: --split, --count, --seed |
| [visualize_ufld_slots.py](../../../src/v2/visualize_ufld_slots.py) | Supports visualize ufld slots. | Symbols: parse_args, load_rows, get_objects, get_vertices, annotation_candidate; CLI: --manifest, --split, --count, --seed, --output-dir |
| [recover_phase1_segformer_checkpoint.sh](../../../scripts/recover_phase1_segformer_checkpoint.sh) | Supports recover phase1 segformer checkpoint. | See source |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [probe_phase1.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_reproduction/raw_replay/probe_phase1.py) | Checks or diagnoses probe phase1. | Imports: pathlib, shutil |
| [probe_phase1_history.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_reproduction/raw_replay/probe_phase1_history.py) | Checks or diagnoses probe phase1 history. | Imports: hashlib, json, os, pathlib, subprocess |
| [probe_phase1_manifest.py](../../../archive/workstation_source/DriveScene_Phase11_Audit/swarm_reproduction/raw_replay/probe_phase1_manifest.py) | Prepares or caches inputs for probe phase1 manifest. | Imports: csv, hashlib, json, os, pathlib, subprocess |
| [export_phase1_review_graphics.py](../../../archive/workstation_source/DriveScene_V2_Raw_Evidence/01_original_project_files/DriveScene-phase3/src/v2/export_phase1_review_graphics.py) | Generates, reviews or packages documentation/visual evidence for export phase1 review graphics. | Symbols: fig, poly, scene, panel, data; File literals: manifest.csv, per_image_lane_iou.csv, review_plot_data.csv, derived_calculations.csv |
| [classical_lane_paint_variant.py](../../../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/paint_comparison/classical_lane_paint_variant.py) | Standalone Sobel/HLS -&gt; IPM -&gt; histogram/windows -&gt; quadratic lane demo. No learned model or temporal smoothing. Optional metric values are assumptions, not calibrated measurements. Input: image, video, or ordered frame directory. | Symbols: parse_quad, put, lane_frame, natural; CLI: --input, --output, --src, --grad-min, --grad-max, --sat-min, --margin, --fps, --max-frames, --approx-meters; File literals: lane_demo.mp4 |
| [audit_bdd_clrernet_true_geometry.py](../../../archive/workstation_source/loose_download_scripts/audit_bdd_clrernet_true_geometry.py) | Audit BDD -&gt; CLRerNet row compatibility using decoded BDD path geometry. | Symbols: resolve, get_objects, is_painted_parallel_lane, percentile, bucket |
| [classical_lane_baseline.py](../../../archive/workstation_source/loose_download_scripts/classical_lane_baseline.py) | Standalone Sobel/HLS -&gt; IPM -&gt; histogram/windows -&gt; quadratic lane demo. No learned model or temporal smoothing. Optional metric values are assumptions, not calibrated measurements. Input: image, video, or ordered frame directory. | Symbols: parse_quad, put, lane_frame, natural; CLI: --input, --output, --src, --grad-min, --grad-max, --sat-min, --margin, --fps, --max-frames, --approx-meters; File literals: lane_demo.mp4 |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
