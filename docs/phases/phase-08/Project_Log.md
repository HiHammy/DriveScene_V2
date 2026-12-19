# Phase 8 project journal — Uncertainty regions and conflict geometry

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Quantify forecast uncertainty with geometric regions and evaluate conflict proxies while separating coverage, area and reference support.

**Retrospective disposition.** Conditioned propagated ellipse was selected as a research candidate (development joint coverage 93.20%, area 18.76% smaller). The 113-scene transfer passed numeric uncertainty gates but reused previously exposed recording logs. No affirmative conflict-rule promotion.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase8_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-16 — records saved in Git


#### Preserve DriveScene V2 midpoint reproducibility package

Revision [205026fb](https://github.com/HiHammy/DriveScene_V2/commit/205026fb11247277d59860cb0e6a4cc6868206a9) · recorded 2026-12-16 00:10:31 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Initialize Phase8 roadmap and frozen input audit

Revision [8f09f324](https://github.com/HiHammy/DriveScene_V2/commit/8f09f324da847edc93e89776b56c4e57fa9edaa6) · recorded 2026-12-16 10:50:47 -0600.

**Implementation / configuration touched:** [phase8_initial_input_manifest.json](https://github.com/HiHammy/DriveScene_V2/blob/8f09f324da847edc93e89776b56c4e57fa9edaa6/configs/v2/phase8_initial_input_manifest.json).


**Saved journal entry — Phase 8 project log** ([source lines 3–3](../../V2/phase8_project_log.md#L3-L3); complete text matched).

2026-12-16: initiated Phase 8, read original assignment, recovered frozen Phase 6/7 interfaces, created separate phase8-work worktree and verified initial train/development sources. 8A input contract in progress; roadmap 8A–8H recorded. No confirmation labels accessed, no new training or evaluation yet. Existing unrelated Phase 7 untracked supplemental script left untouched.


**Supporting historical record:** [phase8_architecture_plan.md](../../V2/phase8_architecture_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/8f09f324da847edc93e89776b56c4e57fa9edaa6/docs/V2/phase8_architecture_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 8f09f324</summary>

##### Phase 8 — Uncertainty propagation, TTC and predicted path conflicts

Status: initiated 2026-12-16. Proposed research roadmap, not a frozen numerical acceptance protocol. No confirmation labels accessed for Phase 8 and no new model fitting. Source: V2 assignment sections 9, 11, 12 and build sequence, plus Phase 6/7 dispositions.

| Stage | Scope | Evidence / exit condition |
|---|---|---|
| 8A | Frozen input contract, causal eligibility, split and unit tests | Validate coordinate conventions, timestamps, model identity and hashes; enumerate reference-supported vs unsupported windows; metadata-only audit of available new recording logs before selecting final split. |
| 8B | Current-state uncertainty | Estimate empirical position and velocity uncertainty using causal predictors and OOF residuals; compare fixed-scale and feature-conditioned intervals; separate surface-to-center bias, velocity error and proxy uncertainty. Preserve missing/occluded uncertainty as a separate status; test growth with age, never silently fabricate metric points. |
| 8C | Future trajectory uncertainty | Use expanded CV-HGB as frozen research comparator; compare propagated covariance with empirical horizon-dependent residual radii/ellipses, including covariance cross-terms or explicit independence approximation. Calibrate separately, measure pointwise and simultaneous coverage, width/area and subgroup support. LSTM diagnostic only, not silently promoted. |
| 8D | Relative geometry and TTC | Implement constant-relative-velocity TTC only for defensible closing and footprint/corridor assumptions; distinguish radial proxy, footprint conflict time, non-closing and unknown; synthetic analytic tests plus supported real-data proxy error. No braking decisions. |
| 8E | Ego-corridor conflict | Causal projected ego path and explicitly assumed footprints, synchronized actor future positions; compare deterministic overlap to uncertainty-aware potential conflict/unknown. Observed future ego pose and reference labels used only for scoring, never forecast inputs. Separate corridor/path overlap from simultaneous physical contact. |
| 8F | Development comparison and uncertainty ablation | Fixed-vs-conditioned uncertainty, with-vs-without uncertainty gating, coverage/width tradeoffs, false/missed proxy conflicts and abstention; grouped recording-log diagnostics, no confirmation tuning. Freeze method, thresholds and acceptance gates before independent evaluation. |
| 8G | Independent confirmation and disposition | Seek new recording-log-disjoint cohort excluding all documented consumed test logs. If not available, explicitly report limited public-data evidence and reserve stronger ground-truth TTC/conflict evaluation for Phase 9 CARLA. Report point and log-cluster uncertainty, failures and support. |
| 8H | Technical review and closeout | Real camera and BEV overlays, uncertainty graphics, representative good/typical/poor clips, raw CSV/NPZ, scripts and provenance. Full in-chat review before separately approved PDF. No Phase 9 implementation without authorization. |

Baseline: expanded Phase 6 HGB propagated as CV-HGB is preferred research candidate, not a deployed runtime promotion. Prior LSTM failed frozen gates. Prior Phase 7 tests are consumed and may be used only as labeled historical diagnostic data, not fresh confirmation. Existing 194-scene train OOF and 19-scene development archives are usable for design; upstream exposure and OOF dependence prevent claiming strict independent conformal guarantees.

Any formal calibration claim requires a separate appropriate calibration cohort, with dependence addressed. Do not use future reference features or tune on held-out test. Numerical thresholds, corridor geometry and TTC definitions must be frozen before confirmation.

Assignment boundary: uncertainty/coverage rather than collision probability; Phase 9 evaluates exact simulator ground truth, false alarms, missed conflicts and alert timing. No safety-certified outputs or closed-loop controls.

8A first checkpoint: verified prior train and development archive input hashes and recorded frozen comparator source hashes. Worktree separate from Phase 7; upstream arrays remain read-only in Phase 7. Full eligibility, occlusion contract, feature/schema checks and new log audit remain to be completed.

</details>


#### Complete Phase8 AE exploratory uncertainty and conflict proxies

Revision [ed61f2de](https://github.com/HiHammy/DriveScene_V2/commit/ed61f2de196615e60ab5655c1f2674df89f8857e) · recorded 2026-12-16 15:06:25 -0600.

**Implementation / configuration touched:** [phase8_AE_finalize.py](https://github.com/HiHammy/DriveScene_V2/blob/ed61f2de196615e60ab5655c1f2674df89f8857e/src/v2/phase8_AE_finalize.py), [phase8_AE_run.py](https://github.com/HiHammy/DriveScene_V2/blob/ed61f2de196615e60ab5655c1f2674df89f8857e/src/v2/phase8_AE_run.py).


**Saved journal entry — Phase 8 project log** ([source lines 5–5](../../V2/phase8_project_log.md#L5-L5); complete text matched).

2026-12-16: 8A–8E exploratory experiments executed and verified; see phase8_AE_checkpoint.md. Negative result: broad envelopes generate excessive potential conflicts; no fresh confirmation cohort certified. Raw CSV/NPZ, seven figures, parameters and exact source hashes saved. 8F–8H not executed. No PDF.


**Supporting historical record:** [phase8_AE_checkpoint.md](../../V2/phase8_AE_checkpoint.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/ed61f2de196615e60ab5655c1f2674df89f8857e/docs/V2/phase8_AE_checkpoint.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at ed61f2de</summary>

##### Phase 8A–8E execution checkpoint (2026-12-16)

Completed exploratory A–E on the frozen Phase 6/7 training OOF and reused development data. The Phase 7 confirmation/test archives were not read for numerical evaluation. No 8F acceptance selection or 8G confirmation, no PDF or phase 9. Reproduction: ~/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8_AE_run.py followed by src/v2/phase8_AE_finalize.py. Both run within the separate phase8-work worktree.

Existing datasets, archives and models remain unchanged. Input hash list in results/v2/phase8_AE/input_hashes.json.

- 8A: verified all 19 frozen inputs; row-key joins, rotations, timestamp and feature-history checks, CV propagation reconstruction; train 29,764 velocity histories, 24,812 complete query windows, 15,238 complete label chains; dev 3,073 velocity histories, 2,568 complete query windows, 1,398 complete label chains. 8 fit logs, 4 calibration logs, 4 previously used development logs. OOF dependencies and repeated track windows preclude independent conformal or independent sample claims. Archived offsets are measured future evaluation timestamps, not inference features; max timing jitter ~0.216 s. Metadata all-mention conservative exclusion leaves 0 certified fresh logs. Allocation-only filter leaves 14 logs/113 scenes for further audit, not selected or certified; excluded inventories may contain protected prior validation or historical exposure.
- 8B: fixed position 90% radius 15.219 m, dev coverage 94.17%; range/history conditioned mean radius 12.501 m, coverage 93.48%. Fixed velocity 90% radius 4.635 m/s, dev coverage 89.92%; conditioned mean radius 4.377 m/s, 88.42%. Raw proxy 67.84% within radius on labeled dev, not a calibrated 90% interval. Surface-to-center bias fit local [-0.746,0.118] m; no bias correction. TTL20 exclusively; dev 1,327 emitted hypothesis rows excluded from fresh observed-metric inference. Same-track paired covariance trace median increase 4,8,12,16 m² across half-second age bins. This audits emitted proxy covariance, not true occluded state error or a calibrated age law. Synthetic age-growth plot explicitly illustrative.
- 8C: 90% simultaneous six-step coverage 93.56% empirical circle, 94.21% propagated ellipse (uncentered state second moment includes bias and position-velocity cross terms; no independent process-noise model). At nominal 3 s pointwise coverage 91.20% circle, 90.99% ellipse; pointwise fitting alone gives all-six coverage 88.91%/89.34%. Simultaneous circle radius at 3 s 25.77 m and mean ellipse area 1057.52 m², outer radius 34.08 m. Broad intervals are a negative engineering result. Quantiles, fit/calb counts, support and coverage CSV preserved; no method promoted.
- 8D: circle disk analytic tests passed; radius 2 m combined assumed geometry, 3 s horizon, constant relative motion, unknown distinct from non-entry. 1,727 dev reference-supported rows, 3 reference disk-entry proxy positives, 7 predictions: TP3 FP4 FN0. Both-positive near-term MAE 0.375 s over only 3 rows. Radial-vs-disk TP3 FP418 FN0; near-zero closing makes unrestricted radial MAE unstable; robust median and capped horizon error saved, not silently truncating raw TTC. Not actual collision TTC.
- 8E: causal constant-velocity ego; spatial swept path overlaps distinct from six time-matched disk proximity. Dev 1/1,398 proxy positives, nominal 3 predictions TP1 FP2; potential uncertainty circle 917 predictions TP1 FP916, ellipse outer-circle 1,057 predictions TP1 FP1056. No contained conflicts. Calibration circle potential TP14 FP5159 vs nominal TP11 FP25 FN3. Sparse and repeated proxy events mean no reliable sensitivity or precision generalization; no collision probability or safety assertion. Reference future only scores predictions, not actual future ego trajectory. 1,170 complete dev windows lack reference, plus 505 no-complete-query histories and 383 without velocity history. No missing truth is treated as negative. No new metric state made for stale/hypothesis rows.
- Seven PNGs including real-data BEV examples (not camera videos), CSV/NPZ, parameters, hashes, and per-row evidence retained. Camera overlays and clips are planned for 8H. No report PDF until explicit approval. 8F should stress test geometry, range-conditioned forecast error, width/coverage, event support and grouped diagnostics, and address metadata reservation before confirmation.

</details>


#### Preregister Phase8F development ablation and G gates

Revision [9ea5cd4c](https://github.com/HiHammy/DriveScene_V2/commit/9ea5cd4c7522fc8b61c2216547ee29f0f4bb0b70) · recorded 2026-12-16 15:08:25 -0600.

**Implementation / configuration touched:** [phase8F_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/9ea5cd4c7522fc8b61c2216547ee29f0f4bb0b70/configs/v2/phase8F_protocol.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Complete Phase8F ablation and freeze 8G with cohort blocker

Revision [e14f3c99](https://github.com/HiHammy/DriveScene_V2/commit/e14f3c99a9aed030bc370b95a8bb7291045099fd) · recorded 2026-12-16 15:11:25 -0600.

**Implementation / configuration touched:** [phase8G_frozen_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/e14f3c99a9aed030bc370b95a8bb7291045099fd/configs/v2/phase8G_frozen_protocol.json), [phase8F_finalize.py](https://github.com/HiHammy/DriveScene_V2/blob/e14f3c99a9aed030bc370b95a8bb7291045099fd/src/v2/phase8F_finalize.py), [phase8F_run.py](https://github.com/HiHammy/DriveScene_V2/blob/e14f3c99a9aed030bc370b95a8bb7291045099fd/src/v2/phase8F_run.py).


**Saved journal entry — Phase 8 project log** ([source lines 7–7](../../V2/phase8_project_log.md#L7-L7); complete text matched).

2026-12-16: 8F executed under precommitted development-only protocol. Conditioned propagated ellipse selected as uncertainty research candidate (93.20% joint coverage, 18.76% smaller area). Exact ellipse intersection improves geometry but 839 false positive proxies remain on dev; no conflict rule promoted. G frozen, blocked on zero genuinely fresh logs; all 14 candidate logs overlap protected official val and the Phase3 independent allocation.

No 8G labels accessed. See phase8_F_checkpoint.md.


**Supporting historical record:** [phase8_F_checkpoint.md](../../V2/phase8_F_checkpoint.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/e14f3c99a9aed030bc370b95a8bb7291045099fd/docs/V2/phase8_F_checkpoint.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at e14f3c99</summary>

##### Phase 8F — development-only ablation checkpoint and Phase 8G readiness

Executed 2026-12-16 on phase8-work. Protocol committed before run (9ea5cd4). Source inputs and previous A–E outputs verified. Frozen 8-fit-log / 4-calibration-log / 4-reused-development-log design unchanged. No Phase 8G test/confirmation access, no PDF, no new perception/trajectory training, no operational risk claim.

##### Uncertainty comparison at 90% simultaneous (all six query points)
| Method | Development coverage | Mean region area (m²) | Worst supported subgroup coverage | Passed preregistered improvement gates |
|---|---:|---:|---:|---|
| Fixed circle | 93.56% | 1513.15 | 80.14% | No |
| Fixed propagated ellipse | 94.21% | 743.12 | 87.80% | Reference |
| Conditioned circle | 90.70% | 1290.35 | 77.78% | No |
| Conditioned propagated ellipse | 93.20% | 603.68 | 88.89% | Yes |
| Conditioned empirical ellipse | 93.06% | 610.35 | 88.89% | Yes |

Chosen research comparator: conditioned propagated ellipse, minimum mean area among two gate-qualified candidates. Conditioning uses causal range bins [0–15,15–30,30–50,50+] m and history <4 vs >=4; second moments shrunk toward global state residual second moment with 100 pseudo-rows; position-velocity cross terms retained. No bias correction, no explicit independently estimated process-noise term.

Joint max score uses the frozen fit-log normalization and calibration-log empirical quantile. No formal independent conformal guarantees due to same-base OOF fit dependencies and repeated windows. 18.76% mean area improvement relative to fixed propagated ellipse at 1.00 percentage point lower coverage. Descriptive four-log cluster resampling interval 90.72–94.95%, minimum log 90.49%; only four logs, no inferential claim.

Candidate not promoted as deployment model.

##### Geometry ablation (2 m assumed combined disk, six archived query instants)
Numerically solve exact distance from the projected ego center to each covariance-shaped ellipse; compared with a circumscribing circle. Five analytic tests passed. Development 1398 supported windows, one positive in one unique actor track / one log, 1170 reference-unsupported complete windows:
- Nominal: TP 1, FP 2, FN 0.
- Fixed propagated ellipse outer disk: TP 1, FP 1056, FN 0; exact ellipse: TP 1, FP 889, FN 0.
- Chosen conditioned propagated ellipse outer disk: TP 1, FP 1033, FN 0; exact ellipse: TP 1, FP 839, FN 0. Reduces outer-circle errors 18.78%, remains 60.06% of reference negatives. Sufficient containment: TP 0, FP 0, FN 1; no guarantees from absence.
- Calibration: 8770 supported windows, 14 positives / 10 unique tracks / 4 logs; nominal TP11 FP25 FN3; selected exact TP14 FP4475 FN0. Rare proxy positives prevent affirmative conflict-rule selection. All methods, radii 1/2/3/4 m, group-by-log and per-window statuses preserved. Missing metric/history remains unknown; missing truth excludes scoring rather than implying negative. Future timestamps are an evaluation grid, not causal model features. No actual collision or braking claims.
- 90% current-state fixed vs conditioned ablation copied from A–E; no re-fit. The calibration-row CSVs contain all training archive rows with membership flags so source row order is retained; only calibration rows contribute to calibration results. Potential region intersection is ambiguity, not a warning probability or physical conflict.

##### G readiness and hard blocker
All 850 nuScenes train/validation scenes across 68 recording logs audited from scene metadata and project allocation manifests. The 14 superficially unallocated logs/113 scenes all overlap the protected official validation and Phase 3 independent allocation at recording-log level. No eligible new recording log remains under the frozen requirements; 1445 prior scene directory entries inspected by path only.

No new recording log selected, no confirmation labels opened, no numerical claim based on protected logs. Do not silently relax split or rerun old test as independent.

Frozen G protocol: configs/v2/phase8G_frozen_protocol.json and fitted_uncertainty_parameters.json. Confirm all-six >=88% aggregate, >=80% eligible supported subgroup (n>=100), area ratio <=0.90 vs fixed baseline, >=4 distinct fresh recording logs. Conflict sensitivity/precision promotion requires >=30 positive unique tracks across >=4 logs; otherwise descriptive only, no threshold changes after accessing confirmation.

This gate is necessary but not sufficient for physical risk validation. Acquire genuinely new labeled/log-disjoint data compatible with the input pipeline, or explicitly revise the G experiment as a limited cross-phase transfer check with prior perception exposure. Synthetic exact safety ground truth is separate Phase 9 work, not a replacement for independent real-world confirmation. Wait for user decision before G.

Files: results/v2/phase8_F, Windows Downloads/DriveScene_Phase8_Evidence/8F and compact docs/V2/phase8_F_evidence. Reproduce with ~/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8F_run.py. 8H visual review and PDF deferred.

</details>


#### Freeze all 113 scenes for Phase8G cross phase transfer

Revision [8c5f523c](https://github.com/HiHammy/DriveScene_V2/commit/8c5f523cc32b61625dbca2cd85250749fd94f000) · recorded 2026-12-16 15:25:05 -0600.

**Implementation / configuration touched:** [phase8G_transfer_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/configs/v2/phase8G_transfer_selection.json), [phase8G_transfer_split.json](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/configs/v2/phase8G_transfer_split.json), [cache_phase8G_transfer.py](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/cache_phase8G_transfer.py), [phase8G_transfer_data.py](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/phase8G_transfer_data.py), [phase8G_transfer_geometry.py](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/phase8G_transfer_geometry.py), [phase8G_transfer_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/phase8G_transfer_motion.py), [phase8G_transfer_replay.py](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/phase8G_transfer_replay.py), [phase8G_transfer_run.sh](https://github.com/HiHammy/DriveScene_V2/blob/8c5f523cc32b61625dbca2cd85250749fd94f000/src/v2/phase8G_transfer_run.sh).


**Saved journal entry — Phase 8 project log** ([source lines 9–9](../../V2/phase8_project_log.md#L9-L9); complete text matched).

2026-12-16: User authorized 8G cross-phase transfer and requested sufficient data size. All 113 candidate scenes, 14 logs, 4538 keyframes frozen by metadata before run. Earlier Phase3 validation recording-log exposure explicit; no strict end-to-end independent confirmation. No sample selection by labels, no model fit, no threshold changes.

Original 8G independence blocker remains documented; frozen comparator and gates preserved, assess descriptively.


#### Freeze transfer scoring wrappers before scoring

Revision [09ed2d24](https://github.com/HiHammy/DriveScene_V2/commit/09ed2d24b78b369f16d0085dd9defa703c63ec79) · recorded 2026-12-16 15:27:32 -0600.

**Implementation / configuration touched:** [phase8G_finalize.py](https://github.com/HiHammy/DriveScene_V2/blob/09ed2d24b78b369f16d0085dd9defa703c63ec79/src/v2/phase8G_finalize.py), [phase8G_predict.py](https://github.com/HiHammy/DriveScene_V2/blob/09ed2d24b78b369f16d0085dd9defa703c63ec79/src/v2/phase8G_predict.py), [phase8G_score.py](https://github.com/HiHammy/DriveScene_V2/blob/09ed2d24b78b369f16d0085dd9defa703c63ec79/src/v2/phase8G_score.py), [phase8G_score_when_ready.sh](https://github.com/HiHammy/DriveScene_V2/blob/09ed2d24b78b369f16d0085dd9defa703c63ec79/src/v2/phase8G_score_when_ready.sh).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Complete Phase8G large cross phase transfer diagnostic

Revision [9af2235b](https://github.com/HiHammy/DriveScene_V2/commit/9af2235b68e2d62a9809650bc127f76ec9572fc6) · recorded 2026-12-16 15:39:05 -0600.


**Saved journal entry — Phase 8 project log** ([source lines 11–11](../../V2/phase8_project_log.md#L11-L11); complete text matched).

8G transfer evaluation finished: 113 scenes, 14 logs, 4538 keyframes. 7892 reference-supported windows. Numeric uncertainty gates pass=True; no strict independent claim or affirmative conflict promotion. Full evidence in phase8_G_checkpoint.md. 8H pending.


**Supporting historical record:** [phase8_G_checkpoint.md](../../V2/phase8_G_checkpoint.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/9af2235b68e2d62a9809650bc127f76ec9572fc6/docs/V2/phase8_G_checkpoint.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 9af2235b</summary>

##### Phase 8G — frozen cross-phase transfer evaluation

All 113 eligible-for-transfer scenes across 14 logs and 4,538 CAM_FRONT keyframes processed, not a small pilot. Prior Phase3 validation recording-log exposure (all 14 logs) explicitly prevents strict end-to-end independent confirmation. No Phase6/7 train/development/test log overlap, no new fitting, no threshold changes, no replacement selection.

Original frozen independent protocol remains blocked and the separate transfer cohort was committed before label access. No actual collision or deployment claim.

##### Evidence
- 15,307 velocity histories, 9,605 velocity labels, 9,611 position labels.
- 12,937 complete six-query windows, 7,892 reference-supported, 5,045 without complete reference; 1,099 distinct scene/actor pairs with reference-supported windows.
- Frozen conditioned propagated ellipse coverage 93.03%, mean area 607.25 m²; fixed propagated ellipse coverage 94.17%, area 743.30 m²; ratio 0.8170. Worst supported group coverage 87.38%. Numeric uncertainty gates pass: True. See per-log counts and 14-log cluster bootstrap descriptive bounds.
- Frozen 2 m combined disk, time-matched conflict proxy: 20 positive windows, 11 unique positive scene/actor pairs across 8 logs. Nominal TP 11, FP 87, FN 9; exact region potential TP 20, FP 4413, FN 0. No affirmative conflict decision promoted. Potential is ambiguity, not probability; unmatched reference is excluded, not negative; stale and missing metric state remain unknown.
- Preserved TTL2 replay, causal Phase6 geometry, frozen HGB prediction, archived query times as evaluation grid, fixed causal ego projection, geometry ablations and TTC results. No vehicle-control action or physical true collision assessment.
- Gates:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "aggregate_coverage": true,
  "subgroup_coverage": true,
  "area_ratio": true,
  "log_count": true,
  "conflict_unique_track_support": false,
  "conflict_log_support": true,
  "strict_independence": false
}
```

</details>

- Full source/raw evidence in results/v2/phase8G_transfer_* and results/v2/phase8_G. Windows evidence folder Downloads/DriveScene_Phase8_Evidence/8G. Four generated PNGs plus CSV/NPZ, exact hash manifests. No PDF generated; 8H in-chat technical review and videos next.

</details>


#### Assemble Phase8H review equations and real scene video evidence

Revision [057711fe](https://github.com/HiHammy/DriveScene_V2/commit/057711fe6ce5a18c88f32a76a25bd0ebb088fece) · recorded 2026-12-16 15:53:06 -0600.

**Implementation / configuration touched:** [phase8H_review_assets.py](https://github.com/HiHammy/DriveScene_V2/blob/057711fe6ce5a18c88f32a76a25bd0ebb088fece/src/v2/phase8H_review_assets.py).


**Saved journal entry — Phase 8 project log** ([source lines 13–13](../../V2/phase8_project_log.md#L13-L13); complete text matched).

2026-12-16: Phase8H in-chat technical review draft and measured/illustrative assets assembled. Four selected transfer scenes, eight videos (paired camera-only and annotated), 159 byte-identical original camera keyframes, 23 figure PNGs and 12 equation PNGs. Full hashes and Windows mirror verified. See phase8_H_review_draft.md. PDF NOT created; awaiting user review/approval. No Phase9 work.


**Supporting historical record:** [phase8_H_review_draft.md](../../V2/phase8_H_review_draft.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/057711fe6ce5a18c88f32a76a25bd0ebb088fece/docs/V2/phase8_H_review_draft.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 057711fe</summary>

##### DriveScene V2 — Phase 8 technical review draft
Michael Arrant | https://github.com/HiHammy/DriveScene_V2

Status: technical review in chat and evidence assembled; awaiting approval for PDF. No PDF or Phase 9 work. This draft and the exact local evidence support a future LaTeX report. Not a vehicle-control or collision-probability certification.

##### Objective and architecture
Phases 2–5: camera perception, metric/surface geometry and actor tracking; Phases 6–7: frozen HGB metric velocity, constant-velocity trajectory prediction. Phase 8: current state error, future empirical uncertainty, TTC and time-matched ego-corridor proxy; 8F ablation and 8G transfer. No new perception or trajectory fitting.

##### 8A — Frozen input and eligibility
19 initial source hashes verified. 194 training scenes, 12 logs (8 fit / 4 calibration), 29,764 velocity histories and 24,812 complete six-query windows, 15,238 supported. 19 development scenes, 4 logs, 3,073 histories and 2,568 windows, 1,398 supported. 113 transfer scenes, 14 logs, 4,538 front-camera keyframes, 15,307 histories and 12,937 windows, 7,892 supported. Four allocations total 30 logs across fit/calibration/development/transfer.

Transfer has no Phase6/7 fit/dev/test log overlap but all logs overlap earlier Phase3 validation. No strict independent confirmation. Labels only for scoring; unavailable reference is not a negative label; archived timestamps serve as evaluation grid.

##### 8B — Current-state uncertainty
Signed local residuals: $e_p=Q^T(p_{ref}-\hat p)$ and $e_v=Q^T(v_{ref}-\hat v)$. Fit empirical fixed radius versus feature-conditioned scale $a_g=(N_g median(\|e_g\|)+100a_{global})/(N_g+100)$, with 0.01 floor, and calibration quantile $q_\alpha=Quantile_\alpha(\|e_i\|/a_g)$; $r_\alpha=a_gq_\alpha$. Fixed scale one; range bins 0–15, 15–30, 30–50, >=50 m; history <4 versus >=4. Empirical coverage, not formal independent conformal.
Dev at 90%: position fixed 94.17%, 15.219m, conditioned 93.48%, 12.501m; velocity fixed 89.92%, 4.635m/s, conditioned 88.42%, 4.377m/s. Transfer position fixed 94.09%, 15.22m, conditioned 91.48%, 12.80m; velocity fixed 91.00%, 4.635m/s, conditioned 89.91%, 4.455m/s. Raw surface-to-center error, not only sensor random noise; fit mean signed local position residual [-0.746,0.118] m; no bias correction.

Original raw proxy contained 67.84% of dev position error. TTL20 hypothesis 1327 dev and14613 train emitted rows not fresh observations; paired trace median +4/+8/+12/+16 m² in successive nominal 0.5 s age bins. Proxy trace does not establish hidden-actor error accuracy.

##### 8C — Future uncertainty propagation
CV prediction $\hat p(t)=\hat p_0+t\hat v$; local state residual $z=[e_p^T,e_v^T]^T$; empirical uncentered second moment $M=N^{-1}\sum z_iz_i^T+\epsilon I_4$, $A(t)=[I_2,tI_2]$, $M_t=A(t)M A(t)^T$. Expanded $M_t=M_{pp}+t(M_{pv}+M_{vp})+t^2M_{vv}$. Bias included in second moment, no independently estimated process-noise model.

Calibration uses $s_{ik}=\sqrt{e_{ik}^T M_{t_k}^{-1} e_{ik}}$, fit medians $a_k$, and $J_i=\max_{k=1..6}s_{ik}/a_k$; quantile $q_\alpha$ determines $S_k=(q_\alpha a_k)^2 M_{t_k}$; region $e^TS_k^{-1}e\le1$, area $\pi\sqrt{\det S_k}$. Empirical circles compare Euclidean norm instead of elliptical distance. Separate pointwise vs joint: on dev pointwise 90% at 3s circle 91.20%, ellipse 90.99%; all-six joint of pointwise bands 88.91% and 89.34%.

Joint 90% calibration yields 93.56% and 94.21% all-six, circle mean area 1513.15 and ellipse 743.12 m². Large uncertainty remains.

##### 8D — Relative TTC
$r=p_{actor}-p_{ego}$; $u=v_{actor}-v_{ego}$, radial closing $c=-r^Tu/\|r\|$, radial clearance TTC $(\|r\|-R)/c$ when positive closing. Disk entry from $\|r+ut\|^2=R^2$; $a=u^Tu,b=r^Tu,d=r^Tr-R^2$; for outside, moving, closing and nonnegative discriminant $t=d/(-b+\sqrt{b^2-ad})$. Current overlap 0, no entry infinity, unavailable NaN. R=2m assumed combined geometry, horizon 3s.

Dev reference-supported 1727, disk proxy 3 positives, nominal TP3 FP4 FN0; radial compared with disk TP3 FP418. Transfer 9605 supported, 22 reference disk entries, 12 unique actor pairs across 8 logs. Disk TP6 FP115 FN16 TN9468; radial vs disk TP13 FP1731 FN9 TN7852. Both within horizon disk MAE 0.407s only six jointly positive rows. Radial near-zero closing causes unbounded errors; clipped and conditional diagnostics retained.

No real contact labels.

##### 8E — Corridor proxy
Extrapolate ego via past pose difference and constant velocity. Spatial distance to swept ego segment differs from synchronized actor/ego separation. Nominal proxy positive if any of six distances <=2m. Potential intersection if distance from projected ego center to predicted uncertainty region <=2m. Outer-circle approximation conservative.

Exact ellipse distance using local axes and closest-point solve; sufficient containment bound center separation plus max semiaxis <=2m. Distinguish nominal hit, potential-only ambiguity, containment, clear within envelope and unknown. 8E dev 1 of1398 reference positives; nominal TP1 FP2; simultaneous empirical circle TP1 FP916; outer ellipse TP1 FP1056; no contained positives. Too few unique positive events.

##### 8F — Development ablations
Five methods at 90% joint: fixed circle 93.56% /1513.15m²; fixed propagated ellipse 94.21%/743.12m²; conditioned circle 90.70%/1290.35m²; conditioned propagated ellipse 93.20%/603.68m²; conditioned empirical ellipse 93.06%/610.35m². Conditional state moment $M_g=(\sum_{i\in g}z_i z_i^T+100M)/(N_g+100)$. Precommitted aggregate >=88%, supported subgroup >=80% (n>=100), area ratio <=0.90.

Two eligible methods, chosen conditioned propagated ellipse for smallest area, 18.76% reduction. Dev worst supported subgroup 88.89%; four-log descriptive interval 90.72–94.95%. Selected exact ellipse TP1 FP839 vs selected outer TP1 FP1033; nominal TP1 FP2. No affirmative conflict detector promoted.

##### 8G — Frozen cross-phase transfer
All 113 scenes, 14 recording logs, 4538 keyframes processed. 15,307 velocity histories, 9605 velocity and 9611 position labels, 12937 complete query windows, 7892 supported and 5045 unsupported, 1099 distinct reference-supported scene/actor pairs. Previous Phase3 recording-log exposure explicitly means transfer diagnostic, no end-to-end independent confirmation. No retuning.
Fixed circle joint 94.54% at 1513.15m²; fixed ellipse 94.17% at 743.30m²; selected ellipse 93.03% at 607.25m², 18.30% reduction. Selected 3s pointwise on joint band 95.21%, mean area 827.20m²; worst supported subgroup 87.38%, cluster-resampling descriptive interval 91.29–94.21%. All four numerical uncertainty gates passed; strict independence failed. 
20 positive time-matched proxy windows, 11 unique positive scene/actor pairs, 8 logs; support target 30 unique across >=4 logs not met. Nominal TP11 FP87 FN9 TN7785; exact selected TP20 FP4413 FN0 TN3459; outer selected TP20 FP5844 FN0 TN2028; containment TP0 FP0 FN20 TN7872. Exact region reduces outer FP about 24.5% but still flags 56.06% of reference-negative windows. Ambiguity is not a collision warning or probability.

Phase9 should validate actual footprint motion and synchronized contacts with simulator ground truth and scenario variation.

##### 8H — Real camera examples and documentation
Four descriptive frozen transfer cases (not randomly representative): scene-0221 frame23 actor3 nominal proxy true positive (min nominal .86m, area222.70m²); scene-0928 frame28 actor33 nominal miss, potential region positive (4.11m, 496.21m²); scene-1073 frame17 actor1 potential-only false flag (9.53m,225.63m²); scene-0969 frame10 actor14 clear within envelope reference-negative (35.57m, region clearance11.65m,842.45m²).

No future reference enters inference, camera frames paired with local BEV, 2fps nominal playback re-encoded keyframes, not native continuous sensor video or throughput.
23 figures (15 prior measured plus four conceptual and four actual camera/BEV panels), 12 equation PNGs, eight videos and 159 original keyframes; exact inventory and frame/video manifests. 241,160,023 bytes prior to draft text. Windows Downloads/DriveScene_Phase8_Evidence/8H_review. Raw inputs are already preserved in 8A-G folders. Figure PNGs, equation PNGs and review raw evidence kept locally; compact metadata and scripts in Git.

PDF not created pending user approval. In final PDF use professionally typeset LaTeX equations, vector where practical, not inline Word-style divisions.

</details>


#### Archive complete Phase8H equations and original camera feed stills

Revision [498c3d57](https://github.com/HiHammy/DriveScene_V2/commit/498c3d5727dc5edea0cef06b0b5926b1600b80c9) · recorded 2026-12-16 16:02:31 -0600.

**Implementation / configuration touched:** [phase8H_camera_formula_supplement.py](https://github.com/HiHammy/DriveScene_V2/blob/498c3d5727dc5edea0cef06b0b5926b1600b80c9/src/v2/phase8H_camera_formula_supplement.py).


**Saved journal entry — Phase 8 project log** ([source lines 15–15](../../V2/phase8_project_log.md#L15-L15); complete text matched).

Phase8H supplemental camera-only stills and full formula ledger archived and mirrored. 64 equations PNG+SVG+LaTeX (in addition to original 12 equation panels); original camera JPEG hashes verified. Existing 8 videos and 159 source frames retained. No report PDF.


#### Finalize

Revision [f690a0ca](https://github.com/HiHammy/DriveScene_V2/commit/f690a0caf14c991ad474b8134fb718c3be7216c7) · recorded 2026-12-16 21:12:57 -0600.

**Implementation / configuration touched:** [export_phase8_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/f690a0caf14c991ad474b8134fb718c3be7216c7/src/v2/export_phase8_study_guide.py).


**Saved journal entry — Phase 8 project log** ([source lines 17–17](../../V2/phase8_project_log.md#L17-L17); complete text matched).

2026-12-16: User approved final Phase 8 technical study guide. 8H reporting closeout complete: 68 pages, 64 actual vector LaTeX equations, all 32 figures, eight real camera stills (four original/overlay pairs), 19 native table placements. All 557 existing evidence files hash-verified on WSL and Windows. Eight original/annotated videos and 159 original keyframes retained.

PDF verified visually and programmatically, Windows mirror SHA-256 36a2ba5e950a2cbac26d28d37525adc74ffbb67805fb4c09ffbc20082f0f5dc7. See phase8_H_evidence/approved_guide. Strict fresh-log independence and collision proxy promotion remain blocked; research milestone closed, not a safety validation. No Phase 9 run.


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase8_architecture_plan.md](../../V2/phase8_architecture_plan.md) — first recovered revision [8f09f324](https://github.com/HiHammy/DriveScene_V2/commit/8f09f324da847edc93e89776b56c4e57fa9edaa6).
- [phase8_AE_checkpoint.md](../../V2/phase8_AE_checkpoint.md) — first recovered revision [ed61f2de](https://github.com/HiHammy/DriveScene_V2/commit/ed61f2de196615e60ab5655c1f2674df89f8857e).
- [phase8_F_checkpoint.md](../../V2/phase8_F_checkpoint.md) — first recovered revision [e14f3c99](https://github.com/HiHammy/DriveScene_V2/commit/e14f3c99a9aed030bc370b95a8bb7291045099fd).
- [phase8_G_checkpoint.md](../../V2/phase8_G_checkpoint.md) — first recovered revision [9af2235b](https://github.com/HiHammy/DriveScene_V2/commit/9af2235b68e2d62a9809650bc127f76ec9572fc6).
- [phase8_H_review_draft.md](../../V2/phase8_H_review_draft.md) — first recovered revision [057711fe](https://github.com/HiHammy/DriveScene_V2/commit/057711fe6ce5a18c88f32a76a25bd0ebb088fece).

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
