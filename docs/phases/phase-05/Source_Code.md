# Phase 5 — Source code and configuration

[Phase guide](README.md) · [All phase code](../../../SOURCE_CODE.md) · [Data and results](Data_and_Results.md) · [Editable reports](Report_Source.md)

## How these files fit together

Construct BEV and actor memory pilots; evaluate retention, unsupported emissions and delayed recovery; prepare and train learned gates; compare against frozen alternatives on the sealed cohort.

The roles below are an index, not an execution order. Start with the research guide and frozen protocols. Scripts marked historical are experiments or utilities, not necessarily retained candidates. Descriptions come from module docstrings where available, otherwise from filenames and source structure; file literals are not guaranteed outputs.


## Training / adaptation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase5_prepare_learned_train.py](../../../src/v2/phase5_prepare_learned_train.py) | Phase5G training-only replay. Keep candidates and reference labels separately. No test. Reuse the frozen development evaluator functions without its top-level run. | File literals: provenance.json, summary.json, phase5_frozen_split.json, phase5_learned_protocol.json, phase5_development_protocol.json |
| [phase5_train_learned_gate.py](../../../src/v2/phase5_train_learned_gate.py) | Train and score causal persistence gates. No test access. Training features contain no reference-derived variables; labels separate. | Symbols: num, box, conf, raw, feat; File literals: train_features.npz, development_features.npz, train_index.csv, development_index.csv, feature_schema.json, normalization.npz, split_summary.json, development_scores.csv, comparison |

## Input and split preparation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [cache_phase5_sealed_test.py](../../../src/v2/cache_phase5_sealed_test.py) | Compact resumable front-camera cache. Independent test only, after frozen model selection. Depth tensors used in memory and discarded; retain exact metric observations and frozen RGB embeddings. | Symbols: sha, write, dump; CLI: --cohort; File literals: provenance.json, appearance_embeddings.npy, frame_geometry.json, summary.json, _summary.json, phase4p_frozen_split.json, phase4_detector_smoke.json, phase5_frozen_split.json, phase |

## Experiment execution / inference

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase5_actor_development.py](../../../src/v2/phase5_actor_development.py) | Phase5 development evaluation of persistence. No test. Uses frozen DS-A. All annotation association and support labels are computed after predictions. | Symbols: present, match, endpoint, eval_variant; File literals: scene_metrics.csv, reacquisition_endpoints.csv, comparison.csv, summary.json, phase5_frozen_split.json, phase5_development_protocol.json, motion.csv |
| [phase5_actor_pilot.py](../../../src/v2/phase5_actor_pilot.py) | Phase 5A-D/F pilot: frozen front-camera DS-A replay and actor-memory comparison. References are not passed to tracker or memory. No test access. Stationary global surface proxy, not a centroid or learned world model. | Symbols: read, dump, write, sha, group; CLI: --cohort; File literals: selftest.json, radial_proxy.json, radial_proxy_residuals.csv, scene_metrics.csv, summary.json, appearance_embeddings.npy, frames.csv, phase5_frozen_split.json, detections.csv, refe |
| [phase5_bev_pilot.py](../../../src/v2/phase5_bev_pilot.py) | Phase 5B/E integration pilot: frozen Phase3 observed grid + separate actor hypotheses. No test. Recompute exact Phase3 candidate with its own frozen detector threshold; do not overwrite observed occupancy with persistent hypotheses. | File literals: provenance.json, actor_grid_agreement.csv, summary.json, phase5_frozen_split.json, phase4p_frozen_split.json, phase4_detector_smoke.json, actors_gap0.csv |

## Evaluation / statistics

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase5_bev_sealed_test.py](../../../src/v2/phase5_bev_sealed_test.py) | Phase 5B/E sealed test integration: frozen Phase3 observed grid + separate actor hypotheses. Frozen test only after selection. Recompute exact Phase3 candidate with its own frozen detector threshold; do not overwrite observed occupancy with persistent hypothe… | File literals: provenance.json, actor_grid_agreement.csv, summary.json, phase5_frozen_test_selection.json, phase5_frozen_split.json, phase4p_frozen_split.json, phase4_detector_smoke.json, actors_ |
| [phase5_evaluate_sealed_test.py](../../../src/v2/phase5_evaluate_sealed_test.py) | Phase5 sealed test scoring. No training or threshold changes. Evaluate only the frozen MLP threshold and declared fixed-memory comparators. | Symbols: score, summarize_rows, aggregate; File literals: normalization.npz, development_scores.csv, provenance.json, scene_metrics.csv, reacquisition_endpoints.csv, delayed_reacquisition.csv, learned_scores.csv, comparison.csv, summary.j |

## Diagnostics / validation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [audit_phase5_final.py](../../../src/v2/audit_phase5_final.py) | Independent saved-output consistency audit for the frozen Phase5 test. Reconstruct actor coverage, selection, BEV overlays and sparse-reference counts. Not a reimplementation of detection, association, reference projection or training. | Symbols: read, write, sha, dump, normalize; File literals: learned_scores.csv, verified_actor_scene_metrics.csv, verified_comparison.csv, verified_grid_agreement.csv, sparse_grid_counts.csv, delayed_recovery.csv, summary.json, actor_grid_a |

## Report and figure generation

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [export_phase5_approved_study_guide.py](../../../src/v2/export_phase5_approved_study_guide.py) | Final approved Phase5 technical guide. Include every required saved asset. Uses the same renderer as Phase3, not the withdrawn guide. | Symbols: read, js, sha, dump, write; File literals: DriveScene_V2_Phase5_Technical_Study_Guide.pdf, measured_examples_index.csv, source_photo_manifest.csv, selected_scenes.csv, candidate.pdf, _raw.jpg, pdf_inclusion_checklist.csv, g |
| [export_phase5_chat_review.py](../../../src/v2/export_phase5_chat_review.py) | Save the Phase 5 chat review as reproducible static redraws, no PDF. All numbered figures, additional visual blocks, tables and equations are indexed. Original interactive chat pixel rendering is unavailable; preserve content and source values. | Symbols: read, js, dump, write, sha; File literals: comparison.csv, split_summary.json, learned_scores.csv, verified_comparison.csv, summary.json, selected_scenes.csv, classification_metrics.json, scene_metrics.csv, feature_schema.j |
| [export_phase5_equations.py](../../../src/v2/export_phase5_equations.py) | Generates, reviews or packages documentation/visual evidence for export phase5 equations. | Symbols: sha; File literals: summary.json, equation_index.csv |
| [export_phase5_review_graphics.py](../../../src/v2/export_phase5_review_graphics.py) | Phase5 closeout figures, source tables, and measured camera/BEV examples. All quantitative figures consume persisted raw tables. No model tuning. | Symbols: read, write, sha, save, text; File literals: comparison.csv, verified_comparison.csv, reacquisition_summary.csv, delayed_recovery.csv, extent_class_summary.csv, verified_actor_scene_metrics.csv, measured_examples_index.csv, p |
| [finalize_phase5_chat_review.py](../../../src/v2/finalize_phase5_chat_review.py) | Generates, reviews or packages documentation/visual evidence for finalize phase5 chat review. | Symbols: sha, write; File literals: review_asset_manifest.csv, pdf_inclusion_checklist.csv, summary.json, inventory.csv, chat_review_prior_guides_manifest.json, review_asset_manifest.json |
| [qa_phase5_chat_review.py](../../../src/v2/qa_phase5_chat_review.py) | Generates, reviews or packages documentation/visual evidence for qa phase5 chat review. | Symbols: save, sha; File literals: inventory.csv |

## Orchestration / retention

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [archive_phase5_closeout.py](../../../src/v2/archive_phase5_closeout.py) | Archive Phase5 evidence; preserve all existing phase archives. | Symbols: sha, dump, mirror; File literals: summary.json, closeout_metadata.json, archive_summary.json, comparison.csv, delayed_reacquisition.csv, verified_comparison.csv, sparse_grid_counts.csv, delayed_recovery.csv, reused |

## Configuration

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase5_development_protocol.json](../../../configs/v2/phase5_development_protocol.json) | Defines settings and frozen protocol for phase5 development protocol. | Keys: scope, radial_proxy_sha, pilot_summary_sha, split_sha, source_sha |
| [phase5_frozen_split.json](../../../configs/v2/phase5_frozen_split.json) | Defines settings and frozen protocol for phase5 frozen split. | Keys: scope, seed, train, development, test |
| [phase5_frozen_test_selection.json](../../../configs/v2/phase5_frozen_test_selection.json) | Defines settings and frozen protocol for phase5 frozen test selection. | Keys: scope, split_sha, protocol_sha, development_selection_sha, radial_proxy_sha |
| [phase5_learned_protocol.json](../../../configs/v2/phase5_learned_protocol.json) | Defines settings and frozen protocol for phase5 learned protocol. | Keys: scope, labels, features, models, thresholds |
| [phase5_research_disposition.json](../../../configs/v2/phase5_research_disposition.json) | Defines settings and frozen protocol for phase5 research disposition. | Keys: selected, threshold, selection_sha, test_audit_sha, point_estimate_gate_pass |

## Other / shared

| File | Why it exists | Source interface / numerical or figure references |
|---|---|---|
| [phase5_extent_recovery_dev.py](../../../src/v2/phase5_extent_recovery_dev.py) | Delayed endpoint recovery and observed image-plane extent proxy diagnostics. Development only. Does not infer physical extent or change tracker behavior. | File literals: delayed_reacquisition.csv, image_plane_extent_proxy.csv, reacquisition_summary.csv, extent_class_summary.csv, summary.json, phase5_frozen_split.json |

## Historical workstation versions

These are not the canonical run entry points. They are preserved for traceability, debugging and recovery.

| File | Why it exists | Source interface / references |
|---|---|---|
| [equations.tex](../../../archive/workstation_source/DriveScene_Phase5_Review_Graphics/equations/equations.tex) | Backproject the measured image point; surface proxy, not centroid. Camera to ego to global with supplied dataset poses. Current ego-relative representation; stationary global proxy. Actual seconds, not frame count. Fixed lifetime for missing actors. Current o… | See source |

## Common helpers

[Shared source and configuration](../../../SOURCE_CODE.md#shared-and-unclassified-helpers).
