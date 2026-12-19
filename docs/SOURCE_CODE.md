# Source code and configuration navigator

The working source paths are deliberately stable: moving these files would break imports, archived commands and reproduction paths. Use these phase-oriented directories of links instead of opening the undifferentiated source tree. Every listed entry has a source-derived purpose, static symbols/arguments/file references where available, and a preservation status. The static catalog does not certify every archived script as runnable.

| Phase | Research area | Active and report entries | Navigator |
|---:|---|---:|---|
| 1 | Semantic segmentation | 44 | [Source and configurations](phases/phase-01/Source_Code.md) |
| 2 | Metric geometry and depth | 31 | [Source and configurations](phases/phase-02/Source_Code.md) |
| 3 | Occupancy evidence | 30 | [Source and configurations](phases/phase-03/Source_Code.md) |
| 4 | Temporal object tracking | 89 | [Source and configurations](phases/phase-04/Source_Code.md) |
| 5 | Persistent memory | 22 | [Source and configurations](phases/phase-05/Source_Code.md) |
| 6 | Causal velocity | 59 | [Source and configurations](phases/phase-06/Source_Code.md) |
| 7 | Motion forecasting | 58 | [Source and configurations](phases/phase-07/Source_Code.md) |
| 8 | Uncertainty regions | 24 | [Source and configurations](phases/phase-08/Source_Code.md) |
| 9 | CARLA simulation transfer | 67 | [Source and configurations](phases/phase-09/Source_Code.md) |
| 10 | Real-world Tesla transfer | 66 | [Source and configurations](phases/phase-10/Source_Code.md) |
| 11 | Cross-phase evidence synthesis | 56 | [Source and configurations](phases/phase-11/Source_Code.md) |
| 12 | Integration and reproducibility | 1 | [Source and configurations](phases/phase-12/Source_Code.md) |

## Where the files live

The main algorithm implementations are in [src/v2](../src/v2), experiment settings are in [configs/v2](../configs/v2), and run or reproduction helpers are in [scripts](../scripts). Use the phase links above to understand their roles before opening those folders directly.

## Shared and unclassified helpers

Shared scripts may support multiple phases. Unclassified historical files are preserved here rather than guessed into a phase.

| File | Why it exists | Source interface / references |
|---|---|---|
| [add_study_guide_attribution.py](../src/v2/add_study_guide_attribution.py) | Generates, reviews or packages documentation/visual evidence for add study guide attribution. | Symbols: sha; File literals: _Technical_Study_Guide.pdf, .attribution-tmp.pdf, attribution_verification.json, _first_page.png, _footer.png |
| [archive_v2_raw_evidence.py](../src/v2/archive_v2_raw_evidence.py) | Coordinates or preserves archive v2 raw evidence. | Symbols: digest, add, tree; File literals: archive_summary.json, original_file_inventory.csv |
| [export_retrospective_scene_media.py](../src/v2/export_retrospective_scene_media.py) | Generates, reviews or packages documentation/visual evidence for export retrospective scene media. | Symbols: read, write, sha, tx, banner; File literals: inventory.csv, velocity_index.csv, velocity.npz, predictions.npz, camera_only.mp4, velocity_comparison.mp4, frame_velocity_values.csv, video_manifest.csv, object_geometry_samples.c |
| [index_existing_phase_videos.py](../src/v2/index_existing_phase_videos.py) | Coordinates or preserves index existing phase videos. | Symbols: sha; File literals: existing_video_index.csv |
| [patch_smoke_test_for_segment_targets.py](../src/v2/patch_smoke_test_for_segment_targets.py) | Patch smoke_test_clrernet_bdd.py for decoded BDD paths + segment packer. | Imports: pathlib |
| [supplement_candidates.py](../src/v2/supplement_candidates.py) | Supports supplement candidates. | File literals: supplement_eligible_candidates.csv |
| [adaptive_roi_test.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/adaptive_roi_test.py) | Image-driven vanishing point ROI diagnostic; fixed rules, development split only. | Symbols: estimate; File literals: summary.csv, per_image.csv |
| [bdd_dev_metrics.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/bdd_dev_metrics.py) | Evaluate fixed classical lane masks on the original V2 development split. Uses the historical target builder, NOT a corrected poly2d parser. Holdout untouched. Outputs pixel scores, scenario breakdowns and qualitative review; no model training. | Symbols: resize_mask, stats, metrics, overlay; File literals: per_image.csv, summary.csv |
| [bdd_geometry_audit.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/bdd_geometry_audit.py) | Annotation semantics sensitivity and optimistic any-lane alignment. Does not identify the ego-lane ground truth. No holdout evaluation. | Symbols: res, corrected, triple, iou, align; File literals: accepted_alignment.csv, groups.csv, parser_errors.csv, mask_sensitivity.csv |
| [classical_pixel_sweep.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/classical_pixel_sweep.py) | Development-only fixed classical pixel detector comparison. Tune on 200 deterministic random dev images; freeze selection, score 800 others. The whole development split was previously used for exploratory experiments. No holdout access or learned models. | Symbols: res, extract, triple, metrics, evaluate; File literals: _summary.csv, _per_image.csv |
| [compare_paint.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/compare_paint.py) | Evaluates or compares compare paint. | File literals: _compare.jpg |
| [geometry_sweep.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/geometry_sweep.py) | Evaluates or compares geometry sweep. | File literals: acceptance.csv, _grid.jpg |
| [inspect_challenges.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/inspect_challenges.py) | Checks or diagnoses inspect challenges. | File literals: _contact_sheet.jpg |
| [inspect_video.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/inspect_video.py) | Checks or diagnoses inspect video. | File literals: full_default.mp4, full_default_contact_sheet.jpg |
| [summarize.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/temporal/summarize.py) | Evaluates or compares summarize. | Symbols: longest |
| [temporal_experiment.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/highway/temporal_experiment.py) | Temporal lane tracking experiment. No original source changes; no metric claims. Reuses the existing candidate extractor, tracks polynomials and labels stale estimates. | Symbols: plausible, distance, guided, render, run; File literals: _contact_sheet.jpg, _states.csv, _temporal_compare.mp4 |
| [instance_geometry.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/instance_geometry.py) | Oracle instance association and robust curve-fitting diagnostic, dev only. Known annotation instances and known seeds are privileged diagnostic inputs, not a deployed lane detector. Evaluate only uniquely intersecting painted lanes. | Symbols: cross_rows, instances, fit, ransac, ipm_predict; File literals: fit_summary.csv, association_summary.csv |
| [oracle_geometry.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/oracle_geometry.py) | Oracle evidence ablation for fixed geometry; not a deployable detector. Label-conditioned runs deliberately use human annotations as input. | Symbols: resized, masks, support; File literals: summary.csv, per_image.csv |
| [oracle_support_ablation.py](../archive/workstation_source/DriveScene_V2_Raw_Evidence/02_classical_lane_exploration/oracle_support_ablation.py) | Oracle support-density diagnostic; deliberately not an accuracy benchmark. | File literals: summary.csv, per_image.csv |
| [drivescene_find_tex_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_find_tex_tmp.py) | Supports drivescene find tex tmp. | File literals: equations.pdf |
| [drivescene_local_tex_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_local_tex_tmp.py) | Supports drivescene local tex tmp. | Imports: os, pathlib, tarfile, urllib |
| [drivescene_p7_archives_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_archives_tmp.py) | Supports drivescene p7 archives tmp. | Symbols: sha |
| [drivescene_p7_audit_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_audit_tmp.py) | Checks or diagnoses drivescene p7 audit tmp. | File literals: initial_inventory.csv, temporal_train_inventory.csv, development_inventory.csv, final_test_inventory.csv, final_audit_subgroups.csv |
| [drivescene_p7_check_existing_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_check_existing_tmp.py) | Checks or diagnoses drivescene p7 check existing tmp. | File literals: review_status.json, review_asset_manifest.csv |
| [drivescene_p7_close_draft_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_close_draft_tmp.py) | Supports drivescene p7 close draft tmp. | Symbols: read, sha, write; File literals: review_status.json, review_asset_manifest.csv, inventory.csv, final_audit_subgroups.csv |
| [drivescene_p7_closeout_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_closeout_tmp.py) | Coordinates or preserves drivescene p7 closeout tmp. | Symbols: sha; File literals: review_status.json, review_asset_manifest.csv, inventory.csv, additional_review_audit.json |
| [drivescene_p7_export_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_export_tmp.py) | Supports drivescene p7 export tmp. | Symbols: sha, read, write, save, source; File literals: train_comparison.csv, temporal_train_metrics.csv, refinement_development_metrics.csv, refinement_train_metrics.csv, final_audit_verified_metrics.csv, final_audit_paired_log_bootstr |
| [drivescene_p7_fix_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_fix_tmp.py) | Supports drivescene p7 fix tmp. | Imports: pathlib, re |
| [drivescene_p7_inspect_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_inspect_tmp.py) | Checks or diagnoses drivescene p7 inspect tmp. | Symbols: read; File literals: train_comparison.csv, temporal_train_metrics.csv, kinematic_development_comparison.csv, refinement_development_metrics.csv, temporal_development_metrics.csv, final_audit_verified_m |
| [drivescene_p7_metrics_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_metrics_tmp.py) | Evaluates or compares drivescene p7 metrics tmp. | File literals: final_audit_subgroups.csv |
| [drivescene_p7_npz_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_npz_tmp.py) | Supports drivescene p7 npz tmp. | Imports: csv, json, matplotlib, numpy, pathlib |
| [drivescene_p7_road_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_road_tmp.py) | Supports drivescene p7 road tmp. | Imports: fitz, pathlib |
| [drivescene_p7_short_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_short_tmp.py) | Supports drivescene p7 short tmp. | File literals: train_summary.json, temporal_train_summary.json, refinement_train_proposed_selection.json |
| [drivescene_p7_supp_fix_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_supp_fix_tmp.py) | Supports drivescene p7 supp fix tmp. | Imports: pathlib, shutil |
| [drivescene_p7_supp_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_supp_tmp.py) | Supports drivescene p7 supp tmp. | Symbols: read, write, sha, save, table; File literals: DriveScene_v2_Assignment.pdf, temporal_train_summary.json, train_summary.json, temporal_train_feature_schema.json, final_audit_summary.json, final_archive_summary.json, temporal_tr |
| [drivescene_p7_thumb_small_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_thumb_small_tmp.py) | Supports drivescene p7 thumb small tmp. | Imports: PIL, base64, csv, io, pathlib |
| [drivescene_p7_thumb_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_thumb_tmp.py) | Supports drivescene p7 thumb tmp. | Imports: PIL, base64, csv, io, pathlib |
| [drivescene_p7_verify_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_verify_tmp.py) | Checks or diagnoses drivescene p7 verify tmp. | Symbols: read, sha; File literals: inventory.csv, review_asset_manifest.csv |
| [drivescene_p7_video_close_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_video_close_tmp.py) | Supports drivescene p7 video close tmp. | Symbols: read, write, sha; File literals: review_asset_manifest.csv, video_review_index.csv, review_status.json, inventory.csv |
| [drivescene_p7_video_inspect_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_video_inspect_tmp.py) | Checks or diagnoses drivescene p7 video inspect tmp. | Symbols: read; File literals: frames.csv, actors_gap0.csv |
| [drivescene_p7_video_manifest_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_video_manifest_tmp.py) | Prepares or caches inputs for drivescene p7 video manifest tmp. | File literals: review_status.json |
| [drivescene_p7_video_probe_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p7_video_probe_tmp.py) | Checks or diagnoses drivescene p7 video probe tmp. | Imports: csv, cv2, json, numpy, pathlib, shutil |
| [drivescene_p8_init_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_p8_init_tmp.py) | Supports drivescene p8 init tmp. | Symbols: sha; File literals: train_oof_predictions.npz, development_predictions_194.npz, phase67_scaling_split.json, phase67_scaling_disposition.json, phase67_scaling_model_protocol.json, phase7_research_dispo |
| [drivescene_p8_roadmap_inspect.py](../archive/workstation_source/loose_download_scripts/drivescene_p8_roadmap_inspect.py) | Checks or diagnoses drivescene p8 roadmap inspect. | File literals: phase67_scaling_split.json, summary.json |
| [drivescene_patch_pdf_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_patch_pdf_tmp.py) | Generates, reviews or packages documentation/visual evidence for drivescene patch pdf tmp. | Imports: pathlib |
| [drivescene_pdf_contact_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_pdf_contact_tmp.py) | Generates, reviews or packages documentation/visual evidence for drivescene pdf contact tmp. | Imports: PIL, csv, fitz, pathlib, shutil |
| [drivescene_prior_video_audit_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_prior_video_audit_tmp.py) | Checks or diagnoses drivescene prior video audit tmp. | Imports: collections, pathlib, re |
| [drivescene_prior_video_fast_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_prior_video_fast_tmp.py) | Supports drivescene prior video fast tmp. | Imports: os, pathlib, re |
| [drivescene_retromedia_inspect2_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_retromedia_inspect2_tmp.py) | Supports drivescene retromedia inspect2 tmp. | File literals: provenance.json, summary.json |
| [drivescene_retromedia_inspect3_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_retromedia_inspect3_tmp.py) | Supports drivescene retromedia inspect3 tmp. | Imports: csv, json, numpy, pathlib |
| [drivescene_retromedia_inspect4_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_retromedia_inspect4_tmp.py) | Supports drivescene retromedia inspect4 tmp. | Imports: json, pathlib |
| [drivescene_retromedia_inspect_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_retromedia_inspect_tmp.py) | Checks or diagnoses drivescene retromedia inspect tmp. | Imports: csv, json, numpy, pathlib |
| [drivescene_retrospective_closeout_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_retrospective_closeout_tmp.py) | Coordinates or preserves drivescene retrospective closeout tmp. | Symbols: read, write, sha; File literals: existing_video_index.csv, inventory.csv, video_manifest.csv, frame_manifest.csv, checkpoint_provenance.json, object_geometry_samples.csv, sparse_lidar_frame_metrics.csv, frame_velo |
| [drivescene_video_idea_tmp.py](../archive/workstation_source/loose_download_scripts/drivescene_video_idea_tmp.py) | Generates, reviews or packages documentation/visual evidence for drivescene video idea tmp. | Imports: pathlib |
| [ds_seg_preview_tmp.py](../archive/workstation_source/loose_download_scripts/ds_seg_preview_tmp.py) | Supports ds seg preview tmp. | Imports: base64, cv2, pathlib |
| [p8_contract_tmp.py](../archive/workstation_source/loose_download_scripts/p8_contract_tmp.py) | Supports p8 contract tmp. | File literals: phase4_split.json, phase4p_frozen_split.json, phase4_crossview_confirmation_split.json, phase4_iteration2_split.json |
| [p8_schema_tmp.py](../archive/workstation_source/loose_download_scripts/p8_schema_tmp.py) | Supports p8 schema tmp. | File literals: trajectory.npz, velocity.npz, train_oof_predictions.npz, development_predictions_194.npz |

[Full source index, including exact paths and static description basis](SOURCE_INDEX.csv).
