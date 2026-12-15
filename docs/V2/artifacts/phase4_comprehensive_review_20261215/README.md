# DriveScene V2 Phase 4: file reference and reproduction map

Author: Michael Arrant. Prepared before PDF; no new inference or training.

The review graphics are static redraws of chat diagrams, not pixel-identical exports. Original experimental plots and actual nuScenes stills are preserved separately. Measured figures read archived CSV/JSON sources; conceptual figures are labeled. Equations are vector/PNG mathematical typesetting plus TeX fragments. No PDF compiled.

## Where to begin

- 01_conceptual_diagrams: standalone illustrations, state estimation, gating, learned association, camera overlap.
- 02_measured_plots: source-driven figures. 04_plot_source_data includes exact inputs and derived tables.
- 03_original_measured_images: actual camera overlays, not generated images.
- 05_equations: PNG/SVG plus equations.tex, indexed by review section.
- 06_file_reference: per-path raw evidence catalog, CSV schemas, graphics and source-code indices, split and disposition manifests.
- 07_source_scripts: source code and exporters.
- 08_original_preserved_graphics: original PNG/SVG graphics, deduplicated by SHA256.

## Raw evidence directory map

- 01_phase4a_smoke: Initial projected reference and detector smoke test.
- 02_phase4b_bytetrack_smoke: ByteTrack smoke baseline and metric checks.
- 03_phase4cdef_smoke: Custom 2D, metric, hybrid and context smoke experiments.
- 04_phase4_development: 806-frame development cache and 13 tracker comparisons.
- 05_phase4g_multicamera: Six-camera feasibility and front/right metric-link pilot.
- 06_phase4_final_holdout: Original frozen 803-frame holdout.
- 07_phase4_iteration2_pilot: Second-iteration supervised association pilot and diagnostics.
- 08_phase4_iteration2_expanded: Expanded single-camera training and development comparisons.
- 09_phase4_iteration2_cross_view: Cross-camera learned experiments.
- 10_phase4_iteration2_runtime_and_provenance: Second-iteration runtime and provenance.
- 11_phase4_iteration3_final: Third-iteration confirmation, final holdout, verification, runtime, handoff and media.

Raw evidence is not duplicated here; original Windows tree and WSL originals remain intact. Existing SHA256 inventories accompany the archives. raw_evidence_file_catalog.csv lists every observed file, purpose, size, format and CSV column sample; repeated per-scene files with identical basename share a sampled header, explicitly marked. Descriptions are filename-based categories, not exhaustive schema definitions. Original RGB datasets and upstream weights remain external dependencies. Off-device backup remains outstanding.

## Key raw file types

- frames.csv: scene/frame keys, camera paths, actual timestamps.
- detections.csv: raw detector outputs and confidence.
- references.csv: projected boxes, instance identity, eligibility.
- detection_labels.csv: join keys into appearance embeddings or supervision.
- training_pairs.csv: supervised pairs; unknown labels excluded from training.
- training_history.csv: epoch losses.
- *_tracks.csv: emitted identity and box coordinates.
- *_states.csv: temporal filter states and covariance snapshots.
- *_costs.csv: association costs and gating.
- *_events.csv: evaluator outcomes and identity-switch records.
- appearance_embeddings.npy: numerical features, row-aligned with detection labels.
- NPZ arrays: compressed tensors, inspect keys and shapes before use.
- *.pt: trained checkpoint, not a dataset.
- summary.json / comparison.csv: aggregate outcomes, not substitutes for raw arrays.
- inventory.csv: file SHA256 and size checks.

## Source-code catalog

- src/v2/archive_phase4_comprehensive_review.py  Mirror evidence, preserve provenance and verify archive: phase4 comprehensive review.  Definitions: sha; write; read; describe; purpose.
- src/v2/archive_phase4_development_and_g.py  Mirror evidence, preserve provenance and verify archive: phase4 development and g. Verify and mirror complete development and exploratory surround evidence. Definitions: sha; read; write; dump; draw; mirror.
- src/v2/archive_phase4_final_holdout.py  Mirror evidence, preserve provenance and verify archive: phase4 final holdout. Phase4 final holdout evidence verification and archival. No inference or tuning. Definitions: sha; read; write; dump.
- src/v2/archive_phase4_iteration2.py  Mirror evidence, preserve provenance and verify archive: phase4 iteration2. Verify and archive completed Phase4 iteration2 pilot/expanded single-camera evidence. Definitions: read; write; dump; sha; audit_events; save; mirror.
- src/v2/archive_phase4_iteration2_cross_view.py  Mirror evidence, preserve provenance and verify archive: phase4 iteration2 cross view. Cross-view and fresh-baseline evidence archive, including actual camera videos. Definitions: read; write; sha; dump; save; color; draw.
- src/v2/archive_phase4_iteration3.py  Mirror evidence, preserve provenance and verify archive: phase4 iteration3. Archive Phase 4 iteration 3; source-driven plots, representative video, hash manifests. Definitions: read; write; dump; sha; group; save.
- src/v2/archive_phase4b.py  Mirror evidence, preserve provenance and verify archive: phase4b.  Definitions: sha; read; write; obj.
- src/v2/archive_phase4cdef_smoke.py  Mirror evidence, preserve provenance and verify archive: phase4cdef smoke. Archive and diagnose Phase4C-F smoke; measured figures/video and exact inputs. Definitions: sha; read; write; trackby.
- src/v2/audit_phase4_iteration2_failures.py  Audit measured data, errors or feasibility: phase4 iteration2 failures. 4H diagnostic audit on iteration-1 development, not the consumed holdout. Definitions: read; write; group; obj.
- src/v2/audit_phase4_iteration2_reliability.py  Audit measured data, errors or feasibility: phase4 iteration2 reliability. Measure training-derived empirical metric error bounds on development cohorts.
- src/v2/audit_phase4g_multicamera.py  Audit measured data, errors or feasibility: phase4g multicamera. Phase4G feasibility: actual six-camera projected reference and timestamps on smoke scenes. Definitions: write.
- src/v2/benchmark_phase4_iteration2_runtime.py  Controlled computational timing: phase4 iteration2 runtime. Controlled cached-input tracker-only CPU benchmark. No model selection. Definitions: read; write; sigma; score; new; run.
- src/v2/benchmark_phase4_iteration3.py  Controlled computational timing: phase4 iteration3.  Definitions: read; write; sha; now; infer; embed.
- src/v2/cache_phase4_crossview_confirmation.py  Cache detector, geometry or appearance inputs: phase4 crossview confirmation. Phase4 development cache: frozen detections, depth, semantics, surface context and projected reference. Definitions: sha; write.
- src/v2/cache_phase4_crossview_confirmation_appearance.py  Cache detector, geometry or appearance inputs: phase4 crossview confirmation appearance. Iteration 2 cache: crop embeddings and supervised diagnostic labels from prior development only. Definitions: read; write; group; obj.
- src/v2/cache_phase4_development.py  Cache detector, geometry or appearance inputs: phase4 development. Phase4 development cache: frozen detections, depth, semantics, surface context and projected reference. Definitions: sha; write.
- src/v2/cache_phase4_geometry_smoke.py  Cache detector, geometry or appearance inputs: phase4 geometry smoke. Frozen Phase 4 geometry and context cache. No holdout reads or model updates. Definitions: read; write; sha.
- src/v2/cache_phase4_iteration2_appearance.py  Cache detector, geometry or appearance inputs: phase4 iteration2 appearance. Iteration 2 cache: crop embeddings and supervised diagnostic labels from prior development only. Definitions: read; write; group; obj.
- src/v2/cache_phase4_iteration2_expanded.py  Cache detector, geometry or appearance inputs: phase4 iteration2 expanded. Phase4 development cache: frozen detections, depth, semantics, surface context and projected reference. Definitions: sha; write.
- src/v2/cache_phase4_iteration2_expanded_appearance.py  Cache detector, geometry or appearance inputs: phase4 iteration2 expanded appearance. Iteration 2 cache: crop embeddings and supervised diagnostic labels from prior development only. Definitions: read; write; group; obj.
- src/v2/cache_phase4_iteration3_final_holdout.py  Cache detector, geometry or appearance inputs: phase4 iteration3 final holdout. Frozen final cohort: RGB detector and appearance embeddings only (no depth needed). Definitions: sha; write.
- src/v2/cache_phase4_smoke_detections.py  Cache detector, geometry or appearance inputs: phase4 smoke detections.  Definitions: sha; load; write; obj.
- src/v2/drivescene_tracker.py  Core tracking implementation: drivescene tracker. DriveScene experimental custom tracking. Classical Kalman state updates; no learned tracker. Definitions: CV; image_z; image_box; image_R; Track; Tracker; selftest.
- src/v2/drivescene_tracker_iteration2.py  Core tracking implementation: drivescene tracker iteration2. Iteration2 tracker extension. Original DS-Track-C source remains frozen. Definitions: Iteration2Tracker.
- src/v2/drivescene_tracker_iteration2_expanded.py  Core tracking implementation: drivescene tracker iteration2 expanded. Iteration2 tracker extension. Original DS-Track-C source remains frozen. Definitions: Iteration2Tracker.
- src/v2/export_phase4_iteration2_planning_graphics.py  Generate explanatory or measured graphics: phase4 iteration2 planning graphics. Static high-resolution redraws of the three approved Phase4 planning cards. Definitions: canvas; box; line; text; save.
- src/v2/export_phase4_planning_graphics.py  Generate explanatory or measured graphics: phase4 planning graphics.  Definitions: camera; mesh.
- src/v2/export_phase4_review_conceptual.py  Generate explanatory or measured graphics: phase4 review conceptual.  Definitions: write; save; canvas; box; arrow; car; road; flow; mlp.
- src/v2/export_phase4_review_measured.py  Generate explanatory or measured graphics: phase4 review measured.  Definitions: write; read; js; save; copy; metricbars; override.
- src/v2/merge_phase4_iteration2_expanded.py  Combine frozen cached input datasets: phase4 iteration2 expanded. Join immutable old and expanded data packets without duplicating dense arrays. Definitions: read; write; sha.
- src/v2/phase4_diagnostic_metrics.py  Diagnostic evaluation and reference matching utilities.. Explicit Phase 4A diagnostic metrics (not official nuScenes or TrackEval HOTA). Definitions: iou; valid; assign; evaluate; synthetic.
- src/v2/prepare_phase4_iteration2_split.py  Prepare split or projected reference: phase4 iteration2 split.  Definitions: key.
- src/v2/prepare_phase4_smoke_reference.py  Prepare split or projected reference: phase4 smoke reference. Phase 4A front-camera projected-reference extraction; never opens holdout. Definitions: csvwrite; project; main.
- src/v2/prepare_phase4_split.py  Prepare split or projected reference: phase4 split.  Definitions: read; key; pick; pack.
- src/v2/run_phase4_crossview_confirmation.py  Execute experiment or evaluation: phase4 crossview confirmation. Bounded supervised front/right cross-view association pilot, log-disjoint train/dev. Definitions: read; write; dump; sha; obj; group; cov; trans; projected; crop_embeddings; obs; right_refs; score.
- src/v2/run_phase4_crossview_handoff_pilot.py  Execute experiment or evaluation: phase4 crossview handoff pilot. Temporal cross-view handoff pilot using cached local tracks and past observations. Definitions: read; write; dump; assign_matrix.
- src/v2/run_phase4_development_comparison.py  Execute experiment or evaluation: phase4 development comparison. Streaming development comparison. Per-scene atomic data packets, then aggregate. Definitions: read; write; dump; sha; obj; group; getR; hota_one; assess; clipped.
- src/v2/run_phase4_final_holdout.py  Execute experiment or evaluation: phase4 final holdout. One-time Phase4 reserved-scene comparison. Frozen 2D candidate; no geometry variants. Definitions: sha; dump; write; obj; independent; compare; aggregate.
- src/v2/run_phase4_gmc_confirmation.py  Execute experiment or evaluation: phase4 gmc confirmation. Phase4 GMC extension: predeclared development tests, no sealed holdout. Definitions: read; write; dump; group; obj; sha; mask; motion; warp; GMCTracker; aggregate.
- src/v2/run_phase4_gmc_development.py  Execute experiment or evaluation: phase4 gmc development. Phase4 GMC extension: predeclared development tests, no sealed holdout. Definitions: read; write; dump; group; obj; sha; mask; motion; warp; GMCTracker; aggregate.
- src/v2/run_phase4_iteration2_cadence.py  Execute experiment or evaluation: phase4 iteration2 cadence. 4M cadence comparison on previously used mini; shared keyframe detections and references. Definitions: read; write; group; obj; assess.
- src/v2/run_phase4_iteration2_cadence_all_mini.py  Execute experiment or evaluation: phase4 iteration2 cadence all mini. 4M cadence comparison on previously used mini; shared keyframe detections and references. Definitions: read; write; group; obj; assess.
- src/v2/run_phase4_iteration2_cross_camera.py  Execute experiment or evaluation: phase4 iteration2 cross camera. 4N exploratory cross-camera appearance association on the existing two-view pilot. Definitions: read; write.
- src/v2/run_phase4_iteration2_cross_view_learned.py  Execute experiment or evaluation: phase4 iteration2 cross view learned. Bounded supervised front/right cross-view association pilot, log-disjoint train/dev. Definitions: read; write; dump; sha; obj; group; cov; trans; projected; crop_embeddings; obs; right_refs; score.
- src/v2/run_phase4_iteration2_fresh_baselines.py  Execute experiment or evaluation: phase4 iteration2 fresh baselines. Stronger public tracker baselines on same frozen development inputs. Definitions: read; write; group; obj.
- src/v2/run_phase4_iteration2_stronger_baselines.py  Execute experiment or evaluation: phase4 iteration2 stronger baselines. Stronger public tracker baselines on same frozen development inputs. Definitions: read; write; group; obj.
- src/v2/run_phase4_iteration3_final_baselines.py  Execute experiment or evaluation: phase4 iteration3 final baselines. Stronger public tracker baselines on same frozen development inputs. Definitions: read; write; group; obj.
- src/v2/run_phase4_iteration3_final_holdout.py  Execute experiment or evaluation: phase4 iteration3 final holdout. Phase4 GMC extension: predeclared development tests, no sealed holdout. Definitions: read; write; dump; group; obj; sha; mask; motion; warp; GMCTracker; aggregate.
- src/v2/run_phase4_ranking_development.py  Execute experiment or evaluation: phase4 ranking development. Train and evaluate within-track ranking loss on fixed expanded labels. Definitions: read; write; dump; group; obj; sigma; aggregate.
- src/v2/run_phase4b_bytetrack_smoke.py  Execute experiment or evaluation: phase4b bytetrack smoke.  Definitions: read; write; obj; standard; o; f; compare.
- src/v2/run_phase4cdef_smoke.py  Execute experiment or evaluation: phase4cdef smoke. Compare custom architectures on frozen smoke inputs. No model tuning or holdout. Definitions: read; write; sha; obj; getR; hota; assess.
- src/v2/run_phase4g_front_right_pilot.py  Execute experiment or evaluation: phase4g front right pilot. Exploratory two-camera association and online ID linking on smoke scenes. Definitions: read; write; sha; cov; trans; to_obs; projected; Linker.
- src/v2/select_phase4_final_candidate.py  Apply frozen architecture-selection rule: phase4 final candidate.  Definitions: sha.
- src/v2/train_phase4_iteration2_association.py  Supervised model training and online evaluation: phase4 iteration2 association. Iteration2 supervised association pilot using only pre-existing development scenes. Definitions: read; write; dump; group; obj; sigma; scores; assess.
- src/v2/train_phase4_iteration2_expanded.py  Supervised model training and online evaluation: phase4 iteration2 expanded. Iteration2 supervised association pilot using only pre-existing development scenes. Definitions: read; write; dump; group; obj; sigma; scores; assess; online; qualifies.
- src/v2/verify_phase4_iteration2_fresh_metrics.py  Independently check metrics, hashes or evidence: phase4 iteration2 fresh metrics. Independent motmetrics cross-check of the fresh development confirmation. Definitions: read; group; obj.
- src/v2/verify_phase4_iteration3.py  Independently check metrics, hashes or evidence: phase4 iteration3.  Definitions: read; write; sha; group; obj.
- src/v2/verify_phase4a_smoke.py  Independently check metrics, hashes or evidence: phase4a smoke.  Definitions: sha; read; write; obj.

## Reproduction and interpretation

Use frozen cached observations and source scripts. Never treat consumed final holdouts as tuning data. The projected reference is an approximate class-compatible 2D cuboid projection, not official nuScenes 3D MOT. Unknown/unverified matches are not automatically incorrect. DS-Track-A and DS-Track-X were validated separately. No reinforcement learning was performed. No full-dataset training or Phase 5 work started.

## Training scope

26 training scenes (1,046 keyframes), 9,982 single-camera pairs; 525 development pairs. Ranking: same labels plus 2,749 within-track comparisons. Cross-camera 8 train scenes (321 keyframes), 613 pairs, 70 positive; handoff 345 pairs, 33 positive. Scenes are not counts of exported videos. The whole 850-scene set was not used. Preserve new recording-log-disjoint evaluation data before any expansion.

## Standalone guide requirements

Define symbols, dimensions, units and assumptions before equations. Distinguish camera, ego and global coordinates. Explain detection vs tracking, association, supervised vs reinforcement learning, model training scope, negative results, validation and all limitations. Include actual good/typical/poor nuScenes stills and original training curves. Include all conceptual diagrams and measured plot groups; keep original visual archive even if duplicate versions are consolidated in guide. Include source-code/file appendix and author/link footer consistent with previous phases. No PDF until user approval.

## Supplementary figure QA

The shared-camera actor and MLP diagrams were visually inspected and refined; supplemental scene-allocation, three-cohort HOTA and conditional shared-ID grid plots were added. Source files and full-precision plotted data are retained. All review illustrations are static redraws rather than exact UI exports.
