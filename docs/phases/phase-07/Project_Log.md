# Phase 7 project journal — Future trajectories

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Determine whether learned causal forecast models improve future position and displacement over kinematic baselines on frozen common windows.

**Retrospective disposition.** LSTM and blend failed predeclared motion/displacement gates; sealed diagnostic evaluation did not authorize learned promotion. Phase 6 CV-HGB remained a provisional research kinematic default. Original and expanded experiments remain separate.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase7_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-16 — records saved in Git


#### Start Phase 7 and reserve trajectory test split

Revision [d6e06f92](https://github.com/HiHammy/DriveScene_V2/commit/d6e06f92f10970df3bdd0491c8a16705b7358068) · recorded 2026-12-16 00:20:11 -0600.

**Implementation / configuration touched:** [phase7_baseline_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/d6e06f92f10970df3bdd0491c8a16705b7358068/configs/v2/phase7_baseline_protocol.json), [phase7_frozen_split.json](https://github.com/HiHammy/DriveScene_V2/blob/d6e06f92f10970df3bdd0491c8a16705b7358068/configs/v2/phase7_frozen_split.json).


**Saved journal entry — Phase 7 project log** ([source lines 3–3](../../V2/phase7_project_log.md#L3-L3); complete text matched).

Started from backed-up Phase6 commit 205026f; private checkpoint release verified. User authorized Phase7 start. Frozen prior phases unchanged. Metadata-only reserve of 25 exact scenes from five logs disjoint from Phase7 train/dev and Phase6 test logs; earlier project log exposure remains. Reconstructed documented candidate audit (232 scenes) before selection. No Phase7 test inference. Train HGB predictions are out-of-fold rather than in-sample.

Initial comparison uses actual timestamps and common complete six-step reference windows. See phase7_baseline_protocol.json.


**Supporting historical record:** [phase7_architecture_plan.md](../../V2/phase7_architecture_plan.md)

Version saved at this revision: [historical file](https://github.com/HiHammy/DriveScene_V2/blob/d6e06f92f10970df3bdd0491c8a16705b7358068/docs/V2/phase7_architecture_plan.md). The current archived file above may contain later amendments.

<details>
<summary>Read the version present at d6e06f92</summary>

##### Phase 7 — Trajectory prediction

Original assignment: implement kinematic baseline, then learned temporal predictor; evaluate ADE/FDE.

7A: reserve new exact-scene test split; audit Phase6 causal observed-actor interface and future annotation timing; train-only pilot.
7B: compare stationary, finite difference, EMA, WLS, CVKF and frozen Phase6 HGB velocity propagation on identical eligible windows. Report absolute position and displacement errors, horizon dependence, coverage and subgroup diagnostics. Do not use reference center to anchor inference.
7C: train a temporal sequence predictor (e.g. GRU/LSTM), using current and prior observed state only. Train by recording log, retain kinematic baselines and simple learned residual comparator. Fit target future displacement, then anchor at measured current point; direct absolute target can be a separate explicit experiment if justified.
7D: development comparison and ablations, including history length, upstream position/velocity reliability, stationary/moving balance, missing observations only as a separate diagnostic. Freeze selection and gates before test.
7E: evaluate once on reserved scenes with fixed upstream perception and Phase6 HGB model. Audit actual timestamps, future annotation linkage, metric calculations and model replay. No test tuning.
7F: preserve compact evidence, raw camera examples, plots, equations and video; in-chat technical review, save all approved visuals; PDF only after explicit approval. Commit and push milestones.

Phase7 forecasts trajectories; no ego steering/throttle, calibrated probability, collision probability or safety claim. Reference future centers and displacement are labels/scoring only; missing actor motion remains unpromoted in Phase6.

</details>


#### Implement Phase 7 causal kinematic baselines

Revision [95374cd3](https://github.com/HiHammy/DriveScene_V2/commit/95374cd357dd174653b88873422f955292cd135d) · recorded 2026-12-16 00:20:54 -0600.

**Implementation / configuration touched:** [phase7_kinematic_baselines.py](https://github.com/HiHammy/DriveScene_V2/blob/95374cd357dd174653b88873422f955292cd135d/src/v2/phase7_kinematic_baselines.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Verify and preserve Phase 7 training kinematic baselines

Revision [ef8f789f](https://github.com/HiHammy/DriveScene_V2/commit/ef8f789ff8d51efac5765a28d937c67c7141d4dc) · recorded 2026-12-16 00:22:06 -0600.

**Implementation / configuration touched:** [phase7_audit_initial.py](https://github.com/HiHammy/DriveScene_V2/blob/ef8f789ff8d51efac5765a28d937c67c7141d4dc/src/v2/phase7_audit_initial.py).


**Saved journal entry — Phase 7 project log** ([source lines 6–6](../../V2/phase7_project_log.md#L6-L6); complete text matched).

7A/B completed initial training-only kinematic baseline: pilot 80 frames / 221 common complete 3s windows; train 1,281 frames / 6,378 metric rows / 5,620 history-valid / 4,587 complete query windows / 2,733 complete reference-supported windows. Remaining 1,739 lack current reference and 115 incomplete future reference within complete time windows. Six estimators share measured raw-surface anchor.

HGB velocities from Phase6 training log-OOF predictions. At nominal 3s, train absolute ADE/FDE hold 7.9751/9.8472 m, CVKF 9.1176/12.1350, CVHGB 7.4571/8.8572. Displacement ADE/FDE hold 3.4449/5.8836, CVKF 5.8902/10.1118, CVHGB 3.2734/5.6079. Mean current anchor error 6.3200 m. Forecast query timestamps are offline evaluation times, not future actor features; camera/sample reference anchor times differ.

Common cohort requires complete 6 future same-instance labels, excludes unsupported references rather than treating them as errors. No temporal predictor fitted, no Phase7 development/test scoring. All raw predictions, eligibility and metrics retained; saved-output formula audit passed. Next 7C learned temporal predictor; no test promotion.


#### Freeze Phase 7 temporal training protocol

Revision [495073f5](https://github.com/HiHammy/DriveScene_V2/commit/495073f5de2d7381c876cb7f2818195921681a96) · recorded 2026-12-16 00:24:19 -0600.

**Implementation / configuration touched:** [phase7_temporal_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/495073f5de2d7381c876cb7f2818195921681a96/configs/v2/phase7_temporal_protocol.json), [phase7_temporal_train.py](https://github.com/HiHammy/DriveScene_V2/blob/495073f5de2d7381c876cb7f2818195921681a96/src/v2/phase7_temporal_train.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Audit and freeze Phase 7 training temporal candidate

Revision [f883ff3b](https://github.com/HiHammy/DriveScene_V2/commit/f883ff3b080bf0a4e67d7d7b8a17517c6e88a4ee) · recorded 2026-12-16 00:25:36 -0600.

**Implementation / configuration touched:** [phase7_temporal_train_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/f883ff3b080bf0a4e67d7d7b8a17517c6e88a4ee/configs/v2/phase7_temporal_train_selection.json), [phase7_audit_temporal_train.py](https://github.com/HiHammy/DriveScene_V2/blob/f883ff3b080bf0a4e67d7d7b8a17517c6e88a4ee/src/v2/phase7_audit_temporal_train.py).


**Saved journal entry — Phase 7 project log** ([source lines 8–9](../../V2/phase7_project_log.md#L8-L9); complete text matched).

7C training-only temporal comparison complete.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "candidate": "lstm",
  "qualified": [],
  "gates": {
    "mlp": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": true
    },
    "gru": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": false,
      "absolute_fde": false,
      "moving": false
    },
    "lstm": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": false
    }
  },
  "metrics": [
    {
      "method": "hold",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 7.975136777071736,
      "absolute_fde_m": 9.84719794700847,
      "displacement_ade_m": 3.444943658496663,
      "displacement_fde_m": 5.88356372007115
    },
    {
      "method": "hold",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 13.854955832265972,
      "absolute_fde_m": 20.9766673476719,
      "displacement_ade_m": 12.579389437098955,
      "displacement_fde_m": 21.531179848798285
    },
    {
      "method": "cv_kf",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 9.117619192328576,
      "absolute_fde_m": 12.13495631247756,
      "displacement_ade_m": 5.890188330957978,
      "displacement_fde_m": 10.111798535079265
    },
    {
      "method": "cv_kf",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 11.377740499265784,
      "absolute_fde_m": 15.425749670361093,
      "displacement_ade_m": 7.8199881610388235,
      "displacement_fde_m": 13.656326331953537
    },
    {
      "method": "cv_hgb",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 7.457147622620131,
      "absolute_fde_m": 8.857194369990093,
      "displacement_ade_m": 3.2733850144927734,
      "displacement_fde_m": 5.607894014111015
    },
    {
      "method": "cv_hgb",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 10.788929692630669,
      "absolute_fde_m": 14.75395031615899,
      "displacement_ade_m": 8.263779366016825,
      "displacement_fde_m": 14.249498447917112
    },
    {
      "method": "mlp",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 7.544947124837294,
      "absolute_fde_m": 8.990851697739604,
      "displacement_ade_m": 3.2130584049320214,
      "displacement_fde_m": 5.492753110161514
    },
    {
      "method": "mlp",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 11.017898619846552,
      "absolute_fde_m": 15.114756201362894,
      "displacement_ade_m": 8.293845108938593,
      "displacement_fde_m": 14.261355793769708
    },
    {
      "method": "gru",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 7.613718405210211,
      "absolute_fde_m": 9.147743595779083,
      "displacement_ade_m": 3.338433638083654,
      "displacement_fde_m": 5.720991010693699
    },
    {
      "method": "gru",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 11.082662494421587,
      "absolute_fde_m": 15.33891080760421,
      "displacement_ade_m": 8.407589822635153,
      "displacement_fde_m": 14.497721331795182
    },
    {
      "method": "lstm",
      "horizon_s": 3,
      "group": "all",
      "n": 2733,
      "absolute_ade_m": 7.453750247895841,
      "absolute_fde_m": 8.901414592066086,
      "displacement_ade_m": 3.1879045931197485,
      "displacement_fde_m": 5.46024895825939
    },
    {
      "method": "lstm",
      "horizon_s": 3,
      "group": "moving",
      "n": 676,
      "absolute_ade_m": 10.732017240859916,
      "absolute_fde_m": 14.987000382399964,
      "displacement_ade_m": 8.596089531291799,
      "displacement_fde_m": 14.792330551509218
    }
  ],
  "audit": {
    "verified_prediction_rows": 82566,
    "verified_model_folds": 24,
    "verified_feature_rows": 4587,
    "reference_supported": 2733,
    "maximum_replay_difference_m": 0.0,
    "scope": "Recomputed saved point errors and replayed every OOF fold from saved features and fit-only normalization; checked target parity against prior kinematic records. Does not independently rerun upstream detections, reference association, or feature extraction. Prior phase model selection not nested. No dev/test."
  }
}
```

</details>

No Phase7 development or test access. Training-selected candidate frozen for diagnostic or qualified development evaluation, not promoted. Compact selected weights pushed with protocol, code, summary and training history; all fold models, feature arrays, predictions and numerical evidence mirrored locally. No Phase7 PDF.


#### Freeze Phase 7 development and refinement protocol

Revision [e6658c70](https://github.com/HiHammy/DriveScene_V2/commit/e6658c7034cdda67cbe0fce1947d4a921089e7e3) · recorded 2026-12-16 00:27:49 -0600.

**Implementation / configuration touched:** [phase7_development_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/e6658c7034cdda67cbe0fce1947d4a921089e7e3/configs/v2/phase7_development_protocol.json), [phase7_kinematic_development.py](https://github.com/HiHammy/DriveScene_V2/blob/e6658c7034cdda67cbe0fce1947d4a921089e7e3/src/v2/phase7_kinematic_development.py), [phase7_temporal_development.py](https://github.com/HiHammy/DriveScene_V2/blob/e6658c7034cdda67cbe0fce1947d4a921089e7e3/src/v2/phase7_temporal_development.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Implement predeclared trajectory refinement

Revision [59b97525](https://github.com/HiHammy/DriveScene_V2/commit/59b975256787b397cfa155fac5b460441603bc64) · recorded 2026-12-16 00:28:43 -0600.

**Implementation / configuration touched:** [phase7_refinement.py](https://github.com/HiHammy/DriveScene_V2/blob/59b975256787b397cfa155fac5b460441603bc64/src/v2/phase7_refinement.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze training selected trajectory refinement for development

Revision [fd2f64bc](https://github.com/HiHammy/DriveScene_V2/commit/fd2f64bc9fd2bc1a90113435038dad6afafa645e) · recorded 2026-12-16 00:29:20 -0600.

**Implementation / configuration touched:** [phase7_refinement_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/fd2f64bc9fd2bc1a90113435038dad6afafa645e/configs/v2/phase7_refinement_selection.json).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Close Phase 7D with negative results and audit

Revision [6da95fe6](https://github.com/HiHammy/DriveScene_V2/commit/6da95fe69f1db4db388200f4c7bc01814befac91) · recorded 2026-12-16 00:30:18 -0600.

**Implementation / configuration touched:** [phase7_development_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/6da95fe69f1db4db388200f4c7bc01814befac91/configs/v2/phase7_development_disposition.json), [phase7_closeout_development.py](https://github.com/HiHammy/DriveScene_V2/blob/6da95fe69f1db4db388200f4c7bc01814befac91/src/v2/phase7_closeout_development.py).


**Saved journal entry — Phase 7 project log** ([source lines 11–13](../../V2/phase7_project_log.md#L11-L13); complete text matched).

7D completed. Frozen LSTM and last-two recurrent-history stress on 19 development scenes, 1398 common windows. Direct HGB, CVKF-residual HGB and fixed 50/50 blend evaluated in 8 training OOF folds; blend frozen as best refinement diagnostic, none qualified. Development LSTM and blend fail motion-only and moving gates. Absolute position error can improve through cancellation with biased anchor; no claim of better displacement.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "scope": "7D complete; no learned forecast passes training/development gates. Reserve final test for diagnostic comparison without promotion. Keep Phase6 CVHGB as provisional kinematic reference, not a validated Phase7 final selection.",
  "learned_candidates": [
    "lstm",
    "blend"
  ],
  "gates": {
    "blend": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": false
    },
    "lstm": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": false
    }
  },
  "development_summary_sha": "ba3863d5adc2dcb9bca010085fd20e035f4874c1a5a1c98a9aadda9305542496",
  "audit_sha": "a56a02a8080f5341baf2d3a3a28640c5134714c5a71188b199b9db3455e282a7",
  "test_accessed": false
}
```

</details>


<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "reports": [
    {
      "cohort": "train",
      "rows": 82566,
      "model_replay_max_difference_m": 0.0,
      "methods": {
        "direct": 27522,
        "residual": 27522,
        "blend": 27522
      }
    },
    {
      "cohort": "development",
      "rows": 46224,
      "model_replay_max_difference_m": 0.0,
      "methods": {
        "blend": 15408,
        "lstm": 15408,
        "lstm_last2_stress": 15408
      },
      "verified_kinematic_points": 92448
    }
  ],
  "verified_source_files": 33,
  "scope": "Saved-output error recalculation, replayed all 16 refinement OOF models plus frozen direct and LSTM models, development baseline formula parity. Not independent upstream feature extraction or association. History-last2 stress retains original static history. No test access."
}
```

</details>

All development slices descriptive; dev already used in Phase6. No new fit after development comparison, no final test access. Phase7E next. Raw evidence locally mirrored and compact selected model and metrics backed up to GitHub.


#### Freeze Phase 7E sealed diagnostic test before inference

Revision [0cc455b0](https://github.com/HiHammy/DriveScene_V2/commit/0cc455b0cb9d2229f2716b47e202f90b85bf55de) · recorded 2026-12-16 00:35:25 -0600.

**Implementation / configuration touched:** [phase7_frozen_test_selection.json](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/configs/v2/phase7_frozen_test_selection.json), [cache_phase7_sealed_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/cache_phase7_sealed_test.py), [phase7_geometry_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_geometry_test.py), [phase7_kinematic_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_kinematic_test.py), [phase7_motion_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_motion_test.py), [phase7_refinement_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_refinement_test.py), [phase7_replay_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_replay_test.py), [phase7_temporal_test.py](https://github.com/HiHammy/DriveScene_V2/blob/0cc455b0cb9d2229f2716b47e202f90b85bf55de/src/v2/phase7_temporal_test.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Add Phase 7 frozen output and reference audit

Revision [d5b28aae](https://github.com/HiHammy/DriveScene_V2/commit/d5b28aae5bc93d4998994966802e7bea87a9b3c6) · recorded 2026-12-16 00:37:04 -0600.

**Implementation / configuration touched:** [phase7_audit_final.py](https://github.com/HiHammy/DriveScene_V2/blob/d5b28aae5bc93d4998994966802e7bea87a9b3c6/src/v2/phase7_audit_final.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Close Phase 7E sealed diagnostic evaluation and archive

Revision [cb32855c](https://github.com/HiHammy/DriveScene_V2/commit/cb32855c918d3fd7dabf75db66b957160c4852bb) · recorded 2026-12-16 00:40:29 -0600.

**Implementation / configuration touched:** [phase7_research_disposition.json](https://github.com/HiHammy/DriveScene_V2/blob/cb32855c918d3fd7dabf75db66b957160c4852bb/configs/v2/phase7_research_disposition.json), [phase7_closeout_e.py](https://github.com/HiHammy/DriveScene_V2/blob/cb32855c918d3fd7dabf75db66b957160c4852bb/src/v2/phase7_closeout_e.py).


**Saved journal entry — Phase 7 project log** ([source lines 15–17](../../V2/phase7_project_log.md#L15-L17); complete text matched).

7E sealed diagnostic test complete. Frozen Phase6 HGB velocity and Phase7 LSTM/direct blend compared with stationary and classical kinematic methods on 25 reserved scenes / 997 frames. No learned promotion, no test tuning.

<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "counts": {
    "metric_rows": 4765,
    "no_history": 563,
    "history_rows": 4202,
    "complete_query_window": 3433,
    "no_anchor_reference": 1728,
    "supported": 1642,
    "incomplete_future_reference": 63,
    "no_complete_query_window": 769
  },
  "supported": 1642,
  "anchor_mae_m": 4.780727109385142,
  "three_second_metrics": [
    {
      "method": "hold",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 6.398811382569412,
      "absolute_fde_m": 8.25162314640124,
      "displacement_ade_m": 3.2852240872038694,
      "displacement_fde_m": 5.664098229832202
    },
    {
      "method": "finite_difference",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 11.126114084024675,
      "absolute_fde_m": 17.027658642257474,
      "displacement_ade_m": 9.303699205271707,
      "displacement_fde_m": 15.91067922974339
    },
    {
      "method": "ema",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 9.216676213376218,
      "absolute_fde_m": 13.514075872442934,
      "displacement_ade_m": 6.866404772630851,
      "displacement_fde_m": 11.82577706662806
    },
    {
      "method": "wls",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 9.515048244770968,
      "absolute_fde_m": 14.087472887909165,
      "displacement_ade_m": 7.306938929888208,
      "displacement_fde_m": 12.571556349976056
    },
    {
      "method": "cv_kf",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 8.57506158789442,
      "absolute_fde_m": 12.275476574706541,
      "displacement_ade_m": 6.023025059479242,
      "displacement_fde_m": 10.425900744690887
    },
    {
      "method": "cv_hgb",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 5.856720136318153,
      "absolute_fde_m": 7.20960911372948,
      "displacement_ade_m": 2.876698962658766,
      "displacement_fde_m": 4.999464127867801
    },
    {
      "method": "lstm",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 5.83451378625054,
      "absolute_fde_m": 7.192330459361846,
      "displacement_ade_m": 2.861530338592926,
      "displacement_fde_m": 4.976627073080704
    },
    {
      "method": "blend",
      "horizon_s": 3.0,
      "group": "all",
      "n": 1642,
      "absolute_ade_m": 5.791066544309109,
      "absolute_fde_m": 7.088576910669279,
      "displacement_ade_m": 2.827200637744556,
      "displacement_fde_m": 4.9067041359955725
    }
  ],
  "gates": {
    "lstm": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": true
    },
    "blend": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": true
    }
  },
  "bootstrap": [
    {
      "baseline": "hold",
      "candidate": "cv_hgb",
      "metric": "absolute_ade",
      "relative_improvement": 0.0847174910840367,
      "ci_low": 0.013480681525204763,
      "ci_high": 0.12445099739955567,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "hold",
      "candidate": "cv_hgb",
      "metric": "absolute_fde",
      "relative_improvement": 0.1262798862943969,
      "ci_low": 0.02507968488610901,
      "ci_high": 0.18339604914537622,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "hold",
      "candidate": "cv_hgb",
      "metric": "displacement_ade",
      "relative_improvement": 0.12435228578054214,
      "ci_low": -0.1798255611091355,
      "ci_high": 0.22186909044281256,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "hold",
      "candidate": "cv_hgb",
      "metric": "displacement_fde",
      "relative_improvement": 0.11734155641296107,
      "ci_low": -0.18916135642305232,
      "ci_high": 0.21372611005479436,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "lstm",
      "metric": "absolute_ade",
      "relative_improvement": 0.003791601707228698,
      "ci_low": -0.0304012587955933,
      "ci_high": 0.03067978550360051,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "lstm",
      "metric": "absolute_fde",
      "relative_improvement": 0.00239661458687368,
      "ci_low": -0.048107921721056046,
      "ci_high": 0.0372993886191787,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "lstm",
      "metric": "displacement_ade",
      "relative_improvement": 0.005272927151134921,
      "ci_low": -0.08653177684203284,
      "ci_high": 0.07363034428708692,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "lstm",
      "metric": "displacement_fde",
      "relative_improvement": 0.004567900519537926,
      "ci_low": -0.086315554613009,
      "ci_high": 0.07156538228740716,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "blend",
      "metric": "absolute_ade",
      "relative_improvement": 0.011209958898653172,
      "ci_low": -0.0055773347411967045,
      "ci_high": 0.02471959318780137,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "blend",
      "metric": "absolute_fde",
      "relative_improvement": 0.01678762345516238,
      "ci_low": -0.004684755783117556,
      "ci_high": 0.033148173505986644,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "blend",
      "metric": "displacement_ade",
      "relative_improvement": 0.01720664051287024,
      "ci_low": -0.03462537893458295,
      "ci_high": 0.05180425564859947,
      "clusters": 5,
      "draws": 10000
    },
    {
      "baseline": "cv_hgb",
      "candidate": "blend",
      "metric": "displacement_fde",
      "relative_improvement": 0.01855398688734744,
      "ci_low": -0.031385699490888985,
      "ci_high": 0.05218806806978438,
      "clusters": 5,
      "draws": 10000
    }
  ],
  "max_replay_difference_m": 0.0
}
```

</details>


<details>
<summary>Recorded numerical / provenance payload (expand)</summary>

```json
{
  "scope": "Phase7 experimental closure, no learned promotion. Phase7F technical review and PDF pending.",
  "selected": "cv_hgb",
  "selection_status": "Retain Phase6 constant-velocity HGB as provisional research kinematic default, not a learned trajectory predictor; diagnostic final test does not override predeclared promotion rule.",
  "test_consumed": true,
  "test_promotion_allowed": false,
  "learned_candidates": [
    "lstm",
    "blend"
  ],
  "gates": {
    "lstm": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": true
    },
    "blend": {
      "displacement_ade": false,
      "displacement_fde": false,
      "absolute_ade": true,
      "absolute_fde": true,
      "moving": true
    }
  },
  "test_audit_sha": "255e7014bb29f2f763e51a5460d547bd205a33d550df9af6d530beea047134ff",
  "frozen_selection_sha": "fdba896d66e767631e7a8f0589c03d70d4f462673579cec4d88c741c23a95d41",
  "limitations": "Current observed valid metric point and sufficient genuine measurement history only; no missing-actor forecasting, multimodal or map/interaction conditioning, calibrated uncertainty or collision probability. Absolute forecast inherits surface anchor bias. Common complete future label cohort conditional on support. Five logs, earlier project recording-log exposure. Test cannot be used to retune. Phase8 must calibrate uncertainty on appropriate data separately.",
  "archive": {
    "new_files": 289,
    "new_bytes": 89113400,
    "previous_files": 88,
    "previous_bytes": 120429265,
    "total_files": 377,
    "total_bytes": 209542665,
    "inventory_sha": "bfddfba7cc4feb43e941d24d5e791766d733ec596d2ad5b2168bc58bf7bf3b16",
    "scope": "SHA-verified WSL/Windows local mirror; no full off-device raw evidence backup."
  }
}
```

</details>

Phase7F pending; no PDF or Phase8 started.


#### Freeze joint Phase 6 7 scaling split and replay

Revision [ba8b70b5](https://github.com/HiHammy/DriveScene_V2/commit/ba8b70b531a2946545eaf69bb608e35308961e4d) · recorded 2026-12-16 00:49:10 -0600.

**Implementation / configuration touched:** [phase67_scaling_replay_protocol.json](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/configs/v2/phase67_scaling_replay_protocol.json), [phase67_scaling_split.json](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/configs/v2/phase67_scaling_split.json), [phase67_scaling_replay.py](https://github.com/HiHammy/DriveScene_V2/blob/ba8b70b531a2946545eaf69bb608e35308961e4d/src/v2/phase67_scaling_replay.py).


**Saved journal entry — Phase 7 project log** ([source lines 19–19](../../V2/phase7_project_log.md#L19-L19); complete text matched).

2026-12-16 user approved joint Phase6/7 dataset scaling after discovering 32-scene training limitation. Original Phase6 PDF and Phase7 sealed results retained without edits. New Phase6 scaling addendum to be reviewed before updating the Phase6 PDF; Phase7 technical walkthrough in this chat must include both original and scaling results.

New training 194 scenes/7818 frames/12 logs, nested 32/64/128/194; development unchanged; fresh 58 scenes/7 logs reserved, not opened. No upstream retraining.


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


**Saved journal entry — Phase 7 project log** ([source lines 21–22](../../V2/phase7_project_log.md#L21-L22); complete text matched).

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

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Append verified A6 study guide and preserve original pages

Revision [5c43e5d3](https://github.com/HiHammy/DriveScene_V2/commit/5c43e5d3a8717be2b960c051cc92d85e8b3f9e48) · recorded 2026-12-16 01:38:07 -0600.


**Saved journal entry — Phase 7 project log** ([source lines 25–25](../../V2/phase7_project_log.md#L25-L25); complete text matched).

2026-12-16: User explicitly authorized finishing append-only A6 after previous chat timed out. Existing Phase6 89-page guide preserved byte-for-byte in the preappend backup; updated canonical guide is 116 pages (27 appended), with all 89 original pages text-identical and raster-identical at 72 dpi. All 46 registered A6 visual assets and 78 original review inventory hashes verified.

176 total visual items across original and A6 checklists; new pages rendered, representative plots/tables/camera pages inspected. Original Phase6 and Phase7 experiments unchanged; no model promotion/integration, new training, or Phase7 PDF. A6 PDF, standalone appendix, QA checklist, original backup, and plot sources locally retained. Current PDF SHA256 67b97954c5e75e551b933a0575e9490880471196365db11ea0ef1c67b27944a1.

Original PDF SHA256 7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e. Phase7 must be presented in THIS chat as a complete standalone technical review with figures, equations, measured examples, original and expanded results, saved locally with exact inputs before separate explicit PDF approval. User will greenlight the Phase7 chat review; do not start it prematurely. External independent backup remains outstanding.


#### Preserve Phase7 draft review and equation provenance

Revision [e4337268](https://github.com/HiHammy/DriveScene_V2/commit/e43372687f18af81d4c1ef11369ed2cfee55b44f) · recorded 2026-12-16 01:56:47 -0600.

**Implementation / configuration touched:** [export_phase7_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/e43372687f18af81d4c1ef11369ed2cfee55b44f/src/v2/export_phase7_chat_review.py), [finalize_phase7_chat_review.py](https://github.com/HiHammy/DriveScene_V2/blob/e43372687f18af81d4c1ef11369ed2cfee55b44f/src/v2/finalize_phase7_chat_review.py).


**Saved journal entry — Phase 7 project log** ([source lines 28–28](../../V2/phase7_project_log.md#L28-L28); complete text matched).

2026-12-16 — User greenlit Phase 7 in-chat review, with explicit feedback that PDF formulas must be properly typeset (stacked fractions, matrices, summations, subscripts, numbered display equations). Original and expanded results reviewed together. Draft exported to results/v2/phase7_chat_review_20261216 and Windows Downloads/DriveScene_Phase7_Review_Graphics. 94 registered draft assets, 262 hash-verified inventory entries; F06 superseded by F26.

Exact 36-formula LaTeX source compiled successfully in isolated QA. Actual camera cases and measured trajectory points preserved; no final Phase 7 PDF or new model training/integration. Video export outstanding. User approval gate remains. See docs/V2/artifacts/phase7/chat_review_20261216.


#### Preserve actual Phase7 camera videos and review audit

Revision [56ba3f22](https://github.com/HiHammy/DriveScene_V2/commit/56ba3f226bbd3a5e0e3012dbe3ab4de8abae7163) · recorded 2026-12-16 02:00:57 -0600.

**Implementation / configuration touched:** [audit_phase7_review_and_multi_actor_video.py](https://github.com/HiHammy/DriveScene_V2/blob/56ba3f226bbd3a5e0e3012dbe3ab4de8abae7163/src/v2/audit_phase7_review_and_multi_actor_video.py), [export_phase7_real_scene_videos.py](https://github.com/HiHammy/DriveScene_V2/blob/56ba3f226bbd3a5e0e3012dbe3ab4de8abae7163/src/v2/export_phase7_real_scene_videos.py).


**Saved journal entry — Phase 7 project log** ([source lines 30–30](../../V2/phase7_project_log.md#L30-L30); complete text matched).

2026-12-16: User requested real-life video evidence and complete review asset retention before PDF.

Saved 8 full-scene nominal 2 FPS MP4s (4 raw camera keyframe sequences and 4 matching annotated sequences), 160 original SHA-verified CAM_FRONT JPEGs, 160 rendered PNG frames, per-frame timestamps and track/forecast coverage, actual frozen trajectory CSVs; three individual improved/near-parity/regressed cases and an all-actor scene scene-0360 with 272 eligible actor windows. All videos decoded and verified frame count.

Forecast paths are not camera-plane projections. 105 registered visuals, 645 inventory entries, 223205794 bytes, Windows and WSL hashes match. Original raw evidence 377 files and joint scaling 1520 files independently hash-verified both local copies. 384 original metric aggregations and 576 expanded confirmation metrics reproduced (max abs difference 3.02e-14 m original, 0 expanded).

Additional coverage/range/history/class/log/tail/paired error plots preserved. 36 numbered formulas previously compiled in isolated QA. Dataset imagery/video remains local; source scripts, CSVs, provenance and inventories committed; no new inference/training, no Phase7 study guide PDF, no Phase8. Await PDF discussion/authorization. No external raw-data backup verified.


#### Preserve timestamp aware Phase7 video evidence

Revision [ef50c066](https://github.com/HiHammy/DriveScene_V2/commit/ef50c0665f7902b387cfd650f0f33bb3a879cf95) · recorded 2026-12-16 02:02:41 -0600.

**Implementation / configuration touched:** [export_phase7_scene_overviews.py](https://github.com/HiHammy/DriveScene_V2/blob/ef50c0665f7902b387cfd650f0f33bb3a879cf95/src/v2/export_phase7_scene_overviews.py), [export_phase7_scene_videos.py](https://github.com/HiHammy/DriveScene_V2/blob/ef50c0665f7902b387cfd650f0f33bb3a879cf95/src/v2/export_phase7_scene_videos.py).


**Saved journal entry — Phase 7 project log** ([source lines 32–32](../../V2/phase7_project_log.md#L32-L32); complete text matched).

2026-12-16 — Additional timestamp-aware videos after user requested real-scene visuals. Preserved both prior 8 nominal-2-FPS clips and new 9 timestamp-aware 10-FPS keyframe-hold clips, 17 MP4 renderings across 4 unique CAM_FRONT scenes. All new videos fully decoded; all video hashes and complete 658-file review inventory checked across Windows and WSL.

New 1080p focused cases and scene-wide expanded CV-HGB ground-plane overlays, 7 still/contact images; 112 registered visuals (some alternate designs). Source scripts, CSVs, video indices, hashes and viewing guide committed, media remain local. No new training, inference, PDF, Phase8 or independent external backup. Recommended viewing: VIDEO_REVIEW_START_HERE.md.


#### Complete Phase7 approved study guide and LaTeX verification

Revision [b51682d7](https://github.com/HiHammy/DriveScene_V2/commit/b51682d78ee9c5f27ac71871c7907fc3a8602631) · recorded 2026-12-16 02:20:30 -0600.

**Implementation / configuration touched:** [export_phase7_approved_study_guide.py](https://github.com/HiHammy/DriveScene_V2/blob/b51682d78ee9c5f27ac71871c7907fc3a8602631/src/v2/export_phase7_approved_study_guide.py), [reconstruct_phase7_latex_vectors.py](https://github.com/HiHammy/DriveScene_V2/blob/b51682d78ee9c5f27ac71871c7907fc3a8602631/src/v2/reconstruct_phase7_latex_vectors.py).


**Saved journal entry — Phase 7 project log** ([source lines 34–34](../../V2/phase7_project_log.md#L34-L34); complete text matched).

2026-12-16: User authorized final Phase 7 PDF. Completed 81-page standalone technical study guide with 111 current visual assets (36 properly typeset LaTeX vector equations, 75 source images/tables/plots, F06 archived as superseded by F26). All 658 pre-guide inventory entries verified across Windows/WSL; all 81 pages rendered and visually sampled. All 17 separate videos and raw evidence retained.

Final PDF SHA256 6cb9a67a0ab03dacb8af51920fa3a94a71f5f78edaa0ade833f2f6ecd706e475. Windows Downloads/DriveScene_Phase7_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase7_Technical_Study_Guide.pdf. Source/page specification, exact LaTeX, outline reconstruction payload, inclusion checklist and QA summary saved. Original and expanded frozen experimental results unchanged; expanded CV-HGB preferred research candidate, LSTM not promoted.

No new training or integration. Phase 7 complete, Phase 8 not started. Retrospective media audit (Phase1 trained segmentation, Phase2 geometry, A6 expanded velocity) deferred until next user-authorized review. No independent full off-device backup verified.


### 2026-12-17 — records saved in Git


#### Freeze Phase 11 post CARLA audit and reproduce original Phase 7 evaluation

Revision [2e7c85b3](https://github.com/HiHammy/DriveScene_V2/commit/2e7c85b315d235b5547f21b5e9faabf4c162607c) · recorded 2026-12-17 11:24:37 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase7_architecture_plan.md](../../V2/phase7_architecture_plan.md) — first recovered revision [d6e06f92](https://github.com/HiHammy/DriveScene_V2/commit/d6e06f92f10970df3bdd0491c8a16705b7358068).
- [phase6_scaling_addendum.md](../../V2/phase6_scaling_addendum.md) — first recovered revision [7b020bbb](https://github.com/HiHammy/DriveScene_V2/commit/7b020bbb7aeda17400b9daebb1fe79fa58dba5af).

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
