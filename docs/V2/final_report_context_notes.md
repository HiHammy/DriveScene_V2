# Things That Must Be Explicit in the Final LaTeX Report

This document is a scratchpad for important project context that may feel obvious during development but MUST be stated explicitly in the final DriveScene V2 report.

The purpose is to prevent the final report from assuming that the reader already understands how the individual phases relate to one another.

---

## 1. DriveScene V2 Is One Integrated System, Not Twelve Independent Mini-Projects

The V2 phases are organized sequentially for engineering and experimental clarity, but they are not intended to remain isolated modules.

Each phase contributes information that is consumed by later phases.

A useful high-level representation is:

    Driving video
        |
        v
    Phase 1
    Lane / road perception
        |
        v
    Phase 2
    Metric geometry / depth
        |
        v
    Phase 3
    Occupancy / free space
        |
        v
    Phase 4
    Temporal object tracking
        |
        v
    Phase 5
    Persistent world model
        |
        +-----------------------------+
        |                             |
        | lanes / road geometry       |
        | free space / occupancy      |
        | persistent object IDs       |
        | metric object positions     |
        | temporal history            |
        +-----------------------------+
        |
        v
    Phase 6
    Motion-state estimation
        |
        v
    Phase 7
    Trajectory prediction
        |
        v
    Phase 8
    Uncertainty / path conflict
        |
        v
    Integrated scene understanding

The final system should answer increasingly sophisticated questions:

    What is around the vehicle?

    Where is it in the scene?

    Which observations correspond to the same physical object over time?

    How is each object moving?

    Where is each object likely to move next?

    How uncertain are those predictions?

    Could another object's future motion conflict with the ego vehicle?

---

## 2. Phase 5 Is a Major Integration Point

The persistent world model is one of the major architectural "glue" stages of V2.

Earlier phases produce measurements or interpretations.

Phase 5 begins combining those outputs into persistent scene entities.

For example:

    Phase 4:
        Track 17 is the same vehicle across multiple frames.

    Phase 2:
        Track 17 is approximately 23 m ahead and 2 m left.

    Phase 6:
        Track 17 is moving at approximately 8 m/s.

    Phase 7:
        Track 17 has a predicted future trajectory.

    Phase 8:
        The predicted trajectory has some probability of conflicting
        with the ego vehicle's path.

The reader should therefore understand that metric depth, tracking, motion estimation, trajectory prediction, and uncertainty are not separate demonstrations.

They progressively enrich the same representation of the physical scene.

---

## 3. Early Phases Can Look More Independent Than They Really Are

During development, early phases may appear to be standalone experiments.

Examples include:

    lane-segmentation benchmarks

    coordinate-transform validation

    monocular-depth experiments

    LiDAR-based depth evaluation

These experiments are intentionally isolated while individual components are being validated.

They later become inputs to the integrated temporal system.

The report should distinguish:

    MODULE VALIDATION

from:

    END-TO-END SYSTEM OPERATION

A component being evaluated independently during development does not imply that the final architecture consists of unrelated pipelines.

---

## 4. Phase 2 Depth Is an Example of a Future Dependency

The Phase 2 monocular-depth work should not be presented merely as:

    "Depth Anything V2 was tested on nuScenes."

Its architectural purpose is to provide metric geometric information for later stages.

Eventually an object track may contain information such as:

    Track ID
    semantic class
    image bounding box
    metric XYZ position
    confidence / uncertainty
    velocity
    motion history
    future trajectory

Phase 2 provides part of the metric spatial foundation required for this representation.

nuScenes LiDAR is used as training/evaluation ground truth where appropriate.

LiDAR is NOT intended to become a required inference sensor for the camera-only DriveScene depth module.

This distinction must be explicit.

---

## 5. BDD100K and nuScenes Have Different Roles

The report must explicitly explain why multiple datasets are used.

BDD100K preserves continuity with DriveScene V1 and remains important for:

    object detection
    lane / road perception
    tracking
    failure analysis
    qualitative scene understanding

nuScenes provides information BDD100K does not provide sufficiently for Phase 2:

    calibrated cameras
    known sensor poses
    metric 3D annotations
    LiDAR measurements
    physically meaningful coordinate frames

Therefore nuScenes is an additional metric-geometry validation dataset.

It does NOT replace BDD100K as the overall DriveScene dataset.

This should be made explicit because otherwise a reader may incorrectly conclude that the project switched from BDD100K to nuScenes.

---

## 6. Later Phases Test Interdependencies Between Earlier Components

Phase 11 ablations should not only evaluate isolated components.

Where feasible, they should test cross-module dependencies.

Examples:

    Does poorer metric depth degrade motion-state estimation?

    Does improved tracking reduce velocity-estimation error?

    How sensitive is trajectory prediction to localization error?

    How does uncertainty change when an object is heavily occluded?

    Does occupancy quality affect path-conflict estimation?

These experiments help demonstrate that V2 is a system rather than a collection of unrelated benchmarks.

---

## 7. CARLA Is an End-to-End Validation Opportunity

CARLA should be presented not merely as another dataset.

It provides controlled scenes with known ground truth where multiple components can be evaluated together.

Potential integrated quantities include:

    camera observations
    true object positions
    true ego motion
    object velocities
    trajectories
    occlusions
    interaction scenarios

This makes CARLA particularly useful for validating the behavior of the combined world-model / prediction stack.

---

## 8. Personal Footage Tests Generalization of the Integrated System

Personal driving footage serves a different purpose.

It does not generally provide the same metric ground truth as nuScenes or CARLA.

Instead, it tests whether the completed system behaves sensibly outside the benchmark environments used during development.

This should be described as qualitative/generalization validation unless appropriate calibration and ground truth are available.

---

## 9. The Final Demo Should Visually Communicate Integration

The final V2 demonstration should make the phase relationships visible.

An ideal visualization may progressively show:

    raw camera frame
        +
    lanes / road structure
        +
    drivable or occupied regions
        +
    persistent object IDs
        +
    metric distances / XYZ positions
        +
    motion vectors
        +
    predicted trajectories
        +
    uncertainty
        +
    path-conflict indication

The visual goal should be for a reader or viewer to immediately understand:

    "These modules are contributing to one evolving representation
     of the driving scene."

---

## 10. Final Report Framing

The final report should explicitly state that the V2 phase structure is an ENGINEERING DECOMPOSITION.

It is not the final conceptual architecture.

The phases exist so that individual assumptions, representations, and models can be validated before being connected.

The final architecture is the integrated temporal scene-understanding system produced by combining those components.

A possible final-report section title is:

    System Integration and Phase Interdependencies

Alternative:

    From Modular Perception to Persistent Scene Understanding

This section should appear before the final integrated results so the reader understands why the preceding chapters/modules belong to the same project.

---

## Rule for Future Report Writing

If something seems obvious because it has been discussed repeatedly during development, ask:

    "Would a technically competent reader who has never seen DriveScene
     before know this?"

If the answer is no, state it explicitly in the report.

Do not rely on project history, prior conversations, or implicit AI context to connect important architectural ideas for the reader.


## 11. Phase 1 supplemental classical-lane investigation (2026-12-14)

The isolated OpenCV investigation from Recover V1 Project State is a useful negative result and educational baseline, not a replacement for SegFormer or proof that classical geometry cannot work. Include a concise discussion in the final report: distinguish heuristic acceptance from measured accuracy, do not present unmatched development-subset IoUs as a controlled head-to-head, and explain why oracle masks alone did not solve instance selection / fixed perspective geometry. A future hybrid needs learned evidence, robust association/fitting and appropriate ego-lane ground truth; it is not yet validated. See phase1_project_log.md and artifacts/classical_lane_exploration.md.

## 12. Phase 3 occupied-evidence diagnostic supplement (2026-12-14)

Document the distinction between observed surfaces and full annotation footprints: on 81 development frames, the frozen surface candidate scored 20.76% frame-macro occupied recall, while a privileged idealized cuboid-front-surface ray intersection scored 6.36% and sparse object-associated LiDAR scored 6.82%. These are not comparable deployed predictors or dense truth; ray oracle ignores occlusion, geometry timestamps differ from historical footprint reference, and LiDAR is sparse. The result demonstrates sensitivity of footprint recall to the evidence representation, not that learned depth is superior to ground truth. Report detection coverage (373/802 eligible in-grid actor observations), gate ablations, exact state parity, and the claim boundaries in phase3_project_log.md. No independent holdout retuning. Keep visible surface evidence and estimated actor extent as distinct concepts in later phases.

## Phase 4 experimental outcome (2026-12-15)
Custom timestamp-aware 2D Kalman tracker selected after controlled 13-variant comparison across 20 development scenes (806 frames). Hybrid, metric-only and semantic/occupied-context variants rejected under frozen criteria. Independent 20-scene holdout (803 frames) HOTA 30.74% vs matched-threshold ByteTrack 24.36%, IDF1 36.87% vs27.17%, motmetrics MOTA 4.20% vs3.01%, more unmatched output and higher absolute switches. No official nuScenes MOT claims; projected cuboid diagnostic, not tight visible labels. Cross-camera two-view exploratory results insufficient for full surround adoption. Include detailed architecture rationale and negative outcomes in Phase 4 report. All raw numerical evidence retained, see phase4_project_log.md and artifact manifests. No Phase 5 yet.

## Phase4 iteration2
Trained supervised association MLPs, expanded10507 pairs; fresh development rejected single-camera learned candidate. Higher cadence improves HOTA/IDF1 but MOTA falls. Learned front/right overlap shared41/45, verified41/42,19 unverified, handoffs1/5. Keep original primary, fresh holdout sealed. Report negative findings and runtime caveats.

## Phase 4 final research result
DS-Track-A selected, final 803-frame holdout HOTA37.69%, IDF1 45.46%, MOTA18.27%; BoT-SORT 34.61/41.71/21.86, ByteTrack29.01/31.37/12.04, OC-SORT29.07/31.11/11.42, original filtered34.15/40.06/15.46. All 120 packets audited independently. Report raw-box ablation and negative learned single-camera results, class failures and runtime (17.39 FPS serial on RTX2080 SUPER, excluded components explicit). DS-Track-X learned simultaneous two-view overlap independently confirmed 43/45 conditional shared IDs, handoff not adopted. No official nuScenes MOT or state-of-art claim. Detailed sources in artifacts/phase4_iteration3_20261215. No Phase5.

## Phase 4 comprehensive review asset preservation (2026-12-15)
User reviewed the 37-section chat technical review and approved its direction. Requires a standalone guide for a reader who has not studied Phases 1-3: explain notation, units, assumptions, mathematical symbols and dimensions, architecture selection, comparison and negative outcomes, prior component refresher, supervised vs reinforcement learning distinction, real nuScenes examples. Properly typeset equations; include file reference and source-code appendix. Include all conceptual diagrams, figures, charts and plots, with exact underlying data and source scripts. Especially preserve low/high uncertainty gate, inside/outside gate, front/front-right shared actor and MLP nodes. No new training or PDF initiated; user requested status before PDF.
Review export: 32 conceptual PNG/SVG pairs, 26 new measured PNG/SVG pairs, 38 equation PNG/SVG pairs and reusable LaTeX fragments; 119 unique original image/plot assets including 45 measured JPG stills (original bytes), 6039 raw evidence paths, 59 source files cataloged. All 449 review bundle files mirrored and SHA256 verified in Windows Downloads/DriveScene_Phase4_Review_Graphics; original numerical archive unchanged. Static redraws are not pixel-identical exports of chat UI. Chart inputs load saved original CSV/JSON data; conceptual examples separately labeled. Raw evidence catalog uses sampled same-name CSV schemas, not exhaustive per-file field semantics. Original data/weights remain external; local archive not independent backup.
Training verified from exact split configs: single-camera 26 train scenes/1046 keyframes, 9982 pairs; 525 development pairs; ranking uses 2749 within-track comparisons; cross-view 8 train scenes/321 keyframes,613 pairs/70 positives; handoff345 pairs/33 positives. Whole 850-scene dataset not used. No RL performed. Larger training is a possible future experiment only, with newly sealed recording-log-disjoint evaluation data. No Phase 5.

2026-12-15: User requested larger eligible nuScenes dataset experiment and analysis before Phase 4 PDF. Preserve current 449-file review archive (reverified) and all small-data results. Record scaling rationale, protect independent holdouts, compare on a common newly reserved cohort, and document negative results. Metadata-only preliminary audit and proposed protocol: docs/V2/phase4_dataset_scaleup_plan.md and artifacts/phase4_comprehensive_review_20261215/scaleup_availability_audit.json. No training/inference or final split started; PDF deferred.

2026-12-15 Phase 4P complete as research experiment. Expanded 257/55/46 train/dev/test scenes; 24 learned runs. Independent audit: 552 single-camera HOTA packets and 506 cross-camera count packets reproduced; 52 per-scene MOT field differences, independent motmetrics small full 115 switches vs DS-A 216, HOTA +0.8024 pp (<1 pp gate), 5-log bootstrap CI [-0.0038969,0.0251182]. Larger overlap 247/360 shared but 4 duplicates; handoff 10/28, verified precision 76.09%, 12 duplicates. No promotion; DS-A and prior narrow DS-X retained with explicit 4P limitations. No test tuning. Original 14.72 GB archive unchanged. New 4P evidence Windows folder 12_phase4p_dataset_scaling, 4723 files / 714069853 bytes SHA256 verified; local mirror only, external backup outstanding.

2026-12-15 Phase 4 study guide complete: 96 pages, 198 distinct visual assets, 38 equations, 55 actual camera stills, 30,068,531 bytes; final PDF SHA256 ae2ffb92594eaf94b32e9223c42413df4ab64b70c51fb448cae86339fe3c9277. Revised equation size checked; generated PDF and Windows mirror identical. All page layouts, searchable text and GitHub footer links checked by exporter; sampled visual render checked. Source exporter preserved. PDF local path: /mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase4_Technical_Study_Guide.pdf. No Phase 5 work or public push; off-device backup and user technical study remain outstanding.

## Phase5H final research disposition
Frozen MLP relevance gate, threshold 0.2, passes held-out point-estimate criteria: 1401/1505 supported emissions retained (93.0897%), annotation absent plus unanchored emissions 2558 to1850 (27.6779% reduction), outside projection 1794 to672, AUC .911077, AP .887876. 25 scene-specific held-out scenes, 1000 keyframes, 5 previously exposed project logs. Bootstrap CIs retention [86.40,96.18]% and reduction [12.99,34.34]% cross required gates. Select for research integration, not proven robust or calibrated. No alternative threshold testing. All observed 9129 outputs exact parity, zero duplicate per frame IDs; does not solve cross-track identity or long-gap reassignment. Audit 500 scene/scenario/variant packets, 5857 score decisions, 1500 hashed shard files, 1000 grids; consistency audit, not independent re-inference or ground-truth reconstruction. BEV point layers separate from observed occupancy, 717 hypothesis cells, 108 ref occupied,12 ref free,597 unknown. No dense truth or persistent static free-space map claimed. Physical extent proxy not promoted. Original pilot/test BEV stills lateral axis display reversed; curated examples correct this without altering underlying data. No Phase6 implementation.

Raw evidence and review graphics hash-verified local Windows mirrors; see phase5_project_log.md. V3 research direction saved separately.

2026-12-15: User rejected premature PDF creation because required review-first workflow was skipped. Guide and guide-specific output directories removed from WSL and Windows, tracked guide commit reverted. Original Phase5 experiments, measured plots, equations, camera frames, videos, raw tables, checkpoints and verified archives retained. REQUIRED sequence: present comprehensive Phase5 technical narrative and visual figures directly in chat; user reviews/requests changes; save approved review visuals with raw source provenance; only after explicit approval generate study-guide PDF. Research experiments complete; technical review pending. No Phase6 started.

2026-12-15: Chat review preservation complete; PDF NOT authorized. 105 required IDs: 29 numbered figures, 16 extra visuals including seven TTL settings, 13 tables, 26 equations, 10 actual camera assets, 11 original supplemental plots. Static content-matched redraws, not original chat pixels. Original 2399 evidence and 91 review files reverified; new collection 270 files, 14445273 bytes, SHA verified on both WSL and Windows. Prior PDFs reopened (31,45,29,96 pages), full text extracted, sample pages inspected, format reference saved. PDF inclusion checklist must record every required ID and page before release. No Phase5 PDF or Phase6. Windows: /mnt/c/Users/Michael/Downloads/DriveScene_Phase5_Review_Graphics/chat_review_collection.

2026-12-15: User explicitly authorized Phase 5 PDF after review, then requested raw non-synthetic nuScenes camera photographs alongside output overlays. Preserved nine additional byte-identical dataset source photos, SHA-256 checked against cached source hashes and original files, under raw_camera_examples; one original source photo already present. Final approved guide: 87 pages, 114 verified inclusions (105 original approved items plus nine raw photos), 24147907 bytes, SHA256 a40194479888246ed467720c272a4787155dc5e519065ca4425e5af7897b02a2. Same Phase 3 renderer and Phases 1-4 layout conventions; all 87 actual PDF pages rasterized, contact sheets and selected enlarged pages inspected; no independent re-inference. Each original visual included, even supplemental plots; page-index appendix and verified CSV. Original review collection and raw evidence unchanged. Windows path: /mnt/c/Users/Michael/Downloads/DriveScene_Phase5_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase5_Technical_Study_Guide.pdf. No Phase 6 work, no push; off-device backup remains outstanding.

Phase6 E/F final audit and disposition: docs/V2/phase6_project_log.md and configs/v2/phase6_research_disposition.json. Phase6G pending.

2026-12-15: Phase6G chat review approved for preservation ONLY. 130 required visual IDs: 53 numbered assets (46 numbered groups), 13 tables, 43 equations, 12 additional camera assets, 9 extra visual blocks. 9 byte-identical raw photos + 9 overlays (6 within numbered figures, 12 supplemental), 3 measured videos. 336 possible slider combinations saved in CSV; default and 3 cases rendered. Original 614 E/F files hash reverified (91,557,275 bytes). New visual collection {'files': 335, 'bytes': 24012221, 'inventory_sha256': '49e58ea7c051215fb358b863cebc007a81ab58339ce907beb6cccefbdbd7907d', 'windows_path': '/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Graphics', 'required_items': 130, 'pdf_created': False}; all WSL/Windows files SHA verified. Static redraws, not original chat pixels; full review section map, LaTeX, CSVs, source scripts, checklist and QA sheets retained. No PDF or Phase7. External backup pending.

2026-12-16: User greenlit Phase6 PDF. Reopened prior Phase1–5 PDFs (31,45,29,96,87 pages); text extracted and first-page layout inspected. Final Phase6 study guide 89 pages, 130/130 verified visual assets (43 equations,13 tables,9 raw photographs,9 overlays), 21463836 bytes, SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e. Same earlier renderer and layout, standalone technical narrative, all actual pages rasterized; eight contact sheets and enlarged representative pages inspected. Final checklist and page index saved. Original evidence and review assets hash-reverified unchanged. Windows: /mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase6_Technical_Study_Guide.pdf. No new experiments, no Phase7, no push, external SSD backup pending. No exhaustive new independent factual audit.


2026-12-16: User explicitly authorized finishing append-only A6 after previous chat timed out. Existing Phase6 89-page guide preserved byte-for-byte in the preappend backup; updated canonical guide is 116 pages (27 appended), with all 89 original pages text-identical and raster-identical at 72 dpi. All 46 registered A6 visual assets and 78 original review inventory hashes verified. 176 total visual items across original and A6 checklists; new pages rendered, representative plots/tables/camera pages inspected. Original Phase6 and Phase7 experiments unchanged; no model promotion/integration, new training, or Phase7 PDF. A6 PDF, standalone appendix, QA checklist, original backup, and plot sources locally retained. Current PDF SHA256 67b97954c5e75e551b933a0575e9490880471196365db11ea0ef1c67b27944a1. Original PDF SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e. Phase7 must be presented in THIS chat as a complete standalone technical review with figures, equations, measured examples, original and expanded results, saved locally with exact inputs before separate explicit PDF approval. User will greenlight the Phase7 chat review; do not start it prematurely. External independent backup remains outstanding.

2026-12-16: User authorized final Phase 7 PDF. Completed 81-page standalone technical study guide with 111 current visual assets (36 properly typeset LaTeX vector equations, 75 source images/tables/plots, F06 archived as superseded by F26). All 658 pre-guide inventory entries verified across Windows/WSL; all 81 pages rendered and visually sampled. All 17 separate videos and raw evidence retained. Final PDF SHA256 6cb9a67a0ab03dacb8af51920fa3a94a71f5f78edaa0ade833f2f6ecd706e475. Windows Downloads/DriveScene_Phase7_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase7_Technical_Study_Guide.pdf. Source/page specification, exact LaTeX, outline reconstruction payload, inclusion checklist and QA summary saved. Original and expanded frozen experimental results unchanged; expanded CV-HGB preferred research candidate, LSTM not promoted. No new training or integration. Phase 7 complete, Phase 8 not started. Retrospective media audit (Phase1 trained segmentation, Phase2 geometry, A6 expanded velocity) deferred until next user-authorized review. No independent full off-device backup verified.


## REQUIRED final presentation topic — Why BDD100K gave way to nuScenes (2026-12-16)

User explicitly requested that the final V2 report, README/presentation and eventual YouTube narrative explain this transition from first principles; do not assume the reader understands camera geometry or dataset selection.

- BDD100K supplied forward-facing vehicle-mounted camera imagery/video and road, lane, object and tracking labels appropriate for V1 and initial V2 Phase 1 semantic perception. It is not simply unlabeled webcam footage, but its standard annotations do not provide the synchronized calibrated multisensor metric 3D reference suite required by later V2 experiments.
- Explain the ambiguity: one RGB pixel gives a viewing ray, not a unique metric 3D point. Camera calibration plus a depth estimate permits metric backprojection, but the estimate has error and must be validated.
- nuScenes supplies six calibrated cameras, LiDAR, radar, timestamps, sensor calibration, ego poses and metric 3D object annotations with instance identities across samples. These enable metric-depth supervision/reference, geometry/occupancy evaluation, ego-motion compensation, cross-camera studies, velocity estimation and future trajectory labels.
- Separate what the dataset contains from what DriveScene actually uses at inference. V2 is primarily CAM_FRONT monocular RGB perception plus calibration and ego-state metadata; LiDAR and 3D annotations are principally supervision/reference for the relevant experiments, not a claim of full online sensor fusion. Phase 4 investigated cross-camera tracking; six cameras do not automatically imply a 3D reconstruction. Later motion/trajectory forecasts are mostly ground-plane 2D in metric coordinates derived from 3D geometry.
- Include a clear dataset comparison table and a conceptual diagram: 2D image -> depth + calibration -> metric 3D points -> BEV -> temporal state/forecast. Explain why this is a change in information and research requirements rather than BDD100K being inherently inferior. Identify the actual dataset used for each phase and distinguish historical results from later recovered-model nuScenes media replays. Cite official dataset publications and exact project protocols during final report preparation.
- Mandatory review item before final publication: verify this rationale appears in the main report and is explained in accessible language in the selected video/presentation outline. No earlier PDF changes or new experiments requested.
