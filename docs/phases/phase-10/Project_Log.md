# Phase 10 project journal — Real-world transfer and research closure

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Evaluate real-world transfer from Tesla recordings, then investigate bounded measurement-truth, forecasting and compute questions without claiming unsupported physical truth.

**Retrospective disposition.** Final workstreams A/B/C closed with NO_PROMOTION. Reference-free agreement is not independent identity or metric truth; cadence and forecasting results remain conditional. Independent labels, pose/calibration and a sealed drive holdout are unresolved.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase10_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-16 — records saved in Git


#### Preserve DriveScene V2 midpoint reproducibility package

Revision [205026fb](https://github.com/HiHammy/DriveScene_V2/commit/205026fb11247277d59860cb0e6a4cc6868206a9) · recorded 2026-12-16 00:10:31 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


### 2026-12-17 — records saved in Git


#### Phase 11 preliminary paired evidence audit and Phase 10 intake protocol

Revision [d4664ee9](https://github.com/HiHammy/DriveScene_V2/commit/d4664ee9e72fa34357e9b8ea30275b095bb0b46d) · recorded 2026-12-17 11:17:25 -0600.

**Implementation / configuration touched:** [phase10_prepare_manifest.py](https://github.com/HiHammy/DriveScene_V2/blob/d4664ee9e72fa34357e9b8ea30275b095bb0b46d/src/v2/phase10_prepare_manifest.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Prepare private Tesla footage candidate intake for Phase 10

Revision [cd857bbc](https://github.com/HiHammy/DriveScene_V2/commit/cd857bbc945b46214b7e777b77287d29c3f27013) · recorded 2026-12-17 17:55:28 -0600.

**Implementation / configuration touched:** [phase10_intake_tesla_archives.py](https://github.com/HiHammy/DriveScene_V2/blob/cd857bbc945b46214b7e777b77287d29c3f27013/src/v2/phase10_intake_tesla_archives.py).


**Supporting historical record:** [phase10_intake_milestone.md](../../V2/phase10_intake_milestone.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/cd857bbc945b46214b7e777b77287d29c3f27013/docs/V2/phase10_intake_milestone.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at cd857bbc</summary>

##### Phase 10 intake milestone — 2026-12-17

Michael explicitly approved the project-specific Phase 10 Tesla footage directory for local private use. Existing verified archive metadata reports 15 ZIPs and 420 MP4 files; archived integrity verification passed. Independent ZIP central-directory inventory confirmed 105 synchronized filename groups, each with a front, rear, left repeater and right repeater recording. File counts do not establish camera timestamp synchronization.

Front candidates total 3,922,196,885 uncompressed bytes. Three provisional chronology groups are separated by recording gaps greater than five minutes; they are not verified independent drives, nor are the 105 adjacent minute segments independent events.

The existing phase10_prepare_manifest.py synthetic self-test passed (20 clips/100 review frames, duplicate freeze protection).

New phase10_intake_tesla_archives.py prepares local front-only viewing copies, computes exact SHA-256 hashes while ZIP CRC validates each full read, checks camera metadata and three frame decodes per candidate, creates local anonymized contact sheets, assigns provisional chronology groups and records the private candidate review ledger. The original verified archives remain untouched. No GPS metadata is read.

No raw media or archive member names are committed to Git or published.

The private intake job was started with CPU niceness 15 while Phase 9 raw video export continued. It conducts no learned inference, training, tuning, or event selection. The intended output directory is Phase10_Intake within the approved footage root; verify its status.json before using outputs. Actual qualitative review, event separation, coverage/conditions annotations, and the 20–30 event evaluation selection remain pending.

Select and freeze the manifest before any DriveScene inference; use only front camera, and preserve all other camera archives. No scientific claim of real-world metric calibration, TTC, or safety validation is warranted without supporting calibration and reference labels. No new GPU inference before Phase 9 work finishes or is separately scheduled.

</details>


#### Record completed 105 clip private intake

Revision [03ffb1a3](https://github.com/HiHammy/DriveScene_V2/commit/03ffb1a325baa284721a6f9287b81c97143c59fd) · recorded 2026-12-17 17:56:13 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### phase10 B E frozen transfer and audit

Revision [040e3299](https://github.com/HiHammy/DriveScene_V2/commit/040e329950fdd087829c7c14d3ce57db9c9abf71) · recorded 2026-12-17 23:14:00 -0600.

**Implementation / configuration touched:** [phase10_finalize_10B_E.py](https://github.com/HiHammy/DriveScene_V2/blob/040e329950fdd087829c7c14d3ce57db9c9abf71/src/v2/phase10_finalize_10B_E.py), [phase10_review_sheets.py](https://github.com/HiHammy/DriveScene_V2/blob/040e329950fdd087829c7c14d3ce57db9c9abf71/src/v2/phase10_review_sheets.py), [phase10_run.py](https://github.com/HiHammy/DriveScene_V2/blob/040e329950fdd087829c7c14d3ce57db9c9abf71/src/v2/phase10_run.py), [phase10_run_supplement.py](https://github.com/HiHammy/DriveScene_V2/blob/040e329950fdd087829c7c14d3ce57db9c9abf71/src/v2/phase10_run_supplement.py), [phase10_supplement_review_sheets.py](https://github.com/HiHammy/DriveScene_V2/blob/040e329950fdd087829c7c14d3ce57db9c9abf71/src/v2/phase10_supplement_review_sheets.py).


**Saved journal entry — Status** ([source lines 4–4](../../V2/phase10_project_log.md#L4-L4); complete text matched).

10B dataset freeze; 10C frozen inference; 10D unlabeled diagnostics; and 10E AI-assisted coarse visual review completed. Independent human ground truth/verification remains pending. No production or metric safety qualification.


**Saved journal entry — Verified results** ([source lines 7–10](../../V2/phase10_project_log.md#L7-L10); complete text matched).

- Primary: 24 windows / 1,200 2Hz inference frames / 120 visually reviewed frames.
- Roadway supplement: 6 separately frozen windows / 300 2Hz frames / 30 visual reviews. Primary was not overwritten. Supplement was raw-only screened when controls were discovered; no model outputs were consulted before selecting it.
- Combined (descriptive): 22 roadway windows and 8 non-road/parking/access controls, 3 provisional chronology groups, 1500 frames, 150 AI-reviewed frames, 30 annotated overlay videos. No verified independent drive count.
- 11431 emitted track observation rows across two variants; 858 diagnostic-flag frame rows. Not ID switches, unique physical actors, or proven errors.


**Saved journal entry — Method** ([source lines 13–13](../../V2/phase10_project_log.md#L13-L13); complete text matched).

Raw-only maximin scan of 103 eligible candidates, chronology separation and frozen file/frame hashes; 24 primary central source windows, plus six separate roadway supplementary windows. Image-space SegFormer-B2, YOLOv8m using frozen Phase 4 detector configuration, frozen ResNet18 ImageNet appearance, DS-Track-A (frozen GMC and appearance, raw boxes) vs same detector classical raw. No training or threshold tuning.

2Hz nominal frame-index schedule; no synchronized ego state or camera calibration. No metric depth/BEV/TTC. Preserve all original footage and archive member names privately.


**Saved journal entry — Findings and caveats** ([source lines 16–16](../../V2/phase10_project_log.md#L16-L16); complete text matched).

Highway and clear road corridors often looked spatially plausible, including underpasses and night. Potential issue leads include glare-related missing boxes, lane edge vs actual paint ambiguity, alternative-area extension toward shoulders, intersection and parking fragmentation, and near-foreground mask holes. Stationary garage windows generally lacked broad road output in the coarse visuals.

Parking scenes show near actors boxed but are not road-performance evidence. All statements are AI-assisted coarse qualitative observations only; no ground truth labels or human confirmation. Full-resolution human review queue stays local; automated output flags must not be treated as failures.


**Saved journal entry — Local evidence** ([source lines 19–19](../../V2/phase10_project_log.md#L19-L19); complete text matched).

Windows Downloads/DriveScene_Phase10_Footage: Phase10_Research_Run_v1, Phase10_Research_Supplement_v1, Phase10_10B_E_Evidence, Phase10_Automation. Both runs retain frozen manifests, hashes, raw frames, full masks/embeddings, tracks and detections CSV, state and GMC CSV, MP4 overlays, reviewer packets, and supervisor logs.

Combined summary, condition tables, visual review CSV, figures and remaining human-verification queue in Phase10_10B_E_Evidence. All evidence is private; no raw media committed or published.


**Saved journal entry — Reliability** ([source lines 22–22](../../V2/phase10_project_log.md#L22-L22); complete text matched).

Each phase checkpointed; Linux systemd service independent of chat, 3 attempts/heartbeat timeout per stage, per-clip atomic completion, Windows Task Scheduler outer recovery every five minutes for up to 24 hours, terminal auto-disable, retries never alter scientific invariants. Results verified from run markers, hashes, exact keys and readable videos. Separate worktree based on phase9-work commit 7d7a257; Phase 9 worktree untouched.


#### Close Phase 10F cross domain diagnostics and evidence audit

Revision [bc29d0d0](https://github.com/HiHammy/DriveScene_V2/commit/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10) · recorded 2026-12-17 23:39:08 -0600.

**Implementation / configuration touched:** [phase10_F_claims_and_figures.py](https://github.com/HiHammy/DriveScene_V2/blob/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10/src/v2/phase10_F_claims_and_figures.py), [phase10_F_diagnostics.py](https://github.com/HiHammy/DriveScene_V2/blob/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10/src/v2/phase10_F_diagnostics.py).


**Saved journal entry — 10F scientific closeout — 2026-12-17** ([source lines 25–25](../../V2/phase10_project_log.md#L25-L25); complete text matched).

Technical execution complete, NO_PROMOTION. All 1470 Tesla GMC transition replays reproduced the archived decisions and transforms; 7800 original Phase9 transition ledger rows compared. Roadway original masked acceptance 459/1078; 595/600 quality-gate roadway rejections violate inlier-ratio gate. Controlled all-pixel matched roadway interval chain acceptance 100/264 (2Hz), 137/264 (4Hz), 186/264 (8Hz). Not reference pose or tracking accuracy.

All four diagnostic stages passed first attempt. Final audit: 30 selected source hashes, 1500 masks/overlay frames, 11634 linked detections/embeddings, 11431 track rows; 1003 files / 366581599 bytes captured in generated-evidence snapshot. See [10F scientific disposition](../../V2/phase10_F_scientific_disposition.md) and Windows Phase10_10F_Evidence for raw CSV, PNG, case plates, protocol, hashes and logs.

Human ground truth 0; no metric 3D, forecasting or risk claims. PDF and publication review intentionally deferred; Phase11 not started.


**Supporting historical record:** [phase10_F_scientific_disposition.md](../../V2/phase10_F_scientific_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10/docs/V2/phase10_F_scientific_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at bc29d0d0</summary>

##### Phase 10 — technical closeout and cross-domain scientific disposition (10F)
2026-12-17 | DriveScene V2 | Michael Arrant | NO_PROMOTION
Technical execution closed; independent human annotation/verification and final PDF are not completed. The report should preserve the negative and limited findings, not imply an autonomous-driving validation.

##### Question and experimental scope
Does the previously frozen image-space stack transfer qualitatively from public/simulated datasets to personal Tesla camera data, and can an observable mechanism explain rejected global motion compensation (GMC)? Phase 9 had calibrated CARLA geometry and actor truth; Phase 10 has neither synchronized ego telemetry nor camera calibration/reference pose/identity labels.

Therefore transfer is tested only as an image-space observation and engineering diagnostic, not a ground-truth benchmark. Source footage is private. No weights, gates or tracker configuration were changed.

10A approved footage intake; 10B freeze; 10C inference; 10D diagnostics; 10E assisted review; 10F cross-phase comparison, controlled GMC diagnostic and evidence verification. The original frozen 24 windows (1200 frames) and separately frozen six-window roadway supplement (300 frames) remain distinct.

Combined descriptions use 30 windows, 22 roadway (17 daylight/5 night), 8 controls, 1500 nominal 2Hz frames, 150 assisted review frames, 30 annotated MP4s. Three provisional chronology groups are not verified independent drives. The 858 diagnostic flags are not confirmed failures; 11,431 emitted observations across both tracker variants are not distinct vehicles, ID switches, or accuracy. Human-verified ground-truth frames: zero.

No Tesla-specific training or adaptation.

##### Why these experiments
GMC was a shared frozen primitive across Phase 9 and 10; acceptance/rejection and the estimator's internal consensus are observable even without reference pose. Comparing raw per-transition ledgers is preferable to comparing visual impressions. Phase 10 images were 1280x960 vs 1600x900 CARLA and detector boxes/thresholds differed, so cross-domain differences are descriptive.

A cadence intervention on the same endpoints with fixed all-pixel mask policy is a more defensible isolated diagnostic; it predates diagnostic replay but follows primary output access. It is not an unseen holdout.

##### 10F.1 — archive and parity
Phase 9 original development 631/1560 (40.45%), original holdout 1036/3120 (33.21%), and fresh original 882/3120 (28.27%) GMC gate acceptance; 2549/7800 (32.68%) pooled descriptively, not an independence-based estimate. Fresh original/adapted image-space predictions are not counted twice. Tesla original masked primary 707/1176 (60.12%); supplement 81/294 (27.55%); combined 788/1470 (53.61%).

Roadway only 459/1078 (42.58%), daylight 300/833 (36.01%), night 159/245 (64.90%), controls 329/392 (83.93%). Night is not inherently easier: scene mix, lighting, vehicle motion, texture, mask and selection confound comparison. Even across primary/supplement the rate changes substantially (primary roadway daytime 285/686 vs supplement 15/147). No cross-domain accuracy comparison.

Instrumented replay of all 1470 Tesla transitions matched the original function, archive gate and archived transforms within 1e-6 on 1470/1470. Both frozen cohort manifests and Phase 9 GMC archives were hash verified.

The frozen GMC primitives use half-resolution Shi-Tomasi, pyramidal Lucas-Kanade, forward-backward consistency <=1.5 px, endpoint background masks from frozen detector boxes, RANSAC partial affine model (2 px half-scale reprojection threshold). Gate requires at least 15 correspondences/inliers, inlier fraction >=0.5, scale 0.8–1.25, magnitude of rotation <=15 degrees.

Rejected transforms use identity fallback, not a verified stationary ego vehicle. Seed 42. No calibrated camera pose.

##### 10F.2 — observable rejection mechanism
Roadway: 600 quality-gate rejections, 19 insufficient-valid-track rejections, 459 acceptances. Of 600 quality-gate rejections, 595 (99.17%) violated the inlier-ratio predicate, 35 insufficient inliers, 3 scale, 0 angle; predicates overlap. All windows: 612 quality gates, 607 ratio, 40 inlier count, 3 scale, 0 angle; 45 few features, 25 few valid tracks. Roadway median ratio accepted 0.710 vs quality-rejected 0.372.

This identifies the immediate decision mechanism (poor single-transform consensus), not the physical root cause. Parallax, independently moving objects, missed masks, blur, displacement and scene texture remain competing causal hypotheses. Rejection is not inherently a bad decision, and acceptance is not proof of correct egomotion.

##### 10F.3 — matched cadence diagnostic
Protocol fixed 12 target transitions per clip (indices 4,8,...,48); 360 matched ~0.5s intervals, 264 roadway. All arms use the same all-pixel policy, identical endpoint frames and frozen algorithm; intermediate source frames subdivide each interval at nominal 4 and 8 Hz, with measured time differences retained. A chain passes only when every constituent step passes.

These results must not be compared as if the unmasked 2Hz arm were the original masked run.

| Roadway | 2Hz direct | 4Hz 2-step chain | 8Hz 4-step chain |
|---|---:|---:|---:|
| Accepted individual steps | 100/264 (37.88%) | 306/528 (57.95%) | 860/1056 (81.44%) |
| Complete interval acceptance | 100/264 (37.88%) | 137/264 (51.89%) | 186/264 (70.45%) |
| Daylight chains | 61/204 (29.90%) | 89/204 (43.63%) | 134/204 (65.69%) |
| Night chains | 39/60 (65.00%) | 48/60 (80.00%) | 52/60 (86.67%) |

The complete-chain 8Hz vs 2Hz change is +32.58 percentage points; of 164 direct rejects, 94 passed 8Hz, and 8 of 100 direct passes failed 8Hz. Thus higher cadence is a promising intervention for the internal gate, not uniformly beneficial. Control chains 86/96, 95/96, 84/96: non-monotonic. Median roadway step timing was 0.4996, 0.2498, 0.1387 s; nominal frequencies not claimed as exact.

All frames are in previously inspected clips with temporal/drive dependence. Full-image masking admits dynamic actors; no independent pose truth, no downstream higher-cadence tracker replay, no tracking accuracy or compute throughput claim. Do not simply relax the gate or promote 8Hz GMC.

Candidate future experiment: labeled identities and static landmarks/reference pose, frozen original masked vs matched intermediate-frame masks, cadence and computational ablation, whole-drive holdout, transform error and downstream association metrics, precommitted pass criteria.

##### 10F.4 — scientific claims across phases
Phase 9 original holdout eligible actor matching 2678/2796 (95.78%) fell to 2497/2789 (89.53%) on fresh; observed guardrail false positives and missed vehicle support a visibility hypothesis, not equivalent Tesla detector metrics. Phase 9 fresh DS-Track-A IDF1 0.5612, MOTA -0.2219, 10 switches, 2980 FP; Phase 10 has no identity truth for these measures.

Phase 9 fresh masked depth adaptation MAE 6.963 to 5.485 m yet RMSE 10.185 to 12.039 m and 60–80m MAE 10.153 to 24.702 m; false FREE 3552/54896 to 9954/54896, all visibility guard variants failed <=2% gate. Phase 10 tests no metric depth, 3D occupancy/BEV, TTC, world-coordinate motion forecast, calibrated uncertainty, collision probability or closed-loop control. It neither rescues nor validates Phase 9.

Coarse Tesla mask, glare/missed-box and temporal fragmentation leads require human verification. See cross_phase_scientific_claims.csv; Phase 9 evidence remains unchanged.

##### Artifacts, QA and reproducibility
Private Windows Downloads/DriveScene_Phase10_Footage:
- Phase10_Research_Run_v1 and Phase10_Research_Supplement_v1: frozen manifests, frames, masks, embeddings, detections/tracks/GMC CSV, 30 videos and review packets.
- Phase10_10B_E_Evidence: visual review/issue leads, comparative summaries, raw CSV and independent-review queue.
- Phase10_10F_Evidence: protocol.json; phase9_archived_gmc_transitions.csv; masked_gmc_replay.csv; gmc_gate_predicates.csv; cadence_steps.csv, cadence_chains.csv, cadence_paired_intervals.csv, cadence_summary.csv; cross_phase_gmc_summary.csv, tracking_diagnostics_per_window.csv, cross_phase_scientific_claims.csv; privacy-reduced case plates and keys (four cases); PNG charts and formula/pipeline diagrams; final_archive_summary.json and snapshot manifest; all supervisor logs.
- Phase10_Automation: executable scripts and watchdog source. Reproduction from authorized local workstation in phase10-work using original Phase2 virtual environment: python -u src/v2/phase10_F_diagnostics.py supervise (validates frozen source hashes; existing stage checkpoints reused, no reroll).
Audit PASS: 30 original selected clip SHA-256 matches, 1500 masks, 11634 detections and corresponding embeddings, 11431 valid linked track observations, every frame of all 30 rendered videos decoded (1500). Snapshot of generated evidence/scripts: 1003 files, 366,581,599 bytes, manifest SHA256 0b54d8b0ce8d1fc46850cfd43731f2947a2a8d8671ac6620b384035af933bc7e.

Not a full rehash of 420-file decrypted source archive, not off-device backup, not evidence of model accuracy. Mutable heartbeats/current logs excluded. All four 10F stages succeeded on attempt 1. No raw media committed/published, no PDF generated, no Phase 11 work started.

##### Closeout
Technical research complete as scoped (NO_PROMOTION). Publication/privacy decisions and independently human-verified ground truth remain pending. No real-world safety or production readiness claim. Phase 11 can later incorporate the matched cadence ablation as a conditional engineering finding, not an independent benchmark or accuracy improvement. Report generation intentionally deferred at Michael's instruction.

</details>


#### Reopen Phase 10 G N with resumable local research queue

Revision [16019c9e](https://github.com/HiHammy/DriveScene_V2/commit/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0) · recorded 2026-12-17 23:48:05 -0600.

**Implementation / configuration touched:** [phase10_G_metadata_preflight.py](https://github.com/HiHammy/DriveScene_V2/blob/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0/src/v2/phase10_G_metadata_preflight.py), [phase10_expanded_supervisor.py](https://github.com/HiHammy/DriveScene_V2/blob/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0/src/v2/phase10_expanded_supervisor.py).


**Saved journal entry — Expanded Phase 10 reopening** ([source lines 28–28](../../V2/phase10_project_log.md#L28-L28); complete text matched).

Michael requested deeper real-world study 10G–10N before PDF. Baseline 10A–F preserved verbatim; see [expanded plan](../../V2/phase10_expanded_research_plan.md). Initial 10G metadata preflight queued; no independent calibration or truth claimed. Detached sequential job supervisor and Windows watchdog with bounded retry and checkpoints, scheduled continuations subject to normal model availability.


**Supporting historical record:** [phase10_expanded_research_plan.md](../../V2/phase10_expanded_research_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0/docs/V2/phase10_expanded_research_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 16019c9e</summary>

##### DriveScene V2 expanded Phase 10G–10N — execution handoff
2026-12-17 | Michael Arrant | baseline bc29d0d, branch phase10-work.
Owner requests GPT-6.2 Sol High when available; honor normal usage limits. Resume at the next available scheduled check, not by bypassing limits. No PDF or Phase 11. Retain original 10A–F technical evidence and negative scientific disposition unchanged. A stage may be executed and scientifically blocked on missing truth; do not invent success.

Windows base [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase10_Footage; WSL [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Footage; repo [WORKSPACE]/DriveScene-phase10; Python [WORKSPACE]/DriveScene/.venv-phase2/bin/python. New output Phase10_Expanded_Evidence, each stage separate; original primary and supplement never overwritten. No private data uploaded.

Source hashes, actual measured timestamps, checkpoint/model hashes, configurations, script hashes, stage logs, CSV/NPZ/PNG and selected private overlays retained. Source footage remains approved local only. Check free space/GPU/CPU/disk and active jobs before execution; no overlapping GPU jobs or arbitrary large downloads. Use existing models where provenance known. No new model training on these evaluation clips.

Preserve both cohorts separately, report scene/group dependence (not independent frames/drives); any new raw-screened cohort independently frozen before outputs accessed. Runtime estimates and compact progress.

##### Stage research plan and evidence gates
- 10G calibration/data readiness: inventory camera metadata, timebase, source streams, synchronized telemetry and existing calibration reference strictly within approved intake/archive and repo. Verify geometry/timebase/model provenance; distinguish nominal intrinsics from validated calibration, and monocular scale ambiguity. If no target/pose reference, bound plausible sensitivity with explicitly hypothetical camera parameters; no metric calibration claim. Initial local preflight is not full G completion.
- 10H monocular depth: frozen available depth checkpoint(s), reference-free relative depth, scale/shift aligned temporal consistency only with correspondence and occlusion controls; static/dynamic split, masks, glare/night statistics, representative case plates and raw maps. If no reference, no metric depth accuracy or superiority; separate relative ranking from true distance.
- 10I visual odometry: same-window fixed-cadence affine GMC vs defensible camera motion alternative (e.g., essential-matrix only with explicitly stated justified/hypothetical intrinsics); robust correspondence diagnostics, parallax/moving-actor masks and rotation/translation direction ambiguities, forward/backward consistency, failures, no absolute pose/scale without ground truth. Keep 10F original fixed.
- 10J tracking: freeze 2/4/8Hz matched clips and same YOLO weights/operating point, separate detection rate vs GMC rate, baseline classical vs DS-Track-A; matched endpoints, comparable observation counts normalized; continuity/fragmentation proxies, human identity review when available; report no IDF1/MOTA/ID switches absent labels. Save raw sequences, overlays and compute cost.
- 10K prediction: image-space centroid/box trajectories, causal past-only history, fixed future horizon, constant position/velocity/KF baselines and any existing eligible approach, matched truth proxy from independent reviewed annotations if available; otherwise future detection agreement with survivor/selection bias, not true forecast accuracy. Distinguish absolute image-space position vs displacement; no world-coordinate TTC.
- 10L robustness: condition strata with separately frozen primary/supplement; day/night/glare/occlusion labels marked provenance; paired controlled corruption if warranted, matching source endpoints and detector; report sample sizes, attrition, performance proxies/failure leads, dependence and negative findings.
- 10M benchmark: deterministic blind annotation queue for boxes/class/identities/mask subset; review rubric, interrater QC and raw frame hashes; never claim AI-assisted labels are independent human truth. Run verified benchmark only if real independent annotation is available; otherwise package + exact pending blocker, retain separate evaluation split.
- 10N integration: link stage provenance, quantify error propagation using controlled component replacements on matched inputs where observable; distinguish proxy and truth; compare Phase9 only for compatible quantities; no promotion/road readiness; audit raw outputs, code and numerical consistency. Update log/checklist and commit. Technical closure only with explicit blockers; no PDF.

##### Local restart contract
Check Phase10_Expanded_Evidence/status.json and heartbeat.json, per-job receipts, logs, git status and systemd user unit drivescene-phase10-expanded. On real errors inspect logs, fix only infrastructure or document new scientific protocol if change required, do not modify data/metrics to force success. Call supervisor only for tested explicitly queued jobs; do not just mark steps complete.

Local Python supervisor runs queued work sequentially, enforces timeout/heartbeat and 3 attempts, skips verified completed receipts; Windows task DriveScene-Phase10-Expanded-Watchdog checks active runner every five minutes while work is queued. The next scheduled ChatGPT turn designs/implements next stage; the PC cannot invent unimplemented research. Register/re-enable watchdog when queue gains more work, then disable when idle or terminal.

Use unique job IDs and an explicit result PASS artifact, update queue only while runner idle, record stage scientific disposition separately. At the end disable local watchdog and scheduled continuation task.

</details>


#### Queue frozen Tesla relative depth inference at matched cadence

Revision [4440c311](https://github.com/HiHammy/DriveScene_V2/commit/4440c311283ef2fe4a03eaeb110dddede5d35d04) · recorded 2026-12-17 23:55:04 -0600.

**Implementation / configuration touched:** [phase10_H_depth_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/4440c311283ef2fe4a03eaeb110dddede5d35d04/src/v2/phase10_H_depth_cache.py).


**Saved journal entry — Expanded Phase 10 reopening** ([source lines 30–30](../../V2/phase10_project_log.md#L30-L30); complete text matched).

10H fixed relative depth cache queued ahead of full 10G calibration feasibility analysis to use idle GPU. 5910 frames (1500 original 2Hz plus nested nominal 8Hz source frames), 30 frozen clips, existing Depth Anything V2 ViTS weights, no metric claim. Protocol and exact code/weight/input hashes frozen before prediction; raw stride4 maps, frame CSV and visual samples saved privately. Separate GPU workload, no dependency on verified intrinsics.


### 2026-12-18 — records saved in Git


#### Queue frozen matched cadence perception cache and combined videos

Revision [87154449](https://github.com/HiHammy/DriveScene_V2/commit/87154449f6e8d2f55ae85773062e7c2580cc6187) · recorded 2026-12-18 00:07:02 -0600.

**Implementation / configuration touched:** [phase10_J_perception_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/87154449f6e8d2f55ae85773062e7c2580cc6187/src/v2/phase10_J_perception_cache.py).


**Saved journal entry — Expanded Phase 10 reopening** ([source lines 32–32](../../V2/phase10_project_log.md#L32-L32); complete text matched).

10H relative-depth cache completed. 10J matched-cadence frozen detection, segmentation, appearance and integrated depth/segmentation/box video cache queued (5910 frames; no ground truth). Downstream association ablation remains pending.


#### Freeze 10G timestamp audit and hypothetical calibration sensitivity

Revision [22e8830a](https://github.com/HiHammy/DriveScene_V2/commit/22e8830aeda540537dfe43527537f4c4a982f4ea) · recorded 2026-12-18 03:04:17 -0600.

**Implementation / configuration touched:** [phase10_G_calibration_feasibility.py](https://github.com/HiHammy/DriveScene_V2/blob/22e8830aeda540537dfe43527537f4c4a982f4ea/src/v2/phase10_G_calibration_feasibility.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 35–36](../../V2/phase10_project_log.md#L35-L36); complete text matched).

At 03:01 local, detached unit absent; queue was QUEUED for frozen 10J perception cache, with no attempt log/checkpoints, no GPU workload and the completed 10H cache receipt (5,910 relative depth frames). Windows watchdog had disabled itself after the preceding exhausted queue and had not been re-enabled. Recovered the existing frozen job with the original script hash and re-enabled only the named expanded watchdog. No duplicate GPU work.

The 10J cache is preparatory, not completion of association/cadence study.
Frozen 10G_calibration_feasibility_v1 protocol and implementation (sequential container timestamp audit, hypothetical ground-ray normalized sensitivity; synthetic tests pass). Metadata inventory and repo review found no verified Tesla-specific intrinsics/extrinsics or synchronized calibration/pose reference; prior nuScenes calibration is inapplicable. Queue append only when current shared runner is idle. No new scientific output claimed yet.

See phase10_G_calibration_feasibility_protocol.md.


**Supporting historical record:** [phase10_G_calibration_feasibility_protocol.md](../../V2/phase10_G_calibration_feasibility_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/22e8830aeda540537dfe43527537f4c4a982f4ea/docs/V2/phase10_G_calibration_feasibility_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 22e8830a</summary>

##### 10G calibration feasibility — frozen analytical protocol
2026-12-18 | Michael Arrant | 10G_calibration_feasibility_v1

##### Question and boundary
Can the approved footage establish metric camera geometry or a synchronized ego-motion reference? The existing metadata preflight is a separate completed job. It verified the 30 selected source files and inventoried approved intake/decrypted archives; filename hints are not calibration evidence. Phase10 intake CSVs describe camera/archive membership, raw video summaries and review status only.

The tracked repository has nuScenes-derived metric calibration work and camera analyses; those calibrations are not transferable to these Tesla videos. The Phase10 technical documents explicitly state that calibrated intrinsics/extrinsics and reference pose are unavailable.

No verified camera serial, distortion, mounting attitude/height, synchronized IMU/GPS/vehicle ego state, depth reference or calibration target is available in the adopted scope. No external camera specification will substitute for measured calibration.

##### Frozen experiment (before analysis)
1. Reuse 24 primary + six supplementary frozen windows, separate cohort labels. Validate source hash and schedule. Read each selected video's container presentation timestamps via sequential OpenCV FFmpeg grabs from source index 0 through the last scheduled frame (no seeking). Extract exactly the original 50 frames and 197 nested nominal 8 Hz frames (each original source-frame interval split into four rounded equal subintervals, no changed endpoints). Compare each sample's container elapsed time to frame-index/FPS elapsed time; report per-clip signed offset and absolute p95/max, and positive interval median/min/max at nested nominal 8, 4, 2 Hz. Preserve actual container PTS in milliseconds with validity/monotonicity flags. Missing/non-monotonic timestamps are reported, not replaced with inferred timestamps. These timestamps are local media time, not sensor exposure or synchronized clock truth. No footage/references outside approved intake.
2. Run a purely hypothetical zero-distortion pinhole/flat-ground sensitivity grid: horizontal FOV 60/90/120 deg, downward pitch 0/3/6 deg, principal point vertical offset -0.03/0/+0.03 times image height; square pixels, centered x, 1280x960 (verified only if all selected clips match), normalized camera height H=1. Test image rows 0.45,0.50,0.55,0.60,0.70,0.85,0.95 times image height at center x. For q=(v-cy)/fy and downward pitch t, forward ground intersection / H = (cos(t)-q*sin(t))/(sin(t)+q*cos(t)). If denominator <=1e-12 or forward intersection <=0, mark no forward intersection. Report per-row valid scenarios, min, median, max and max/min of positive finite intersection. The 27 scenarios are illustrative stress assumptions, not measured hardware parameters or statistical confidence intervals; no calibrated range, focal length, BEV or metric TTC. Near-horizon singularity is expected; do not clip ranges or force finite distances.
3. Provenance: hash frozen inputs and scripts; atomic per-window timestamp CSV/JSON completion, private records/plots. Save sensitivity raw CSV and PNG; summarize per cohort without equating clips to independent drives. Verify exact sample counts and synthetic ray tests (center horizon invalid at zero pitch; q=1 -> normalized distance 1; 45 degree pitch center -> normalized distance 1; invalid upward ray). Technical PASS requires all 30 checkpointed; scientific disposition remains metric calibration/reference unavailable even if timestamps are usable.
4. This is a post-hoc feasibility study on accessed windows, not a performance test. No optimization, retraining, ground truth, or modification of 10A-F.

</details>


#### Close 10G feasibility with timing anomaly and calibration limits

Revision [073fca37](https://github.com/HiHammy/DriveScene_V2/commit/073fca37684074a3b7d3e39e7bc9ff5c04509f05) · recorded 2026-12-18 03:14:26 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 38–38](../../V2/phase10_project_log.md#L38-L38); complete text matched).

10G analytical feasibility technically PASS (30 clips, 5910 container timestamps, 189 hypothetical normalized ray cases). Primary worst timing mismatch 2.2147 s in P10_019; no hardware-synchronized clock or camera calibration/reference. Use measured local media timestamp deltas in new temporal diagnostics; preserve original frame indices/protocol. See phase10_G_calibration_feasibility_disposition.md.

10J preparatory perception cache PASS (5910 frames, 45702 detection rows, 30 combined videos; all per-clip files/hash and video counts checked). Scientific tracking ablation still pending, no identity or metric claims.


**Supporting historical record:** [phase10_G_calibration_feasibility_disposition.md](../../V2/phase10_G_calibration_feasibility_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/073fca37684074a3b7d3e39e7bc9ff5c04509f05/docs/V2/phase10_G_calibration_feasibility_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 073fca37</summary>

##### 10G calibration feasibility — disposition (2026-12-18)
Technical execution PASS; scientific disposition CALIBRATION_AND_REFERENCE_UNAVAILABLE. See the frozen protocol and private 10G_calibration_feasibility_v1 receipt. Primary and supplement kept separate.

- 30 source hashes checked, 5,910 container timestamp samples (197/window), original 1,500 indices retained. Every window has finite and strictly increasing reported local media timestamps. These are OpenCV FFmpeg container timestamps, not proof of synchronized camera exposures, ego state, or sensor clock alignment.
- Primary 24 windows: median clip maximum absolute elapsed deviation from index/average-fps = 17.66 ms; worst 2.2147 s (P10_019). Supplement six: median 19.75 ms; worst 27.21 ms. P10_019 nominal 24.49295 s window versus 24.04430 s container elapsed; internal deviation reached 2.2147 s despite monotonic timestamps, nominal nested 8 Hz intervals varied 77.R175.1 ms. Cause unverified; this invalidates an assumption of exact uniform time spacing. Keep the original frozen indices, use actual container deltas for new temporal calculations with the full timing audit retained; do not revise 10aF.
- 27 explicitly hypothetical undistorted flat-ground scenarios per image row (189 grid rows). At image height 45%, only 10/27 have positive forward ground intersections; valid normalized distance/H spans 11.4Q2246.97. At 50%, 20/27 valid, 5.4R135.31. At 70%, all 27 valid but 1.336.79 (5.09x range). These are scenario assumptions and near-horizon singularity, not confidence intervals, metric depth estimates, or actual Tesla parameters. Without verified intrinsics, distortion, camera mounting, camera height, underlying road geometry and independent reference, no metric BEV/3D/range/pose claim is defensible.
- G timestamp CSV/JSON checkpoints independently verified for all 30 windows, sensitivity PNG decoded; raw grid/summary CSVs, protocol and hashes preserved. Full calibration blocked scientifically; proceed with relative, image-space, reference-free diagnostics only.
- The previously frozen 10J preparatory cache completed on first attempt: 5,910 frames, 45,702 detection rows (not unique actors and not verified correct), 30 integrated relative-depth/semantic/box overlay MP4s, masks, appearance vectors. All 30 per-clip artifact hashes and video frame counts independently verified. This is not the completed tracking ablation.

</details>


#### Queue frozen 10H sparse relative depth temporal consistency

Revision [3c2d0b6c](https://github.com/HiHammy/DriveScene_V2/commit/3c2d0b6c9581eb3bf22ab3710d01bbe939a6aa1e) · recorded 2026-12-18 03:17:06 -0600.

**Implementation / configuration touched:** [phase10_H_relative_temporal.py](https://github.com/HiHammy/DriveScene_V2/blob/3c2d0b6c9581eb3bf22ab3710d01bbe939a6aa1e/src/v2/phase10_H_relative_temporal.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 40–40](../../V2/phase10_project_log.md#L40-L40); complete text matched).

10H relative-depth temporal v1 frozen and queued after verified G disposition: 10,290 matched pairs at nested nominal 2/4/8 Hz with actual container dt, sparse bidirectional optical flow, brightness/occlusion proxies, detector mask exclusion, disjoint spatial held-out background alignment and separate actor-box proxy. Synthetic mask/fit/stride/LK tests PASS.

Raw maps, correspondence NPZ, pair CSV, fixed pair plates and cohort condition summary; no metric truth or accuracy. See phase10_H_relative_temporal_protocol.md.


**Supporting historical record:** [phase10_H_relative_temporal_protocol.md](../../V2/phase10_H_relative_temporal_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/3c2d0b6c9581eb3bf22ab3710d01bbe939a6aa1e/docs/V2/phase10_H_relative_temporal_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 3c2d0b6c</summary>

##### 10H relative-depth temporal consistency v1 — frozen protocol
2026-12-18 | Michael Arrant | 30 original frozen windows; no training, no metric depth truth.

Use the completed Depth Anything V2 ViTS stride-4 cache and exact detector-cache frame IDs; primary/supplement remain separate. All 49, 98, and 196 chronological adjacent pairs per window at nested nominal 2, 4, 8 Hz respectively (10,290 pairs total) are retained. Use 10G verified container timestamp differences, not constant nominal time; preserve all clips including P10_019. Do not change 10A-F.

##### Correspondence and masking
Decode original RGB selected frames sequentially; 640x480 grayscale (area-resized), 400 Shi-Tomasi features per earlier frame (quality .01, minimum separation 8 px, block 7), pyramidal LK (21x21, level 3, 30 iterations/epsilon .01), forward-backward check <=1 half-resolution pixel; remove out-of-grid/nonfinite and mean-point brightness mismatch >35 intensity units.

Report raw feature count, LK bidirectional status, in-grid count, FB count, photometric count. This is a visibility/occlusion proxy; it does not ensure same 3D surface. Detector masks: all six cached actor classes, conf >=.35, expand each box 8 original pixels at both endpoints. Outside both = background proxy; inside both unexpanded = actor-box proxy; all else excluded from alignment. Not static/dynamic ground truth, no identity guarantee.

Map half-resolution pixel centers to original (2*x+.5) and bilinearly interpolate stride-4 depth centered at (2+4*j,2+4*i). Record sampled predicted semantic classes (0..3) from nearest original pixel, both-end bright-dark intensity proxies, and actual container dt.

##### Frozen alignment and evaluation
For each pair, use background-proxy pairs in 64x64 half-resolution checkerboard cells with even parity for affine fit; odd parity background points for evaluation. Require >=20 fit and >=20 background test points; if scale/variance invalid or too few, record attrition, no imputation.

Fit source depth signal (arbitrary relative units) = positive a * later signal + b, using initial least-squares and three deterministic Huber reweightings (1.345 * 1.4826 * median absolute residual deviation, lower bound 1e-8). Require positive finite a and source full-map p95-p05 >1e-8. Compare unaligned vs aligned held-out MAE divided by source-map p95-p05, median signed residual, and Spearman rank correlation.

Apply the same background-derived transform to held-out actor-box proxy points if >=5; they are selected visible box-covered features, not true moving-object depth. Retain raw point coordinates, signal values, FB/brightness residual and split labels as compressed NPZ, pair-level metrics and attrition CSV; no leakage of test points into alignment. Alignment is an evaluation-time nuisance transformation, not a calibrated model or new training.

Both camera motion and true object depth change can contribute to residuals; low residual is not proof of accuracy, scale stability, or geometric correctness. No image-wide temporal error from sparse features.

##### Summaries
Report per-clip and cohort/cadence medians of per-pair MAEs (equal clips within cohort), coverage/attrition; record actual dt, source-frame intensity mean, percent >=245 (saturation proxy) and <=30 (dark proxy). Predetermined darkness strata mean <64, 64-127.999, >=128, high saturation proxy >=2%; report eligible pair counts and unweighted pair median only within each cohort/cadence, marked dependent observations.

No independent night/glare labels. Illustrate exact 0->4,96->100,192->196 2 Hz pair indices per clip, showing surviving correspondence vectors with mask class; retain relative depth maps from previous cache. No cherry-picking or threshold tuning. Technical PASS requires all 30 checkpointed, all pairs present, raw outputs and declared images saved even when no valid fit. Scientific outcome limited to reference-free relative-depth agreement.

</details>


#### Close 10H with audited reference free consistency and attrition

Revision [770aa4c1](https://github.com/HiHammy/DriveScene_V2/commit/770aa4c141eee975f090282e4d0ec1d6b06fd648) · recorded 2026-12-18 03:22:28 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 42–42](../../V2/phase10_project_log.md#L42-L42); complete text matched).

10H temporal relative-signal analysis technical PASS: 10290 pairs, 9233 valid fits, 2362680 raw sparse correspondence rows, 90 fixed plates; all per-clip artifact hashes and counts verified. Primary equal-clip median normalized background raw/aligned residual .01015/.00816 at 2 Hz and .00764/.00604 at 8 Hz; actor-box residual worsened with background alignment at every primary rate.

P10_010 zero valid fits due to box-excluded background, P10_004 anomalous 8 Hz correspondence attrition. No true depth or static/dynamic truth. See phase10_H_relative_temporal_disposition.md; next stage 10I.


**Supporting historical record:** [phase10_H_relative_temporal_disposition.md](../../V2/phase10_H_relative_temporal_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/770aa4c141eee975f090282e4d0ec1d6b06fd648/docs/V2/phase10_H_relative_temporal_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 770aa4c1</summary>

##### 10H relative-depth temporal agreement@— disposition (2026-12-18)
Technical PASS, reference-free sparse relative signal agreement only. No metric depth truth or aligned true-distance accuracy. The existing frozen Depth Anything V2 ViTS cache contains 5,910 stride-4 relative maps; exact nested indices, source hashes, and 10G container dt retained. Temporal diagnostic completed first attempt, 10,290 pairs, 9,233 valid affine fits (89.73%), 2,362,680 finite raw correspondence rows, 90 fixed case plates.

Independently verified every per-clip checkpoint hash, exact pair counts, NPZ shape/count/finite values, PNG decode and result receipt.

| Cohort | Nominal Hz | Fits / attempted | Background paired raw / affine-aligned | Actor-box paired raw / affine-aligned |
|---|---:|---:|---:|---:|
| Primary 24 | 2 | 1005 / 1176 | .01015 / .00816 | .01327 / .01608 |
| Primary 24 | 4 | 2171 / 2352 | .00912 / .00681 | .00971 / .01087 |
| Primary 24 | 8 | 4200 / 4704 | .00764 / .00604 | .00792 / .00880 |
| Supplement 6 | 2 | 197 / 294 | .01134 / .00915 | .00751 / .01504 |
| Supplement 6 | 4 | 519 / 588 | .00911 / .00738 | .01496 / .01170 |
| Supplement 6 | 8 | 1141 / 1176 | .00871 / .00716 | .01069 / .00899 |

Values: medians of clip medians on common available fits within each comparison, residual normalized by earlier frame's relative-signal p95p05. Actor eligible clips differ across cadence (primary 21/24; supplement 3/6, 5/6, 6/6), so across-rate differences are descriptive only. Background eligible primary 23/24, supplement 6/6.

Points are dependent sparse optical-flow survivors, not independent truth, and changed viewpoint or object motion can change true depth. Alignment reduced aggregate background disagreement but increased actor-box residual in primary at each cadence and supplement at 2 Hz. Do not equate improved relative consistency with depth accuracy or promotion.

Background Spearman equal-clip medians primary .976/.981/.983 and supplement .966/.975/.984; rank agreement of predicted signal, not verified distance ordering.

Attrition reveals hard counterexamples: P10_010 zero valid fits at all rates because median fit/test background counts only 3/3 while median box-covered count 386 (actor mask coverage, not proven dynamic); P10_011 155/343 valid fits with median background split counts near/below threshold. P10_004 49/49 at 2 Hz, 96/98 at 4 Hz, but only 3/196 at 8 Hz; median FB survivors 154,156,15 respectively.

This is real observed correspondence attrition, its cause unverified; no thresholds changed and no omitted clips. Retain as a follow-up lead in VO/cadence study. Fixed condition brightness/saturation proxies saved, not verified glare/night labels; primary 2 Hz has zero >=2% saturated pairs, so no inference for that empty stratum.

Local evidence: Phase10_Expanded_Evidence/10H_relative_temporal_v1 with raw NPZ, pairs CSV, per-clip/condition/cohort summaries, fixed case plates and cadence PNG. Relative maps in 10H_relative_depth_cache, hashes and protocol linked. No metrics of physical proximity, road readiness, or true motion.

</details>


#### Queue frozen 10I masked affine and hypothetical essential motion

Revision [2dc5bff5](https://github.com/HiHammy/DriveScene_V2/commit/2dc5bff5328234bd5963a3534295d80a68d722b5) · recorded 2026-12-18 03:25:03 -0600.

**Implementation / configuration touched:** [phase10_I_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/2dc5bff5328234bd5963a3534295d80a68d722b5/src/v2/phase10_I_motion.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 44–44](../../V2/phase10_project_log.md#L44-L44); complete text matched).

10I motion feasibility frozen and queued: all 10290 original DS-Track-A masked affine GMC steps across nested 2/4/8 Hz; 2520 independently prespecified matched steps with 3 hypothetical centered intrinsics, same held-out background correspondences, affine/essential and homography diagnostics, rotation/translation direction ambiguity, forward/reverse checks. Synthetic calibrated projection and frozen affine tests PASS. Actual container dt retained.

No verified calibration/reference pose or metric trajectory. See phase10_I_motion_protocol.md.


**Supporting historical record:** [phase10_I_motion_protocol.md](../../V2/phase10_I_motion_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/2dc5bff5328234bd5963a3534295d80a68d722b5/docs/V2/phase10_I_motion_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 2dc5bff5</summary>

##### 10I visual motion feasibility v1 — frozen protocol
2026-12-18 | Michael Arrant. Same 30 accessed windows; original 10F unchanged.
##### Fixed comparisons
Run exact frozen DS-Track-A affine GMC primitives (AST-extracted mask/motion from run_phase4_iteration3_final_holdout.py, seed 42, same 600-point detector/mask/gate) on ALL 10,290 nested adjacent steps at nominal 2/4/8 Hz using original YOLO-cache raw conf>=0.1 boxes, half-resolution grayscale with original resize implementation.

Preserve full-resolution forward transform and original acceptance reason; failed gates emit identity as pipeline fallback, not measured zero motion. Record actual 10G container dt. This full ledger is eligible for later cadence experiments without rerunning GPU models.
For independent alternative geometry comparison, fix 12 matched original 2Hz intervals per clip (endpoint original indices 4,8,...48; same endpoint policy as 10F), nested 1/2/4 substeps, 2520 step keys total across cadences. Use ONLY sparse 10H correspondences outside both expanded predicted actor boxes (conf>=.35) and predeclared even-cell fit/odd-cell held-out partition.

Compare a partial-affine RANSAC fitted on these same points (2px threshold half resolution) with essential matrix under three explicit hypothetical intrinsic models (horizontal FOV 60/90/120deg, centered principal point, square pixels, no distortion). Require >=20 fit and >=15 held-out correspondences.

Essential: cv2.findEssentialMat RANSAC 1 half-res pixel, prob .999, maxIters 1000, seed 42 per solve; choose first max cheirality-count candidate in output order; recoverPose with RANSAC mask; record inlier ratio, recovered cheirality support, median rotation-compensated angular difference of cheirality-confirmed rays, held-out Sampson residual in half-res pixel units.

Report independent reverse fit and rotation closure, direction consistency angle compared to -R^T t. Focal sweep direction/rotation spreads on common recovered pairs. Unit translation directions (unknown scale), not actual vehicle pose.
Also fit homography on same fit points (2px threshold), flag diagnostic planar/homography dominance when >=80% inliers; conservative essential diagnostic gate requires >=15 cheirality-confirmed points, RANSAC ratio>=.5, >=.5 cheirality fraction of RANSAC inliers, median rotation-compensated angle >=.5deg, homography not dominant. This gate is a frozen heuristic, not measured motion correctness.

Forward/reverse metrics reported separately; no selecting FOV or algorithm after looking at performance. Matched-affine held-out endpoint residual and essential held-out epipolar residual measure different observables, not directly comparable as pose accuracy. Do not interpret fitting, gate success, or reverse consistency as truth.
##### Outputs and limits
Full frozen affine steps CSV, matched alternative steps CSV (one row/step/hypothesis), chain acceptance of original GMC at identical endpoints, per-clip checkpoint and cohort/cadence summaries; exact matched point records and transforms linked to 10H NPZ. Prespecified first matched original interval per clip case plate using raw background correspondence vectors in earlier frame.

Retain rejected results, no assertion of static background or verified calibrated geometry. Primary and supplement separate; no integration into absolute paths, no metric scale/ground truth, no Phase9 accuracy equivalence. No training. Frame decode and timestamp hashes checked. 30 clips / 10290 full affine / 7560 hypothesis rows required for technical PASS; scientific conclusion remains reference unavailable.

</details>


#### Fix OpenCV contiguous point layout without changing 10I design

Revision [3f587b6b](https://github.com/HiHammy/DriveScene_V2/commit/3f587b6b9abbb2127f9327fe6b154b358308dceb) · recorded 2026-12-18 03:25:50 -0600.

**Implementation / configuration touched:** [phase10_I_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/3f587b6b9abbb2127f9327fe6b154b358308dceb/src/v2/phase10_I_motion.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 46–46](../../V2/phase10_project_log.md#L46-L46); complete text matched).

10I initial job exhausted three attempts on OpenCV estimateAffinePartial2D assertion at first matched step: non-contiguous two-column NPZ slices were not accepted by OpenCV checkVector. No completed clip or scientific result. Infrastructure-only fix: materialize same coordinates as C-contiguous float32 arrays (the NPZ points are already float32). Added synthetic strided-table regression test, PASS.

Original failed job protocol/logs preserved and distinct 10I_motion_v1_iofix job frozen; no changes to scientific thresholds, endpoints, correspondences, masks, models or metrics.


#### Close 10I motion feasibility with verified focal sensitivity

Revision [ec3e5622](https://github.com/HiHammy/DriveScene_V2/commit/ec3e56223822eeae27ff1c54c6368cc02231dad9) · recorded 2026-12-18 03:30:58 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 48–48](../../V2/phase10_project_log.md#L48-L48); complete text matched).

10I motion technical PASS after infrastructure correction: 10290 frozen affine steps, 7560 essential-hypothesis rows, 1080 matched chains, 30 plates verified. Primary matched chains 175/288 -> 200/288 -> 210/288 and supplement 20/72 -> 33/72 -> 44/72 (2/4/8 Hz); acceptance not pose or tracking accuracy.

Hypothetical focal choice produced extreme direction instability in tails (primary p95 max spread 175.46/121.38/153.61 deg); no calibrated VO, scale or promotion. Exact original affine transforms available for 10J, which is the next incomplete stage. See phase10_I_motion_disposition.md.


**Supporting historical record:** [phase10_I_motion_disposition.md](../../V2/phase10_I_motion_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/ec3e56223822eeae27ff1c54c6368cc02231dad9/docs/V2/phase10_I_motion_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at ec3e5622</summary>

##### 10I motion feasibility@— disposition (2026-12-18)
Technical PASS under infrastructure-only revision 10I_motion_v1_iofix, original failed attempt records preserved. 30 clips / 10,290 frozen affine steps / 7,560 essential hypothesis rows (2,520 matched steps x 3 hypothetical focal models) / 1,080 matched chains. All 30 checkpoint hashes, exact per-rate counts, unique geometry keys, positive container dt and 30 fixed case PNGs independently verified. Original 10F unaffected.

| Cohort | Nominal Hz | Full frozen affine accepted / attempted | Matched chains accepted | Essential diagnostic gate at hypothetical 90deg |
|---|---:|---:|---:|---:|
| Primary | 2 | 704/1176 | 175/288 | 114/288 |
| Primary | 4 | 1687/2352 | 200/288 | 213/576 |
| Primary | 8 | 3819/4704 | 210/288 | 334/1152 |
| Supplement | 2 | 79/294 | 20/72 | 45/72 |
| Supplement | 4 | 327/588 | 33/72 | 103/144 |
| Supplement | 8 | 897/1176 | 44/72 | 175/288 |

The exact frozen GMC gates and masked detection boxes (raw conf 0.1) accepted more often at higher cadence, including matched chain endpoints. This is not proof of correct motion, actual pose or tracking accuracy. 10F all-pixel chain variant differs in mask policy and is not numerically interchangeable. The essential alternative used H's sparse background proxy (conf .35 box exclusion), disjoint fit/test points, and three hypothetical FOVs.

Diagnostic gates differ between models and are not a ranking of pose accuracy. Example: primary 8Hz 546/1152 homography-dominant match steps, essential gate 29Y334/1152 across hypothetical focal models; supplement 8Hz 24/288 homography-dominant, gates 15S175/288. Such support is conditional on presumed K, visibility and geometry.

Focal-sweep translation-direction sensitivity: primary p95 max direction spread 175.46/121.38/153.61 degrees (166/349/711 common recovered matched steps at 2/4/8 Hz); supplement 101.44/78.46/48.14 degrees (51/128/279). Median spreads notably smaller (primary 8.45/7.61/7.91deg). This is a material warning against selecting a focal hypothesis by convenience. No independent camera geometry, metric scale or trajectory reference.

Reverse fit uses the same correspondences and is not independent truth; near-zero median reverse closure does not establish accuracy. Median held-out affine endpoint and essential Sampson residuals quantify different observables and must not be compared as pose errors.

Retain full step transforms for 10J with identity fallback explicitly invalid when GMC rejects; do not replace frozen tracker motion with essential pose, no promotion. 10I scientific disposition HYPOTHETICAL_RELATIVE_MOTION_NO_REFERENCE_POSE_OR_SCALE. Raw CSV, case PNG, summary plot, input/cache hash bindings, original failed logs and infrastructure-revision receipt are private under Phase10_Expanded_Evidence.

Next: 10J causal matched-cadence association, actual time deltas, normalized identity continuity proxies, independent human truth pending.

</details>


#### Document causal 10J factorized cadence implementation handoff

Revision [cc45b7c0](https://github.com/HiHammy/DriveScene_V2/commit/cc45b7c01447c63693c931f73d82b74620535b58) · recorded 2026-12-18 03:32:25 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 50–50](../../V2/phase10_project_log.md#L50-L50); complete text matched).

10J implementation handoff drafted in phase10_J_tracking_design_handoff.md after 10I closure: 18 factorial association/detection/GMC combinations, strict motion substep chains at shared detection endpoints, true container dt, common 2Hz endpoint comparisons, geometric-link proxy and explicit identity ground-truth limitations. Implementation, tests and freeze/queue still pending. 10J is first incomplete stage.


**Supporting historical record:** [phase10_J_tracking_design_handoff.md](../../V2/phase10_J_tracking_design_handoff.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/cc45b7c01447c63693c931f73d82b74620535b58/docs/V2/phase10_J_tracking_design_handoff.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at cc45b7c0</summary>

##### 10J causal tracking/cadence design handoff — 2026-12-18
Proposed for implementation and synthetic testing at the next continuation; do not treat as completed/queued experiment. Scientific definitions must be frozen with code and exact inputs before running.

- Reuse exact 30 windows and 197 nested frames, same frozen 10J perception cache and same detector confidences/classes/appearance vectors; 10I all 10,290 frozen affine steps and 10G measured container dt. Primary/supplement separate. No retraining, no threshold adjustment, no verified GT identity. Reset tracker for each clip/variant. Existing Iteration2Tracker('classical') and ('appearance'), original high=.4 low=.1 gates and age in seconds; original two-update confirmation remains fixed, therefore wall-clock confirmation changes with detector cadence and must be disclosed. Existing raw 2Hz classical comparator and appearance+same-cadence GMC match baseline logic but new measured dt and cached detector invocation are a separately named run, not retroactive Phase10A-F changes.
- Full Cartesian factorization within each detection cadence: nominal D=2Hz with motion off/2/4/8; D=4Hz off/4/8; D=8Hz off/8. Both association variants in each configuration = 18 combinations per clip. Detection endpoints frame indices stride=4/2/1. For motion rate >= detection rate, retrieve all nested frozen valid 10I affine step transforms and residuals inside the interval; apply original warp per substep sequentially BEFORE tracker.step at the next detection time only if all substeps valid. Otherwise skip the complete warp chain (explicit invalid fallback), no intermediate detector or tracker update. This strict chain rule is a conservative defined extension; same-cadence exactly follows original valid/invalid warp rule. No hypothetical essential pose used. Disentangle detection update rate (changes confirmation and opportunity count) from motion estimation rate; at fixed detector rate compare identical cached detections and association parameters. Preserve elapsed dt and compute time separately for CPU tracking vs existing GPU cache.
- Compare each variant both over all emitted updates and at the common original 50-frame/2Hz endpoint set (identical reference detector observations). Normalize emitted count by available detections, high-confidence coverage, unique emitted local track IDs per elapsed minute, per-ID observed support spans/gaps, and same-variant assigned ID persistence for predeclared same-class Hungarian maximum-cardinality IoU>=.30 links between adjacent common endpoints of high-confidence detections. For geometric-link proxy: retain exact denominator and both/one/neither endpoint emitted, same ID among both emitted, and different ID among both emitted. This is a spatial overlap candidate association, not proof of physical identity, ID switches, fragmentation ground truth, MOTA, or IDF1. Do not compare arbitrary numeric track IDs across variants. Retain empty samples and missed emissions. Measure actual independent labels only later under 10M.
- Preserve raw detections-linked emitted sequence CSV, tracker states/covariance (compact NPZ or serialized), per-frame counts, per-clip summary and paired comparisons, matched endpoint link ledger, motion chain provenance/fallback reasons and timings. Generate private fixed-case raw/overlay comparisons with visible variant/cadence labels; no visual identity claim. Select clips deterministically before output inspection based only on cohort/clip ID (e.g., first, midpoint and last per cohort); retain all underlying prediction rows. Test on synthetic clips and verify exact common endpoint matching, no duplicate per-frame track/detection IDs, time ordering >0, compatible source/receipt hashes and consistent counts. Freeze implementation/parameters/protocol and queue only when idle, use bounded retries, atomic checkpoints, watchdog.

</details>


#### Queue frozen 10J factorized causal tracking ablation

Revision [3a35ea80](https://github.com/HiHammy/DriveScene_V2/commit/3a35ea8082de7111afc7e28a309756b601b35e40) · recorded 2026-12-18 03:35:49 -0600.

**Implementation / configuration touched:** [phase10_J_tracking.py](https://github.com/HiHammy/DriveScene_V2/blob/3a35ea8082de7111afc7e28a309756b601b35e40/src/v2/phase10_J_tracking.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 52–52](../../V2/phase10_project_log.md#L52-L52); complete text matched).

10J tracking factorization v1 frozen and queued: 30 clips x 18 causal association/detection/GMC combinations with actual container timestamps, all and common 2Hz endpoint coverage, local-ID support and class-compatible overlap-link proxy, exact frozen tracker and affine warps; no verified identity reference. Synthetic all-18 paths, chain rejection, and exact endpoints PASS.

Six fixed-case comparison videos and per-clip state/sequence evidence private. See phase10_J_tracking_protocol.md.


**Supporting historical record:** [phase10_J_tracking_protocol.md](../../V2/phase10_J_tracking_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/3a35ea8082de7111afc7e28a309756b601b35e40/docs/V2/phase10_J_tracking_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 3a35ea80</summary>

##### 10J factorized causal tracking v1 — frozen protocol
2026-12-18 | Michael Arrant. Implements phase10_J_tracking_design_handoff.md without changing Phase10A-F.

All 24 primary and six supplement clips, exact cached detections (YOLO operating point unchanged), appearance vectors, 197 timestamped source indices (50 original endpoints), frozen 10I affine steps. No GPU inference or training. Reset Iteration2Tracker per clip and variant, classical vs appearance, original gates and two-update confirmation, max age 2 seconds.

Nominal detection D2/D4/D8 stride 4/2/1, motion off or frequency >=D: D2 M0/2/4/8; D4 M0/4/8; D8 M0/8, two associations, 18 variants. For finer motion, before next detection update apply original warp sequentially to existing tracks ONLY if every frozen affine substep valid, otherwise skip whole chain; do not add prediction or detector updates at intermediate motion steps. Same-rate behavior matches original valid warp rule.

Always tracker.step with measured elapsed media time (not synchronized vehicle time). No hypothetical essential pose. Changes with detection cadence include confirmation wall-time and observation opportunities; isolate GMC cadence within same D. All 18 combinations must execute on every clip and retain every update and emitted confirmed detection-linked row.

Time CPU tracker+warp process wall latency only, excludes previous model cache and video rendering; no real-time claim. Single CPU job, BLAS one thread.

##### Metrics (proxies, not identity truth)
All-update and common 50 endpoint scopes separately: detection and high-confidence count, emitted and high-confidence emitted count, emitted/detection fraction, high-confidence coverage, distinct local emitted IDs/minute, per-ID first/last timestamp span and gap between observed source indices (time, missing scheduled observations); matched endpoint links only at adjacent original 2Hz endpoints of same-class high-confidence raw detections IoU>=.30, frozen maximum-cardinality then maximum-IoU Hungarian assignment with no tracker input.

For each link and variant, both/one/neither emitted, both same/different assigned ID; report same-ID among both and both coverage among all links together. Empty denominators NA. Overlap matches are not physical identity, same ID can be incorrect, different ID not verified ID switch, no ground-truth metrics or unique actor counts. All rates and gaps reflect available detector samples, not independent observations.

Equal-clip medians and eligible clip counts by cohort/variant/scope; paired clip deltas for appearance vs classical at same D/M, motion settings vs off at same D/association, finer M vs same-rate M at same D/association, and D4/D8 vs D2 at same association and M when feasible, common endpoints only. Save paired deltas and availability; descriptive dependent samples, not significance or promotion. Keep no negative result hidden.

Private fixed-case video: first, middle (floor n/2), last per cohort; exact original 50 source frames in 2x2 comparison panels D2 classical off, D2 appearance M2, D2 appearance M8, D8 appearance M8. Local track number is variant-specific; colors are not identities across variants. Nominal 2Hz playback, actual PTS in ledger.

All variants retain raw and filtered box CSV; numeric state/covariance NPZ with stable variant code index; update/chain CSV incl substep IDs, rejection reasons, time; proxy links and per-ID support CSV. Verify every clip checkpoint/file hash, 18 variants, exact schedule cardinality, no duplicate IDs/detections per variant/frame, monotonic times and consistent denominators; selected videos 50 frames; aggregate figures.

Source/cache/inputs/scripts hash locked before execution. No independent human identity reference; scientific disposition proxy-only regardless of gate fractions.

</details>


#### Close 10J audited causal cadence and identity proxy ablation

Revision [dfa21582](https://github.com/HiHammy/DriveScene_V2/commit/dfa21582bbd2cd34afa15c4988dc1f1d134ac635) · recorded 2026-12-18 03:47:16 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 54–54](../../V2/phase10_project_log.md#L54-L54); complete text matched).

10J factorized tracking technical PASS first attempt: 53460 updates, 222597 emitted detection rows, 342794 state rows, 75024 variant link rows (same 4168 raw candidate links repeated across 18 variants), six fixed videos; all SHA hashes, schedules, state/link/video counts independently audited.

At fixed appearance M8, D2->8 paired median common high-conf coverage +6.31pp primary / +17.37pp supplement; finer GMC alone D2/M2->M8 paired median coverage and same-ID/all proxy deltas zero both cohorts. No verified identity truth; no IDF1/MOTA/switches. See phase10_J_tracking_disposition.md. Next 10K.


**Supporting historical record:** [phase10_J_tracking_disposition.md](../../V2/phase10_J_tracking_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/dfa21582bbd2cd34afa15c4988dc1f1d134ac635/docs/V2/phase10_J_tracking_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at dfa21582</summary>

##### 10J causal tracking/cadence ablation — disposition (2026-12-18)
Technical PASS on first attempt. 30 clips * 18 combinations, 53,460 updates, 222,597 emitted detection-linked rows, 342,794 state/covariance rows, 75,024 variant-specific overlap-link rows, six 50-frame fixed comparison videos. All 30 checkpoint hashes, 18 variant schedules, exact 50 common endpoints, positive timestamp increments, distinct per-frame track/detection IDs, state shape/count/finite values, readable figure/video frame counts verified.

Original 10A-F preserved; exact original tracker logic with measured container time and frozen cache separately named.

Common original 2Hz endpoints; equal-clip medians (eligible clips differ because empty detector/link denominators are NA).
| Cohort | Association / D / M Hz | High-conf emitted coverage | Both proxy endpoints emitted | Same assigned ID among both | Same assigned ID among all proxy links |
|---|---|---:|---:|---:|---:|
| Primary | Classical / 2 / off | .849 | .938 | .997 | .924 |
| Primary | Appearance / 2 / 2 | .885 | .950 | .980 | .920 |
| Primary | Appearance / 2 / 8 | .885 | .945 | .973 | .905 |
| Primary | Appearance / 4 / 4 | .922 | .972 | .977 | .940 |
| Primary | Appearance / 8 / 8 | .952 | .990 | .964 | .951 |
| Supplement | Classical / 2 / off | .640 | .955 | 1.000 | .939 |
| Supplement | Appearance / 2 / 2 | .724 | 1.000 | 1.000 | .985 |
| Supplement | Appearance / 2 / 8 | .720 | 1.000 | 1.000 | .985 |
| Supplement | Appearance / 4 / 4 | .824 | 1.000 | .985 | .985 |
| Supplement | Appearance / 8 / 8 | .933 | .985 | 1.000 | .985 |

Exact overlap candidates: 3,814 primary and 354 supplement links per variant; linked detections are geometric, high-conf same class, IoU>=.30, not physical identity. Across all rate variants the common endpoint links are identical; 18 repeats are not independent links.

Appearance vs classical with D2 motion off improves primary paired high-conf coverage median +3.14 percentage points (22 eligible clips) and supplement +6.33pp (6), but paired same-assigned-ID/all median delta 0 in both. At fixed D2 appearance, increasing GMC 2->8 yields paired median delta zero for high-conf coverage and same/all on both cohorts. No claim finer GMC improves tracking.

At fixed M8 appearance, D2->8 improves paired coverage +6.31pp primary (22 clips) and +17.37pp supplement (6); same/all paired median +1.85pp primary (22), zero supplement (5). More detection updates change time to two-update confirmation, opportunity counts and track dynamics. E.g., primary local emitted ID count/minute median 40.38 at appearance D2/M2 vs 50.65 at D8/M8, not unique actors or confirmed fragmentation.

Higher endpoint coverage can coexist with worse conditional persistence; no automatic promotion.

Scientific disposition DETECTION_LINK_AND_LOCAL_ID_CONTINUITY_PROXIES_NO_HUMAN_IDENTITY_TRUTH. No independent identities, IDF1, MOTA, switches, physical trajectory or safety claims. Preserve exact per-variant raw/filtered boxes, states, all-update/common counts, CPU times, motion provenance, link ledgers, support and paired deltas; figure and private fixed overlays in 10J_tracking_v1.

Next 10K causal image-space forecasts against future detector-agreement link proxy only; no verified human target trajectory.

</details>


#### Queue 10K causal image space forecast agreement diagnostic

Revision [2237b79c](https://github.com/HiHammy/DriveScene_V2/commit/2237b79c85e225b4a6dfeeb352c42f27b7dc9b92) · recorded 2026-12-18 03:50:02 -0600.

**Implementation / configuration touched:** [phase10_K_causal_forecast.py](https://github.com/HiHammy/DriveScene_V2/blob/2237b79c85e225b4a6dfeeb352c42f27b7dc9b92/src/v2/phase10_K_causal_forecast.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 56–56](../../V2/phase10_project_log.md#L56-L56); complete text matched).

10K causal image-space forecasts frozen/queued: all 18 tracker variants, 0.5/1/2s nominal horizons at true recorded media dt, CP/CV/KF causal past-only history, same raw overlap-chain target independent of tested tracker ID, explicit missing chain/history, selection bias and empty clips; raw forecast paths and absolute/displacement/ADE/box agreement proxies. Synthetic forecast/chain tests PASS. No metric/world forecast accuracy.

See phase10_K_causal_forecast_protocol.md.


**Supporting historical record:** [phase10_K_causal_forecast_protocol.md](../../V2/phase10_K_causal_forecast_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/2237b79c85e225b4a6dfeeb352c42f27b7dc9b92/docs/V2/phase10_K_causal_forecast_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 2237b79c</summary>

##### 10K image-space causal forecast diagnostic v1@— frozen protocol
2026-12-18 | Michael Arrant. No independent verified future identity/box labels currently available. Use all 18 frozen 10J variants, 30 clips, exact common original 2Hz endpoints, no model training. No metric distance, pose, TTC or safety claim. Earlier metric/world-coordinate forecasting models inapplicable without calibration/scale.

##### Anchors and reference proxy
Anchor every high-confidence (>=.4) cached detector observation at common endpoints with sufficient remaining schedule for nominal horizons .5,1,2s (1,2,4 original endpoint hops). Use actual 10G container elapsed dt for analytical extrapolation to each target sample; target time known from the recorded clock for offline evaluation, not future image/GMC.

Future detector agreement target chain is independent of tested tracker IDs: exact J same-class overlap link ledger (Hungarian IoU>=.30, high-confidence at both), use only its identical raw links from first variant. Chain must survive EVERY intervening common endpoint; retain missing-chain anchors in denominator, never impute.

This is not true identity, not human labels, and preferentially keeps overlapping, visible, high-confidence detections and short motions. Keep cohorts separate.
For each variant/anchor, require emitted confirmed tracker row attached to the anchor detector, and >=2 observations INCLUDING anchor of same local assigned track ID in trailing 2s (strictly causal; any detector cadence). Use all available past emitted observations in window. Report anchor available, emitted, history eligible and future chain survival separately, then joint eligibility.

No selection on predicted error, no using future tracker ID to form target. All methods on same variant/anchor share eligibility; store unscored forecasts when eligible but chain fails.

##### Baselines
State z=(raw centroid x,y, log width, log height). Constant position/box: raw anchor z. Constant velocity: slope per component from anchored least squares over past observations, v=sum(dt*(z-z_anchor))/sum(dt^2), prediction z_anchor+v*t. KF: frozen filtered x[0:4] and v[4:8] from J at anchor, z=x+v*t, no future updates or GMC.

Use same frozen image_box log-size clipping [0,10] on all projected box sizes; no clipping of centroids, flag log-size clipping. This is image motion including ego motion, not world trajectory. Exact time, track ID and state hash provenance retained.
Per survived horizon: final absolute centroid error pixels; final displacement error between predicted movement from method's own anchor origin and linked detector movement from raw anchor (KF origin filtered, others raw); ADE average centroid error over all future chain hops, final predicted/candidate box IoU, target movement magnitude px. Distinguish KF absolute error vs displacement error.

All are future DETECTOR agreement residuals, not true forecast accuracy. Preserve per-anchor/horizon eligibility, past count/time span, target-chain detector IDs, predictions and target boxes at every future hop (NPZ aligned to CSV with explicit NaN missing slots), metrics; include all failed/empty anchors.

Common paired anchors across methods; compare CP/CV/KF by per-clip median on joint eligible anchors, then equal-clip medians with eligibility counts; within-clip paired KF minus CP/CV and CV minus CP. Cohort summaries report anchor, chain, history, joint counts; actual horizon range and target movement.

For cross-variant controlled comparisons use shared eligible anchors only for same-association D2/M2 vs D2/M8 and D2/M8 vs D8/M8 (both classical and appearance), and classical vs appearance same D/M, with paired median absolute endpoint residual differences separately by method. No ranking or promotion from proxies.

##### Evidence
Deterministic first eligible 2s anchor with surviving chain for appearance D8/M8 per fixed clip (first, floor midpoint, last separately per cohort); if none report unavailable, no substitute clip. Draw forecast centers and target candidate centroid in target frame; label detector candidate not truth. Preserve source hash, all raw arrays, CSV, condition/attrition, summary figure.

Verify exact count/keys, target link independence from tested tracker, causal-only histories, finite scored arrays, source/cache receipts and visualization. Synthetic test exact constant velocity, pure translation KF extrapolation and broken chain. Technical PASS requires all 30 checkpoints with explicit attrition, no accuracy claim.

</details>


#### Close 10K audited causal detector agreement forecasting

Revision [d8e00668](https://github.com/HiHammy/DriveScene_V2/commit/d8e00668e4534d77cca901fa799c18fa5e2d15f5) · recorded 2026-12-18 03:55:12 -0600.

**Implementation / configuration touched:** [phase10_K_audit_summary.py](https://github.com/HiHammy/DriveScene_V2/blob/d8e00668e4534d77cca901fa799c18fa5e2d15f5/src/v2/phase10_K_audit_summary.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 58–58](../../V2/phase10_project_log.md#L58-L58); complete text matched).

10K causal forecasting technical PASS first attempt: 17050 base anchor-horizon keys, 306900 variant rows, 179892 joint eligible; two no-high-confidence primary clips preserved, five/6 deterministic case plates. All checkpoints, NaN masks, paths and recomputed centroid residual audited.

Primary appearance D8/M8 2s absolute detector agreement CP/CV/KF 20.49/21.68/41.32 px, supplement 17.19/25.54/48.06 px; high-confidence overlap chain survival declines at longer horizon; no true trajectory/identity reference. Separate reproducible timing/movement audit summary restores omitted cohort fields without modifying original results. See phase10_K_causal_forecast_disposition.md; next 10L.


**Supporting historical record:** [phase10_K_causal_forecast_disposition.md](../../V2/phase10_K_causal_forecast_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/d8e00668e4534d77cca901fa799c18fa5e2d15f5/docs/V2/phase10_K_causal_forecast_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at d8e00668</summary>

##### 10K causal image-space forecast@— disposition (2026-12-18)
Technical PASS on first attempt. 17,050 base anchor-horizon keys x 18 variants=306,900 rows; 253,470 past-history eligible; 193,212 repeat variant chain-survived rows (10,734 base keys, not independent); 179,892 joint eligible. Two primary clips P10_004/005 had zero high-confidence common anchors, preserved as empty-schema evidence. Six fixed case selections, five available plates (one unavailable; no replacement).

All checkpoint hashes, exact row keys, masks/NaN slots, positive time deltas, forecast array shapes and independent recomputation of final centroid residual within float32 storage tolerance verified.

Timing and target movement aggregate, omitted from originally generated cohort CSV because suffix selection only included _median fields, reproducibly derived in audit_timing_movement_summary.csv (source/derived hashes, separate script, original results unchanged).

Absolute endpoint detector agreement (pixels; medians of per-clip medians for identical matched CP/CV/KF within each row):
| Cohort | Variant | Nominal horizon | CP | CV | KF | Joint anchors / all | Eligible clips |
|---|---|---:|---:|---:|---:|---:|---:|
| Primary | Classical D2 M0 | .5s | 7.52 | 6.50 | 7.09 | 3348/5224 | 21 |
| Primary | Classical D2 M0 | 2s | 19.26 | 20.85 | 24.28 | 2505/4903 | 21 |
| Primary | Appearance D2 M2 | 2s | 19.26 | 21.36 | 24.51 | 2542/4903 | 21 |
| Primary | Appearance D8 M8 | .5s | 7.90 | 6.90 | 12.31 | 3659/5224 | 21 |
| Primary | Appearance D8 M8 | 2s | 20.49 | 21.68 | 41.32 | 2631/4903 | 21 |
| Supplement | Classical D2 M0 | .5s | 8.42 | 7.97 | 8.08 | 302/618 | 5 |
| Supplement | Classical D2 M0 | 2s | 17.19 | 26.24 | 27.91 | 229/584 | 3 |
| Supplement | Appearance D8 M8 | .5s | 8.42 | 8.25 | 10.24 | 331/618 | 5 |
| Supplement | Appearance D8 M8 | 2s | 17.19 | 25.54 | 48.06 | 240/584 | 3 |

At 2s appearance D8/M8, paired within-anchor equal-clip median KF-minus-CP +11.51 px primary and +22.16 px supplement; CV-minus-CP +.87 / +1.95 px. This is a negative detector-agreement result, not verified forecast error. At .5s CV-minus-CP paired median -.27 px primary / +.15 px supplement. KF displacement residual at 2s D8/M8 41.22/49.30 px, distinct from absolute center residual 41.32/48.06.

Finer M at D2 (appearance M2->M8) paired common-anchor 2s KF median delta +.05px primary (2531 anchors/21 clips), +16.05px supplement (230/3), CV median zero on both; D2->8 fixed M8 KF +.64/+0.02px; do not interpret differing eligible subsets or medians as causal accuracy. No promotion.

Selection is substantial: primary chain survival 3814/5224 (.5s) ->2712/4903 (2s); supplement 354/618 ->250/584. Target chain is same-class overlap proxy, detector-confidence and visibility-conditioned, not independent identities or ground truth. Candidate high overlap favors small/slow image motion; CP can appear strong because of this. No inference of physical trajectory, speed, scale, TTC or safety.

Actual recorded container dt used for analytical offline prediction of known requested sample time, not exposure/ego clock. All raw forecast paths, timing/horizon, attrition, matched comparison deltas and cases remain local in 10K_causal_forecast_v1. Next 10L.

</details>


#### Queue frozen 10L condition and paired detector sensitivity study

Revision [25aac54b](https://github.com/HiHammy/DriveScene_V2/commit/25aac54bf0f7d8edcbed45ba838ea4276609c4cf) · recorded 2026-12-18 03:58:09 -0600.

**Implementation / configuration touched:** [phase10_L_robustness.py](https://github.com/HiHammy/DriveScene_V2/blob/25aac54bf0f7d8edcbed45ba838ea4276609c4cf/src/v2/phase10_L_robustness.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 60–60](../../V2/phase10_project_log.md#L60-L60); complete text matched).

10L condition robustness v1 frozen and queued: observational AI-thumbnail condition strata and numeric image proxies, plus exactly 1500 original endpoints * clean/rerun dim/blur = 4500 detector calls with unchanged weights and thresholds, paired clean-agreement counting and cache replay audit; source hashes, raw outputs, 18 fixed plates. No human labels, no physical weather/night simulation, no trained-on-holdout.

Synthetic corruption/link threshold tests PASS. See phase10_L_robustness_protocol.md.


**Supporting historical record:** [phase10_L_robustness_protocol.md](../../V2/phase10_L_robustness_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/25aac54bf0f7d8edcbed45ba838ea4276609c4cf/docs/V2/phase10_L_robustness_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 25aac54b</summary>

##### 10L condition robustness v1@— frozen protocol
2026-12-18 | Michael Arrant. All 30 prior windows, original 50 common endpoints each (1,500 frames), primary/supplement distinct, no independent ground truth. Two complementary descriptive studies:
1. Observational condition strata from frozen raw-only privacy-reduced five-thumbnail AI label files (NOT human truth). Keep exact illumination/daylight/night/artificial_indoor, context roadway/nonroad/parking/access, glare and occlusion *mentioned* vs *not mentioned* in visual_challenge/traffic_visibility respectively; absence of mention does not mean absent. No independent drives/conditions claim. Record actual raw mean gray and fractions >=245/<=30 as image-level proxies. Summarize by cohort+each stratum with equal-clip medians and eligible counts: original 2Hz detector mean detections/high conf, H 2/8Hz valid fit rate and background/actor aligned residual, I 2/8Hz affine acceptance, J selected common endpoint high coverage/same-all proxy for classical D2/M0, appearance D2/M2 and appearance D8/M8, K same variants 2s joint-eligibility plus CP/CV/KF residual. Retain empty/low-support strata; no causal condition claims.
2. Paired deterministic detector perturbation on every common original source frame, unchanged existing YOLOv8m weights/config (same 0.1 conf, 0.7 IoU NMS, fixed classes, 640 size, full precision, no augmentation). Re-run clean frame then two independent fixed perturbations: BGR uint8 floor halved intensities (synthetic dimming), 9x9 Gaussian sigmaX=sigmaY=2, reflect101 border (synthetic blur). These are controlled pixel perturbations, not actual nighttime/motion-blur simulation or accuracy. No retraining or threshold selection. One serial GPU job, exact source indices and hashes. Clean rerun vs prior frozen detector cache with same-class IoU>=.99 maximum-cardinality assignment, confidence/box delta audit (not assume bit identity); clean rerun as independent matched baseline for corruption. For dim/blur, same-class Hungarian max-cardinality then maximum-IoU matching threshold .50 over all raw detections >=.1. Preserve raw boxes, matched/unmatched rows and confidence deltas; count clean-high >=.4 matched any / matched high separately, perturb-only candidate count and high confidence crossing. No recall/precision or accuracy without human GT; retention of clean prediction is agreement proxy including potentially wrong clean predictions. Empty denominators NA. Summarize equal-clip ratios plus raw counts, clip-cohort condition strata and paired comparison across perturbations. Report attrition and confidence declines. No tuning or selecting a condition after outputs.
3. Private fixed first/midpoint/last per cohort; original sample indices 0,96,196; annotated panels raw clean/dim/blur same frame. Local images/CSV only, no upload. Save exact model/protocol/init metadata, raw frame SHA from decoder, per-frame luminance and inference CPU wall duration (includes GPU sync via CPU extraction), clean-v-cache and perturbed link ledger, per-clip SHA checkpoints, condition and aggregate graphs. Verify all 1500 endpoints, 4500 inference calls, 30 checkpoints, 18 readable fixed plates, counts and raw source hashes. No cross-domain or true robustness claim. No downstream tracker/forecast under corruption; observational summaries do not assert corruption impact on downstream accuracy.

</details>


#### Queue separate all clip pixel alignment audit after clean replay disparity

Revision [21cd117e](https://github.com/HiHammy/DriveScene_V2/commit/21cd117e194af80ac7f17e79e1846cb724589f4b) · recorded 2026-12-18 04:02:32 -0600.

**Implementation / configuration touched:** [phase10_L_decoder_alignment.py](https://github.com/HiHammy/DriveScene_V2/blob/21cd117e194af80ac7f17e79e1846cb724589f4b/src/v2/phase10_L_decoder_alignment.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 62–62](../../V2/phase10_project_log.md#L62-L62); complete text matched).

10L controlled perturbation technical PASS (1500 frames, 4500 detector calls, 31065 raw boxes, 37898 match ledger rows, 18 plates verified). Clean cache replay shows four material mismatch clips P10_007, P10_019, P10_023, P10_S002 at IoU .99, while other clips matched. Suspected seek-vs-sequential decoding index discrepancy needs actual verification; frozen separate all-30 pixel-hash decoder alignment audit queued.

Preserve original evidence; no claim of exact cache-to-raw pixel alignment before audit. No thresholds changed.


**Supporting historical record:** [phase10_L_decoder_alignment_protocol.md](../../V2/phase10_L_decoder_alignment_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/21cd117e194af80ac7f17e79e1846cb724589f4b/docs/V2/phase10_L_decoder_alignment_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 21cd117e</summary>

##### 10L decoder index alignment diagnostic@— frozen after clean replay disparity
The controlled clean detector replay found materially weaker cache agreement in P10_007, P10_019, P10_023, P10_S002; not evidence of model accuracy. Before claims combining cache and sequential decoded frames, audit source pixel alignment for ALL 30 clips, exact 197 nested source indices, same OpenCV FFmpeg backend.

Compare (A) sequential grab from index zero (G, H correspondences, I, L clean) vs (B) CAP_PROP_POS_FRAMES set to first scheduled source index then sequential grabs (original H depth and J perception caches). Hash decoded uint8 BGR bytes; report actual reported position and PTS for each decode. Require identical pixel SHA for an aligned sample; no tolerances or assumption on metadata index.

For ANY clip with mismatch, perform a second sequential full-source pass, hash each decoded image and locate exact seek-decoded byte hash among actual sequential indices, including duplicates, with offset and PTS. If no exact match, report unmatched; if multiple, ambiguous. Do not change original data, cache or metrics; mark limitations and preserve failures.

Full all-clip audit private with source SHA, input protocols and per-clip atomic checkpoint. Separate aligned-clip sensitivity may be needed; published conclusions cannot treat mismatched cache source identities as verified. No model rerun in this diagnostic.

</details>


#### Queue separately versioned exact index cache correction for four shifted clips

Revision [cac648b8](https://github.com/HiHammy/DriveScene_V2/commit/cac648b85da56196ff85b14eeeaa494adfbe3d64) · recorded 2026-12-18 04:08:03 -0600.

**Implementation / configuration touched:** [phase10_L_corrected_depth_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/cac648b85da56196ff85b14eeeaa494adfbe3d64/src/v2/phase10_L_corrected_depth_cache.py), [phase10_L_corrected_perception_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/cac648b85da56196ff85b14eeeaa494adfbe3d64/src/v2/phase10_L_corrected_perception_cache.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 64–64](../../V2/phase10_project_log.md#L64-L64); complete text matched).

10L decoder audit PASS; 788/5910 decoded pixel mismatches (200/1500 original endpoints) conclusively identified by exact byte SHA. P10_007, P10_023, P10_S002 seek cache decodes one source frame earlier, P10_019 87 earlier (PTS -2.407 to -3.636s). All 788 uniquely match another sequential source frame; other 26 clips byte-identical.

This invalidates exact frame linkage for affected cache-derived H/I/J/K rows, not a scientific model failure; original artifacts and baseline remain preserved. Separate corrected depth and perception cache jobs frozen with exact same models and explicit per-frame sequential SHA assertion, four objectively affected clips only. Source diff reviewed and py_compile PASS; deterministic decoder audit verifies input logic.

Must rerun affected H/I/J/K (new run, no original overwrite) before all-30 synthesis. Existing L perturbation uses sequential source matching, remains separate. See phase10_L_sequential_cache_correction_protocol.md.


**Supporting historical record:** [phase10_L_sequential_cache_correction_protocol.md](../../V2/phase10_L_sequential_cache_correction_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/cac648b85da56196ff85b14eeeaa494adfbe3d64/docs/V2/phase10_L_sequential_cache_correction_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at cac648b8</summary>

##### 10L source-frame alignment correction@— separately versioned infrastructure run
2026-12-18. Decoder audit verified 788/5910 seek-decoded frames differ from requested sequential frames: all 197 of P10_007 (-1 source index), P10_019 (-87), P10_023 (-1), P10_S002 (-1); every mismatched hash maps uniquely to an earlier sequential source frame. The other 26 clips match byte-for-byte on all 197 requested indices. P10_019 PTS discrepancy approximately -2.407 to -3.636 s.

This is an actual decode/index provenance flaw, not model degradation. Original 10A-F and all completed expanded artifacts/results remain preserved; do not silently substitute or reinterpret their affected rows.

Correct only the four objectively misaligned clips, selected by pixel identity audit rather than output performance, same original frozen schedules, model weights/config/precision, inference and processing definitions. Decode sequentially from index zero, assert EXACT sequential decoded BGR hash on each selected frame against 10L_decoder_alignment_v1. No seek.

Recompute relative depth maps, detector, segmentation, appearance and combined videos using the original cached inference code with only source alignment/clip subset/provenance changes. Four x 197 = 788 frames, 200 original endpoints. Original 26 unaffected caches retained and linked by hash. Source frames remain private. Freeze separate source and protocols; execute two sequential jobs on same GPU, no overlapping GPU work.

Each clip checkpoint hashes every artifact. Corrected cache is not corrected downstream evaluation; subsequent H temporal, I motion mask, J tracking, K forecast and L observational sensitivity need rerunning for these four clips under original definitions or explicit exclusion. Full corrected 30-clip summaries must be distinct from original; any model parity differences or unresolved alignment limitations reported.

</details>


#### Queue aligned downstream reanalysis preserving original H K evidence

Revision [a4a0735b](https://github.com/HiHammy/DriveScene_V2/commit/a4a0735be0d3501955686c4176da60c703831e36) · recorded 2026-12-18 04:20:22 -0600.

**Implementation / configuration touched:** [phase10_L_aligned_downstream.py](https://github.com/HiHammy/DriveScene_V2/blob/a4a0735be0d3501955686c4176da60c703831e36/src/v2/phase10_L_aligned_downstream.py).


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 66–66](../../V2/phase10_project_log.md#L66-L66); complete text matched).

Four corrected GPU cache jobs completed first attempt: 788 exact sequential-source depth maps and perception frames, 5221 corrected detection rows, four combined overlay videos. Audited every corrected raw frame SHA against decoder audit, all eight checkpoint hashes and video frame counts.

Frozen separate logical-routing downstream job reruns H/I/J/K for four affected and L cache-v-clean/observational summaries, merges with 26 byte-aligned clips under same frozen functions into separately versioned all-30 summaries. Source/route import tests PASS. No original artifacts overwritten. See phase10_L_aligned_downstream_protocol.md.


**Supporting historical record:** [phase10_L_aligned_downstream_protocol.md](../../V2/phase10_L_aligned_downstream_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/a4a0735be0d3501955686c4176da60c703831e36/docs/V2/phase10_L_aligned_downstream_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at a4a0735b</summary>

##### 10L corrected downstream analysis v1@— source-index correction only
2026-12-18. Exact 788-frame seek alignment mismatch proven in four windows by pixel hash; new corrected full sequential caches with exact same models. Preserve original expanded stage results and all original A-F. This is a separate corrective infrastructure run, not changed scientific definitions, not model tuning.

Re-execute original frozen per-clip functions for H relative temporal, I motion geometry, J causal tracking, K causal forecast on only P10_007/P10_019/P10_023/P10_S002, using corrected sequential depth/perception and same original G timebase. I must rerun because its original actor boxes and H sparse correspondence signal came from shifted source images. J must use corrected I and detections, K corrected J/link ledger.

No changes to thresholds, sample indices, clocks, associations, masks, geometry hypotheses, prediction histories, proxy definitions or condition strata. Frozen function source hashes. Use a logical read routing layer only; no original file overwrites or symlinks. Preserve atomic per-stage/clip outputs and corrected evidence. For the 26 byte-aligned clips, reuse original outputs with verified hashes and exact pixel-audit proof.

Compile all 30 corrected-cohort summaries by the original functions using the corrected four and original 26, and retain full per-clip source/marker mapping. These are revised results, not edits of original receipts. Apply existing fixed-case selection from original protocols (none of four were selected J/K cases; original fixed videos retained). H and I fixed cases rerun for these four. No new model inference in this downstream job.
L original controlled dim/blur and clean re-inference used sequential decoder and is unaffected. Re-compare corrected cache vs already retained L clean rerun on four clips with original .99 same-class IoU protocol; record mismatch counts, exact link ledger and confidence/coord deltas; preserve original L dim/blur comparison unchanged.

Recompute four observational condition summaries using corrected H/I/J/K and corrected cache count; aggregate 30 with original L definitions. Report cache-v-clean exact retention audit, residual mismatches explicitly if present. Do not use originally shifted cache-to-source alignment as scientific support. No metric calibration, true depth, pose, identity, future ground truth or accuracy/promotion.

</details>


#### Close 10L audited robustness and exact source corrected reanalysis

Revision [b452f194](https://github.com/HiHammy/DriveScene_V2/commit/b452f19424065bd4fd88a3bbc892bda82b7265b2) · recorded 2026-12-18 04:51:56 -0600.


**Saved journal entry — Expanded queue recovery and 10G feasibility freeze  -  2026-12-18** ([source lines 68–68](../../V2/phase10_project_log.md#L68-L68); complete text matched).

10L condition and source-alignment correction technical PASS. Original sequential L clean/dim/blur evidence unchanged: equal-clip high-conf retention primary 94.39% dim/80.01% blur, supplement 87.68%/63.34%, detector agreement only.

Corrected full H/I/J/K/L summaries independently audited 26 summary file hashes and 150 clip-stage marker + underlying file hashes; corrected four caches now clean replay exactly: 10111/10111 primary and 1519/1519 supplement .99 matches across all requested original endpoints. Corrected J/K key disposition unchanged; use separate 10L_aligned_downstream_v1 summaries as source-aligned evidence for integration.

Original A-F and all expanded runs remain preserved. See phase10_L_robustness_disposition.md. Next 10M.


**Supporting historical record:** [phase10_L_robustness_disposition.md](../../V2/phase10_L_robustness_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/b452f19424065bd4fd88a3bbc892bda82b7265b2/docs/V2/phase10_L_robustness_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at b452f194</summary>

##### 10L condition robustness and alignment correction — disposition (2026-12-18)
Technical PASS: 1,500 original frames, 4,500 detector inference calls, 31,065 raw detection rows, 37,898 match ledger rows, 18 fixed private visual plates (each readable). All per-clip artifact hashes, exact frame/variant keys and denominator consistency audited. Observation strata from AI raw-only five-thumbnail coarse labels: primary 19 daylight/2 night/3 artificial indoor; supplement 3 night/3 daylight, all roadway.

Glare/occlusion mention is not confirmed presence/absence. Dependence and small stratum counts matter; no independent human condition labels, no causal observational comparison.

Controlled detector response (equal-clip median high-confidence clean detection retention, same class IoU >=.5 and both conf>=.4; not recall or accuracy):
| Cohort | Synthetic dim | Synthetic blur | Paired median dim-minus-blur |
|---|---:|---:|---:|
| Primary (22 eligible of 24) | 94.39% | 80.01% | +13.70 percentage points |
| Supplement (6/6) | 87.68% | 63.34% | +25.28 percentage points |
Primary pooled 5,321 clean-high detections, dim 5,024 high retained, blur 4,188; supplement 631, dim 572, blur 429. Blur more disruptive than this fixed halving transform in these paired images. Synthetic pixel operations are not physical weather/night simulations and are not truth; unperturbed model may itself be incorrect. Original L clean re-inference and perturbation use sequential decoder, unaffected by prior cache seek alignment flaw.

No downstream corruption experiment or ground-truth robustness claim.

##### Material alignment issue found, diagnosed, corrected
Initial clean replay vs cached detector predictions at IoU .99 found four mismatches. Separate 30-clip/5,910-sample decoded pixel SHA audit verified 788 shifted samples (200 common endpoints) across four clips. Every shifted hash uniquely matched earlier sequential content: P10_007, P10_023, P10_S002 -1 frame (approx 0.0R0.04s earlier); P10_019 -87 frames (2.40W3.636s earlier). All 26 other clips matched byte-for-byte.

Backend seeking reported expected indices but yielded wrong frame content; not model degradation. Original 10AF and expanded results kept verbatim; affected original H/I/J/K rows must not be treated as aligned to requested source indices.

Separate corrected exact-sequential caches reprocessed 788 relative maps/perception frames, 5,221 detector rows, four combined overlay videos using identical original frozen models/parameters; every selected decoded pixel hash independently verified against requested source frame audit.

Subsequently re-executed frozen H/I/J/K functions on the four corrected clips, rerouted L replay/observational analysis, merged with 26 byte-aligned original clips. 26 summary file hashes, 150 clip-stage marker hashes and all referenced raw artifact hashes audited.

Corrected full 30-clip summaries under 10L_aligned_downstream_v1/{H,I,J,K,L}_summary supersede original expanded aggregate interpretation for source-aligned analysis only—no original artifact edited. This is an infrastructure correction, not tuning.

Corrected cache-v-clean parity: primary 10,111/10,111 detector rows and all 5,321 high-confidence; supplement 1,519/1,519 and all 631 high. Corrected four clips zero max matched coordinate delta. L dim/blur outcomes unchanged. Main J and K findings remain similar: fixed D2 appearance finer GMC M2->8 paired median endpoint high coverage delta zero both cohorts; fixed M8 D2->8 +6.31pp primary and +16.54pp supplement (corrected).

K appearance D8/M8 2s absolute agreement CP/CV/KF 20.49/21.68/41.32px primary (2,658 joint anchors/4,913), 17.19/25.54/48.06px supplement (240/585). H corrected 8Hz equal-clip background aligned normalized residual .00604 primary/.00692 supplement, no metric depth truth. No verification of identities, metric pose, depth, forecast or road readiness. Retain original and correction logs, code, raw hashes, audit and comparative outputs privately.

Next 10M independent benchmark preparation.

</details>


#### Freeze independent human benchmark package and rubric

Revision [571bde37](https://github.com/HiHammy/DriveScene_V2/commit/571bde374721c6a0edc52c4e5b8ce3ca065cde8b) · recorded 2026-12-18 05:02:38 -0600.

**Implementation / configuration touched:** [phase10_M_benchmark.py](https://github.com/HiHammy/DriveScene_V2/blob/571bde374721c6a0edc52c4e5b8ce3ca065cde8b/src/v2/phase10_M_benchmark.py).


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 71–71](../../V2/phase10_project_log.md#L71-L71); complete text matched).

Frozen 30 evaluation sequences, 9 exact sequential 2Hz frames each, 2 masks each, six sequences independently duplicated; existing 150 human verification and 150 manual-review records pending, no verified labels. Local blind raw annotation package only.


**Supporting historical record:** [phase10_M_annotation_rubric.md](../../V2/phase10_M_annotation_rubric.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/571bde374721c6a0edc52c4e5b8ce3ca065cde8b/docs/V2/phase10_M_annotation_rubric.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 571bde37</summary>

##### DriveScene 10M: independent human annotation - local private evaluation only
Do not open the private key, prediction caches, overlays, cohort labels, other review files or model outputs. Do not use AI/model assistance. Preserve the source images. Work on a separate local copy of the templates, not the frozen package; no upload. The primary reviewer labels all frames; a second distinct human independently labels only secondary_frames.csv, without seeing the first review.

Report reviewer identifier, real name, date and provenance/attestation separately. Attestation alone does not establish truth; owner must verify review provenance before any scoring.

##### Boxes, classes, identity
Use original pixel coordinates, top-left origin, half-open [x1,y1,x2,y2), x2 > x1 and y2 > y1, within image. Label visible extent, not hallucinated hidden extent. Eligible moving-capable road users: pedestrian, bicycle, motorcycle, car, truck, bus (including stopped); annotate each unambiguous visible instance. For ambiguous category, use unknown and ignore_reason; do not guess. Do not label reflections/advertisements as instances.

For hard/ambiguous targets mark ignore_reason and include visible extent when possible. Occlusion: none/partial/heavy/uncertain. truncated and identity_uncertain: 0 or 1. IDs are local to a single sequence; preserve across visible frames only where independently confident; assign a fresh ID and mark uncertain if identity cannot be resolved. No cross-sequence identity. If image unreviewable mark UNREVIEWABLE and state reason.

For reviewed frames mark COMPLETE, even if no eligible boxes (zero rows explicitly means empty); PENDING is not empty. Do not infer future positions through occlusions. Human future links must be same reviewer ID and verified continuity.

##### Mask subset
For mask_required frames produce lossless PNG at source resolution, single-channel uint8 indexed pixels: 0 background/other, 1 visible drivable surface, 2 visible lane marking, 255 ignore/ambiguous. Lane marking takes precedence on its pixels. Drivable means visible surface plausibly usable by road vehicles, not a safety/permission assessment. Do not extrapolate beyond occlusion or mark hidden lane/surface; ignore ambiguous boundaries and glare.

Mask outside applicable scene may be all background or ignore as appropriate, document reason. Store relative paths in masks CSV; mark frame mask_status COMPLETE or UNREVIEWABLE with reason. Nonselected frames NOT_REQUIRED. Separate reviewer masks and never overwrite one another.

##### Quality control before evaluation
Verify exact PNG hash, dimensions, frame/stage keys, submitted frame coverage, box bounds/categories, unique per-frame object ID, consistent per-sequence ID class (exceptions ignored), masks shape/classes, explicit empty/unreviewable counts and actual reviewer independence.

Compare reviewers on common completed frames: deterministic same-class one-to-one maximum-IoU matching at IoU >=0.5, unmatched counts and agreement, paired matched-IoU distribution, temporal ID continuity disagreement on jointly visible matches, and mask per-class IoU on jointly non-ignore pixels with empty union reported undefined. Report denominators, ambiguous exclusions and per-sequence variation.

Reconcile only after both unedited submissions are frozen; independent adjudicator or documented owner resolution with original reviewer outputs preserved and reconciliation log. Do not treat interrater agreement as absolute truth. Before model scoring freeze annotation file hashes, verified provenance, mapping to model taxonomy, matching policy, eligibility/ignore rules and reporting by cohort. Never train/tune on this split.

This first package has no human labels; no metric or road-readiness claims. Human reference boxes/IDs/masks do not provide metric depth, camera calibration or ego pose.

</details>


#### Close 10M verified blind benchmark preparation without human labels

Revision [da0f9043](https://github.com/HiHammy/DriveScene_V2/commit/da0f90430c8c20c96e0750568cb96680439956b4) · recorded 2026-12-18 05:05:12 -0600.


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 73–73](../../V2/phase10_project_log.md#L73-L73); complete text matched).

10M technical PASS first attempt: 30 blind sequences, 270 exact source-aligned raw PNG/box-ID frames and 60 mask frames; independent duplicate subset 6 sequences, 54 box frames and 12 masks. All package manifest hashes, pixel hashes and 30 checkpoints independently verified. 0 verified human labels; existing 150+150 pending queues, no evaluation. Separate private key and rubric with independent double review, QC and adjudication gates.

Next 10N integration.


**Supporting historical record:** [phase10_M_benchmark_disposition.md](../../V2/phase10_M_benchmark_disposition.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/da0f90430c8c20c96e0750568cb96680439956b4/docs/V2/phase10_M_benchmark_disposition.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at da0f9043</summary>

##### 10M independent human benchmark preparation - technical PASS, human truth pending
2026-12-18 | Michael Arrant | evaluation-only.
Frozen deterministic 30-sequence package: 24 primary and six supplement windows, nine contiguous original nominal 2Hz endpoints per sequence (270 total original-resolution raw PNGs), two mask-required frames each (60); six predefined sequences selected by blind-ID order within cohorts (54 box/ID frames and 12 masks for independent double review).

All 270 PNG pixel SHA-256 values match the exact sequential requested source content verified in 10L; all package entries, 30 atomic sequence checkpoint markers, dimensions, IDs, primary/secondary denominators and blank-review status independently audited. Only opaque sequence/frame IDs, relative time, dimensions and raw imagery in annotator_package; private_key contains separate clip/cohort/source hash/PTS mappings.

This is operational visual blinding, not cryptographic anonymity; annotators must not inspect private key, scripts, caches or prediction evidence. Keep private.
Existing authorized human_verification_remaining.csv (150 rows) and primary/supplement manual-review queues (120+30) all pending, with no verified independent human annotations; AI-assisted coarse reviews are not independent truth. No model scores computed.

Rubric specifies box/identity and mask conventions, unknown/ignore, explicit empty versus pending, distinct human attestations, double-review and reconciliation gates; actual interrater QC remains pending until real independent submissions arrive. Existing windows are already inspected, not an unseen holdout. No training or threshold tuning. No metric camera/depth/pose truth from this package.
Local path: Phase10_Expanded_Evidence/10M_blind_benchmark_v1/annotator_package; templates are frozen, copy before annotation; no public transfer. package_manifest.json, source_key.csv, integrity audit and receipts preserved.

</details>


#### Freeze controlled detector to tracker to forecast propagation experiment

Revision [6bf454f1](https://github.com/HiHammy/DriveScene_V2/commit/6bf454f111f97daf076c2da51f4a8498a30de060) · recorded 2026-12-18 05:08:43 -0600.

**Implementation / configuration touched:** [phase10_N_detector_propagation.py](https://github.com/HiHammy/DriveScene_V2/blob/6bf454f111f97daf076c2da51f4a8498a30de060/src/v2/phase10_N_detector_propagation.py).


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 75–75](../../V2/phase10_project_log.md#L75-L75); complete text matched).

10N frozen detector-output propagation: all 30 windows, existing clean/dim/blur detector outputs through fixed classical D2 M0 and unchanged K causal forecast functions with common clean candidate overlap chain. All clean anchors incl missing/low/absent/joint attrition, paired residuals only on mutual eligible keys; no GT, appearance, GMC, pose or physical weather claim. Synthetic J/K and embedding-independent classical tests PASS.


**Supporting historical record:** [phase10_N_detector_propagation_protocol.md](../../V2/phase10_N_detector_propagation_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/6bf454f111f97daf076c2da51f4a8498a30de060/docs/V2/phase10_N_detector_propagation_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 6bf454f1</summary>

##### 10N controlled detector-to-tracker-to-forecast propagation v1 - frozen before execution
Question: when only the detector observations are replaced by paired fixed synthetic dim or blur outputs on the same sequential-decoded frames, how does high-confidence clean-candidate support, emitted track observations, causal history and future detector agreement change? Directly transmit tested detector-output differences downstream, not infer causation from unrelated scene strata.

All 30 frozen original evaluation windows and 50 common 2Hz endpoints per window; existing 10L sequential raw clean/dim/blur detection ledgers, no new inference/training. Use every detection at frozen inference threshold, unchanged classical tracker from J, D2 M0 to isolate detector output (GMC intentionally off, no metric depth/pose; dummy zero embedding unused by classical cost, tested for invariance).

No synthetic perturbation of motion/masks; this is a detector-to-image-space subset, not the entire system or actual night/weather.
Clean high-confidence (>=.4) raw anchor detections, all eligible nominal .5/1/2s horizon keys within window, actual G container time. Existing J same-class one-to-one overlap links >=.3 on clean raw high detections define common future reference; never use tested tracker IDs or perturbation future detections as target. Clean reference not truth; chain survival and ascertainment bias explicit.

Perturbed anchor mapped using frozen L same-class IoU >=.5 ledger; match-any vs match-high separate, unmatched/low not eligible, never drop rows. For matched-high, use actual perturbed tracker emission and last <=2s emitted raw history, >=2 distinct past observations incl current; no future observations. Existing K CP/CV/KF and measure functions unchanged, own arm anchor/filtered state, common clean future reference boxes.

Compare absolute image-space error proxy, displacement (arm-specific anchor), ADE and box agreement only on joint survival; paired delta on identical clean anchor/horizon keys with both clean/arm eligible. Compare attrition fractions on all clean anchor-horizon keys, report empty clips and pooled counts/equal-clip median separately by original cohort; no independence assumptions or p-values.

Save raw tracking updates/states/rows, forecast NPZ paths, paired ledger, per-clip atomic marker and plots. No thresholds tuned, no promotion.

</details>


#### Freeze final source aligned propagation synthesis and evidence audit

Revision [8114be91](https://github.com/HiHammy/DriveScene_V2/commit/8114be91a149658e7a4b17bc78b891bfebed419a) · recorded 2026-12-18 05:14:45 -0600.

**Implementation / configuration touched:** [phase10_N_synthesis.py](https://github.com/HiHammy/DriveScene_V2/blob/8114be91a149658e7a4b17bc78b891bfebed419a/src/v2/phase10_N_synthesis.py).


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 77–77](../../V2/phase10_project_log.md#L77-L77); complete text matched).

10N detector substitution technical PASS first attempt: 30 clips, 17,074 clean anchor/horizon keys, 51,222 rows, three fixed classical D2/M0 arms. Frozen final aligned synthesis queued: matched I/J/K propagation, H raw vs aligned proxy, corrected K clean replay and N NPZ audit, Phase9/10 internal gate only, all clip artifact + original 10A-F snapshot rehash. No ground-truth metric or promotion.


**Supporting historical record:** [phase10_N_synthesis_protocol.md](../../V2/phase10_N_synthesis_protocol.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/8114be91a149658e7a4b17bc78b891bfebed419a/docs/V2/phase10_N_synthesis_protocol.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 8114be91</summary>

##### 10N aligned end-to-end synthesis and integrity audit - frozen analytical protocol
Use separately aligned 10L routes (corrected four clips, 26 byte-aligned original clips); preserve all original outputs. No new model tuning. Same 30 original evaluation windows, cohorts separate.

Four fixed contrasts: appearance D2 M0 -> D2 M2 (motion off/on); appearance D2 M2 -> D2 M8 (motion cadence at fixed tracker rate); appearance D2 M8 -> D8 M8 (fixed finer motion sampling but tracker/detection updates and timing of partial warp application differ); classical D8 M8 -> appearance D8 M8 (association).

Link I masked GMC step gates to J actual update acceptance via full common-interval chains of 2/4/8Hz using I all 49 common intervals per clip; verify the 12 earlier fixed I chain endpoints. A rejected full chain suppresses all its transforms in D2; D8 applies individual accepted steps, so D2->D8 is not a perfectly isolated detector-rate intervention. All 50 common endpoints, same raw detector support, paired high-confidence emission coverage.

Keep gate-rescue/loss and contextual transition ledger; no causal attribution to an individual gate or identity truth. Link J actual emission and track ID to corrected K raw anchor keys, same targets/time and chain survival. For every anchor/horizon and contrast record both emission/history/joint eligibility and shared-candidate absolute CP/CV/KF residual delta only when mutually eligible.

Equal-clip medians, pooled denominators, no frame-independent inference. H paired raw vs affine-aligned normalized residual on exact same available samples; distinguish relative-scale fit from depth truth. N controlled detector substitution uses separate frozen protocol, with clean replay cross-check against corrected K classical D2 M0 by cache-to-clean mapping and raw NPZ residual audit. Record parity discrepancies, not erase them.

Cross-domain only same internal frozen affine gate construct from original Phase9 archive, original 10F internal replay, corrected expanded I direct 2Hz; different masks, image sizes, scene composition, chronology and source decoding, not equivalent accuracy or independent drives. No metric depth/pose/BEV/TTC or identity truth.

Rehash original 10A-F 1003-file snapshot and verify selected sources, G/alignment, all original and corrected cache and clip-stage artifact hashes, corrected summary routes, M package, N propagation and receipts; only append-only documented mutable watchdog log changes allowed, otherwise stop for actual diagnosis. Original failed I attempt preserved.

Per-clip atomic marker, summary manifest, raw paired ledgers, plot and scientific claim boundaries. NO_PROMOTION.

</details>


#### Fix synthesis provenance marker path without changing frozen experiment

Revision [2e2c1476](https://github.com/HiHammy/DriveScene_V2/commit/2e2c14767a4ebc29175342cb7190e49d92d2bbbb) · recorded 2026-12-18 05:15:59 -0600.

**Implementation / configuration touched:** [phase10_N_synthesis_iofix.py](https://github.com/HiHammy/DriveScene_V2/blob/2e2c14767a4ebc29175342cb7190e49d92d2bbbb/src/v2/phase10_N_synthesis_iofix.py).


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 79–79](../../V2/phase10_project_log.md#L79-L79); complete text matched).

10N synthesis attempt blocked at decoder provenance check: producer records SHA of complete.json, not alignment.csv. Original 10A-F snapshot independently exact 1003/1003. Verified all 150 route marker hashes and actual CSV hashes against those markers. Retained original failed run/queue/protocol and three logs; separate iofix script changes only marker pathname, scientific definitions unchanged.


#### Close expanded Phase 10G N with audited evidence and explicit scientific blockers

Revision [a03de42f](https://github.com/HiHammy/DriveScene_V2/commit/a03de42f94a99b2d7c909eda71af6f35eef1cb19) · recorded 2026-12-18 05:19:03 -0600.


**Saved journal entry — 10M frozen benchmark preparation (2026-12-18)** ([source lines 81–81](../../V2/phase10_project_log.md#L81-L81); complete text matched).

10N final corrected synthesis technical PASS first attempt after one separate infrastructure-only marker-path repair (prior three failed logs retained). All 1003 original 10A-F snapshot files EXACT, rechecked 30 selected sources, 1775 expanded clip artifacts, 68,296 linked component forecast rows.

Clean substitute replay exact across 17,074 corrected K classical D2/M0 keys (0 eligibility/1e-5 residual mismatches); 27,990 joint NPZ residuals independently rechecked (max float32 rounding .000154 px). High-motion-cadence gate acceptance increases without median fixed-D2 endpoint emission coverage increase; fixed-M8 higher tracker cadence coverage +6.31/+16.54pp, not identity accuracy.

Controlled detector blur reduces matched/emitted/history and joint candidate support, but tiny conditional residual changes on joint survivors do not validate robustness. Cohorts separate; cross-domain shared internal gate only. 10M independent human benchmark package intact, verified annotations zero. 10G-N all feasible technical work CLOSED, NO_PROMOTION; scientific reference and human review blockers explicit. See phase10_expanded_closeout.md.

Original data preserved, no upload/PDF/Phase11.


**Supporting historical record:** [phase10_expanded_closeout.md](../../V2/phase10_expanded_closeout.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/a03de42f94a99b2d7c909eda71af6f35eef1cb19/docs/V2/phase10_expanded_closeout.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at a03de42f</summary>

##### DriveScene V2 expanded Phase 10G-N - technical closeout (2026-12-18)
Michael Arrant | phase10-work | preserved baseline bc29d0d | NO_PROMOTION

##### Scope and integrity
All eight expanded stages are technically closed on the authorized local PC. No evaluation footage used for training or tuning; the 24-window primary and independent freeze of six-window supplement are kept distinct, but previously accessed clips and provisional chronology groups are not an unseen holdout or independent drives. Scientific blockers remain and are not treated as passes.

No PDF, Phase 11, public upload, autonomous-driving or road-readiness validation.

Original 10A-F evidence: 1003/1003 files rehashed exactly against the original 366,581,599-byte snapshot, including prior scripts and overlays, no modifications. All 30 selected source SHA-256 values checked again.

Expanded source-aligned synthesis verified 1775 clip artifact files (source, markers, original and corrected raw arrays, CSV, PNG/MP4, propagation evidence); 68,296 paired component anchor/horizon rows; new clean detector substitution replay exactly matched corrected K classical D2/M0 on 17,074 keys with zero eligibility or residual mismatches above 1e-5 px.

All 27,990 jointly eligible perturbation rows independently recomputed from saved prediction/target NPZ endpoints (max float32 rounding delta 0.000154 px). Original failed I and N analytical attempts preserved separately; N v1 failed three times because a provenance hash referred to the decoder completion marker, not CSV.

Verified the marker and referenced CSV separately, fixed pathname only in v1_iofix, passed first attempt; no scientific definitions changed. Some earlier frozen Markdown titles contain transport-encoding glyph artifacts; keep frozen bytes/hashes intact. Non-frozen disposition formatting/numeric ranges repaired against recorded evidence.

##### Stage disposition
| Stage | Technical work completed | Scientific boundary |
|---|---|---|
| 10G | 30 source hashes, 5,910 sequential timestamps, hypothetical camera sensitivity grid | no validated intrinsics/extrinsics, metric scale or synchronized reference |
| 10H | relative-depth maps, 10,290 sparse temporal pairs; corrected 8Hz background equal-clip medians raw/aligned .00764/.00604 primary, .00871/.00692 supplement | relative signal agreement, not metric accuracy |
| 10I | full masked affine gate and hypothetical essential diagnostics, matched cadence | motion direction/scale and pose truth absent |
| 10J | 18 tracker variants/cadence factorial across all 30 windows, raw tracks/states and overlays | raw detector support/local IDs only, no verified IDF1/MOTA/switches |
| 10K | causal CP/CV/KF .5/1/2s horizons; exact media dt, clean overlap-chain reference and eligibility | future detector agreement, no real identities or trajectories |
| 10L | controlled dim and blur detector responses, condition strata; exact-source correction | no validated weather/condition labels, synthetic response not safety or accuracy |
| 10M | 270 full-resolution blind box/identity PNGs, 60 mask frames; six sequences second-review subset (54 box frames, 12 masks), private key/rubric | zero verified independent human annotations; actual QC and benchmark evaluation pending |
| 10N | detector->classical tracker->causal forecast controlled substitution; paired I/J/K component pathways, H relative alignment and cross-domain internal gate audit | observable proxy propagation only, not metric end-to-end error or road readiness |

##### Alignment correction
A clean replay discrepancy exposed backend seek decoding at incorrect source indices in four clips: P10_007/P10_023/P10_S002 one frame earlier, P10_019 87 frames earlier. All 788 affected samples (200 common endpoints) uniquely matched earlier sequential content; remaining 26 clips byte-identical. Original artifacts untouched.

Separate exact sequential cache and downstream reanalysis reprocessed affected clips with identical frozen scientific definitions, now aligned cache-clean parity on all 11,630 detector rows; corrected all-30 H/I/J/K/L summaries in 10L_aligned_downstream_v1 are authoritative for exact-source linkage. Original 10A-F archive parity is still internal parity only; no retroactive modification or inference about exact earlier decode.

Original P10_019 timebase also varies materially; new analyses use actual media time.

##### End-to-end observable component propagation
Same masked source-aligned motion gates evaluated across all 49 common intervals per clip. Primary accepted direct M2 706/1176, M4 chain 795/1176, M8 chain 869/1176; supplement 82/294, 137/294, 188/294. M8 rescues 228 primary/118 supplement direct rejects but loses 65/12 direct passes. Increased internal acceptance is not proof of accurate pose.

On fixed appearance D2, M2->M8 median matched high-confidence endpoint emission coverage change is zero in both cohorts. In 2s jointly eligible forecast anchors (primary 2,562 across 21 clips, supplement 230 across 3 clips), KF absolute future-detector residual median paired change +0.09/+16.05 px (not truth); no general improvement from finer motion alone. CP/CV paired median deltas zero.

D2->D8 with fixed M8 raises equal-clip endpoint high coverage +6.31pp primary/+16.54pp supplement; timing of tracker warp application also differs, not pure detector cadence; 2s KF residual deltas +0.42/+0.02px, CV -0.18/-0.40px on joint pairs. Appearance association vs classical D8/M8 +0.66/+0.85pp coverage; 2s paired median residual changes zero for all three methods. Different outputs/selection can obscure actual accuracy.

Corrected 10K D8/M8 2s absolute agreement CP/CV/KF 20.49/21.68/41.32px primary, 17.19/25.54/48.06px supplement; not true forecast errors.

##### Controlled synthetic detector substitution all the way downstream
Same sequential clean/dim/blur detector outputs from L, all 30 clips, fixed classical D2/M0, no appearance/GMC or metric geometry; same raw clean anchor/horizon universe and clean future detection candidates. 17,074 unique clean anchor/horizon keys, 51,222 variant rows. At 2s:
| Cohort / arm | High-match / emitted / history / joint fractions (equal-clip medians) | Joint count / all clean anchors | Both-clean-and-arm joint |
|---|---|---|---|
| Primary clean | 100 / 84.67 / 76.01 / 43.82% | 2538/4913 | 2538 |
| Primary dim | 95.21 / 83.46 / 75.63 / 43.56% | 2502/4913 | 2489 |
| Primary blur | 80.36 / 72.59 / 67.23 / 40.01% | 2326/4913 | 2309 |
| Supplement clean | 100 / 71.77 / 49.43 / 12.07% | 229/585 | 229 |
| Supplement dim | 89.44 / 57.40 / 39.49 / 12.07% | 224/585 | 223 |
| Supplement blur | 64.22 / 36.64 / 26.87 / 12.07% | 221/585 | 220 |

Blur creates larger candidate/emission/history attrition than dim, but equal-clip joint medians hide some attrition, especially supplement; conditional paired residual change may be tiny or negative because the surviving subset differs and targets are model candidates, not truth.

At 2s blur minus clean CP/CV/KF paired residual median changes +.012/+.076/+.054 px primary and +.026/-.272/-.184 px supplement (21 and 3 eligible clips; 2,309 and 220 paired anchors). Do not interpret this as robustness to blur, improvement, true precision or safety. Only detector substitutions propagated; image corruption effects on depth/masks/ego motion not tested. No calibrated cross-component metric error.

The stronger observable finding is loss of downstream candidate support, not increased residual among survivors.

##### Cross-domain scope
Original CARLA Phase9 archived frozen GMC gate accepted 631/1560 development, 1036/3120 original holdout, 882/3120 fresh original. Original Tesla 10F archive internal replay 707/1176 primary and 81/294 supplement. Corrected expanded I direct 2Hz 706/1176 and 82/294. Shared internal gate construct only; differing resolution, detector/background policy, scene mix, chronology and reference availability.

Phase9 labeled metric tracking/depth/occupancy failures not rescued by Tesla proxies. No cross-domain accuracy comparison, no claim of road readiness.

##### Private artifacts and further research boundary
Windows local root: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Footage/Phase10_Expanded_Evidence. Approx 2.2 GiB expanded evidence; original intake/archives held separately.

Refer to 10L_aligned_downstream_v1 corrected CSV/PNG summaries and raw corrected stage directories, 10M_blind_benchmark_v1/annotator_package (copy frozen templates to separate local annotation workspace; private_key not shared), 10N_detector_propagation_v1 raw CSV/NPZ/PNG, 10N_aligned_synthesis_v1_iofix paired ledgers, scientific_claim_boundaries.csv, verified_artifact_manifest.csv, preserved_10A_F_snapshot_audit.csv, summary_manifest.json and receipts.

Keep originals and corrections, no upload.

Remaining evidence needed for independent scientific evaluation: verified camera calibration plus synchronized metric reference/ego pose/depth, independently human-reviewed boxes/classes/identities/masks and completed double-review QC on the package, separately frozen unseen whole-drive evaluation split. A full model/road-readiness validation is unsupported.

All feasible 10G-N experiments complete with these explicit blockers; stop only this research continuation and completed watchdog. No PDF or Phase 11.

</details>


#### Document

Revision [d11c75db](https://github.com/HiHammy/DriveScene_V2/commit/d11c75db32e189ed7320276c8766eced13dd3c21) · recorded 2026-12-18 09:58:51 -0600.


**Saved journal entry — Proposed post-pilot workstreams (planning only) — 2026-12-18** ([source lines 85–85](../../V2/phase10_project_log.md#L85-L85); complete text matched).

Owner requests defer PDF and preserve existing 10A–N technical baseline; 54 numbered review figures and source manifest saved on Windows; two contact sheets saved in the personal project Library. Next proposed research: quality-screen existing ~70 GB, freeze independent drive splits, BDD controlled expansion, supervised nuScenes geometry/motion, selective CARLA diagnostics, Tesla-domain experiments. Public Tesla clips deferred.

See [phase10_next_work_plan.md](../../V2/phase10_next_work_plan.md), including world/image-space diagram and read-only hardware inventory. Phase 9 interview wording: controlled simulation-based validation and failure analysis of a camera-centric autonomous perception pipeline. No research jobs, downloads, training, queue or watchdog activated. Await explicit launch authorization; preserve NO_PROMOTION baseline and scientific blockers.


**Supporting historical record:** [phase10_next_work_plan.md](../../V2/phase10_next_work_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/d11c75db32e189ed7320276c8766eced13dd3c21/docs/V2/phase10_next_work_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at d11c75db</summary>

##### Phase 10 pilot checkpoint and proposed next work — 2026-12-18

**Status: planning only.** Owner intends to authorize a subsequent unattended research run, but explicitly requested no research processing, training, queue activation, watchdog setup, or new downloads now. Keep Phase 10 technically completed baseline 10A–N frozen, scientific disposition NO_PROMOTION, no final PDF yet. The existing 30 inspected windows are development evidence, not an independent future holdout.

##### Interview wording
**Controlled simulation-based validation and failure analysis of a camera-centric autonomous perception pipeline.** Phase 9 used 120 simulated episodes (40 development, 80 holdout), and development-only geometry correction studies; it was not a comprehensive synthetic neural-network retraining campaign.

Phase 10 reused the frozen RGB perception/tracking stack and reference-free image-space diagnostics; no unvalidated metric 3D or world-space prediction conclusions.

##### World-space versus image-space
See original conceptual diagram (original reference: `artifacts/phase10_next_work/world_space_vs_image_space_prediction.png`; not resolved in this repository) and its [generation source](../../V2/artifacts/phase10_next_work/plot_coordinate_example.py). Pixel motion combines actor motion, camera motion and perspective.

Metric trajectories require trustworthy camera calibration, depth/scale, time alignment, reference pose and coordinate-frame transforms; reconstruction may be estimated, but independent references are necessary to validate it. No Tesla calibration or measured numerical geometry is implied by the toy illustration.

##### Proposed order and parallel streams (not launched)
1. A — Inventory the **existing** approximately 70 GB of the owner's local footage, approved paths only. Hash exact duplicates and group near-duplicate/repeated routes; inspect quality/camera condition/metadata/timestamps; retain originals; build reviewed, drive-grouped train/dev/sealed holdout manifests. Do not use the already inspected 30 clips as final independent holdout. Keep private data local; no external Tesla downloads yet.
2. B — BDD100K: audit original training/validation split, recovered weights and lane annotation semantics; compare 8k fixed baseline against a controlled 16k expansion using unchanged validation and metrics; advance to 32k only if marginal benefit warrants it. Avoid split leakage.
3. C — nuScenes: audit existing labelled geometry, motion, and forecast splits/results; expand the supervised study where specific errors justify it; compare metric models against simple baselines on fixed held-out scenes.
4. D — CARLA: reproduce isolated failures with controlled references; selective algorithmic or synthetic training experiments only when a hypothesis/metric and independent test set justify them. No broad synthetic data regeneration merely for volume.
5. E — Tesla adaptation: after screening/split freeze, choose validated supervision or self-supervised objectives, start frozen-model baseline, then targeted ablations. Evaluate independently labelled image-space results where possible; investigate calibration and independent metric references before world-space accuracy claims.

##### First unattended run design (proposal; requires authorization)
- Read-only preflight on 2026-12-18: Intel Core i7-9700K, 8 cores / 8 logical processors, 31.9 GiB RAM, RTX 2080 SUPER 8 GiB VRAM (2.18 GiB used at snapshot), C: 149.4 GiB free. Recheck free disk, external storage mount/health and existing processes immediately before any run.
- CPU stream: metadata/hash/decode screening, deterministic manifest construction, quality and duplicate grouping, existing evidence analysis. Start with conservative worker count, RAM and disk controls, measure throughput; never duplicate the original 70 GB or extract all frames blindly.
- GPU stream: exactly one GPU-intensive job; only execute independently frozen, smoke-tested experiments after checking checkpoints/splits and resource budget. A BDD learning-curve pilot is an option if prerequisites ready; otherwise queue useful frozen inference on approved development footage. No training on a sealed test set.
- First compare expanded frozen baseline; improve algorithm/data one variable at a time; compare revised algorithms against same held-out inputs. Prioritize higher cadence/pose/depth and trajectory failure diagnostics. More data alone cannot resolve calibration/metric observability or bad algorithm assumptions.
- Use separate immutable run IDs, inputs/model/code hashes, compact milestone logs, checkpoints, measured throughput estimates, and completion receipts. Preserve all original 10A–N evidence and 54 presentation figures. Do not overwrite completed runs.
- For an eventual eight-hour run, preflight + smoke tests, CPU/GPU queues where independent, periodic heartbeat (e.g. 5 minutes), resume from last verified checkpoint, at most 3 retries for transient infrastructure failures, and explicit pause on scientific/data-integrity or persistent failures. A local watchdog may restart known jobs; it cannot reliably invent a code correction or make a research decision. Any scheduled assistant repair/check-in depends on normal availability/usage and separate authorization. No blanket self-edit/retry loop that could silently change experimental definitions. No guaranteed eight-hour completion; ETA after pilot throughput.
- Stop at terminal checkpoint, disable only this run's watchdog, preserve evidence manifest and summarize blockers/next decisions. No physical vehicle control/safety deployment.

</details>


#### Record

Revision [567e3069](https://github.com/HiHammy/DriveScene_V2/commit/567e3069a4b544316f5dec9fcca9ff8ab5642089) · recorded 2026-12-18 10:05:54 -0600.


**Saved journal entry — Explicit Phase 10 post-pilot decision and roadmap approval — 2026-12-18** ([source lines 89–89](../../V2/phase10_project_log.md#L89-L89); complete text matched).

Michael approved the proposed five-workstream research roadmap after review of the technically complete 10A–N pilot. We deliberately preserve the original baseline at a03de42, retain NO_PROMOTION scientific limits, classify inspected clips as development evidence, and extend Phase 10 before writing the final PDF.

The report is deferred to preserve usage and avoid rewriting a premature closeout; eventual report must explicitly explain this decision and include the frozen baseline against expanded results. See [phase10_post_pilot_decision_record.md](../../V2/phase10_post_pilot_decision_record.md) for rationale, approved scope, and ongoing evidence/documentation contract.

Approval of the roadmap is not immediate launch; owner intends a single explicit GO covering the coordinated multi-hour unattended campaign, not approval for each job. No research processing, training, watchdog, or monitoring started during this documentation turn.


**Supporting historical record:** [phase10_post_pilot_decision_record.md](../../V2/phase10_post_pilot_decision_record.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/567e3069a4b544316f5dec9fcca9ff8ab5642089/docs/V2/phase10_post_pilot_decision_record.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 567e3069</summary>

##### Phase 10 — post-pilot decision record (2026-12-18, Central)

##### Decision point: preserve the original baseline, expand before final reporting
The original Phase 10 (10A–F) and expanded diagnostic work (10G–N) are technically complete at baseline commit a03de42f94a99b2d7c909eda71af6f35eef1cb19. The original artifacts, 30 selected camera windows (22 roadway and 8 controls), 1,500 original 2 Hz observations, corrected source-aligned expanded evidence, separate primary/supplement cohorts, and 54 numbered review figures are preserved.

The technical closeout is **NO_PROMOTION**: no independent human ground truth, validated Tesla camera calibration, or synchronized metric reference. The inspected 30 clips are development evidence going forward, not a new untouched holdout.

##### Why the research direction changed
Michael reviewed the Phase 10 preliminary results and approved continuing research rather than treating the original result as the final phase. Perception transferred to real Tesla footage, but motion observability, geometry, trajectory forecasting, robustness, and reference/calibration limitations remain important research problems. The current windows are too limited in diversity and independent support to establish broad generalization.

The owner already has approximately 70 GB of local personal Tesla footage, which should be quality-screened for duplicates, repeated routes and unusable conditions before additional model development.

Phase 9 is accurately described as controlled simulation-based validation and failure analysis of a camera-centric autonomous perception pipeline; CARLA is useful for controlled references and hypotheses, not automatically the best source for indiscriminate training.

##### Why the PDF was deferred
A final Phase 10 PDF would prematurely close the phase and spend limited reasoning/usage on a report that would immediately require major revision. Preserve original experiment artifacts, results, code, protocols, hashes and figures.

The eventual PDF must explicitly document this decision point, original pilot baseline, why the approach changed, later dataset selection, algorithm and training ablations, independent holdout definitions, negative results, before-and-after comparisons, and remaining scientific limitations. This is an intentional decision to improve research quality, not a loss of evidence or omission of the pilot.

##### Approved roadmap and authorization boundary
Owner approved the five coordinated workstreams described in phase10_next_work_plan.md: A quality-screen existing Tesla footage; B controlled BDD100K learning-curve improvement; C targeted supervised nuScenes geometry/motion/forecasting; D selective CARLA reproduction/diagnostics/synthetic trials; E Tesla-domain learning after appropriate split/supervision gates. Public Tesla downloads deferred. Prior plan commit d11c75d.

The owner's approval of the roadmap is recorded. The owner wants one explicit GO for the entire coordinated, multi-hour unattended campaign, not a confirmation at every successfully completed job; the immediate-launch cue was not issued in this discussion. Await GO before starting research workloads, activating a watchdog or scheduling monitoring.

After GO, proceed through eligible, validated jobs without unnecessary confirmations; scope remains bounded by available disk/GPU/CPU, data privacy, scientific protocol and normal usage/availability. Checkpoint progress, report job status, ETA from measured throughput, retries/fixes and blockers. Do not bypass usage limits, start unrelated jobs or silently alter metrics/splits.

Persistent scientific/data integrity blockers pause the affected workstream; independent approved jobs may continue. No guarantee every workstream will finish in eight hours.

##### Documentation contract
Before launch: freeze scope, input/model/code hashes, resource budget and success gates. Each stage must document its hypothesis and why chosen, exact input/cohort/split, parameters and runtime, changed code, artifact/log locations, verification, results and limitations, and next decision.

Append failures as well as successes, separate infrastructure-only fixes from changed scientific protocols, preserve prior runs, never silently overwrite completed artifacts. Keep the project log and separate machine-readable status/receipts synchronized. Final PDF remains deferred until the expanded results can be interpreted responsibly.

</details>


#### Phase10 post pilot GO and campaign

Revision [bc21eef6](https://github.com/HiHammy/DriveScene_V2/commit/bc21eef6dcd92b3fb92c01f9a49bc14533798f49) · recorded 2026-12-18 10:43:53 -0600.

**Implementation / configuration touched:** [phase10_campaign_cpu.py](https://github.com/HiHammy/DriveScene_V2/blob/bc21eef6dcd92b3fb92c01f9a49bc14533798f49/src/v2/phase10_campaign_cpu.py), [phase10_campaign_gpu.py](https://github.com/HiHammy/DriveScene_V2/blob/bc21eef6dcd92b3fb92c01f9a49bc14533798f49/src/v2/phase10_campaign_gpu.py), [phase10_campaign_supervisor.py](https://github.com/HiHammy/DriveScene_V2/blob/bc21eef6dcd92b3fb92c01f9a49bc14533798f49/src/v2/phase10_campaign_supervisor.py).


**Saved journal entry — 2026-12-18 — Post-pilot extended campaign authorized (explicit GO)** ([source lines 93–93](../../V2/phase10_project_log.md#L93-L93); complete text matched).

Michael explicitly said “Go ahead and start. You have my go.” This authorizes the previously recorded unattended five-workstream campaign, not release/promotion. The original A–N closeout at a03de42 and 54 figures remain immutable; 12 additional phone demo PNGs are saved in the separate Mobile_Demos folder and Library. Final PDF remains intentionally deferred until expanded scientific results exist.


**Saved journal entry — 2026-12-18 — Post-pilot extended campaign authorized (explicit GO)** ([source lines 95–95](../../V2/phase10_project_log.md#L95-L95); complete text matched).

Preflight: i7-9700K 8 cores, WSL 15 GiB RAM, RTX 2080 SUPER 8 GiB (about 2.18 GiB in use), C: about 149 GiB free; D: and any other external drives not mounted at preflight. Available verified Tesla copy is 15.66 GB / 420 camera recordings, 105 front candidates / 3.92 GB. The claimed 70 GB overall is not fully accessible now. Original encrypted source is retained, no re-extraction or deletion.

BDD local source is original 10k only (8k/1k/1k); 16k expansion is a data availability blocker, not permission to reuse holdout labels. Re-evaluate existing frozen checkpoint variants on old dev; no new BDD neural net training on the same data masquerading as scale-up.


**Saved journal entry — 2026-12-18 — Post-pilot extended campaign authorized (explicit GO)** ([source lines 97–97](../../V2/phase10_project_log.md#L97-L97); complete text matched).

Campaign Phase10_Campaign_20261218_1045 (eight-hour ceiling, one GPU job, conservative CPU, reserve 80 GiB C:, E output cap 24 GiB): A archive CRC/SHA and front sequential quality+near-duplicate screening; prior clips and all three chronology groups development-only, no independent Tesla holdout. B original split audit and frozen BDD dev metrics.

C new supervised bounded adaptive KF-shrinkage gate learned on 32/194 nuScenes training scenes, diagnostic historical dev and confirmation comparison against CP/CV-KF on identical labeled windows with reference-free features. D controlled historical CARLA challenge-control pair bootstrap diagnostics, excluding unsupported scenarios, no new synthetic training absent a validated specific hypothesis.

E accessible previously unused clips frozen perception/tracking at nested 8/2 Hz sequential decode, relative depth, robust median slope versus CP/CV/KF; detector-proxy agreement only. Two tracker variants fixed, no Tesla neural fine-tuning due absence of verified independent drive split/labels. No public downloads, no safety deployment. This is a developmental maintenance/algorithm ablation, not final benchmark.

Preserve per-clip caches, CSVs, PNG/video overlays, source hashes, receipts, logs and failures. No claim of complete 70 GB screening.


**Saved journal entry — 2026-12-18 — Post-pilot extended campaign authorized (explicit GO)** ([source lines 99–99](../../V2/phase10_project_log.md#L99-L99); complete text matched).

Supervisor: source hashes locked before launch, CPU/GPU lanes, independently blocked streams do not stop others, up to three attempts only for known infrastructure transients, heartbeat/status periodic, STOP marker and hard wall-clock duration. A Windows scheduled watchdog monitors only this campaign, bounded restarts. No automatic speculative changes to scientific code/splits.

Report actual results after verified completion; if unavailable data/labels remain blockers, obtain them before final evaluation. Timing estimates after observed throughput.


**Supporting historical record:** [phase10_campaign_launch_record.md](../../V2/phase10_campaign_launch_record.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/bc21eef6dcd92b3fb92c01f9a49bc14533798f49/docs/V2/phase10_campaign_launch_record.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at bc21eef6</summary>

##### 2026-12-18 — Post-pilot extended campaign authorized (explicit GO)

Michael explicitly said “Go ahead and start. You have my go.” This authorizes the previously recorded unattended five-workstream campaign, not release/promotion. The original A–N closeout at a03de42 and 54 figures remain immutable; 12 additional phone demo PNGs are saved in the separate Mobile_Demos folder and Library. Final PDF remains intentionally deferred until expanded scientific results exist.

Preflight: i7-9700K 8 cores, WSL 15 GiB RAM, RTX 2080 SUPER 8 GiB (about 2.18 GiB in use), C: about 149 GiB free; D: and any other external drives not mounted at preflight. Available verified Tesla copy is 15.66 GB / 420 camera recordings, 105 front candidates / 3.92 GB. The claimed 70 GB overall is not fully accessible now. Original encrypted source is retained, no re-extraction or deletion.

BDD local source is original 10k only (8k/1k/1k); 16k expansion is a data availability blocker, not permission to reuse holdout labels. Re-evaluate existing frozen checkpoint variants on old dev; no new BDD neural net training on the same data masquerading as scale-up.

Campaign Phase10_Campaign_20261218_1045 (eight-hour ceiling, one GPU job, conservative CPU, reserve 80 GiB C:, E output cap 24 GiB): A archive CRC/SHA and front sequential quality+near-duplicate screening; prior clips and all three chronology groups development-only, no independent Tesla holdout. B original split audit and frozen BDD dev metrics.

C new supervised bounded adaptive KF-shrinkage gate learned on 32/194 nuScenes training scenes, diagnostic historical dev and confirmation comparison against CP/CV-KF on identical labeled windows with reference-free features. D controlled historical CARLA challenge-control pair bootstrap diagnostics, excluding unsupported scenarios, no new synthetic training absent a validated specific hypothesis.

E accessible previously unused clips frozen perception/tracking at nested 8/2 Hz sequential decode, relative depth, robust median slope versus CP/CV/KF; detector-proxy agreement only. Two tracker variants fixed, no Tesla neural fine-tuning due absence of verified independent drive split/labels. No public downloads, no safety deployment. This is a developmental maintenance/algorithm ablation, not final benchmark.

Preserve per-clip caches, CSVs, PNG/video overlays, source hashes, receipts, logs and failures. No claim of complete 70 GB screening.

Supervisor: source hashes locked before launch, CPU/GPU lanes, independently blocked streams do not stop others, up to three attempts only for known infrastructure transients, heartbeat/status periodic, STOP marker and hard wall-clock duration. A Windows scheduled watchdog monitors only this campaign, bounded restarts. No automatic speculative changes to scientific code/splits.

Report actual results after verified completion; if unavailable data/labels remain blockers, obtain them before final evaluation. Timing estimates after observed throughput.

</details>


#### Phase10 C frozen roster bookkeeping repair

Revision [34df2a49](https://github.com/HiHammy/DriveScene_V2/commit/34df2a4932f81f6bca34848bbc5f061fa1be13fb) · recorded 2026-12-18 11:10:17 -0600.

**Implementation / configuration touched:** [phase10_campaign_cpu_c_v2.py](https://github.com/HiHammy/DriveScene_V2/blob/34df2a4932f81f6bca34848bbc5f061fa1be13fb/src/v2/phase10_campaign_cpu_c_v2.py).


**Saved journal entry — C nuScenes bookkeeping repair, 2026-12-18** ([source lines 102–102](../../V2/phase10_project_log.md#L102-L102); complete text matched).

Original attempt blocked at scene-count assertion before any model fit. Frozen roster 194; complete trajectory-window index has 192 represented scenes, of which 189 contain eligible reference labels. Versioned C repair uses the identical frozen roster to select the deterministic nested cohorts, retains original eligible rows and reports empty-scene denominators.

Outputs in campaign/C_nuscenes_repair_v2; original source, failed logs, split and other active jobs unmodified. No new confirmation or parameter change. Local watchdog healthy; independent hourly scheduled condition checks through campaign cutoff.


### 2026-12-19 — records saved in Git


#### Archival packaging snapshot — not a new experiment

Revision [77f62d6b](https://github.com/HiHammy/DriveScene_V2/commit/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878) · recorded 2026-12-19 00:26:08 -0600.

**Implementation / configuration touched:** [phase10_F_claims_and_figures.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_F_claims_and_figures.py), [phase10_F_diagnostics.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_F_diagnostics.py), [phase10_G_calibration_feasibility.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_G_calibration_feasibility.py), [phase10_G_metadata_preflight.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_G_metadata_preflight.py), [phase10_H_depth_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_H_depth_cache.py), [phase10_H_relative_temporal.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_H_relative_temporal.py), [phase10_I_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_I_motion.py), [phase10_J_perception_cache.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_J_perception_cache.py), [phase10_J_tracking.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_J_tracking.py), [phase10_K_audit_summary.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase10_K_audit_summary.py) and 40 more (see revision).


**Saved journal entry — 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)** ([source lines 105–105](../../V2/phase10_project_log.md#L105-L105); complete text matched).

Read-only campaign audit: A intake = 420 unique camera files, 15,653,360,080 bytes, 105 front candidates; 30 prior-window clips, 73 eligible development clips, 2 review-required. E versioned repair receipt and completed progress PASS: 73/73 eligible additional clips, 34,929 sampled frames, no blocked clips. Three provisional chronology groups only, no sealed Tesla split or true identity/pose/depth labels.

The original A-N and A-E campaign artifacts remain intact and no prior work was rerun. Original C/E blockers were repaired in their versioned sibling destinations; original top-level status is historical, not a current scientific disposition.


**Saved journal entry — 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)** ([source lines 107–107](../../V2/phase10_project_log.md#L107-L107); complete text matched).

New run Phase10_Research_Forecast_v1 (separate Windows evidence folder) COMPLETE: cache-only exact common-support paired forecast test, source src/v2/phase10_post_campaign_forecast_ablation.py, SHA 7a8c7e9c20891385a7813b80c38ea97ac60dd6fb54fcaa38b9e5c1d11aa5fc02.

All 73 clips, 598,480 baseline CP/CV ADE/FDE values replayed exactly (max residual difference 0 px), 149,356 baseline and 146,262 CA variant-anchor-horizon rows, all result hashes independently verified. CP/CV/KF/robust plus anchored constant acceleration and fixed 25% CA blend tested on identical supported detector-proxy targets.

At 2 s, matched CA cohort 21,428 anchors per variant across 66 clips: without GMC mean FDE CP 24.51, CV 22.15, KF 24.57, robust 20.20, CA 47.68, blend 23.74 px; with GMC CP 24.51, CV 22.38, KF 41.11, robust 20.40, CA 48.29, blend 23.70 px. Matched baseline (21,748 per variant, 66 clips) KF no/with GMC 25.49/42.31 px; robust 21.58/21.86 px. No promotion, real physical motion accuracy, or independent generalization claim.

CSVs, frozen protocol, source, run log, summary, matched rows, coverage, PNG and plotting script retained under Phase10_Research_Forecast_v1. CA extrapolation was worse in this setup; mismatch does not in isolation establish why GMC/KF degrades.


**Saved journal entry — 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)** ([source lines 109–109](../../V2/phase10_project_log.md#L109-L109); complete text matched).

New run Phase10_Research_Motion_v1 launched after synthetic affine check/compile. Source src/v2/phase10_post_campaign_motion_ablation.py, SHA 006760b331c8bea0981a77f60df3a908885c081330f2b954737a150b33cb1f07. 73 clips x 8 fixed 2Hz endpoints x 3 nested frame gaps, LK vs reciprocal ORB under fixed RANSAC thresholds 1/2/4 half-res pixels, identical spatially disjoint LK held-out correspondence proxy, same quality gates.

All selected decoded frame hashes checked against cache; 5 raw blind local annotation frames per clip, 365 planned (unlabeled, not human truth), private mapping separate. One CPU worker, no GPU or new model fitting; no private data export. Motion results pending completion/receipt audit.


**Saved journal entry — 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)** ([source lines 111–111](../../V2/phase10_project_log.md#L111-L111); complete text matched).

Full accessible front-camera coverage continuation launched as Phase10_Research_FullCoverage_v1, independent controller SHA 1455a25873dc3ddac73ee31187927c8f7ebb37668bc6e2c7425922475b814329. Audited original E input/model hashes, 73 prior completed candidate roster, and all 105 front candidate IDs; distinct remaining 32 = 30 earlier windowed clips plus 2 short-review clips (13.7166s and 11.2511s), no overlap with original new-development roster.

Frozen existing GPU script SHA 53bc81bc2be3316ecb80b55192b754dbaf12b14522c4ed3cd6c5419e7ec193c9 unchanged, 8Hz sequential samples (2Hz nested), maximum 60s per clip, 2h deadline, one GPU lane protected by campaign lock, reserve 80GiB. Controller checked ongoing child and first candidate processing; completion pending. These are coverage-extension results, not a new untouched evaluation. No private data upload or deletion.


**Saved journal entry — 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)** ([source lines 113–113](../../V2/phase10_project_log.md#L113-L113); complete text matched).

Motion method sweep technical COMPLETE and audited: 73/73 clips, 1,752 selected frame pairs, 10,512 method/threshold rows, 365 exact-sequential-source blind PNG frames (unlabeled; private key separated). All six output hashes verified independently and 365 PNG files counted.

At gap 4 (~2Hz), 2px half-res threshold, ORB acceptance 441/584 (75.5%) vs LK 345/584 (59.1%); on 331 common accepted pairs with >=15 held-out LK correspondences, mean pair-median residual ORB 1.605 vs LK 1.272 full-res px.

Threshold coverage and accuracy proxy trade off; compare on strict all-six common support (302/272/246 pairs by gap 1/2/4) to expose conditional-selection effect; at gap4, threshold2, strict common cohort LK 0.361 and ORB 0.387 px. The held-out correspondences are LK-derived and may favor LK, so no genuine pose-quality claim or algorithm promotion.

Separate cross_threshold_common_support.csv, Figure_P10_motion_parameter_sweep.png, plotting source and annotation_review_protocol.md retained. The prepared stills require independent human review; no verified labels or track-level identity truth were produced. Remaining 32 clip inference still running as separate campaign.


**Saved journal entry — 2026-12-18 — Kalman regression root-cause investigation and SIFT follow-up (owner GO)** ([source lines 116–116](../../V2/phase10_project_log.md#L116-L116); complete text matched).

Matched two-second baseline failure audit: 21,748 anchors, 66 clips, 51 near-duplicate clusters, three provisional chronology groups. M0/M8 KF mean FDE 25.4866/42.3139 px; paired mean delta +16.8273 px, median paired delta +0.01775 px, 62.70% worse, 35.24% worse by >5px, p90 delta +66.0014 px, p99 +216.2857 px. Equal-direction regression at clip means 56/66 worse; all three chronology groups worse.

Original detector proxy and association limitations apply. Raw matched CSV, clip/group summaries, PNG and audit script saved in Phase10_Research_Kalman_v1.


**Saved journal entry — 2026-12-18 — Kalman regression root-cause investigation and SIFT follow-up (owner GO)** ([source lines 118–118](../../V2/phase10_project_log.md#L118-L118); complete text matched).

Coordinate hypothesis from source audit: the M8 KF receives estimated inter-frame affine warps before temporal updates; subsequent forecast simply extrapolates compensated state velocity in raw moving-image coordinates, without a future ego-motion estimate. This may explain regression but cannot be assumed causal.

Frozen new exact-replay protocol src/v2/phase10_kalman_diagnostic.py SHA 4668eedbe2d7ea976689d34bbf8c3d7b9fca962f94129f343b4356f41cf8a395: all 73 earlier development clips, exact sequential pixels, PTS, GMC acceptance and track assignments, stored KF residual replays; anchored-vs-filtered origin, past 0.5/1s affine chain restoration, fixed-association Q multipliers .25/4, R .5/2, GMC injected covariance .0/4.

Noncausal future-affine warp is explicitly an oracle diagnostic, not deployable algorithm. New script compiled, synthetic translation and covariance check passed. First 10 complete clips had 9912 exact stored residual value checks and no residual discrepancy, fixed association baseline replay also exact in inspected receipts.

First 11 completed clip pilot snapshot 670 common 2s anchors; 560 with valid past 1s affine chain M0/M8/camera-restored anchored M8 mean residuals 40.834/70.345/47.233 px. Large preliminary improvement relative to M8 but no win against M0 and no promotion. No tuning on historical confirmation; cohort development-only and proxy target.

Full replay continues, separate per-clip immutable checkpoints; one low-priority CPU worker, max three-hour deadline.


**Saved journal entry — 2026-12-18 — Kalman regression root-cause investigation and SIFT follow-up (owner GO)** ([source lines 120–120](../../V2/phase10_project_log.md#L120-L120); complete text matched).

SIFT follow-up launched in separate Phase10_Research_SIFT_v1 using src/v2/phase10_sift_followup.py SHA 60ffc9dc0766d4fd9ce419843625580e59e717bd91c65cde1a432ff96aeeB8A1, same 1752 selected pairs, exact retained spatially disjoint holdout LK correspondences and identical actor-mask source partition, mutual SIFT L2 ratio .75 with same half-res RANSAC thresholds 1/2/4, same gates.

Evaluate common three-method support; gate acceptance and pair residuals separate. Synthetic shift test and compile passed; first two clips complete, remaining running. LightGlue/Kornia unavailable locally, no unapproved dependency/model downloads. Future SIFT metric is LK-derived and may favor LK; not independent pose truth. 2h deadline, one low-priority CPU worker. Original models/campaign and sources unchanged.

FullCoverage GPU run remains separately active. No private footage exported or model promoted.


**Saved journal entry — 2026-12-18 — Post-campaign research completion audit** ([source lines 123–123](../../V2/phase10_project_log.md#L123-L123); complete text matched).

All three previously launched jobs COMPLETE and verified. FullCoverage continuation 32/32 clips, 14,545 frames, zero exclusions/blocked; combined with E_repair 73/73, 34,929 frames = all 105 front-camera clips, 49,474 sampled frames under capped 60s/8Hz protocol. Result and protocol match completion receipt. No independently sealed drive test; 30 prior-window and 2 short candidates remain distinct from original 73 development cohort.


**Saved journal entry — 2026-12-18 — Post-campaign research completion audit** ([source lines 125–125](../../V2/phase10_project_log.md#L125-L125); complete text matched).

Kalman diagnostics 73/73, 34,929 frames, 298,712 frozen KF residual numeric values exactly reproduced (maximum discrepancy 0), 252,420 fixed-association state/covariance checks, maximum discrepancy 0.

On 15,952 matched 2s anchors/63 clips with valid past 1s affine chain, M8 original 42.2432 px, anchored causal background-motion restoration 28.0057 px (33.7% smaller residual), M0 26.2928 px; improvement persists in complete replay, still 6.5% worse than M0 on same eligible cohort. On all 21,748 matched 2s anchors, M8 original 42.3139 px, Q4 40.3025 px, M0 25.4866 px; Q tuning alone not sufficient.

One-at-a-time fixed-association R/GMC covariance variants also fail to close gap. Noncausal future-affine oracle on its own matched support is only diagnostic. This supports coordinate-mismatch hypothesis but does not establish independent physical trajectory accuracy. No promotion.


**Saved journal entry — 2026-12-18 — Post-campaign research completion audit** ([source lines 127–127](../../V2/phase10_project_log.md#L127-L127); complete text matched).

SIFT technical COMPLETE 73/73, 1752 original pairs, 5256 setting rows. At gap4 (~2Hz) threshold2 half-res px, acceptance: LK 345/584, ORB 441/584, SIFT 345/584. On 298 common accepted pairs with >=15 held-out LK points, mean pair-median residual LK .946, ORB 1.122, SIFT 1.124 full-res px. SIFT does not clearly improve this proxy on tested configurations; held-out LK-derived points may favor LK.

Final summaries, all 73 per-clip hashes on both research diagnostics, and full coverage receipt independently verified. PNG comparison figures and plotting/verification script saved in respective research outputs. Original baseline, independent annotation blocker, and NO_PROMOTION maintained. Next decision: independent-reference validation before using any correction in a frozen production pipeline.


**Saved journal entry — Post-campaign 1 Hz / 0.5 Hz motion stress test** ([source lines 132–132](../../V2/phase10_project_log.md#L132-L132); complete text matched).

Completed frozen 73-clip, 511 matched endpoint comparison (1022 new direct pairs; LK, ORB, SIFT, RANSAC thresholds 1/2/4 half-res pixels). Existing 8/4/2 Hz rows reused for identical anchors. Results, raw correspondences per clip, hashes, and PNG: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Footage/Phase10_Research_LowCadence_v1.


**Saved journal entry — Post-campaign 1 Hz / 0.5 Hz motion stress test** ([source lines 134–134](../../V2/phase10_project_log.md#L134-L134); complete text matched).

2-pixel threshold (rate, method, accepted %, evaluable %, all-rate matched residual px):


**Saved journal entry — Post-campaign 1 Hz / 0.5 Hz motion stress test** ([source lines 136–150](../../V2/phase10_project_log.md#L136-L150); complete text matched).

- 8 Hz LK: 83.0%, 82.6%, 0.14267517923128042 px (common n=196)
- 8 Hz ORB: 90.6%, 89.6%, 0.15975561495670404 px (common n=196)
- 8 Hz SIFT: 84.7%, 84.0%, 0.15469329512338115 px (common n=196)
- 4 Hz LK: 72.2%, 72.2%, 0.08960481360505643 px (common n=196)
- 4 Hz ORB: 85.7%, 85.7%, 0.1048826403398353 px (common n=196)
- 4 Hz SIFT: 73.0%, 73.0%, 0.11484185945615114 px (common n=196)
- 2 Hz LK: 59.1%, 59.1%, 0.11050641483305795 px (common n=196)
- 2 Hz ORB: 75.9%, 75.3%, 0.12722636425602998 px (common n=196)
- 2 Hz SIFT: 59.1%, 59.1%, 0.13056885404524235 px (common n=196)
- 1 Hz LK: 50.9%, 50.7%, 0.12860413628315798 px (common n=196)
- 1 Hz ORB: 56.9%, 55.8%, 0.16764900972054875 px (common n=196)
- 1 Hz SIFT: 49.3%, 48.5%, 0.15447669874762515 px (common n=196)
- 0.5 Hz LK: 41.7%, 41.5%, 0.20822130907935218 px (common n=196)
- 0.5 Hz ORB: 43.6%, 42.7%, 0.26989403719071164 px (common n=196)
- 0.5 Hz SIFT: 42.9%, 42.5%, 0.2167422508523856 px (common n=196)


**Saved journal entry — Post-campaign 1 Hz / 0.5 Hz motion stress test** ([source lines 152–152](../../V2/phase10_project_log.md#L152-L152); complete text matched).

Interpretation limited to image-space LK correspondence proxy, not ground-truth camera motion. Long-gap reference support and survivor bias must be reported; no promotion or safety claim.


**Saved journal entry — Mixed detector and prediction cadence replay** ([source lines 158–168](../../V2/phase10_project_log.md#L158-L168); complete text matched).

73 clips; fixed 8 Hz state prediction with 8/2/1/0.5 Hz observations; M0 and cached M8, 2.0s track expiry plus 2.25s sensitivity at 0.5 Hz. Dense baseline assignments exactly verified. Proxy agreement against dense cached detections, no ground truth; M8 uses dense motion masks (optimistic, not compute benchmark). Outputs: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Footage/Phase10_Research_MixedCadence_v1
- D8_M0_age2: agreement 92.25480493775717%, common-center error 1.9521768048440613 px, common n=26144
- D8_M8_age2: agreement 93.29478965918364%, common-center error 1.6501872248915577 px, common n=26144
- D2_M0_age2: agreement 75.74786881261177%, common-center error 3.359397722327462 px, common n=26144
- D2_M8_age2: agreement 77.380766359359%, common-center error 2.8656913768067205 px, common n=26144
- D1_M0_age2: agreement 64.64659617688422%, common-center error 4.016358533287246 px, common n=26144
- D1_M8_age2: agreement 64.83931454763268%, common-center error 3.5419166468794656 px, common n=26144
- D0.5_M0_age2: agreement 29.0388388284112%, common-center error 4.167563108234281 px, common n=26144
- D0.5_M8_age2: agreement 28.19330867927149%, common-center error 3.973375706646109 px, common n=26144
- D0.5_M0_age2.25: agreement 51.28131673524663%, common-center error 4.5425253953219435 px, common n=26144
- D0.5_M8_age2.25: agreement 49.02599093702797%, common-center error 4.286079528155718 px, common n=26144


**Saved journal entry — 2026-12-18 — Final Phase 10 research closure campaign (owner GO)** ([source lines 172–172](../../V2/phase10_project_log.md#L172-L172); complete text matched).

Michael explicitly authorized the three remaining workstreams and delegated research. See [final closure protocol](../../V2/phase10_final_closure_plan.md). Independent reference/proxy validation, causal forecast candidates, and measured/cached cadence efficiency are separate bounded workstreams. Original baseline and post-pilot artifacts remain frozen, no new PDF or promotion, no invented Tesla reference truth.

Preflight 133 GiB free, GPU desktop-only ~2.2/8 GiB in use, WSL 15 GiB available; one GPU lane for cadence, conservative CPU jobs, 85 GiB free reserve. Computational completion and scientific validation remain separate; negative findings are valid closure results. Results pending.


**Saved journal entry — 2026-12-18 — Final closure campaign progress: reference and metric forecast completed; adaptive cadence and one causal Tesla diagnostic running** ([source lines 175–175](../../V2/phase10_project_log.md#L175-L175); complete text matched).

Baseline integrity: 39/39 named aggregate receipt/output hash comparisons pass, frozen closure plan SHA 7c37d31afb89882e043d75134894f734301235dafea27991355cd77601472251; local closure root Phase10_FinalClosure_20261218 and reproducible baseline audit source. Prior raw/per-clip audits retained.


**Saved journal entry — 2026-12-18 — Final closure campaign progress: reference and metric forecast completed; adaptive cadence and one causal Tesla diagnostic running** ([source lines 177–177](../../V2/phase10_project_log.md#L177-L177); complete text matched).

A — Phase10_Closure_ReferenceValidation_v1 COMPLETE_REFERENCE_PROXY_DIAGNOSTIC_TESLA_TRUTH_BLOCKED. 58 historical nuScenes confirmation scenes in seven log groups, 2,327 keyframes. Frozen same YOLO/appearance setup, projected official eligible annotation references, not an independent fresh cohort or Tesla annotation. Common 1,152 odd frames contain 4,901 GT and 4,143 detector-proxy boxes.

D2/D1/D0.5/D0.5 age2.25 agreement 81.63/41.95/22.57/27.42%, GT recall 44.91/26.95/14.87/18.36%. Dense detector recall 49.07%; D2 and dense detector both miss 2,306/4,901 (47.05%). D2 1,101 predictions matching proxy only vs 149 truth only; proxy directional diagnostic, not calibrated truth.

Annotation readiness verified: 270 primary box slots, 60 mask slots, 54 secondary box slots and 12 mask slots PENDING; 365 still images UNLABELED, historical queues unchanged. All 11 named output hashes independently PASS. Human annotation and independent Tesla drives still explicit scientific blocker. Separate human_reference_completion_protocol.md and closure_reference_receipt.json retained locally.


**Saved journal entry — 2026-12-18 — Final closure campaign progress: reference and metric forecast completed; adaptive cadence and one causal Tesla diagnostic running** ([source lines 179–179](../../V2/phase10_project_log.md#L179-L179); complete text matched).

B — First Phase10_Closure_Forecast_v1 stopped at exact historical gated-KF development baseline reconstruction gate (no historical confirmation read). Preserved failed artifacts. Original float32 sequence feature arithmetic differs from float64 reconstruction by up to ~3.01e-7, changing tree splits; exact source feature expression reproduces 7.520802745637091 m historical development baseline.

Separate versioned Phase10_Closure_Forecast_v2 completed; models byte-identical to v1 per worker audit; only historical baseline replay implementation/provenance corrected. Trained causal robust gate and regime-conditioned convex mixture on original training, selected robust gate by dev macro FDE before historical confirmation. 3,370 supported historic confirmation anchors/56 scenes/seven logs (out of 5,889 complete query windows).

3s pooled displacement FDE hold 3.779m, standard KF 7.182, raw CV LS 9.453, robust median 9.270, old gated KF 4.110, new robust gate 4.045, prior CV-HGB 2.850, prior LSTM 2.711. New gate vs old delta -0.066m cluster-log bootstrap interval [-.204,+.119], worse than prior learned models and hold pooled; all 5 predefined prior Phase7 performance gates fail on dev and historical confirmation. Regime classifier weak slow-motion recall.

16/16 output hashes independently PASS. Negative research result; no promotion, no further arbitrary metric tuning, no untouched test claim. Metric nuScenes roundtrip coordinate consistency verified.

One bounded, predeclared causal Tesla diagnostic subsequently approved: warp past centers to anchor frame using accepted historical 1s chain, estimate robust velocity, restore past estimated camera velocity, compare matched M0 robust/prior M8 restored KF on identical raw detector proxies. No future warp or post-result tuning. Tesla proxy-only, not true metric accuracy.


**Saved journal entry — 2026-12-18 — Final closure campaign progress: reference and metric forecast completed; adaptive cadence and one causal Tesla diagnostic running** ([source lines 181–181](../../V2/phase10_project_log.md#L181-L181); complete text matched).

C — Phase10_Closure_AdaptiveCadence_v1 launched, frozen 4/6/8 Hz plus causal gray-image-motion-triggered 4→8 Hz policy, M0 replay to avoid dense mask oracle; clip-specific cache SHA/PTS verification.

8 raw calibration-group clips freeze threshold before scoring other 65 development clips; actual scoped decoded-input model compute benchmark four deterministic evaluation clips, 2 repeats, 48 timed samples with warmup per arm; report scoped latency and proxy agreement, not independent Tesla accuracy. Predeclared gate agreement loss <=2pp versus dense D8 plus reduced detector calls and measured speedup. Running, not yet evaluated or complete.

No new PDF and NO_PROMOTION remain.


**Saved journal entry — 2026-12-18 — Final research closure (A/B/C complete; NO_PROMOTION)** ([source lines 186–186](../../V2/phase10_project_log.md#L186-L186); complete text matched).

See [final research disposition](../../V2/phase10_final_research_disposition.md) for full results, interruption recovery, integrity receipt, report outline, negative findings, and remaining scientific blockers. This entry supersedes the running status above, not historical results.


**Saved journal entry — Phase 10 — final research closure disposition (2026-12-18, Central)** ([source lines 190–190](../../V2/phase10_project_log.md#L190-L190); complete text matched).

**Decision: close the bounded Phase 10 research campaign; NO_PROMOTION.** All three authorized workstreams and the additional causal Tesla-coordinate diagnostic have verified computational receipts. This closes the research questions to the extent the retained evidence supports; it is not a road-readiness or independently validated Tesla performance claim. PDF/public release remains deferred for Michael's review.


**Saved journal entry — A — Measurement truth** ([source lines 193–193](../../V2/phase10_project_log.md#L193-L193); complete text matched).

Historical nuScenes camera-projected official eligible references: 58 scenes/seven logs, 2,327 keyframes; 1,152 common odd frames with 4,901 reference boxes and 4,143 proxy boxes. D2/D1/D0.5/D0.5 age2.25 detector-proxy agreement 81.63/41.95/22.57/27.42%; official projected-reference recall 44.91/26.95/14.87/18.36%. Dense detector reference recall 49.07%; joint D2/dense misses 2,306/4,901 (47.05%).

These results expose correlated misses and proxy optimism; historical projected 3D labels are not independent Tesla 2D annotations. The 270 primary box and 60 primary mask slots, 54 secondary box and 12 secondary mask slots remain pending; 365 additional stills unlabeled. A completed the diagnostic and prepared the human reference protocol, not Tesla truth validation.

Evidence: Phase10_Closure_ReferenceValidation_v1, human_reference_completion_protocol.md, closure_reference_receipt.json.


**Saved journal entry — B — Motion forecasting** ([source lines 196–196](../../V2/phase10_project_log.md#L196-L196); complete text matched).

Metric-space candidate selection frozen before historical confirmation. 3,370 eligible anchors across 56 historical nuScenes scenes/seven logs; 3-second pooled FDE (m): hold 3.779, standard KF 7.182, old gated KF 4.110, new robust gate 4.045, CV-HGB 2.850, LSTM 2.711.

New-minus-old gated KF difference -0.066 m, seven-log bootstrap interval [-0.204,+0.119] m; candidate loses stronger baselines and all five predeclared Phase 7 gates. v1 failed historical arithmetic replay; v2 faithfully restored float32 baseline, not new training/tuning. Preserve v1 and v2; no new promotion.


**Saved journal entry — B — Motion forecasting** ([source lines 198–198](../../V2/phase10_project_log.md#L198-L198); complete text matched).

Tesla causal coordinate diagnostic v1 processed all 73 clips but failed only during final JSON receipt serialization (NumPy int64 for clips_candidate_worse). v2 changes two lines only: output folder and integer conversion at receipt generation. 73 clips scanned, 21,748 common 2-second anchors, 15,952 with valid 1-second causal transform chain, 15,941 matched (63 contributing clips); 11 excluded for insufficient past history.

127,528 archived replay values checked, max difference 0 px. All six experimental CSV/PNG outputs byte-identical between v1 and v2. Pooled 2s detector-proxy FDE (px): M0 raw robust 2s 21.734; M8 robust 2s 21.956; M8 KF 42.132; M8 restored KF 27.885; M8 raw robust 1s 20.635; coordinate robust 1s 23.677.

New coordinate method beats both tested KF controls but loses simpler raw history robust control by 3.042 px; worsens 54/63 clip means against that control. Cached masks/time history and development detector targets are not true motion/pose or calibrated metric forecast accuracy. No adoption or further tuning. Evidence: Phase10_Closure_Forecast_v2, Phase10_Closure_Forecast_TeslaCoordinate_v1 (failed receipt retained) and _v2 (verified).


**Saved journal entry — C — Computational efficiency** ([source lines 201–201](../../V2/phase10_project_log.md#L201-L201); complete text matched).

73 clips, 34,929 total nominal 8 Hz samples; 8 calibration clips/3,825 samples freeze grayscale motion threshold 5.087760416666667. 65 remaining development clips, 31,104 samples and 147,612 dense-reference boxes. D8=92.3143% agreement; D6=89.9107% (-2.4036pp), D4=86.8459% (-5.4684pp), adaptive 4→8=90.0408% (-2.2735pp). Measurement calls reduced 25.03%, 49.96%, 29.10% respectively.

Four deterministic eval clips, 2 repeats x 48 timed samples per arm with 8 warmup; 32 runs, 1,536 timed samples, 1,792 rows including warmup. D8/D6/D4/adaptive mean latency 128.252/122.272/117.006/120.979 ms, scoped savings 0/4.66/8.77/5.67%. D8 segmentation plus relative-depth averages 100.658 ms (78.49% of scoped baseline).

Real synchronized timing, RTX 2080 SUPER CUDA; excludes camera compensation, forecast, matching/audit, export, visualization and full deployment context. No candidate passes frozen <=2pp agreement-loss plus savings gate. Retain D8 reference, stop arbitrary cadence optimization. Evidence: Phase10_Closure_AdaptiveCadence_v1; source phase10_adaptive_cadence.py.


**Saved journal entry — Integrity and retention** ([source lines 204–204](../../V2/phase10_project_log.md#L204-L204); complete text matched).

Root post-interruption audit: 416 successful checks including re-verification of 39 baseline files + 1 audit receipt, 46 new aggregate receipt artifact hashes (11 A + 16 B metric + 9 B Tesla + 10 C), 6 byte-identical B reproduction outputs, 73 C cue hashes, 73 replay marker hashes, 146 per-clip replay file hashes, and 32 timing-block integrity snapshots (each row additionally exactly reconciled to independently hashed aggregate timing_frames.csv).

Timing-block snapshot hashes are not pre-existing expected references; row equality is the independent check. All 1,792 timing rows and counts reconciled. Aggregate closure receipt and CSV: Phase10_FinalClosure_20261218/aggregate_closure_receipt.json and final_integrity_checks.csv (SHA-256 91bf9586818d0fc481352bb4c22fadcd120c6d537dda96f458307f877460a651). Audit source phase10_closure_final_audit.py.

Prior blocked monitor status preserved in closure_status_pre_repair.json. Source and original baseline frozen; no destructive overwrites. Preserve raw footage, per-anchor/per-frame tables, receipts, models, scripts, plots and run logs. Local repo changes are not committed.


**Saved journal entry — Report and study outline (not a new PDF)** ([source lines 207–213](../../V2/phase10_project_log.md#L207-L213); complete text matched).

1. Original Phase 10 A–N timeline and motivation: intake/coverage, lanes, relative depth, calibration/motion feasibility, tracking/forecast, aligned decoder and temporal robustness, blind human-reference packet, detector propagation. Keep lettered historical phases distinct from the three final workstreams.
2. Post-checkpoint dataset scale-up and independent evaluation boundary: all-camera intake, chronological development cohorts, frame manifests, original pilot and expanded caches; explain no untouched Tesla drive split.
3. Post-pilot research: LK/ORB/SIFT motion and low-frequency stress tests, mixed measurement/state rates, Kalman/forecast coordinate diagnostics; include successes, negative results, comparable support and denominators.
4. Final workstream A: proxy versus projected reference, shared misses, label status and future independent reference protocol.
5. Final workstream B: coordinate frames, causal estimators, original metric-space baselines, learned models, paired error distributions, Tesla pixel diagnostic and its reproduction repair.
6. Final workstream C: fixed and causal adaptive detector cadence, frozen criterion, proxy tradeoffs, live compute profile, bottlenecks and negative decision.
7. Final audit, reproducibility, what was learned, limits, explicit NO_PROMOTION and next-phase research options. Include per-clip plots/PNG and linked raw CSV run locations in report; retain videos outside PDF.


**Saved journal entry — Open scientific questions, not additional Phase 10 parameter sweeps** ([source lines 216–216](../../V2/phase10_project_log.md#L216-L216); complete text matched).

Independent Tesla human annotation/identity and geometry/pose reference with a sealed drive holdout; calibrated metric trajectory accuracy; broader timings and segmentation/depth optimization without accuracy loss. These require new reference evidence or a separate research scope. They are not solved by more tuning on the same 73 development clips. No deployment, publication or PDF generation authorized by this closeout.


**Saved journal entry — 2026-12-18 — Final Phase 10 figure atlas (owner review, no PDF)** ([source lines 222–222](../../V2/phase10_project_log.md#L222-L222); complete text matched).

277 unique individually saved PNGs: 14 new schematic diagrams, 87 new evidence plots, 176 byte-identical preserved visual artifacts (including 60 individual overlays/masks, 30 native-resolution relative depth, and 30 optional archived clip plates). Folder: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Final_Figure_Atlas_20261218_v3.

Open OPEN_FIGURE_ATLAS.html for search and single-image previous/next navigation; figure_manifest.csv enumerates source paths, per-image SHA, dimensions, limitations. Independent audit: 277 images + 277 index paths + 209 source hashes verified; no blind label packets copied.

Source src/v2/phase10_generate_final_atlas_v3.py and local verify script; failed rendering attempts retained under final closure evidence archive (dependency, dataframe column, native 320x240 source resolution). GPU inference, experiment metrics, and frozen original evidence unchanged. PDF/publication deferred; visual atlas editorial review pending.


**Saved journal entry — 2026-12-18 — Phase 10 standalone technical report generated (owner-authorized)** ([source lines 226–226](../../V2/phase10_project_log.md#L226-L226); complete text matched).

Michael explicitly authorized the private PDF after the individual figure atlas. The report was assembled from frozen project logs, receipts and the verified 277-PNG atlas; no new model inference or parameter tuning occurred.

The revised layout contains 228 pages (4 front matter, 82 narrative, 142 appendix), 42 technical sections, 58 narrative figures plus 219 appendix figures; all 277 figure IDs appear exactly once and point to their original PNGs and data sources. The earlier 234-page working layout is retained as internal QA.

Standalone introduction, twelve-phase one-sentence roadmap, original 10A–10N, post-pilot expansion, frequency/coordinate research, final workstreams A/B/C, integrity audit and limitations included. Text-first Markdown, figure/page index and generator retained.


**Saved journal entry — 2026-12-18 — Phase 10 standalone technical report generated (owner-authorized)** ([source lines 228–231](../../V2/phase10_project_log.md#L228-L231); complete text matched).

PDF: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Final_Report_20261218/DriveScene_V2_Phase10_Technical_Report.pdf
SHA-256: b4a35381b1ef38b6566f1ab5e5b4ac0005af78c500aa7a526b62372eb1b17cfd; bytes: 86888891
Verification: page-object count, EOF/header, PDF hash, all 277 source-image hashes/dimensions, exact figure-page mapping, Markdown hash/links and all layout previews decoded. Independent PDF parser recognized the document; full independent page rasterization was not available on the workstation. Owner visual/editorial review pending. Final receipt: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase10_Final_Report_20261218/report_verification_receipt.json.
Documentation source copied to docs/V2/phase10_final_report_source. No private footage or figures uploaded or published; no deployment or safety claims. Bounded Phase 10 research remains closed with NO_PROMOTION; independent Tesla reference and sealed holdout remain unsolved. No git commit made.


## Additional recovered historical records

The specific first research revision was not verified. These documents retain their original explicit dates and scope where present; their placement is not an inferred experiment order.


**Supporting historical record:** [phase10_final_closure_plan.md](../../V2/phase10_final_closure_plan.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: phase10_final_closure_plan.md</summary>

##### Phase 10 final research closure campaign — 2026-12-18 (Central)

##### Owner authorization and boundary
Michael authorized all three remaining workstreams and explicitly allowed delegated research: independent/reference validation, motion forecasting, and computation/measurement-cadence efficiency. Research only, local/private footage, no road deployment, no release/promotion. Original A–N pilot and all post-pilot runs remain immutable. No new PDF until results reviewed. Use separately versioned evidence and scripts; failures retained.

No extra arbitrary sweeps or data acquisition without a concrete question.

##### A — Are the measurements telling the truth?
- Audit actual 10M and 365-frame blind packets, provenance, label state, and available reference data.
- Use retained official nuScenes reference-backed camera projections and frozen historical cohorts to measure alignment between detector-proxy and annotation-backed detector/tracker scores. Explicitly distinguish historical confirmation from a fresh untouched test; avoid document/label leakage, use identical support and coverage.
- Frozen raw labels may be used only for evaluation as appropriate. No model-generated or AI-reviewed label is independent human truth. Tesla camera/pose and identity metrics remain unvalidated without human labels and independent drive splits.
- Produce a bounded, actionable human annotation and new-drive holdout protocol. A blocked scientific gate does not negate technical completion. Do not create invented labels.
- Decision: quantify agreement/disagreement with reference, report denominators and failure cases; define what proxy can and cannot support.

##### B — Resolve motion-forecasting uncertainty
- Train causal regime/uncertainty-aware candidate only on original retained nuScenes training cohort; development selection and frozen choice before historical confirmation; no tune-on-confirmation or new independent test claim.
- Compare hold/constant-velocity and standard/gated KF and robust candidate where features exist. Match labeled anchors, report displacement vs absolute position errors, motion-group errors, tails and scene-level denominators. Test coordinate consistency only where it is physically supportable; Tesla pixel proxy remains diagnostic. Do not promote if candidate loses key baselines; a negative result is acceptable.
- Save executable protocol, input hashes, model/configuration, per-anchor results, summaries and figures.

##### C — Can we reduce real computational cost without sacrificing quality?
- Freeze 4/6/8 Hz fixed and causal adaptive policy, avoiding oracle dense detection/masks for skipped frames. Define policy from past states and cheap current image evidence only. Development tuning/selection and separate previously inspected comparison groups (not independent Tesla holdout).
- Report same-frame dense reference agreement, coverage, unmatched predictions, common support center residual and tail. Pragmatic proxy success criterion: <=2 percentage point agreement loss relative to D8 baseline on fixed matched evaluation frames with reduced measurement calls, plus actual controlled full-pipeline latency/throughput savings where feasible. Report possible stale tracks, timing scope/warm-up/hardware and actual scheduling.
- No proxy conflation with true accuracy; no inference-cost claim from cached replay alone. If no candidate meets criterion, close the optimization as a negative result; do not keep tuning arbitrarily.

##### Closure criteria
1. Every eligible workstream has immutable frozen protocol, completed/blocked receipt, actual denominators, replay and/or reference integrity checks, plots and underlying tabular evidence, and a clear result (including negative result).
2. Independently verify all new summary/protocol hashes and prior audited aggregate receipts; document any discrepancy rather than silently repair scientific definitions.
3. A promotion decision is distinct from technical/research closure. No new untouched Tesla drive split, verified human labels, or metric calibration implies NO_PROMOTION. We may close Phase 10 as a rigorous research study with such limitations explicitly documented; do not promise validated road performance.
4. Stop arbitrary new experiment generation after these questions are resolved to the extent supported by available reference/data. Compile final report outline, quantitative results, negative findings and residual gaps for Michael to review and study. No PDF or public publication during this campaign unless specifically requested.

##### Workload controls
One GPU lane reserved for cadence; CPU validation/forecast low-priority bounded workers, conservative thread limits, independent unique run directories. At preflight C: ~133 GiB free, WSL 15 GiB available, RTX 2080 SUPER 8 GiB with ~2.2 GiB used by desktop. Preserve >=85 GiB disk reserve; no unrelated downloads or private export. No destructive overwriting. Root consolidates project log and completion receipt.

</details>


**Supporting historical record:** [phase10_final_research_disposition.md](../../V2/phase10_final_research_disposition.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: phase10_final_research_disposition.md</summary>

##### Phase 10 — final research closure disposition (2026-12-18, Central)

**Decision: close the bounded Phase 10 research campaign; NO_PROMOTION.** All three authorized workstreams and the additional causal Tesla-coordinate diagnostic have verified computational receipts. This closes the research questions to the extent the retained evidence supports; it is not a road-readiness or independently validated Tesla performance claim. PDF/public release remains deferred for Michael's review.

##### A — Measurement truth
Historical nuScenes camera-projected official eligible references: 58 scenes/seven logs, 2,327 keyframes; 1,152 common odd frames with 4,901 reference boxes and 4,143 proxy boxes. D2/D1/D0.5/D0.5 age2.25 detector-proxy agreement 81.63/41.95/22.57/27.42%; official projected-reference recall 44.91/26.95/14.87/18.36%. Dense detector reference recall 49.07%; joint D2/dense misses 2,306/4,901 (47.05%).

These results expose correlated misses and proxy optimism; historical projected 3D labels are not independent Tesla 2D annotations. The 270 primary box and 60 primary mask slots, 54 secondary box and 12 secondary mask slots remain pending; 365 additional stills unlabeled. A completed the diagnostic and prepared the human reference protocol, not Tesla truth validation.

Evidence: Phase10_Closure_ReferenceValidation_v1, human_reference_completion_protocol.md, closure_reference_receipt.json.

##### B — Motion forecasting
Metric-space candidate selection frozen before historical confirmation. 3,370 eligible anchors across 56 historical nuScenes scenes/seven logs; 3-second pooled FDE (m): hold 3.779, standard KF 7.182, old gated KF 4.110, new robust gate 4.045, CV-HGB 2.850, LSTM 2.711.

New-minus-old gated KF difference -0.066 m, seven-log bootstrap interval [-0.204,+0.119] m; candidate loses stronger baselines and all five predeclared Phase 7 gates. v1 failed historical arithmetic replay; v2 faithfully restored float32 baseline, not new training/tuning. Preserve v1 and v2; no new promotion.

Tesla causal coordinate diagnostic v1 processed all 73 clips but failed only during final JSON receipt serialization (NumPy int64 for clips_candidate_worse). v2 changes two lines only: output folder and integer conversion at receipt generation. 73 clips scanned, 21,748 common 2-second anchors, 15,952 with valid 1-second causal transform chain, 15,941 matched (63 contributing clips); 11 excluded for insufficient past history.

127,528 archived replay values checked, max difference 0 px. All six experimental CSV/PNG outputs byte-identical between v1 and v2. Pooled 2s detector-proxy FDE (px): M0 raw robust 2s 21.734; M8 robust 2s 21.956; M8 KF 42.132; M8 restored KF 27.885; M8 raw robust 1s 20.635; coordinate robust 1s 23.677.

New coordinate method beats both tested KF controls but loses simpler raw history robust control by 3.042 px; worsens 54/63 clip means against that control. Cached masks/time history and development detector targets are not true motion/pose or calibrated metric forecast accuracy. No adoption or further tuning. Evidence: Phase10_Closure_Forecast_v2, Phase10_Closure_Forecast_TeslaCoordinate_v1 (failed receipt retained) and _v2 (verified).

##### C — Computational efficiency
73 clips, 34,929 total nominal 8 Hz samples; 8 calibration clips/3,825 samples freeze grayscale motion threshold 5.087760416666667. 65 remaining development clips, 31,104 samples and 147,612 dense-reference boxes. D8=92.3143% agreement; D6=89.9107% (-2.4036pp), D4=86.8459% (-5.4684pp), adaptive 4→8=90.0408% (-2.2735pp). Measurement calls reduced 25.03%, 49.96%, 29.10% respectively.

Four deterministic eval clips, 2 repeats x 48 timed samples per arm with 8 warmup; 32 runs, 1,536 timed samples, 1,792 rows including warmup. D8/D6/D4/adaptive mean latency 128.252/122.272/117.006/120.979 ms, scoped savings 0/4.66/8.77/5.67%. D8 segmentation plus relative-depth averages 100.658 ms (78.49% of scoped baseline).

Real synchronized timing, RTX 2080 SUPER CUDA; excludes camera compensation, forecast, matching/audit, export, visualization and full deployment context. No candidate passes frozen <=2pp agreement-loss plus savings gate. Retain D8 reference, stop arbitrary cadence optimization. Evidence: Phase10_Closure_AdaptiveCadence_v1; source phase10_adaptive_cadence.py.

##### Integrity and retention
Root post-interruption audit: 416 successful checks including re-verification of 39 baseline files + 1 audit receipt, 46 new aggregate receipt artifact hashes (11 A + 16 B metric + 9 B Tesla + 10 C), 6 byte-identical B reproduction outputs, 73 C cue hashes, 73 replay marker hashes, 146 per-clip replay file hashes, and 32 timing-block integrity snapshots (each row additionally exactly reconciled to independently hashed aggregate timing_frames.csv).

Timing-block snapshot hashes are not pre-existing expected references; row equality is the independent check. All 1,792 timing rows and counts reconciled. Aggregate closure receipt and CSV: Phase10_FinalClosure_20261218/aggregate_closure_receipt.json and final_integrity_checks.csv (SHA-256 91bf9586818d0fc481352bb4c22fadcd120c6d537dda96f458307f877460a651). Audit source phase10_closure_final_audit.py.

Prior blocked monitor status preserved in closure_status_pre_repair.json. Source and original baseline frozen; no destructive overwrites. Preserve raw footage, per-anchor/per-frame tables, receipts, models, scripts, plots and run logs. Local repo changes are not committed.

##### Report and study outline (not a new PDF)
1. Original Phase 10 A–N timeline and motivation: intake/coverage, lanes, relative depth, calibration/motion feasibility, tracking/forecast, aligned decoder and temporal robustness, blind human-reference packet, detector propagation. Keep lettered historical phases distinct from the three final workstreams.
2. Post-checkpoint dataset scale-up and independent evaluation boundary: all-camera intake, chronological development cohorts, frame manifests, original pilot and expanded caches; explain no untouched Tesla drive split.
3. Post-pilot research: LK/ORB/SIFT motion and low-frequency stress tests, mixed measurement/state rates, Kalman/forecast coordinate diagnostics; include successes, negative results, comparable support and denominators.
4. Final workstream A: proxy versus projected reference, shared misses, label status and future independent reference protocol.
5. Final workstream B: coordinate frames, causal estimators, original metric-space baselines, learned models, paired error distributions, Tesla pixel diagnostic and its reproduction repair.
6. Final workstream C: fixed and causal adaptive detector cadence, frozen criterion, proxy tradeoffs, live compute profile, bottlenecks and negative decision.
7. Final audit, reproducibility, what was learned, limits, explicit NO_PROMOTION and next-phase research options. Include per-clip plots/PNG and linked raw CSV run locations in report; retain videos outside PDF.

##### Open scientific questions, not additional Phase 10 parameter sweeps
Independent Tesla human annotation/identity and geometry/pose reference with a sealed drive holdout; calibrated metric trajectory accuracy; broader timings and segmentation/depth optimization without accuracy loss. These require new reference evidence or a separate research scope. They are not solved by more tuning on the same 73 development clips. No deployment, publication or PDF generation authorized by this closeout.

</details>


**Supporting historical record:** [Phase10_Closure_ReferenceValidation_v1__human_reference_completion_protocol.md](History/Recovered_Notes/Phase10_Closure_ReferenceValidation_v1__human_reference_completion_protocol.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Closure_ReferenceValidation_v1__human_reference_completion_protocol.md</summary>

﻿# Phase 10 closure — independent human-reference completion protocol

Status at audit: TECHNICAL PROXY DIAGNOSTIC COMPLETE; TESLA GROUND TRUTH BLOCKED. Do not describe the existing footage or human template as independently validated. This is an operational handoff, not evidence of future completion.

##### Existing frozen inputs and role separation

- Source root: [LOCAL_ARCHIVE]\Downloads\DriveScene_Phase10_Footage\Phase10_Expanded_Evidence\10M_blind_benchmark_v1
- Provide annotators only annotator_package (raw frames and their assigned templates) and its README.txt; keep private_key, predictions, ledgers, proxy scores, cohort assignments, prior review queues and outputs private to the evaluation coordinator.
- 30 sequences, nine raw 2-Hz frames each = 270 primary box/ID frames; mask subset = 60. Secondary reviewer independently labels 6 of those sequences = 54 box/ID frames; secondary mask subset = 12. Total human assignments: 324 frame reviews and 72 masks across two people; unique source frames remain 270 and masks remain 60. Existing audit: all 284 manifest files match; all assignments pending; no verified reviews.
- Need two distinct genuinely independent humans. Neither may use AI labels, overlays, each other's work, or source identifiers; both work from copies rather than changing the frozen package. Keep labels and footage local unless the owner explicitly decides otherwise. Source captures may already have been inspected in earlier phases; the 10M package is blind to predictions but is not an untouched generalization test.
- Reviewers complete primary/secondary boxes.csv, frame_status.csv, masks.csv, and attestation template with the actual reviewer's information; the owner must verify identity and provenance. Do not invent signatures, names, or evidence of independence.

##### Gate A: reviewer qualification and annotation integrity

1. Start on the shared 6 sequences (54 frames and 12 masks per human) as a linked ID task, not disjoint individual images. Work independently. Use README rubric: visible extent, original pixels, 6 road-user classes, unknown/ignore when ambiguous, persistent IDs only while independently resolvable. Use masks 0 background, 1 visible drivable surface, 2 visible lane marking, 255 ignore, same image dimensions lossless indexed PNG; lane takes precedence. No AI or future position hallucinations.
2. Explicit COMPLETE/UNREVIEWABLE box & mask statuses; COMPLETE with zero boxes is intentionally empty, PENDING is not negative evidence. Unreviewable or ignored entries must have reasons; every assigned frame must have a reviewed disposition. Track IDs only within sequence, mark uncertain links rather than forcing them.
3. Preserve original submissions before reading any disagreements. Validate raw hashes/dimensions, file references, coverage, key uniqueness, finite and bounded coordinates, category, ID consistency, reason fields, mask encoding/shape/class values, status and attestation completeness. Reject unsupported automated or unverifiable human provenance (owner verification required).
4. Independently compare the shared complete frames: same-class deterministic maximal-cardinality one-to-one matches at IoU >= 0.5, maximum total IoU tie-break; report both unmatched counts, matched overlap distribution and class breakdown; compare jointly matched temporal identity continuity, count uncertain links separately. Report masks per-class IoU on mutually non-ignore pixels; empty union undefined. No aggregate point estimate hides denominator, ignored rate, or sequence spread. Investigate disagreement rather than infer truth from agreement; adjudicator records reasons, retains both raw reviews and creates separate adjudicated version. Do not use model output to adjudicate. If rubric misunderstandings are material, revise rubric and relabel affected reviews independently before acceptance, then freeze the version; never use later model scores to determine whether labels pass.
5. Primary reviewer finishes remaining 24 sequences (216 box/ID frames and 48 masks). Preserve both initial submissions as read-only snapshots; record rubric version, hashes, provenance, adjudication and exclusions. No unverified labels enter scoring. Report number of eligible, ignored, unreviewable, empty and missing frames per cohort, not just object totals.

##### Gate B: scoring this development benchmark

- Before joining key, freeze final pipeline commit, weights, settings (tracker and expiry in seconds, cadence, forecast, timestamps, taxonomy), output format and matching rules. No post-score retuning or cherry-picking. Preserve match ledgers.
- On agreed taxonomy, evaluate detection/track precision and recall, IDF1, ID switches/fragments and continuity on adjudicated identities; separate unknown/ignore and report coverage. Evaluate forecast only on jointly reference-verified continuity and actual target-time anchors; count missing predictions and eligible coverage separately instead of reporting survivor-only error. Keep pixel-normalized motion errors by motion category and horizon separate from unverified metric depth.
- Evaluate lane/surface masks at labeled frames using class IoU and jointly non-ignore pixels; summarize empty unions as undefined rather than 1 or 0. Compare dense proxy agreement to independently labeled score and count objects missed by both, proxy-only matches and truth-only matches on identical frames. Evaluate per-drive/split/cohort with blocked uncertainty intervals, not as IID frames.
- Existing 365 isolated stills from 73 clips are also unlabeled. Use as a separate optional spatial detection/mask review, not for temporal ID or forecasting. Previous review queues are overlapping, not additive sample size.
- This benchmark can validate aspects of the inspected development distribution only. It does not establish metric depth, ego pose, camera calibration, road permission or road readiness.

##### Gate C: independent Tesla confirmation (new data required)

Proposed collection target for a first confirmatory tranche (design choice, not a statistical power claim): at least 12 genuinely independent future normal drives and at least 24 short sequences; preserve an untouched confirmation split separated at drive/day/log level from all existing development and chronology groups.

Diverse normal conditions (lighting, scene type, road geometry, congestion) are coverage targets, not an instruction to drive in hazardous conditions. Do not engineer dangerous events or repurpose duplicate images/drives to meet quotas. Rare conditions can remain unsupported where unavailable; disclose them. Use passive existing recording and local private handling, minimizing unnecessary location metadata.

Before any model inference or inspection of its scores on those drives: define eligibility and random seed/raw-only sampling method, freeze source manifests with hashes and timestamp lineage, select sequence boundaries and drive strata with no model-based selection, freeze evaluation behavior and acceptance tolerances justified by use case, and reserve confirmation with zero training/tuning/access to scores.

Replace unverifiable contamination with genuinely novel data and report shortages; do not silently substitute prior reviewed footage. Acquire independent labels by the same rubric and independent dual-review QC. If confidence intervals are too wide for the preregistered decision, collect more independent drives under the same protocol, only using a predeclared rule, rather than running arbitrary parameter sweeps.

##### Closure recommendation

Technical closure is defensible for reference-proxy diagnosis (not absolute performance or safety). The historical nuScenes validation is a labeled *domain-transfer diagnostic*: the observed dense-proxy levels are NOT truth levels; substantial objects are missed by both dense detector and tracker, and sparse cadence losses differ in magnitude on proxy and projected GT. Do not call it new holdout or transfer its absolute numbers into Tesla.

The labeled historical BDD/nuScenes evaluations remain useful as prior diagnostics, not novel Tesla confirmation. Scientific Tesla closure requires Gates A/B and genuinely independent Gate C; metric depth/pose needs separate calibrated reference instrumentation. No available experiment substitutes for missing ground truth.

If the owner elects to finish the phase without those data, the report must explicitly retain TESLA_TRUTH_BLOCKED and not claim verified autonomy or road readiness.

</details>


**Supporting historical record:** [Phase10_FinalClosure_20261218__log_entry.md](History/Recovered_Notes/Phase10_FinalClosure_20261218__log_entry.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_FinalClosure_20261218__log_entry.md</summary>

##### 2026-12-18 — Final Phase 10 research closure campaign (owner GO)
Michael explicitly authorized the three remaining workstreams and delegated research. See final closure protocol (original reference: `phase10_final_closure_plan.md`; not resolved in this repository). Independent reference/proxy validation, causal forecast candidates, and measured/cached cadence efficiency are separate bounded workstreams.

Original baseline and post-pilot artifacts remain frozen, no new PDF or promotion, no invented Tesla reference truth. Preflight 133 GiB free, GPU desktop-only ~2.2/8 GiB in use, WSL 15 GiB available; one GPU lane for cadence, conservative CPU jobs, 85 GiB free reserve. Computational completion and scientific validation remain separate; negative findings are valid closure results. Results pending.

</details>


**Supporting historical record:** [Phase10_FinalClosure_20261218__log_progress_AB.md](History/Recovered_Notes/Phase10_FinalClosure_20261218__log_progress_AB.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_FinalClosure_20261218__log_progress_AB.md</summary>

##### 2026-12-18 — Final closure campaign progress: reference and metric forecast completed; adaptive cadence and one causal Tesla diagnostic running

Baseline integrity: 39/39 named aggregate receipt/output hash comparisons pass, frozen closure plan SHA 7c37d31afb89882e043d75134894f734301235dafea27991355cd77601472251; local closure root Phase10_FinalClosure_20261218 and reproducible baseline audit source. Prior raw/per-clip audits retained.

A — Phase10_Closure_ReferenceValidation_v1 COMPLETE_REFERENCE_PROXY_DIAGNOSTIC_TESLA_TRUTH_BLOCKED. 58 historical nuScenes confirmation scenes in seven log groups, 2,327 keyframes. Frozen same YOLO/appearance setup, projected official eligible annotation references, not an independent fresh cohort or Tesla annotation. Common 1,152 odd frames contain 4,901 GT and 4,143 detector-proxy boxes.

D2/D1/D0.5/D0.5 age2.25 agreement 81.63/41.95/22.57/27.42%, GT recall 44.91/26.95/14.87/18.36%. Dense detector recall 49.07%; D2 and dense detector both miss 2,306/4,901 (47.05%). D2 1,101 predictions matching proxy only vs 149 truth only; proxy directional diagnostic, not calibrated truth.

Annotation readiness verified: 270 primary box slots, 60 mask slots, 54 secondary box slots and 12 mask slots PENDING; 365 still images UNLABELED, historical queues unchanged. All 11 named output hashes independently PASS. Human annotation and independent Tesla drives still explicit scientific blocker. Separate human_reference_completion_protocol.md and closure_reference_receipt.json retained locally.

B — First Phase10_Closure_Forecast_v1 stopped at exact historical gated-KF development baseline reconstruction gate (no historical confirmation read). Preserved failed artifacts. Original float32 sequence feature arithmetic differs from float64 reconstruction by up to ~3.01e-7, changing tree splits; exact source feature expression reproduces 7.520802745637091 m historical development baseline.

Separate versioned Phase10_Closure_Forecast_v2 completed; models byte-identical to v1 per worker audit; only historical baseline replay implementation/provenance corrected. Trained causal robust gate and regime-conditioned convex mixture on original training, selected robust gate by dev macro FDE before historical confirmation. 3,370 supported historic confirmation anchors/56 scenes/seven logs (out of 5,889 complete query windows).

3s pooled displacement FDE hold 3.779m, standard KF 7.182, raw CV LS 9.453, robust median 9.270, old gated KF 4.110, new robust gate 4.045, prior CV-HGB 2.850, prior LSTM 2.711. New gate vs old delta -0.066m cluster-log bootstrap interval [-.204,+.119], worse than prior learned models and hold pooled; all 5 predefined prior Phase7 performance gates fail on dev and historical confirmation. Regime classifier weak slow-motion recall.

16/16 output hashes independently PASS. Negative research result; no promotion, no further arbitrary metric tuning, no untouched test claim. Metric nuScenes roundtrip coordinate consistency verified.

One bounded, predeclared causal Tesla diagnostic subsequently approved: warp past centers to anchor frame using accepted historical 1s chain, estimate robust velocity, restore past estimated camera velocity, compare matched M0 robust/prior M8 restored KF on identical raw detector proxies. No future warp or post-result tuning. Tesla proxy-only, not true metric accuracy.

C — Phase10_Closure_AdaptiveCadence_v1 launched, frozen 4/6/8 Hz plus causal gray-image-motion-triggered 4→8 Hz policy, M0 replay to avoid dense mask oracle; clip-specific cache SHA/PTS verification.

8 raw calibration-group clips freeze threshold before scoring other 65 development clips; actual scoped decoded-input model compute benchmark four deterministic evaluation clips, 2 repeats, 48 timed samples with warmup per arm; report scoped latency and proxy agreement, not independent Tesla accuracy. Predeclared gate agreement loss <=2pp versus dense D8 plus reduced detector calls and measured speedup. Running, not yet evaluated or complete.

No new PDF and NO_PROMOTION remain.

</details>


**Supporting historical record:** [Phase10_Research_Forecast_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_Forecast_v1__research_log_entry.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_Forecast_v1__research_log_entry.md</summary>

##### 2026-12-18 — Additional Phase 10 research: matched forecasts and motion-method sweep (owner GO)
Read-only campaign audit: A intake = 420 unique camera files, 15,653,360,080 bytes, 105 front candidates; 30 prior-window clips, 73 eligible development clips, 2 review-required. E versioned repair receipt and completed progress PASS: 73/73 eligible additional clips, 34,929 sampled frames, no blocked clips. Three provisional chronology groups only, no sealed Tesla split or true identity/pose/depth labels.

The original A-N and A-E campaign artifacts remain intact and no prior work was rerun. Original C/E blockers were repaired in their versioned sibling destinations; original top-level status is historical, not a current scientific disposition.

New run Phase10_Research_Forecast_v1 (separate Windows evidence folder) COMPLETE: cache-only exact common-support paired forecast test, source src/v2/phase10_post_campaign_forecast_ablation.py, SHA 7a8c7e9c20891385a7813b80c38ea97ac60dd6fb54fcaa38b9e5c1d11aa5fc02.

All 73 clips, 598,480 baseline CP/CV ADE/FDE values replayed exactly (max residual difference 0 px), 149,356 baseline and 146,262 CA variant-anchor-horizon rows, all result hashes independently verified. CP/CV/KF/robust plus anchored constant acceleration and fixed 25% CA blend tested on identical supported detector-proxy targets.

At 2 s, matched CA cohort 21,428 anchors per variant across 66 clips: without GMC mean FDE CP 24.51, CV 22.15, KF 24.57, robust 20.20, CA 47.68, blend 23.74 px; with GMC CP 24.51, CV 22.38, KF 41.11, robust 20.40, CA 48.29, blend 23.70 px. Matched baseline (21,748 per variant, 66 clips) KF no/with GMC 25.49/42.31 px; robust 21.58/21.86 px. No promotion, real physical motion accuracy, or independent generalization claim.

CSVs, frozen protocol, source, run log, summary, matched rows, coverage, PNG and plotting script retained under Phase10_Research_Forecast_v1. CA extrapolation was worse in this setup; mismatch does not in isolation establish why GMC/KF degrades.

New run Phase10_Research_Motion_v1 launched after synthetic affine check/compile. Source src/v2/phase10_post_campaign_motion_ablation.py, SHA 006760b331c8bea0981a77f60df3a908885c081330f2b954737a150b33cb1f07. 73 clips x 8 fixed 2Hz endpoints x 3 nested frame gaps, LK vs reciprocal ORB under fixed RANSAC thresholds 1/2/4 half-res pixels, identical spatially disjoint LK held-out correspondence proxy, same quality gates.

All selected decoded frame hashes checked against cache; 5 raw blind local annotation frames per clip, 365 planned (unlabeled, not human truth), private mapping separate. One CPU worker, no GPU or new model fitting; no private data export. Motion results pending completion/receipt audit.

</details>


**Supporting historical record:** [Phase10_Research_FullCoverage_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_FullCoverage_v1__research_log_entry.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_FullCoverage_v1__research_log_entry.md</summary>

Full accessible front-camera coverage continuation launched as Phase10_Research_FullCoverage_v1, independent controller SHA 1455a25873dc3ddac73ee31187927c8f7ebb37668bc6e2c7425922475b814329. Audited original E input/model hashes, 73 prior completed candidate roster, and all 105 front candidate IDs; distinct remaining 32 = 30 earlier windowed clips plus 2 short-review clips (13.7166s and 11.2511s), no overlap with original new-development roster.

Frozen existing GPU script SHA 53bc81bc2be3316ecb80b55192b754dbaf12b14522c4ed3cd6c5419e7ec193c9 unchanged, 8Hz sequential samples (2Hz nested), maximum 60s per clip, 2h deadline, one GPU lane protected by campaign lock, reserve 80GiB. Controller checked ongoing child and first candidate processing; completion pending. These are coverage-extension results, not a new untouched evaluation. No private data upload or deletion.

</details>


**Supporting historical record:** [Phase10_Research_Kalman_v1__research_completion_log.md](History/Recovered_Notes/Phase10_Research_Kalman_v1__research_completion_log.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_Kalman_v1__research_completion_log.md</summary>

##### 2026-12-18 — Post-campaign research completion audit
All three previously launched jobs COMPLETE and verified. FullCoverage continuation 32/32 clips, 14,545 frames, zero exclusions/blocked; combined with E_repair 73/73, 34,929 frames = all 105 front-camera clips, 49,474 sampled frames under capped 60s/8Hz protocol. Result and protocol match completion receipt. No independently sealed drive test; 30 prior-window and 2 short candidates remain distinct from original 73 development cohort.

Kalman diagnostics 73/73, 34,929 frames, 298,712 frozen KF residual numeric values exactly reproduced (maximum discrepancy 0), 252,420 fixed-association state/covariance checks, maximum discrepancy 0.

On 15,952 matched 2s anchors/63 clips with valid past 1s affine chain, M8 original 42.2432 px, anchored causal background-motion restoration 28.0057 px (33.7% smaller residual), M0 26.2928 px; improvement persists in complete replay, still 6.5% worse than M0 on same eligible cohort. On all 21,748 matched 2s anchors, M8 original 42.3139 px, Q4 40.3025 px, M0 25.4866 px; Q tuning alone not sufficient.

One-at-a-time fixed-association R/GMC covariance variants also fail to close gap. Noncausal future-affine oracle on its own matched support is only diagnostic. This supports coordinate-mismatch hypothesis but does not establish independent physical trajectory accuracy. No promotion.

SIFT technical COMPLETE 73/73, 1752 original pairs, 5256 setting rows. At gap4 (~2Hz) threshold2 half-res px, acceptance: LK 345/584, ORB 441/584, SIFT 345/584. On 298 common accepted pairs with >=15 held-out LK points, mean pair-median residual LK .946, ORB 1.122, SIFT 1.124 full-res px. SIFT does not clearly improve this proxy on tested configurations; held-out LK-derived points may favor LK.

Final summaries, all 73 per-clip hashes on both research diagnostics, and full coverage receipt independently verified. PNG comparison figures and plotting/verification script saved in respective research outputs. Original baseline, independent annotation blocker, and NO_PROMOTION maintained. Next decision: independent-reference validation before using any correction in a frozen production pipeline.

</details>


**Supporting historical record:** [Phase10_Research_Kalman_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_Kalman_v1__research_log_entry.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_Kalman_v1__research_log_entry.md</summary>

##### 2026-12-18 — Kalman regression root-cause investigation and SIFT follow-up (owner GO)
Matched two-second baseline failure audit: 21,748 anchors, 66 clips, 51 near-duplicate clusters, three provisional chronology groups. M0/M8 KF mean FDE 25.4866/42.3139 px; paired mean delta +16.8273 px, median paired delta +0.01775 px, 62.70% worse, 35.24% worse by >5px, p90 delta +66.0014 px, p99 +216.2857 px. Equal-direction regression at clip means 56/66 worse; all three chronology groups worse.

Original detector proxy and association limitations apply. Raw matched CSV, clip/group summaries, PNG and audit script saved in Phase10_Research_Kalman_v1.

Coordinate hypothesis from source audit: the M8 KF receives estimated inter-frame affine warps before temporal updates; subsequent forecast simply extrapolates compensated state velocity in raw moving-image coordinates, without a future ego-motion estimate. This may explain regression but cannot be assumed causal.

Frozen new exact-replay protocol src/v2/phase10_kalman_diagnostic.py SHA 4668eedbe2d7ea976689d34bbf8c3d7b9fca962f94129f343b4356f41cf8a395: all 73 earlier development clips, exact sequential pixels, PTS, GMC acceptance and track assignments, stored KF residual replays; anchored-vs-filtered origin, past 0.5/1s affine chain restoration, fixed-association Q multipliers .25/4, R .5/2, GMC injected covariance .0/4.

Noncausal future-affine warp is explicitly an oracle diagnostic, not deployable algorithm. New script compiled, synthetic translation and covariance check passed. First 10 complete clips had 9912 exact stored residual value checks and no residual discrepancy, fixed association baseline replay also exact in inspected receipts.

First 11 completed clip pilot snapshot 670 common 2s anchors; 560 with valid past 1s affine chain M0/M8/camera-restored anchored M8 mean residuals 40.834/70.345/47.233 px. Large preliminary improvement relative to M8 but no win against M0 and no promotion. No tuning on historical confirmation; cohort development-only and proxy target.

Full replay continues, separate per-clip immutable checkpoints; one low-priority CPU worker, max three-hour deadline.

SIFT follow-up launched in separate Phase10_Research_SIFT_v1 using src/v2/phase10_sift_followup.py SHA 60ffc9dc0766d4fd9ce419843625580e59e717bd91c65cde1a432ff96aeeB8A1, same 1752 selected pairs, exact retained spatially disjoint holdout LK correspondences and identical actor-mask source partition, mutual SIFT L2 ratio .75 with same half-res RANSAC thresholds 1/2/4, same gates.

Evaluate common three-method support; gate acceptance and pair residuals separate. Synthetic shift test and compile passed; first two clips complete, remaining running. LightGlue/Kornia unavailable locally, no unapproved dependency/model downloads. Future SIFT metric is LK-derived and may favor LK; not independent pose truth. 2h deadline, one low-priority CPU worker. Original models/campaign and sources unchanged.

FullCoverage GPU run remains separately active. No private footage exported or model promoted.

</details>


**Supporting historical record:** [Phase10_Research_Motion_v1__annotation_review_protocol.md](History/Recovered_Notes/Phase10_Research_Motion_v1__annotation_review_protocol.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_Motion_v1__annotation_review_protocol.md</summary>

##### Phase 10 expanded blind annotation packet — review protocol

The 365 planned frames are a frozen systematic sample of 73 already-development clips. This is an expansion of label coverage, NOT a new independent holdout. Keep the frame-to-clip source key private and separate from the reviewer.

1. Review image_id PNGs in manifest order without model overlays, model predictions, or experimental outcomes. Do not mark labels verified merely because a model suggested them.
2. Label visible road users with class, tight visible 2D bounding box, occlusion/truncation indicator, and ambiguity flag. Keep empty frames and unknown objects explicit rather than dropping them.
3. Lane/drivable annotations require a separate written class policy consistent with DriveScene's target rasterizer; do not equate shoulders with drivable lanes. Record ambiguous boundaries instead of forcing labels.
4. Double-label a fixed subset of at least 20% before evaluating model agreement: select by SHA-256 of image_id in ascending order. Check class agreement, IoU and lane-mask overlap; independently adjudicate disagreements. The 365 images remain unlabeled until a human reviews them.
5. Track identity cannot be verified from isolated still frames; use the earlier Phase 10M sequence packet for IDF1 and identity-switch evaluation. Do not infer metric depth, speed or ego pose from these labels.
6. Freeze the final human-labeled ledger and hash before measuring detector precision/recall or segmentation IoU; report all denominator and uncertainty decisions, per provisional drive group and per clip.

</details>


**Supporting historical record:** [Phase10_Research_Motion_v1__research_log_completion.md](History/Recovered_Notes/Phase10_Research_Motion_v1__research_log_completion.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: Phase10_Research_Motion_v1__research_log_completion.md</summary>

Motion method sweep technical COMPLETE and audited: 73/73 clips, 1,752 selected frame pairs, 10,512 method/threshold rows, 365 exact-sequential-source blind PNG frames (unlabeled; private key separated). All six output hashes verified independently and 365 PNG files counted.

At gap 4 (~2Hz), 2px half-res threshold, ORB acceptance 441/584 (75.5%) vs LK 345/584 (59.1%); on 331 common accepted pairs with >=15 held-out LK correspondences, mean pair-median residual ORB 1.605 vs LK 1.272 full-res px.

Threshold coverage and accuracy proxy trade off; compare on strict all-six common support (302/272/246 pairs by gap 1/2/4) to expose conditional-selection effect; at gap4, threshold2, strict common cohort LK 0.361 and ORB 0.387 px. The held-out correspondences are LK-derived and may favor LK, so no genuine pose-quality claim or algorithm promotion.

Separate cross_threshold_common_support.csv, Figure_P10_motion_parameter_sweep.png, plotting source and annotation_review_protocol.md retained. The prepared stills require independent human review; no verified labels or track-level identity truth were produced. Remaining 32 clip inference still running as separate campaign.

</details>


Full local-note provenance: [Recovered_Notes_Index.md](History/Recovered_Notes_Index.md).


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase10_intake_milestone.md](../../V2/phase10_intake_milestone.md) — first recovered revision [cd857bbc](https://github.com/HiHammy/DriveScene_V2/commit/cd857bbc945b46214b7e777b77287d29c3f27013).
- [phase10_F_scientific_disposition.md](../../V2/phase10_F_scientific_disposition.md) — first recovered revision [bc29d0d0](https://github.com/HiHammy/DriveScene_V2/commit/bc29d0d0b7735b42fdd2160e8b77cb14dc2dcd10).
- [phase10_expanded_research_plan.md](../../V2/phase10_expanded_research_plan.md) — first recovered revision [16019c9e](https://github.com/HiHammy/DriveScene_V2/commit/16019c9e724bcfb3f92a6551ced74a21f2ae1aa0).
- [phase10_G_calibration_feasibility_protocol.md](../../V2/phase10_G_calibration_feasibility_protocol.md) — first recovered revision [22e8830a](https://github.com/HiHammy/DriveScene_V2/commit/22e8830aeda540537dfe43527537f4c4a982f4ea).
- [phase10_G_calibration_feasibility_disposition.md](../../V2/phase10_G_calibration_feasibility_disposition.md) — first recovered revision [073fca37](https://github.com/HiHammy/DriveScene_V2/commit/073fca37684074a3b7d3e39e7bc9ff5c04509f05).
- [phase10_H_relative_temporal_protocol.md](../../V2/phase10_H_relative_temporal_protocol.md) — first recovered revision [3c2d0b6c](https://github.com/HiHammy/DriveScene_V2/commit/3c2d0b6c9581eb3bf22ab3710d01bbe939a6aa1e).
- [phase10_H_relative_temporal_disposition.md](../../V2/phase10_H_relative_temporal_disposition.md) — first recovered revision [770aa4c1](https://github.com/HiHammy/DriveScene_V2/commit/770aa4c141eee975f090282e4d0ec1d6b06fd648).
- [phase10_I_motion_protocol.md](../../V2/phase10_I_motion_protocol.md) — first recovered revision [2dc5bff5](https://github.com/HiHammy/DriveScene_V2/commit/2dc5bff5328234bd5963a3534295d80a68d722b5).
- [phase10_I_motion_disposition.md](../../V2/phase10_I_motion_disposition.md) — first recovered revision [ec3e5622](https://github.com/HiHammy/DriveScene_V2/commit/ec3e56223822eeae27ff1c54c6368cc02231dad9).
- [phase10_J_tracking_design_handoff.md](../../V2/phase10_J_tracking_design_handoff.md) — first recovered revision [cc45b7c0](https://github.com/HiHammy/DriveScene_V2/commit/cc45b7c01447c63693c931f73d82b74620535b58).
- [phase10_J_tracking_protocol.md](../../V2/phase10_J_tracking_protocol.md) — first recovered revision [3a35ea80](https://github.com/HiHammy/DriveScene_V2/commit/3a35ea8082de7111afc7e28a309756b601b35e40).
- [phase10_J_tracking_disposition.md](../../V2/phase10_J_tracking_disposition.md) — first recovered revision [dfa21582](https://github.com/HiHammy/DriveScene_V2/commit/dfa21582bbd2cd34afa15c4988dc1f1d134ac635).
- [phase10_K_causal_forecast_protocol.md](../../V2/phase10_K_causal_forecast_protocol.md) — first recovered revision [2237b79c](https://github.com/HiHammy/DriveScene_V2/commit/2237b79c85e225b4a6dfeeb352c42f27b7dc9b92).
- [phase10_K_causal_forecast_disposition.md](../../V2/phase10_K_causal_forecast_disposition.md) — first recovered revision [d8e00668](https://github.com/HiHammy/DriveScene_V2/commit/d8e00668e4534d77cca901fa799c18fa5e2d15f5).
- [phase10_L_robustness_protocol.md](../../V2/phase10_L_robustness_protocol.md) — first recovered revision [25aac54b](https://github.com/HiHammy/DriveScene_V2/commit/25aac54bf0f7d8edcbed45ba838ea4276609c4cf).
- [phase10_L_decoder_alignment_protocol.md](../../V2/phase10_L_decoder_alignment_protocol.md) — first recovered revision [21cd117e](https://github.com/HiHammy/DriveScene_V2/commit/21cd117e194af80ac7f17e79e1846cb724589f4b).
- [phase10_L_sequential_cache_correction_protocol.md](../../V2/phase10_L_sequential_cache_correction_protocol.md) — first recovered revision [cac648b8](https://github.com/HiHammy/DriveScene_V2/commit/cac648b85da56196ff85b14eeeaa494adfbe3d64).
- [phase10_L_aligned_downstream_protocol.md](../../V2/phase10_L_aligned_downstream_protocol.md) — first recovered revision [a4a0735b](https://github.com/HiHammy/DriveScene_V2/commit/a4a0735be0d3501955686c4176da60c703831e36).
- [phase10_L_robustness_disposition.md](../../V2/phase10_L_robustness_disposition.md) — first recovered revision [b452f194](https://github.com/HiHammy/DriveScene_V2/commit/b452f19424065bd4fd88a3bbc892bda82b7265b2).
- [phase10_M_annotation_rubric.md](../../V2/phase10_M_annotation_rubric.md) — first recovered revision [571bde37](https://github.com/HiHammy/DriveScene_V2/commit/571bde374721c6a0edc52c4e5b8ce3ca065cde8b).
- [phase10_M_benchmark_disposition.md](../../V2/phase10_M_benchmark_disposition.md) — first recovered revision [da0f9043](https://github.com/HiHammy/DriveScene_V2/commit/da0f90430c8c20c96e0750568cb96680439956b4).
- [phase10_N_detector_propagation_protocol.md](../../V2/phase10_N_detector_propagation_protocol.md) — first recovered revision [6bf454f1](https://github.com/HiHammy/DriveScene_V2/commit/6bf454f111f97daf076c2da51f4a8498a30de060).
- [phase10_N_synthesis_protocol.md](../../V2/phase10_N_synthesis_protocol.md) — first recovered revision [8114be91](https://github.com/HiHammy/DriveScene_V2/commit/8114be91a149658e7a4b17bc78b891bfebed419a).
- [phase10_expanded_closeout.md](../../V2/phase10_expanded_closeout.md) — first recovered revision [a03de42f](https://github.com/HiHammy/DriveScene_V2/commit/a03de42f94a99b2d7c909eda71af6f35eef1cb19).
- [phase10_next_work_plan.md](../../V2/phase10_next_work_plan.md) — first recovered revision [d11c75db](https://github.com/HiHammy/DriveScene_V2/commit/d11c75db32e189ed7320276c8766eced13dd3c21).
- [phase10_post_pilot_decision_record.md](../../V2/phase10_post_pilot_decision_record.md) — first recovered revision [567e3069](https://github.com/HiHammy/DriveScene_V2/commit/567e3069a4b544316f5dec9fcca9ff8ab5642089).
- [phase10_campaign_launch_record.md](../../V2/phase10_campaign_launch_record.md) — first recovered revision [bc21eef6](https://github.com/HiHammy/DriveScene_V2/commit/bc21eef6dcd92b3fb92c01f9a49bc14533798f49).
- [phase10_final_closure_plan.md](../../V2/phase10_final_closure_plan.md) — local / archival record; exact initial revision not established.
- [phase10_final_research_disposition.md](../../V2/phase10_final_research_disposition.md) — local / archival record; exact initial revision not established.
- [Phase10_Closure_ReferenceValidation_v1__human_reference_completion_protocol.md](History/Recovered_Notes/Phase10_Closure_ReferenceValidation_v1__human_reference_completion_protocol.md) — local / archival record; exact initial revision not established.
- [Phase10_FinalClosure_20261218__log_entry.md](History/Recovered_Notes/Phase10_FinalClosure_20261218__log_entry.md) — local / archival record; exact initial revision not established.
- [Phase10_FinalClosure_20261218__log_progress_AB.md](History/Recovered_Notes/Phase10_FinalClosure_20261218__log_progress_AB.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_Forecast_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_Forecast_v1__research_log_entry.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_FullCoverage_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_FullCoverage_v1__research_log_entry.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_Kalman_v1__research_completion_log.md](History/Recovered_Notes/Phase10_Research_Kalman_v1__research_completion_log.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_Kalman_v1__research_log_entry.md](History/Recovered_Notes/Phase10_Research_Kalman_v1__research_log_entry.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_Motion_v1__annotation_review_protocol.md](History/Recovered_Notes/Phase10_Research_Motion_v1__annotation_review_protocol.md) — local / archival record; exact initial revision not established.
- [Phase10_Research_Motion_v1__research_log_completion.md](History/Recovered_Notes/Phase10_Research_Motion_v1__research_log_completion.md) — local / archival record; exact initial revision not established.

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
