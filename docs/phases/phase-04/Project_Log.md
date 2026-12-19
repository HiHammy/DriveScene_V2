# Phase 4 project journal — Temporal object tracking

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Develop and evaluate a tracker against frozen YOLO input and ByteTrack; establish whether metric and context cues improve temporal association.

**Retrospective disposition.** Original selected custom 2D tracker: reserved benchmark HOTA 0.30736 versus 0.24356 matched-threshold ByteTrack. Metric/hybrid/context variants were rejected at earlier development gates. Later learned association, compensation, cross-camera and larger-data investigations are distinct iterations, not evidence of road-ready tracking.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase4_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-15 — records saved in Git


#### Preserve Phase 4 planning visuals

Revision [95776244](https://github.com/HiHammy/DriveScene_V2/commit/9577624482b1252f44b425cba70da940f37f05f3) · recorded 2026-12-15 09:01:01 -0600.

**Implementation / configuration touched:** [export_phase4_planning_graphics.py](https://github.com/HiHammy/DriveScene_V2/blob/9577624482b1252f44b425cba70da940f37f05f3/src/v2/export_phase4_planning_graphics.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Document Phase 4 architecture rationale and preflight

Revision [c35c8b2f](https://github.com/HiHammy/DriveScene_V2/commit/c35c8b2f6e7fcf562eb92bac16f1996ba0d7fdaf) · recorded 2026-12-15 09:05:11 -0600.


**Supporting historical record:** [phase4_architecture_selection.md](../../V2/phase4_architecture_selection.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/c35c8b2f6e7fcf562eb92bac16f1996ba0d7fdaf/docs/V2/phase4_architecture_selection.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at c35c8b2f</summary>

##### Phase 4 architecture selection and preflight (2026-12-15)

Status: user agrees with hybrid tracker as preferred hypothesis and asks about setup. Planning/preflight only; no tracker implementation, model runs, package installs or new downloads performed here. Phases 1-3 remain closed.

##### Mandatory architecture selection and justification (all future phases)
Every phase must explicitly document the problem, constraints, candidate architectures and literature, expected trade-offs, why the chosen architecture fits our measurements, rejected/deferred alternatives, hypotheses and controlled acceptance tests, and final evidence-driven selection. Record initial assumptions separately from final conclusions.

Include this section in the phase log and eventual technical guide/PDF, following the MetaDrive project architecture-comparison precedent. Do not retroactively edit closed guides without approval. Never call a preferred architecture superior before a controlled comparison.

##### Initial literature scan
- SORT (Bewley et al., 2016), https://arxiv.org/abs/1602.00763 : interpretable 2D Kalman prediction plus assignment; reference for custom 2D baseline.
- Deep SORT (Wojke et al., 2017), https://arxiv.org/abs/1703.07402 : learned appearance association; defer until identity switches under occlusion justify added model complexity.
- ByteTrack (Zhang et al., ECCV 2022), https://arxiv.org/abs/2110.06864 : high/low confidence association and track recovery; compare directly to V1-style baseline.
- AB3DMOT (Weng et al., 2020), https://arxiv.org/abs/2008.08063 : 3D Kalman filtering and Hungarian association; unlike its 3D detections, our monocular inputs are noisy surface observations, not full physical boxes.
- OC-SORT (Cao et al., CVPR 2023), https://arxiv.org/abs/2203.14360 : observation-centric motion handling, relevant to nonlinear motion and missed observations; optional later baseline.
- ByteTrackV2 (2023), https://arxiv.org/abs/2303.15334 : 2D/3D association precedent, not evidence that our hybrid will win.
- CenterTrack (Zhou et al., ECCV 2020), https://arxiv.org/abs/2004.01177 : joint learned detection/tracking, including monocular 3D; defer because changing detector and tracker together confounds isolation.
- nuScenes official tracking protocol https://www.nuscenes.org/tracking and data format https://www.nuscenes.org/data-format : 2 Hz annotated keyframes, 12 Hz cameras, official 3D ground-plane center-distance matching and seven classes. Front-camera visible-surface diagnostics are NOT directly comparable to official all-around 3D centroid tracking metrics.
This is an initial abstract/official-page review, not full-paper implementation review.

##### Proposed architecture and rationale
A: custom 2D tracking (constant velocity Kalman filter, IoU, gating, lifecycle, SciPy assignment) isolates correctness. B: metric-only ground-plane tracking in a stable common coordinate system using Phase 2 measurements and timestamp-dependent motion/ego transforms; isolates geometry. C: hybrid 2D plus metric association, preferred hypothesis because image overlap is complementary to depth but monocular depth errors are range-dependent.

Calibrate observation residual distributions using development data, including visible-surface/centroid mismatch and bias; do not set covariance equal to MAE or assume independent 2D/metric errors. Use normalized costs, explicit fallback for missing/unreliable depth, class gating, unmatched handling. Keep Phase 1/3 cues as later soft ablations, not mandatory constraints. No learned tracker training initially.

Cross-camera transfer is optional after controlled single-camera experiments. No claim of novelty over literature.

##### Actual local preflight
- nuScenes mini: 404 keyframes per each of six camera channels; CAM_FRONT 1938 intermediate sweep files; 18,538 annotations and 911 instance tokens across mini; all six camera sweeps present by file count.
- nuScenes trainval: 34,149 keyframes per each of six cameras and LIDAR_TOP; 1,166,187 annotations and 64,386 instance tokens; no sweeps directory in keyframe-only trainval root. These are counts, not full decode/metadata parity audits. 922.33 GB free in WSL filesystem at inspection.
- Existing Phase 2 venv Python 3.10.12, NumPy 1.26.4, SciPy 1.15.3, PyTorch 2.5.0+cu121, torchvision 0.20.0+cu121, nuScenes devkit 1.2.0, OpenCV installed; Ultralytics 8.4.69 cached separately. Base venv has no filterpy, motmetrics, TrackEval, lap or pandas per metadata; actual cache imports and evaluation package compatibility to check before installation. SciPy linear_sum_assignment sufficient for custom matching; no filterpy needed. Use isolated phase4 environment or separately pinned dependency target; do not modify frozen Phase 1-3 environment.
- No additional dataset required to start. Mini for smoke tests and keyframe trainval for controlled benchmark. Use actual timestamps. Reserve Phase 4 final scene split before tuning; exclude any scene used for Phase 4 decisions and disclose prior upstream use (Phase 2/3). For stronger isolation consider untouched trainval scenes, not reuse consumed mini holdout as fresh. Full 12 Hz trainval sweeps only if a later experiment requires it and approved; mini intermediate frames can be explored now but labels at 2 Hz only. File counts do not establish temporal completeness.
- V1 tracking and evaluation scripts exist: src/run_bytetrack_sequence.py, src/evaluate_mot_tracking.py, src/compare_raw_vs_tracked.py, src/build_tracking_sequence_metadata.py. Reuse baseline methodology, not historical BDD scores as direct nuScenes comparison.

##### First gate before implementation/benchmark
Create separate phase4 worktree/branch and frozen config/split; verify frame chronology, camera-file existence, visibility/class mappings and persistent annotation instance IDs; establish 2D projected-reference matching protocol and separate metric surface/center caveats. Freeze and cache raw detections (including low confidence candidates), timestamps, scene IDs, calibration/pose and optional geometry; identical inputs across trackers.

Define per-scene resets, actual dt, track lifecycle, common class coverage, 2D IDF1/HOTA/ID switches and fragmentation with fixed evaluation protocol, plus paired scene comparisons and runtime. Independently verify evaluator with synthetic sequences (crossing, missed detection, ego motion, empty frames). Report detection versus association failure separately. Do not optimize thresholds on final holdout.

Save per-frame detections, tracks, association matrices or sparse candidate costs, reference matches, residuals, covariance/gating and raw CSV/NPZ, plotting code and exact sources. Review small initial gate before scaling. No Phase 4 data generated here.

</details>


#### Freeze Phase 4 scene split before evaluation

Revision [f634f428](https://github.com/HiHammy/DriveScene_V2/commit/f634f428bcd91d2a877d07638dbf1c76b342178b) · recorded 2026-12-15 09:08:57 -0600.

**Implementation / configuration touched:** [phase4_split.json](https://github.com/HiHammy/DriveScene_V2/blob/f634f428bcd91d2a877d07638dbf1c76b342178b/configs/v2/phase4_split.json), [prepare_phase4_split.py](https://github.com/HiHammy/DriveScene_V2/blob/f634f428bcd91d2a877d07638dbf1c76b342178b/src/v2/prepare_phase4_split.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Establish Phase 4A reference and detector smoke gate

Revision [af5ceb04](https://github.com/HiHammy/DriveScene_V2/commit/af5ceb044d8d2e5c1a91bddd163fd72a72946380) · recorded 2026-12-15 09:12:32 -0600.

**Implementation / configuration touched:** [phase4_detector_smoke.json](https://github.com/HiHammy/DriveScene_V2/blob/af5ceb044d8d2e5c1a91bddd163fd72a72946380/configs/v2/phase4_detector_smoke.json), [cache_phase4_smoke_detections.py](https://github.com/HiHammy/DriveScene_V2/blob/af5ceb044d8d2e5c1a91bddd163fd72a72946380/src/v2/cache_phase4_smoke_detections.py), [phase4_diagnostic_metrics.py](https://github.com/HiHammy/DriveScene_V2/blob/af5ceb044d8d2e5c1a91bddd163fd72a72946380/src/v2/phase4_diagnostic_metrics.py), [prepare_phase4_smoke_reference.py](https://github.com/HiHammy/DriveScene_V2/blob/af5ceb044d8d2e5c1a91bddd163fd72a72946380/src/v2/prepare_phase4_smoke_reference.py), [verify_phase4a_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/af5ceb044d8d2e5c1a91bddd163fd72a72946380/src/v2/verify_phase4a_smoke.py).


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 5–5](../../V2/phase4_project_log.md#L5-L5); complete text matched).

User said start after approving hybrid as preferred hypothesis and discussing initial gate. Created [WORKSPACE]/DriveScene-phase4 on phase4-work from c35c8b2; prior phase worktrees unchanged. Frozen split commit f634f42: two previously used mini smoke scenes (81 frames), 20 development trainval scenes (806 frames), 20 reserved holdout trainval scenes (803 frames).

Official validation and all mini scenes excluded from trainval pools; development and holdout selected by deterministic hash from disjoint recording logs without inspecting outcomes. 694 eligible trainval scenes, 50 eligible logs; remaining scenes unassigned. Independence relative to documented project usage, not upstream pretraining. No holdout frames or labels accessed for metrics.


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 7–7](../../V2/phase4_project_log.md#L7-L7); complete text matched).

Reference: original CAM_FRONT keyframes and annotation instance tokens, sample-time cuboids transformed using camera-time pose and calibrated extrinsics; near-plane and convex image clipping, exact class map for six COCO actor categories. Visibility token <2 and clipped min side <12 px marked ignored. Unsupported classes omitted. This is projected cuboid reference, not manual tight 2D boxes or official nuScenes 3D tracking.

Out-of-view annotations excluded. 81/81 decoded; actual dt 0.4-0.6 s; 3,089 annotation observations inspected; 462 eligible, 250 low visibility, 1 small, 2,037 out of view, 339 unsupported; 71 eligible unique scene-scoped identities. Annotation prev/next identity links checked.


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 9–9](../../V2/phase4_project_log.md#L9-L9); complete text matched).

Provisional diagnostic evaluator: class-compatible IoU >=0.5, retain valid immediately preceding matches, max cardinality before total IoU, ignore unmatched same-class overlaps with ignored reference. Scene-scoped identity assignment, diagnostic IDF1, MOTA, switches and fragmentation. Eight synthetic cases passed (perfect, switches, gaps, scene resets, ignored/class mismatch, empty, crossing, ego rigid-transform example).

Four analytical clipping/projection tests passed. Need independent standard metric library validation, HOTA and more difficult tests before comparative claims. No actual tracker yet.


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 11–11](../../V2/phase4_project_log.md#L11-L11); complete text matched).

Frozen detector smoke config: existing YOLOv8m hash matches Phase 3 provenance; Ultralytics 8.4.69, RTX 2080 SUPER, PyTorch 2.5.0 CUDA 12.1. Cache conf=0.10, NMS IoU=.70, imgsz=640, six class IDs 0,1,2,3,5,7, max_det 300, fp32; chosen as provisional Phase 4 cache policy to preserve low confidence detections, not claimed equal to V1 or Phase 3 policy.

81 frames, 983 detection rows, 307 below .25, 346 matched, 116 missed, 594 unmatched nonignored, 43 ignored. Recall 74.89%; matched/(matched+unmatched nonignored)=36.81% at low threshold. Unmatched predictions not necessarily false positives due to incomplete/approximate reference. Do not compare with BDD V1 metrics. GPU smoke loop 3.01s including decoding/overlays; not controlled runtime benchmark.

One initial import failure due to missing yaml from YOLO-only cache resolved using both existing caches; no installation or modification to frozen venv. Shared prior Python environment and cached dependencies read-only for this run; separate package target/environment needed before new installs.


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 13–13](../../V2/phase4_project_log.md#L13-L13); complete text matched).

Raw files: frames.csv, references.csv, detections.csv, frame_geometry.json, detection_frame_counts.csv, detection_match_events.csv (1,099 events), source_image_hashes.csv (81), six real camera overlays, configs and source scripts. Reconstructed all per-frame counts from saved rows; hashes verified Windows mirror. Actual raw camera files retained at original dataset root; not duplicated.

See artifacts/phase4a_smoke_20261215 for summaries and inventory. Local Windows copy Downloads/DriveScene_Phase4_Evidence/01_phase4a_smoke (26 files, 2,387,980 bytes); WSL results/v2/phase4a_smoke. Not off-device backup. No training, no downloads, no Phase 1-3 changes.


**Saved journal entry — 2026-12-15 - Gate 4A: tracking infrastructure and detector smoke test** ([source lines 15–15](../../V2/phase4_project_log.md#L15-L15); complete text matched).

Next: isolate/pin missing ByteTrack and evaluation dependencies; validate diagnostic metrics against standard tools; prepare same-input ByteTrack baseline on smoke data, followed by custom 2D tracker. No metric geometry, semantic/occupancy cues, multi-camera or holdout evaluation yet. Record architecture selection explicitly in future log and PDF.


#### Establish Phase 4B ByteTrack baseline and metric crosscheck

Revision [849b8936](https://github.com/HiHammy/DriveScene_V2/commit/849b8936740d95dc74a991bacf699a3744f0765b) · recorded 2026-12-15 09:20:21 -0600.

**Implementation / configuration touched:** [archive_phase4b.py](https://github.com/HiHammy/DriveScene_V2/blob/849b8936740d95dc74a991bacf699a3744f0765b/src/v2/archive_phase4b.py), [run_phase4b_bytetrack_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/849b8936740d95dc74a991bacf699a3744f0765b/src/v2/run_phase4b_bytetrack_smoke.py).


**Saved journal entry — 2026-12-15 - Gate 4B: ByteTrack smoke baseline and independent metric cross-check** ([source lines 19–19](../../V2/phase4_project_log.md#L19-L19); complete text matched).

User authorized continuation. Installed pinned additional dependencies into .deps-phase4 using pip --no-deps --target; original Phase 2 venv and upstream caches unmodified. Seven analytical tracking cases match motmetrics 1.4.0 on all 13 compared fields; both actual ByteTrack runs match all fields as well, after applying identical diagnostic ignore filtering.

This is independent metric computation on shared projected reference and ignore policy, not official nuScenes or HOTA validation.


**Saved journal entry — 2026-12-15 - Gate 4B: ByteTrack smoke baseline and independent metric cross-check** ([source lines 21–21](../../V2/phase4_project_log.md#L21-L21); complete text matched).

Reused the exact 983 cached YOLO detections across 81 frames without inference. Ultralytics 8.4.69 BYTETracker unmodified, same high=.25, low=.10, new=.25, match=.8 and fuse_score=True. Two predeclared lost buffers: 4 frames (nominal 2 s at 2 Hz, actual dt varies; fixed-step library) and exact library default 30 frames (nominal 15 s). No selection based on smoke results. Library association class-agnostic, evaluation class-compatible.

4-frame: 321 outputs, 60 scene-scoped IDs, 211 TP, 96 unmatched nonignored, 251 FN, 14 ignored, 54 switches, 25 fragments, IDF1=.2782834850, MOTA=.1320346320. Default: 343 outputs, 55 IDs, 227 TP, 102 unmatched nonignored, 235 FN, 14 ignored, 60 switches, 27 fragments, IDF1=.2756005057, MOTA=.1406926407. Neither emitted a detection with confidence below .25 on this smoke cohort. This is an observed result, not a general ByteTrack limitation.

Raw detector at conf .25 matched 332/462 versus 346/462 at .10; tracker output recall 211/462 or 227/462. Reference approximate; no direct comparison to V1 BDD scores. No controlled runtime benchmark. Event counts reconstructed independently from saved event CSVs; source hashes and archive mirror verified.


**Saved journal entry — 2026-12-15 - Gate 4B: ByteTrack smoke baseline and independent metric cross-check** ([source lines 23–23](../../V2/phase4_project_log.md#L23-L23); complete text matched).

Saved all tracks, output-to-detection identifiers, state means and covariance snapshots, match events, source data and scripts, 12 original camera overlays, source-driven PNG/SVG metrics chart, and exact plotting inputs. Association internal costs not instrumented for this unmodified library baseline. 37 files, 6,910,304 bytes, Windows Downloads/DriveScene_Phase4_Evidence/02_phase4b_bytetrack_smoke and WSL results/v2/phase4b_bytetrack_smoke.

User requested saving the Kalman prediction/measurement/update illustration; static single-panel redraw saved as 07_kalman_prediction_measurement_update.png/svg in Windows planning graphics and in this evidence folder. Separately generated dark infographic is a chat attachment, not transferred to Windows; preserve it separately if desired. User prefers less futuristic blue styling for later revisions.

Naming: working name DriveScene Hybrid Tracker / DS-HAT is only a candidate; distinguish own implementation from novel algorithm.


**Saved journal entry — 2026-12-15 - Gate 4B: ByteTrack smoke baseline and independent metric cross-check** ([source lines 25–25](../../V2/phase4_project_log.md#L25-L25); complete text matched).

Next: validate HOTA with standard TrackEval and establish custom 2D Kalman tracker synthetic tests (actual dt, prediction/update, covariance PSD, missing detections, gating, crossing, lifecycle), then compare on identical smoke and development sequences. No holdout, new inference, custom tracker implementation or changes to closed phases in this gate. Do not treat smoke ranking as final.


#### Freeze Phase 4 development comparison criteria before metrics

Revision [67f8f748](https://github.com/HiHammy/DriveScene_V2/commit/67f8f748d27509172a0b1d326013135c6dbd0d56) · recorded 2026-12-15 09:27:51 -0600.

**Implementation / configuration touched:** [phase4_development_experiment.json](https://github.com/HiHammy/DriveScene_V2/blob/67f8f748d27509172a0b1d326013135c6dbd0d56/configs/v2/phase4_development_experiment.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze custom 2D tracker after development selection

Revision [5f2205a9](https://github.com/HiHammy/DriveScene_V2/commit/5f2205a92db3adf51976e31f4d804154c7ec830f) · recorded 2026-12-15 09:34:23 -0600.

**Implementation / configuration touched:** [phase4_final_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/configs/v2/phase4_final_selection.json), [archive_phase4cdef_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/archive_phase4cdef_smoke.py), [audit_phase4g_multicamera.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/audit_phase4g_multicamera.py), [cache_phase4_development.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/cache_phase4_development.py), [cache_phase4_geometry_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/cache_phase4_geometry_smoke.py), [run_phase4_development_comparison.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/run_phase4_development_comparison.py), [run_phase4cdef_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/run_phase4cdef_smoke.py), [run_phase4g_front_right_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/run_phase4g_front_right_pilot.py), [select_phase4_final_candidate.py](https://github.com/HiHammy/DriveScene_V2/blob/5f2205a92db3adf51976e31f4d804154c7ec830f/src/v2/select_phase4_final_candidate.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze final holdout evaluation before opening reserved scenes

Revision [54d76b5b](https://github.com/HiHammy/DriveScene_V2/commit/54d76b5ba493baf9a66fc21501f196ccbcef0ab6) · recorded 2026-12-15 09:35:14 -0600.

**Implementation / configuration touched:** [run_phase4_final_holdout.py](https://github.com/HiHammy/DriveScene_V2/blob/54d76b5ba493baf9a66fc21501f196ccbcef0ab6/src/v2/run_phase4_final_holdout.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Complete Phase 4 experiments and preserve evidence

Revision [bab0c024](https://github.com/HiHammy/DriveScene_V2/commit/bab0c024a277f837ba9587b6270c1b4d7c04362a) · recorded 2026-12-15 09:40:13 -0600.

**Implementation / configuration touched:** [archive_phase4_development_and_g.py](https://github.com/HiHammy/DriveScene_V2/blob/bab0c024a277f837ba9587b6270c1b4d7c04362a/src/v2/archive_phase4_development_and_g.py), [archive_phase4_final_holdout.py](https://github.com/HiHammy/DriveScene_V2/blob/bab0c024a277f837ba9587b6270c1b4d7c04362a/src/v2/archive_phase4_final_holdout.py).


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 29–29](../../V2/phase4_project_log.md#L29-L29); complete text matched).

User explicitly authorized all dependent Gates 4C, 4D, 4E, 4F and 4G without repeated approval requests. No Phase 5 implementation. All work in separate phase4-work tree. No neural network weights changed or training performed; actual state estimation and parameter selection are classical/data-driven. Do not call this a novel algorithm relative to the literature.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 31–31](../../V2/phase4_project_log.md#L31-L31); complete text matched).

4C: Implemented custom NumPy/SciPy constant-velocity Kalman filters (image cx/cy/log w/log h plus velocities; optional metric ground-plane XY plus velocities) with actual camera timestamp dt, acceleration-driven Q, image measurement scale-dependent R, Joseph-form covariance update and PSD checks.

Class gating, high/low confidence passes, max-cardinality assignment with explicit dummy rows/cols, 2-hit consecutive confirmation except first-frame seeds, 2-second expiration and confirmed matched output. Ten custom mathematical/behavioral tests passed. TrackEval 1.0.0 HOTA installed in isolated .deps-phase4; known perfect/split-identity tests passed.

Optional BURST dataset import warns missing tabulate, unrelated HOTA ran successfully; do not claim all TrackEval datasets tested.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 33–33](../../V2/phase4_project_log.md#L33-L33); complete text matched).

4D: RGB geometry uses frozen Phase2 depth checkpoint SHA f628a4e... and Phase1 recovered segmentation SHA 6d83858a...; no reference used in observations. Smoke 81 frames, 983 detection rows, 982 valid metric measurements.

Phase2 original 336 internal-validation object residual records (oracle image regions, center target) binned by predicted Z, regularized uncentered camera XYZ second moment with 15 pooled pseudo-counts plus diagonal floors, rotated to global XY. This is a covariance proxy retaining bias and surface/center mismatch, not calibrated Gaussian likelihood. Metric-only falls back to 2D for missing metric.

Hybrid alpha=.6 combines normalized image and metric costs; potential correlation not modeled. 4F soft attenuation based on semantic road fraction and/or occupied-surface support, not full occupancy integration or certified free space.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 35–35](../../V2/phase4_project_log.md#L35-L35); complete text matched).

Smoke 81 frames: ByteTrack 4-frame HOTA .24670 IDF1 .27828 MOTA .13203; custom2D .33206/.41461/.01082; metric .28800/.32718/-.46753; hybrid .34607/.43972/-.17749 (28 switches vs ByteTrack 54); semantic .33121/.41519/-.22511; surface .34728/.44306/-.16883; both .32810/.40889/-.21861.

Hybrid emits 360 unmatched nonignored outputs: 318 originated from raw unmatched detections, 57 low confidence (overlapping categories), 31 raw-box matched then filtered-box unmatched. These are matching statuses against approximate projected refs, not exact causal or false-positive truth. No selection from smoke. Raw/filtered output ablation recorded.

All 146 smoke files (420,597,482 bytes) mirrored and hash-verified, 81 actual dense depth/semantic/surface NPZ arrays, all raw costs, states, event traces, uncertainty source, 81-frame comparison video and six measured stills.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 37–37](../../V2/phase4_project_log.md#L37-L37); complete text matched).

Development: predeclared experiment matrix and acceptance rules committed 67f8f74 before development metrics. 20 frozen trainval dev scenes, 806 keyframes, 7,370 detections, 4,545 projected reference rows, 3,768 eligible, 7,343 valid depth observations. All 806 full-resolution depth/semantic/surface NPZs retained.

Scene-0434 has zero projected refs; initial comparison stopped after eight scenes due missing empty CSV; corrected empty-cohort handling and resumed exact previously completed scene outputs. All 260 scene/configuration packets evaluated (13 variants), including empty scene. Model loader printed initial classifier shape warning before strict recovered checkpoint load; no classifier left untrained.

All NPZ decoded, finite depth and semantic classes verified; all match event counts and detection links reconstructed.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 39–42](../../V2/phase4_project_log.md#L39-L42); complete text matched).

Development filtered HOTA/IDF1/MOTA:
- ByteTrack4 .26590/.3133/.07298, default30 .2638/.3114/.0658, ByteTrack4 high .40 .25703/.30550/.10881.
- custom2D .25 .33982/.42270/-.01354; metric .28497/.32744/-.30600; hybrid .30489/.36163/-.20833; semantic .30641/.36248/-.20117; surface .30644/.36138/-.19904; both .30761/.36223/-.19533; strict hybrid .32792/.40035/-.12314; hybrid output threshold .25 .31495/.37949/-.07749; hybrid high .40 .32206/.38631/.00743; custom2D high .40 .35277/.45158/.16242.
Only custom2D high .40 meets predeclared MOTA/IDF1 and geometry-comparison criteria; highest HOTA. Matched threshold ByteTrack vs selected 2D: 1066 vs1697 TP, 508 vs948 unmatched, 2702 vs2071 FN, 148 vs137 diagnostic switches. Paired scene HOTA diff mean .10049, scene bootstrap 95% [.07113,.13307], 19 wins, 1 tie, 0 losses. Scene bootstrap may be optimistic when scenes share recording logs; not independent cell/frame uncertainty.

Freeze selection commit 5f2205a and holdout evaluation source commit 54d76b5 before opening reserved scenes. Hybrid/metric/context rejected; no forced hybrid adoption. Current 2D result is valuable, Phase2 metric surface uncertainty may be a contributor but no causal proof. No extra training.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 44–44](../../V2/phase4_project_log.md#L44-L44); complete text matched).

4G exploratory audit: 81 keyframes, 486 camera file paths, 1923 projected eligible camera observations, 1567 unique actor-frame records, 351 multiview observations, 116 unique scene-scoped actors spanning views, 24 disjoint consecutive-view transitions. Front-right selected post hoc for largest front overlap (86); front-left 48. Front-right median timestamp delta .008071 s, max .010545 s.

Actual front-right RGB inference 713 detections, 81 depth arrays. Independent local hybrid trackers and online union links; no reference used for linking; evaluation references assigned after outputs. Same actor pair links among accepted metric-only events 9, different 1, unverified 12; accepted 22 of72 proposals; same global ID 11/24 doubly matched actor-view opportunities.

Bidirectional projection accepted15/38, same3, different1, unverified11, same global ID3/24. Zero same-view emitted global ID collisions in audited outputs; not proof against future reactivation collisions. This is a two-camera exploratory pilot, not full six-camera temporal tracker or official HOTA/handoff evaluation. Side-camera uncertainty proxy uncalibrated, visible surfaces differ across views. Full surround not adopted.

All six reference audit data, two-camera local tracks/IDs, candidates, link events, right detections, right depth and timestamps retained. Per-camera internal state/cost traces not saved for this pilot; cross-link costs retained.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 46–47](../../V2/phase4_project_log.md#L46-L47); complete text matched).

Final holdout: 20 reserved recording-log-disjoint scenes, 803 keyframes, 4623 eligible projected references. No geometry variant evaluated on holdout because rejected in dev. Custom 2D high .40 vs ByteTrack4 high .40 identical YOLO input:
HOTA .3073639395 vs .2435620315 (absolute +.06380; relative ~26.2%); IDF1 .3686553874 vs .2716564783; diagnostic MOTA .0417477828 vs .0300670560; motmetrics MOTA .0419640926 vs .0300670560; matched 1811 vs1197; unmatched1427 vs887; missed2812 vs3426; motmetrics switches190 vs171; fragments138 vs122. Recall .39174 vs .25892; absolute tracking performance remains modest.

Higher HOTA in all20 holdout scenes; paired scene macro mean difference .08584, scene bootstrap [.06298,.11482]. Default 0.25 ByteTrack4 HOTA .24905, IDF1 .27670; 30-frame HOTA .24460, IDF1 .27160. All four variants same detections. Independent motmetrics cross-check: IDF1 and TP/FP/FN agree; 3/80 scene/config packets differ by one switch (one also one fragment); both methods preserved, use motmetrics for reported switches/MOTA.

HOTA official TrackEval algorithm on custom class-aware projected reference and shared ignore preprocessing; NOT official nuScenes MOT. Holdout consumed; no parameter adjustment thereafter. Future improvements require fresh sealed scenes. 803 source image hashes, all80 event packets checked. Three representative complete scene comparison MP4s (post hoc good/typical/poor), stills, source charts, CSVs and code archived.

Windows holdout 455 files, 45,261,914 bytes, hash verified. No controlled runtime benchmark. Phase 4 technical study guide/PDF and user review remain separate tasks; no Phase 5 started.


**Saved journal entry — 2026-12-15 - Gates 4C through 4G and final reserved-scene benchmark** ([source lines 49–49](../../V2/phase4_project_log.md#L49-L49); complete text matched).

The main research result is a custom 2D temporal tracker with a measured independent HOTA/IDF1 improvement over ByteTrack. Metric-only, hybrid and contextual architectures are legitimate negative experimental results; no full surround adoption. A production or safety-qualified tracking claim is not supported. See phase4_final_selection.json, phase4_architecture_selection.md and artifacts/phase4_c_to_g_20261215.


**Saved journal entry — Archive completion** ([source lines 52–52](../../V2/phase4_project_log.md#L52-L52); complete text matched).

Development cache/comparison/documentation mirrored and hash verified: 2460 inventoried files, 4,040,716,480 bytes. Multicamera feasibility/pilot: 102 inventoried files, 403,791,462 bytes. All 806 arrays decoded and all 260 development evaluation packets reconciled. Local Windows Phase4 evidence tree now contains 3,230 files totaling 4,920,223,818 bytes before its root totals file.

Raw arrays, CSVs, figures, five comparison videos (one smoke, one two-camera, three final holdout), source inputs and code preserved. No PDF made. Archive manifest and selection rationale committed locally; independent backup remains outstanding.


#### Propose Phase 4 second iteration research roadmap

Revision [22439c95](https://github.com/HiHammy/DriveScene_V2/commit/22439c953031fc9026bf77f0c2c785d100672bed) · recorded 2026-12-15 09:47:55 -0600.


**Supporting historical record:** [phase4_second_iteration_proposal.md](../../V2/phase4_second_iteration_proposal.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/22439c953031fc9026bf77f0c2c785d100672bed/docs/V2/phase4_second_iteration_proposal.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 22439c95</summary>

##### Phase 4 second iteration - proposed research roadmap (2026-12-15)

Status: planning discussion only. User considers closing after 4A-4G premature, wants an exceptional phase including deep learning and asks whether we developed our own algorithm. Existing custom tracker is our implementation of established estimation/association techniques, not established algorithmic novelty. Preserve original selected 2D checkpoint/config and consumed 803-frame holdout results.

Proposed gates (subject to review, not authorized execution):
4H: failure audit and stronger controls: unmatched detector versus tracker boxes, occlusion, class, distance, night, ego motion; compare raw and filtered boxes; synthetic and manually inspected references. Reconcile metric discrepancies and compare OC-SORT / appearance-aware baseline with fixed inputs.
4I: freeze a fresh recording-log-disjoint training/development/holdout split before new experiments, exclude consumed holdout from selection; audit label quality and pair construction. Use persistent instance IDs to label candidate pairs, hard negatives and unmatched options. No reference input at inference.
4J: calibrated metric measurement reliability: matched development residuals, predicted range, detection size, surface/centroid mismatch, depth spread, bias, empirical coverage and normalized innovation. Oracle geometry diagnostic is privileged, not deployable. Compare selective fusion against 2D and fixed hybrid.
4K: appearance embedding baseline (frozen visual encoder, cosine similarity, track memory), then supervised fine-tune only if useful; identity-disjoint validation and hard negative pairs.
4L: train custom pairwise association MLP from scratch in PyTorch, with motion, appearance, detection confidence, uncertainty and selective geometry features; compare logistic regression, heuristic and MLP, BCE and hard negatives; evaluate online complete tracker, not pair accuracy alone. Hungarian assignment remains external solver.
4M: temporal robustness: missed detections, occlusion recovery, camera motion compensation and optional mini 12 Hz image cadence experiment evaluated on same 2 Hz labels. No large download without measured benefit/approval as applicable. No mandatory LSTM or transformer.
4N: cross-camera association using learned appearance and time-aware shared coordinates; start front/front-right, test overlap and handoff precision/recall, identity conflicts; extend six views only if reliable.
4O: freeze chosen architecture, fresh final holdout and matched-detector comparisons, HOTA/AssA/DetA/IDF1, unmatched outputs, switches, fragments, range/class breakdown, scene/log paired uncertainty and controlled runtime/memory. Document ablations and negative results; visual guide/PDF after chat review. Do not claim novel or safety-qualified tracking, official nuScenes 3D results, or guaranteed improvements.

Research precedents for later full review: Deep SORT https://arxiv.org/abs/1703.07402 ; OC-SORT https://openaccess.thecvf.com/content/CVPR2023/html/Cao_Observation-Centric_SORT_Rethinking_SORT_for_Robust_Multi-Object_Tracking_CVPR_2023_paper.html ; graph-based learned association https://arxiv.org/abs/1907.05315 ; CC-3DT https://proceedings.mlr.press/v205/fischer23a.html .

Architecture rationale, source data, plots, code and reproducibility mandatory. Prioritize 4H-4L; temporal and surround gates conditional on evidence. No new training, installs, inference or data downloads initiated by this plan.

</details>


#### Freeze second iteration log disjoint split

Revision [28ffe425](https://github.com/HiHammy/DriveScene_V2/commit/28ffe4255a548ec08d721f88c93fd4561c2efad5) · recorded 2026-12-15 09:55:08 -0600.

**Implementation / configuration touched:** [phase4_iteration2_split.json](https://github.com/HiHammy/DriveScene_V2/blob/28ffe4255a548ec08d721f88c93fd4561c2efad5/configs/v2/phase4_iteration2_split.json), [prepare_phase4_iteration2_split.py](https://github.com/HiHammy/DriveScene_V2/blob/28ffe4255a548ec08d721f88c93fd4561c2efad5/src/v2/prepare_phase4_iteration2_split.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze expanded iteration2 training and confirmation split

Revision [fd39ed2a](https://github.com/HiHammy/DriveScene_V2/commit/fd39ed2a540e481f0617e28a265d7ece06b2fbbf) · recorded 2026-12-15 10:03:21 -0600.

**Implementation / configuration touched:** [phase4_iteration2_expanded_split.json](https://github.com/HiHammy/DriveScene_V2/blob/fd39ed2a540e481f0617e28a265d7ece06b2fbbf/configs/v2/phase4_iteration2_expanded_split.json), [cache_phase4_iteration2_expanded.py](https://github.com/HiHammy/DriveScene_V2/blob/fd39ed2a540e481f0617e28a265d7ece06b2fbbf/src/v2/cache_phase4_iteration2_expanded.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze expanded training and model selection protocol

Revision [18a44825](https://github.com/HiHammy/DriveScene_V2/commit/18a44825ab0d2008a5604848629339a05dc9ce7f) · recorded 2026-12-15 10:06:21 -0600.

**Implementation / configuration touched:** [phase4_iteration2_expanded_experiment.json](https://github.com/HiHammy/DriveScene_V2/blob/18a44825ab0d2008a5604848629339a05dc9ce7f/configs/v2/phase4_iteration2_expanded_experiment.json), [cache_phase4_iteration2_expanded_appearance.py](https://github.com/HiHammy/DriveScene_V2/blob/18a44825ab0d2008a5604848629339a05dc9ce7f/src/v2/cache_phase4_iteration2_expanded_appearance.py), [train_phase4_iteration2_expanded.py](https://github.com/HiHammy/DriveScene_V2/blob/18a44825ab0d2008a5604848629339a05dc9ce7f/src/v2/train_phase4_iteration2_expanded.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add expanded cache provenance and merge

Revision [46877056](https://github.com/HiHammy/DriveScene_V2/commit/4687705641d1a124f6a0af2fe98fa4d17a1007ff) · recorded 2026-12-15 10:06:37 -0600.

**Implementation / configuration touched:** [merge_phase4_iteration2_expanded.py](https://github.com/HiHammy/DriveScene_V2/blob/4687705641d1a124f6a0af2fe98fa4d17a1007ff/src/v2/merge_phase4_iteration2_expanded.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Prepare full mini camera cadence ablation

Revision [55fd83a1](https://github.com/HiHammy/DriveScene_V2/commit/55fd83a1a31302f251b32474edd2f40a6906de05) · recorded 2026-12-15 10:07:31 -0600.

**Implementation / configuration touched:** [run_phase4_iteration2_cadence_all_mini.py](https://github.com/HiHammy/DriveScene_V2/blob/55fd83a1a31302f251b32474edd2f40a6906de05/src/v2/run_phase4_iteration2_cadence_all_mini.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze learned two camera association pilot

Revision [6db9ea5b](https://github.com/HiHammy/DriveScene_V2/commit/6db9ea5b349cd6ff7a3080d1d408f0fb1739e3de) · recorded 2026-12-15 10:12:00 -0600.

**Implementation / configuration touched:** [phase4_iteration2_crossview_split.json](https://github.com/HiHammy/DriveScene_V2/blob/6db9ea5b349cd6ff7a3080d1d408f0fb1739e3de/configs/v2/phase4_iteration2_crossview_split.json), [run_phase4_iteration2_cross_view_learned.py](https://github.com/HiHammy/DriveScene_V2/blob/6db9ea5b349cd6ff7a3080d1d408f0fb1739e3de/src/v2/run_phase4_iteration2_cross_view_learned.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Complete Phase 4 second iteration research and evidence

Revision [e2af6053](https://github.com/HiHammy/DriveScene_V2/commit/e2af6053f8bb4b12ba4b3457b04dc03d480cded3) · recorded 2026-12-15 10:23:59 -0600.

**Implementation / configuration touched:** [archive_phase4_iteration2.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/archive_phase4_iteration2.py), [archive_phase4_iteration2_cross_view.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/archive_phase4_iteration2_cross_view.py), [audit_phase4_iteration2_failures.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/audit_phase4_iteration2_failures.py), [audit_phase4_iteration2_reliability.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/audit_phase4_iteration2_reliability.py), [benchmark_phase4_iteration2_runtime.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/benchmark_phase4_iteration2_runtime.py), [cache_phase4_iteration2_appearance.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/cache_phase4_iteration2_appearance.py), [export_phase4_iteration2_planning_graphics.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/export_phase4_iteration2_planning_graphics.py), [run_phase4_iteration2_cadence.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/run_phase4_iteration2_cadence.py), [run_phase4_iteration2_cross_camera.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/run_phase4_iteration2_cross_camera.py), [run_phase4_iteration2_fresh_baselines.py](https://github.com/HiHammy/DriveScene_V2/blob/e2af6053f8bb4b12ba4b3457b04dc03d480cded3/src/v2/run_phase4_iteration2_fresh_baselines.py) and 3 more (see revision).


**Saved journal entry — Phase 4 second iteration - 2026-12-15** ([source lines 55–62](../../V2/phase4_project_log.md#L55-L62); complete text matched).

User authorized 4H-4O with approval required for runs expected above 30-40 minutes; conservative threshold 30 minutes. No run approached threshold. Original tracker SHA verified unchanged; original 803-frame holdout consumed previously and untouched. Fresh 20-scene/803-frame holdout remains sealed.
4H: 3768 eligible references; 2351 raw matches, 1697 tracked matches; 2071 misses, 686 despite a raw match, 1385 without one. 948 unmatched tracker outputs, 48 originating from a matched raw detection. Projected reference matching is not proof of causation. Matched-threshold stronger baselines tested: OC-SORT, Deep OC-SORT, BoT-SORT including GMC.

On fresh development HOTA ByteTrack .34180, OC-SORT .35153, Deep OC-SORT .35069, BoT-SORT GMC .40669, DS-C .4156, DS-C raw boxes .4340; no state-of-art claim.
4I/4J/4K: log-disjoint train/old development; frozen ImageNet ResNet18 512-D features, 7370 initial detections, 2938 labeled pairs. Unknown projected-reference matches excluded, not treated as negatives. Logistic and 32/16 MLP variants trained with weighted BCE (scores not calibrated probabilities). Motion/appearance MLP 897 parameters, pilot old-dev accuracy .92, AUC .96168.

Range-conditioned empirical residual bounds evaluated; substantial cohort variation; not calibrated covariance. Selective geometry not promoted.
4L: expanded 1609 frames,17217 detections, 10507 pairs; 9982 training,525 old development. 26 train scenes,6 old dev,8 fresh dev,20 reserved holdout. 31 old-dev variants; motion MLP raw-box candidate HOTA .4455 selected by frozen rule. Fresh dev HOTA .4184 vs classical .4156 and raw .4340; IDF1 .51695 vs .54593/.55362; MOTA .2645 vs .2349/.2518. Failed frozen confirmation gate.

Independent motmetrics cross-check agrees on IDF1 and detection counts with small switch/fragmentation differences retained in JSON. No final holdout opened.
4M: two-scene camera-stream test extended to all ten mini scenes (prior exposure, not independent). At 404 common keyframes HOTA .30507 to .34375, IDF1 .38898 to .43605, MOTA .12920 to .06070, switches182 to152, unmatched658 to1128. Dropped every fifth keyframe test HOTA .23964 to .29106 with intermediate frames; no predicted outputs emitted at dropped keyframes. No full trainval sweeps downloaded.
4N: heuristic appearance pilot reduced observed bad links but reduced coverage. Trained cross-view MLP 13 inputs,32/16 layers, 30 fixed epochs, 613 train pairs (70 positive), 355 dev pairs (45 positive), 8 train/4 log-disjoint dev scenes. Learned .70 accepted61 links, 41 verified correct,1 wrong,19 unverified, shared ID41/45 vs metric-only7/45; verified precision41/42 vs7/14. All variants only1/5 observed disjoint-view handoffs.

Six observed duplicate IDs in metric-only, zero in learned pilot; not proof of future collision freedom. No full surround adoption. Preserve actual videos, stills, embeddings, models, right depth and pair records.
4O: no single-camera learned promotion; promising cross-view pilot needs independent replication and handoff work. Cached-input CPU benchmark 319 frames x3 repeats; median ms classical2.714, learned5.575, ByteTrack.842, OC-SORT1.327. Excludes detector/depth/encoder/render/decode/metrics, trace logging differs. No end-to-end FPS claim. Phase4 remains open for final validation; no Phase5.
All three requested conceptual diagrams saved as exact screenshot crops in chat, separate high-resolution PNG/SVG redraws in Windows planning graphics, and source script. All experiment archives mirrored and verified locally; not an off-device backup. See artifacts/phase4_iteration2_20261215 and Windows evidence folders 07-10. Original RGB stays in datasets with source hashes. Technical guide pending visual review.


#### Freeze independent cross view confirmation before inference

Revision [92f34b16](https://github.com/HiHammy/DriveScene_V2/commit/92f34b165cdcce50ab670eaafdc5190e246037a6) · recorded 2026-12-15 10:24:51 -0600.

**Implementation / configuration touched:** [phase4_crossview_confirmation_split.json](https://github.com/HiHammy/DriveScene_V2/blob/92f34b165cdcce50ab670eaafdc5190e246037a6/configs/v2/phase4_crossview_confirmation_split.json), [cache_phase4_crossview_confirmation.py](https://github.com/HiHammy/DriveScene_V2/blob/92f34b165cdcce50ab670eaafdc5190e246037a6/src/v2/cache_phase4_crossview_confirmation.py), [cache_phase4_crossview_confirmation_appearance.py](https://github.com/HiHammy/DriveScene_V2/blob/92f34b165cdcce50ab670eaafdc5190e246037a6/src/v2/cache_phase4_crossview_confirmation_appearance.py), [run_phase4_crossview_confirmation.py](https://github.com/HiHammy/DriveScene_V2/blob/92f34b165cdcce50ab670eaafdc5190e246037a6/src/v2/run_phase4_crossview_confirmation.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Predeclare camera motion compensation ablation

Revision [63e23d8e](https://github.com/HiHammy/DriveScene_V2/commit/63e23d8e5a716cf4f5370cd60a4a8070fee42705) · recorded 2026-12-15 10:25:47 -0600.

**Implementation / configuration touched:** [phase4_gmc_experiment.json](https://github.com/HiHammy/DriveScene_V2/blob/63e23d8e5a716cf4f5370cd60a4a8070fee42705/configs/v2/phase4_gmc_experiment.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Implement predeclared GMC development ablation

Revision [184b54c2](https://github.com/HiHammy/DriveScene_V2/commit/184b54c2b5138e0af27560203df389b9d0a410c7) · recorded 2026-12-15 10:26:29 -0600.

**Implementation / configuration touched:** [run_phase4_gmc_development.py](https://github.com/HiHammy/DriveScene_V2/blob/184b54c2b5138e0af27560203df389b9d0a410c7/src/v2/run_phase4_gmc_development.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Predeclare within track ranking loss experiment

Revision [7a6e6220](https://github.com/HiHammy/DriveScene_V2/commit/7a6e62204aa339c8545405a47e27435576bee7be) · recorded 2026-12-15 10:27:18 -0600.

**Implementation / configuration touched:** [phase4_ranking_experiment.json](https://github.com/HiHammy/DriveScene_V2/blob/7a6e62204aa339c8545405a47e27435576bee7be/configs/v2/phase4_ranking_experiment.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Implement pairwise ranking loss and online evaluation

Revision [e6fd0d63](https://github.com/HiHammy/DriveScene_V2/commit/e6fd0d6383a2810ecc91b98d83dd11a6139f007d) · recorded 2026-12-15 10:27:55 -0600.

**Implementation / configuration touched:** [run_phase4_ranking_development.py](https://github.com/HiHammy/DriveScene_V2/blob/e6fd0d6383a2810ecc91b98d83dd11a6139f007d/src/v2/run_phase4_ranking_development.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze GMC appearance candidate before independent confirmation

Revision [19341be6](https://github.com/HiHammy/DriveScene_V2/commit/19341be6ae298fe267eb4b26487c875421e9cea2) · recorded 2026-12-15 10:28:48 -0600.

**Implementation / configuration touched:** [phase4_gmc_confirmation.json](https://github.com/HiHammy/DriveScene_V2/blob/19341be6ae298fe267eb4b26487c875421e9cea2/configs/v2/phase4_gmc_confirmation.json), [run_phase4_gmc_confirmation.py](https://github.com/HiHammy/DriveScene_V2/blob/19341be6ae298fe267eb4b26487c875421e9cea2/src/v2/run_phase4_gmc_confirmation.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze confirmed appearance GMC tracker and final benchmark

Revision [8a1733b5](https://github.com/HiHammy/DriveScene_V2/commit/8a1733b52ca7fdcee841fb1670a2b2131da35487) · recorded 2026-12-15 10:29:40 -0600.

**Implementation / configuration touched:** [phase4_iteration3_final_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/8a1733b52ca7fdcee841fb1670a2b2131da35487/configs/v2/phase4_iteration3_final_selection.json), [run_phase4_iteration3_final_baselines.py](https://github.com/HiHammy/DriveScene_V2/blob/8a1733b52ca7fdcee841fb1670a2b2131da35487/src/v2/run_phase4_iteration3_final_baselines.py), [run_phase4_iteration3_final_holdout.py](https://github.com/HiHammy/DriveScene_V2/blob/8a1733b52ca7fdcee841fb1670a2b2131da35487/src/v2/run_phase4_iteration3_final_holdout.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add frozen final holdout RGB and appearance cache

Revision [fab2a1e2](https://github.com/HiHammy/DriveScene_V2/commit/fab2a1e2e6556c5c857ace7e7d801b21236154a6) · recorded 2026-12-15 10:30:08 -0600.

**Implementation / configuration touched:** [cache_phase4_iteration3_final_holdout.py](https://github.com/HiHammy/DriveScene_V2/blob/fab2a1e2e6556c5c857ace7e7d801b21236154a6/src/v2/cache_phase4_iteration3_final_holdout.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Implement past observation cross camera handoff pilot

Revision [0e815fc6](https://github.com/HiHammy/DriveScene_V2/commit/0e815fc618fe7dea6a5575009213ad86da1957bd) · recorded 2026-12-15 10:32:53 -0600.

**Implementation / configuration touched:** [run_phase4_crossview_handoff_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/0e815fc618fe7dea6a5575009213ad86da1957bd/src/v2/run_phase4_crossview_handoff_pilot.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Complete Phase 4 independent verification runtime and evidence archive

Revision [4676c930](https://github.com/HiHammy/DriveScene_V2/commit/4676c930d06b672982e9043dd795b0cb59c39702) · recorded 2026-12-15 11:05:39 -0600.

**Implementation / configuration touched:** [phase4_research_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/4676c930d06b672982e9043dd795b0cb59c39702/configs/v2/phase4_research_disposition.json), [archive_phase4_iteration3.py](https://github.com/HiHammy/DriveScene_V2/blob/4676c930d06b672982e9043dd795b0cb59c39702/src/v2/archive_phase4_iteration3.py), [benchmark_phase4_iteration3.py](https://github.com/HiHammy/DriveScene_V2/blob/4676c930d06b672982e9043dd795b0cb59c39702/src/v2/benchmark_phase4_iteration3.py), [verify_phase4_iteration3.py](https://github.com/HiHammy/DriveScene_V2/blob/4676c930d06b672982e9043dd795b0cb59c39702/src/v2/verify_phase4_iteration3.py).


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 65–65](../../V2/phase4_project_log.md#L65-L65); complete text matched).

User lifted individual runtime approval limit for Phase 4 only. Prior timeout interrupted status delivery, not all computation. WSL recovered without restart; both external baseline and handoff results were present and complete. Original Phase 1-3 worktrees and prior selected tracker preserved.


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 67–67](../../V2/phase4_project_log.md#L67-L67); complete text matched).

4J/4L extension: four BCE/ranking models trained on existing 9982 labeled pairs with 2749 within-track positive-negative ranking examples; no new held-out labels. Best pooled learned candidate HOTA .44719 vs classical raw .43641 but failed the predeclared two-cohort criterion; no learned single-camera promotion.

Sparse optical-flow background camera motion compensation (GMC), RANSAC similarity quality gate and state/covariance warp; appearance cosine features from frozen 512D ResNet18. Development 14 previously inspected scenes: classical raw HOTA/IDF1/MOTA .43641/.55563/.28764, GMC+appearance .44916/.57906/.30477, switches 93->84. Soft assignment rejected.

Eight new scenes, 322 frames from four unused recording logs, confirmation .35130/.42402/.13118 -> .36605/.44117/.14196, switches99->84; passed frozen criteria. No changes after final selection.


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 69–69](../../V2/phase4_project_log.md#L69-L69); complete text matched).

4N independent overlap validation: frozen .70 cross-view learned checkpoint, same eight unused scenes/322 frames. Shared identity among doubly matched reference observations: metric-only13/45, metric+appearance heuristic36/45, learned43/45. Learned accepted49 links,37 verified correct,0 verified wrong,12 unverified,0 same-view duplicate emissions. Conditional metric; not unconditional recall or full surround. Original handoff only1/8.

Follow-up temporal handoff pilot trained logistic and MLP using 345 labeled pairs from original eight cross-view training scenes, 33 positive,312 negative. 30 epochs, 11 features. MLP AUC .91919 old development and .94453 confirmation, yet online .70 handoff only5/8 on confirmation, heuristic6/8, overlap-only1/8; on old dev2/5 MLP and2/5 heuristic, MLP .70 one same-view duplicate. .90 gate2/8.

Evaluated on already inspected overlap cohorts, not independent handoff benchmark. No handoff algorithm promoted. Preserve all checkpoints and pair traces.


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 71–78](../../V2/phase4_project_log.md#L71-L78); complete text matched).

4O frozen final 20 scenes/803 frames/13 recording logs, 3371 eligible refs,4350 projected reference rows,5613 detections and embeddings. No parameter changes after selection, both prior and new holdout consumed. Independent motmetrics cross-check and TrackEval recompute all 120 scene/configuration packets; all 803 original image hashes checked; exact HOTA, IDF1, MOTA, detection counts and switches matched.

One fragment difference: classical_filtered scene-0573 diagnostic25 vs motmetrics27, aggregate99 vs101. HOTA/IDF1/MOTA (verified):
- ByteTrack high .40 .29009485/.31373381/.12043904.
- OC-SORT .29065148/.31109240/.11420943.
- BoT-SORT ResNet GMC .34605427/.41712926/.21862949.
- DS-Track-C filtered .34152369/.40058640/.15455354.
- DS-Track-C raw .35374871/.40498442/.16196974.
- DS-Track-A .37691697/.45456137/.18273509.
Selected highest pooled HOTA and IDF1, not highest MOTA. Candidate TP1544,FP796,FN1827,switch132,fragments89 vs original filtered TP1416,FP670,FN1955,switch225,fragments101 (standard). BoT-SORT TP1252,FP421,FN2119,switch94. Log-cluster bootstrap (13 logs,10000 draws,seed42) candidate minus BoT-SORT log-macro HOTA mean .048287 [.027575,.070584]; 16 scene wins,1 tie,3 losses.

Distinct from pooled +.030863; no claim universal superiority or perfectly independent population sample. Candidate vs raw log-macro .029295 [.014656,.044593]. Class-level reference recall car1266/2280=.55526, pedestrian102/490=.20816, bicycle9/55=.16364, motorcycle20/97=.20619, bus19/145=.13103, truck128/304=.42105. High missed-observation burden remains; approximate projected cuboid diagnostics, not official nuScenes or safety-qualified metrics.


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 80–80](../../V2/phase4_project_log.md#L80-L80); complete text matched).

Runtime: 122 frames from first three final scenes in frozen order, three serial repetitions (366 measurements), ten GPU warmups, synchronized stage timers, one OpenCV/Torch/BLAS CPU thread, RTX2080 SUPER. Mean total57.517ms, p50 59.075,p95 71.851,p99 79.613, serial17.386FPS. Decode4.638ms, detector19.303ms, ResNet crops4.017ms, GMC27.861ms, custom tracker1.698ms (includes state/cost construction).

GPU peak PyTorch allocated188511232 bytes, reserved232783872 bytes, peak process RSS1392439296 bytes. Not entire system runtime, excludes rendering, evaluation, disk logging, depth/segmentation. GMC major bottleneck. No parameter changes or accuracy re-evaluation during runtime.


**Saved journal entry — Phase 4 third iteration and final verification - 2026-12-15** ([source lines 82–82](../../V2/phase4_project_log.md#L82-L82); complete text matched).

Selected working names DS-Track-A (classical motion+appearance) and DS-Track-X (learned simultaneous two-view overlap module only), DS-Track-C original comparator. Not algorithmic novelty claims. No full surround or learned temporal handoff adopted; no Phase5. All code, raw records, model provenance, plots and selected three measured comparison videos preserved.

Source-driven five PNG/SVG chart pairs and exact CSV data; videos selected post-hoc by candidate HOTA among >=25 eligible refs, good scene-0806 .52440, typical scene-0008 .34823, poor scene-1054 .10250. Playback2fps not runtime. Phase4 research experiments and verification complete; technical guide and user review remain outstanding. Archive verification tracked separately below.


**Saved journal entry — Third-iteration archive verification** ([source lines 85–85](../../V2/phase4_project_log.md#L85-L85); complete text matched).

971 inventoried new files, 3,230,763,523 bytes, across 13 directories. All original/mirror SHA256 hashes agree. Windows evidence folder Downloads/DriveScene_Phase4_Evidence/11_phase4_iteration3_final. Five source-driven PNG/SVG pairs and three measured comparison videos plus nine stills. Numerical inputs, model checkpoints, verification, runtime and failure breakdown retained.

Original source RGB and shared upstream weights remain at source paths; archive is not an independent off-device backup. Research experiments are complete; technical guide and user review remain outstanding. No Phase5 started.


#### Preserve Phase 4 comprehensive visual review and file reference

Revision [4cd84fe9](https://github.com/HiHammy/DriveScene_V2/commit/4cd84fe9d79725913a210de907e95f3c9e7e2a3a) · recorded 2026-12-15 11:27:58 -0600.

**Implementation / configuration touched:** [archive_phase4_comprehensive_review.py](https://github.com/HiHammy/DriveScene_V2/blob/4cd84fe9d79725913a210de907e95f3c9e7e2a3a/src/v2/archive_phase4_comprehensive_review.py), [export_phase4_review_conceptual.py](https://github.com/HiHammy/DriveScene_V2/blob/4cd84fe9d79725913a210de907e95f3c9e7e2a3a/src/v2/export_phase4_review_conceptual.py), [export_phase4_review_measured.py](https://github.com/HiHammy/DriveScene_V2/blob/4cd84fe9d79725913a210de907e95f3c9e7e2a3a/src/v2/export_phase4_review_measured.py), [finalize_phase4_comprehensive_review.py](https://github.com/HiHammy/DriveScene_V2/blob/4cd84fe9d79725913a210de907e95f3c9e7e2a3a/src/v2/finalize_phase4_comprehensive_review.py).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 88–90](../../V2/phase4_project_log.md#L88-L90); complete text matched).

User reviewed the 37-section chat technical review and approved its direction. Requires a standalone guide for a reader who has not studied Phases 1-3: explain notation, units, assumptions, mathematical symbols and dimensions, architecture selection, comparison and negative outcomes, prior component refresher, supervised vs reinforcement learning distinction, real nuScenes examples.

Properly typeset equations; include file reference and source-code appendix. Include all conceptual diagrams, figures, charts and plots, with exact underlying data and source scripts. Especially preserve low/high uncertainty gate, inside/outside gate, front/front-right shared actor and MLP nodes. No new training or PDF initiated; user requested status before PDF.
Review export: 32 conceptual PNG/SVG pairs, 26 new measured PNG/SVG pairs, 38 equation PNG/SVG pairs and reusable LaTeX fragments; 119 unique original image/plot assets including 45 measured JPG stills (original bytes), 6039 raw evidence paths, 59 source files cataloged. All 449 review bundle files mirrored and SHA256 verified in Windows Downloads/DriveScene_Phase4_Review_Graphics; original numerical archive unchanged.

Static redraws are not pixel-identical exports of chat UI. Chart inputs load saved original CSV/JSON data; conceptual examples separately labeled. Raw evidence catalog uses sampled same-name CSV schemas, not exhaustive per-file field semantics. Original data/weights remain external; local archive not independent backup.
Training verified from exact split configs: single-camera 26 train scenes/1046 keyframes, 9982 pairs; 525 development pairs; ranking uses 2749 within-track comparisons; cross-view 8 train scenes/321 keyframes,613 pairs/70 positives; handoff345 pairs/33 positives. Whole 850-scene dataset not used. No RL performed. Larger training is a possible future experiment only, with newly sealed recording-log-disjoint evaluation data. No Phase 5.


#### Document Phase 4 dataset scaleup before technical guide

Revision [a47797bf](https://github.com/HiHammy/DriveScene_V2/commit/a47797bfa1e3ac2ef7e15e4a5c78233001488971) · recorded 2026-12-15 11:41:16 -0600.


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 92–92](../../V2/phase4_project_log.md#L92-L92); complete text matched).

2026-12-15: User requested larger eligible nuScenes dataset experiment and analysis before Phase 4 PDF. Preserve current 449-file review archive (reverified) and all small-data results. Record scaling rationale, protect independent holdouts, compare on a common newly reserved cohort, and document negative results.

Metadata-only preliminary audit and proposed protocol: docs/V2/phase4_dataset_scaleup_plan.md and artifacts/phase4_comprehensive_review_20261215/scaleup_availability_audit.json. No training/inference or final split started; PDF deferred.


**Supporting historical record:** [phase4_dataset_scaleup_plan.md](../../V2/phase4_dataset_scaleup_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/a47797bfa1e3ac2ef7e15e4a5c78233001488971/docs/V2/phase4_dataset_scaleup_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at a47797bf</summary>

##### Phase 4 dataset scale-up — proposed, not started

2026-12-15. User approved the review direction and requested larger-dataset experimentation before the final PDF. Preserve the small-data development history and negative results; the final report can condense early experiments but must not omit material comparisons or select results retrospectively. Review archive verified again: 449 files. No existing evidence overwritten.

##### Availability and preliminary eligibility
850 scenes, 34,149 annotated keyframes per camera; 6 complete camera directory counts, 204,894 images. Current single-camera training: 26 scenes, 1,046 keyframes, 9,982 supervised pairs. Cross-camera: 8 scenes, 321 keyframes, 613 pairs, 70 positives; handoff 345 pairs, 33 positives. Previously evaluated 40 Phase 4 holdout scenes remain excluded from further learning/tuning. Phase 4 split manifests cover 90 trainval scenes in 45 recording logs.

195 scenes in 23 logs remain outside those Phase 4 logs. Conservatively excluding Phase 3 independent benchmark logs too leaves 53 candidate scenes in 6 logs (2111 keyframes). This is only preliminary eligibility, not a sealed split or proof of no historical exposure. Before any full-scale run audit all Phase 1-4 exposures, mini overlap, recording-log overlap, official split membership and source files.

If a cross-phase untouched test cannot be secured, disclose prior phase use and reserve a new task-specific test or acquire additional independent data. Never claim foundation-model pretraining independence.

##### Proposed research protocol
- Preserve original checkpoints, configs, archives and metrics. Do not overwrite or retune the consumed holdouts. Use all eligible available data across training/development/test rather than train on every scene.
- Freeze a recording-log-disjoint training/development/test allocation before inference or training; exclude historical holdouts from training/selection, preserve old results as historical benchmarks. Stratify by location, lighting, class and camera overlap as feasible. Record actual counts rather than force an arbitrary ratio. If constraints conflict, choose more conservative separation and state the tradeoff.
- Run a representative cache pilot to measure actual time, GPU memory and disk usage. Retain camera/frame IDs, image hashes, detections, appearance features, metric points/uncertainty where applicable, labels, candidate costs, predictions, losses, checkpoints and per-frame outputs. Stream/cache in resumable shards; avoid saving redundant full dense arrays unless required for reproducibility. Document raw array schema, shape, dtype and provenance.
- First scale supervised single-camera pair association, cross-view overlap, and temporal handoff independently. Use existing frozen detector and encoders for controlled comparison. Compare small and large training data with same architecture, optimization budget documented, same new test cohort and matching evaluation protocol. Suggested nested learning curves (existing size, intermediate, largest eligible); exact counts and thresholds frozen before testing.
- Keep DS-Track-A, DS-Track-X, classical and external baselines as frozen comparators. Compare HOTA, IDF1, MOTA, switches, precision/recall, class/range failures, conditional overlap and handoff with support counts and duplicate/false link rates. Require independent generalization and predeclared promotion gates. If learned model still fails, report it.
- Full six-camera input availability does not authorize an integrated surround system claim. Begin with front/front-right for controlled scale-up, then evaluate additional pairs only as a separately specified experiment. Higher-rate sweeps not present in full keyframe archive.
- Update study guide and final report only after scale-up evidence reviewed. Include data-scale learning curve, actual examples, failure analysis, source and raw data catalogs. No Phase 5 work.

##### Status
Planning only. No new inference, training, split freeze, download or PDF. User to discuss scope before execution. No runtime estimates asserted without a pilot.

</details>


#### Freeze Phase 4P log disjoint split and storage policy

Revision [7f22ec70](https://github.com/HiHammy/DriveScene_V2/commit/7f22ec70ca08879c5e284884eea21d22a1455080) · recorded 2026-12-15 11:45:53 -0600.

**Implementation / configuration touched:** [phase4p_frozen_split.json](https://github.com/HiHammy/DriveScene_V2/blob/7f22ec70ca08879c5e284884eea21d22a1455080/configs/v2/phase4p_frozen_split.json).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 94–94](../../V2/phase4_project_log.md#L94-L94); complete text matched).

2026-12-15: Phase 4P authorized; frozen split configs/v2/phase4p_frozen_split.json.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "train": {
    "scenes": 257,
    "logs": 16,
    "frames": 10348
  },
  "development": {
    "scenes": 55,
    "logs": 4,
    "frames": 2223
  },
  "test": {
    "scenes": 46,
    "logs": 5,
    "frames": 1832
  },
  "excluded": {
    "scenes": 492,
    "frames": 19746
  }
}
```

</details>

; pilot only training scenes; storage policy as in scaleup plan. No test inference.


#### Add resumable compact two camera cache

Revision [de5b3c7f](https://github.com/HiHammy/DriveScene_V2/commit/de5b3c7f3eae6daf253c5cc95f48392f239807dd) · recorded 2026-12-15 11:46:32 -0600.

**Implementation / configuration touched:** [cache_phase4p_compact.py](https://github.com/HiHammy/DriveScene_V2/blob/de5b3c7f3eae6daf253c5cc95f48392f239807dd/src/v2/cache_phase4p_compact.py), [prepare_phase4p_split.py](https://github.com/HiHammy/DriveScene_V2/blob/de5b3c7f3eae6daf253c5cc95f48392f239807dd/src/v2/prepare_phase4p_split.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Record Phase 4P compact cache pilot

Revision [51d5b5e3](https://github.com/HiHammy/DriveScene_V2/commit/51d5b5e336a6b11f6c9c8be79e76546690502c77) · recorded 2026-12-15 11:47:54 -0600.


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 96–97](../../V2/phase4_project_log.md#L96-L97); complete text matched).

Phase 4P two-scene compact caching pilot complete:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "pilot": {
    "keyframes": 81,
    "camera_frames": 162,
    "detections": 263,
    "reference_rows": 150,
    "valid_metric": 263,
    "bytes": 854468,
    "elapsed_s": 20.148540725989733,
    "cohort": "pilot",
    "scenes": 2,
    "peak_torch_allocated_bytes": 613849600,
    "wall_s": 20.149770148011157
  },
  "train_dev_keyframes": 12571,
  "train_dev_camera_frames": 25142,
  "pilot_linear_projection_bytes": 132611323.80246915,
  "pilot_linear_projection_seconds": 3127.0037711903324,
  "scope": "Rough extrapolation from two training scenes, one sparse; not a bound. Cache only, no training or test inference. Dense maps are not persisted."
}
```

</details>

Training/development cache launch authorized. No test inference or training yet. Original raw archives untouched. Full processing is resumable per verified scene shard. Permanent incremental retention target 35 GB.


#### Add expanded supervised pair construction

Revision [9b81291e](https://github.com/HiHammy/DriveScene_V2/commit/9b81291e5f3a42199272e60b4bfc1df2f2ea15ce) · recorded 2026-12-15 12:41:58 -0600.

**Implementation / configuration touched:** [prepare_phase4p_pairs.py](https://github.com/HiHammy/DriveScene_V2/blob/9b81291e5f3a42199272e60b4bfc1df2f2ea15ce/src/v2/prepare_phase4p_pairs.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add nested scale learning curves with sealed test

Revision [aba5b004](https://github.com/HiHammy/DriveScene_V2/commit/aba5b004b364982d9cd568fb84329ba195c3d788) · recorded 2026-12-15 12:44:02 -0600.

**Implementation / configuration touched:** [train_phase4p_learning_curves.py](https://github.com/HiHammy/DriveScene_V2/blob/aba5b004b364982d9cd568fb84329ba195c3d788/src/v2/train_phase4p_learning_curves.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Predeclare Phase 4P online comparisons and promotion gates

Revision [7a0f03e8](https://github.com/HiHammy/DriveScene_V2/commit/7a0f03e89321fb3f34b31a3e260204ad21aa5653) · recorded 2026-12-15 14:18:58 -0600.

**Implementation / configuration touched:** [phase4p_online_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/7a0f03e89321fb3f34b31a3e260204ad21aa5653/configs/v2/phase4p_online_protocol.json), [run_phase4p_online.py](https://github.com/HiHammy/DriveScene_V2/blob/7a0f03e89321fb3f34b31a3e260204ad21aa5653/src/v2/run_phase4p_online.py).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 99–99](../../V2/phase4_project_log.md#L99-L99); complete text matched).

Phase 4P: 312 cache/pair shards and 24 nested training runs completed. Predeclared online development and new test protocol: configs/v2/phase4p_online_protocol.json; 12 single-camera and 11 cross-camera/handoff configurations, fixed scores/thresholds and promotion gates. Only development launched. Original archives untouched; retain per-frame tracks, events, global IDs, links, motion and HOTA arrays; no dense redundant state dumps at scale.

Test remains sealed.


#### Add sealed test pipeline with frozen development gates

Revision [fda4a378](https://github.com/HiHammy/DriveScene_V2/commit/fda4a378f69d13d39c75a864feef01289ea6058f) · recorded 2026-12-15 14:20:11 -0600.

**Implementation / configuration touched:** [cache_phase4p_test.py](https://github.com/HiHammy/DriveScene_V2/blob/fda4a378f69d13d39c75a864feef01289ea6058f/src/v2/cache_phase4p_test.py), [prepare_phase4p_test_pairs.py](https://github.com/HiHammy/DriveScene_V2/blob/fda4a378f69d13d39c75a864feef01289ea6058f/src/v2/prepare_phase4p_test_pairs.py), [run_phase4p_test_pipeline.py](https://github.com/HiHammy/DriveScene_V2/blob/fda4a378f69d13d39c75a864feef01289ea6058f/src/v2/run_phase4p_test_pipeline.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze Phase 4P development decisions before independent test

Revision [61a47599](https://github.com/HiHammy/DriveScene_V2/commit/61a475991cde75dbbd92eb558bbee30bb6182884) · recorded 2026-12-15 14:25:10 -0600.

**Implementation / configuration touched:** [phase4p_frozen_test_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/61a475991cde75dbbd92eb558bbee30bb6182884/configs/v2/phase4p_frozen_test_selection.json).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 101–101](../../V2/phase4_project_log.md#L101-L101); complete text matched).

Phase 4P: completed online development; freeze before any test cache.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "single_candidate": "small_full",
  "single_qualified": true,
  "single_selected": "small_full",
  "single_qualified_variants": [
    "small_appearance",
    "small_appearance_rank",
    "small_full",
    "intermediate_appearance",
    "intermediate_appearance_rank",
    "large_appearance",
    "large_appearance_rank",
    "large_full",
    "large_full_gmc"
  ],
  "overlap_selected": "small_overlap",
  "overlap_qualified_variants": [],
  "handoff_candidate": null,
  "handoff_qualified_variants": [],
  "handoff_eligible_for_promotion": false
}
```

</details>

. All 23 fixed variants carried to new test for transparency. Test promotion limited to development-selected variants and predeclared gates. No further tuning.


#### Audit and preserve Phase 4P scaling results

Revision [e0eaf529](https://github.com/HiHammy/DriveScene_V2/commit/e0eaf5294e1ce4e1367c432ef53569e160041c36) · recorded 2026-12-15 15:53:45 -0600.

**Implementation / configuration touched:** [archive_phase4p.py](https://github.com/HiHammy/DriveScene_V2/blob/e0eaf5294e1ce4e1367c432ef53569e160041c36/src/v2/archive_phase4p.py), [export_phase4p_review_graphics.py](https://github.com/HiHammy/DriveScene_V2/blob/e0eaf5294e1ce4e1367c432ef53569e160041c36/src/v2/export_phase4p_review_graphics.py), [verify_phase4p_test.py](https://github.com/HiHammy/DriveScene_V2/blob/e0eaf5294e1ce4e1367c432ef53569e160041c36/src/v2/verify_phase4p_test.py).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 103–103](../../V2/phase4_project_log.md#L103-L103); complete text matched).

2026-12-15 Phase 4P complete as research experiment. Expanded 257/55/46 train/dev/test scenes; 24 learned runs. Independent audit: 552 single-camera HOTA packets and 506 cross-camera count packets reproduced; 52 per-scene MOT field differences, independent motmetrics small full 115 switches vs DS-A 216, HOTA +0.8024 pp (<1 pp gate), 5-log bootstrap CI [-0.0038969,0.0251182].

Larger overlap 247/360 shared but 4 duplicates; handoff 10/28, verified precision 76.09%, 12 duplicates. No promotion; DS-A and prior narrow DS-X retained with explicit 4P limitations. No test tuning. Original 14.72 GB archive unchanged. New 4P evidence Windows folder 12_phase4p_dataset_scaling, 4723 files / 714069853 bytes SHA256 verified; local mirror only, external backup outstanding.


#### Close Phase 4 with verified technical study guide

Revision [a946bdd0](https://github.com/HiHammy/DriveScene_V2/commit/a946bdd021b73bac94f0e44a50b3e9fd2b4ebf77) · recorded 2026-12-15 18:25:38 -0600.

**Implementation / configuration touched:** [export_phase4_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/a946bdd021b73bac94f0e44a50b3e9fd2b4ebf77/src/v2/export_phase4_study_guide.py).


**Saved journal entry — Phase 4 comprehensive review asset preservation (2026-12-15)** ([source lines 105–105](../../V2/phase4_project_log.md#L105-L105); complete text matched).

2026-12-15 Phase 4 study guide complete: 96 pages, 198 distinct visual assets, 38 equations, 55 actual camera stills, 30,068,531 bytes; final PDF SHA256 ae2ffb92594eaf94b32e9223c42413df4ab64b70c51fb448cae86339fe3c9277. Revised equation size checked; generated PDF and Windows mirror identical. All page layouts, searchable text and GitHub footer links checked by exporter; sampled visual render checked. Source exporter preserved.

PDF local path: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase4_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase4_Technical_Study_Guide.pdf. No Phase 5 work or public push; off-device backup and user technical study remain outstanding.


### 2026-12-16 — records saved in Git


#### Preserve DriveScene V2 midpoint reproducibility package

Revision [205026fb](https://github.com/HiHammy/DriveScene_V2/commit/205026fb11247277d59860cb0e6a4cc6868206a9) · recorded 2026-12-16 00:10:31 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase4_architecture_selection.md](../../V2/phase4_architecture_selection.md) — first recovered revision [c35c8b2f](https://github.com/HiHammy/DriveScene_V2/commit/c35c8b2f6e7fcf562eb92bac16f1996ba0d7fdaf).
- [phase4_second_iteration_proposal.md](../../V2/phase4_second_iteration_proposal.md) — first recovered revision [22439c95](https://github.com/HiHammy/DriveScene_V2/commit/22439c953031fc9026bf77f0c2c785d100672bed).
- [phase4_dataset_scaleup_plan.md](../../V2/phase4_dataset_scaleup_plan.md) — first recovered revision [a47797bf](https://github.com/HiHammy/DriveScene_V2/commit/a47797bfa1e3ac2ef7e15e4a5c78233001488971).

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
