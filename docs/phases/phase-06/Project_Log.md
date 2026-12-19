# Phase 6 project journal — Causal velocity and closing rate

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Estimate causal metric velocity and closing rate from noisy historical observations, comparing stationary, classical and learned estimators without future leakage.

**Retrospective disposition.** The pilot was misleading: all nonzero estimators lost to stationary on wider training. HGB L1 passed the four held-out point-estimate gates, but cluster intervals did not clear all primary criteria. Joint 6/7 scaling is separate from the original result.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase6_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-15 — records saved in Git


#### Start Phase 6 metric motion pilot

Revision [66f3aa67](https://github.com/HiHammy/DriveScene_V2/commit/66f3aa675afb186d5e0df97e0996250b7b360175) · recorded 2026-12-15 23:10:28 -0600.

**Implementation / configuration touched:** [phase6_pilot_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/66f3aa675afb186d5e0df97e0996250b7b360175/configs/v2/phase6_pilot_protocol.json).


**Saved journal entry — Phase 6 project log** ([source lines 3–3](../../V2/phase6_project_log.md#L3-L3); complete text matched).

Started from frozen Phase5 commit 319b685 in a separate worktree. User authorized Phase6 start and compact evidence retention. Initial pilot will use Phase5 training observations only. No final test accessed or Phase5 artifacts changed. See phase6_pilot_protocol.json.


**Supporting historical record:** [phase6_architecture_plan.md](../../V2/phase6_architecture_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/66f3aa675afb186d5e0df97e0996250b7b360175/docs/V2/phase6_architecture_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 66f3aa67</summary>

##### Phase 6 — Motion-state estimation

Assignment: estimate world-coordinate velocity and approach rate; handle ego motion.

6A: audit frozen Phase5 interfaces, sample/camera timestamps, reference and pose semantics; establish train-only smoke tests.
6B: compare zero-world-motion, finite differences, causal smoothing and constant-velocity state estimation; evaluate metric position/velocity coupling and reset rules.
6C: evaluate development candidates on common supported observed rows, separately report coverage, stationary/moving, range/class, identity contamination, and causal ego-relative approach. Calibrate tuning only on fit data.
6D: extend to missing measurements using prediction only; do not insert stale memory as independent observation. Quantify error versus age and covariance reliability. Compare observation loss scenarios.
6E: consider learned residual model only if development failures justify it; no mandatory neural architecture. Preserve fixed baselines.
6F: freeze selected candidate and gates, evaluate on previously unconsumed exact test scenes with log-disjoint Phase6 partitions. Audit saved outputs, report uncertainty and representative failures. No test tuning.
6G: archive compact numerical evidence and real image/video examples; comprehensive in-chat review with all visuals, save approved collection, only then PDF after explicit approval.

Global XY velocity is estimated from visible-surface measurements, not guaranteed physical centroids. Ego-relative projected longitudinal velocity and radial closing rate are different; use supplied ego pose and causal backward ego velocity. Do not claim TTC or future trajectories. Reference annotation velocity is finite-difference based and asynchronous with camera timestamps; quantify limitations. Separate development from sealed evaluation.

Keep Phase5 frozen.

</details>


#### Verify Phase 6 pilot and reserve new scene holdout

Revision [7059916a](https://github.com/HiHammy/DriveScene_V2/commit/7059916a0b173e565e2f8b9d21e9b8b6472ff336) · recorded 2026-12-15 23:12:03 -0600.

**Implementation / configuration touched:** [phase6_frozen_split.json](https://github.com/HiHammy/DriveScene_V2/blob/7059916a0b173e565e2f8b9d21e9b8b6472ff336/configs/v2/phase6_frozen_split.json), [phase6_motion_pilot.py](https://github.com/HiHammy/DriveScene_V2/blob/7059916a0b173e565e2f8b9d21e9b8b6472ff336/src/v2/phase6_motion_pilot.py).


**Saved journal entry — Phase 6 project log** ([source lines 5–5](../../V2/phase6_project_log.md#L5-L5); complete text matched).

Train-only pilot completed: 2 scenes, 80 keyframes, 670 current metric observations, 197 hypotheses excluded from measurement updates, 265 common reference-supported velocity comparisons. Five sanity tests passed. Camera/sample timestamp offset max 0.039883 s. Vector MAE stationary 2.6629, FD 5.7564, EMA 3.1041, WLS 3.4478, CV KF 2.5164 m/s; radial closing MAE 2.4776/5.5730/2.9560/3.2764/2.3332 m/s.

Small train pilot only, no claim of generalization. Reference is sample-time annotation center derivative, not exact instantaneous velocity. Frozen new exact-scene test split: 25 scenes across five logs disjoint from Phase6 train/dev, prior documented candidate count parity 232, no test scoring. Phase5 remains unchanged.


#### Archive Phase 6 full training baseline diagnostics

Revision [716965b1](https://github.com/HiHammy/DriveScene_V2/commit/716965b106f68bc0dc6bfd0da8508a88018f4039) · recorded 2026-12-15 23:12:38 -0600.


**Saved journal entry — Phase 6 project log** ([source lines 7–7](../../V2/phase6_project_log.md#L7-L7); complete text matched).

Full 32-scene training baseline replay completed on 1281 frames, 3454 common reference-supported velocity comparisons. No fit optimization. All nonzero candidate methods lose to stationary baseline on pooled mean vector error: zero 2.1170, FD 5.1569, EMA 3.7707, WLS 3.9897, CV-KF 3.1885 m/s. Pilot improvement does not generalize even to the wider training partition.

Speed/position-range/reference-continuity subgroup diagnostics saved; stationary prevalence, noisy surface geometry, identity switches, and process/measurement assumptions must be examined before selecting a model. No development or test scoring. Compact raw CSVs and exact source hashes retained in results/v2/phase6_motion_train; git stores summary snapshots.

Phase6 split has 1009 held-out frames, 25 new exact scenes, five logs disjoint within Phase6. No tuning on held-out results.


#### Freeze Phase 6 adaptive motion comparison protocol

Revision [9638c458](https://github.com/HiHammy/DriveScene_V2/commit/9638c45818eb12228eebc79b13cf803b71ddceea) · recorded 2026-12-15 23:14:22 -0600.

**Implementation / configuration touched:** [phase6_adaptive_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/9638c45818eb12228eebc79b13cf803b71ddceea/configs/v2/phase6_adaptive_protocol.json), [phase6_adaptive_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/9638c45818eb12228eebc79b13cf803b71ddceea/src/v2/phase6_adaptive_motion.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze diagnostic development comparison

Revision [7ac34739](https://github.com/HiHammy/DriveScene_V2/commit/7ac34739692acec37862c8e61563452a6e0b810a) · recorded 2026-12-15 23:15:15 -0600.

**Implementation / configuration touched:** [phase6_adaptive_frozen_train_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/7ac34739692acec37862c8e61563452a6e0b810a/configs/v2/phase6_adaptive_frozen_train_selection.json), [phase6_motion_development.py](https://github.com/HiHammy/DriveScene_V2/blob/7ac34739692acec37862c8e61563452a6e0b810a/src/v2/phase6_motion_development.py), [phase6_prepare_development.py](https://github.com/HiHammy/DriveScene_V2/blob/7ac34739692acec37862c8e61563452a6e0b810a/src/v2/phase6_prepare_development.py).


**Saved journal entry — Phase 6 project log** ([source lines 9–9](../../V2/phase6_project_log.md#L9-L9); complete text matched).

Adaptive train evaluation: 8 log-out-of-fold splits, AUC .77215. No candidate passes the predefined gates. Freeze diagnostic comparison of zero, CVKF, fixed scale .25 and learned gate .7, which achieves .53% pooled improvement over stationary on train only. No final-test access.


#### Preserve Phase 6 development and missing observation diagnostics

Revision [b659b919](https://github.com/HiHammy/DriveScene_V2/commit/b659b9190a8bd867f8de5905c2b803f1132d2edf) · recorded 2026-12-15 23:16:43 -0600.

**Implementation / configuration touched:** [phase6_gap_development.py](https://github.com/HiHammy/DriveScene_V2/blob/b659b9190a8bd867f8de5905c2b803f1132d2edf/src/v2/phase6_gap_development.py), [phase6_preserve_development.py](https://github.com/HiHammy/DriveScene_V2/blob/b659b9190a8bd867f8de5905c2b803f1132d2edf/src/v2/phase6_preserve_development.py).


**Saved journal entry — Phase 6 project log** ([source lines 11–11](../../V2/phase6_project_log.md#L11-L11); complete text matched).

Development diagnostics completed, frozen 19 scenes / 768 frames, 1727 common labeled velocity rows. Zero 3.22895, CVKF 3.00996, fixed .25 scale 2.99745, learned hard .7 2.65468 m/s vector MAE. Learned closing MAE 2.43502 vs zero 3.00980, AUC .83771. Learned pooled and stationary gates pass but moving error 6.65286 exceeds required 5.98932 (half of CVKF improvement); no adaptive candidate passes, no promotion.

Train-only learner is logistic, not neural. Phase6D diagnostic on 19 dev scenes, natural and masked gaps: 7336 hypotheses, 6178 with velocity history, 1656 projected-supported common hypotheses (199 natural, 1457 masked), 14437 genuine metric updates; no hypothesis treated as measurement. Hold 6.12140 m, CV raw anchor 6.03251, .25 scaled CV 5.84357 mean surface-to-centroid error, 4.54% reduction for scaled versus hold.

Not a final test or promoted predictor. Covariance proxy computed from KF is not calibrated nor a covariance of raw-anchored position. Next investigate image-plane temporal cues, ego compensated bearing and depth stability using training only; development already consumed, keep frozen Phase6 test untouched. Raw per-row predictions, model, source hashes and compact inventory retained. No PDF.


#### Freeze causal geometry regression protocol

Revision [7a521c22](https://github.com/HiHammy/DriveScene_V2/commit/7a521c22ea63f3abb94966b01d08afac20716265) · recorded 2026-12-15 23:26:04 -0600.

**Implementation / configuration touched:** [phase6_geometry_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/7a521c22ea63f3abb94966b01d08afac20716265/configs/v2/phase6_geometry_protocol.json), [phase6_geometry_motion.py](https://github.com/HiHammy/DriveScene_V2/blob/7a521c22ea63f3abb94966b01d08afac20716265/src/v2/phase6_geometry_motion.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze geometry model before development

Revision [d8a29c04](https://github.com/HiHammy/DriveScene_V2/commit/d8a29c0432d220fa2cb172ed4cd32bbad9010a64) · recorded 2026-12-15 23:26:55 -0600.

**Implementation / configuration touched:** [phase6_geometry_train_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/d8a29c0432d220fa2cb172ed4cd32bbad9010a64/configs/v2/phase6_geometry_train_selection.json), [phase6_freeze_geometry_protocol.py](https://github.com/HiHammy/DriveScene_V2/blob/d8a29c0432d220fa2cb172ed4cd32bbad9010a64/src/v2/phase6_freeze_geometry_protocol.py), [phase6_prepare_test_runners.py](https://github.com/HiHammy/DriveScene_V2/blob/d8a29c0432d220fa2cb172ed4cd32bbad9010a64/src/v2/phase6_prepare_test_runners.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze Phase 6 geometry estimator and sealed test

Revision [5624c9c2](https://github.com/HiHammy/DriveScene_V2/commit/5624c9c21bc36bc291785703e3e9518658ef8a4e) · recorded 2026-12-15 23:27:41 -0600.

**Implementation / configuration touched:** [phase6_frozen_test_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/5624c9c21bc36bc291785703e3e9518658ef8a4e/configs/v2/phase6_frozen_test_selection.json), [cache_phase6_sealed_test.py](https://github.com/HiHammy/DriveScene_V2/blob/5624c9c21bc36bc291785703e3e9518658ef8a4e/src/v2/cache_phase6_sealed_test.py), [phase6_gap_test.py](https://github.com/HiHammy/DriveScene_V2/blob/5624c9c21bc36bc291785703e3e9518658ef8a4e/src/v2/phase6_gap_test.py), [phase6_motion_test.py](https://github.com/HiHammy/DriveScene_V2/blob/5624c9c21bc36bc291785703e3e9518658ef8a4e/src/v2/phase6_motion_test.py), [phase6_replay_test.py](https://github.com/HiHammy/DriveScene_V2/blob/5624c9c21bc36bc291785703e3e9518658ef8a4e/src/v2/phase6_replay_test.py).


**Saved journal entry — Phase 6 project log** ([source lines 13–13](../../V2/phase6_project_log.md#L13-L13); complete text matched).

6E geometry regressors: 46 causal features; eight log-out-of-fold train, four estimators. ExtraTrees and HGB absolute loss qualified; HGB chosen by lower pooled error. Train HGB 1.90006 vs zero 2.11704, closing 1.74309 vs 1.96624. Development HGB 1.93985 vs zero 3.22895 and closing 1.82075 vs 3.00980; moving 4.41484 vs stationary-assumption 8.33928; stationary .39863. All four gates pass.

Dev had already been accessed in 6C/6D; explicitly exploratory. MLP fixed 100 epochs convergence warning, not selected. Freeze HGB model, code, split and gate before new test.


#### Close Phase 6E F with sealed test audit and evidence

Revision [9ff59bca](https://github.com/HiHammy/DriveScene_V2/commit/9ff59bca227f3f52f4618fab1cb97d39f262eca7) · recorded 2026-12-15 23:34:43 -0600.

**Implementation / configuration touched:** [phase6_research_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/configs/v2/phase6_research_disposition.json), [phase6_audit_reference.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_audit_reference.py), [phase6_audit_test.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_audit_test.py), [phase6_closeout_ef.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_closeout_ef.py), [phase6_freeze_test.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_freeze_test.py), [phase6_geometry_diagnostics.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_geometry_diagnostics.py), [phase6_update_closeout.py](https://github.com/HiHammy/DriveScene_V2/blob/9ff59bca227f3f52f4618fab1cb97d39f262eca7/src/v2/phase6_update_closeout.py).


**Saved journal entry — Phase 6 project log** ([source lines 15–18](../../V2/phase6_project_log.md#L15-L18); complete text matched).

6F held-out audit complete:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "candidate": "hgb_l1",
  "scenes": 25,
  "frames": 1009,
  "log_count": 5,
  "verified_shard_files": 400,
  "verified_prediction_rows": 10332,
  "model_replay_max_abs_difference": 0.0,
  "common_labeled": 1951,
  "all_history_rows": 3444,
  "metric_observed_rows": 3850,
  "gates": {
    "vector": true,
    "closing": true,
    "moving": true,
    "stationary": true
  },
  "all_gates_pass": true,
  "vector_improvement": 0.17338921389402784,
  "closing_improvement": 0.16280446528514247,
  "vector_improvement_ci95": [
    0.00919745903134972,
    0.302809208572016
  ],
  "closing_improvement_ci95": [
    -0.019128062068312524,
    0.30877748169102937
  ],
  "moving_required_max_mps": 5.323467811368139,
  "gap": [
    {
      "method": "hold",
      "scenario": "all",
      "n": 1900,
      "mean_error_m": 7.229409820743799,
      "rmse_m": 9.962651544811884
    },
    {
      "method": "hold",
      "scenario": "natural",
      "n": 230,
      "mean_error_m": 7.920228846947118,
      "rmse_m": 10.470554094495274
    },
    {
      "method": "hold",
      "scenario": "masked",
      "n": 1670,
      "mean_error_m": 7.134267080608012,
      "rmse_m": 9.890657701889443
    },
    {
      "method": "cv_raw_anchor",
      "scenario": "all",
      "n": 1900,
      "mean_error_m": 7.500608687516676,
      "rmse_m": 10.561930526351352
    },
    {
      "method": "cv_raw_anchor",
      "scenario": "natural",
      "n": 230,
      "mean_error_m": 8.401978375049202,
      "rmse_m": 11.365632866717228
    },
    {
      "method": "cv_raw_anchor",
      "scenario": "masked",
      "n": 1670,
      "mean_error_m": 7.376467952108004,
      "rmse_m": 10.446397678292467
    },
    {
      "method": "cv_scaled_025",
      "scenario": "all",
      "n": 1900,
      "mean_error_m": 7.1837840864171545,
      "rmse_m": 9.956214783625912
    },
    {
      "method": "cv_scaled_025",
      "scenario": "natural",
      "n": 230,
      "mean_error_m": 7.931688513490984,
      "rmse_m": 10.539811382500746
    },
    {
      "method": "cv_scaled_025",
      "scenario": "masked",
      "n": 1670,
      "mean_error_m": 7.080779285083634,
      "rmse_m": 9.873136929944483
    }
  ],
  "comparison": [
    {
      "method": "cv_kf",
      "group": "all",
      "n": 1951,
      "vector_mae_mps": 2.317412048894279,
      "vector_rmse_mps": 3.733454009601789,
      "closing_mae_mps": 2.0709942953922837,
      "speed_mae_mps": 1.8918538929233233,
      "yaw_longitudinal_mae_mps": 2.0720052638138586
    },
    {
      "method": "cv_kf",
      "group": "stationary",
      "n": 1249,
      "vector_mae_mps": 1.8599946724022103,
      "vector_rmse_mps": 2.833554032646381,
      "closing_mae_mps": 1.7063288057491197,
      "speed_mae_mps": 1.8027252203154898,
      "yaw_longitudinal_mae_mps": 1.7190111599190292
    },
    {
      "method": "cv_kf",
      "group": "slow",
      "n": 218,
      "vector_mae_mps": 1.9145750928886547,
      "vector_rmse_mps": 2.5123764726481985,
      "closing_mae_mps": 1.6998211695255117,
      "speed_mae_mps": 1.3082719836869996,
      "yaw_longitudinal_mae_mps": 1.6552567174408945
    },
    {
      "method": "cv_kf",
      "group": "moving",
      "n": 484,
      "vector_mae_mps": 3.6792565936211776,
      "vector_rmse_mps": 5.71175425194161,
      "closing_mae_mps": 3.179223506142837,
      "speed_mae_mps": 2.3847104389991554,
      "yaw_longitudinal_mae_mps": 3.1706433193385455
    },
    {
      "method": "hgb_l1",
      "group": "all",
      "n": 1951,
      "vector_mae_mps": 1.5737813812315562,
      "vector_rmse_mps": 2.7973137327649824,
      "closing_mae_mps": 1.3514210973300167,
      "speed_mae_mps": 1.376590727705278,
      "yaw_longitudinal_mae_mps": 1.3788849952341415
    },
    {
      "method": "hgb_l1",
      "group": "stationary",
      "n": 1249,
      "vector_mae_mps": 0.542365007900879,
      "vector_rmse_mps": 1.0213528266168983,
      "closing_mae_mps": 0.5075400169429949,
      "speed_mae_mps": 0.49146210267840507,
      "yaw_longitudinal_mae_mps": 0.5068509263047102
    },
    {
      "method": "hgb_l1",
      "group": "slow",
      "n": 218,
      "vector_mae_mps": 1.1615812849574145,
      "vector_rmse_mps": 1.3910141287996554,
      "closing_mae_mps": 0.853190687449921,
      "speed_mae_mps": 0.7372384464137606,
      "yaw_longitudinal_mae_mps": 0.8637217286202501
    },
    {
      "method": "hgb_l1",
      "group": "moving",
      "n": 484,
      "vector_mae_mps": 4.421092685524488,
      "vector_rmse_mps": 5.289507690148139,
      "closing_mae_mps": 3.753532045175577,
      "speed_mae_mps": 3.948707359895599,
      "yaw_longitudinal_mae_mps": 3.861273722950438
    },
    {
      "method": "zero",
      "group": "all",
      "n": 1951,
      "vector_mae_mps": 1.9038964984299107,
      "vector_rmse_mps": 3.856332009502578,
      "closing_mae_mps": 1.6142239671527876,
      "speed_mae_mps": 1.9038964984299107,
      "yaw_longitudinal_mae_mps": 1.6302110935824023
    },
    {
      "method": "zero",
      "group": "stationary",
      "n": 1249,
      "vector_mae_mps": 0.06627507849106047,
      "vector_rmse_mps": 0.11460091797078842,
      "closing_mae_mps": 0.062101612966477336,
      "speed_mae_mps": 0.06627507849106047,
      "yaw_longitudinal_mae_mps": 0.04299448320261901
    },
    {
      "method": "zero",
      "group": "slow",
      "n": 218,
      "vector_mae_mps": 1.189760758301437,
      "vector_rmse_mps": 1.2519721902036853,
      "closing_mae_mps": 0.7150616281028561,
      "speed_mae_mps": 1.189760758301437,
      "yaw_longitudinal_mae_mps": 0.7892849625519934
    },
    {
      "method": "zero",
      "group": "moving",
      "n": 484,
      "vector_mae_mps": 6.9676790291151,
      "vector_rmse_mps": 7.694555783312183,
      "closing_mae_mps": 6.024592170234579,
      "speed_mae_mps": 6.9676790291151,
      "yaw_longitudinal_mae_mps": 6.10491242194806
    }
  ],
  "scope": "Recomputed errors from saved feature targets/outputs and verified frozen model inference from saved features. Not independent upstream detector, tracker, reference or feature extraction. Five-log bootstrap limited; historical recording-log exposure. Gap diagnostic uses TTL2 pool, not Phase5 learned-selected emissions. No tuning."
}
```

</details>

Disposition:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "scope": "Phase6 E/F completed. Research disposition only, no production claim. Phase6G chat review, figures and PDF pending.",
  "frozen_candidate": "hgb_l1",
  "test_gates": {
    "vector": true,
    "closing": true,
    "moving": true,
    "stationary": true
  },
  "test_pass": true,
  "cluster_intervals_clear_primary_gates": false,
  "selected_for_research_integration": true,
  "output": "Causal world XY velocity and radial closing rate on current metric observations with sufficient history; return unavailable without valid velocity history. Do not change observed position, Phase5 memory, identity or current occupancy.",
  "gap_propagation": "Separate frozen hold vs CV and .25 CV diagnostic on TTL2 candidate pool; no change to Phase5 persistence. Not a promoted learned-gap predictor.",
  "limits": "Recomputed errors from saved feature targets/outputs and verified frozen model inference from saved features. Not independent upstream detector, tracker, reference or feature extraction. Five-log bootstrap limited; historical recording-log exposure. Gap diagnostic uses TTL2 pool, not Phase5 learned-selected emissions. No tuning.",
  "test_selection_sha": "60183b9786168b8afc06af98e19fc62f88f1d186be5debf0894e49e9f159c9d0",
  "audit_sha": "6b1f6a3577423a5b1613a72b5bd83bb412e5f7db0eef2cf0bd88a0a4dd04e5bb"
}
```

</details>

Reference audit:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "measurement_rows": 3850,
  "centered_valid": 2142,
  "backward_valid": 2059,
  "frame_timing_rows": 1009,
  "camera_sample_offset_abs_max_s": 0.040065,
  "scope": "Recomputed annotation finite-difference velocity targets and backward ego derivative from exact saved reference identities and sample/camera timing. Does not independently regenerate detector, tracker or association; annotation centroid derivative is not exact instantaneous ground truth."
}
```

</details>

All test results fixed; no post-test tuning. Phase6G requires review-first workflow, no PDF or Phase7.


**Saved journal entry — Phase 6 project log** ([source lines 20–20](../../V2/phase6_project_log.md#L20-L20); complete text matched).

E/F archive verified:

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "files": 614,
  "bytes": 91557275,
  "sha256_verified": true,
  "inventory_sha256": "7fd2ba47d38fae2c7215b2650981185fd475205460b7201a7e5d6715a9bd6d30",
  "scope": "Local WSL and Windows copies. Compact cache and raw outputs, model checkpoints, feature arrays, scripts, configs, summaries and source hashes. Upstream models/shared dataset and raw Phase5 cache referenced rather than duplicated. Not independent off-device backup. Phase6G review and representative images/videos pending."
}
```

</details>


#### Preserve Phase 6 approved chat review before PDF

Revision [6cad3cd1](https://github.com/HiHammy/DriveScene_V2/commit/6cad3cd10e2bdc8364350d45c39f6e6dc84aa920) · recorded 2026-12-15 23:51:00 -0600.

**Implementation / configuration touched:** [export_phase6_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/6cad3cd10e2bdc8364350d45c39f6e6dc84aa920/src/v2/export_phase6_chat_review.py), [phase6_finalize_review.py](https://github.com/HiHammy/DriveScene_V2/blob/6cad3cd10e2bdc8364350d45c39f6e6dc84aa920/src/v2/phase6_finalize_review.py), [phase6_review_camera_draft.py](https://github.com/HiHammy/DriveScene_V2/blob/6cad3cd10e2bdc8364350d45c39f6e6dc84aa920/src/v2/phase6_review_camera_draft.py), [phase6_review_draft_qa.py](https://github.com/HiHammy/DriveScene_V2/blob/6cad3cd10e2bdc8364350d45c39f6e6dc84aa920/src/v2/phase6_review_draft_qa.py).


**Saved journal entry — Phase 6 project log** ([source lines 22–22](../../V2/phase6_project_log.md#L22-L22); complete text matched).

2026-12-15: Phase6G chat review approved for preservation ONLY. 130 required visual IDs: 53 numbered assets (46 numbered groups), 13 tables, 43 equations, 12 additional camera assets, 9 extra visual blocks. 9 byte-identical raw photos + 9 overlays (6 within numbered figures, 12 supplemental), 3 measured videos. 336 possible slider combinations saved in CSV; default and 3 cases rendered. Original 614 E/F files hash reverified (91,557,275 bytes).

New visual collection {'files': 335, 'bytes': 24012221, 'inventory_sha256': '49e58ea7c051215fb358b863cebc007a81ab58339ce907beb6cccefbdbd7907d', 'windows_path': '[LOCAL_ARCHIVE]/Downloads/DriveScene_Phase6_Review_Graphics', 'required_items': 130, 'pdf_created': False}; all WSL/Windows files SHA verified. Static redraws, not original chat pixels; full review section map, LaTeX, CSVs, source scripts, checklist and QA sheets retained.

No PDF or Phase7. External backup pending.


### 2026-12-16 — records saved in Git


#### Complete approved Phase 6 technical study guide

Revision [8e572443](https://github.com/HiHammy/DriveScene_V2/commit/8e5724431003b4275724b1d5157f1fb04aa7ae23) · recorded 2026-12-16 00:05:17 -0600.

**Implementation / configuration touched:** [export_phase6_approved_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/8e5724431003b4275724b1d5157f1fb04aa7ae23/src/v2/export_phase6_approved_study_guide.py), [phase6_publish_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/8e5724431003b4275724b1d5157f1fb04aa7ae23/src/v2/phase6_publish_guide.py), [phase6_review_prior_guides.py](https://github.com/HiHammy/DriveScene_V2/blob/8e5724431003b4275724b1d5157f1fb04aa7ae23/src/v2/phase6_review_prior_guides.py).


**Saved journal entry — Phase 6 project log** ([source lines 24–24](../../V2/phase6_project_log.md#L24-L24); complete text matched).

2026-12-16: User greenlit Phase6 PDF. Reopened prior Phase1–5 PDFs (31,45,29,96,87 pages); text extracted and first-page layout inspected. Final Phase6 study guide 89 pages, 130/130 verified visual assets (43 equations,13 tables,9 raw photographs,9 overlays), 21463836 bytes, SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e.

Same earlier renderer and layout, standalone technical narrative, all actual pages rasterized; eight contact sheets and enlarged representative pages inspected. Final checklist and page index saved. Original evidence and review assets hash-reverified unchanged. Windows: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase6_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase6_Technical_Study_Guide.pdf.

No new experiments, no Phase7, no push, external SSD backup pending. No exhaustive new independent factual audit.


#### Preserve DriveScene V2 midpoint reproducibility package

Revision [205026fb](https://github.com/HiHammy/DriveScene_V2/commit/205026fb11247277d59860cb0e6a4cc6868206a9) · recorded 2026-12-16 00:10:31 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze joint Phase 6 7 scaling split and replay

Revision [ba8b70b5](https://github.com/HiHammy/DriveScene_V2/commit/ba8b70b531a2946545eaf69bb608e35308961e4d) · recorded 2026-12-16 00:49:10 -0600.

**Implementation / configuration touched:** [phase67_scaling_replay_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/configs/v2/phase67_scaling_replay_protocol.json), [phase67_scaling_split.json](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/configs/v2/phase67_scaling_split.json), [phase67_scaling_replay.py](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/src/v2/phase67_scaling_replay.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Preserve original feature algorithms for scaling

Revision [6882b92d](https://github.com/HiHammy/DriveScene_V2/commit/6882b92de8c40141bf6f9401505303a0b54bb108) · recorded 2026-12-16 00:49:51 -0600.

**Implementation / configuration touched:** [phase67_scaling_feature_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/6882b92de8c40141bf6f9401505303a0b54bb108/configs/v2/phase67_scaling_feature_protocol.json), [phase67_scaling_geometry_train.py](https://github.com/HiHammy/DriveScene_V2/blob/6882b92de8c40141bf6f9401505303a0b54bb108/src/v2/phase67_scaling_geometry_train.py), [phase67_scaling_motion_train.py](https://github.com/HiHammy/DriveScene_V2/blob/6882b92de8c40141bf6f9401505303a0b54bb108/src/v2/phase67_scaling_motion_train.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze scaling learning curves and confirmation runners

Revision [7c94ad7a](https://github.com/HiHammy/DriveScene_V2/commit/7c94ad7aeefb1874428b1e823502d5d50b61e247) · recorded 2026-12-16 00:52:21 -0600.

**Implementation / configuration touched:** [phase67_scaling_model_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/configs/v2/phase67_scaling_model_protocol.json), [cache_phase67_scaling_confirmation.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/cache_phase67_scaling_confirmation.py), [phase67_scaling_data.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/phase67_scaling_data.py), [phase67_scaling_geometry_test.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/phase67_scaling_geometry_test.py), [phase67_scaling_models.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/phase67_scaling_models.py), [phase67_scaling_motion_test.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/phase67_scaling_motion_test.py), [phase67_scaling_replay_test.py](https://github.com/HiHammy/DriveScene_V2/blob/7c94ad7aeefb1874428b1e823502d5d50b61e247/src/v2/phase67_scaling_replay_test.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add fail fast scaling experiment runner

Revision [502c4b9a](https://github.com/HiHammy/DriveScene_V2/commit/502c4b9aed629c9ff2dc59b82d6fccd4d0dc8569) · recorded 2026-12-16 00:53:02 -0600.

**Implementation / configuration touched:** [phase67_scaling_freeze.py](https://github.com/HiHammy/DriveScene_V2/blob/502c4b9aed629c9ff2dc59b82d6fccd4d0dc8569/src/v2/phase67_scaling_freeze.py), [phase67_scaling_run.sh](https://github.com/HiHammy/DriveScene_V2/blob/502c4b9aed629c9ff2dc59b82d6fccd4d0dc8569/src/v2/phase67_scaling_run.sh).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add scaling evidence audit and Phase 6 addendum generator

Revision [c51df83a](https://github.com/HiHammy/DriveScene_V2/commit/c51df83a869a55af613f8a6f7430b93bb47d0772) · recorded 2026-12-16 00:54:09 -0600.

**Implementation / configuration touched:** [phase67_scaling_audit_archive.py](https://github.com/HiHammy/DriveScene_V2/blob/c51df83a869a55af613f8a6f7430b93bb47d0772/src/v2/phase67_scaling_audit_archive.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add bounded audit runner

Revision [bd106557](https://github.com/HiHammy/DriveScene_V2/commit/bd106557e13328a60601d891b6e16218f5000c1b) · recorded 2026-12-16 00:54:36 -0600.

**Implementation / configuration touched:** [phase67_scaling_audit_run.sh](https://github.com/HiHammy/DriveScene_V2/blob/bd106557e13328a60601d891b6e16218f5000c1b/src/v2/phase67_scaling_audit_run.sh).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze expanded models and confirmation selection

Revision [5984160c](https://github.com/HiHammy/DriveScene_V2/commit/5984160c1b9c019466952a4530e455580f2ef759) · recorded 2026-12-16 01:05:45 -0600.

**Implementation / configuration touched:** [phase67_scaling_confirmation_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/5984160c1b9c019466952a4530e455580f2ef759/configs/v2/phase67_scaling_confirmation_selection.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Fix scaling audit completion marker

Revision [daf9d787](https://github.com/HiHammy/DriveScene_V2/commit/daf9d7877c543b8003f36b356690f6ecc8c4e821) · recorded 2026-12-16 01:20:51 -0600.

**Implementation / configuration touched:** [phase67_scaling_audit_run.sh](https://github.com/HiHammy/DriveScene_V2/blob/daf9d7877c543b8003f36b356690f6ecc8c4e821/src/v2/phase67_scaling_audit_run.sh).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Archive and audit joint Phase 6 7 scaling study

Revision [7b020bbb](https://github.com/HiHammy/DriveScene_V2/commit/7b020bbb7aeda17400b9daebb1fe79fa58dba5af) · recorded 2026-12-16 01:22:52 -0600.

**Implementation / configuration touched:** [phase67_scaling_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/7b020bbb7aeda17400b9daebb1fe79fa58dba5af/configs/v2/phase67_scaling_disposition.json).


**Saved journal entry — Phase 6 project log** ([source lines 26–27](../../V2/phase6_project_log.md#L26-L27); complete text matched).

Joint Phase6/7 scaling study complete, original results unchanged; see docs/V2/phase6_scaling_addendum.md, configs/v2/phase67_scaling_disposition.json and docs/V2/artifacts/phase67_scaling.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "scope": "Scaling evidence complete, research decision pending in-chat review. No modification to frozen Phase6/7 original results or PDFs.",
  "velocity_point_gates_pass": true,
  "trajectory_point_gates_pass": false,
  "trajectory_candidate": "lstm",
  "old_baseline_gates": {
    "displacement_ade": true,
    "displacement_fde": true,
    "absolute_ade": true,
    "absolute_fde": true,
    "moving": true
  },
  "trajectory_qualified_prior": [
    "gru",
    "lstm"
  ],
  "confirmation_consumed": true,
  "audit_sha": "10964470938cad4b24fad748674216f26b5d762798cbf5ed69849db24b56d15d",
  "archive": {
    "files": 1520,
    "bytes": 225063759,
    "inventory_sha256": "86321c751289bf5671f4c8dba09482aff08b755e45365f29d33b5c6e6a494c3f",
    "scope": "SHA-verified WSL and Windows copies, independent external backup pending"
  }
}
```

</details>

PDF update pending user review; Phase7 in-chat technical review must include new and original results.


**Supporting historical record:** [phase6_scaling_addendum.md](../../V2/phase6_scaling_addendum.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/7b020bbb7aeda17400b9daebb1fe79fa58dba5af/docs/V2/phase6_scaling_addendum.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at 7b020bbb</summary>

##### Phase 6 scaling addendum (joint Phase 6/7 study)
Original Phase6 guide remains unchanged pending explicit review and PDF approval.

##### Expanded dataset
| Partition | Scenes | Frames | Logs | Labeled velocity | Labeled trajectory |
|---|---:|---:|---:|---:|---:|
| train | 194 | 7818 | 12 | 18846 | 15238 |
| development | 19 | 768 | 4 | 1727 | 1398 |
| test | 58 | 2327 | 7 | 4089 | 3370 |

##### Phase6 confirmation velocity results
| Method | Vector MAE (m/s) | Closing MAE (m/s) |
|---|---:|---:|
| zero | 1.510824 | 1.382064 |
| cv_kf | 2.325183 | 2.154546 |
| old_hgb | 1.366912 | 1.248407 |
| hgb | 1.075823 | 0.973595 |

##### Interpretation
Predeclared velocity point gates: True. Prior qualification: True. See learning_curve_velocity.csv and confirmation_paired_log_bootstrap.csv for full results. No final integration before review; 7 recording logs, earlier project exposure, conditional reference support. Original Phase6 metrics remain separate.

##### Evidence

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "scope": "Hash checks, saved feature model replay, fold normalization and independently reconstructed final future annotations and velocity targets. Does not independently rerun perception/tracker or feature extraction. No tuning.",
  "verified_source_files": 1090,
  "forecast_points_replayed": 1723056,
  "max_model_replay_difference_m": 0.0,
  "confirmation_frames": 2327,
  "confirmation_velocity_labeled": 4089,
  "confirmation_trajectory_labeled": 3370,
  "old_kinematic_candidate_gates": {
    "displacement_ade": true,
    "displacement_fde": true,
    "absolute_ade": true,
    "absolute_fde": true,
    "moving": true
  }
}
```

</details>



<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "files": 1520,
  "bytes": 225063759,
  "inventory_sha256": "86321c751289bf5671f4c8dba09482aff08b755e45365f29d33b5c6e6a494c3f",
  "scope": "SHA-verified WSL and Windows copies, independent external backup pending"
}
```

</details>

</details>


#### Save append only Phase 6 scaling review graphics and sources

Revision [c5e5c704](https://github.com/HiHammy/DriveScene_V2/commit/c5e5c70439e40e26aa365e03e40c52e323e4e765) · recorded 2026-12-16 01:31:27 -0600.

**Implementation / configuration touched:** [export_phase6_scaling_review.py](https://github.com/HiHammy/DriveScene_V2/blob/c5e5c70439e40e26aa365e03e40c52e323e4e765/src/v2/export_phase6_scaling_review.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Append verified A6 study guide and preserve original pages

Revision [5c43e5d3](https://github.com/HiHammy/DriveScene_V2/commit/5c43e5d3a8717be2b960c051cc92d85e8b3f9e48) · recorded 2026-12-16 01:38:07 -0600.

**Implementation / configuration touched:** [append_phase6_scaling_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/5c43e5d3a8717be2b960c051cc92d85e8b3f9e48/src/v2/append_phase6_scaling_guide.py).


**Saved journal entry — Phase 6 project log** ([source lines 30–30](../../V2/phase6_project_log.md#L30-L30); complete text matched).

2026-12-16: User explicitly authorized finishing append-only A6 after previous chat timed out. Existing Phase6 89-page guide preserved byte-for-byte in the preappend backup; updated canonical guide is 116 pages (27 appended), with all 89 original pages text-identical and raster-identical at 72 dpi. All 46 registered A6 visual assets and 78 original review inventory hashes verified.

176 total visual items across original and A6 checklists; new pages rendered, representative plots/tables/camera pages inspected. Original Phase6 and Phase7 experiments unchanged; no model promotion/integration, new training, or Phase7 PDF. A6 PDF, standalone appendix, QA checklist, original backup, and plot sources locally retained. Current PDF SHA256 67b97954c5e75e551b933a0575e9490880471196365db11ea0ef1c67b27944a1.

Original PDF SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e. Phase7 must be presented in THIS chat as a complete standalone technical review with figures, equations, measured examples, original and expanded results, saved locally with exact inputs before separate explicit PDF approval. User will greenlight the Phase7 chat review; do not start it prematurely. External independent backup remains outstanding.


#### Close retrospective real scene media gaps

Revision [758d2346](https://github.com/HiHammy/DriveScene_V2/commit/758d23461861ff7467d6e38f3e0c450838ff8ae3) · recorded 2026-12-16 02:33:24 -0600.


**Saved journal entry — Phase 6 project log** ([source lines 32–32](../../V2/phase6_project_log.md#L32-L32); complete text matched).

2026-12-16: Retrospective media gaps addressed after Phase 7 completion. 18 new videos (6 each Phase 1, Phase 2 and A6), fully decoded, 90 total indexed MP4 files including 72 earlier sample-checked files. Three shared day/rain/night nuScenes scenes for Phase1 recovered SegFormer and Phase2 frozen adapted metric-depth replay; A6 uses three frozen velocity case scenes with exact saved error parity.

Original keyframes, integer semantic masks, dense metric depth arrays, sparse LiDAR references, object geometry samples, timestamps and overlay stills retained. Phase 1 historical original weights remain missing; recovered model is explicitly labeled. Phase 2 annotation boxes are scaffolding rather than detector predictions; neither replay replaces original evaluation. New exports use timestamp-aware 10 FPS held camera keyframes.

Windows per-phase real_scene_media_20261216 folders and master Downloads/DriveScene_Retrospective_Media_Index. Source and manifests in docs/V2/artifacts/retrospective_media_20261216. No training/tuning, no PDF modifications, no Phase 8. External backup and publication licensing remain outstanding.


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase6_architecture_plan.md](../../V2/phase6_architecture_plan.md) — first recovered revision [66f3aa67](https://github.com/HiHammy/DriveScene_V2/commit/66f3aa675afb186d5e0df97e0996250b7b360175).
- [phase6_scaling_addendum.md](../../V2/phase6_scaling_addendum.md) — first recovered revision [7b020bbb](https://github.com/HiHammy/DriveScene_V2/commit/7b020bbb7aeda17400b9daebb1fe79fa58dba5af).

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
