# Phase 5 project journal — Persistent world state

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Determine whether unobserved objects should persist as explicit hypotheses without treating predictions as fresh measurements.

**Retrospective disposition.** Frozen MLP relevance gate threshold 0.2 retained 1,401/1,505 supported held-out emissions (93.09%) and reduced annotation-absent plus unanchored emissions 27.68%. Cluster intervals crossed required gates; selection was provisional for research integration, not proof of calibrated or robust persistence.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase5_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-15 — records saved in Git


#### Start Phase 5 and record V3 research direction

Revision [f36e0c0c](https://github.com/HiHammy/DriveScene_V2/commit/f36e0c0c4f825a882f84d8d8b891e566dfc5deae) · recorded 2026-12-15 21:21:44 -0600.

**Implementation / configuration touched:** [phase5_frozen_split.json](https://github.com/HiHammy/DriveScene_V2/blob/f36e0c0c4f825a882f84d8d8b891e566dfc5deae/configs/v2/phase5_frozen_split.json).


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 3–3](../../V2/phase5_project_log.md#L3-L3); complete text matched).

2026-12-15: Michael authorized 5A through 5H dependent work. V3 research direction recorded separately. Started new phase5-work worktree from frozen Phase4 a946bdd. No Phase4 changes. Phase5-specific split frozen before implementation:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "train": {
    "scenes": 32,
    "logs": 8,
    "keyframes": 1281
  },
  "development": {
    "scenes": 19,
    "logs": 4,
    "keyframes": 768
  },
  "test": {
    "scenes": 25,
    "logs": 5,
    "keyframes": 1000
  },
  "pilot": {
    "scenes": 2,
    "logs": 1,
    "keyframes": 80
  }
}
```

</details>

. No new project-wide recording log available; fresh scene-level test drawn from prior-exposed logs, phase5 log-disjoint, no reuse of prior exact scenes per documented manifests. Do not claim full project independence.


**Supporting historical record:** [phase5_architecture_plan.md](../../V2/phase5_architecture_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/f36e0c0c4f825a882f84d8d8b891e566dfc5deae/docs/V2/phase5_architecture_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at f36e0c0c</summary>

##### Phase 5 A-H — persistent actor world state
Status: initial design, not selected architecture. No learned or generative world-model claim.

##### 5A: research and hypotheses
Classical fixed duration memory baseline, probabilistic filter/decay variant and optional learned memory. MOTR (https://arxiv.org/abs/2105.03247) propagates track queries; MO3TR (https://pubmed.ncbi.nlm.nih.gov/36215373/) uses spatial and temporal attention for tracking, including occlusion; BEVFormer (https://www.ecva.net/papers/eccv_2022/papers_ECCV/html/694_ECCV_2022_paper.php) recurrently fuses BEV history.

Initial abstract-level scan, not paper reproduction or novelty claim. These approaches motivate temporal state, but end-to-end replacements confound frozen upstream comparisons and increase compute.

Use DS-Track-A frozen single-view; no cross-camera global merges by default (4P duplicate invariant). Actor ID scene scoped. Maintain separate observed image-box state, observed surface location, filtered surface proxy, age, covariance, existence score and source. Do not treat surface as centroid, estimated size as footprint, or existence score as calibrated probability. No future measurements in current prediction.

Actual ego pose is supplied by dataset, not estimated online. Basic persistence propagation only, physical motion belongs to Phase6.

##### Gates
5B frozen Phase2/4 compact cache and identity replay parity, geometry; attach Phase1/3 frozen current-frame evidence as a distinct layer and retain provenance. 5C observed-only and fixed-TTL baselines with exact age. 5D stationary/global filtering with covariance growth, heuristic survival or calibrated probability only if measured; uncertainty-gated persistence.

5E separately investigate extent proxies and actor BEV overlays; no actor hypothesis overwrites observed free/occupied grid, mark disagreement. 5F controlled observation masking of 1/2/4/6 keyframes, natural gaps separately, whole-frame vs targeted actor mask clearly distinguished. Reacquisition measured on matched endpoints, persistence on supported gap reference, stale actor emission, unknown counts and localization error proxy.

Compare against frozen tracker: Phase4 already retains internal state through 2 s. 5G conditional GRU/learned experiment only if evidence supports a bounded target; no force-fit. 5H select on dev then freeze; execute new test once; independently audit and preserve raw outputs, plots, scripts and actual examples. No post-test tuning.

##### Split and resources
configs/v2/phase5_frozen_split.json. Prior 4P train caches reused for initial train/dev; new test scenes not previously observed per manifest audit but logs previously exposed in wider V2, no claim of truly new logs. Official validation and mini logs excluded from test. Phase5 train/dev/test logs mutually disjoint.

Compact per-actor/per-frame CSV/NPY/JSON; no duplicate dataset or dense maps at scale, preserve representative grids and original artifacts. Proposed incremental 3-5 GB cap, check before scaling. User authorized dependent 5A-H; explicit 30 min approval standard in project docs was lifted only for Phase4, so pause before new >30 min individual runs unless explicit approval covers that run.

##### Proposed decision criteria
Freeze quantitative gates after smoke evaluator sanity checks and before development model comparisons. Require improved supported missed-observation coverage at acceptable false-persistence cost, no duplicate IDs, no noncausal state, no significant observed localization degradation. Always report coverage, unknowns, denominator and errors, not only successes. Test is not for tuning.

</details>


#### Implement Phase 5 actor memory and freeze development protocol

Revision [4200ecc8](https://github.com/HiHammy/DriveScene_V2/commit/4200ecc8b4b140b29cdd9cba8a5d8a52609f63a8) · recorded 2026-12-15 21:25:20 -0600.

**Implementation / configuration touched:** [phase5_development_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/4200ecc8b4b140b29cdd9cba8a5d8a52609f63a8/configs/v2/phase5_development_protocol.json), [phase5_actor_development.py](https://github.com/HiHammy/DriveScene_V2/blob/4200ecc8b4b140b29cdd9cba8a5d8a52609f63a8/src/v2/phase5_actor_development.py), [phase5_actor_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/4200ecc8b4b140b29cdd9cba8a5d8a52609f63a8/src/v2/phase5_actor_pilot.py), [phase5_bev_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/4200ecc8b4b140b29cdd9cba8a5d8a52609f63a8/src/v2/phase5_bev_pilot.py).


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 5–5](../../V2/phase5_project_log.md#L5-L5); complete text matched).

Phase5 actor pilot 2 scenes/80 keyframes completed, 6 synthetic tests passed, DS-A parity exactly 123 saved raw-box outputs in previously exposed scene-0586 (engineering check only). Training-only residual proxy 4669 matched points. Natural gap TTL2 retained 41/43 projected anchored opportunities, 51 unsupported anchored and 105 unanchored hypotheses; adaptive 38/43,48 and72 respectively.

Pilot unsupported means absent from projected references, not verified false. Development protocol separates full sample annotation absence and out-of-projection and reports endpoint identity. No test. BEV pilot launched using frozen Phase1/2/3, independent layers. Development comparisons predeclared before opening development outcomes; no forced learned model.


#### Verify Phase 5 integrated BEV pilot

Revision [d333bfc1](https://github.com/HiHammy/DriveScene_V2/commit/d333bfc1281fdfbc2be1aede0b800dc12a6edb34) · recorded 2026-12-15 21:25:44 -0600.


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 7–7](../../V2/phase5_project_log.md#L7-L7); complete text matched).

Phase5B/E integrated pilot completed 80 frames with actual frozen SegFormer, metric depth and Phase3 grid; separate actor memory layer, all NPZ grid semantics reproduced and hashes verified.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "frames": 80,
  "layer_counts": {
    "observed": {
      "actor_points": 667,
      "cells": 664,
      "observed_free": 7,
      "observed_occupied": 354,
      "observed_unknown": 303,
      "reference_free": 10,
      "reference_occupied": 198,
      "reference_unknown": 456
    },
    "hypothesis": {
      "actor_points": 155,
      "cells": 155,
      "observed_free": 7,
      "observed_occupied": 20,
      "observed_unknown": 128,
      "reference_free": 9,
      "reference_occupied": 24,
      "reference_unknown": 122
    }
  },
  "grid_state_parity": true,
  "shard_hashes_verified": true,
  "scope": "Natural gap pilot. Actor point layers remain separate. Observed status means current 2D detection; metric_age_s is separate and point may be filtered or stale. Cell overlap, not dense occupancy truth. No new test."
}
```

</details>

. The actor point layer does not overwrite observed grid; no physical extent or calibrated existence claim. Development run underway. Test remains sealed.


#### Audit Phase 5 development persistence gates

Revision [735bbfd5](https://github.com/HiHammy/DriveScene_V2/commit/735bbfd5bcd4b0526a48b6ec86d9d911f1c27098) · recorded 2026-12-15 21:44:49 -0600.


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 9–9](../../V2/phase5_project_log.md#L9-L9); complete text matched).

Phase5D/F initial 19-scene development 768 frames, 7 variants, 5 scenarios completed in 163.7 s. All shard hashes verified, zero duplicate outputs or observed-ID/box parity differences. Across paired scenarios TTL2 1806/2115 support vs adaptive smooth 1443/2115 (79.9% retention), unknown/absent emissions reduced 48.68%, common observed surface-to-centroid mean 5.245 to 7.730 m (47.4% worse). No adaptive gate qualifies.

TTL1 fallback per preregistration; no final model selection or test. 5E pilot complete; extent and full persistent spatial evaluation still open. Endpoint counts at first resumed frame 75/87 reacquired, 61 same ID for one-frame mask; 66/75 and 52 same ID for two-frame mask; 0/55 and 0/43 immediate for 4/6, investigate confirmation delay over later frames.

5G bounded learned gating justified for coverage/selectivity tradeoff; no neural training yet. Preserve raw data and test seal. See development_gate_audit.json.


#### Predeclare Phase 5G learned causal persistence gate

Revision [a670b54c](https://github.com/HiHammy/DriveScene_V2/commit/a670b54c915f480ce2b585e75688b5a4d410a00e) · recorded 2026-12-15 21:46:01 -0600.

**Implementation / configuration touched:** [phase5_learned_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/a670b54c915f480ce2b585e75688b5a4d410a00e/configs/v2/phase5_learned_protocol.json).


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 11–11](../../V2/phase5_project_log.md#L11-L11); complete text matched).

5G authorized by continuation. Predeclared learned causal relevance gate (logistic, MLP, GRU), anchored reference labels only; unanchored excluded from supervised loss. Preserve raw observed metric outputs and frozen association; same promotion gates. Test sealed. Additional delayed endpoint and width/height proxy diagnostics planned. See phase5_learned_protocol.json.


#### Implement learned persistence and audit delayed recovery

Revision [fcab6ec4](https://github.com/HiHammy/DriveScene_V2/commit/fcab6ec4a96810a0ccb4a96f39b67a7c0aaf6d52) · recorded 2026-12-15 21:48:05 -0600.

**Implementation / configuration touched:** [phase5_extent_recovery_dev.py](https://github.com/HiHammy/DriveScene_V2/blob/fcab6ec4a96810a0ccb4a96f39b67a7c0aaf6d52/src/v2/phase5_extent_recovery_dev.py), [phase5_prepare_learned_train.py](https://github.com/HiHammy/DriveScene_V2/blob/fcab6ec4a96810a0ccb4a96f39b67a7c0aaf6d52/src/v2/phase5_prepare_learned_train.py), [phase5_train_learned_gate.py](https://github.com/HiHammy/DriveScene_V2/blob/fcab6ec4a96810a0ccb4a96f39b67a7c0aaf6d52/src/v2/phase5_train_learned_gate.py).


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 13–13](../../V2/phase5_project_log.md#L13-L13); complete text matched).

5E/F additional diagnostic completed: 1909 matched observed image-plane width/height proxies, not physical extent or BEV footprints. Delayed endpoint recovery, four-frame followup: 1-frame gap 77/87 matched,61 same ID; 2-frame 69/75 matched,52 same ID; 4-frame 41/55 matched,0 same ID; 6-frame 34/43 matched,0 same ID. Long gaps show confirmed detections recover with new IDs, not just delayed same-ID recovery.

5G train-only replay and chained classifier training launched on user computer. Logistic/MLP/GRU filter existing TTL2 hypotheses; no changes to DS-A association. No test.


#### Freeze Phase 5G selected MLP before sealed test

Revision [1781a011](https://github.com/HiHammy/DriveScene_V2/commit/1781a011f9d685e024192e59e90cf12d508e153d) · recorded 2026-12-15 22:03:03 -0600.

**Implementation / configuration touched:** [phase5_frozen_test_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/1781a011f9d685e024192e59e90cf12d508e153d/configs/v2/phase5_frozen_test_selection.json), [cache_phase5_sealed_test.py](https://github.com/HiHammy/DriveScene_V2/blob/1781a011f9d685e024192e59e90cf12d508e153d/src/v2/cache_phase5_sealed_test.py), [phase5_bev_sealed_test.py](https://github.com/HiHammy/DriveScene_V2/blob/1781a011f9d685e024192e59e90cf12d508e153d/src/v2/phase5_bev_sealed_test.py), [phase5_evaluate_sealed_test.py](https://github.com/HiHammy/DriveScene_V2/blob/1781a011f9d685e024192e59e90cf12d508e153d/src/v2/phase5_evaluate_sealed_test.py).


**Saved journal entry — Phase 5  persistent world-state research log** ([source lines 15–15](../../V2/phase5_project_log.md#L15-L15); complete text matched).

5G completed: 32 training scenes, 7741 labeled and 6025 unanchored candidates; six fit logs 5393 labels, two internal validation logs 2348 labels. Development 3628 labels, 3708 unknown. Logistic/MLP/GRU AUC .89448/.92713/.93190. Six configurations passed; frozen MLP threshold .2 retains 1753/1806 (97.07%), reduces annotation-absent + unanchored 3778 to3001 (20.57%), out-of-projection 1752 to662; only a relevance proxy, uncalibrated.

Freeze test selection, source and checkpoint hashes before test access. Test 25 new exact scenes/1000 keyframes, 5 logs previously exposed elsewhere, log-disjoint within Phase5. No alternate threshold testing. Integrated test BEV natural-gap overlay separate from observed state. No Phase6.


#### Close Phase 5 with audited research disposition and evidence

Revision [eb89cf25](https://github.com/HiHammy/DriveScene_V2/commit/eb89cf25483324ff58a309427a39754735ff6c1f) · recorded 2026-12-15 22:21:35 -0600.

**Implementation / configuration touched:** [phase5_research_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/eb89cf25483324ff58a309427a39754735ff6c1f/configs/v2/phase5_research_disposition.json), [archive_phase5_closeout.py](https://github.com/HiHammy/DriveScene_V2/blob/eb89cf25483324ff58a309427a39754735ff6c1f/src/v2/archive_phase5_closeout.py), [audit_phase5_final.py](https://github.com/HiHammy/DriveScene_V2/blob/eb89cf25483324ff58a309427a39754735ff6c1f/src/v2/audit_phase5_final.py), [export_phase5_equations.py](https://github.com/HiHammy/DriveScene_V2/blob/eb89cf25483324ff58a309427a39754735ff6c1f/src/v2/export_phase5_equations.py), [export_phase5_review_graphics.py](https://github.com/HiHammy/DriveScene_V2/blob/eb89cf25483324ff58a309427a39754735ff6c1f/src/v2/export_phase5_review_graphics.py).


**Saved journal entry — Phase5H final research disposition** ([source lines 18–18](../../V2/phase5_project_log.md#L18-L18); complete text matched).

Frozen MLP relevance gate, threshold 0.2, passes held-out point-estimate criteria: 1401/1505 supported emissions retained (93.0897%), annotation absent plus unanchored emissions 2558 to1850 (27.6779% reduction), outside projection 1794 to672, AUC .911077, AP .887876. 25 scene-specific held-out scenes, 1000 keyframes, 5 previously exposed project logs. Bootstrap CIs retention [86.40,96.18]% and reduction [12.99,34.34]% cross required gates.

Select for research integration, not proven robust or calibrated. No alternative threshold testing. All observed 9129 outputs exact parity, zero duplicate per frame IDs; does not solve cross-track identity or long-gap reassignment. Audit 500 scene/scenario/variant packets, 5857 score decisions, 1500 hashed shard files, 1000 grids; consistency audit, not independent re-inference or ground-truth reconstruction.

BEV point layers separate from observed occupancy, 717 hypothesis cells, 108 ref occupied,12 ref free,597 unknown. No dense truth or persistent static free-space map claimed. Physical extent proxy not promoted. Original pilot/test BEV stills lateral axis display reversed; curated examples correct this without altering underlying data. No Phase6 implementation.


**Saved journal entry — Phase5H final research disposition** ([source lines 20–20](../../V2/phase5_project_log.md#L20-L20); complete text matched).

Windows evidence [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase5_Evidence

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "files": 2399,
  "bytes": 163516579,
  "sha256_verified": true,
  "scope": "Local Windows mirror, not independent off-device backup."
}
```

</details>

; review [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase5_Review_Graphics

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "files": 91,
  "bytes": 15411229,
  "sha256_verified": true,
  "scope": "Local Windows mirror, not independent off-device backup."
}
```

</details>

. Source cache references saved; source images, model checkpoints and reused Phase4 cache not duplicated. Off-device backup pending. Technical study guide PDF deferred to user review.


**Saved journal entry — Phase5H final research disposition** ([source lines 22–22](../../V2/phase5_project_log.md#L22-L22); complete text matched).

Git documentation CSV snapshots normalized CRLF to LF after successful archive; raw originals and verified Windows archive remain byte-identical and unchanged. Normalized documentation copies have identical parsed values. 6 CSVs normalized. Closeout metadata archive contains the pre-normalization log; this append is tracked separately.


#### Complete Phase 5 technical study guide

Revision [8370e71e](https://github.com/HiHammy/DriveScene_V2/commit/8370e71e0aeab5067b8b7ff5f3df37b2a8918a0b) · recorded 2026-12-15 22:26:56 -0600.

**Implementation / configuration touched:** [export_phase5_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/8370e71e0aeab5067b8b7ff5f3df37b2a8918a0b/src/v2/export_phase5_study_guide.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Revert "Complete Phase 5 technical study guide"

Revision [ab20b0ba](https://github.com/HiHammy/DriveScene_V2/commit/ab20b0baf82df71c888c9456d1f56cf5ee24be7b) · recorded 2026-12-15 22:28:15 -0600.

**Implementation / configuration touched:** `export_phase5_study_guide.py` (see revision diff; path not present in its resulting tree).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Restore user review first approval gate for Phase 5

Revision [6a0c746a](https://github.com/HiHammy/DriveScene_V2/commit/6a0c746a893abe4ab4930392349fbebe36903806) · recorded 2026-12-15 22:28:15 -0600.


**Saved journal entry — Phase5H final research disposition** ([source lines 24–24](../../V2/phase5_project_log.md#L24-L24); complete text matched).

2026-12-15: User rejected premature PDF creation because required review-first workflow was skipped. Guide and guide-specific output directories removed from WSL and Windows, tracked guide commit reverted. Original Phase5 experiments, measured plots, equations, camera frames, videos, raw tables, checkpoints and verified archives retained.

REQUIRED sequence: present comprehensive Phase5 technical narrative and visual figures directly in chat; user reviews/requests changes; save approved review visuals with raw source provenance; only after explicit approval generate study-guide PDF. Research experiments complete; technical review pending. No Phase6 started.


#### Preserve complete Phase 5 chat review before PDF approval

Revision [8500b3ba](https://github.com/HiHammy/DriveScene_V2/commit/8500b3ba41188e373757e4fc54080da171cb0234) · recorded 2026-12-15 22:41:39 -0600.

**Implementation / configuration touched:** [export_phase5_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/8500b3ba41188e373757e4fc54080da171cb0234/src/v2/export_phase5_chat_review.py), [finalize_phase5_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/8500b3ba41188e373757e4fc54080da171cb0234/src/v2/finalize_phase5_chat_review.py), [qa_phase5_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/8500b3ba41188e373757e4fc54080da171cb0234/src/v2/qa_phase5_chat_review.py).


**Saved journal entry — Phase5H final research disposition** ([source lines 26–26](../../V2/phase5_project_log.md#L26-L26); complete text matched).

2026-12-15: Chat review preservation complete; PDF NOT authorized. 105 required IDs: 29 numbered figures, 16 extra visuals including seven TTL settings, 13 tables, 26 equations, 10 actual camera assets, 11 original supplemental plots. Static content-matched redraws, not original chat pixels. Original 2399 evidence and 91 review files reverified; new collection 270 files, 14445273 bytes, SHA verified on both WSL and Windows.

Prior PDFs reopened (31,45,29,96 pages), full text extracted, sample pages inspected, format reference saved. PDF inclusion checklist must record every required ID and page before release. No Phase5 PDF or Phase6. Windows: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase5_Review_Graphics/chat_review_collection.


#### Complete approved Phase 5 guide with original camera photos

Revision [319b6859](https://github.com/HiHammy/DriveScene_V2/commit/319b6859d2f15a6e74c021b5df2c53f3216732d4) · recorded 2026-12-15 22:49:51 -0600.

**Implementation / configuration touched:** [export_phase5_approved_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/319b6859d2f15a6e74c021b5df2c53f3216732d4/src/v2/export_phase5_approved_study_guide.py).


**Saved journal entry — Phase5H final research disposition** ([source lines 28–28](../../V2/phase5_project_log.md#L28-L28); complete text matched).

2026-12-15: User explicitly authorized Phase 5 PDF after review, then requested raw non-synthetic nuScenes camera photographs alongside output overlays. Preserved nine additional byte-identical dataset source photos, SHA-256 checked against cached source hashes and original files, under raw_camera_examples; one original source photo already present.

Final approved guide: 87 pages, 114 verified inclusions (105 original approved items plus nine raw photos), 24147907 bytes, SHA256 a40194479888246ed467720c272a4787155dc5e519065ca4425e5af7897b02a2. Same Phase 3 renderer and Phases 1-4 layout conventions; all 87 actual PDF pages rasterized, contact sheets and selected enlarged pages inspected; no independent re-inference.

Each original visual included, even supplemental plots; page-index appendix and verified CSV. Original review collection and raw evidence unchanged. Windows path: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase5_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase5_Technical_Study_Guide.pdf. No Phase 6 work, no push; off-device backup remains outstanding.


### 2026-12-16 — records saved in Git


#### Preserve DriveScene V2 midpoint reproducibility package

Revision [205026fb](https://github.com/HiHammy/DriveScene_V2/commit/205026fb11247277d59860cb0e6a4cc6868206a9) · recorded 2026-12-16 00:10:31 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase5_architecture_plan.md](../../V2/phase5_architecture_plan.md) — first recovered revision [f36e0c0c](https://github.com/HiHammy/DriveScene_V2/commit/f36e0c0c4f825a882f84d8d8b891e566dfc5deae).

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
