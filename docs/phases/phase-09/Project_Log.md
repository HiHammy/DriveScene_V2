# Phase 9 project journal — CARLA simulation transfer

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Stress frozen perception and motion components on controlled CARLA scenario pairs with simulator references, then audit downstream evidence.

**Retrospective disposition.** The campaign uncovered geometry/semantic limitations and double application of ellipse scale in a transfer evaluator. Corrected uncertainty results are authoritative. Fresh geometry and guard variants did not clear false-FREE gates; no model or guard promotion.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase9_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-16 — records saved in Git


#### Phase9A readiness validation and evidence

Revision [47e79bd6](https://github.com/HiHammy/DriveScene_V2/commit/47e79bd63e263bdc3cc80d87869a75027a05ee18) · recorded 2026-12-16 22:05:12 -0600.

**Implementation / configuration touched:** [finalize_phase9_A.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/finalize_phase9_A.py), [phase9_A_dual_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/phase9_A_dual_audit.py), [phase9_A_live_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/phase9_A_live_audit.py), [phase9_A_offline_transform_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/phase9_A_offline_transform_audit.py), [phase9_A_rgb_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/phase9_A_rgb_audit.py), [phase9_carla_geometry.py](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/src/v2/phase9_carla_geometry.py).


**Saved journal entry — Phase 9 project log — 9A readiness** ([source lines 2–16](../../V2/phase9_project_log.md#L2-L16); opening text matched; current wording may be later).

2026-12-16 (America/Chicago): User authorized Phase 9A. Created separate phase9-work worktree at Phase8 closure f690a0c. Official CARLA 0.9.16 Windows package installed, zip CRC validated and local SHA recorded; 3.11 client installed isolated, exact packaged cp312 client extracted into separate portable 3.12.10 Python, no earlier environment altered.

Initial startup clients timed out; raw valid version RPC and fresh bundled client verified 0.9.16 handshake. Default large Town10HD_Opt offscreen RGB/depth attempt crashed (EXCEPTION_ACCESS_VIOLATION); no categorical cause claim. Original config preserved, changed only CARLA local default GameDefaultMap and ServerDefaultMap to Town01_Opt. Reopened native low-quality windowed server with fresh clients after readiness.

Both stationary live audits passed, full-resolution RGB and evaluator-only depth 20 exact timestamp-matched pairs. Offline coordinate transform cross-check 15,360 points all five gates passed. No Phase 9B, dataset generation, learned inference, training, holdout or PDF started. Phase8 worktree unchanged.

See phase9_A_evidence; all files mirrored locally under Windows Downloads/DriveScene_Phase9_Evidence/9A and WSL results/v2/phase9_A; independent off-device backup not established. Phase9 draft remains proposed for user review; preserve source footage and logs.
n# Phase 9B checkpoint — 2026-12-16 (America/Chicago)
Status: pilot successful after retries; development collection launched, not complete. Holdout generation, inference and Phase 9C onward not started.
- Original engineering run: lead braking 100 RGB / 20 paired PNG keyframes / 200 ticks / 45 geometric overlaps; pedestrian crossing 100 / 20 / 200 / 13 overlaps; original occlusion 100 / 20 / 200 with all 100 center rays blocked (failed intended transition, not accepted); original lateral camera support 0/100 (failed). 20 Hz camera retry timed out; failure files retained. Corrected capture uses sync settings before camera spawning at 10 Hz and strict exact 100 pairs for 10 s.
- Corrected Town01 pilots: occlusion 100 RGB, 20 lossless pairs, 200 ticks, 50 hidden-center-ray frames; lateral incursion 100/20/200, 41 geometric overlap ticks, expressly not true merge; weather 100/20/200, 0 geometric overlap.
- Offline map survey: Town01 22 straight candidate lanes, zero same-direction adjacent driving lane; Town04 has 12 usable same-direction adjacent candidates on one road (road 40), lane centers about 3.5 m apart. Live Town04 cut-in challenge 100 RGB, 20 keyframes, 200 ticks, 46 overlaps; hold-lane control 100/20/200, zero overlap. Initial second-client process exited natively; orphan CARLA PID 21756 and child terminated, default map restored, control retried fresh and succeeded. This pilot pair uses different route start indices; actual collection pairs match location/seed. No exact semantic visibility masks or physical-impact labels.
- Accepted 7 pilot episodes (5 Town01 including lateral smoke plus 2 Town04): 700 RGB frames, 140 original matched lossless RGB/depth keyframes, 1400 simulated ticks, 3000 recorded actor-state rows, zero reported RGB/depth timestamp/pose mismatch; all excluded from formal dataset. Raw output, per-frame camera/actor matrices, confidence-independent cuboid corners, event CSV, encoded depth, checksums and failed attempts retain canonical source under Windows Downloads/DriveScene_Phase9_Evidence/9B. Review MP4 raw and reference overlay, contact sheets and PNGs saved under review; overlays use exact simulator reference boxes, not DriveScene predictions. Town04 cut-in contact sheet inspected visually (target left then in front; final geometric overlap). Rendered simulator footage, not real-world road video.
- Frozen collection_v1 plan 120 x 20 s, 5 families x 24 = 40 development + 80 holdout. Truth 20 Hz, RGB 10 Hz, primary original PNG RGB+depth 2 Hz; diagnostic JPEG quality 75 4:2:0 to reduce secondary storage. Paired challenge/control shared geometry+seed, varied speeds, routes, starts, and actor type. Town01 split-disjoint road IDs; Town04 split-disjoint carriageways on one road, not independent maps. Weather matched geometry and seed (actual trajectory QA gate); occlusion center-ray proxy, not exact visibility, may include scripted lateral movement away from a road lane. Kinematic actor geometry, no physics/collision or safety claim.
- 20 GiB aggregate cap for 9B; estimate at JPEG Q75 approximately 19.89 GB for 120 episodes, excluding pilot and review overhead; uncertain because pilot samples and decoded JPEG re-encoding only; monitor actual bytes. Development only launched via separate supervisor PID 8392, 40 episodes; 80 holdout plan frozen and ungenerated pending development QA and storage check. Controller has explicit retry/safe stop and restores CARLA config after each worker. Estimated 25–45 minutes for 40 dev episodes, uncertain based on capture + process startup and failure retries. No PDFs generated. Phase 9B cannot be marked closed until full support, integrity, and held-out collection are checked.
n# Phase 9B revision 2 — development recovery
Original controller stopped at 17/40 after two spawn failures on development_occlusion_reappearance_00_control. The recipe used a 6 m offset in Town01 where same-direction adjacent driving lanes are unavailable. Root cause at exact scene-object level not isolated; the off-lane design itself was unsuitable. Do not bypass spawning safety by teleporting into scenery.
Before any holdout generation, revise only the occlusion family (8 dev, 16 holdout rows) onto Town04 road 40 same-direction adjacent driving lanes at measured lane center offsets, preserving paired route, initial position, actor seed, ego speed, duration, and difficulty contrast. Truck-target longitudinal gap set to 7 m (same in both pair members) for reference visibility separation.

Dev and held-out carriageways remain disjoint, but road/map assets shared. Preserve original files and hash metadata; revision 2 separate frozen plan JSON + new hashes. Original Town01 accepted challenge relocated to superseded_revision1, retained as exploratory raw evidence; 16 valid non-occlusion episodes stay in canonical development directory. Previous failure logs retained. No holdout data or model scoring accessed.
Revision 2 controller PID 36696 launched. Initial status: 16/40 accepted, first revised occlusion challenge running. Check development_progress_rev2.json / development_failure_rev2.json for current state. Strict visibility/footprint, camera integrity, storage and holdout guards unchanged. No Phase 10 or PDF started.n# Phase 9B development collection checkpoint (revision 2)
40/40 development episodes passed, 8 per family, 8000 RGB frames, 1600 matched lossless RGB/depth pairs, 16000 truth ticks and 35200 recorded actor-state rows. Revised capture completed in 1361.9 s excluding earlier 16 episodes. All 9840 source-file SHA-256 checksums independently verified; exact sensor/frame alignment, event support, weather matching and frozen pair/split IDs/hash checks passed. This is dataset integrity, not DriveScene accuracy.

Dev data 6,353,722,336 bytes; total 9B at audit 7,701,473,929 bytes. At the measured development mean, projected total for 120 is 20,408,918,601 bytes, below 20 GiB cap 21,474,836,480 bytes, but tight. Retain 512 MiB reserve and stop if actual usage threatens cap. No model predictions or holdout data consumed in development audit.
After audit PASS, launched 80 held-out episodes from frozen rev2 plan (controller PID 19752), with isolated holdout folder, independent per-scene reference generation gates, no learner scoring or tuning. Check holdout_progress_rev2.json or holdout_failure_rev2.json; holdout not complete. 9B remains open. No Phase 9C/10 or PDF yet.


**Supporting historical record:** [phase9_architecture_draft.md](../../V2/phase9_architecture_draft.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/47e79bd63e263bdc3cc80d87869a75027a05ee18/docs/V2/phase9_architecture_draft.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 47e79bd6</summary>

##### DriveScene V2 — Phase 9 preparation (draft, December 16, 2026)

Status: discussion/proposed protocol only; no simulator installation, scenario generation, model training or scoring authorized or started. Phase 8 artifacts remain unchanged. Source: original V2 assignment pp. 3, 7, 8, 10, 11; Phase 8G checkpoint and final Phase 8 guide.

##### Research goal
Test the frozen Phases 1–8 camera-led pipeline against precise simulator references under controlled, repeatable scenarios, measuring both isolated failures and end-to-end failure propagation. CARLA is an evaluation environment; scripted/traffic-manager ego behavior is separate from DriveScene inference. No DriveScene vehicle control, RL, safety or real-world validation claim.

Ground-truth actor state, masks/depth and future trajectories belong to a separate evaluator; only the permitted camera, calibration, timestamps and ego-state metadata enter prediction.

##### Proposed 9A–9H
- 9A Simulator setup/readiness: pin packaged CARLA 0.9.16 UE4 series (subject to availability/compatibility), verify exact client/server versions, GPU, disk, deterministic seeds, synchronous fixed step, sensor frame matching, reset/replay and coordinate transform; no source build unless required.
- 9B Scenario generation and reference audit: define lead braking, pedestrian crossing, occlusion/reappearance, merge/cut-in, and degraded-light/weather families paired with matched clear conditions and benign controls. Freeze scene seed, map, actors, maneuvers and evaluation definitions; keep development separate from sealed test. Audit exact actor shape and timestamps, camera intrinsics/extrinsics, ego pose and coordinate axis/sign conventions.
- 9C Geometry/occupancy: frozen camera-based lane/road, detection, depth, metric position, observable occupied/free/unknown. Do not score hidden space as if observed; distinguish actor center vs visible surface; compare with simulator-derived references.
- 9D Tracking and persistence: same detector output for matched tracker comparisons, identity switches, fragmentation, hidden memory duration, re-acquisition, false persistence and visibility truth.
- 9E Motion and future prediction: frozen Phase 6 and Phase 7 estimators and simple baselines; velocity error, approach rate, ADE/FDE across 1/2/3 s; retain prior input cadence and causal histories or explicitly document adapter differences.
- 9F Uncertainty and risk proxies: compare empirical coverage/area, conflict proxies to time-synchronized actor/ego footprint overlap; true future motion reserved for evaluator, distinguish overlap/TTC under actual scripted future vs nominal constant velocity. Compare nominal and uncertainty-envelope rules, report false flags/misses/lead time where meaningful. Preserve actual collision sensor records as a separate outcome. No collision probability claim or promotion solely on simulated evidence.
- 9G Sealed holdout integration/failure propagation: compare frozen inference vs controlled oracle-input diagnostics (separate from primary scoring); stratify by scene, event, range, occlusion, lighting, actor class, weather; cluster by scenario seed, report positive/negative scene/event supports. No threshold tuning after holdout access.
- 9H Full chat technical review, retain raw and overlay clips, equations PNG/SVG/LaTeX, plots + CSV/NPZ, original frames, exact scenario configs, scripts, hash inventory and QA. Separate explicit user approval before PDF; 10 representative clips target, preserving failures as well as successes.

##### Data scale proposal (not frozen)
Original assignment minimum 5 scenario types * 3 repetitions = 15.

Proposed 5 families * 24 = 120 episodes (8 dev + 16 sealed test per family, 40/80 total); within each family balance relevant challenge/control variations, distinct scenario seeds and layouts, do not allow same paired weather run across splits. ~20 simulated seconds each; truth at 20 Hz (48,000 steps), RGB at 10 Hz (~24,000 observations), replay previous learned model cadence (prior nuScenes keyframes 2 Hz) as primary comparable condition.

High-cadence replay is a separately labeled diagnostic. Freeze event/negative case support criteria before holdout labels; repeated frames are not independent events. A small separate smoke run is not counted. Scope/runtime/disk to be scaled based on measured pilot throughput, storage and independent positive-event support; no claim that these sample counts prove statistical adequacy.
##### Readiness audit
2026-12-16: Windows desktop RTX 2080 SUPER 8192 MiB total and 5316 MiB free at read-only audit. Windows C drive 252.07 GiB free; WSL virtual filesystem reports 840.77 GiB free but not independent physical capacity. WSL existing DriveScene venv Python 3.10.12, no CARLA import; no CARLA folders found in common inspected locations (not exhaustive).

Recommend packaged Windows server then stop simulation before WSL inference to avoid shared VRAM contention. Use exact version matching client and fixed-step source/config manifest. Verify disk cap before dataset.
##### References
CARLA 0.9.16 download documentation: https://carla.readthedocs.io/en/0.9.16/download/
CARLA synchronous/fixed step concepts: https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/
CARLA packaged installation: https://carla.readthedocs.io/en/latest/start_quickstart/

</details>


#### Phase9B

Revision [7f302d3c](https://github.com/HiHammy/DriveScene_V2/commit/7f302d3c075ba2566d801220fc2927b365d18f04) · recorded 2026-12-16 22:46:14 -0600.

**Implementation / configuration touched:** [phase9_B_capture.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_capture.py), [phase9_B_capture_worker.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_capture_worker.py), [phase9_B_dev_controller.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_dev_controller.py), [phase9_B_generate_plan.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_generate_plan.py), [phase9_B_map_survey.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_map_survey.py), [phase9_B_merge_control_retry.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_merge_control_retry.py), [phase9_B_merge_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_merge_pilot.py), [phase9_B_multilane_survey.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_multilane_survey.py), [phase9_B_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_pilot.py), [phase9_B_pilot_retry.py](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/src/v2/phase9_B_pilot_retry.py) and 3 more (see revision).


**Supporting historical record:** [phase9_B_checkpoint.md](../../V2/phase9_B_checkpoint.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/7f302d3c075ba2566d801220fc2927b365d18f04/docs/V2/phase9_B_checkpoint.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 7f302d3c</summary>

##### Phase 9B checkpoint — 2026-12-16 (America/Chicago)
Status: pilot successful after retries; development collection launched, not complete. Holdout generation, inference and Phase 9C onward not started.
- Original engineering run: lead braking 100 RGB / 20 paired PNG keyframes / 200 ticks / 45 geometric overlaps; pedestrian crossing 100 / 20 / 200 / 13 overlaps; original occlusion 100 / 20 / 200 with all 100 center rays blocked (failed intended transition, not accepted); original lateral camera support 0/100 (failed). 20 Hz camera retry timed out; failure files retained. Corrected capture uses sync settings before camera spawning at 10 Hz and strict exact 100 pairs for 10 s.
- Corrected Town01 pilots: occlusion 100 RGB, 20 lossless pairs, 200 ticks, 50 hidden-center-ray frames; lateral incursion 100/20/200, 41 geometric overlap ticks, expressly not true merge; weather 100/20/200, 0 geometric overlap.
- Offline map survey: Town01 22 straight candidate lanes, zero same-direction adjacent driving lane; Town04 has 12 usable same-direction adjacent candidates on one road (road 40), lane centers about 3.5 m apart. Live Town04 cut-in challenge 100 RGB, 20 keyframes, 200 ticks, 46 overlaps; hold-lane control 100/20/200, zero overlap. Initial second-client process exited natively; orphan CARLA PID 21756 and child terminated, default map restored, control retried fresh and succeeded. This pilot pair uses different route start indices; actual collection pairs match location/seed. No exact semantic visibility masks or physical-impact labels.
- Accepted 7 pilot episodes (5 Town01 including lateral smoke plus 2 Town04): 700 RGB frames, 140 original matched lossless RGB/depth keyframes, 1400 simulated ticks, 3000 recorded actor-state rows, zero reported RGB/depth timestamp/pose mismatch; all excluded from formal dataset. Raw output, per-frame camera/actor matrices, confidence-independent cuboid corners, event CSV, encoded depth, checksums and failed attempts retain canonical source under Windows Downloads/DriveScene_Phase9_Evidence/9B. Review MP4 raw and reference overlay, contact sheets and PNGs saved under review; overlays use exact simulator reference boxes, not DriveScene predictions. Town04 cut-in contact sheet inspected visually (target left then in front; final geometric overlap). Rendered simulator footage, not real-world road video.
- Frozen collection_v1 plan 120 x 20 s, 5 families x 24 = 40 development + 80 holdout. Truth 20 Hz, RGB 10 Hz, primary original PNG RGB+depth 2 Hz; diagnostic JPEG quality 75 4:2:0 to reduce secondary storage. Paired challenge/control shared geometry+seed, varied speeds, routes, starts, and actor type. Town01 split-disjoint road IDs; Town04 split-disjoint carriageways on one road, not independent maps. Weather matched geometry and seed (actual trajectory QA gate); occlusion center-ray proxy, not exact visibility, may include scripted lateral movement away from a road lane. Kinematic actor geometry, no physics/collision or safety claim.
- 20 GiB aggregate cap for 9B; estimate at JPEG Q75 approximately 19.89 GB for 120 episodes, excluding pilot and review overhead; uncertain because pilot samples and decoded JPEG re-encoding only; monitor actual bytes. Development only launched via separate supervisor PID 8392, 40 episodes; 80 holdout plan frozen and ungenerated pending development QA and storage check. Controller has explicit retry/safe stop and restores CARLA config after each worker. Estimated 25–45 minutes for 40 dev episodes, uncertain based on capture + process startup and failure retries. No PDFs generated. Phase 9B cannot be marked closed until full support, integrity, and held-out collection are checked.

</details>


#### Phase9B occlusion revision2

Revision [6ba642bd](https://github.com/HiHammy/DriveScene_V2/commit/6ba642bd39f5512cd58d2417c3c1941f0c081ca4) · recorded 2026-12-16 23:27:47 -0600.

**Implementation / configuration touched:** [phase9_B_capture_worker_rev2.py](https://github.com/HiHammy/DriveScene_V2/blob/6ba642bd39f5512cd58d2417c3c1941f0c081ca4/src/v2/phase9_B_capture_worker_rev2.py), [phase9_B_dev_controller_rev2.py](https://github.com/HiHammy/DriveScene_V2/blob/6ba642bd39f5512cd58d2417c3c1941f0c081ca4/src/v2/phase9_B_dev_controller_rev2.py), [phase9_B_occlusion_revision.py](https://github.com/HiHammy/DriveScene_V2/blob/6ba642bd39f5512cd58d2417c3c1941f0c081ca4/src/v2/phase9_B_occlusion_revision.py).


**Supporting historical record:** [phase9_B_revision2_checkpoint.md](../../V2/phase9_B_revision2_checkpoint.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/6ba642bd39f5512cd58d2417c3c1941f0c081ca4/docs/V2/phase9_B_revision2_checkpoint.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 6ba642bd</summary>

##### Phase 9B revision 2 — development recovery
Original controller stopped at 17/40 after two spawn failures on development_occlusion_reappearance_00_control. The recipe used a 6 m offset in Town01 where same-direction adjacent driving lanes are unavailable. Root cause at exact scene-object level not isolated; the off-lane design itself was unsuitable. Do not bypass spawning safety by teleporting into scenery.
Before any holdout generation, revise only the occlusion family (8 dev, 16 holdout rows) onto Town04 road 40 same-direction adjacent driving lanes at measured lane center offsets, preserving paired route, initial position, actor seed, ego speed, duration, and difficulty contrast. Truck-target longitudinal gap set to 7 m (same in both pair members) for reference visibility separation.

Dev and held-out carriageways remain disjoint, but road/map assets shared. Preserve original files and hash metadata; revision 2 separate frozen plan JSON + new hashes. Original Town01 accepted challenge relocated to superseded_revision1, retained as exploratory raw evidence; 16 valid non-occlusion episodes stay in canonical development directory. Previous failure logs retained. No holdout data or model scoring accessed.
Revision 2 controller PID 36696 launched. Initial status: 16/40 accepted, first revised occlusion challenge running. Check development_progress_rev2.json / development_failure_rev2.json for current state. Strict visibility/footprint, camera integrity, storage and holdout guards unchanged. No Phase 10 or PDF started.

</details>


#### Phase9B development audit holdout launch

Revision [faf334a3](https://github.com/HiHammy/DriveScene_V2/commit/faf334a36c0f7a6ca23788965bdfafaa8a49d9ec) · recorded 2026-12-16 23:56:33 -0600.

**Implementation / configuration touched:** [phase9_B_development_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/faf334a36c0f7a6ca23788965bdfafaa8a49d9ec/src/v2/phase9_B_development_audit.py), [phase9_B_holdout_controller_rev2.py](https://github.com/HiHammy/DriveScene_V2/blob/faf334a36c0f7a6ca23788965bdfafaa8a49d9ec/src/v2/phase9_B_holdout_controller_rev2.py).


**Supporting historical record:** [phase9_B_development_closeout.md](../../V2/phase9_B_development_closeout.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/faf334a36c0f7a6ca23788965bdfafaa8a49d9ec/docs/V2/phase9_B_development_closeout.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at faf334a3</summary>

##### Phase 9B development collection checkpoint (revision 2)
40/40 development episodes passed, 8 per family, 8000 RGB frames, 1600 matched lossless RGB/depth pairs, 16000 truth ticks and 35200 recorded actor-state rows. Revised capture completed in 1361.9 s excluding earlier 16 episodes. All 9840 source-file SHA-256 checksums independently verified; exact sensor/frame alignment, event support, weather matching and frozen pair/split IDs/hash checks passed. This is dataset integrity, not DriveScene accuracy.

Dev data 6,353,722,336 bytes; total 9B at audit 7,701,473,929 bytes. At the measured development mean, projected total for 120 is 20,408,918,601 bytes, below 20 GiB cap 21,474,836,480 bytes, but tight. Retain 512 MiB reserve and stop if actual usage threatens cap. No model predictions or holdout data consumed in development audit.
After audit PASS, launched 80 held-out episodes from frozen rev2 plan (controller PID 19752), with isolated holdout folder, independent per-scene reference generation gates, no learner scoring or tuning. Check holdout_progress_rev2.json or holdout_failure_rev2.json; holdout not complete. 9B remains open. No Phase 9C/10 or PDF yet.

</details>


### 2026-12-17 — records saved in Git


#### Phase9B audit closeout and 9C development smoke

Revision [6a9968c3](https://github.com/HiHammy/DriveScene_V2/commit/6a9968c35799a232768d6d993b00829819fc788f) · recorded 2026-12-17 02:45:12 -0600.

**Implementation / configuration touched:** [phase9_C_depth_check.py](https://github.com/HiHammy/DriveScene_V2/blob/6a9968c35799a232768d6d993b00829819fc788f/src/v2/phase9_C_depth_check.py), [phase9_C_predict.py](https://github.com/HiHammy/DriveScene_V2/blob/6a9968c35799a232768d6d993b00829819fc788f/src/v2/phase9_C_predict.py), [phase9_C_qa.py](https://github.com/HiHammy/DriveScene_V2/blob/6a9968c35799a232768d6d993b00829819fc788f/src/v2/phase9_C_qa.py), [phase9_C_score.py](https://github.com/HiHammy/DriveScene_V2/blob/6a9968c35799a232768d6d993b00829819fc788f/src/v2/phase9_C_score.py).


**Saved journal entry — Phase 9B closeout / 9C development milestone — 2026-12-17 (America/Chicago)** ([source lines 19–22](../../V2/phase9_project_log.md#L19-L22); complete text matched).

- Windows existing watchdog reported 9B_COMPLETE_READY_FOR_9C at 01:21 CST. Generation-only audit PASS: 80/80 holdout episodes, 16,000 RGB frames, 3,200 primary depth/RGB pairs, 32,000 truth ticks, 70,400 actor rows, 19,680 SHA-256 checksums. Both frozen rev2 plans hash-match READY_FOR_9C.json; development audit PASS. Combined 9B 19,587,865,973 bytes (18.24 GiB) under 20 GiB. No failure file. No additional watchdog. Preserved the audited data untouched. This is not model accuracy.
- 9C began in phase9-work, no previous 9C process or files found. Reused original metric-depth epoch1, recovered SegFormer and YOLOv8m checkpoints (exact SHA-256 assertions) and original Phase 3 current-frame surface_1 gate, state arbitration and detection settings. Input only RGB, calibrated optical-to-ego transform and timestamps. Separate evaluator reads depth and actor state only after prediction; no changes to learned models/thresholds. Depth encoding dev-only ground consistency: optical-axis hypothesis median frame absolute ego z 0.0354 m vs radial hypothesis 0.2205 m. Approximate check, not a sensor convention proof.
- 20 development smoke keyframes from first challenge in each of five families executed, numerical outputs and overlays verified with independent count/ray/PNG/hash QA (105 files). Smoke exposed severe cross-domain transfer: depth MAE ~8.26 m, ground-supported FREE recall 0, visible actor surface recall ~2.56%, projected-box matched visible actors 15/18. Example 660 camera overlay showed road segmentation while predicted BEV was blank; retain this failure, do not tune to hide it. Smoke sample is not a held-out estimate. Reference ground evidence is geometrical near-ego-ground surface proxy, not lane/road masks or guaranteed traversability; visible actor surface uses oriented-box and decoded depth overlap, not exact instance masks. Hidden and unsupported cells UNKNOWN. Exact actor center offset is not visible surface error. No semantic lane IoU available from 9B capture. No performance promotion or real-world safety claims.
- Full 40 development episode RGB replay launched (Windows tool PID 4068); verified 14/40, 560/1600 frames at milestone. Canonical evidence under Windows Downloads/DriveScene_Phase9_Evidence/9C: per-frame sampled depth, full semantic map, detection JSON, grids, PNG overlays, scores and integrity manifest. Development prediction output logged in development_predict.log and progress.json; holdout model inference/scoring not started. Next: complete development replay and scoring/QA, freeze protocol/source hashes and audit, then holdout RGB-only prediction and separate evaluator. 9C remains open. No 9D, Phase 10 or PDF.


**Supporting historical record:** [phase9_C_milestone.md](../../V2/phase9_C_milestone.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/6a9968c35799a232768d6d993b00829819fc788f/docs/V2/phase9_C_milestone.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 6a9968c3</summary>

##### Phase 9B closeout / 9C development milestone — 2026-12-17 (America/Chicago)
- Windows existing watchdog reported 9B_COMPLETE_READY_FOR_9C at 01:21 CST. Generation-only audit PASS: 80/80 holdout episodes, 16,000 RGB frames, 3,200 primary depth/RGB pairs, 32,000 truth ticks, 70,400 actor rows, 19,680 SHA-256 checksums. Both frozen rev2 plans hash-match READY_FOR_9C.json; development audit PASS. Combined 9B 19,587,865,973 bytes (18.24 GiB) under 20 GiB. No failure file. No additional watchdog. Preserved the audited data untouched. This is not model accuracy.
- 9C began in phase9-work, no previous 9C process or files found. Reused original metric-depth epoch1, recovered SegFormer and YOLOv8m checkpoints (exact SHA-256 assertions) and original Phase 3 current-frame surface_1 gate, state arbitration and detection settings. Input only RGB, calibrated optical-to-ego transform and timestamps. Separate evaluator reads depth and actor state only after prediction; no changes to learned models/thresholds. Depth encoding dev-only ground consistency: optical-axis hypothesis median frame absolute ego z 0.0354 m vs radial hypothesis 0.2205 m. Approximate check, not a sensor convention proof.
- 20 development smoke keyframes from first challenge in each of five families executed, numerical outputs and overlays verified with independent count/ray/PNG/hash QA (105 files). Smoke exposed severe cross-domain transfer: depth MAE ~8.26 m, ground-supported FREE recall 0, visible actor surface recall ~2.56%, projected-box matched visible actors 15/18. Example 660 camera overlay showed road segmentation while predicted BEV was blank; retain this failure, do not tune to hide it. Smoke sample is not a held-out estimate. Reference ground evidence is geometrical near-ego-ground surface proxy, not lane/road masks or guaranteed traversability; visible actor surface uses oriented-box and decoded depth overlap, not exact instance masks. Hidden and unsupported cells UNKNOWN. Exact actor center offset is not visible surface error. No semantic lane IoU available from 9B capture. No performance promotion or real-world safety claims.
- Full 40 development episode RGB replay launched (Windows tool PID 4068); verified 14/40, 560/1600 frames at milestone. Canonical evidence under Windows Downloads/DriveScene_Phase9_Evidence/9C: per-frame sampled depth, full semantic map, detection JSON, grids, PNG overlays, scores and integrity manifest. Development prediction output logged in development_predict.log and progress.json; holdout model inference/scoring not started. Next: complete development replay and scoring/QA, freeze protocol/source hashes and audit, then holdout RGB-only prediction and separate evaluator. 9C remains open. No 9D, Phase 10 or PDF.

</details>


#### Phase9C pre holdout freeze and runner

Revision [8b39b272](https://github.com/HiHammy/DriveScene_V2/commit/8b39b2721f73be7da11bac49d6c37ed8c399ce63) · recorded 2026-12-17 03:40:07 -0600.

**Implementation / configuration touched:** [phase9_C_frozen_runner.py](https://github.com/HiHammy/DriveScene_V2/blob/8b39b2721f73be7da11bac49d6c37ed8c399ce63/src/v2/phase9_C_frozen_runner.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9C development QA and frozen holdout protocol

Revision [67acf729](https://github.com/HiHammy/DriveScene_V2/commit/67acf7292cf0ce3bab5592451a1574627945d77e) · recorded 2026-12-17 03:43:48 -0600.


**Saved journal entry — Phase 9C development closeout and frozen holdout protocol — 2026-12-17 (America/Chicago)** ([source lines 25–27](../../V2/phase9_project_log.md#L25-L27); complete text matched).

All 40 development episodes / 1600 lossless 2 Hz RGB keyframes completed frozen RGB inference in 569.72 s. Separate evaluator ran after prediction. Integrity QA PASS: every saved grid's state and numerical counts recomputed, synthetic ray-box check, 200 review PNGs decoded, 5205 files hashed (687,017,568 bytes). Additional weather and pedestrian review examples inspected visually.

These checks establish execution integrity, not accuracy or performance acceptance.
Development metrics: depth MAE 8.3437 m, RMSE 13.1618 m, AbsRel 0.5161 over 94,620,914 sampled valid depth pixels (correlated); visible actor matching 1280/1399 (91.49%); occupied visible-surface support recall 1010/30136 (3.35%), known precision 1010/(1010+1178)=46.16%; ground-supported FREE recall 144/1602796 (0.0090%).

FREE known precision 144/154=93.51% is misleading without this negligible recall and 12348/12502 predicted FREE cells in reference UNKNOWN. False-FREE on supported actor surface 10/30136 (0.0332%); low count does not establish safety. Predicted road classes overlap only 45.77% of near-ground sample support, not road segmentation IoU. Very poor geometry transfer; preserve failures, no threshold or model changes.
Frozen protocol written before any holdout inference/scoring: SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a, both plan hashes, source/checkpoint/runtime hashes, 9B audit and development QA fingerprints, all 80 x 40 original lossless keyframes, unchanged Phase 3 surface_1 rules. Frozen runner verifies commit, all source and asset hashes and QA; exclusive status file avoids duplicate holdout work.

Reference surface proxy is depth-supported exact cuboid overlap, not exact semantic instance labels. No semantic lane/road labels, dense traversability or hidden-space negative support. No performance promotion. Holdout scoring may run only after all RGB prediction outputs complete. No 9D/Phase 10 or PDF.


**Supporting historical record:** [phase9_C_dev_freeze_milestone.md](../../V2/phase9_C_dev_freeze_milestone.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/67acf7292cf0ce3bab5592451a1574627945d77e/docs/V2/phase9_C_dev_freeze_milestone.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 67acf729</summary>

##### Phase 9C development closeout and frozen holdout protocol — 2026-12-17 (America/Chicago)
All 40 development episodes / 1600 lossless 2 Hz RGB keyframes completed frozen RGB inference in 569.72 s. Separate evaluator ran after prediction. Integrity QA PASS: every saved grid's state and numerical counts recomputed, synthetic ray-box check, 200 review PNGs decoded, 5205 files hashed (687,017,568 bytes). Additional weather and pedestrian review examples inspected visually.

These checks establish execution integrity, not accuracy or performance acceptance.
Development metrics: depth MAE 8.3437 m, RMSE 13.1618 m, AbsRel 0.5161 over 94,620,914 sampled valid depth pixels (correlated); visible actor matching 1280/1399 (91.49%); occupied visible-surface support recall 1010/30136 (3.35%), known precision 1010/(1010+1178)=46.16%; ground-supported FREE recall 144/1602796 (0.0090%).

FREE known precision 144/154=93.51% is misleading without this negligible recall and 12348/12502 predicted FREE cells in reference UNKNOWN. False-FREE on supported actor surface 10/30136 (0.0332%); low count does not establish safety. Predicted road classes overlap only 45.77% of near-ground sample support, not road segmentation IoU. Very poor geometry transfer; preserve failures, no threshold or model changes.
Frozen protocol written before any holdout inference/scoring: SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a, both plan hashes, source/checkpoint/runtime hashes, 9B audit and development QA fingerprints, all 80 x 40 original lossless keyframes, unchanged Phase 3 surface_1 rules. Frozen runner verifies commit, all source and asset hashes and QA; exclusive status file avoids duplicate holdout work.

Reference surface proxy is depth-supported exact cuboid overlap, not exact semantic instance labels. No semantic lane/road labels, dense traversability or hidden-space negative support. No performance promotion. Holdout scoring may run only after all RGB prediction outputs complete. No 9D/Phase 10 or PDF.

</details>


#### Phase9C measured holdout QA closeout no performance promotion

Revision [fb895875](https://github.com/HiHammy/DriveScene_V2/commit/fb895875ab1eeda2493fb4ebe1686b47d8b9b47d) · recorded 2026-12-17 04:42:02 -0600.


**Saved journal entry — Phase 9C — measured validation closeout (2026-12-17, America/Chicago)** ([source lines 30–30](../../V2/phase9_project_log.md#L30-L30); complete text matched).

**Disposition:** Completed the frozen 9C measurement and evidence-integrity task; performance is NOT accepted. Holdout inference, evaluator and QA completed by 04:12 CST; post-run review and checksum reconciliation subsequently passed. Stop work here. No 9D, Phase 10 or PDF. No model, detector confidence, ground threshold, reference or holdout-plan changes after freeze.


**Saved journal entry — Scope and provenance** ([source lines 32–33](../../V2/phase9_project_log.md#L32-L33); complete text matched).

- 9B generation PASS: 80 holdout episodes / 3,200 original paired lossless keyframes, 19,680 source checksums, total 9B 19,587,865,973 bytes (18.24 GiB vs 20 GiB cap). Both plans frozen and hash-matched; development 40 episodes / 1,600 keyframes. All 120 episodes represented in 9C primary 2 Hz experiment; no duplicate watchdog or simulator rerun.
- 9C frozen protocol SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a committed before holdout inference (67acf72); reused unchanged Phase 1 recovered SegFormer-B2, Phase 2 frozen metric depth, Phase 3 YOLOv8m and current-frame surface_1. Predictor consumed lossless RGB + audited camera intrinsics and ego/camera poses only; evaluator separately consumed simulator depth/cuboid truth after all RGB predictions completed. All source, checkpoint, plan, dev QA and runtime fingerprints verified by the frozen runner. Holdout RGB replay took 1119.60 s.


**Saved journal entry — Measured results** ([source lines 35–48](../../V2/phase9_project_log.md#L35-L48); complete text matched).

| Measure | Development (1,600 frames) | Holdout (3,200 frames) |
|---|---:|---:|
| Depth MAE (m) | 8.344 | 6.915 |
| Absolute relative depth error | 51.61% | 57.70% |
| Depth RMSE (m) | 13.162 | 10.153 |
| Visible eligible actor matching | 1280/1399 (91.49%) | 2678/2796 (95.78%) |
| Ground-supported FREE recall | 144/1602796 (0.0090%) | 760/3215094 (0.0236%) |
| FREE known precision | 144/154 (93.51%) | 760/3155 (24.09%) |
| False FREE at supported actor surface | 10/30136 (0.0332%) | 2395/61190 (3.914%) |
| Visible actor surface OCCUPIED recall | 1010/30136 (3.35%) | 407/61190 (0.665%) |
| OCCUPIED known precision | 1010/2188 (46.16%) | 407/1013 (40.18%) |
| Near-ground pixel support with road-class semantics | 45.77% | 61.30% |
- Holdout actor nearest visible-surface XY distance: median 11.215 m, P90 23.686 m across 2678 valid matched actors. Not center error; reference is sampled rendered surface support inside the exact actor cuboid. The depth MAE by truth range 1–10, 10–20, 20–40, 40–60, 60–80 m is 3.242, 10.203, 13.388, 12.014, 11.479 respectively (counts in summary). Sample pixels/frames/cells are correlated. No IID statistical claims.
- 233365/236520 predicted FREE cells and 1102320/1103333 predicted OCCUPIED cells are reference UNKNOWN, not automatically false. The tiny supported overlap makes known precision alone deeply misleading. The occlusion and merge families generate particularly many predicted occupied cells; visual inspection of holdout_occlusion_reappearance_00_challenge frame 567 shows wide guardrail-spanning detection boxes and extensive displaced occupied evidence. This is an illustrative observed failure, not proof of a complete causal breakdown. Lead braking frame 802 detects the actor but places predicted occupied evidence noticeably farther than the simulator reference; weather frame 860 shows road segmentation and detection with empty predicted BEV. People-crossing and weather conditions had zero supported occupied hits in both challenge/control rows despite detection matches. 2D detections transfer substantially better than metric geometry. Do not use 9C output for safety or downstream control.


**Saved journal entry — Limits of interpretation** ([source lines 50–50](../../V2/phase9_project_log.md#L50-L50); complete text matched).

- No exact semantic lane/road masks or instance masks were captured in the frozen 9B design, so no semantic IoU, lane geometry error, complete object visibility or dense traversable-free ground truth claim. The evaluator uses sampled depth near ego z=0 for ground support, and visible depth/cuboid overlap for actor surface support. Unknown stays unknown; no actor footprint filling or hidden-space negatives. The depth optical-axis convention was supported by development-only ground consistency, not proved from rendering source. True actor center offsets are separate from visible-surface error. No model training/threshold selection on held-out evidence; execution passed QA while geometry quality failed.


**Saved journal entry — Evidence and reproducibility** ([source lines 52–54](../../V2/phase9_project_log.md#L52-L54); opening text matched; current wording may be later).

- Holdout QA PASS: all 3,200 state/metric grids independently recomputed, sampled ray-box check passed, 400 review PNGs decoded, 10,405 files hashed. Post-run review rehashed all 10,405 evidence files (1,371,627,550 bytes), reconciled complete episode/frame counts, 3,840 actor rows, 16,000 depth-range rows and aggregate metrics. Development QA PASS: 1,600 grids; 200 review PNGs; 5,205 files hashed (687,017,568 bytes). 9C primary evidence ~1.92 GiB excluding smoke/logs; no changes to 9B cap usage. Visually reviewed development and held-out camera/BEV overlays including representative failures.
- Canonical complete evidence: [LOCAL_ARCHIVE]/Downloads\DriveScene_Phase9_Evidence\9C (development and holdout folders with per-frame NPZ sampled depth/full segmentation/current tri-state grid, detection JSON, reference grids, camera/BEV PNGs, numerical per-frame/per-actor/depth-range CSVs, summary JSON, full file hash manifests, stage logs). Source RGB and exact simulator depth/actor references remain in 9B, not duplicated. WSL repo tracks compact summaries, hashes, frozen runner, scripts, review script and project log. This is a local Git checkpoint, not verified independent off-device or GitHub backup.
- Reproduction: frozen script/weights/config/runtime manifest in docs/V2/phase9_C_frozen_protocol.json; frozen runner uses exclusive status lock and refuses overwrite of existing holdout. Preserve canonical artifacts; reproduce only in separate isolated evidence root if needed. Do not silently rerun or tune against consumed holdout. No further work without user direction.


**Supporting historical record:** [phase9_C_closeout.md](../../V2/phase9_C_closeout.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/fb895875ab1eeda2493fb4ebe1686b47d8b9b47d/docs/V2/phase9_C_closeout.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at fb895875</summary>

##### Phase 9C — measured validation closeout (2026-12-17, America/Chicago)
**Disposition:** Completed the frozen 9C measurement and evidence-integrity task; performance is NOT accepted. Holdout inference, evaluator and QA completed by 04:12 CST; post-run review and checksum reconciliation subsequently passed. Stop work here. No 9D, Phase 10 or PDF. No model, detector confidence, ground threshold, reference or holdout-plan changes after freeze.
##### Scope and provenance
- 9B generation PASS: 80 holdout episodes / 3,200 original paired lossless keyframes, 19,680 source checksums, total 9B 19,587,865,973 bytes (18.24 GiB vs 20 GiB cap). Both plans frozen and hash-matched; development 40 episodes / 1,600 keyframes. All 120 episodes represented in 9C primary 2 Hz experiment; no duplicate watchdog or simulator rerun.
- 9C frozen protocol SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a committed before holdout inference (67acf72); reused unchanged Phase 1 recovered SegFormer-B2, Phase 2 frozen metric depth, Phase 3 YOLOv8m and current-frame surface_1. Predictor consumed lossless RGB + audited camera intrinsics and ego/camera poses only; evaluator separately consumed simulator depth/cuboid truth after all RGB predictions completed. All source, checkpoint, plan, dev QA and runtime fingerprints verified by the frozen runner. Holdout RGB replay took 1119.60 s.
##### Measured results
| Measure | Development (1,600 frames) | Holdout (3,200 frames) |
|---|---:|---:|
| Depth MAE (m) | 8.344 | 6.915 |
| Absolute relative depth error | 51.61% | 57.70% |
| Depth RMSE (m) | 13.162 | 10.153 |
| Visible eligible actor matching | 1280/1399 (91.49%) | 2678/2796 (95.78%) |
| Ground-supported FREE recall | 144/1602796 (0.0090%) | 760/3215094 (0.0236%) |
| FREE known precision | 144/154 (93.51%) | 760/3155 (24.09%) |
| False FREE at supported actor surface | 10/30136 (0.0332%) | 2395/61190 (3.914%) |
| Visible actor surface OCCUPIED recall | 1010/30136 (3.35%) | 407/61190 (0.665%) |
| OCCUPIED known precision | 1010/2188 (46.16%) | 407/1013 (40.18%) |
| Near-ground pixel support with road-class semantics | 45.77% | 61.30% |
- Holdout actor nearest visible-surface XY distance: median 11.215 m, P90 23.686 m across 2678 valid matched actors. Not center error; reference is sampled rendered surface support inside the exact actor cuboid. The depth MAE by truth range 1–10, 10–20, 20–40, 40–60, 60–80 m is 3.242, 10.203, 13.388, 12.014, 11.479 respectively (counts in summary). Sample pixels/frames/cells are correlated. No IID statistical claims.
- 233365/236520 predicted FREE cells and 1102320/1103333 predicted OCCUPIED cells are reference UNKNOWN, not automatically false. The tiny supported overlap makes known precision alone deeply misleading. The occlusion and merge families generate particularly many predicted occupied cells; visual inspection of holdout_occlusion_reappearance_00_challenge frame 567 shows wide guardrail-spanning detection boxes and extensive displaced occupied evidence. This is an illustrative observed failure, not proof of a complete causal breakdown. Lead braking frame 802 detects the actor but places predicted occupied evidence noticeably farther than the simulator reference; weather frame 860 shows road segmentation and detection with empty predicted BEV. People-crossing and weather conditions had zero supported occupied hits in both challenge/control rows despite detection matches. 2D detections transfer substantially better than metric geometry. Do not use 9C output for safety or downstream control.
##### Limits of interpretation
- No exact semantic lane/road masks or instance masks were captured in the frozen 9B design, so no semantic IoU, lane geometry error, complete object visibility or dense traversable-free ground truth claim. The evaluator uses sampled depth near ego z=0 for ground support, and visible depth/cuboid overlap for actor surface support. Unknown stays unknown; no actor footprint filling or hidden-space negatives. The depth optical-axis convention was supported by development-only ground consistency, not proved from rendering source. True actor center offsets are separate from visible-surface error. No model training/threshold selection on held-out evidence; execution passed QA while geometry quality failed.
##### Evidence and reproducibility
- Holdout QA PASS: all 3,200 state/metric grids independently recomputed, sampled ray-box check passed, 400 review PNGs decoded, 10,405 files hashed. Post-run review rehashed all 10,405 evidence files (1,371,627,550 bytes), reconciled complete episode/frame counts, 3,840 actor rows, 16,000 depth-range rows and aggregate metrics. Development QA PASS: 1,600 grids; 200 review PNGs; 5,205 files hashed (687,017,568 bytes). 9C primary evidence ~1.92 GiB excluding smoke/logs; no changes to 9B cap usage. Visually reviewed development and held-out camera/BEV overlays including representative failures.
- Canonical complete evidence: [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase9_Evidence\9C (development and holdout folders with per-frame NPZ sampled depth/full segmentation/current tri-state grid, detection JSON, reference grids, camera/BEV PNGs, numerical per-frame/per-actor/depth-range CSVs, summary JSON, full file hash manifests, stage logs). Source RGB and exact simulator depth/actor references remain in 9B, not duplicated. WSL repo tracks compact summaries, hashes, frozen runner, scripts, review script and project log. This is a local Git checkpoint, not verified independent off-device or GitHub backup.
- Reproduction: frozen script/weights/config/runtime manifest in docs/V2/phase9_C_frozen_protocol.json; frozen runner uses exclusive status lock and refuses overwrite of existing holdout. Preserve canonical artifacts; reproduce only in separate isolated evidence root if needed. Do not silently rerun or tune against consumed holdout. No further work without user direction.

</details>


#### Phase 9CB development diagnostics and frozen 9D transfer variants

Revision [94c8f688](https://github.com/HiHammy/DriveScene_V2/commit/94c8f688540d07dd44ecc42469413a127de16490) · recorded 2026-12-17 09:46:04 -0600.

**Implementation / configuration touched:** [phase9_CB_attempt2.py](https://github.com/HiHammy/DriveScene_V2/blob/94c8f688540d07dd44ecc42469413a127de16490/src/v2/phase9_CB_attempt2.py), [phase9_CB_diagnose.py](https://github.com/HiHammy/DriveScene_V2/blob/94c8f688540d07dd44ecc42469413a127de16490/src/v2/phase9_CB_diagnose.py), [phase9_D_transfer.py](https://github.com/HiHammy/DriveScene_V2/blob/94c8f688540d07dd44ecc42469413a127de16490/src/v2/phase9_D_transfer.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9 freeze EFGH and persistent bounded supervisor

Revision [7e6faf4e](https://github.com/HiHammy/DriveScene_V2/commit/7e6faf4ed935368bc2d228ede9ea7d385a3067a1) · recorded 2026-12-17 09:51:56 -0600.

**Implementation / configuration touched:** [phase9_EFG_transfer.py](https://github.com/HiHammy/DriveScene_V2/blob/7e6faf4ed935368bc2d228ede9ea7d385a3067a1/src/v2/phase9_EFG_transfer.py), [phase9_H_review.py](https://github.com/HiHammy/DriveScene_V2/blob/7e6faf4ed935368bc2d228ede9ea7d385a3067a1/src/v2/phase9_H_review.py), [phase9_remaining_supervisor.py](https://github.com/HiHammy/DriveScene_V2/blob/7e6faf4ed935368bc2d228ede9ea7d385a3067a1/src/v2/phase9_remaining_supervisor.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9CB closeout no geometry promotion

Revision [e98b8810](https://github.com/HiHammy/DriveScene_V2/commit/e98b8810144e1d3d48230c99af4f4278714e44d4) · recorded 2026-12-17 09:51:56 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 58–58](../../V2/phase9_project_log.md#L58-L58); complete text matched).

Development diagnostics complete: 40 episodes, 1600 frames; fixed paired episode 00/01 fit and 02/03 validation. On validation the exact frozen free/occupied recall was 0.0089%/2.73%. Same-lattice oracle depth with original gates gave 28.81%/24.87%; without semantic gates 88.96%/25.14%. Thus depth, semantics and box-surface support contribute.

Fit-monotonic improved depth MAE 8.28→6.15 m and occupied recall to 25.37%, but free recall only 13.80% and false FREE at supported actor surface increased to 1.69%. Causal ground scale improved recall further but false FREE 9.17%. Second attempt flat-plane and box-contact gave ~23%/6.36% free/occupied recall, false FREE ~5.3%. Neither attempt justifies performance promotion or a fresh confirmation collection: meaningful errors remain.

Retain original Phase 9C pipeline as frozen diagnostic input for 9D–G. No correction evaluated on consumed holdout. This is not a proof of sensor or architecture validity; no deployment or control. A fresh CARLA collection is required before testing any promoted correction. 9C-B per-frame CSV and fit parameters preserved at canonical evidence root.


**Supporting historical record:** [phase9_CB_disposition.md](../../V2/phase9_CB_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/e98b8810144e1d3d48230c99af4f4278714e44d4/docs/V2/phase9_CB_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at e98b8810</summary>

##### 9C-B geometry attribution and bounded recovery
Development diagnostics complete: 40 episodes, 1600 frames; fixed paired episode 00/01 fit and 02/03 validation. On validation the exact frozen free/occupied recall was 0.0089%/2.73%. Same-lattice oracle depth with original gates gave 28.81%/24.87%; without semantic gates 88.96%/25.14%. Thus depth, semantics and box-surface support contribute.

Fit-monotonic improved depth MAE 8.28→6.15 m and occupied recall to 25.37%, but free recall only 13.80% and false FREE at supported actor surface increased to 1.69%. Causal ground scale improved recall further but false FREE 9.17%. Second attempt flat-plane and box-contact gave ~23%/6.36% free/occupied recall, false FREE ~5.3%. Neither attempt justifies performance promotion or a fresh confirmation collection: meaningful errors remain.

Retain original Phase 9C pipeline as frozen diagnostic input for 9D–G. No correction evaluated on consumed holdout. This is not a proof of sensor or architecture validity; no deployment or control. A fresh CARLA collection is required before testing any promoted correction. 9C-B per-frame CSV and fit parameters preserved at canonical evidence root.

</details>


#### Phase9 dev smoke pass isolate ray evaluator dependency

Revision [ed808336](https://github.com/HiHammy/DriveScene_V2/commit/ed808336de71e13af848c7b1215909fbb99d085b) · recorded 2026-12-17 09:54:39 -0600.

**Implementation / configuration touched:** [phase9_D_transfer.py](https://github.com/HiHammy/DriveScene_V2/blob/ed808336de71e13af848c7b1215909fbb99d085b/src/v2/phase9_D_transfer.py), [phase9_remaining_smoke.py](https://github.com/HiHammy/DriveScene_V2/blob/ed808336de71e13af848c7b1215909fbb99d085b/src/v2/phase9_remaining_smoke.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9 freeze read only reconciliation and research gates

Revision [5a47935a](https://github.com/HiHammy/DriveScene_V2/commit/5a47935a92a8ad9cbef6ce3385a400fce1534230) · recorded 2026-12-17 09:55:42 -0600.

**Implementation / configuration touched:** [phase9_H_review.py](https://github.com/HiHammy/DriveScene_V2/blob/5a47935a92a8ad9cbef6ce3385a400fce1534230/src/v2/phase9_H_review.py), [phase9_review_qa.py](https://github.com/HiHammy/DriveScene_V2/blob/5a47935a92a8ad9cbef6ce3385a400fce1534230/src/v2/phase9_review_qa.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9 restart recovery preserve checkpoint and stale lock

Revision [cf5ba527](https://github.com/HiHammy/DriveScene_V2/commit/cf5ba527bd60edb301fcedaaf497835c90301cf9) · recorded 2026-12-17 09:56:49 -0600.

**Implementation / configuration touched:** [phase9_remaining_supervisor.py](https://github.com/HiHammy/DriveScene_V2/blob/cf5ba527bd60edb301fcedaaf497835c90301cf9/src/v2/phase9_remaining_supervisor.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9 checkpoint 9D development predict

Revision [ed82cc59](https://github.com/HiHammy/DriveScene_V2/commit/ed82cc59f1ee873cab6bc0874978a11df9d3c9ea) · recorded 2026-12-17 09:57:42 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 60–60](../../V2/phase9_project_log.md#L60-L60); complete text matched).

- 9D_development_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/development/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9D development score

Revision [0823da0e](https://github.com/HiHammy/DriveScene_V2/commit/0823da0ec264b1de11ad1ceadcd1b4bb8b671820) · recorded 2026-12-17 09:58:07 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 62–62](../../V2/phase9_project_log.md#L62-L62); complete text matched).

- 9D_development_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/development/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9D holdout predict

Revision [03329ca1](https://github.com/HiHammy/DriveScene_V2/commit/03329ca13f549782b79af787c53196eb70bcc867) · recorded 2026-12-17 10:09:29 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 64–64](../../V2/phase9_project_log.md#L64-L64); complete text matched).

- 9D_holdout_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/holdout/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9D holdout score

Revision [71b4010d](https://github.com/HiHammy/DriveScene_V2/commit/71b4010d2e36fe447e24626f312c84591dc33f26) · recorded 2026-12-17 10:10:21 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 66–66](../../V2/phase9_project_log.md#L66-L66); complete text matched).

- 9D_holdout_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/holdout/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9E development predict

Revision [d09155ac](https://github.com/HiHammy/DriveScene_V2/commit/d09155ac134eb491145a998f5e6cad2721968f54) · recorded 2026-12-17 10:11:38 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 68–68](../../V2/phase9_project_log.md#L68-L68); complete text matched).

- 9E_development_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/development/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9EF development score

Revision [00c9c21c](https://github.com/HiHammy/DriveScene_V2/commit/00c9c21cbeb6d0df3b803cf21f29d4941dc826d8) · recorded 2026-12-17 10:11:45 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 70–70](../../V2/phase9_project_log.md#L70-L70); complete text matched).

- 9EF_development_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/development/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9F development

Revision [ad7ab56a](https://github.com/HiHammy/DriveScene_V2/commit/ad7ab56ac5524343c27040cb3d566ecd56502bb7) · recorded 2026-12-17 10:11:46 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 72–72](../../V2/phase9_project_log.md#L72-L72); complete text matched).

- 9F_development executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9F/development; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9E holdout predict

Revision [9bf601a6](https://github.com/HiHammy/DriveScene_V2/commit/9bf601a61cf365abb80554b551bcb18ba99286f1) · recorded 2026-12-17 10:13:52 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 74–74](../../V2/phase9_project_log.md#L74-L74); complete text matched).

- 9E_holdout_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/holdout/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9EF holdout score

Revision [c1e34193](https://github.com/HiHammy/DriveScene_V2/commit/c1e341932423f5fade9bd76f9d78d53e2aa03e43) · recorded 2026-12-17 10:14:05 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 76–76](../../V2/phase9_project_log.md#L76-L76); complete text matched).

- 9EF_holdout_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/holdout/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9F holdout

Revision [1371c9f4](https://github.com/HiHammy/DriveScene_V2/commit/1371c9f4cdd5ea2b44d36edb493d7a3c973b16a6) · recorded 2026-12-17 10:14:05 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 78–78](../../V2/phase9_project_log.md#L78-L78); complete text matched).

- 9F_holdout executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9F/holdout; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9G integrated

Revision [649441f1](https://github.com/HiHammy/DriveScene_V2/commit/649441f17674e22e5d276f0916fbfc082f058df9) · recorded 2026-12-17 10:14:06 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 80–80](../../V2/phase9_project_log.md#L80-L80); complete text matched).

- 9G_integrated executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9G; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase9 checkpoint 9H exports

Revision [7910156a](https://github.com/HiHammy/DriveScene_V2/commit/7910156ab3425795f0988fb67fd31f49d2c5a4d6) · recorded 2026-12-17 10:15:02 -0600.


**Saved journal entry — 9C-B geometry attribution and bounded recovery** ([source lines 82–82](../../V2/phase9_project_log.md#L82-L82); complete text matched).

- 9H_exports executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9H; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


#### Phase 9X isolated queued expansion protocol and scripts

Revision [94d34cdf](https://github.com/HiHammy/DriveScene_V2/commit/94d34cdfc5906e761d5aa66223b8b3108d5cd89d) · recorded 2026-12-17 10:20:33 -0600.

**Implementation / configuration touched:** [phase9_X_adapt.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_adapt.py), [phase9_X_analysis.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_analysis.py), [phase9_X_capture.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_capture.py), [phase9_X_downstream.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_downstream.py), [phase9_X_score.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_score.py), [phase9_X_supervisor.py](https://github.com/HiHammy/DriveScene_V2/blob/94d34cdfc5906e761d5aa66223b8b3108d5cd89d/src/v2/phase9_X_supervisor.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9X stress protocol and queued evaluator

Revision [b79f8ae7](https://github.com/HiHammy/DriveScene_V2/commit/b79f8ae763a27f75f15108c7fa100812438de542) · recorded 2026-12-17 10:23:05 -0600.

**Implementation / configuration touched:** [phase9_X_stress.py](https://github.com/HiHammy/DriveScene_V2/blob/b79f8ae763a27f75f15108c7fa100812438de542/src/v2/phase9_X_stress.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase9X preregistered visibility guard ablation

Revision [763421cb](https://github.com/HiHammy/DriveScene_V2/commit/763421cb044a4aafbd3b0fb5f6626bbe6162d730) · recorded 2026-12-17 10:48:55 -0600.

**Implementation / configuration touched:** [phase9_X_visibility_guard.py](https://github.com/HiHammy/DriveScene_V2/blob/763421cb044a4aafbd3b0fb5f6626bbe6162d730/src/v2/phase9_X_visibility_guard.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase 9X isolated queued expansion protocol and scripts

Revision [88e2eda1](https://github.com/HiHammy/DriveScene_V2/commit/88e2eda15a7cf68930ef01e20b6788173cf701f1) · recorded 2026-12-17 11:16:36 -0600.

**Implementation / configuration touched:** [phase9_X_analysis.py](https://github.com/HiHammy/DriveScene_V2/blob/88e2eda15a7cf68930ef01e20b6788173cf701f1/src/v2/phase9_X_analysis.py), [phase9_X_capture.py](https://github.com/HiHammy/DriveScene_V2/blob/88e2eda15a7cf68930ef01e20b6788173cf701f1/src/v2/phase9_X_capture.py), [phase9_X_capture_support_worker.py](https://github.com/HiHammy/DriveScene_V2/blob/88e2eda15a7cf68930ef01e20b6788173cf701f1/src/v2/phase9_X_capture_support_worker.py), [phase9_X_visibility_guard.py](https://github.com/HiHammy/DriveScene_V2/blob/88e2eda15a7cf68930ef01e20b6788173cf701f1/src/v2/phase9_X_visibility_guard.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze Phase 11 post CARLA audit and reproduce original Phase 7 evaluation

Revision [2e7c85b3](https://github.com/HiHammy/DriveScene_V2/commit/2e7c85b315d235b5547f21b5e9faabf4c162607c) · recorded 2026-12-17 11:24:37 -0600.

**Implementation / configuration touched:** [phase11_E_phase9_integration.py](https://github.com/HiHammy/DriveScene_V2/blob/2e7c85b315d235b5547f21b5e9faabf4c162607c/src/v2/phase11_E_phase9_integration.py), [phase9_X_visibility_guard.py](https://github.com/HiHammy/DriveScene_V2/blob/2e7c85b315d235b5547f21b5e9faabf4c162607c/src/v2/phase9_X_visibility_guard.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase 9X isolated queued expansion protocol and scripts

Revision [85e43869](https://github.com/HiHammy/DriveScene_V2/commit/85e4386962bebfb12a67c159ae319f1731b55096) · recorded 2026-12-17 14:59:37 -0600.

**Implementation / configuration touched:** [phase9_X_capture.py](https://github.com/HiHammy/DriveScene_V2/blob/85e4386962bebfb12a67c159ae319f1731b55096/src/v2/phase9_X_capture.py), [phase9_X_capture_sync_support_base.py](https://github.com/HiHammy/DriveScene_V2/blob/85e4386962bebfb12a67c159ae319f1731b55096/src/v2/phase9_X_capture_sync_support_base.py), [phase9_X_capture_sync_support_worker.py](https://github.com/HiHammy/DriveScene_V2/blob/85e4386962bebfb12a67c159ae319f1731b55096/src/v2/phase9_X_capture_sync_support_worker.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Record Phase 9–12 remaining work and release gates

Revision [e3271ba5](https://github.com/HiHammy/DriveScene_V2/commit/e3271ba55edc2e9e72adecb5ce3385ed9733c777) · recorded 2026-12-17 15:39:32 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Consolidate Phase 9X live narrative and low usage visual evidence workflow

Revision [4293f8f1](https://github.com/HiHammy/DriveScene_V2/commit/4293f8f124ac6b7287af154a7f76af70c6f605d4) · recorded 2026-12-17 15:58:22 -0600.


**Saved journal entry — Phase 9X live checkpoint — 2026-12-17** ([source lines 86–86](../../V2/phase9_project_log.md#L86-L86); complete text matched).

See [Phase 9X engineering worklog](../../V2/phase9_X_live_worklog.md): frozen development adaptation and visibility ablation, original cohort propagation, 80/80 fresh capture, 70 supported-event episodes / 35 complete pairs, two bounded failure recovery decisions, 19,680 sensor hashes, and completed original/adapted RGB replay. Downstream scoring still running. Full numerical and visual review remains pending; no performance promotion.


**Supporting historical record:** [phase9_X_live_worklog.md](../../V2/phase9_X_live_worklog.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/4293f8f124ac6b7287af154a7f76af70c6f605d4/docs/V2/phase9_X_live_worklog.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 4293f8f1</summary>

##### Phase 9X engineering worklog — live checkpoint
Recorded 2026-12-17T21:58:22.327091+00:00. Snapshot of the currently running Phase 9 extension; this is not a completed final result.

##### Motivation and decision boundary
Original Phase9C geometry failed performance acceptance, despite valid sensor data and successful execution. The original 9D–9H evaluation therefore transfers the frozen original metric inputs without silently substituting a corrected candidate. The 9C-B diagnostic record and original geometry dispositions are in phase9_CB_disposition.md and phase9_C_closeout.md.

The 9X extension is a deliberately designed adaptation-and-confirmation experiment rather than an unbounded parameter search.
Two compact supervised metric-depth residual MLPs compare minimal depth/XY information with semantic/geometry features. Fit uses 20 pre-existing development episodes (pair identifiers 00/01) with 200 sampled frames; selection/validation uses separate 20 (02/03), 800 frames. The best checkpoint for each candidate was selected without fresh labels. The frozen selection is semantic_geometry.

Neither candidate passed the complete development performance gate; thus neither was promoted. Fresh confirmation is still useful to measure transfer and propagation, not permission to relax prior gates.

##### Development result: matched stride-four lattice
| Candidate | Depth MAE (m) | Known free recall | Occupied recall | False FREE / reference surface | Complete development gate |
|---|---:|---:|---:|---:|---|
| lattice_original | 8.2845 | 0.0089% | 2.7932% | 0.0542% | baseline |
| depth_xy | 4.0803 | 19.7787% | 33.3492% | 4.6441% | False |
| semantic_geometry | 3.8441 | 21.5396% | 35.4373% | 3.9932% | False |

Same 800 validation frames, identical denominators within the lattice comparison. These are not full-resolution original holdout numbers; do not confuse grid scales or false FREE rates from distinct reference supports. The improved geometry is substantial but the false-free surface rate remains a regression. No performance promotion.

##### Conservative visibility guard
False FREE from missed or misprojected actor surface may be reduced by conservative occupied-cell clearance and line-of-sight shadow. Veto maps FREE to UNKNOWN, not OCCUPIED.
2x2 fixed factorial: neither guard, each individually, and combination. One-meter radial clearance around predicted occupied cells (two 0.5m cells); actor shadow starts 2m before median corrected center-box depth and extends behind its projected horizontal span plus 10% width on each side. Margins chosen a priori as physical uncertainty allowances, not tuned against fresh data.
Choose on preexisting fit pairs 00/01 only. Require false-free <=.02 and retain >=80% of adapted baseline free recall; select highest recall if feasible; otherwise minimize false-free among candidates retaining >=50% of baseline recall, report no promotion. Validate once on pairs 02/03 and separately on fresh 80 scenes. No adjustment after validation. Occupancy unchanged.

Require same gates on development validation and fresh cohort; never certify safety.
| Guard | Validation FREE recall | False FREE on surface | FREE recall retention | Occupied recall |
|---|---:|---:|---:|---:|
| none | 21.5396% | 3.9932% | 100.0000% | 35.4373% |
| clearance | 21.1068% | 1.1390% | 97.9909% | 35.4373% |
| shadow | 21.1615% | 0.7390% | 98.2447% | 35.4373% |
| combined | 20.8897% | 0.3593% | 96.9828% | 35.4373% |

The fit-selected guard was shadow; the separate development validation gate was True. It withdraws FREE to UNKNOWN rather than fabricating occupancy. The guard is frozen and queued for the fresh cohort; this is not final acceptance.

##### Frozen fresh confirmation design and capture
80 planned new episodes / 40 matched challenge-control pairs; 200 RGB frames per episode and 40 primary RGB/depth pairs (3,200 primary frames total). New scenario seeds, route starts and scripted event parameter draws; reused CARLA maps/assets and scenarios, so not a real-world or independent-map validation. Plan SHA-256: e898fc7125c6a8a42daf76f35e17b3ba57480b33f406dd7be356573cbe67fa46.

No fresh result used to fit, choose thresholds, change model or reroll scenarios.
Five scenario families: lead braking, pedestrian crossing, occlusion/reappearance, merge cut-in, weather. Primary estimates retain all 80 fixed scenarios. Report exact realized scenario support and a separate complete-supported-pair sensitivity; pair-cluster bootstrap describes variability, not IID frames. Keep camera reference labels separate from prediction.

##### Engineering failures and recovery decisions
1. CARLA collection initially stopped because of pre-first-tick simulator initialization/RPC failures. Frozen scenarios and previously completed data were preserved; exact-spec retries were bounded. The first interruption at 22 episodes ultimately recovered on an identical scenario retry.
2. At 36/80, fresh_occlusion_reappearance_02_challenge completed twice but neither capture contained the intended reappearance: occlusion proxy present in all 200 frames. This is a semantic/event-support failure, not sensor corruption. No third reroll, replacement or threshold adjustment. The first captured sensor-valid episode was retained and original logs preserved. Before fresh inference, the gate was revised to distinguish integrity from event support. The entire planned cohort stays in the primary evaluation; the complete-supported-pair subset is a sensitivity check. Any unsupported preregistered events preclude overall promotion.
3. At 50/80, fresh_merge_cut_in_01_challenge failed twice before first recorded camera pair at world.apply_settings, with refused simulator connection / RPC time-out. Hypothesis: asynchronous actor initialization timing implicated; not a proven engine root cause. A separate worker sets the identical fixed-delta synchronous settings before actor spawning. Only invoked after two documented equivalent pre-camera failures, with two bounded recovery attempts. No changes to map, seed, actors, trajectory, camera, weather, labels, plan or learned models. One episode used this revised initialization ordering and passed: fresh_merge_cut_in_01_challenge. Explicit engine-revision hash sidecars retained.
4. Supervisor resumed from 50 integrity-valid episodes without repeating them, completed capture, audited the dataset, then performed independent original/adapted RGB inference. Stress/guard/integration jobs only progress once the requisite upstream completion markers are verified; failures stop dependent jobs rather than treating stale/incomplete output as new evidence.

##### Confirmed dataset and stage snapshot
- Sensor capture complete: 80/80; 3200 primary frames; 11,991,967,711 bytes counted within collection (includes retained attempts/provenance).
- Integrity audit status PASS; 19,680 verified recorded file hashes.
- Realized event support: 70/80 episodes, 35/40 complete supported pairs; unsupported episodes 10. The primary 80-episode cohort must still be included.
- Unsupported pairs: fresh_occlusion_reappearance_02, fresh_occlusion_reappearance_04, fresh_occlusion_reappearance_05, fresh_occlusion_reappearance_06, fresh_occlusion_reappearance_07.
- Original and adapted RGB replay completed: 3200 and 3200 frames respectively.
- Current supervisor stage as of checkpoint: original_geometry_score / RUNNING.
- Pending: original/adapted geometry, tracking, motion and uncertainty; fresh paired analysis and manifest; pre-registered robustness stress (deterministic IID 20% missing metric observations, 2-second burst, 20% depth offset) and guard; Phase11 independent matched accuracy/attrition verification. No final numerical result or scientific acceptance asserted here.

##### Original-cohort diagnostic context during fresh run
Separate diagnostic on the original 80-episode holdout (not fresh results): 2,796 eligible actor-frame rows, 2,678 raw matches, 2,629 DS-Track-A matches, 2,531 motion-history rows, and 2,195 supported future/uncertainty rows. HGB absolute ADE 10.97 vs CV-KF 12.73 m while displacement ADE worsens to 2.97 from 1.61 m; anchor errors can cancel velocity error.

Fixed circle area 1,513 vs conditioned ellipse 539 m2 at 100% joint coverage on scored windows. Exact intersection missed 11 of 90 positive actual-disk rows; outer intersection retained all but admitted more false positives. These observations are not deployment or probabilities. See Phase11 swarm_original_carla exact paired scenario and decision tables; original evaluated holdout remains immutable.

##### Source and evidence map
This narrative is an audit index to the complete source ledgers and scripts, not a substitute for them. Canonical raw evidence: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9X. Earlier stages 9A–9H are retained adjacent. Repository sources: src/v2/phase9_X_*.py; original and revised controllers retained in collection repair directories. Keep exact image/video files locally; raw reference data never enters RGB inference.
| Evidence relative to 9X | SHA-256 at checkpoint |
|---|---|
| collection/fresh_plan.json | \`e898fc7125c6a8a42daf76f35e17b3ba57480b33f406dd7be356573cbe67fa46\` |
| collection/protocol.json | \`67b3e3bd9fdea32d925eb940d5e170406e6fe8aa648cf6229294028f6c667346\` |
| collection/semantic_support_revision.json | \`aac02eaacb4e55fa2f39d2af0001fe1d3e49cbf2bdf4bcc15c751c51fce9f787\` |
| collection/infrastructure_sync_recovery.json | \`808502c35ca10fb03b9796d9826a842495e1d689eabe4d8ffbd43bf405902c17\` |
| collection/guard_support_reporting_revision.json | \`d61849928acaea6bc772e51bc289d0d801090a19657d489b61ebacafdffcc8e4\` |
| collection/summary.json | \`3791b72066f72b28e94c2fafd78fe963eba24a4ad9c7a21a23b0d18e7f369d60\` |
| collection/audit.json | \`8ab75581229c20d99aa64e736f8d75de5f5d925bffdbdadb10954755d038f69e\` |
| fit/protocol.json | \`87804c9ddab9bbe851219b35e8ff2204c25ca2cd5bb54c36f58696b18df734d0\` |
| fit/summary.json | \`8f63ca69de0ddeb5244317b9b294566649a7b68b45487238eb1860f4c4274393\` |
| visibility_guard/design.json | \`4dab639cb4b6deaf3d59a345ba4ddc6f30f8199187b5c3bbeda893af410ac54e\` |
| visibility_guard/frozen.json | \`029ec8a8ed585a841f77a547097a0f2b9f4ce23e80211a736ccacb54e5da5efd\` |
| visibility_guard/development_summary.json | \`ed2872513e237abca5a00692a1855ad1a4fa47c24ddb54555ad9a60a8e4f82d0\` |
| stress/protocol.json | \`7b053bf395f9f43fb5adcc9d02f7f79a5e4c5e75e2458e022645825729daa933\` |
| original/9C/holdout/predictions/progress.json | \`acc79d433f1ffdeea12209929bb61aa9a734b13535e8d2cc0779e58f7950264f\` |
| adapted/9C/holdout/predictions/progress.json | \`8e1d49c4a1b3483e1a8c4a97223c59242fbdc1fdc5af131133ce0d13566fadf8\` |

Live transition history: supervisor/events.jsonl; stage output and attempt logs retained. All final reports must distinguish superseded/failed attempts and use original audited labels and exact denominators. Final 9X results and visual verification are still pending.

</details>


#### Phase 9X fresh confirmation evidence and limitations

Revision [1399bb18](https://github.com/HiHammy/DriveScene_V2/commit/1399bb189918a08d5cf3d9e565998164503139fb) · recorded 2026-12-17 16:39:22 -0600.


**Saved journal entry — Phase 9X â€“ expanded CARLA confirmation** ([source lines 89–89](../../V2/phase9_project_log.md#L89-L89); complete text matched).

Two compact supervised residual MLP metric-depth adapters trained on existing development pair 00/01 only; paired 02/03 used to select a checkpoint and candidate. Fresh 80 scenarios (40 matched challenge/control pairs, 3200 primary RGB/depth frames) froze new seeds, route starts and parameter draws before capture. The exact frozen Phase 9C evaluator and original/modified geometry downstream 9D–9F were compared.

Pair-level bootstrap, family/condition breakdowns, CSVs, and PNGs are stored in Windows 9X evidence. New scenarios reuse maps/assets; no real-world safety claim. Promotion is governed by development and fresh gates and requires human review; execution PASS alone is not performance acceptance. See summary and manifest.


**Supporting historical record:** [phase9_X_expansion.md](../../V2/phase9_X_expansion.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/1399bb189918a08d5cf3d9e565998164503139fb/docs/V2/phase9_X_expansion.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 1399bb18</summary>

##### Phase 9X – expanded CARLA confirmation
Two compact supervised residual MLP metric-depth adapters trained on existing development pair 00/01 only; paired 02/03 used to select a checkpoint and candidate. Fresh 80 scenarios (40 matched challenge/control pairs, 3200 primary RGB/depth frames) froze new seeds, route starts and parameter draws before capture. The exact frozen Phase 9C evaluator and original/modified geometry downstream 9D–9F were compared.

Pair-level bootstrap, family/condition breakdowns, CSVs, and PNGs are stored in Windows 9X evidence. New scenarios reuse maps/assets; no real-world safety claim. Promotion is governed by development and fresh gates and requires human review; execution PASS alone is not performance acceptance. See summary and manifest.

</details>


#### Recover frozen Phase 9X JSON binding and export raw camera clips

Revision [7ef27287](https://github.com/HiHammy/DriveScene_V2/commit/7ef27287693617561b440bbd7d4d8dffeb151766) · recorded 2026-12-17 17:43:46 -0600.

**Implementation / configuration touched:** [phase9_X_export_all_raw_clips.py](https://github.com/HiHammy/DriveScene_V2/blob/7ef27287693617561b440bbd7d4d8dffeb151766/src/v2/phase9_X_export_all_raw_clips.py), [phase9_X_visibility_guard_json_recovery.py](https://github.com/HiHammy/DriveScene_V2/blob/7ef27287693617561b440bbd7d4d8dffeb151766/src/v2/phase9_X_visibility_guard_json_recovery.py).


**Supporting historical record:** [phase9_X_json_recovery_milestone.md](../../V2/phase9_X_json_recovery_milestone.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/7ef27287693617561b440bbd7d4d8dffeb151766/docs/V2/phase9_X_json_recovery_milestone.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 7ef27287</summary>

##### December 17, 2026 — Phase 9X frozen visibility-guard execution recovery

The local read-only watchdog reported visibility_guard STOPPED_WITH_ERROR at 23:03:59 UTC and Phase 11 BLOCKED_UPSTREAM. Capture and RGB replay were complete (80/80 episodes; 3,200 primary frames), and both 9X supervisor and stress were numerically complete. The failure was NameError for the missing standard-library json binding, on the first fresh camera/ego matrix decode in phase9_X_visibility_guard.py:99.

This was independent of prior simulator initialization and event-support failures.

Recovered using src/v2/phase9_X_visibility_guard_json_recovery.py under the existing DriveScene .venv-phase2 interpreter. The immutable guard source is unchanged (SHA-256 601f8df75d2788a7f76b7d2359b1cbc005e928099b946fd195f4f78c022cd4a6); the new runner explicitly binds the missing module without changing scientific logic.

It verified the original source, frozen design, selected shadow guard, existing prerequisite completion and absence of fresh output/locks; archived the failed and upstream-blocked statuses and a hash manifest in visibility_guard/json_import_recovery_*. The initial attempt to use system python failed before evaluation due to missing numpy; log 9X_visibility_guard_json_recovery.log retained.

The correct environment run is logged in 9X_visibility_guard_json_recovery_venv.log. No capture, fit, scenario/event replacement, thresholds, models, or selection changes.

Fresh guard completed 80/80 episodes (3,200 primary frames, four frozen variants; status NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING). Execution PASS, development gate passed, separate fresh gate failed; disposition NO_PROMOTION. This is a measured scientific result, not another execution failure. Phase 11 frozen integration was restarted automatically and ended COMPLETE_REVIEW_PENDING: all 236 numerical checks passed, zero failed.

Five unsupported event pairs (10 episodes) are still in the primary frozen cohort and are not rerolled; supported-pair sensitivity retains 35/40 pairs.

Original RGB camera frame sequences are preserved. The raw clip export script src/v2/phase9_X_export_all_raw_clips.py is a separate visualization-only job. It reads each frozen sensor ledger in time order, renders 80 raw 10 Hz 20-second MP4 viewing copies to 9X/raw_clips, validates decoded frame counts and dimensions, and records clip and source-ledger hashes.

It does not modify or delete the raw source; no predicted overlays or scientific acceptance are implied. Export completion must be independently verified from raw_clips/status.json and manifest.json. All Phase 9 and Phase 11 results remain subject to evidence/visual review before phase closure.

</details>


#### Document Phase 9 visual audit and uncertainty coverage correction

Revision [1a088faa](https://github.com/HiHammy/DriveScene_V2/commit/1a088faa5fc927783041b42d39b39d45f77258ca) · recorded 2026-12-17 20:58:09 -0600.

**Implementation / configuration touched:** [phase9_case_contact_sheets.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_case_contact_sheets.py), [phase9_case_review.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_case_review.py), [phase9_downstream_visual_review.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_downstream_visual_review.py), [phase9_qa_montage.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_qa_montage.py), [phase9_repo_log_update.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_repo_log_update.py), [phase9_review_integrity.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_review_integrity.py), [phase9_review_inventory.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_review_inventory.py), [phase9_review_source_inventory.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_review_source_inventory.py), [phase9_uncertainty_all_cohorts_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_uncertainty_all_cohorts_audit.py), [phase9_uncertainty_membership_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/src/v2/phase9_review/phase9_uncertainty_membership_audit.py) and 1 more (see revision).


**Saved journal entry — Phase 9 representative-case and independent uncertainty review — 2026-12-17** ([source lines 93–96](../../V2/phase9_project_log.md#L93-L96); complete text matched).

The frozen capture, paired replay, downstream scores, stress and guard runs reached numerical terminal states. Fresh 80 episodes/40 pairs (70 supported episodes/35 pairs); no post-hoc model/guard/threshold selection. The automated Phase 11 archive-parity integration completed, 236 checks with zero failures; this verifies arithmetic, not acceptance.
Detailed reproducible method, exact data and artifact paths, selection rules, implementation failures/repairs, commands, metrics with denominators, and limitations: [Phase 9 visual and uncertainty closeout](../../V2/phase9_visual_and_uncertainty_closeout.md).

Review scripts: `src/v2/phase9_review/`; compact ledgers/manifests: `docs/V2/phase9_review_evidence/`; full source and output archive: `[LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Report_Review`. Reviewed 100 clips via three-frame contact sheets (not full-length playback), 15 exact geometry cases across all 5 families, 5 downstream diagnostic figures, original/adapted/guard comparisons with exact archived count checks.

Report plate source CSV/NPZ, episode/frame/actor IDs, frozen geometry and output PNG checksums retained.
Critical finding: 9F archived ellipse coverage applied q twice. Independent unit-ellipse membership recalculation over 53,001 method-windows in ten cohorts; corrected conditioned joint 85.97% original holdout, 86.77% fresh original, 97.26% fresh adapted (legacy all 100%). Independent nominal/exact/outer risk flags, actual/CV disk flags and region areas matched on all audited windows.

Frozen historical outputs untouched; corrected raw per-window and aggregate CSVs supersede historical coverage only. Phase 11 reporting must use corrected values; review similar earlier implementations before trusting them.
Fresh geometry improves some averages but worsens RMSE, far-depth performance and false FREE (6.47%->18.13%). All fresh guard variants fail the 2% false-free gate; frozen shadow 12.62% despite 98.66% adapted FREE retention. No performance promotion or safety claim. Report drafting and user scientific review remain pending; no PDF yet.


**Supporting historical record:** [phase9_visual_and_uncertainty_closeout.md](../../V2/phase9_visual_and_uncertainty_closeout.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/1a088faa5fc927783041b42d39b39d45f77258ca/docs/V2/phase9_visual_and_uncertainty_closeout.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 1a088faa</summary>

##### Phase 9 visual, representative-case and numerical audit — 2026-12-17
Status: diagnostic review complete; report drafting / human scientific acceptance pending. Frozen model/guard thresholds not changed. No performance promotion. No PDF generated. Reviewer: ChatGPT (analysis, code generation and visual inspection); execution: Michael's DESKTOP-ROTI9R9, Ubuntu-22.04 under WSL. Starting repository: [WORKSPACE]/DriveScene-phase9, branch phase9-work, 03ffb1a.

Canonical source archive: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence (BASE). New diagnostic output: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Report_Review (REVIEW). All paths below are relative to BASE or REVIEW unless specified. No new CARLA simulation, model inference, training, or hyperparameter search for this review.

##### 1. Why this review and scope
Aggregate averages can conceal localized geometry failures, association errors, forecasting error cancellation, or mis-specified coverage metrics. The objective is to establish a traceable chain from frozen capture to archived prediction and scoring rows to independent diagnostic visual, including unfavorable examples.

Original 40 development and 80 holdout episodes plus fresh 80 episodes are 200 formal episodes; 8,000 unique primary 2 Hz frames, 40,000 raw 10 Hz RGB frames. The original and adapted fresh replay are paired predictions over the SAME 3,200 fresh primary frames, not additional independent episodes.

The fresh 40 challenge/control pairs include 35 complete supported-event pairs; retain all 80 episodes for the primary aggregate, and distinguish the 70-episode supported subset. Five occlusion pair IDs 02,04,05,06,07 failed event-support checks; these are not erased from primary results.

CARLA scripted kinematic overlap and visible sensor/cuboid reference proxies are not actual physical crash labels, semantic segmentation, dense drivable space, or road-safety evidence.

##### 2. Exact reproduction
Run in Ubuntu-22.04 WSL, after original archive and repo have been restored at the paths above:
```bash
cd [WORKSPACE]/DriveScene-phase9
R=[LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Report_Review
P=[WORKSPACE]/DriveScene/.venv-phase2/bin/python
mkdir -p "$R/case_plates" "$R/downstream_cases"
"$P" -u "$R/phase9_visual_review.py"
"$P" -u "$R/phase9_case_review.py"
"$P" -u "$R/phase9_case_contact_sheets.py"
"$P" -u "$R/phase9_uncertainty_membership_audit.py"
"$P" -u "$R/phase9_uncertainty_all_cohorts_audit.py"
"$P" -u "$R/phase9_downstream_visual_review.py"
"$P" -u "$R/phase9_qa_montage.py"
"$P" -u "$R/phase9_review_inventory.py"
```
Exact scripts are retained under src/v2/phase9_review/ and the review folder; copy them into REVIEW before reproducing. Uses NumPy, OpenCV, Matplotlib (Agg), standard-library CSV/JSON/hashlib, and the frozen repo's geometric helpers. Input and output paths are fixed deliberately to match this workstation, and must be adapted for another directory layout. No random sampling is used for selections.

PNGs are derived evidence, not replacements for underlying data. The inventory tool hashes each output and decodes every PNG; review_manifest.csv excludes itself (and Python bytecode). Regeneration can alter PNG bytes if rendering environment differs. Detailed derivation is in the scripts; source manifests and per-window ledgers allow reconciliation.

##### 3. Visual review workflow and explicit selection rules
* Video overview: phase9_visual_review.py uses OpenCV VideoCapture, reads frame count and FPS, seeks to round((N-1)*f) for f=0,0.5,1; label seconds as frame index/FPS, resize to 270x152 using INTER_AREA. Inputs: 9X/raw_clips/<episode>.mp4 (all 80); 9X/collection/audit.json (unsupported-event labels); 9H/video_catalog.csv raw/overlay file paths (10 original illustrative raw + 10 tracking exports). Five fresh family sheets each show eight matched challenge/control pairs left/right; five original family sheets show lower/higher depth-error examples. 300 sampled video frames across 100 clips inspected by sheets. This is sample-based QA, NOT frame-by-frame viewing of 100 entire videos. Long clips and original PNG/video data retained. Coarse samples can miss short event windows, especially pedestrian crossing, so use exact event-indexed plates for interpretation.
* Geometry selection: phase9_case_review.py indexes 9X/{original,adapted}/9C/holdout/evaluation/per_frame.csv and per_actor.csv by (episode, simulator frame); target role, eligible=1, matched=1 in both, finite visible-surface XY metric, positive adapted surface_ref; challenge episodes only, exclude unsupported pair members from illustrative selection. Join 9X/collection/fresh_plan.json, audit.json, each endpoint collection/holdout/<episode>/reference/events.csv and input/sensor_frames.csv restricted to primary_2hz=1. Prefer future_overlap_3s exactly '1' and current ego_target_footprint_overlap=0 if at least 3 qualifying frames per family; otherwise non-overlap, then all eligible if necessary. Missing future labels are not positive. Candidate pools: lead 45, merge 37, occlusion 89, pedestrian 40, weather 320.
* Three cases per family (15 total): (1) maximum ORIGINAL minus ADAPTED target surface XY distance with tie break lower false-free count, episode/frame; (2) highest adapted false FREE **count** among other episodes with rate tie break; (3) nearest adapted frame depth MAE to candidate-pool median among distinct remaining episodes when possible. Names are large_recovery, false_free_failure, typical_depth. They are descriptive post-hoc diagnostics, not new performance samples, proof of generalization, nor criteria used to tune a model. Count choice mitigates tiny denominators but still display numerator/denominator; no blanket 'good/bad' based on depth.
* Exact reconstruction: load original and adapted predictions/<episode>/<frame>.npz (state, depth_stride4), adapted evaluation/grids/<episode>/<frame>.npz (reference_ground and reference_visible_actor_surface), frozen detector boxes from corresponding JSON, RGB from sensor_frames.csv rgb_path, per-frame camera/ego world matrices and camera calibration K. Convert transform via ds_ego_from_optical; use phase9_X_visibility_guard.get_guards with frozen selected policy in visibility_guard/frozen.json; apply FREE->UNKNOWN only; use export_phase3_candidate_interface.bev for rendering. Original/adapted/shadow/reference four panels with reference-supported false FREE magenta, FREE green, OCCUPIED orange, unknown dark. Guard checks: occupied mask unchanged; free TP, false FREE count, and occupied TP exactly match visibility_guard/fresh_per_frame.csv; original/adapted false-free counts exactly match per_frame.csv. The exact frame, selection type, pool size, raw metrics, guard metrics, image filename and SHA-256 are recorded in case_plates/case_inventory.csv. phase9_case_contact_sheets.py assembles the five family sheets, preserving separate individual plates.
* Initial implementation encountered blank future_overlap_3s values near end of window; repaired review-only script to require literal '1'; no scored source changed. The exact downstream missed-target projection initially attempted importing phase9_C_score.py and hit unavailable ultralytics dependency; isolated the same decode/ray_box/box function definitions using AST (no inference), then asserted the exact visible support count from evaluator. Both failures and repairs belong in the audit trail.

##### 4. Downstream representative cases
phase9_downstream_visual_review.py joins frozen original/adapted 9D/holdout/evaluation/events.csv, per-episode tracks.csv, 9C per_actor.csv, 9E/holdout/evaluation/scored.csv, 9E/holdout/predictions/prediction_rows.csv, and 9F/holdout/{coverage_risk,future_geometry}.csv under 9X/{original,adapted}.

Join the same episode, frame, track/reference actor and method, restricting future scoring to supported windows and representative case selection to supported scenario pairs. Recover raw RGB, calibration and reference actor states / reference_sensor_index. No new matching, detector inference, trajectory fitting or risk tuning. Exact selected ledgers in downstream_cases.
* ID switch: supported fresh_occlusion_reappearance_01_challenge, reference actor 126, keyframe 14/sim frame 695, with five adjacent keyframes 12–16 (frames 675,685,695,705,715); evaluator has no match at 12/13 and track 6 on 14–16, switch event at 14. The strip demonstrates loss/reacquisition, not a continuous identity history; mapping is evaluator-assigned and not a visual assertion of actor identity. tracking_id_switch_frames.csv, tracking_id_switch.png.
* Eligible unmatched target: supported fresh_merge_cut_in_02_challenge frame 717 actor 125, vehicle.tesla.model3, 21,551 stride-4 reference depth-support pixels; visible reference proxy box on close vehicle, frozen detector boxes on nearby guardrails and not target. detector_unmatched_target.csv/png. Close scripted geometry and reference eligibility may differ from real-world annotation; not proof of real crash or detector performance on real roads.
* Error cancellation: choose supported common target window where HGB improves original absolute ADE vs CV-KF the most while worsening displacement ADE by >0.5 m. fresh_weather_00_challenge frame 698 actor 170 track 1. Reference center anchor and 6 future points (0.5 to 3 s) joined exactly; verify plotted paths reproduce archived ADE. Original HGB absolute 22.17 m vs CV 31.58 m, but HGB displacement 12.49 vs CV 3.08 m; anchor error 34.66 m. Adapted HGB absolute 3.49 vs CV 6.18 m, but HGB displacement 6.80 vs CV 2.08 m; anchor 4.10 m. This is offset/motion error compensation, not superior motion estimation. trajectory_error_cancellation_metrics.csv/png.
* Risk: choose supported common target windows where exact possible intersection switches 0->1, one actual-disk positive (fresh_pedestrian_crossing_00_challenge frame 793 actor 170), one actual-disk negative (fresh_lead_braking_00_control frame 788 actor 170); median adapted region area among eligible candidates per outcome. Draw saved HGB forecast, saved shape matrices rotated local->world, actual and causal-CV ego path, 2 m ego disks at six horizons. Positive recovery and new false positive are both evidence. These are geometric overlap flags, not probabilities or crash prediction. truth_actual_disk is distinct from causal CV-ego geometry and target-specific footprint truth. risk_representative_cases.csv, risk_recovered_positive.png, risk_new_false_positive.png. Archived joint_covered/point_coverage columns in these case CSVs are HISTORICAL incorrect metrics; use corrected audit ledger below instead.
* Visual QA: inspected all five fresh sheets, all five original sheets, five geometry case sheets and downstream figures including uncertainty correction overview. qa_downstream_montage.png is an inspection thumbnail, not a final publication plate. The original-size PNGs remain the report inputs.

##### 5. Important case findings (examples, not aggregates)
- Lead braking: pair 05 frame 794 surface error 3.517->0.239 m; 17/31 adapted actor surface false FREE, 7/31 after guard, versus 0 original. Pair 07 frame 785 0.930->0.017 m; 2/22 false FREE then zero with guard.
- Merge: pair 01 frame 578 visible black car and broad guardrail detections; 14/30 false FREE then 1/30 guard, occupied 4/30. Pair 00 frame 715 extremely close target, zero false FREE on supported surface does not imply safe unknown-space behavior.
- Occlusion: pair 03 frame 906 surface error 13.06->0.94 m, false FREE 8/50 to 7/50 and unchanged by guard. Only supported pairs used for these examples.
- Pedestrian: pair 01 frame 746 visible actor detected but 0/4 occupied, 3/4 false FREE then 1/4 guard; tiny support denominator explicitly reported.
- Weather: pair 04 frame 1087 high-confidence distant car, frame depth MAE 2.237 m, 10/15 false FREE persists after guard despite surface error 25.60->1.35 m. Pair 00 frame 708 surface error 31.98->0.934 m, 1/20 false FREE. Weather contact sheets show materially different illumination; original illustrative lower-error night and higher-error daytime clips do not prove that darkness is easier.

##### 6. Scientific findings to carry into report
Original holdout: depth MAE 6.915 m, AbsRel 57.70%; eligible actor match 2,678/2,796 (95.78%). Ground-support FREE recall 760/3,215,094 (0.0236%); visible-surface OCC recall 407/61,190 (0.665%); actor-surface false FREE 2,395/61,190 (3.914%). Matched surface localization median 11.215 m, P90 23.686 m. Oracle-depth ablation motivated geometric adaptation, not promotion.

Fresh original->adapted pooled on identical 196,780,205 valid pixels: MAE 6.9633->5.4853 m; RMSE worsens 10.1847->12.0387 m; AbsRel 59.17->28.28%; surface median 12.819->1.041 m, P90 24.414->3.934 m. FREE recall 0.0169->27.53% of 3,063,953 ground-support cells; OCC recall 0.537->35.02% of 54,896 visible actor surface cells; false FREE 3,552/54,896 (6.47%) -> 9,954/54,896 (18.13%). Recall improvements are not safety promotion.

Matched actor detection unchanged at 2,497/2,789 (89.53%). Depth MAE by 1–10,10–20,20–40,40–60,60–80 m: 3.377->0.825,10.538->8.177,13.768->12.278,11.264->15.728,10.153->24.702 m. Merge and occlusion family pooled MAE worsens (5.575->7.444,5.29->6.59 m). Pair-macro bootstrap and pooled pixel/cell metrics are different estimands.

Fresh supported-only subset (70 episodes; 2,800 frames) MAE 7.209->5.330, FREE recall 0.0172->26.44%, OCC recall 0.7505->34.88%, false FREE 3.52->17.43%; retain full-cohort primary analysis.

Guard comparison: original development selected shadow, FREE->UNKNOWN only. Fresh false FREE none 18.13%, clearance 10.55%, shadow 12.62%, combined 9.00%; adapted FREE retention 100%,98.78%,98.66%,97.86%. Every fresh variant fails prespecified <=2% false FREE gate despite meeting >=80% FREE retention; worst merge 48.89% unguarded vs 36.58% shadow and 33.45% combined. Do not retrospectively select combined or claim success.

Guard geometry: 1 m occupied clearance or projected actor shadow starting 2 m before median center-box depth with 10% margin; frozen selection from development only.
Tracking fresh DS-Track-A identical original/adapted: TP 2,371, FP 2,980, FN 418, ID switches 10, fragments 39, IDF1 0.56118, MOTA -0.22194. Proxy nonofficial metrics; large guardrail boxes and reference eligibility explain some mismatch, not all.
Common 2,274 histories / 1,973 future windows: CV-KF absolute ADE 13.076->3.482 m, displacement 1.481->1.511 m, anchor 13.615->3.156 m. HGB absolute 11.315->3.515 m, displacement 3.049->2.457 m. Distinguish localization, displacement and error cancellation. IID 20% missing histories retained 1,796/2,274 (78.98%), future 1,558/1,973 (78.97%); 2 s bursts retained 2,018/2,274 (88.74%), future 1,726/1,973 (87.48%); +20% depth bias retained all.

Matched CV-KF ADE changes original -0.028,-0.230,+5.799 m vs adapted +0.012,+0.021,+1.451 m. Missing-window attrition separate from surviving error.
Conditioned risk: mean region area original 538.62 vs adapted 329.20 m²; exact possible actual-disk confusion original TP75/FP873/FN5/TN1020 vs adapted TP80/FP1567/FN0/TN326. Outer bound original TP80/FP1050 vs adapted TP80/FP1715, no FN. Improved sensitivity with much higher false alarm count; not calibrated probabilities. The uncertainty-coverage bug below does not invalidate these independently verified risk/area calculations.

##### 7. Newly discovered double-scaling bug — critical correction
Source at starting commit 03ffb1a: src/v2/phase9_EFG_transfer.py around lines 116–124. Let B_h denote positive-definite base region shape at horizon h; q = fitted score scaling times joint quantile. Saved region shape is S_h = q² B_h. Archived normalized score = sqrt(e_h^T S_h^(-1) e_h), with e_h = reference location minus forecast location rotated into yaw-local coordinates.

Archive incorrectly tests score <= q after S already contains q² (both point_coverage and joint_covered). Correct membership of plotted/stored ellipse is score <= 1, not <= q; equivalently, use unscaled B and threshold q. Joint coverage requires all 6 horizons (0.5–3 s) inside. Point coverage averages the 6 memberships.

Historical archive remains intact; corrected audit CSVs supersede its coverage values and must be used in final report, including Phase 11 comparisons. Do not call legacy 100% valid coverage; do not re-fit on fresh data or silently change frozen scorer. Separate follow-up: investigate any prior phases using same formula, without assuming identical bug.
Independent two-step check: phase9_uncertainty_membership_audit.py baseline; phase9_uncertainty_all_cohorts_audit.py extends to original 9F development, original 9F holdout, fresh 9X original and adapted baseline plus iid20, burst2s, depth_bias20 for each.

Exact join key (episode, frame, track_id, reference_id, uncertainty_method); require identical sets of keys in coverage_risk.csv and future_geometry.csv, exactly six rows per key sorted by horizon, positive eigenvalues. Recover Sxx,Sxy,Syy and yaw, calculate unit ellipse scores with 1e-10 tolerance.

Independent risk audit: eigendecompose S, express causal ego relative location in ellipse principal frame, solve closest ellipse point using 44 bisection iterations outside ellipse, test distance <=2 m. Independently recompute nominal, possible_exact, possible_outer, truth_actual_disk, truth_cv_ego_disk and mean area pi*sqrt(det S); compare flags exactly and area at rtol=1e-9, atol=1e-8.

Actual target-footprint truth not independently rebuilt in this check. 53,001 method-window rows, each six horizons (318,006 horizon rows), 0 mismatches in tested risk flags/areas; coverage disagreements are reported separately, not treated as data corruption.
Corrected joint coverage (%) conditioned / fixed circle / fixed propagated ellipse:
| Cohort | Windows per method | Conditioned | Circle | Fixed ellipse |
|---|---:|---:|---:|---:|
| 9F development | 1,012 | 87.25 | 71.34 | 87.06 |
| 9F holdout | 2,195 | 85.97 | 69.20 | 89.07 |
| 9X original | 1,973 | 86.77 | 64.32 | 87.23 |
| 9X original iid20 | 1,558 | 88.32 | 64.76 | 87.68 |
| 9X original burst2s | 1,726 | 86.73 | 65.41 | 87.20 |
| 9X original depth_bias20 | 1,973 | 75.62 | 43.39 | 54.59 |
| 9X adapted | 1,973 | 97.26 | 99.14 | 98.63 |
| 9X adapted iid20 | 1,558 | 97.18 | 99.23 | 98.59 |
| 9X adapted burst2s | 1,726 | 96.99 | 99.02 | 98.44 |
| 9X adapted depth_bias20 | 1,973 | 94.27 | 98.07 | 96.91 |
All archived joint values were 100%; e.g. fresh conditioned corrected 261/1973 original and 54/1973 adapted windows disagree. Note 90% nominal target is not automatically a guaranteed coverage rate in shifted cohorts. No new calibration.

Corrected data: uncertainty_coverage_all_cohorts_per_window.csv (raw per-window), uncertainty_coverage_all_cohorts_summary.csv, uncertainty_coverage_correction.png; uncertainty_membership_audit.csv preliminary cross-check. Use corrected table for every subsequent coverage statement.

##### 8. Integrity, preservation and report handoff
Frozen 9X manifest: checked all 42,147 paths for presence/size; 42,140 nonexception paths match sizes. Three expected transient locks gone (stress/lock, visibility_guard/lock, watchdog/watchdog.lock). Four mutable status/event file sizes changed (stress/status.json, visibility_guard/status.json, watchdog/events.jsonl, watchdog/status.json). This is historical snapshot drift, not deleted raw sensor data.

93 sampled eligible/core rows SHA-256 checked and all match (every 503rd eligible row plus core files); NOT a full rehash of 42,147 rows. All 40 original 9H manifest entries full SHA-256 pass; 80 fresh MP4s full SHA-256 match with 16,000 frames in export/decode ledger. Prior 19,680 fresh sensor hashes, 236 Phase 11 archived arithmetic parity checks with zero failures remain separate from this independent scientific audit.

Never represent parity checks as scientific validation. Earlier audit commands checked manifests read-only. Follow-on outputs kept separately and hashed by review_manifest.csv; historical evidence manifest not overwritten. Complete report should use explicit source paths and precise case keys rather than generated representative images or substitute stock footage.
Remaining: produce full in-chat Phase 9 report with methodology, figures, equations, paired/downstream uncertainty correction, failure analysis and limitations; user review before PDF. Update Phase 11 scientific narrative to use corrected coverage values where relevant. Phase 9 scientific acceptance/promotion remains NO; distinguish review completion from promotion or final report.

##### 9. Reproducible integrity and provenance commands
In the reproduction environment above (Python 3.10.12), run after review scripts but before final output manifest:
```bash
"$P" -u "$R/phase9_review_source_inventory.py"
"$P" -u "$R/phase9_review_integrity.py"
"$P" -u "$R/phase9_review_inventory.py"
```
The source-inventory script enumerates 318 principal direct source files, including the exact 9F per-window inputs across ten cohorts, primary sensor and event ledgers for all 80 episodes, selected raw RGB/NPZ/JSON/frame calibration, frozen helper source and manifests. Each source is hashed to review_source_manifest.csv (absolute path, bytes, SHA-256). Videos are covered by the separately verified original 9H and 9X raw-clip manifests.

This is a scoped source manifest, not a complete duplicate of all raw sources.

The integrity script repeats checks against the tracked historical 9X manifest (zero-based row index divisible by 503, excluding exceptions; different from the earlier sampled/core set), verifies size and SHA-256 for all 40 original 9H records and all 80 fresh raw MP4s, checks clip ledger total 16,000 frames, and saves review_integrity_ledger.csv with expected/observed bytes, hash, and explicit mutable exceptions.

The repo update script is separate from scientific reproduction; it copies compact ledgers, documentation and all scripts to their repository locations, updates the project log and checklist idempotently, and leaves large PNG/CSV/video data in the evidence archives. Wall-clock Python runs observed: 7.27 s case plates, 11.21 s all-cohort coverage audit, 6.08 s downstream representative figures, 4.55 s direct source hash manifest.

These are diagnostic processing times on this machine, NOT model inference or end-to-end latency benchmarks.

The repeated integrity pass initially used WSL against the Windows drive; per-path metadata operations were much slower than expected. Stopped only that redundant diagnostic process, adapted script for native Windows paths and executed from PowerShell: `py -3.11 -u [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase9_Report_Review\phase9_review_integrity.py`.

Completion in 10.14 s: 42,267 ledger rows = 42,147 historical 9X + 40 original 9H + 80 fresh MP4; 42,140 exact size matches, 3 expected transient missing, 4 expected mutable drift, 120 full-hash matches, 84 deterministic additional 9X sampled hashes match, zero unexpected paths or sampled hash failures. The 84-row repeat sample is distinct from the earlier 93 sample/core checks, not additive unique counts.

This rerun records each check in review_integrity_ledger.csv; original manifest unchanged. File verification is not proof of full sensor validity or scientific accuracy.

</details>


#### Close Phase 9 research execution and full archive audit

Revision [7d7a2577](https://github.com/HiHammy/DriveScene_V2/commit/7d7a2577875066d6388dc75651a7ed93f7c1c69a) · recorded 2026-12-17 21:19:07 -0600.

**Implementation / configuration touched:** [phase9_final_archive_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/7d7a2577875066d6388dc75651a7ed93f7c1c69a/src/v2/phase9_review/phase9_final_archive_audit.py), [phase9_final_closeout_update.py](https://github.com/HiHammy/DriveScene_V2/blob/7d7a2577875066d6388dc75651a7ed93f7c1c69a/src/v2/phase9_review/phase9_final_closeout_update.py).


**Saved journal entry — Phase 9 final technical closeout — 2026-12-17** ([source lines 99–100](../../V2/phase9_project_log.md#L99-L100); complete text matched).

Live watchdog: 9X, stress, visibility guard and Phase11 integration all terminal and not live. Final read-only archive SHA-256 audit (native Windows Python 3.11, 100.5 s): all 61,562 present 9X files (16.40 GiB) hashed, 42,140 historical entries exact, 19,418 later files hashed, four expected mutable status/event changes and three expected missing transient locks, zero unexpected drift.

Complete new snapshot CSV stays in REVIEW; hash and compact JSON summary committed. Source script retained. This supersedes earlier sampled 9X verification, without overwriting frozen historical manifest or original data. Source-level inspection of Phase8F/G uses inv(B) then <=q; unlike Phase9 transfer inv(S) then <=q, those two inspected paths are algebraically consistent; no Phase8 numerical rerun.
[Gate-by-gate scientific disposition](../../V2/phase9_scientific_disposition.md) records demonstrated evidence, remaining unknown mechanisms and research stop/go choices for all major weaknesses. Technical experimental execution/verification/representative review closed; no pending Phase9 numerical jobs. No model/guard promotion; no safety or control claim. Fresh cohort remains untouched for tuning.

Comprehensive report drafting and user review/PDF still pending. Do not repeat experiments merely to turn negative results positive.


**Supporting historical record:** [phase9_scientific_disposition.md](../../V2/phase9_scientific_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/7d7a2577875066d6388dc75651a7ed93f7c1c69a/docs/V2/phase9_scientific_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 7d7a2577</summary>

##### Phase 9 gate-by-gate scientific disposition before comprehensive report — 2026-12-17
Purpose: distinguish a completed frozen research investigation from successful promotion of a deployable model. This document precedes the comprehensive report and does not claim that all engineering problems were solved. Prior review commit 1a088fa. All scheduled numerical jobs and exports terminated; watchdog jobs supervisor, stress, visibility guard and Phase11 integration live=false. 9X and guard NO_PROMOTION.

No training, threshold search, new simulation, or change of frozen archive in this closeout. See phase9_visual_and_uncertainty_closeout.md for exact data paths, scripts, metric definitions, case keys and corrected coverage.

##### Disposition of each issue
| Issue | Established evidence and interventions | Residual limitation / decision |
|---|---|---|
| 9A simulator readiness | Town10HD offscreen dual capture crashed; working packaged CARLA 0.9.16 native windowed Town01_Opt, matched client, 240 offline transformations/15,360 points and 20 matched RGB/depth pairs verified with zero timestamp difference. | Cause of original crash not isolated; smoke test does not generalize to arbitrary maps/settings. Readiness for frozen design complete; no additional setup required. |
| 9B event support | 40 development + 80 original holdout + 80 fresh confirmation episodes collected. Fresh 80/80 sensor-integrity pass, 70/80 event-supported, five entire occlusion pairs (02/04/05/06/07) unsupported. | Preserve unsupported events and both complete-cohort + supported-pair analysis; do not reroll failures. Scenario-support component of promotion requirement fails. |
| 9C detection transfer and reference limits | Original holdout eligible actor matches 2678/2796=95.78%, but fresh 2497/2789=89.53%. Unmatched close merge actor and guardrail-spanning false-positive boxes visually verified. | Reference eligibility/cuboids and sparse rendered-depth support not official detector truth; no exhaustive semantic / lane IoU, instance visibility or dense traversability. Individual misses cannot by themselves isolate domain shift vs annotation/proxy vs detector mechanism. |
| 9C spatial geometry failure | Original holdout FREE recall 760/3215094=0.0236%, OCC recall 407/61190=0.665%, false FREE 2395/61190=3.914%. Oracle depth + frozen gates gave 28.81%/24.87% FREE/OCC development validation; removing semantic gates 88.96%/25.14%. This supports depth and semantic gating as contributing mechanisms; even oracle/gate change leaves occupied surface failure. Fit-monotonic and causal ground-scale/flat-plane/box-contact attempts did not justify promotion. | No exact causal attribution to every cell or dense ground truth. No use for control; report original, diagnostic oracle, and unsuccessful recovery independently. |
| 9D tracking limitations | Frozen shared detections isolate tracker settings. Original DS-Track-A IDF1 0.6369/MOTA -0.0608, six switches; fresh IDF1 0.5612/MOTA -0.2219, ten switches. Original/adapted fresh tracking exactly identical; false positives dominate and observed guardrail detections are an example. Exact ID-switch case and adjacent frames retained. | Root cause of every FP/FN and all memory/occlusion errors not isolated, proxy MOT metrics not official benchmark. Reject inference that a depth adaptation changes image-space tracking. No tuning on accessed holdout. |
| 9E absolute-motion error cancellation | Original 9E CV-KF absolute ADE 12.73 m vs HGB 10.97 m, displacement 1.61 vs 2.97 m; zero-motion absolute 8.69 vs displacement 6.38 m. Oracle-anchor/velocity diagnostics plus matched trajectory case demonstrate localization/motion error compensation. Fresh CV-KF absolute 13.076->3.482 m, displacement 1.481->1.511 m, anchor 13.615->3.156 m. | Report both absolute and displacement, oracle diagnostics not deployable; no claim learned HGB motion is uniformly better. |
| 9F membership evaluator defect | Historical score computed with already-scaled S=q²B and compared to q; correct saved-region membership <=1, independently corrected for 53,001 method-windows across ten cohorts. Original holdout conditioned coverage 85.97%, fresh original 86.77%, fresh adapted 97.26%; old 100% superseded. Independently checked risk flags/area agree for all audited windows. | Preserve frozen scorer and outputs, use corrected unit-membership ledger/script for subsequent claims. No new calibration. Propagate to Phase11. Source-level check of Phase8F/G below. |
| 9X near-vs-far adaptation tradeoff | Both development residual MLP candidates failed full gate. Semantic geometry selected pre-fresh for research (lowest validation MAE). Fresh pooled MAE 6.963->5.485, RMSE 10.185->12.039, median nearest surface 12.819->1.041 m. Depth 60–80 m MAE 10.153->24.702 m; merge/occlusion family MAE worsens. The range-stratified evaluation establishes distribution of errors, not unique causal mechanism for all far-distance failures. | Hypotheses: residual fitting objective/range support and feature transfer; not demonstrated as sole causes. No post-hoc rescaling, retraining or fresh-set hyperparameter selection. Candidate NO_PROMOTION. |
| 9X false FREE and failed guard | Fresh FREE and OCC recall rise to 27.53% and 35.02%; false FREE 3552/54896 -> 9954/54896 (6.47->18.13%). Frozen 2x2 guard: 18.13 none, 10.55 clearance, 12.62 frozen shadow, 9.00 combined. All miss <=2% gate; shadow retained 98.66% adapted FREE. Guard only withdraws FREE->UNKNOWN, occupancy unchanged. Exact 15 case plates reconcile archived counts. | Demonstrated trade-off and inadequate mitigation, not proved all false FREE arises from single mechanism. Cannot choose combined using outcome after freeze. NO_PROMOTION, no safety/vehicle-control claim. Further mitigation would require fresh independent preregistered evaluation. |
| 9X missing-history robustness | IID20 retained 1796/2274 histories and 1558/1973 future windows; burst2s 2018/2274 and 1726/1973; depth_bias20 retained all. Matched CV-KF ADE stress delta original -0.028/-0.230/+5.799 m vs adapted +0.012/+0.021/+1.451 m. | Survival/attrition and surviving error are distinct. Selected perturbations not exhaustive; no claim failure to observe implies zero error or safe operation. |
| 9F/9X risk-region tradeoff | Fresh conditioned mean area 538.62->329.20 m²; actual-disk exact TP75->80, FP873->1567, FN5->0, TN1020->326. Recovered positive and new false-positive representative cases show region-location effect. Independent geometry risk/area checks agree, corrected coverage separate. | Geometric flags not probability or physical collisions; high false alarm count prohibits treating as a reliable warning or planner. Actual target footprint distinct from 2m disk proxy. |
| Visual analysis and evidence | All 100 9H/fresh raw/overlay clips sampled at 3 frames; 15 individual geometry plates, 5 downstream diagnostic figures, 37 audit PNGs. Original 600 geometry overlays and 40 guard review PNGs retained. | Sampling not playback of every frame, not exhaustive causal case review. Expanded report should use a larger carefully curated set of real images and detailed mechanics rather than arbitrary image/page padding. |

##### Boundary check on Phase 8 source
Inspected `src/v2/phase8F_run.py` line 67 (scores(d,B) uses inv(B)) and lines around 97–103 (unscaled scores compared to scale*quantile); `src/v2/phase8G_score.py` lines 77–84 (score uses inv(B); saved S=B*q²; compare score<=q). These two source paths are algebraically consistent. In contrast, `src/v2/phase9_EFG_transfer.py` around 114–124 computes score with inv(S), then compares to q.

This is a source-level scope check, not an independent rerun of Phase8 numeric outputs or proof all historical code paths are correct. No Phase8 code/data changed. Keep the Phase9 corrected ledger authoritative; Phase11 must not reuse the historical coverage fields.

##### Technical stop/go
Experiments are complete; candidate performance acceptance remains NO. It is reasonable to close the research execution and move into report preparation once final archive verification is complete. A new experiment is warranted only with a specific new hypothesis and independent frozen evaluation design, not to improve consumed validation/confirmation scores.

The incomplete engineering capability is a research finding, not a logistical unfinished run. Final report drafting, review and PDF approval remain pending. Phase10/11/12 work remains separate.

##### Final full integrity audit — PASS
Executed native Windows Python 3.11, `py -3.11 -u [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase9_Report_Review\phase9_final_archive_audit.py`. Script enumerated all current 9X archive files, computed SHA-256 in 1 MiB blocks, checked before/after byte size and modification timestamp for each, compared every historical recorded SHA and size, checked path-set stability, and independently hashed the completed CSV snapshot.

Result (100.5 s): 61,562 current files, 17,610,296,160 bytes (16.40 GiB); 42,140 exact hash matches to historical 42,147 entries, four expected changed mutable status/event entries, three expected absent transient locks; 19,418 additional subsequently generated files fully hashed. ZERO unexpected differences.

Review output `phase9_9X_final_snapshot.csv` SHA-256 8b3b84c317f048ab8dac86604306d998afa20f1b1607e5a07debca9611149201 and `phase9_9X_final_snapshot_summary.json`. Earlier sampled 9X verification is superseded for historical hash completeness by this full audit; the old summary remains accurate as a historical description. This is a local integrity checkpoint, not independent off-device backup or proof of model accuracy.

9H and fresh raw video manifests previously fully verified. Checklist Phase9 technical experiments / verification / representative review now complete. Formal comprehensive report and user scientific review still pending, no promotion.

</details>


#### Close Phase 10F cross domain diagnostics and evidence audit

Revision [bc29d0d0](https://github.com/HiHammy/DriveScene_V2/commit/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10) · recorded 2026-12-17 23:39:08 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Reopen Phase 10 G N with resumable local research queue

Revision [16019c9e](https://github.com/HiHammy/DriveScene_V2/commit/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0) · recorded 2026-12-17 23:48:05 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


## Additional recovered historical records

The specific first research revision was not verified. These documents retain their original explicit dates and scope where present; their placement is not an inferred experiment order.


**Supporting historical record:** [V2__phase9_project_log.md](History/Recovered_Notes/V2__phase9_project_log.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: V2__phase9_project_log.md</summary>

##### Phase 9 project log — 9A readiness
2026-12-16 (America/Chicago): User authorized Phase 9A. Created separate phase9-work worktree at Phase8 closure f690a0c. Official CARLA 0.9.16 Windows package installed, zip CRC validated and local SHA recorded; 3.11 client installed isolated, exact packaged cp312 client extracted into separate portable 3.12.10 Python, no earlier environment altered.

Initial startup clients timed out; raw valid version RPC and fresh bundled client verified 0.9.16 handshake. Default large Town10HD_Opt offscreen RGB/depth attempt crashed (EXCEPTION_ACCESS_VIOLATION); no categorical cause claim. Original config preserved, changed only CARLA local default GameDefaultMap and ServerDefaultMap to Town01_Opt. Reopened native low-quality windowed server with fresh clients after readiness.

Both stationary live audits passed, full-resolution RGB and evaluator-only depth 20 exact timestamp-matched pairs. Offline coordinate transform cross-check 15,360 points all five gates passed. No Phase 9B, dataset generation, learned inference, training, holdout or PDF started. Phase8 worktree unchanged.

See phase9_A_evidence; all files mirrored locally under Windows Downloads/DriveScene_Phase9_Evidence/9A and WSL results/v2/phase9_A; independent off-device backup not established. Phase9 draft remains proposed for user review; preserve source footage and logs.
n# Phase 9B checkpoint — 2026-12-16 (America/Chicago)
Status: pilot successful after retries; development collection launched, not complete. Holdout generation, inference and Phase 9C onward not started.
- Original engineering run: lead braking 100 RGB / 20 paired PNG keyframes / 200 ticks / 45 geometric overlaps; pedestrian crossing 100 / 20 / 200 / 13 overlaps; original occlusion 100 / 20 / 200 with all 100 center rays blocked (failed intended transition, not accepted); original lateral camera support 0/100 (failed). 20 Hz camera retry timed out; failure files retained. Corrected capture uses sync settings before camera spawning at 10 Hz and strict exact 100 pairs for 10 s.
- Corrected Town01 pilots: occlusion 100 RGB, 20 lossless pairs, 200 ticks, 50 hidden-center-ray frames; lateral incursion 100/20/200, 41 geometric overlap ticks, expressly not true merge; weather 100/20/200, 0 geometric overlap.
- Offline map survey: Town01 22 straight candidate lanes, zero same-direction adjacent driving lane; Town04 has 12 usable same-direction adjacent candidates on one road (road 40), lane centers about 3.5 m apart. Live Town04 cut-in challenge 100 RGB, 20 keyframes, 200 ticks, 46 overlaps; hold-lane control 100/20/200, zero overlap. Initial second-client process exited natively; orphan CARLA PID 21756 and child terminated, default map restored, control retried fresh and succeeded. This pilot pair uses different route start indices; actual collection pairs match location/seed. No exact semantic visibility masks or physical-impact labels.
- Accepted 7 pilot episodes (5 Town01 including lateral smoke plus 2 Town04): 700 RGB frames, 140 original matched lossless RGB/depth keyframes, 1400 simulated ticks, 3000 recorded actor-state rows, zero reported RGB/depth timestamp/pose mismatch; all excluded from formal dataset. Raw output, per-frame camera/actor matrices, confidence-independent cuboid corners, event CSV, encoded depth, checksums and failed attempts retain canonical source under Windows Downloads/DriveScene_Phase9_Evidence/9B. Review MP4 raw and reference overlay, contact sheets and PNGs saved under review; overlays use exact simulator reference boxes, not DriveScene predictions. Town04 cut-in contact sheet inspected visually (target left then in front; final geometric overlap). Rendered simulator footage, not real-world road video.
- Frozen collection_v1 plan 120 x 20 s, 5 families x 24 = 40 development + 80 holdout. Truth 20 Hz, RGB 10 Hz, primary original PNG RGB+depth 2 Hz; diagnostic JPEG quality 75 4:2:0 to reduce secondary storage. Paired challenge/control shared geometry+seed, varied speeds, routes, starts, and actor type. Town01 split-disjoint road IDs; Town04 split-disjoint carriageways on one road, not independent maps. Weather matched geometry and seed (actual trajectory QA gate); occlusion center-ray proxy, not exact visibility, may include scripted lateral movement away from a road lane. Kinematic actor geometry, no physics/collision or safety claim.
- 20 GiB aggregate cap for 9B; estimate at JPEG Q75 approximately 19.89 GB for 120 episodes, excluding pilot and review overhead; uncertain because pilot samples and decoded JPEG re-encoding only; monitor actual bytes. Development only launched via separate supervisor PID 8392, 40 episodes; 80 holdout plan frozen and ungenerated pending development QA and storage check. Controller has explicit retry/safe stop and restores CARLA config after each worker. Estimated 25–45 minutes for 40 dev episodes, uncertain based on capture + process startup and failure retries. No PDFs generated. Phase 9B cannot be marked closed until full support, integrity, and held-out collection are checked. 
n# Phase 9B revision 2 — development recovery
Original controller stopped at 17/40 after two spawn failures on development_occlusion_reappearance_00_control. The recipe used a 6 m offset in Town01 where same-direction adjacent driving lanes are unavailable. Root cause at exact scene-object level not isolated; the off-lane design itself was unsuitable. Do not bypass spawning safety by teleporting into scenery.
Before any holdout generation, revise only the occlusion family (8 dev, 16 holdout rows) onto Town04 road 40 same-direction adjacent driving lanes at measured lane center offsets, preserving paired route, initial position, actor seed, ego speed, duration, and difficulty contrast. Truck-target longitudinal gap set to 7 m (same in both pair members) for reference visibility separation.

Dev and held-out carriageways remain disjoint, but road/map assets shared. Preserve original files and hash metadata; revision 2 separate frozen plan JSON + new hashes. Original Town01 accepted challenge relocated to superseded_revision1, retained as exploratory raw evidence; 16 valid non-occlusion episodes stay in canonical development directory. Previous failure logs retained. No holdout data or model scoring accessed.
Revision 2 controller PID 36696 launched. Initial status: 16/40 accepted, first revised occlusion challenge running. Check development_progress_rev2.json / development_failure_rev2.json for current state. Strict visibility/footprint, camera integrity, storage and holdout guards unchanged. No Phase 10 or PDF started.n# Phase 9B development collection checkpoint (revision 2)
40/40 development episodes passed, 8 per family, 8000 RGB frames, 1600 matched lossless RGB/depth pairs, 16000 truth ticks and 35200 recorded actor-state rows. Revised capture completed in 1361.9 s excluding earlier 16 episodes. All 9840 source-file SHA-256 checksums independently verified; exact sensor/frame alignment, event support, weather matching and frozen pair/split IDs/hash checks passed. This is dataset integrity, not DriveScene accuracy.

Dev data 6,353,722,336 bytes; total 9B at audit 7,701,473,929 bytes. At the measured development mean, projected total for 120 is 20,408,918,601 bytes, below 20 GiB cap 21,474,836,480 bytes, but tight. Retain 512 MiB reserve and stop if actual usage threatens cap. No model predictions or holdout data consumed in development audit.
After audit PASS, launched 80 held-out episodes from frozen rev2 plan (controller PID 19752), with isolated holdout folder, independent per-scene reference generation gates, no learner scoring or tuning. Check holdout_progress_rev2.json or holdout_failure_rev2.json; holdout not complete. 9B remains open. No Phase 9C/10 or PDF yet.

##### Phase 9B closeout / 9C development milestone — 2026-12-17 (America/Chicago)
- Windows existing watchdog reported 9B_COMPLETE_READY_FOR_9C at 01:21 CST. Generation-only audit PASS: 80/80 holdout episodes, 16,000 RGB frames, 3,200 primary depth/RGB pairs, 32,000 truth ticks, 70,400 actor rows, 19,680 SHA-256 checksums. Both frozen rev2 plans hash-match READY_FOR_9C.json; development audit PASS. Combined 9B 19,587,865,973 bytes (18.24 GiB) under 20 GiB. No failure file. No additional watchdog. Preserved the audited data untouched. This is not model accuracy.
- 9C began in phase9-work, no previous 9C process or files found. Reused original metric-depth epoch1, recovered SegFormer and YOLOv8m checkpoints (exact SHA-256 assertions) and original Phase 3 current-frame surface_1 gate, state arbitration and detection settings. Input only RGB, calibrated optical-to-ego transform and timestamps. Separate evaluator reads depth and actor state only after prediction; no changes to learned models/thresholds. Depth encoding dev-only ground consistency: optical-axis hypothesis median frame absolute ego z 0.0354 m vs radial hypothesis 0.2205 m. Approximate check, not a sensor convention proof.
- 20 development smoke keyframes from first challenge in each of five families executed, numerical outputs and overlays verified with independent count/ray/PNG/hash QA (105 files). Smoke exposed severe cross-domain transfer: depth MAE ~8.26 m, ground-supported FREE recall 0, visible actor surface recall ~2.56%, projected-box matched visible actors 15/18. Example 660 camera overlay showed road segmentation while predicted BEV was blank; retain this failure, do not tune to hide it. Smoke sample is not a held-out estimate. Reference ground evidence is geometrical near-ego-ground surface proxy, not lane/road masks or guaranteed traversability; visible actor surface uses oriented-box and decoded depth overlap, not exact instance masks. Hidden and unsupported cells UNKNOWN. Exact actor center offset is not visible surface error. No semantic lane IoU available from 9B capture. No performance promotion or real-world safety claims.
- Full 40 development episode RGB replay launched (Windows tool PID 4068); verified 14/40, 560/1600 frames at milestone. Canonical evidence under Windows Downloads/DriveScene_Phase9_Evidence/9C: per-frame sampled depth, full semantic map, detection JSON, grids, PNG overlays, scores and integrity manifest. Development prediction output logged in development_predict.log and progress.json; holdout model inference/scoring not started. Next: complete development replay and scoring/QA, freeze protocol/source hashes and audit, then holdout RGB-only prediction and separate evaluator. 9C remains open. No 9D, Phase 10 or PDF.

##### Phase 9C development closeout and frozen holdout protocol — 2026-12-17 (America/Chicago)
All 40 development episodes / 1600 lossless 2 Hz RGB keyframes completed frozen RGB inference in 569.72 s. Separate evaluator ran after prediction. Integrity QA PASS: every saved grid's state and numerical counts recomputed, synthetic ray-box check, 200 review PNGs decoded, 5205 files hashed (687,017,568 bytes). Additional weather and pedestrian review examples inspected visually.

These checks establish execution integrity, not accuracy or performance acceptance.
Development metrics: depth MAE 8.3437 m, RMSE 13.1618 m, AbsRel 0.5161 over 94,620,914 sampled valid depth pixels (correlated); visible actor matching 1280/1399 (91.49%); occupied visible-surface support recall 1010/30136 (3.35%), known precision 1010/(1010+1178)=46.16%; ground-supported FREE recall 144/1602796 (0.0090%).

FREE known precision 144/154=93.51% is misleading without this negligible recall and 12348/12502 predicted FREE cells in reference UNKNOWN. False-FREE on supported actor surface 10/30136 (0.0332%); low count does not establish safety. Predicted road classes overlap only 45.77% of near-ground sample support, not road segmentation IoU. Very poor geometry transfer; preserve failures, no threshold or model changes.
Frozen protocol written before any holdout inference/scoring: SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a, both plan hashes, source/checkpoint/runtime hashes, 9B audit and development QA fingerprints, all 80 x 40 original lossless keyframes, unchanged Phase 3 surface_1 rules. Frozen runner verifies commit, all source and asset hashes and QA; exclusive status file avoids duplicate holdout work.

Reference surface proxy is depth-supported exact cuboid overlap, not exact semantic instance labels. No semantic lane/road labels, dense traversability or hidden-space negative support. No performance promotion. Holdout scoring may run only after all RGB prediction outputs complete. No 9D/Phase 10 or PDF.

##### Phase 9C — measured validation closeout (2026-12-17, America/Chicago)
**Disposition:** Completed the frozen 9C measurement and evidence-integrity task; performance is NOT accepted. Holdout inference, evaluator and QA completed by 04:12 CST; post-run review and checksum reconciliation subsequently passed. Stop work here. No 9D, Phase 10 or PDF. No model, detector confidence, ground threshold, reference or holdout-plan changes after freeze.
##### Scope and provenance
- 9B generation PASS: 80 holdout episodes / 3,200 original paired lossless keyframes, 19,680 source checksums, total 9B 19,587,865,973 bytes (18.24 GiB vs 20 GiB cap). Both plans frozen and hash-matched; development 40 episodes / 1,600 keyframes. All 120 episodes represented in 9C primary 2 Hz experiment; no duplicate watchdog or simulator rerun.
- 9C frozen protocol SHA-256 db4e56157f27975a0201140a27fe589fe6109ab0d39b3e06161e0784fcfa410a committed before holdout inference (67acf72); reused unchanged Phase 1 recovered SegFormer-B2, Phase 2 frozen metric depth, Phase 3 YOLOv8m and current-frame surface_1. Predictor consumed lossless RGB + audited camera intrinsics and ego/camera poses only; evaluator separately consumed simulator depth/cuboid truth after all RGB predictions completed. All source, checkpoint, plan, dev QA and runtime fingerprints verified by the frozen runner. Holdout RGB replay took 1119.60 s.
##### Measured results
| Measure | Development (1,600 frames) | Holdout (3,200 frames) |
|---|---:|---:|
| Depth MAE (m) | 8.344 | 6.915 |
| Absolute relative depth error | 51.61% | 57.70% |
| Depth RMSE (m) | 13.162 | 10.153 |
| Visible eligible actor matching | 1280/1399 (91.49%) | 2678/2796 (95.78%) |
| Ground-supported FREE recall | 144/1602796 (0.0090%) | 760/3215094 (0.0236%) |
| FREE known precision | 144/154 (93.51%) | 760/3155 (24.09%) |
| False FREE at supported actor surface | 10/30136 (0.0332%) | 2395/61190 (3.914%) |
| Visible actor surface OCCUPIED recall | 1010/30136 (3.35%) | 407/61190 (0.665%) |
| OCCUPIED known precision | 1010/2188 (46.16%) | 407/1013 (40.18%) |
| Near-ground pixel support with road-class semantics | 45.77% | 61.30% |
- Holdout actor nearest visible-surface XY distance: median 11.215 m, P90 23.686 m across 2678 valid matched actors. Not center error; reference is sampled rendered surface support inside the exact actor cuboid. The depth MAE by truth range 1–10, 10–20, 20–40, 40–60, 60–80 m is 3.242, 10.203, 13.388, 12.014, 11.479 respectively (counts in summary). Sample pixels/frames/cells are correlated. No IID statistical claims.
- 233365/236520 predicted FREE cells and 1102320/1103333 predicted OCCUPIED cells are reference UNKNOWN, not automatically false. The tiny supported overlap makes known precision alone deeply misleading. The occlusion and merge families generate particularly many predicted occupied cells; visual inspection of holdout_occlusion_reappearance_00_challenge frame 567 shows wide guardrail-spanning detection boxes and extensive displaced occupied evidence. This is an illustrative observed failure, not proof of a complete causal breakdown. Lead braking frame 802 detects the actor but places predicted occupied evidence noticeably farther than the simulator reference; weather frame 860 shows road segmentation and detection with empty predicted BEV. People-crossing and weather conditions had zero supported occupied hits in both challenge/control rows despite detection matches. 2D detections transfer substantially better than metric geometry. Do not use 9C output for safety or downstream control.
##### Limits of interpretation
- No exact semantic lane/road masks or instance masks were captured in the frozen 9B design, so no semantic IoU, lane geometry error, complete object visibility or dense traversable-free ground truth claim. The evaluator uses sampled depth near ego z=0 for ground support, and visible depth/cuboid overlap for actor surface support. Unknown stays unknown; no actor footprint filling or hidden-space negatives. The depth optical-axis convention was supported by development-only ground consistency, not proved from rendering source. True actor center offsets are separate from visible-surface error. No model training/threshold selection on held-out evidence; execution passed QA while geometry quality failed.
##### Evidence and reproducibility
- Holdout QA PASS: all 3,200 state/metric grids independently recomputed, sampled ray-box check passed, 400 review PNGs decoded, 10,405 files hashed. Post-run review rehashed all 10,405 evidence files (1,371,627,550 bytes), reconciled complete episode/frame counts, 3,840 actor rows, 16,000 depth-range rows and aggregate metrics. Development QA PASS: 1,600 grids; 200 review PNGs; 5,205 files hashed (687,017,568 bytes). 9C primary evidence ~1.92 GiB excluding smoke/logs; no changes to 9B cap usage. Visually reviewed development and held-out camera/BEV overlays including representative failures.
- Canonical complete evidence: [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase9_Evidence\9C (development and holdout folders with per-frame NPZ sampled depth/full segmentation/current tri-state grid, detection JSON, reference grids, camera/BEV PNGs, numerical per-frame/per-actor/depth-range CSVs, summary JSON, full file hash manifests, stage logs). Source RGB and exact simulator depth/actor references remain in 9B, not duplicated. WSL repo tracks compact summaries, hashes, frozen runner, scripts, review script and project log. This is a local Git checkpoint, not verified independent off-device or GitHub backup.
- Reproduction: frozen script/weights/config/runtime manifest in docs/V2/phase9_C_frozen_protocol.json; frozen runner uses exclusive status lock and refuses overwrite of existing holdout. Preserve canonical artifacts; reproduce only in separate isolated evidence root if needed. Do not silently rerun or tune against consumed holdout. No further work without user direction.

##### 9C-B closeout
##### 9C-B geometry attribution and bounded recovery
Development diagnostics complete: 40 episodes, 1600 frames; fixed paired episode 00/01 fit and 02/03 validation. On validation the exact frozen free/occupied recall was 0.0089%/2.73%. Same-lattice oracle depth with original gates gave 28.81%/24.87%; without semantic gates 88.96%/25.14%. Thus depth, semantics and box-surface support contribute.

Fit-monotonic improved depth MAE 8.28→6.15 m and occupied recall to 25.37%, but free recall only 13.80% and false FREE at supported actor surface increased to 1.69%. Causal ground scale improved recall further but false FREE 9.17%. Second attempt flat-plane and box-contact gave ~23%/6.36% free/occupied recall, false FREE ~5.3%. Neither attempt justifies performance promotion or a fresh confirmation collection: meaningful errors remain.

Retain original Phase 9C pipeline as frozen diagnostic input for 9D–G. No correction evaluated on consumed holdout. This is not a proof of sensor or architecture validity; no deployment or control. A fresh CARLA collection is required before testing any promoted correction. 9C-B per-frame CSV and fit parameters preserved at canonical evidence root.

- 9D_development_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/development/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9D_development_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/development/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9D_holdout_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/holdout/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9D_holdout_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9D/holdout/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9E_development_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/development/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9EF_development_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/development/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9F_development executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9F/development; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9E_holdout_predict executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/holdout/predictions; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9EF_holdout_score executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9E/holdout/evaluation; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9F_holdout executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9F/holdout; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9G_integrated executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9G; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.

- 9H_exports executed and summary QA marker read; canonical Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9H; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.


##### Phase 9X live checkpoint — 2026-12-17
See Phase 9X engineering worklog (original reference: `phase9_X_live_worklog.md`; not resolved in this repository): frozen development adaptation and visibility ablation, original cohort propagation, 80/80 fresh capture, 70 supported-event episodes / 35 complete pairs, two bounded failure recovery decisions, 19,680 sensor hashes, and completed original/adapted RGB replay. Downstream scoring still running.

Full numerical and visual review remains pending; no performance promotion.

##### Phase 9X – expanded CARLA confirmation
Two compact supervised residual MLP metric-depth adapters trained on existing development pair 00/01 only; paired 02/03 used to select a checkpoint and candidate. Fresh 80 scenarios (40 matched challenge/control pairs, 3200 primary RGB/depth frames) froze new seeds, route starts and parameter draws before capture. The exact frozen Phase 9C evaluator and original/modified geometry downstream 9D–9F were compared.

Pair-level bootstrap, family/condition breakdowns, CSVs, and PNGs are stored in Windows 9X evidence. New scenarios reuse maps/assets; no real-world safety claim. Promotion is governed by development and fresh gates and requires human review; execution PASS alone is not performance acceptance. See summary and manifest.


##### Phase 9 representative-case and independent uncertainty review — 2026-12-17
The frozen capture, paired replay, downstream scores, stress and guard runs reached numerical terminal states. Fresh 80 episodes/40 pairs (70 supported episodes/35 pairs); no post-hoc model/guard/threshold selection. The automated Phase 11 archive-parity integration completed, 236 checks with zero failures; this verifies arithmetic, not acceptance.
Detailed reproducible method, exact data and artifact paths, selection rules, implementation failures/repairs, commands, metrics with denominators, and limitations: Phase 9 visual and uncertainty closeout (original reference: `phase9_visual_and_uncertainty_closeout.md`; not resolved in this repository).

Review scripts: `src/v2/phase9_review/`; compact ledgers/manifests: `docs/V2/phase9_review_evidence/`; full source and output archive: `[LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Report_Review`. Reviewed 100 clips via three-frame contact sheets (not full-length playback), 15 exact geometry cases across all 5 families, 5 downstream diagnostic figures, original/adapted/guard comparisons with exact archived count checks.

Report plate source CSV/NPZ, episode/frame/actor IDs, frozen geometry and output PNG checksums retained.
Critical finding: 9F archived ellipse coverage applied q twice. Independent unit-ellipse membership recalculation over 53,001 method-windows in ten cohorts; corrected conditioned joint 85.97% original holdout, 86.77% fresh original, 97.26% fresh adapted (legacy all 100%). Independent nominal/exact/outer risk flags, actual/CV disk flags and region areas matched on all audited windows.

Frozen historical outputs untouched; corrected raw per-window and aggregate CSVs supersede historical coverage only. Phase 11 reporting must use corrected values; review similar earlier implementations before trusting them.
Fresh geometry improves some averages but worsens RMSE, far-depth performance and false FREE (6.47%->18.13%). All fresh guard variants fail the 2% false-free gate; frozen shadow 12.62% despite 98.66% adapted FREE retention. No performance promotion or safety claim. Report drafting and user scientific review remain pending; no PDF yet.

##### Phase 9 final technical closeout — 2026-12-17
Live watchdog: 9X, stress, visibility guard and Phase11 integration all terminal and not live. Final read-only archive SHA-256 audit (native Windows Python 3.11, 100.5 s): all 61,562 present 9X files (16.40 GiB) hashed, 42,140 historical entries exact, 19,418 later files hashed, four expected mutable status/event changes and three expected missing transient locks, zero unexpected drift.

Complete new snapshot CSV stays in REVIEW; hash and compact JSON summary committed. Source script retained. This supersedes earlier sampled 9X verification, without overwriting frozen historical manifest or original data. Source-level inspection of Phase8F/G uses inv(B) then <=q; unlike Phase9 transfer inv(S) then <=q, those two inspected paths are algebraically consistent; no Phase8 numerical rerun.
Gate-by-gate scientific disposition (original reference: `phase9_scientific_disposition.md`; not resolved in this repository) records demonstrated evidence, remaining unknown mechanisms and research stop/go choices for all major weaknesses. Technical experimental execution/verification/representative review closed; no pending Phase9 numerical jobs. No model/guard promotion; no safety or control claim. Fresh cohort remains untouched for tuning.

Comprehensive report drafting and user review/PDF still pending. Do not repeat experiments merely to turn negative results positive.


##### Phase 9 report figure collection export - 2026-12-17
All 109 prepared report/review PNG images (89 numbered figures, 3 roadmap/architecture diagrams, 17 supplementary figures; 61,592,125 bytes) are saved on the existing Windows Downloads convention in [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Review_Graphics/figures. Preserved the existing Phase9_Report_Review and Phase9_Evidence source archives untouched.

Transferred the PNGs plus figure_index.csv, figure_manifest.json, aggregated numerical inputs and plotting helper source in a 58,482,272-byte ZIP (SHA-256 85aab560677e85ffef29e12de155f7c9404f8c6610bf069184b33a03f78898f3). Recipient validated archive SHA-256 and ZIP CRC, then independently verified every extracted file's SHA-256, size, PNG header, and dimensions against the indexed source.

See README.md and transfer_verification.json in the Windows figure collection. This is a report-asset export, not an experimental rerun or scientific acceptance. Report text and visuals still await user approval; no PDF generated.

##### Phase 9 technical study guide completed - 2026-12-17
User authorized PDF production directly after the review-graphics export. Reviewed the actual Phase 6 (116 pages), Phase 7 (81 pages) and Phase 8 (68 pages) Windows technical study guides by reading their page structures, headings, sample pages and formatting; matched their letter-size topic-focused format, teal header, numbered captioned graphics, native tables, vector math and author/repository footer.

Prepared a standalone chronological account from the Phase 9 scientific disposition, visual/uncertainty review, source case records and frozen numerical results.

Explains previous phases without requiring their reports; covers all original and fresh scenario families, the capture recovery and unsupported cases, original transfer, oracle attribution, tracking/forecasting, learned depth adaptation and development gate failure, paired/family/range analysis, guards, representative geometry cases, downstream stress, corrected uncertainty and exact conflict comparisons.

Includes limitations and no-promotion disposition.
Report construction: structured page source and PyMuPDF renderer; 109 verified source PNGs embedded directly (no synthetic simulation pictures or missing figure placeholders); 51 equation blocks typeset as vector content via offline pdfTeX/pdflatex with embedded Computer Modern Type 1 fonts; 34 native tables. All 140 pages rendered and inspected in page contact sheets, with selected larger pages additionally inspected.

Automated checks verified page bounds, image inclusion, page count, fonts, captions, link and footer. Final report file SHA-256 f80cd970475fe924ab7ed921de28e520b54ed6b6b9e39dd3415ef011a33da3a5 (58,003,127 bytes). The Windows copy was opened by PyMuPDF and confirmed to contain 140 pages and 109 embedded images; destination hash matches the authored PDF. All 109 separately saved PNGs rechecked against figure_manifest.json.
Windows: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase9_Technical_Study_Guide.pdf. The same directory contains guide source files, precompiled vector equations, inclusion checklist, QA summary, rendered contact sheets, and the source ZIP. WSL PDF and source ZIP mirror: results/v2/phase9_technical_study_guide/. Original archives left unchanged.

PDF complete, awaiting reader review; no new experimental claims, no numerical jobs launched, no adaptation promotion or operational safety claim.

</details>


**Supporting historical record:** [DriveScene_Phase9_Report_Review__phase9_project_log_entry.md](History/Recovered_Notes/DriveScene_Phase9_Report_Review__phase9_project_log_entry.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: DriveScene_Phase9_Report_Review__phase9_project_log_entry.md</summary>

##### Phase 9 representative-case and independent uncertainty review — 2026-12-17
The frozen capture, paired replay, downstream scores, stress and guard runs reached numerical terminal states. Fresh 80 episodes/40 pairs (70 supported episodes/35 pairs); no post-hoc model/guard/threshold selection. The automated Phase 11 archive-parity integration completed, 236 checks with zero failures; this verifies arithmetic, not acceptance.
Detailed reproducible method, exact data and artifact paths, selection rules, implementation failures/repairs, commands, metrics with denominators, and limitations: Phase 9 visual and uncertainty closeout (original reference: `phase9_visual_and_uncertainty_closeout.md`; not resolved in this repository).

Review scripts: `src/v2/phase9_review/`; compact ledgers/manifests: `docs/V2/phase9_review_evidence/`; full source and output archive: `[LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Report_Review`. Reviewed 100 clips via three-frame contact sheets (not full-length playback), 15 exact geometry cases across all 5 families, 5 downstream diagnostic figures, original/adapted/guard comparisons with exact archived count checks.

Report plate source CSV/NPZ, episode/frame/actor IDs, frozen geometry and output PNG checksums retained.
Critical finding: 9F archived ellipse coverage applied q twice. Independent unit-ellipse membership recalculation over 53,001 method-windows in ten cohorts; corrected conditioned joint 85.97% original holdout, 86.77% fresh original, 97.26% fresh adapted (legacy all 100%). Independent nominal/exact/outer risk flags, actual/CV disk flags and region areas matched on all audited windows.

Frozen historical outputs untouched; corrected raw per-window and aggregate CSVs supersede historical coverage only. Phase 11 reporting must use corrected values; review similar earlier implementations before trusting them.
Fresh geometry improves some averages but worsens RMSE, far-depth performance and false FREE (6.47%->18.13%). All fresh guard variants fail the 2% false-free gate; frozen shadow 12.62% despite 98.66% adapted FREE retention. No performance promotion or safety claim. Report drafting and user scientific review remain pending; no PDF yet.

</details>


Full local-note provenance: [Recovered_Notes_Index.md](History/Recovered_Notes_Index.md).


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase9_architecture_draft.md](../../V2/phase9_architecture_draft.md) — first recovered revision [47e79bd6](https://github.com/HiHammy/DriveScene_V2/commit/47e79bd63e263bdc3cc80d87869a75027a05ee18).
- [phase9_B_checkpoint.md](../../V2/phase9_B_checkpoint.md) — first recovered revision [7f302d3c](https://github.com/HiHammy/DriveScene_V2/commit/7f302d3c075ba2566d801220fc2927b365d18f04).
- [phase9_B_revision2_checkpoint.md](../../V2/phase9_B_revision2_checkpoint.md) — first recovered revision [6ba642bd](https://github.com/HiHammy/DriveScene_V2/commit/6ba642bd39f5512cd58d2417c3c1941f0c081ca4).
- [phase9_B_development_closeout.md](../../V2/phase9_B_development_closeout.md) — first recovered revision [faf334a3](https://github.com/HiHammy/DriveScene_V2/commit/faf334a36c0f7a6ca23788965bdfafaa8a49d9ec).
- [phase9_C_milestone.md](../../V2/phase9_C_milestone.md) — first recovered revision [6a9968c3](https://github.com/HiHammy/DriveScene_V2/commit/6a9968c35799a232768d6d993b00829819fc788f).
- [phase9_C_dev_freeze_milestone.md](../../V2/phase9_C_dev_freeze_milestone.md) — first recovered revision [67acf729](https://github.com/HiHammy/DriveScene_V2/commit/67acf7292cf0ce3bab5592451a1574627945d77e).
- [phase9_C_closeout.md](../../V2/phase9_C_closeout.md) — first recovered revision [fb895875](https://github.com/HiHammy/DriveScene_V2/commit/fb895875ab1eeda2493fb4ebe1686b47d8b9b47d).
- [phase9_CB_disposition.md](../../V2/phase9_CB_disposition.md) — first recovered revision [e98b8810](https://github.com/HiHammy/DriveScene_V2/commit/e98b8810144e1d3d48230c99af4f4278714e44d4).
- [phase9_X_live_worklog.md](../../V2/phase9_X_live_worklog.md) — first recovered revision [4293f8f1](https://github.com/HiHammy/DriveScene_V2/commit/4293f8f124ac6b7287af154a7f76af70c6f605d4).
- [phase9_X_expansion.md](../../V2/phase9_X_expansion.md) — first recovered revision [1399bb18](https://github.com/HiHammy/DriveScene_V2/commit/1399bb189918a08d5cf3d9e565998164503139fb).
- [phase9_X_json_recovery_milestone.md](../../V2/phase9_X_json_recovery_milestone.md) — first recovered revision [7ef27287](https://github.com/HiHammy/DriveScene_V2/commit/7ef27287693617561b440bbd7d4d8dffeb151766).
- [phase9_visual_and_uncertainty_closeout.md](../../V2/phase9_visual_and_uncertainty_closeout.md) — first recovered revision [1a088faa](https://github.com/HiHammy/DriveScene_V2/commit/1a088faa5fc927783041b42d39b39d45f77258ca).
- [phase9_scientific_disposition.md](../../V2/phase9_scientific_disposition.md) — first recovered revision [7d7a2577](https://github.com/HiHammy/DriveScene_V2/commit/7d7a2577875066d6388dc75651a7ed93f7c1c69a).
- [V2__phase9_project_log.md](History/Recovered_Notes/V2__phase9_project_log.md) — local / archival record; exact initial revision not established.
- [DriveScene_Phase9_Report_Review__phase9_project_log_entry.md](History/Recovered_Notes/DriveScene_Phase9_Report_Review__phase9_project_log_entry.md) — local / archival record; exact initial revision not established.

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
