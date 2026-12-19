# Phase 11 project journal — System-level synthesis and architecture evaluation

**Reconstructed on 2026-12-19 from surviving records; not an original continuous live diary.** The original log is preserved unchanged. No new experiments, training, promotion decisions or results were produced by this reconstruction. Dates below are Git record dates, not necessarily run start/end times; explicit dates in source text remain as recorded. Where the exact first revision was not located, the entry is marked as such.

**Research question.** Reconcile Phases 1–10, audit archived evidence and error propagation, and make provisional architecture recommendations before end-to-end reproduction.

**Retrospective disposition.** Synthesis and validation, not a new trained model: 901/901 expected archive hashes checked; 18,002 squared-error identity rows matched. No new promotion; full-pipeline timing and independent Tesla labels remain distinct tasks.

**Evidence and navigation:** [All phase journals](../JOURNAL_INDEX.md) · [Original published log](Project_Log_Original.md) · [Historical source log](../../V2/phase11_project_log.md) · [Technical report](Technical_Report.pdf) · [Raw data / results](Data_and_Results.md) · [Source code](Source_Code.md) · [Execution logs](History/Execution_Log_Index.md).

## Chronological engineering record

Each dated entry is anchored to a surviving commit. Source-log prose is carried forward, with long numerical payloads expandable. Commit-only entries document code/protocol changes, not inferred experimental outcomes. Supporting documents are included as expandable saved records, not treated as additional independent experiments.


### 2026-12-17 — records saved in Git


#### Phase 11 preliminary paired evidence audit and Phase 10 intake protocol

Revision [d4664ee9](https://github.com/HiHammy/DriveScene_V2/commit/d4664ee9e72fa34357e9b8ea30275b095bb0b46d) · recorded 2026-12-17 11:17:25 -0600.

**Implementation / configuration touched:** [phase11_A_evidence_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/d4664ee9e72fa34357e9b8ea30275b095bb0b46d/src/v2/phase11_A_evidence_audit.py), [phase11_B_failure_triage.py](https://github.com/HiHammy/DriveScene_V2/blob/d4664ee9e72fa34357e9b8ea30275b095bb0b46d/src/v2/phase11_B_failure_triage.py), [phase11_C_visual_evidence.py](https://github.com/HiHammy/DriveScene_V2/blob/d4664ee9e72fa34357e9b8ea30275b095bb0b46d/src/v2/phase11_C_visual_evidence.py), [phase11_package.py](https://github.com/HiHammy/DriveScene_V2/blob/d4664ee9e72fa34357e9b8ea30275b095bb0b46d/src/v2/phase11_package.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Phase 11 early lane and depth archival evidence review

Revision [5525adfb](https://github.com/HiHammy/DriveScene_V2/commit/5525adfbc0503e653d95b74577b4d350417027e0) · recorded 2026-12-17 11:19:28 -0600.

**Implementation / configuration touched:** [phase11_D_early_phase_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/5525adfbc0503e653d95b74577b4d350417027e0/src/v2/phase11_D_early_phase_audit.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Freeze Phase 11 post CARLA audit and reproduce original Phase 7 evaluation

Revision [2e7c85b3](https://github.com/HiHammy/DriveScene_V2/commit/2e7c85b315d235b5547f21b5e9faabf4c162607c) · recorded 2026-12-17 11:24:37 -0600.

**Implementation / configuration touched:** [phase11_E_phase9_integration.py](https://github.com/HiHammy/DriveScene_V2/blob/2e7c85b315d235b5547f21b5e9faabf4c162607c/src/v2/phase11_E_phase9_integration.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Consolidate verified swarm CARLA diagnostics, error decomposition and CPU reproduction

Revision [54dc4332](https://github.com/HiHammy/DriveScene_V2/commit/54dc4332bb2bc6896f9e372ca3a1b1543337ffdf) · recorded 2026-12-17 15:04:02 -0600.

**Implementation / configuration touched:** [phase11_propagation.py](https://github.com/HiHammy/DriveScene_V2/blob/54dc4332bb2bc6896f9e372ca3a1b1543337ffdf/src/v2/phase11_propagation.py), [phase11_swarm_benchmark.py](https://github.com/HiHammy/DriveScene_V2/blob/54dc4332bb2bc6896f9e372ca3a1b1543337ffdf/src/v2/phase11_swarm_benchmark.py), [phase11_swarm_original_carla.py](https://github.com/HiHammy/DriveScene_V2/blob/54dc4332bb2bc6896f9e372ca3a1b1543337ffdf/src/v2/phase11_swarm_original_carla.py), [phase11_swarm_run_motion_replay.py](https://github.com/HiHammy/DriveScene_V2/blob/54dc4332bb2bc6896f9e372ca3a1b1543337ffdf/src/v2/phase11_swarm_run_motion_replay.py).

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Document Phase 9 visual audit and uncertainty coverage correction

Revision [1a088faa](https://github.com/HiHammy/DriveScene_V2/commit/1a088faa5fc927783041b42d39b39d45f77258ca) · recorded 2026-12-17 20:58:09 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


#### Close Phase 9 research execution and full archive audit

Revision [7d7a2577](https://github.com/HiHammy/DriveScene_V2/commit/7d7a2577875066d6388dc75651a7ed93f7c1c69a) · recorded 2026-12-17 21:19:07 -0600.

No separate narrative entry was matched to this revision; the commit subject and diff are the surviving status record.


### 2026-12-19 — records saved in Git


#### Archival packaging snapshot — not a new experiment

Revision [77f62d6b](https://github.com/HiHammy/DriveScene_V2/commit/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878) · recorded 2026-12-19 00:26:08 -0600.

**Implementation / configuration touched:** [reproduce_phase11_ab08.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/scripts/reproduce_phase11_ab08.py), [phase11_A_evidence_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_A_evidence_audit.py), [phase11_B_failure_triage.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_B_failure_triage.py), [phase11_C_visual_evidence.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_C_visual_evidence.py), [phase11_D_early_phase_audit.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_D_early_phase_audit.py), [phase11_E_phase9_integration.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_E_phase9_integration.py), [phase11_package.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_package.py), [phase11_propagation.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_propagation.py), [phase11_swarm_benchmark.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_swarm_benchmark.py), [phase11_swarm_original_carla.py](https://github.com/HiHammy/DriveScene_V2/blob/77f62d6ba875a6c4911fbf343d1c4f5bd3bc8878/src/v2/phase11_swarm_original_carla.py) and 1 more (see revision).


**Saved journal entry — 2026-12-18 — Owner authorized research progression (PDF not authorized)** ([source lines 4–4](../../V2/phase11_project_log.md#L4-L4); complete text matched).

Recovered preliminary Phase11 A–E and swarm evidence plus Phase9 post-review correction rather than repeating work. The earlier 45 paired contrasts, 3,603 threshold flags, 38 case numerical review, 315 portable scalar checks and 169 error propagation checks are historical records, not new independent tests.

Phase9 arithmetic audit 236 checks passed historically but incorrect scaled ellipse membership was corrected separately; corrected coverage authoritative. 14 of 38 earlier shortlist cases have no exact visual media; no fabricated substitute.


**Saved journal entry — 2026-12-18 — Owner authorized research progression (PDF not authorized)** ([source lines 6–10](../../V2/phase11_project_log.md#L6-L10); complete text matched).

11A current rehash: 901/901 archived expected hashes passed, 872 unique files, 374,438,337 bytes. Phase10 416 included, 32 snapshots remain snapshot checks. Inventory 108 rows, 122 exact synthesis input paths. Not full raw dataset or clean-machine verification.
11B: 338 consolidated comparison/diagnostic rows (45 prior), 330 supplementary historical Phase10 comparison rows from six summary files; no implication of 668 unique experiments. Ten selected decision-level comparisons with scope/gates and explicit single-variable versus bundle distinctions. Phase1 descriptive audit retained separately. No model fitting.
11C: 18,002 per-method/window squared identity rows matched, residual max 1.364e-12 m². 15,941 matched Tesla forecast anchors/63 clips; metric forecast 3,370 anchors/seven logs. Reference sensitivity: D2 gap +35.67 to +39.02 pp leave-one-log-out; 7-log exploratory bootstrap +32.24 to +41.19 pp. Candidate metric forecast vs prior LSTM 3s displacement FDE +1.03 to +1.53 m leave-one-log-out.

Tesla coordinate minus raw +2.79 to +3.17 px leave-one-clip-out; worse 54/63 means; equal-clip +4.97 px. Adaptive cadence pooled loss 2.274 pp, equal eligible clip 2.073 pp, 64 eligible/65 processed; 31 eligible clips >2 pp descriptive only. 195 paired quality rows, 24 paired timing rows; all quality/time and reference support scopes explicit. Unified register 4,658 heterogeneous diagnostic rows across all ten phases, no incident prevalence.

24 historical exact visual panels and all 15 Phase9 geometry case plates verified. 17 new individual quantitative PNGs decoded, hashed and thumbnail layouts reviewed. 184 follow-up source/figure reconciliation checks passed. No new raw inference, training, GPU experiment, fit, threshold selection or alteration of prior frozen archives. No new promotion.
11D: provisional architecture recommendations for ten phase components and eight research gaps. New evidence required for independent Tesla labels/drive holdout and metric calibration, not repeats on consumed data. Phase12 end-to-end frozen input reproduction and full-pipeline timing remain distinct tasks.
11E: checkpoint Markdown review draft, raw derived CSVs, source scripts and failed attempts, figure manifest and individual figures saved locally. PDF deliberately not generated until owner reviews and authorizes. Scientific/editorial review and exact-media gaps explicit; analytic checkpoint verified, not unconditional closure.


**Saved journal entry — 2026-12-18 — Owner authorized research progression (PDF not authorized)** ([source lines 12–14](../../V2/phase11_project_log.md#L12-L14); complete text matched).

Local evidence root: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4
Receipt SHA-256: b1c65c6580eceec89f79973c7e24434468229d50556f1c94a711cac289d0165a
Prior first three builders stopped on script-level tuple/column/zero-reference handling; outputs retained in sibling Final_Synthesis_20261218, _v2, _v3 and run logs; v4 is the verified checkpoint. No publication/upload or git commit. No Phase12 work newly authorized here.


**Saved journal entry — 2026-12-18/19 — Owner authorized individual atlas and final Phase 11 PDF** ([source lines 17–18](../../V2/phase11_project_log.md#L17-L18); complete text matched).

The final local atlas contains 127 unique, fully decoded and SHA-256 verified PNGs: 84 preserved media (81 byte-exact PNGs, plus 3 pixel-equivalent archived JPEG conversions), 43 newly derived quantitative plots on unchanged archived evidence. The 14 unavailable historical media cases remain explicitly excluded. Atlas manifest and offline viewer saved to [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase11_Final_Atlas_20261218.

No raw inference, training, model modifications, public upload or publication. The independent synthesis audit and final charts preserve the no-new-promotion decision and reference limitations.
The modular, native LaTeX Phase 11 technical report contains 29 substantive sections, 21 numbered native equations, the one-sentence 12-phase roadmap and all 127 captioned figures. Local path: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase11_Final_Report_20261218/DriveScene_V2_Phase11_Technical_Report.pdf. Verified 142 rendered pages, no missing/duplicate figure captions, no out-of-page text or unresolved TeX overfull/missing-character warnings.

PDF SHA-256: 1716134db4527d06c000656f6ae9570e25b1893334261b76ae5000f0ff16d068. Atlas manifest SHA-256: 6e304feb5ddb7146a8d05296df2617d8fec12cb9bac6539949cc96a4b481d430. Source and separate section files, Markdown companion, exact PDF figure page index, archive manifest, reproducible generators, build logs, QA renders and receipts remain local; compact receipts under docs/V2/phase11_final_documentation.

Bounded Phase 11 research/documentation complete. Independent Tesla reference and held-out generalization, causal attribution and full reproducibility/benchmarking are not certified. Phase 12 is not started by this work. No Git commit/push.


## Additional recovered historical records

The specific first research revision was not verified. These documents retain their original explicit dates and scope where present; their placement is not an inferred experiment order.


**Supporting historical record:** [phase11_final_synthesis_source__Phase11_Technical_Review_Draft.md](History/Recovered_Notes/phase11_final_synthesis_source__Phase11_Technical_Review_Draft.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: phase11_final_synthesis_source__Phase11_Technical_Review_Draft.md</summary>

##### DriveScene V2 — Phase 11: System-level synthesis and architectural evaluation
Michael Arrant | 18 December 2026 | Technical review draft — PDF not generated

Project: https://github.com/HiHammy/DriveScene_V2

##### Executive disposition
Phase 11 is a retrospective, evidence-led evaluation of the complete research campaign. It is not another hyperparameter sweep. Prior Phase11 preliminary work was already substantial (45 paired contrasts, 3,603 threshold flags, 38 reviewed numerical cases); the new analysis brings this together with Phase1/2, corrected Phase9, and the completed Phase10 closure. The retained experiment archive was not changed.

No new inference, training, model fitting, thresholds or test-set tuning was performed. The bounded analytic checkpoint is verified; user scientific/editorial review and PDF preparation remain open.

##### 11A — Inventory and integrity
Rechecked 901 archived provenance entries referencing 872 unique files (374,438,337 bytes), all passed. 416 of the recorded entries are Phase10 closure checks; 32 of those are historical integrity snapshots, not independently pre-specified truth. The 108-row artifact inventory includes all ten phase logs and selected numerical evidence, sources, receipts and verification records.

This is not an exhaustive byte-for-byte audit of every raw dataset, every video, or every experimental checkpoint. The full raw data are retained in respective phase archives. The 122 directly used analysis files were separately hashed and checked. The existing Phase9 correction supersedes the historical wrong ellipse-membership coverage; do not use the 100% archived result as model performance.

##### 11B — Controlled comparison structure
The master ablation matrix contains 338 comparison/diagnostic rows, including 45 prior matched contrasts. The supplementary historical Phase10 matrix contains 330 rows from six archived summaries; it is separate because not all rows represent independent experiments and some are derived from repeated methods, rates and metrics. Comparisons use named cohorts, units, denominators, baseline/candidate labels, uncertainty when archived, and provenance.

Phase1 is a descriptive support audit, not a controlled ablation in this matrix. The original 45 intervals are exploratory cluster bootstrap intervals; correlated frames and multiple comparisons cannot be treated as independent evidence. Neither direction of one metric nor a confidence interval alone passes an engineering promotion gate. Phase9 membership correction rows are evaluator diagnostics, not algorithm gains.

Ten representative comparisons form the decision register:
1. P2 raw vs adapted metric depth: point-weighted holdout MAE 4.714 to 2.856 m; equal-bin MAE 8.121 to 6.940 m. Two historical scenes, sparse LiDAR-projected support; 40–60 m MAE worsens 9.926 to 10.950 m. Global averaging can hide a range-specific regression.
2. P3 point vs surface representation: OCC recall 0.474% to 23.096%, FREE recall 61.476% to 61.267%, false FREE 5.637% to 4.709%, false OCC 0.032% to 0.678%. Sparse supported cells only. Adding aligned temporal carry raises FREE recall to 64.570% but false FREE to 5.772%; physical safety is not established.
3. P4 isolated GMC toggle (large_full vs large_full_gmc): IDF1 48.903% to 48.864%; paired interval on delta spans zero. Switch rate did not improve. The DS-Track-A design comparison separately improves historical IDF1 45.296% to 47.686%; that design bundle is not a single-variable toggle. Phase4P did not pass promotion.
4. P5 TTL1 to TTL2: supported natural-gap coverage 69.53% to 87.55%; unanchored per observed burden 13.53% to 24.75%. Different denominator for support and burden; more memory is not automatically better. Phase5H MLP relevance gate passes original point-estimate criteria, while log intervals cross required gates.
5. P6 CV-KF to HGB-L1 on 1,951 matched labeled velocity rows: vector error 2.317 to 1.574 m/s; closing error 2.071 to 1.351 m/s. Provisional research estimator only; insufficient genuine history returns unavailable.
6. P7 CV-KF to CV-HGB on 3,370 matched anchors: 3 s absolute ADE 6.993 to 5.687 m, displacement ADE 4.162 to 1.629 m. LSTM can be better on some metrics but was not promoted across the original frozen gates. Same-anchor and motion-regime controls are essential.
7. P8 fixed circle to conditioned propagated ellipse: joint coverage 94.54% to 93.03%, mean area 1,513.15 to 607.25 m² on 7,892 matched transfer windows. This is a bundled design comparison, not isolation of shape versus conditioning. Region size and coverage are separate objectives; no calibrated collision probability.
8. P9 clearance guard: adapted false FREE 18.13% to 10.55%, combined 9.00% as separate historical arm. None pass the frozen <=2% gate. Guards withdraw FREE to UNKNOWN; not evidence of road readiness or safe traversability.
9. P10 coordinate restoration against same-history raw robust prediction: 20.635 to 23.677 px detector-proxy FDE, +3.042 px; 54/63 clip means worse. No calibrated metric Tesla forecast accuracy.
10. P10 adaptive detector scheduling: D8 92.314% proxy agreement vs adaptive 90.041%, 2.274 percentage point pooled loss (gate 2 pp). Scoped compute 128.252 to 120.979 ms, 5.67% saving. Distinct timing cohort of four clips; not a whole-pipeline throughput measurement. Candidate rejected; retain D8 reference.

The exact decision matrix and matched support are in editorial_evidence/selected_controlled_ablation_register.csv. Some comparisons intentionally compare alternative component designs rather than strictly single-parameter ablations; the distinction is explicitly recorded.

##### 11C — Failure evidence and new sensitivity analyses
The unified register has 4,658 heterogeneous evidence rows across all ten phases, including original 3,603 diagnostic flags, 31 Phase1 annotation-support discrepancies, one Phase2 range regression, 25 Phase9 selected review/context rows, and 998 Phase10 frame/clip/arm diagnostic rows. This is an index of diagnostic records, not a count of distinct failures, crashes, or failure prevalence.

The 38 deterministic historical review cases have source-backed numerical assessments; 24 exact visual panels are retained/hashes confirmed; 14 exact-media cases remain unresolved. The fifteen selected Phase9 geometry plates are verified against original hashes.

Error propagation: for a future time t, with initial anchor error a and displacement error d(t), absolute error e(t) = a + d(t), so ||e(t)||² = ||a||² + ||d(t)||² + 2 a·d(t). All 18,002 archived method-window rows reconcile (maximum squared identity residual 1.364e-12 m²). On Phase7 confirmation CV-HGB, mean anchor squared 51.907 m², displacement squared 14.054 m², cross 0.262 m²; total 66.223 m².

The anchor contribution is approximately 78.4% of this ratio of pooled squared components, not an additive fraction of ADE. Even replacing the anchor with reference truth can worsen individual ADE because errors sometimes cancel; CV-HGB oracle anchor worsens 10.45% of windows, CV-KF 25.79%. Phase9's analogous absolute-versus-displacement ranking reversal supports this interpretation.

Neither identity nor oracle experiment establishes a unique upstream causal attribution to depth alone.

Measurement robustness (new, P10): on seven historical nuScenes recording logs, D2 proxy agreement minus projected reference recall remains +35.67 to +39.02 pp after omitting any one log. Exploratory 10,000-draw seven-log bootstrap interval +32.24 to +41.19 pp. Different reference target populations mean this is a contrast, not a calibrated estimator bias. The reference-supported cohort is historical, not independent Tesla human truth.

Metric forecast robustness (new): the P10 robust gate loses to prior LSTM by 1.334 m pooled 3 s displacement FDE; leaving out any one log leaves +1.034 to +1.534 m worsening. That does not overturn the original CV-HGB provisional research choice, which was made using all predeclared gates and distinct metrics. It rules out promoting the new robust-gate candidate under the current evidence.

Tesla coordinate forecast robustness (new): pooled candidate minus same-history raw robust baseline +3.042 px; equal-clip weighting +4.974 px. Leaving out any one clip leaves +2.787 to +3.173 px. All three provisional chronology groups have positive pooled deltas (5.280, 8.143, 2.035 px; unequal clip/anchor counts). This negative result is robust to those weighting and omission checks, not independent-drive validation or metric truth.

Cadence weighting (new): adaptive loss 2.274 pp pooled, 2.073 pp equally weighted across 64 clips with eligible references, one additional processed clip had zero reference boxes. 31/64 eligible clips have loss >2 pp, a descriptive clip threshold, not the frozen cohort acceptance criterion. Fixed D6 and D4 equal-clip losses 4.203 and 7.832 pp; pooled 2.404 and 5.468 pp.

Adaptive timing savings vary across four timed clips x two repeats, with some paired runs slower than baseline. Quality and timing cohorts must remain distinct. No candidate passes the pooled gate, irrespective of selective group or clip reporting.

##### 11D — Final architecture recommendation (provisional research scope)
Retain the modular image-space perception, calibrated geometry where actually supported, tri-state occupancy, provisional DS-Track-A tracker, separate observed/hypothesis layers, provisional MLP relevance and HGB velocity estimator, CV-HGB forecast, conditioned ellipse as research uncertainty representation, and D8 detector cadence reference for the studied Tesla replay.

This is a research component recommendation, not a claim of seamless raw RGB integration or production qualification. The component-specific evidence, alternatives, interfaces, unresolved issues, and original promotion restrictions are preserved in editorial_evidence/architecture_decision_register.csv. Do not adopt Phase4P, Phase9 adaptation or guard, Phase10 robust forecasts or lower/adaptive cadence as new defaults on consumed evidence.

Do not silently collapse dataset-specific model contracts into one system.

##### Research gaps and stop decision
Eight explicit gaps are in editorial_evidence/research_gap_register.csv. Most consequential remaining questions require independent new evidence: blind Tesla reference labels, verified independent drive holdout, camera/pose/range calibration, and fresh cross-dataset reference support. Fourteen exact historical media cases are unresolved; numerical assessment and source hashes do not constitute human pixel review.

Phase3 original dense intermediate arrays were not all saved; prior Phase9 oracle/gating experiments identify contributing mechanisms but do not establish all causes. A new experiment on the same consumed data would not resolve these blockers. Full raw-RGB frozen reproduction and controlled full-pipeline timing are assigned to Phase12, not claimed here. No new arbitrary sweep is justified at this checkpoint.

##### 11E — Documentation and evidence
17 new individual PNG plots have figure IDs, source paths, hash records and decoded-file verification. All were reviewed as layout thumbnails; the original PNGs are individually saved in editorial_evidence/individual_figures. Historical data and media remain in their original archives and are referenced, not duplicated or uploaded.

The checkpoint includes all analysis scripts, matrix and register CSVs, source manifests, prior failed implementation logs, and numerical verification receipts. The first three builder attempts stopped due to tuple/column/undefined-per-clip-rate handling, not altered experiment outcomes. The fourth run preserved all 901 matches and handles the zero-reference clip explicitly.

The report draft, user review and final PDF are separate from technical analysis; no PDF generated yet.

Open `phase11_checkpoint_receipt.json`, `key_synthesis_findings.json`, `master_ablation_matrix.csv` and `editorial_evidence/figure_manifest.csv` for exact numerical values and provenance. This Markdown is the checkpoint narrative, not a final publication-ready technical report.

</details>


**Supporting historical record:** [phase11_swarm_evidence__README.md](History/Recovered_Notes/phase11_swarm_evidence__README.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: phase11_swarm_evidence__README.md</summary>

##### Swarm evidence checkpoint — Phases 11/12
All experiments here were executed on the workstation without competing for GPU inference. Inputs came from immutable retained ledgers and frozen checkpoints. Raw outputs remain local at [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase11_Audit; manifests give their exact paths relative to each named swarm directory. No Phase11 or Phase12 closure yet.

Original CARLA holdout (80 episodes, 40 paired scenarios): 2,796 eligible actor-frame rows; 2,678 raw detections matched and 2,629 DS-Track-A matched (in this cohort, 49 raw-only and no track-only); 2,531 scored motion histories and 2,195 supported future labels/uncertainty rows. These are matched records, not 2,796 independent actors.

HGB vs CV-KF absolute ADE 12.73 -> 10.97 m while displacement ADE worsens 1.61 -> 2.97 m; CV-KF true-anchor diagnostic 1.61 m, oracle velocity alone worsens absolute ADE. Errors may cancel; no attribution solely to depth. Conditioned ellipse smaller (539 vs 1,513 m2) at 100% joint coverage on scored windows, but exact intersection missed 11/90 positive actual-disk rows versus 0/90 for outer intersection at substantially more false positives.

Decision intersection is not risk probability, uncertainty scored only on matched future labels, no safety conclusion.

Error propagation: 18,002 method-window rows and 23,676 uncertainty rows across two separate NuScenes cohorts with no overlap in scenes or logs. Exact per-window squared-error decomposition, not additive ADE. Phase7 CV-HGB anchor squared contribution / absolute squared error ~78.4%; cross terms remain explicit and can be negative. Phase8 transfer conditioned-ellipse coverage 93.0% overall but 76.6% at reference anchor error >=10 m.

This stratum uses truth labels; never an operational filter. All 169 numeric checks passed.

CPU-only bounded forecast-stage benchmark: 504 calls, 84 parity checks, 14 contention gates passed, 773 unique windows in 51 scenes. Includes only resident forecast stage, not end-to-end pipeline FPS; CV-KF consumes precomputed state, CV-HGB includes velocity model. Timing noise varies with hardware/system load.

Phase12 second original evaluator replay: same host, 58 scenes, 2,327 frames, 7,835 available metric observations and five fixed estimators. 723,857 numerical fields verified, four primary CSVs byte-identical; 232 historical manifest inputs independently hashed, no mutation. This begins from archived actor observations, not raw images or an independent machine. Motion baseline negative result preserved.

The first Phase7 feature-to-trajectory reproduction is separately documented.

The fresh Phase9 expansion, raw-image reproduction, personal-footage Phase10 and full causal/qualitative review are outstanding. Do not interpret completed numerical execution as generalization or deployment acceptance.

</details>


**Supporting historical record:** [forecast_benchmark__README.md](History/Recovered_Notes/forecast_benchmark__README.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: forecast_benchmark__README.md</summary>

##### Phase 12 computational benchmark — Phase 7 forecast head
**Status:** PASS_BOUNDED_INFERENCE_MICROBENCHMARK, numerical parity and contention gates passed.

##### Research question
What resident-memory CPU computation cost is incurred by the selected frozen forecast implementations when every algorithm receives the same pre-sliced historical window and returns six forecast XY points? How does this vary between a single-window call and a 128-window batched call? This is a stage-level latency/throughput study; not comparative camera-to-trajectory throughput.

##### Test design and provenance
- Exact frozen Phase 7 scaling-confirmation checkpoints from 194 training scenes and saved feature-to-trajectory evaluation inputs. Source, checkpoint, input, frozen selection, split and archive-output hashes checked before execution. No fit, checkpoint changes, or new prediction tuning.
- Intel Core i7-9700K CPU, 8 physical/logical cores; WSL Ubuntu, one CPU logical core pinned; nice priority +10; CPU-only, BLAS and PyTorch threads limited to one; exact package versions in protocol.json and threadpools.json.
- 7 methods × 2 batch sizes × 6 predetermined data blocks × 6 repeats = 504 timed invocations. Every method receives identical batch content and size at each block/repeat. Method order cyclically rotated and alternately reversed, with 3 warm-up calls per method and batch-size group before timing. Model loading, inputs and batches already resident.
- 773 distinct saved windows, covering 51 of 58 original confirmation scenes. Deterministic windows spaced across archival row order without label-based selection. Sample manifest records exact scene, frame, track IDs.
- Numerical parity 84 method/batch/block checks; all passed, maximum absolute world-coordinate deviation 4.83e-6 m against archived predictions (frozen tolerance 1e-4 m). Tiny floating differences can arise from batching arithmetic. 
- Simultaneous per-call wall and process CPU time. Every group passed preregistered contention gate (median processCPU/wall >=0.90, at least 80% of calls >=0.80). The host was not an independently isolated idle machine: other jobs, including the CARLA workflow, were active or could intervene; success means this bounded observation passed a contention screen, not an idle-host certification.
- Benchmark computation (validation and timing) 1.04 s; whole invocation including loading, validation, timing, and plotting ~5.51 s observed by process tool. No GPU, no new raw-camera processing, no interference with existing Phase9 outputs.

##### Measured wall-clock latency
Median in milliseconds, 36 calls per method and batch size. Batch-128 total is latency per batched call; amortized values are divided by 128, not a single streaming-window latency.

| Method | Single (ms) | 128-window batch (ms) | Amortized ms/window at 128 |
|---|---:|---:|---:|
| Hold | 0.01431 | 0.02706 | 0.000211 |
| CV-KF | 0.00544 | 0.01639 | 0.000128 |
| CV-HGB | 1.79409 | 3.02723 | 0.023650 |
| MLP | 0.25872 | 0.42516 | 0.003322 |
| GRU | 0.49722 | 0.90652 | 0.007082 |
| LSTM | 0.47197 | 0.91159 | 0.007122 |
| Direct HGB | 1.67036 | 9.17067 | 0.071646 |

The LSTM has 3.80x lower median per-call latency than CV-HGB in the single-window setting and 3.32x lower in the 128-window setting (given the included operations). CV-KF uses already computed state and costs far less; its upstream Kalman update is not benchmarked. CV-HGB invokes the frozen velocity estimator once per forecast input window; no precomputed velocity optimization is assumed in this microbenchmark.

Direct HGB evaluates six horizons and includes horizon-feature broadcasting. Neural methods include input normalization and world-coordinate transformation. MLP intentionally consumes no recurrent state even though the input windows are the same.

##### Accuracy/compute interpretation
On the separately archived full labeled confirmation cohort (3,370 windows), LSTM absolute 3s ADE was 5.657 m, displacement ADE 1.549 m; CV-HGB absolute ADE 5.687 m, displacement ADE 1.629 m. LSTM's absolute error advantage is very small (0.031 m); these point summaries do not establish a significant accuracy benefit.

The compute numbers are from a 773-window subset and the quality numbers from the full labeled set, not a matched speed/quality subpopulation. Point estimates indicate a useful candidate for full-system profiling, not an architecture-promotion conclusion.

##### Limitations and next benchmark
- This benchmark is resident-memory CPU forecasting, **not** end-to-end real-time performance, GPU timing, vehicle deployment latency, or an inference total including disk, camera decoding, upstream detection, depth, tracking, feature construction, batching/queuing, and scoring.
- All methods start after feature extraction; CV-KF consumes state already present in the archive and CV-HGB performs velocity prediction; their measured costs cannot be compared as total tracker runtimes. Identical tasks and output dimensions, not identical upstream computational history.
- 36 calls per group across 6 repeated input blocks: reported sample p95 is descriptive, not guaranteed production tail latency. No independence claim for repeated measurements of identical blocks. Short-run timer overhead affects the fastest baselines particularly.
- Sustained thermal behavior, variable actor count, interleaved camera pipelines, realistic system load and real-world memory pressure have not been stress-tested. For final system claims run a longer controlled benchmark after Phase9 on an idle machine with frozen camera input and synchronized GPU timing, monitor resource occupancy and wall latency by stage, warm and cold start separately, and retain frame-level throughput, latency and reference output parity.

##### Files
- benchmark.py, protocol.json: executable and exact pre-timing design
- sample_manifest.csv, prediction_parity.csv: input and correctness evidence
- timings.csv, benchmark_summary.csv, forecast_latency.png: raw/summarized performance evidence
- status.json, threadpools.json: result and runtime configuration
- accuracy_latency_tradeoff.csv: archived overall quality metrics alongside independent latency summaries (different cohorts explicitly labeled)
- artifact_manifest.json: integrity hashes from verification pass

</details>


**Supporting historical record:** [motion_reproduction__README.md](History/Recovered_Notes/motion_reproduction__README.md)

Surviving record; no earlier Git revision was established for this copy. Its explicit source dates govern interpretation.

<details>
<summary>Read the saved record: motion_reproduction__README.md</summary>

##### Phase 12: sealed motion evaluator reproducibility

**PASS — actual executed replay, not a report-only check.**

The unchanged Phase67 causal motion evaluation code was replayed from retained 3-D actor observations, ego poses, and nuScenes metadata. The source SHA matched the previously frozen confirmation selection. The experiment used a separate sibling output root, one low-priority CPU thread (nice 15), and no GPU. It did not modify original archive inputs or output files.

- 58 fixed confirmation scenes, 2,327 frames, 7,835 observations with current metric measurement.
- 5 fixed causal estimators, each evaluated on 4,089 common-valid-history rows.
- 232 original input-manifest path/hash pairs verified before execution.
- 723,857 numeric CSV values checked; four primary CSV files byte-identical to archived results.
- The original output hashes remained unchanged; all substantive summary fields and the original self-test exactly matched.
- Path-normalized input manifest matched the original; differences in output manifest path strings are expected because the replay output root is isolated.
- Replay plus comparisons took approximately 15.07 seconds.

| Estimator | Vector MAE (m/s) |
|---|---:|
| Zero velocity | 1.510824 |
| Finite difference | 4.268957 |
| EMA | 2.910433 |
| Weighted least squares | 3.014109 |
| CV-KF | 2.325183 |

This is a negative result for dynamic motion estimators on this aggregate cohort, not evidence of their improvement. The evaluator is reproduced exactly; the result is not reinterpreted as a model-selection gate.

##### Limitations

This is same-host reproduction with archived perception/actor observation inputs, not raw RGB, a clean-machine deployment or new training. The two nuScenes metadata hashes were not part of the historical input manifest; the current hashes are recorded and remained unchanged during replay, but historical byte identity of those metadata files cannot be asserted.

##### Files

- `run_motion_replay.py`: experiment driver, verifies source/archived output/input hashes and executes unchanged frozen source in isolated directory.
- `protocol.json`: frozen replay provenance and environment.
- `verification.json`: full numerical parity and output hashes.
- `replay_outputs/`: newly generated evaluation files.
- `replay.log`: original evaluator stdout/stderr.
- `status.json`: terminal status.

The evidence is retained locally; no repository edit, commit, or push was performed.

</details>


Full local-note provenance: [Recovered_Notes_Index.md](History/Recovered_Notes_Index.md).


## Supporting document register

Full archived versions, including amendments that may have been made after initial creation. Click through for the complete surviving records.

- [phase11_final_synthesis_source__Phase11_Technical_Review_Draft.md](History/Recovered_Notes/phase11_final_synthesis_source__Phase11_Technical_Review_Draft.md) — local / archival record; exact initial revision not established.
- [phase11_swarm_evidence__README.md](History/Recovered_Notes/phase11_swarm_evidence__README.md) — local / archival record; exact initial revision not established.
- [forecast_benchmark__README.md](History/Recovered_Notes/forecast_benchmark__README.md) — local / archival record; exact initial revision not established.
- [motion_reproduction__README.md](History/Recovered_Notes/motion_reproduction__README.md) — local / archival record; exact initial revision not established.

## Evidence retention and limitations

- The original historical log is unchanged in docs/V2; the previous published phase log is kept next to this journal. No source workstation document was overwritten or moved.
- Commit timestamps establish record order, not exact experiment wall-clock timing. Checkpoints, protocols and negative outcomes retain their original wording and caveats.
- Technical report conclusions are retrospective; the report is not used to invent a contemporaneous entry. A missing record remains missing.
- The [raw numerical data and result index](Data_and_Results.md), [visual gallery](Visuals.md) and [report generation source](Report_Source.md) remain separate evidence layers.
- See the [execution-log index](History/Execution_Log_Index.md) for archived console output and scope.
