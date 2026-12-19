# DriveScene V2 | Phase 11 Technical Research Report

Michael Arrant — December 18, 2026

127 individual evidence figures; see adjacent atlas.

## What is DriveScene?

DriveScene V2 is Michael Arrant's independent camera-centric autonomous-perception research project. It investigates how camera observations, semantic segmentation, detection, calibrated geometry, temporal association, spatial memory, velocity, prediction and uncertainty interact in a modular perception stack. The research objective is to understand and measure each interface: which components add useful evidence, which create failure modes, and where the limits of the available reference data prevent stronger conclusions. This is not a road-ready autonomous-driving system, a planner, or safety certification.

DriveScene V1 began with image-space perception and multi-object tracking using YOLOv8m and ByteTrack on BDD100K. V2 extends that foundation toward metric coordinates, sparse occupancy evidence, custom temporal association, persistent state, motion and future uncertainty. It deliberately uses different evidence sources for different claims: BDD100K for annotated image-space perception; nuScenes for calibrated cameras, LiDAR, ego pose and temporal reference; CARLA for controlled simulated challenges; and personal Tesla dashcam recordings for real-world domain transfer. A pixel track, a projected reference, a sparse occupancy mask and an independently verified physical trajectory are not interchangeable.

### Why Phase 11 was chosen

Phases 1–10 generated a large body of experiments, but isolated test reports do not automatically establish that the full architecture is justified. Phase 11 consolidates the existing evidence, reconciles contradictory metrics, and tests how robust the most consequential conclusions are to sample support and aggregation. It asks which design choices should be retained, which failed their gates, and which questions cannot be resolved without new external reference data. Unlike Phase 10, the emphasis is synthesis, not another broad model or threshold sweep.

The work consists of a substantial historical Phase 11 preliminary archive plus a new synthesis. It preserves the distinction between originally frozen experiments, retrospective diagnostics performed later, and newly acquired independent data. No new training, model inference, thresholds, or independent cohort were introduced in this phase. The conclusions therefore describe research evidence, not model deployment readiness.

Evidence: Phase 1–10 project logs; phase9_to_12_closeout_checklist.md; Phase11_Technical_Review_Draft.md; phase11_checkpoint_receipt.json.

## The twelve-phase research roadmap

This report covers Phase 11 in depth. The other phases are summarized in one sentence each to explain the dependencies and keep the report standalone. Phase 12 remains integration and reproducibility work, not a declaration that full end-to-end reproduction has already been achieved.

| Phase | Purpose |

| --- | --- |

| 1 — Semantic perception | Learn and evaluate road, drivable-area and lane segmentation in image space. |

| 2 — Metric geometry | Use camera calibration and depth references to place observations in metric coordinates where supported. |

| 3 — Occupancy | Convert aligned geometry and perception into explicit FREE, OCCUPIED and UNKNOWN evidence. |

| 4 — Tracking | Associate detections over time using motion, appearance, identity state and controlled tracking comparisons. |

| 5 — Persistent state | Maintain observed and hypothesized actor and occupancy evidence separately through temporarily missing observations. |

| 6 — Velocity | Estimate causal metric actor velocity and closing motion from noisy genuine measurements. |

| 7 — Forecast | Compare causal kinematic and learned future trajectory predictors across horizons and motion regimes. |

| 8 — Uncertainty | Propagate future uncertainty and compare region coverage and geometric conflict flags without claiming calibrated risk. |

| 9 — Simulation | Evaluate frozen components against controlled CARLA challenges and reference-supported transfer experiments. |

| 10 — Personal footage | Investigate real-world domain transfer, measurement truth, causal forecasting and detector scheduling on Tesla recordings. |

| 11 — System synthesis | Reconcile controlled comparisons, failure mechanisms and architecture decisions across the first ten phases. |

| 12 — Reproducibility and integration | Consolidate the research artifacts, complete bounded frozen pipeline reproduction and controlled benchmark work, and prepare final documentation. |

Phase 11 does not supersede original Phase 1–10 experimental reports. It establishes a cross-phase evidence layer. The original model checkpoints, archived results, failed candidates, videos and timing scopes remain intact.

Evidence: DriveScene V2 phase logs and original closeout checklist; Phase 10 final research disposition; Phase 11 project log.

## What Phase 11 established

| Result | Verified scope |

| --- | --- |

| 901 / 901 provenance entries | 872 unique selected files; 374,438,337 bytes hashed. |

| 338 consolidated rows + 330 supplementary rows | 668 comparison and diagnostic records, not 668 independent experiments. |

| 10 decision-level comparisons | Named controls, alternatives, criteria, support, restrictions and dispositions. |

| 4,658 failure-evidence records | Heterogeneous flags, review cases and reference-supported diagnostic units; not incidents or rates. |

| 18,002 trajectory method-window rows | Reconciled the exact squared-error identity. |

| 15,941 Tesla forecast anchors | Correlated detector-target matched endpoints across 63 clips. |

| 195 paired quality rows / 24 timing pairs | 65 processing clips for quality; four clips x two repeats for latency, kept separate. |

| 17 checkpoint quantitative plots, expanded final atlas | Additional figures and exact historical panels indexed individually in this report. |

### Most consequential result

The new retrospective sensitivities strengthen the Phase 10 negative results. D2 agreement with the dense detector proxy remains far higher than projected-reference recall when any one historical recording log is omitted. The new metric robust gate remains worse than a strong previously learned trajectory baseline under each single-log omission. Tesla coordinate restoration remains worse than a simpler raw robust history method under each single-clip omission and equal-clip weighting. Adaptive cadence remains outside the frozen 2 percentage point pooled agreement criterion while yielding only modest scoped measured latency savings. No new promotion is justified.

### Research completion versus qualification

The bounded Phase 11 analytical campaign is complete at the verified scope. The research architecture recommendations remain provisional and component-specific. Independent Tesla human labeling, verified drive-level holdout, calibrated Tesla pose/range, complete causal attribution and broad end-to-end reproducibility remain unestablished. Preserving these limitations is an engineering result, not evidence that the report failed.

Evidence: analysis_summary.json; editorial_summary.json; phase11_checkpoint_receipt.json; key_synthesis_findings.json.

## Study design, datasets and reference contracts

| Dataset / domain | Permitted measurement | Boundary |

| --- | --- | --- |

| BDD100K | Annotated image-space lanes and regions | Annotation semantics do not guarantee physical lane topology. |

| nuScenes | Calibrated projections, sparse LiDAR or actor reference, temporal pose | Reference support varies by range, visibility, scene, recording log and task. |

| CARLA | Controlled simulator conditions, eligible actor and projected geometry references | Simulator truth/support does not establish real-world external generalization. |

| Tesla personal footage | Detector proxies, image-space residuals, chronology and scoped measured timing | No independent verified box/identity ground truth or metric depth/pose calibration. |

Grouping and denominators are integral to each measurement. A scene may contain many frames, a frame may contain numerous cells or actor boxes, and an actor may appear at many time points. Adjacent temporal windows share observations. Logs may contain multiple scenes. Treating all windows, pixels or cells as IID data would dramatically overstate effective sample size. Phase 11 keeps source grouping intact, preserves original exploratory intervals and does not pool unlike reference populations.

The evaluation philosophy is to compare a candidate and named control on common, predeclared reference support whenever possible. Where different target populations are intrinsic to the calculation, such as dense detector agreement versus official projected-box recall, the contrast is explicitly diagnostic and its denominator is not hidden. Where an experimental bundle changes several elements, it is a comparative design rather than a single-factor causal ablation.

$$
\hat m=\frac{\sum_{i\in\mathcal S} n_i}{\sum_{i\in\mathcal S} d_i}
$$

A pooled rate uses its predeclared eligible denominator d_i. Equal-cluster means answer another question and should be shown separately. A sample with d_i=0 cannot contribute an individual rate.

$$
\Delta=m_{\mathrm{candidate}}-m_{\mathrm{control}}
$$

Candidate-minus-control is the signed contrast. Higher or lower is desirable only for the named metric; a favorable signed delta does not automatically satisfy a multi-metric acceptance gate.

Evidence: phase11_final_synthesis_v4.py; historical_hash_rechecks.csv; master_ablation_matrix.csv; selected_controlled_ablation_register.csv.

## 11A: verify and inventory the archive

The investigation recovered prior Phase 11 preliminary work instead of repeating it. The early Phase 3–8 archive held 45 paired contrasts, 62 archived numerical parity checks and 160 source-file hashes; portable reproduction later checked 315 scalar values. Its 3,603 threshold flags and 38-case shortlist were deliberately separate from a random sample of typical driving. Later work added early Phase 1/2 descriptive audits, a CARLA integration audit, a motion evaluator replay, a forecast microbenchmark, a targeted numerical case review and a metric trajectory decomposition.

For the final synthesis every listed historical provenance expectation in the selected manifests was checked against the current file bytes. The result was 901 successful entries covering 872 unique files and 374,438,337 unique bytes. Phase 10 contributed 416 entries, including 32 prior snapshot hashes; those are integrity checks of archived outputs, not independent expected physical measurements. The explicit 108-row artifact inventory contains each phase log, selected numerical evidence, receipts, scripts and correction records. The 122 inputs used directly in the synthesis were separately recorded.

$$
H(f)=\operatorname{SHA256}(\mathrm{bytes}(f)),\qquad H_{\mathrm{now}}=H_{\mathrm{recorded}}
$$

Equality verifies the presently inspected file against the recorded digest. It does not prove the measurement is physically accurate, the source is complete, or a model reproduces from clean raw inputs.

The prior Phase 9 9X archive full integrity audit encompassed 61,562 current files (16.40 GiB), no unexpected historical differences. That older broader audit remains separate from this selected rehash. We did not scan every raw image, video, model file or all project storage from scratch; nor did we move private data off the workstation. The final Phase 11 checkpoint also verified 184 follow-up source and selected figure assertions. Multiple references to one file must not be counted as unique independent evidence.

### Implementation and retry provenance

Three preliminary consolidation script attempts stopped because of ordinary implementation issues: tuple versus keyed row representation, a pandas column-name collision, and undefined per-clip rates for a clip with zero eligible detector references. The fourth attempt resolved those issues, repeated the 901 archived checks successfully, and reconciled the intended aggregate metrics. These are software-processing repairs, not experiment retuning; failed logs are retained. Zero-reference clips remain visible in processing coverage and excluded from equal-clip rate calculations.

Evidence: 11A_integrity_summary.json; experiment_artifact_inventory.csv; historical_hash_rechecks.csv; analysis_input_manifest.csv; final_reconciliation_checks.csv; phase11_project_log.md.

## 11B: build a defensible comparison register

The 338-row master matrix normalizes the previous 45 paired contrasts together with Phase 2 calibration, Phase 9 geometry and robustness, corrected uncertainty membership, and Phase 10 final measurement, forecasting and cadence conclusions. The separate 330-row history matrix covers six archived post-pilot Phase 10 summaries (motion, SIFT, low cadence, mixed cadence, forecast and Kalman diagnostics), using named common supports where recoverable. The Kalman summary has repeated baselines with metric-specific support, so the source is indexed and not treated as a new arbitrary pairing.

Neither count equals the number of new experimental campaigns. Many rows measure multiple outcomes for the same intervention and some are evaluator corrections rather than model comparisons. Phase 1 is handled as a descriptive audit because the selected recovered ledger does not define a matched control. The register records phase, cohort, metric, unit, baseline, candidate, signed delta, denominators and clustering, archived interval when appropriate, scope, source, and whether the direction is favorable for that metric. No aggregate score mixes IoU, pixel FDE, metric FDE, runtime and occupancy cell recalls.

$$
\widehat{\Delta}^{*(b)}=\hat m_C(\mathcal L_b)-\hat m_B(\mathcal L_b),\qquad \mathcal L_b\sim\mathrm{Resample}(\mathcal L)
$$

Paired bootstrap samples resample matched scene/log/scenario clusters, not individual pixels or windows. The 2.5th and 97.5th percentiles are exploratory intervals when cluster counts are small or logs previously exposed.

| Register group | Rows |

| --- | --- |

| Phase 2 | 21 |

| Phase 3 | 12 |

| Phase 4 | 6 |

| Phase 5 | 9 |

| Phase 6 | 4 |

| Phase 7 | 12 |

| Phase 8 | 2 |

| Phase 9 | 155 |

| Phase 10 closure | 117 |

| Master total | 338 |

| Phase 10 historical summary supplement | 330 |

Ten comparisons were selected for the principal engineering decision register. This selection is editorial and retrospective, not a new preregistered experiment. It includes several isolated switches, several estimator substitutions on matched targets, and several policy/design bundles. Original frozen gates, independent data limits and negative outcomes remain in force.

Evidence: master_ablation_matrix.csv; editorial_evidence/phase10_historical_matched_contrasts.csv; editorial_evidence/selected_controlled_ablation_register.csv.

## Phase 1: segmentation and label support

The first upstream limitation is visible in the lane segmentation ledger. A recovered checkpoint was evaluated on 1,000 development images. This is not exact parity with the lost original checkpoint or an independent evaluation. Recomputed pooled lane pixel IoU was 0.350115, recall 0.70694 and precision 0.40956. The per-image table contained 8 annotated-positive images with zero intersection and 23 images with predicted lane pixels despite absent annotated lane pixels. These 31 records prioritize review; they do not prove that a physically visible road lane was missed or falsely invented.

$$
\mathrm{IoU}=\frac{|\widehat L\cap L|}{|\widehat L\cup L|}=\frac{TP}{TP+FP+FN}
$$

The ground-truth annotation L is the reference in this calculation. An absent annotation cannot alone establish the absence of a physical lane.

| Annotated lane support | Images | Pooled pixel IoU |

| --- | --- | --- |

| Absent | 55 | 0 (no labeled positives) |

| 1–999 pixels | 209 | 0.29946 |

| 1,000–2,999 | 502 | 0.33348 |

| 3,000+ | 234 | 0.37862 |

Low-support images have poorer overlaps than the largest labeled region stratum. This is descriptive and could reflect annotation sparsity, geometry, distance, image visibility and model behavior. It is not an isolated causal lane-occlusion mechanism. Segmentation is retained as a research input but phase-one topology, lane association and current-image boundaries are still not independently qualified. The next credible improvement would target a well-defined semantic and lane-geometry reference, not maximize one pooled IoU metric alone.

**F001: Lane support sensitivity** — Recovered 1,000-image development checkpoint; zero-support stratum is not physical lane truth.

Evidence: 11B_early_phases/phase1_summary.json; phase1_lane_support_strata.csv; phase1_lane_flagged_images.csv; Phase1 project log.

## AB01: depth calibration and range effects

The purpose of depth calibration is to transform relative predictions into useful metric measurements when camera and reference geometry permit. The controlled historical comparison uses raw versus adapted depth over two frozen nuScenes mini scenes, 81 frames and 212,778 projected LiDAR points. Points share scenes and image pixels, so the large point count is not independent statistical sample size. Aggregated raw measurements are available; complete matched per-pixel residual arrays for this historical cohort are not established.

$$
\mathrm{MAE}_{\mathrm{point}}=\frac{\sum_b N_b\bar e_b}{\sum_bN_b},\qquad
\mathrm{MAE}_{\mathrm{bin}}=\frac{1}{B}\sum_b\bar e_b
$$

Point weighting emphasizes the frequent range bins; equal-bin aggregation gives equal influence to each supported bin. Both should accompany the overall error.

| Range (m) | LiDAR points | Raw MAE (m) | Adapted MAE (m) |

| --- | --- | --- | --- |

| 1–10 | 102,541 | 3.023 | 0.769 |

| 10–20 | 57,595 | 5.354 | 2.792 |

| 20–40 | 35,453 | 5.368 | 4.633 |

| 40–60 | 13,792 | 9.926 | 10.950 |

| 60–80 | 3,397 | 16.934 | 15.554 |

| Point-weighted | 212,778 | 4.714 | 2.856 |

| Equal-bin | 5 bins | 8.121 | 6.940 |

The global point-weighted MAE improvement is approximately 39.4%, but the equal-range-bin improvement is approximately 14.6%. The 40–60 m bin actually regresses by about 1.024 m. Internal development comparisons were kept separate: raw, scale-only, scale-plus-offset and monotonic calibration used 244,639 points, and development was used for selection rather than merged into the holdout. The monotonic development model achieved 4.583 m versus raw 6.015 m, while the simple scale and offset variants were worse. Further Phase 9 near-versus-far tradeoffs reinforce the need for range-conditioned validation.

Decision: keep calibrated metric interfaces as research inputs only when calibration and reference support are available. Do not claim metric Tesla range or a uniformly accurate monocular depth estimator.

**F002: Phase 2 — Holdout depth error by range** — Two historical holdout scenes; projected LiDAR points are correlated.

**F003: Phase 2 — Aggregation changes the apparent benefit** — Point-weighted and equal-range-bin averages answer different questions.

Evidence: phase2_summary.json; phase2_holdout_depth_bin_comparison.csv; phase2_aggregation_parity.csv; phase2_development_calibration_comparison.csv; Phase2 project log.

## AB02: sparse occupancy evidence and temporal carry

Occupancy is represented as a discrete tri-state interface. FREE denotes supported free evidence, OCCUPIED denotes supported occupied evidence, and UNKNOWN denotes an evidence deficit rather than physical clearance. A surface policy is compared to point evidence on the same matched frames across 146 archived scenes. The sparse LiDAR ground and projected actor support provide different denominators; unknown is not dense free-space truth.

$$
R_{\mathrm{OCC}}=\frac{N(\widehat{\mathrm{OCC}}\cap\mathrm{OCC}_{ref})}{N(\mathrm{OCC}_{ref})},\quad F_{\mathrm{FREE}}=\frac{N(\widehat{\mathrm{FREE}}\cap\mathrm{OCC}_{ref})}{N(\mathrm{OCC}_{ref})}
$$

A false-FREE supported occupied reference is a particularly undesirable disagreement, but a cell-rate is not a measured collision rate.

| Metric (supported cell %) | Points | Surface | Aligned carry |

| --- | --- | --- | --- |

| FREE recall | 61.476 | 61.267 | 64.570 |

| OCC recall | 0.474 | 23.096 | 22.996 |

| False FREE | 5.637 | 4.709 | 5.772 |

| False OCC | 0.032 | 0.678 | 0.662 |

Surface representation sharply increases supported occupied recall (about +22.62 pp) while modestly reducing false FREE compared with points; supported false OCC rises from 0.032% to 0.678%. Aligned temporal carry improves FREE recall compared with current surface evidence, but also increases false FREE. The comparison of aligned versus unaligned carry shows a small improvement in occupied recall and false FREE while FREE recall falls. Therefore more accumulated history is not uniformly beneficial. The 146-scene bootstrap is descriptive because scenes can share logs.

Selected exact saved grid interventions in the historical failure review illustrate the mechanism at the output: among 833 supported occupied cells in those selected cases, 191 false-FREE cells were found in the baseline, of which 107 were withdrawn by repeated-FREE gating. Supported free true positives changed from 779 to 616. These are selected worst/context cases and a gate tradeoff, not general-population prevalence. The missing occupied surface-evidence mechanism at the grid is verified; the unique upstream reason for absent surface evidence is not.

**F004: Phase 3 — Point versus surface evidence** — Identical sparse-reference frame support; no dense traversability guarantee.

Evidence: 11A paired ablation metrics; swarm_failure_review/summary.json; phase3_project_log.md.

## AB03: identity tracking and the GMC question

Tracking links measurements into identities; it cannot recover objects absent from the detector reference simply because the association logic is more complex. DS-Track-A emerged as a provisional research tracker, with separate narrow cross-camera DS-X constraints. A particularly valuable retrospective comparison tests large_full against large_full_gmc within the archived tracker setting. Although global motion compensation is the changing design term, the archived scope describes this as a matched tracker comparison, so it is not claimed as a perfectly isolated physical-motion causal intervention.

$$
\mathrm{IDF1}=\frac{2IDTP}{2IDTP+IDFP+IDFN}
$$

Identity F1 measures the correspondence of identity assignments relative to reference identities.

$$
\mathrm{MOTA}=1-\frac{FN+FP+IDSW}{GT}
$$

MOTA can be negative when the sum of detection and identity errors exceeds reference observations. The error ratio is 1-MOTA, not MOTA itself.

| Historical metric | Control | Candidate |

| --- | --- | --- |

| Classical raw → DS-Track-A IDF1 | 45.296% | 47.686% |

| Classical raw → DS-Track-A switch rate / GT | 3.937% | 3.138% |

| Classical raw → DS-Track-A MOTA errors / GT | 84.077% | 82.159% |

| Large full → GMC IDF1 | 48.903% | 48.864% |

| Large full → GMC switch rate / GT | 1.772% | 1.816% |

The historical GMC variant IDF1 delta is approximately -0.039 pp, with paired interval about [-0.408, +0.318] pp. No clear gain is established and identity switches are not reduced. Phase 4P's expanded candidate also failed its promotion gate; the existing DS-A and narrow DS-X remain retained within their research constraints, not a broader validated cross-camera tracking system.

The selected case audit reconciled six duplicate-identity examples, two known distinct-reference merges, five unknown-reference counts and 76 archived identity-switch flags with prior changed tracks. These numerically supported selected cases motivate identity and detection evidence review without treating every overlapping box as a true duplicate.

**F005: Phase 4 — Does GMC improve the frozen tracker?** — Matched scene cohort; metrics have different semantics; no joint scalar score.

Evidence: 11A/paired_ablation_metrics.csv; swarm_failure_review/summary.json; phase4_project_log.md.

## AB04: persistence versus unsupported memory

Phase 5 separates a currently observed actor from a persisted hypothesis. Memory is not a new measurement: a held track's observed status, age and reference support are distinct. The question is whether longer persistence improves valid gap retention without increasing the burden of unsupported or unanchored hypotheses. The archived matched natural-gap comparison includes 233 supported opportunities and 2,202 observed rows; the denominators are not interchangeable.

$$
h_i(t)=\mathbf1[t-t_i^{\mathrm{last}}\leq\tau]
$$

An illustrative TTL eligibility condition preserves a hypothesis for at most tau after its last genuine observation. It is not a probability of existence.

| Metric | Observed only | TTL 1s | TTL 2s |

| --- | --- | --- | --- |

| Supported coverage | 0% | 69.528% | 87.554% |

| Annotation absent / observed | 0% | 0.136% | 0.454% |

| Unanchored / observed | 0% | 13.533% | 24.750% |

A longer TTL retains more supported gaps but raises the unanchored burden substantially. The learned-selected gate was another distinct design, and comparisons relative to TTL1 versus TTL2 are not interchangeable. In Phase 5H a frozen MLP relevance gate retained 1,401/1,505 projected-supported emissions (93.09%) and reduced annotation-absent plus unanchored emissions from 2,558 to 1,850 (27.68%) versus the TTL2 hypothesis pool; group bootstrap intervals crossed the required retention and reduction gates. The test used 25 scenes over five previously exposed recording logs.

Decision: preserve the separation between observed and hypothesized state and the MLP relevance candidate as bounded research integration. Do not interpret gated memory as verified actor identity, calibrated existence probability or permission to overwrite current occupancy. Long-gap detection reacquisition with a changed identity is not solved by keeping a stale hypothesis.

**F006: Phase 5 — Memory retention trades off with unsupported emissions** — Support denominator differs from per-observed burden; no physical existence claim.

Evidence: phase5_project_log.md; 11A paired contrasts; swarm_failure_review/summary.json.

## AB05: causal velocity and closing motion

The actor velocity task is a metric prediction from causal history, not direct optical-flow speed in pixels. The archived comparison of CV-KF against HGB-L1 uses 1,951 matched reference-supported velocity rows. The true target and the availability of suitable history determine evaluation eligibility. A track that has no genuine metric history should return unavailable rather than a fabricated extrapolation.

$$
e_v=\|\widehat{\mathbf v}-\mathbf v^{*}\|_2,\qquad e_c=|\widehat c-c^{*}|
$$

Vector error measures velocity difference in metric units, while closing error compares radial closing rate with its reference.

| Estimator | Mean vector error (m/s) | Mean closing error (m/s) |

| --- | --- | --- |

| Zero | 1.904 | 1.614 |

| CV-KF | 2.317 | 2.071 |

| HGB-L1 | 1.574 | 1.351 |

On this expanded matched cohort HGB-L1 improves both measures relative to CV-KF (about -0.744 and -0.720 m/s). The zero baseline matters: a more complicated motion model may be worse than stationary on noisy histories, and learned estimates must also satisfy the original moving/stationary criteria. Archived intervals for the paired HGB-minus-KF contrasts are negative, while some contrasts to zero retain uncertainty. The original Phase 6 test point gates passed, but limited log-level intervals and reused recording logs restrict the generalization claim.

Decision: maintain HGB as a provisional research velocity estimator on eligible causal history. Do not change observed position or infer safe closing decisions directly from an uncalibrated radial estimate. This does not validate its use when an actor is missing or the camera coordinate frame is uncalibrated.

**F007: Phase 6 — Velocity estimator substitution** — 1,951 matched reference-supported expanded velocity rows.

Evidence: 11A/paired_ablation_metrics.csv; phase6_project_log.md; phase6_scaling_addendum.md.

## AB06: compare future trajectory designs

A useful forecast must distinguish performance of the displacement model from the initial localization error carried into the anchor. Phase 7 compared causal hold, finite difference, EMA, weighted least squares, CV-KF, HGB velocity with constant-velocity rollout, recurrent LSTM and other experimental candidates. The selected expanded comparison uses 3,370 reference-valid actor anchors from seven historical confirmation logs. The initial location, future reference and horizon are kept matched.

$$
\mathrm{ADE}=\frac1{H}\sum_{k=1}^{H}\|\hat{\mathbf p}_k-\mathbf p_k^{*}\|_2,\qquad
\mathrm{FDE}=\|\hat{\mathbf p}_{H}-\mathbf p_{H}^{*}\|_2
$$

Absolute displacement error metrics include anchor location error. The displacement-only variant subtracts the corresponding initial position from each trajectory before comparison.

| 3 s matched metric (m) | CV-KF | CV-HGB | LSTM |

| --- | --- | --- | --- |

| Absolute ADE | 6.993 | 5.687 | 5.657 |

| Displacement ADE | 4.162 | 1.629 | 1.549 |

CV-HGB clearly improves over CV-KF on this matched cohort: absolute ADE decreases by 1.306 m and displacement ADE decreases by 2.532 m. LSTM has slightly better point estimates than CV-HGB, but intervals on the paired differences span zero in the recorded comparison and the historical multi-metric qualification rule was not fully satisfied. The Phase 7 research choice retains CV-HGB as a provisional kinematic default, not a claim that LSTM was incapable or that future research on recurrent or multimodal methods is useless. The later metric-space robust gate in Phase 10 is a different candidate and was compared on the same already accessed historical confirmation logs.

The conclusion is not that a forecast with lower absolute ADE always has more accurate dynamics. If the initial anchor error and predicted displacement error point in opposing directions, one error may cancel the other. The system-level decomposition in Section 11C quantifies this.

**F008: Forecast performance** — 3,370 frozen reference-valid anchors; same cohorts for each comparison.

Evidence: phase7_project_log.md; 11A matched ablation CSV; trajectory_error_reconciliation.csv.

## AB07: uncertainty coverage, shape and sharpness

Phase 8 constructed geometric uncertainty regions around predicted trajectories. A useful uncertainty-region comparison needs both coverage (whether the reference lies within the region) and sharpness (region size). Arbitrarily widening the region can improve coverage while making it uninformative. The fixed-circle versus conditioned-propagated-ellipse comparison changes several design elements; it is a matched design bundle, not isolation of the shape parameter alone.

$$
\mathcal E_k=\{\mathbf x:(\mathbf x-\hat{\mathbf p}_k)^{\mathsf T}S_k^{-1}(\mathbf x-\hat{\mathbf p}_k)\leq1\}
$$

An ellipse defined by its already scaled shape matrix S has unit membership. Coverage is a geometric property of the region, not a calibrated probability of safe motion.

$$
A_k=\pi\sqrt{\det S_k},\qquad C_{\mathrm{joint}}=\frac1N\sum_{i=1}^{N}\mathbf1[\mathbf p_{i,k}^{*}\in\mathcal E_{i,k}\ \forall k]
$$

Area measures sharpness. Joint coverage requires every reference point on the evaluated horizon to lie inside its respective region.

| Transfer comparison | Fixed circle | Conditioned propagated ellipse |

| --- | --- | --- |

| Reference-supported windows | 7,892 | 7,892 |

| Joint coverage | 94.539% | 93.031% |

| Mean region area (m²) | 1,513.15 | 607.25 |

The conditioned ellipse is much sharper, but its pooled joint coverage is lower by about 1.51 pp. The historical comparison includes 14 logs previously exposed in other phases, and strict project-wide independence was not established. On the truth-defined >=10 m reference-anchor error stratum, conditioned joint coverage is only about 76.6%, versus 93.0% overall. Such a stratum is meaningful diagnostically because reference anchor error is available during evaluation; it cannot be used as an operational filter without independent measurements.

Decision: retain conditioned uncertainty regions as a research representation, but do not promote a collision proxy, probability estimate, or planning rule. Coverage and false-alarm tradeoffs must be measured together over appropriate independent reference support.

**F010: Uncertainty by anchor error** — Truth-defined stratum; not available to operational filters. Coverage is conditional on matched windows.

Evidence: phase8_project_log.md; swarm_propagation/phase8_uncertainty_strata.csv; 11A matched contrasts.

## Phase 9: simulation transfer and spatial failure

Phase 9 used CARLA to investigate frozen research components under controlled scenario challenges. The fresh confirmation contained 80/80 sensor-integrity passes, but only 70/80 event-supported episodes: five complete occlusion pairs lacked event support. The all-planned ensemble and supported-pair sensitivity must stay distinct; dropping unsupported scenes or rerolling them post hoc would change the design.

| Fresh geometry metric | Original | Adapted |

| --- | --- | --- |

| Pooled depth MAE (m) | 6.963 | 5.485 |

| RMSE (m) | 10.185 | 12.039 |

| 60–80 m MAE (m) | 10.153 | 24.702 |

| Supported FREE recall | 0.0169% | 27.53% |

| Supported OCC recall | 0.537% | 35.02% |

| False FREE supported occupied surface | 6.47% | 18.13% |

The adapted geometry improves some aggregate spatial metrics, but far-depth tail error and supported false FREE become substantially worse. A lower pooled MAE cannot compensate for a far-range regression or violation of the false-FREE acceptance criterion. Development-only oracle depth and frozen semantic gating interventions provide evidence that depth and semantic gates contribute to geometry failure. Even oracle/gate changes leave substantial occupied support limitations, so they do not isolate a single upstream cause for every cell.

In the original 80-episode holdout, the actor funnel has 2,796 eligible actor-frame rows, 2,678 raw matched detections, 2,629 matched DS-Track-A rows, 2,531 scored histories and 2,195 supported future/uncertainty rows. Each funnel stage can change eligibility. These counts are actor-frame or window rows, not independent actors, and raw and tracking assignments differ. Fresh confirmation detection transfer was poorer (2,497 / 2,789 eligible actor-frame rows) than original holdout (2,678 / 2,796). The simulator results demonstrate limitations of the frozen stack under these cases, not independent real-world performance.

The Phase 9 archiving and correction work is foundational to Phase 11 because it demonstrates both the limits of better aggregate depth and the importance of evaluator correctness.

Evidence: phase9_scientific_disposition.md; phase9_integration/geometry_all_and_supported.csv; swarm_original_carla/actor_funnel_by_condition.csv.

## AB08: visibility guard and false-FREE criterion

The frozen visibility guard investigation compared no guard, clearance gating, a frozen shadow guard and combined gating on the same adapted geometry outputs. The guard only withdraws FREE evidence into UNKNOWN; an added guard is not an occupancy classifier that creates true obstacle evidence. The predefined criterion required false FREE at or below 2% of supported occupied reference. Occupancy performance is separate.

| Variant | False FREE supported reference |

| --- | --- |

| No guard | 18.132% |

| Clearance | 10.551% |

| Frozen shadow | 12.62% |

| Combined | 9.00% |

| Frozen ceiling | 2.00% |

Each guard reduces false FREE versus the unguarded adapted configuration; no variant passes the frozen gate. The combined result is preserved as an experimental arm, but cannot be selected after viewing consumed confirmation outcomes. Retention of FREE is a tradeoff, not a single scalar objective. The original adapted geometry and all guard arms remain separate historical configurations; no model or guard is promoted.

Selected exact case plates show both large recoveries and false-FREE failures. They provide concrete mechanisms at the geometry layer and preserve the underlying sparse reference cells. They are purpose-selected and must not be treated as prevalence. Recovery of an individual projected target does not establish dense traversability or safe vehicle control.

**F012: False FREE guard** — Same adapted geometry; FREE withdrawal does not establish safe occupancy.

Evidence: phase9_integration/guard_metric_parity.csv; phase9_scientific_disposition.md; phase9_review_evidence/case_inventory.csv.

## The Phase 9 ellipse-membership evaluator defect

A strong research workflow must detect errors in the evaluator as well as errors in model outputs. The historical Phase 9 scorer saved S=q²B, where B is an unscaled shape/covariance-like matrix and q is the fitted scale, but used the already scaled S in its normalized score then compared with q. That double-applied the scale in effect. Correct unit membership must compare with one if S is already scaled.

$$
S=q^2B,\qquad \sqrt{\mathbf e^{\mathsf T}S^{-1}\mathbf e}=\frac{1}{q}\sqrt{\mathbf e^{\mathsf T}B^{-1}\mathbf e}
$$

For positive q, comparing the left score with q instead of 1 expands the intended membership criterion relative to the saved region.

$$
\underbrace{\sqrt{\mathbf e^{\mathsf T}B^{-1}\mathbf e}\le q}_{\text{unscaled matrix}}\quad\Longleftrightarrow\quad\underbrace{\sqrt{\mathbf e^{\mathsf T}S^{-1}\mathbf e}\le 1}_{\text{scaled matrix}}
$$

The two correct forms are algebraically equivalent. Do not combine the left matrix's threshold with the right matrix's score.

| Conditioned ellipse cohort | Archived incorrect joint coverage | Corrected joint coverage |

| --- | --- | --- |

| Original 9F holdout, 2,195 windows | 100% | 85.968% |

| Fresh 9X original, 1,973 windows | 100% | 86.771% |

| Fresh 9X adapted, 1,973 windows | 100% | 97.263% |

The corrected independent audit covers 53,001 method-window rows across ten different cohorts and preserves the original outputs as historical evidence. Corrected risk flags and area checks reconciled for those audited windows; region geometry and exact geometric intersection flags are not identical to membership coverage. This correction is not a model performance gain. The originally reported 100% coverage is invalid and must never be promoted as scientific evidence. Earlier Phase 8F/G source expressions were inspected and are algebraically consistent, but that source-level check is not a universal numeric replay of every past evaluator.

**F011: Phase 9 — Correct ellipse membership, not model changes** — Archived double-threshold result superseded. Correct membership is <=1.

Evidence: phase11_phase9_integration/coverage_correction_notice.md; phase9_review_evidence/uncertainty_coverage_all_cohorts_summary.csv; phase9_scientific_disposition.md.

## Measurement truth: the detector is not ground truth

Phase 10 Workstream A compared measurement agreement against a dense detector proxy and projected official nuScenes reference boxes. The common unobserved odd-frame cohort contains 1,152 historical frames across 58 scenes and seven logs, 4,901 eligible projected reference boxes and 4,143 dense detector boxes. These references are different populations. They can share misses, and a tracker can agree with a detector without finding everything the reference contains. This is not an independently labeled Tesla benchmark.

| Cadence arm | Projected reference recall | Dense-detector agreement | Both miss / GT |

| --- | --- | --- | --- |

| D2 age 2 | 44.909% | 81.632% | 47.052% |

| D1 age 2 | 26.954% | 41.950% | 47.419% |

| D0.5 age 2 | 14.875% | 22.568% | 49.072% |

| D0.5 age 2.25 | 18.364% | 27.420% | 48.643% |

$$
R_{\mathrm{ref}}=\frac{TP_{\mathrm{proj}}}{N_{\mathrm{proj}}},\quad A_{\mathrm{proxy}}=\frac{TP_{\mathrm{dense}}}{N_{\mathrm{dense}}}
$$

Projected-box recall and dense detector agreement have independent reference supports. Their difference is not a calibrated estimator bias.

For D2, projected recall = 2,201 / 4,901 = 44.91%, while dense-detector agreement = 3,382 / 4,143 = 81.63%. The dense detector independently matches 2,405 / 4,901 projected references (49.07%). The joint miss count is 2,306 / 4,901 (47.05%): neither tracker nor dense detector finds these reference boxes. No detector-proxy agreement result can establish true recall in the absence of independent labels.

### New Phase 11 robustness checks

The paired common-frame ledger was reconciled across all four arms and the seven recording logs (4,608 frame-arm rows). The D2 difference between dense agreement and projected recall is +36.72 percentage points pooled. Omitting any one log still leaves a gap of +35.67 to +39.02 pp. A new deterministic 10,000-draw paired log bootstrap yields an exploratory 2.5–97.5% spread of +32.24 to +41.19 pp. Those findings are robust to these sampling choices, while retaining the original seven-log data limitations. The projected reference may have its own visibility and annotation restrictions, and no independent Tesla truth is inferred.

**F013: Phase 10 — Proxy optimism across recording logs** — Seven historical nuScenes logs; separate denominators. Not Tesla ground truth.

Evidence: Phase10_Closure_ReferenceValidation_v1/summary.csv and frame_metrics.csv; measurement_truth_per_log.csv; measurement_truth_leave_one_log_out.csv; measurement_truth_log_bootstrap.csv.

## Forecasting: the robust gate does not beat strong controls

Phase 10 Workstream B returned to metric-space causal prediction with a robust gate proposed for the noisy measurement-history problem. Candidate selection was frozen before historical confirmation. The 3,370 common eligible anchors across 56 historical nuScenes scenes and seven logs allow comparison of identical reference-supported histories. These are historical confirmation measurements, not a newly independent data split. The primary numbers below are 3 s displacement FDE, not absolute trajectory FDE or pixel units.

| Estimator | 3 s displacement FDE (m) |

| --- | --- |

| Hold | 3.779 |

| Standard KF | 7.182 |

| Old gated KF | 4.110 |

| New robust gate | 4.045 |

| CV-HGB | 2.850 |

| LSTM | 2.711 |

The new gate is slightly better than the old gated KF by about -0.066 m. Its seven-log bootstrap interval [-0.204,+0.119] m overlaps zero. The stronger LSTM and CV-HGB controls matter: robust gate versus LSTM is 4.045 versus 2.711 m, a +1.334 m deterioration, and all five original Phase 7 promotion gates failed. A candidate that only beats a weak baseline is not qualified.

Phase 11 explicitly omitted each individual recording log in turn without fitting or changing the model. The robust gate remains worse than the prior LSTM for 3 s displacement FDE by +1.034 to +1.534 m under every omission. The conclusion does not depend on one specific historical recording log. Those leave-one-out checks are sensitivity diagnostics; they are not cross-validation with new model selection.

The original Phase 7 CV-HGB provisional decision is not automatically overturned by this model ranking because its selection used multiple criteria and its own frozen baseline context. The new gate itself is not adopted. Interpret absolute error and displacement error separately: the reference-supported image-to-metric anchor and timebase influence both.

**F014: Metric forecast sensitivity** — Historical 3 s reference-supported forecast; omission of one log at a time, no new fit.

Evidence: Phase10_Closure_Forecast_v2/historical_confirmation_metrics.csv; paired_log_bootstrap.csv; metric_forecast_leave_one_log_out.csv; Phase10 final research disposition.

## AB09: Tesla coordinate-restoration sensitivity

The live-camera coordinate-restoration diagnostic asked whether a causal transformation of history improves detector-proxy image-space prediction. It processed 73 clips; 21,748 two-second common anchors were available, 15,952 had a valid one-second causal transform chain, and 15,941 matched anchors from 63 contributing clips remained after 11 insufficient-history exclusions. The same 1 s history and matched 2 s future detector target are the important control. This is a pixel diagnostic; not true object motion, range, calibrated pose or metric prediction.

| Method on identical matched anchors | 2 s FDE (px) |

| --- | --- |

| M0 robust 2s | 21.734 |

| M8 robust 2s | 21.956 |

| M8 KF | 42.132 |

| M8 restored KF 1s | 27.885 |

| M8 raw robust 1s | 20.635 |

| M8 coordinate robust 1s | 23.677 |

The coordinate candidate reduces error relative to the tested KF variants, but is worse than the simplest strong same-history raw robust control by 3.042 px pooled. It worsens 54 out of 63 contributing clip means. The first implementation completed computations but failed final JSON serialization on a NumPy integer; v2 changed only the receipt generation/output path, with 127,528 archived values exactly reproduced and six CSV/PNG outputs byte-identical. The two attempts are retained; no model was changed.

| Provisional chronology group | Clips / anchors | Pooled candidate-minus-control FDE |

| --- | --- | --- |

| Group 01 | 6 / 554 | +5.280 px |

| Group 02 | 17 / 2,332 | +8.143 px |

| Group 03 | 40 / 13,055 | +2.035 px |

| All | 63 / 15,941 | +3.042 px |

Phase 11's equal-clip average is +4.974 px, rather than +3.042 with anchor-weighting. Leaving out any one clip yields +2.787 to +3.173 px. All three provisional chronology groups worsen on average; these groups are not verified independent drives. The negative conclusion survives these checks, while detector-dependent target quality and absence of independent metric ground truth remain fundamental limits.

**F015: Tesla forecast sensitivity** — Matched detector-proxy 2 s endpoints; clips are not independent drives.

Evidence: Phase10_Closure_Forecast_TeslaCoordinate_v2/summary.csv, paired_deltas.csv, matched_anchor_metrics.csv; tesla_forecast_per_clip_reconciled.csv; tesla_forecast_weight_sensitivity.csv.

## AB10: compute reduction, quality gate and timing scope

The adaptive-cadence investigation explicitly separated detector measurement calls from the nominal 8 Hz state-update grid. The frozen heuristic uses a grayscale motion cue threshold determined on eight calibration clips and 3,825 samples; its threshold was not tuned using evaluation output. The evaluation cohort contains 65 remaining development clips and 31,104 samples, with 147,612 dense detector reference boxes. This is detector-reference agreement, not independent detection recall. D8 observes the same dense detector used as proxy; no schedule is qualified by that alone.

| Arm | Proxy agreement | Pooled loss (pp) | Measurement reduction | Mean scoped latency |

| --- | --- | --- | --- | --- |

| D8 | 92.314% | 0 | 0% | 128.252 ms |

| D6 | 89.911% | 2.404 | 25.03% | 122.272 ms |

| D4 | 86.846% | 5.468 | 49.96% | 117.006 ms |

| Adaptive 4→8 | 90.041% | 2.274 | 29.10% | 120.979 ms |

$$
\Delta_q=100\left(\frac{M_{D8}}{N_{\mathrm{ref}}}-\frac{M_C}{N_{\mathrm{ref}}}\right),\qquad s_t=100\frac{\bar t_{D8}-\bar t_C}{\bar t_{D8}}
$$

Quality loss is expressed in percentage points; latency savings are relative percentages. Reference and timing cohorts are separately defined.

The frozen quality gate requires pooled loss <=2 pp with fewer detector measurement calls and positive measured scoped saving. Adaptive scheduling misses the gate (2.274 pp) despite 5.67% scoped compute saving. D6 saves 4.66% and D4 saves 8.77% but both exceed the quality limit. Detector-call reductions do not translate directly into proportional end-to-end savings because segmentation and relative depth remain dense.

**F016: Cadence quality sensitivity** — 65 processing clips; zero-reference clips excluded from equal-clip rates; pooled gate only.

**F017: Paired scoped timing** — Four clips × two repeats; not full pipeline FPS. Warmup removed.

### Timing versus quality, and new aggregation analysis

The timed cohort uses four deterministic clips, two repeats per clip and arm, 8 warmup samples and 48 synchronized timed samples per run (384 per arm, 1,536 total, 1,792 rows including warmup). The RTX 2080 SUPER timing includes decode, cue, live detector/appearance, dense segmentation, depth and tracking; it excludes camera compensation, forecast, matching/audit, export and full deployment infrastructure. Baseline segmentation plus relative depth accounted for about 78.49% of scoped latency. The adaptive measured call reduction within those four timing clips is 25%, not the quality-cohort 29.10%. Some paired runs are slower than D8.

Phase 11's equal-eligible-clip losses are 2.073 pp adaptive, 4.203 pp D6 and 7.832 pp D4. Of 65 processed clips, 64 have reference boxes and one has zero. Zero-reference clips count toward processing coverage, not an individual rate. Adaptive exceeds 2 pp in 31/64 eligible clips, a descriptive clip threshold, while the actual gate applies only to the pooled evaluation cohort. Both pooled and equal-eligible-clip summaries place the adaptive candidate beyond 2 pp. Selectively reporting the more favorable chronology group would not change the frozen gate.

Decision: retain D8 as the scope-specific reference configuration. No new rate or schedule is promoted. Future efficiency work should target the dominant segmentation and depth components with a properly scoped, reference-supported benchmark.

Evidence: Phase10_Closure_AdaptiveCadence_v1/proxy_summary.csv, timing_summary.csv, protocol.json; cadence_paired_clip_quality.csv; cadence_quality_weight_sensitivity.csv; cadence_timing_pair_reconciliation.csv.

## What the other historical Phase 10 comparisons add

The 330 supplementary comparison rows preserve variation in the post-pilot experiments, rather than collapsing the historical work into the three final workstreams. The matched historical summary families include LK versus ORB/SIFT, accepted pairs and common held-out residuals, matched low-fequency 8 Hz down to 0.5 Hz, mixed detector and state rates, common-anchor forecast methods, and the Kalman regression history. The summary index records all six sources and schemas.

| Family | Valid comparison | Invalid overreach |

| --- | --- | --- |

| Motion estimation | Acceptance coverage or residual on common accepted pairs | Metric ego pose or unconditioned best method from each method's own accepted support |

| Low cadence | Fixed method / threshold on common accepted anchors across cadence | Different time separation or survivor samples as unconditional accuracy |

| Mixed rate | Agreement and matching residuals on named common reference sets | A universal detector FPS configuration |

| Forecast | Matched cohort, method, horizon and image-space variant | A metric Tesla trajectory or causal claim from equal counts alone |

| Kalman | Preserved source comparisons with their named paired supports | Arbitrarily joining duplicate baseline rows |

The important methodological observation is selection bias. Motion compensation can appear very accurate on accepted correspondences only, while accepting fewer pairings at challenging motion intervals. A lower residual on a conditional common subset does not measure the quality of rejected intervals; report acceptance and residual together. The historical low-cadence experiments changed physical time separation as well as nominal rate. The rejected final adaptive schedule should not be retroactively rescued by tuning the prior sweeps on the same development footage.

The final research workstreams were deliberately selected to resolve the most consequential uncertainty: do measurements tell the truth, does the estimator beat strong controls, and is the measurable cost-quality tradeoff acceptable? The retrospective comparisons strengthen those answers without introducing another search.

Evidence: editorial_evidence/phase10_historical_summary_index.csv; phase10_historical_matched_contrasts.csv; prior Phase10 research protocol/results.

## 11C: the unified failure-evidence register

A failure register is useful only if the recorded unit is interpretable. The historical Phase 3–8 flags were generated by threshold or support conditions for a retrospective diagnostic. The final synthesis adds Phase 1 annotation-support discrepancies, a Phase 2 range-bin regression, selected Phase 9 review/context rows and Phase 10 frame/clip/arm diagnostics. Positive illustrative cases may be included in case review; not every row is a failure. A false-free cell event, a trajectory window, an image and a clip-level mean are incomparable counts.

| Phase | Records | Unit / context |

| --- | --- | --- |

| 1 | 31 | Lane annotation-support discrepancies |

| 2 | 1 | Depth range-bin regression |

| 3 | 1,053 | False-FREE supported flags |

| 4 | 112 | Identity-switch / duplicate-ID flags |

| 5 | 2 | Annotation-absent hypothesis flags |

| 6 | 427 | Velocity or closing-error flags |

| 7 | 1,459 | Trajectory anchor or motion error flags |

| 8 | 550 | Region miss flags |

| 9 | 25 | Selected geometry, association, detector and region review/context rows |

| 10 | 998 | 829 per-frame shared misses, 54 clip-coordinate regressions, 115 clip/arm cadence thresholds |

| Total | 4,658 | Heterogeneous diagnostic records, NOT independent incidents |

Original Phase 11 flags (3,603) are not sampled randomly, are not independent events, and do not provide population failure prevalence. The 38 deterministic shortlist cases were reviewed to narrow mechanisms; 24 retained exact previously generated visual panels have source hashes confirmed. Fourteen exact-media cases remain unresolved. The fifteen Phase 9 geometry plates and five downstream context illustrations likewise document selected cases, not representative random footage. Missing visuals must not be replaced by invented or nearby camera frames.

Mechanism confidence is explicit: exact matched numerical interventions can confirm a change at a downstream layer; an observed association between an error and reference misses does not uniquely identify its upstream cause. The case register distinguishes verified evidence, observation, remaining causal limit and reference scope. Repeated flags from one actor or recording should not be regarded as independent physical events.

Evidence: cross_phase_failure_evidence_register.csv; cross_phase_failure_register_counts.csv; targeted_case_review_register.csv; prior swarm_failure_review/summary.json; Phase9 case inventory.

## Derivation: distinguish localization from dynamics

Suppose an estimated trajectory is represented as the predicted anchor plus a predicted displacement from the anchor. Reference trajectory points have their own anchor and reference displacement. Define the two vector errors a and d(t) explicitly; both are in the same metric reference frame for a supported window.

$$
\widehat{\mathbf p}(t)=\widehat{\mathbf p}_0+\widehat{\mathbf s}(t),\qquad \mathbf p^{*}(t)=\mathbf p^{*}_0+\mathbf s^{*}(t)
$$

Trajectory positions are an initial anchor plus displacement relative to the corresponding initial point.

$$
\mathbf a=\widehat{\mathbf p}_0-\mathbf p^{*}_0,\qquad \mathbf d(t)=\widehat{\mathbf s}(t)-\mathbf s^{*}(t),\qquad \mathbf e(t)=\mathbf a+\mathbf d(t)
$$

The absolute pointwise error vector includes initial localization error and displacement prediction error.

$$
\|\mathbf e(t)\|^2=\|\mathbf a\|^2+\|\mathbf d(t)\|^2+2\,\mathbf a^{\mathsf T}\mathbf d(t)
$$

The cross term can be positive or negative; two poor components can partly cancel. This identity is about squared pointwise vector errors rather than additive ADE.

Replacing the anchor with reference truth is an oracle intervention. The resulting absolute error is the displacement error, but the absolute error is not necessarily smaller on every window: removing a vector that was canceling another error may increase the magnitude. An oracle is not a deployable algorithm, and it cannot establish that the upstream problem was specifically monocular depth rather than detection, association, calibration, reference semantics or temporal alignment.

| Phase 7 confirmation | Anchor² (m²) | Displacement² (m²) | Cross (m²) | Absolute² (m²) |

| --- | --- | --- | --- | --- |

| CV-HGB | 51.907 | 14.054 | 0.262 | 66.223 |

| CV-KF | 51.907 | 50.814 | -2.763 | 99.957 |

| LSTM | 51.907 | 13.754 | 0.334 | 65.994 |

The denominator of the anchor contribution ratio for CV-HGB is 66.223 m² after averaging the components. The ratio 51.907/66.223 is approximately 78.38%. It is a ratio of pooled mean squared terms, not a fraction of ADE, not a causal variance attribution, and not an independent measure of depth error. The terms do not have to be individually positive. On the same windows the oracle-anchor replacement worsens ADE for 10.45% of CV-HGB windows and 25.79% of CV-KF windows.

The exact reconciliation includes 18,002 method-window rows: three Phase 7 methods x 3,370 anchors and 7,892 Phase 8 transfer CV-HGB windows from separate cohorts. The maximum absolute identity residual is 1.364e-12 m². This confirms the arithmetic decomposition of retained metric observations, not raw sensor-to-state validity. The Phase 8 transfer mean anchor squared term is 55.819 m², displacement 23.699 m², cross -3.602 m² and total 75.915 m². Do not pool the phases as a single IID cohort.

**F009: Exact squared-error decomposition** — Absolute squared error = anchor² + displacement² + cross term; not additive ADE.

Evidence: swarm_propagation/trajectory_window_errors.csv; trajectory_error_reconciliation.csv; phase11_checkpoint_receipt.json.

## Cross-domain error cancellation and stress attrition

The original CARLA holdout illustrates why an improvement in absolute trajectory error can be misleading. CV-KF absolute ADE was 12.731 m and HGB 10.973 m, yet displacement ADE was 1.605 m versus 2.971 m in the reverse direction. The corresponding FDE comparison has the same issue: 12.884→9.877 m absolute but 2.747→5.084 m displacement. On supported original holdout, the true-anchor CV-KF diagnostic gives 1.605 m ADE; oracle velocity alone gives 13.029 m, worse than baseline. This illustrates cancellation and cannot be assigned solely to one upstream cause.

The fresh original-to-adapted CV-KF comparison gives absolute ADE approximately 13.076→3.482 m, displacement ADE 1.481→1.511 m, and anchor error 13.615→3.156 m. This supports improved anchor localization on selected reference-supported rows while displacement prediction does not improve. It does not validate transfer across unsupported scenarios or all range bins.

| Fresh stress condition | History support | Future label support | Matched CV-KF ADE delta original / adapted |

| --- | --- | --- | --- |

| IID 20% missing | 1,796 / 2,274 | 1,558 / 1,973 | -0.028 / +0.012 m |

| Burst 2 s | 2,018 / 2,274 | 1,726 / 1,973 | -0.230 / +0.021 m |

| Depth bias 20% | All | All | +5.799 / +1.451 m |

Attrition and error on surviving matched targets are distinct. A missing-history experiment can reduce the eligible set and improve the surviving average even if the full system becomes less useful. Unobservable/prediction-unavailable rows should never be imputed as zero error. The Phase 9 stress rows preserve retained fractions, matched support and separate original/adapted arms. The adopted protocol cannot demonstrate physical collision risk; it tests controlled perturbations under its simulator and reference contracts.

The strongest scientific decision is to evaluate future trajectories using absolute and displacement metrics side by side, preserve matching and anchor provenance, and explicitly count eligible/missing/future-supported rows. Independent fresh data would be needed to validate a new joint depth/tracking/motion architecture.

Evidence: swarm_original_carla/paired_scenario_contrasts.csv; phase9_integration/stress_all_method_ade_checks.csv; phase9_scientific_disposition.md; trajectory_error_cancellation_metrics.csv.

## What the sensitivity analyses establish, and what they do not

Before this synthesis, Phase 10's final new candidate failures were already established on the frozen evaluation cohort. Phase 11 asks a different question: do those conclusions change if one potentially influential log or clip is removed, or if weights are changed? The calculations use previously retained rows and make no new inference or fit. Each omission estimate has a different eligible count; they are sensitivity diagnostics, not new independent test folds.

| Diagnostic | New result | Interpretation |

| --- | --- | --- |

| Proxy minus reference D2 | 35.67–39.02 pp across 7 single-log omissions | Large target-agreement discrepancy persists; different denominators. |

| Robust gate minus LSTM metric FDE | 1.034–1.534 m across 7 single-log omissions | Candidate still loses to strong control. |

| Tesla coordinate minus raw robust FDE | 2.787–3.173 px across 63 single-clip omissions | Candidate deterioration persists despite weighting. |

| Cadence adaptive loss | 2.274 pp pooled; 2.073 pp equal eligible clip | Both summaries exceed the 2 pp pooled acceptance threshold. |

Exploratory cluster sampling should not be presented as proof of future performance. Seven historical logs and 63 clips have correlated repeated windows; the clip identifiers do not establish independent drives. The same source archive can be reused to test arithmetic and weighting but this does not create new calibration data or true reference labels. No tuning on the consumed confirmation cohort is justified by the additional summaries.

The decision implication is to stop parameter sweeps on the present data. Measurement validity, accurate anchor localization, and fresh reference support are more consequential than another small candidate change assessed with the same proxy. This is precisely the reason to consolidate Phase 11 before moving to project-level reproducibility.

Evidence: key_synthesis_findings.json; measurement_truth_log_bootstrap.csv; metric_forecast_leave_one_log_out.csv; tesla_forecast_weight_sensitivity.csv; cadence_quality_weight_sensitivity.csv.

## 11D: architecture decision register

The objective is not to declare a single production stack. Each retained component was originally selected under a specific research contract, with its own dataset support and frozen gates. Some components are retained as a useful representation despite known accuracy limits; some are provisional research defaults; a candidate may remain useful as a diagnostic but not be adopted. The architecture recommendation preserves these distinctions.

| Phase / component | Research recommendation |

| --- | --- |

| 1 Segmentation | Retain research segmentation baseline; improve lane semantics, topology and association with independent annotations. |

| 2 Metric geometry | Retain calibrated interface only where calibration and range support exist; improve long-range errors. |

| 3 Occupancy | Retain tri-state evidence and explicit UNKNOWN; improve occupied support and false-FREE failures. |

| 4 Tracking | Retain DS-Track-A and narrow DS-X under historical contracts; no blanket GMC or Phase4P promotion. |

| 5 Memory | Maintain observed versus hypothesized states separately; provisional MLP relevance gate only. |

| 6 Velocity | Retain HGB for eligible genuine measurement history; return unavailable if unsupported. |

| 7 Forecast | Retain CV-HGB provisional research default; no new robust gate or post-hoc learned promotion. |

| 8 Uncertainty | Retain conditioned ellipse as research representation, not calibrated risk or a planner decision. |

| 9 Simulation transfer | Preserve original/adapted and guard arms separately; do not promote failing geometry candidate or guard. |

| 10 Real footage | Retain D8 reference configuration for studied replay; no new coordinate forecast, schedule or metric Tesla claim. |

### Interfaces are more important than a label

The image-space tracker can be studied without pretending that its metric state is valid. The occupancy layer should consume metric geometry only under valid calibration and support, and UNKNOWN must not be overwritten by a memory hypothesis. A velocity estimator requires genuine metric observations and causal time deltas. A forecast requires a supported anchor and history; uncertainty should not manufacture reference support or identity. The project is not yet verified as one coherent road-ready runtime pipeline. A provisional recommendation for a component should not be silently interpreted as permission to deploy the integrated system.

Evidence: editorial_evidence/architecture_decision_register.csv; original phase dispositions; Phase11 checkpoint.

## What remains unresolved and why

| Gap | Disposition / next credible evidence |

| --- | --- |

| Independent Tesla boxes, lane/identity labels and drive-level split | Acquire blind independent annotations; adjudicate primary/secondary labels and seal untouched drives before evaluation. |

| Metric Tesla ego pose, depth and motion | Verify per-camera intrinsics/extrinsics and synchronized reference pose/range. |

| Full upstream causes of sparse occupancy failure | Existing oracle and gate interventions identify contributors; exact original dense intermediate arrays incomplete. Fresh controlled replay required for additional causal attribution. |

| Exact historical media review | 38 numerical cases reviewed; 24 exact visual panels verified; 14 unresolved. No fabricated examples. |

| Independent cross-dataset generalization | Freeze a genuinely independent reference-supported cohort; do not retune consumed holdouts. |

| Full raw-input reproducibility and runtime | Phase 12 task; historical evaluator replays and scoped benchmarks are not clean end-to-end pipeline verification. |

| Evaluator correctness | Phase 9 membership corrected; earlier Phase 8 algebra checked; no universal historic correctness assumption. |

| Another parameter sweep | Stop: existing negative findings and evidence gaps do not justify arbitrary further sweeps on consumed data. |

New experimental work can be justified by one consequential unanswered hypothesis, a meaningful control, adequate independent evidence, and a predeclared acceptance criterion. Increasing sample volume without independent label quality, or running more hyperparameters on an already consulted validation cohort, cannot close the central gaps. Research stopping is not the same thing as solving every scientific challenge.

For Phase 12 the appropriate objectives include a bounded raw-RGB-to-perception reproduction with archived inputs and checkpoint, audit of artifact provenance, transparent timing scope, and an integrated report/demo that clearly distinguishes facts from work still missing. Raw evaluation ledgers from same-host evaluator replay are valuable but insufficient for a clean-machine reproduction claim. The Phase 11 research recommendation is complete at its bounded evidentiary scope; no independent Tesla performance or deployment acceptance follows.

Evidence: editorial_evidence/research_gap_register.csv; phase9_to_12_closeout_checklist.md; Phase11_Technical_Review_Draft.md.

## 11E: reproducibility, artifacts and report navigation

The Phase 11 checkpoint is retained locally on the workstation in DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4. Its Python generators, intermediate failed attempts, numeric tables, source manifests, exact case register, output manifests, report draft and technical receipts remain available. The phase logs are stored in the project repository. The expanded individual atlas keeps unmodified historical assets separate from newly derived PNG plots with source paths, SHA-256, dimensions, caption and interpretation. All atlas figure IDs are stable; captions in the report identify the source and limitations. Large or densely detailed figures should also be viewed as their native PNG.

| File / location | Purpose |

| --- | --- |

| analysis_input_manifest.csv, historical_hash_rechecks.csv | Source paths, byte counts and expected/current digest checks. |

| master_ablation_matrix.csv + historical matched contrasts | Structured quantitative comparison records, not independent experiments. |

| selected_controlled_ablation_register.csv | Ten principal comparisons and engineering dispositions. |

| cross_phase_failure_evidence_register.csv, targeted_case_review_register.csv | Unit-aware failure and contextual review index. |

| trajectory_error_reconciliation.csv, measurement_truth_* | Exact decomposition and reference sensitivity. |

| metric_forecast_leave_one_log_out.csv, tesla_forecast_weight_sensitivity.csv | Matched forecast robustness diagnostics. |

| cadence_quality_weight_sensitivity.csv, cadence_timing_pair_reconciliation.csv | Quality aggregation and scoped timing separately. |

| architecture_decision_register.csv, research_gap_register.csv | Component decisions and research boundary. |

| phase11_checkpoint_receipt.json, final_checkpoint_manifest.csv | Pre-report numerical checkpoint and local file integrity. |

| main.tex, sections/, preamble.tex | Editable modular LaTeX report source. |

| pdf_figure_page_index.csv, figure_manifest.csv | Exact report page and individual atlas path for every included figure. |

For a targeted text revision, edit the corresponding LaTeX section file and recompile main.tex with the retained preamble and adjacent atlas. The report generator is also saved for reproducibility; do not rerun the initial generator over manually revised section files unless deliberately regenerating them. The Markdown companion contains the same initial section material and figure references; after any later direct source edit it must be synchronized before a new release. LaTeX recompilation is not a rerun of the research experiments.

No private Tesla footage or underlying personal camera archive was publicly uploaded. The report is local research documentation. Reference/label limitations, prior log exposure, target support and exact dataset-specific deployment boundaries remain explicit. The appendix organizes the remaining selected figures by their evidence family. It is not new experimental activity.

Evidence: phase11_project_log.md; phase11_checkpoint_receipt.json; final_checkpoint_manifest.csv; figure atlas verification and generated report receipts.

## Individual figure register

- F001 Lane support sensitivity — Recovered 1,000-image development checkpoint; zero-support stratum is not physical lane truth. (historical_media/01_checkpoint_quantitative/M001_lane_support_sensitivity.png)

- F002 Phase 2 — Holdout depth error by range — Two historical holdout scenes; projected LiDAR points are correlated. (historical_media/01_checkpoint_quantitative/M002_phase_2_holdout_depth_error_by_range.png)

- F003 Phase 2 — Aggregation changes the apparent benefit — Point-weighted and equal-range-bin averages answer different questions. (historical_media/01_checkpoint_quantitative/M003_phase_2_aggregation_changes_the_apparent_benefit.png)

- F004 Phase 3 — Point versus surface evidence — Identical sparse-reference frame support; no dense traversability guarantee. (historical_media/01_checkpoint_quantitative/M004_phase_3_point_versus_surface_evidence.png)

- F005 Phase 4 — Does GMC improve the frozen tracker? — Matched scene cohort; metrics have different semantics; no joint scalar score. (historical_media/01_checkpoint_quantitative/M005_phase_4_does_gmc_improve_the_frozen_tracker.png)

- F006 Phase 5 — Memory retention trades off with unsupported emissions — Support denominator differs from per-observed burden; no physical existence claim. (historical_media/01_checkpoint_quantitative/M006_phase_5_memory_retention_trades_off_with_unsupported_emissions.png)

- F007 Phase 6 — Velocity estimator substitution — 1,951 matched reference-supported expanded velocity rows. (historical_media/01_checkpoint_quantitative/M007_phase_6_velocity_estimator_substitution.png)

- F008 Forecast performance — 3,370 frozen reference-valid anchors; same cohorts for each comparison. (historical_media/01_checkpoint_quantitative/M008_forecast_performance.png)

- F009 Exact squared-error decomposition — Absolute squared error = anchor² + displacement² + cross term; not additive ADE. (historical_media/01_checkpoint_quantitative/M009_exact_squared_error_decomposition.png)

- F010 Uncertainty by anchor error — Truth-defined stratum; not available to operational filters. Coverage is conditional on matched windows. (historical_media/01_checkpoint_quantitative/M010_uncertainty_by_anchor_error.png)

- F011 Phase 9 — Correct ellipse membership, not model changes — Archived double-threshold result superseded. Correct membership is <=1. (historical_media/01_checkpoint_quantitative/M011_phase_9_correct_ellipse_membership_not_model_changes.png)

- F012 False FREE guard — Same adapted geometry; FREE withdrawal does not establish safe occupancy. (historical_media/01_checkpoint_quantitative/M012_false_free_guard.png)

- F013 Phase 10 — Proxy optimism across recording logs — Seven historical nuScenes logs; separate denominators. Not Tesla ground truth. (historical_media/01_checkpoint_quantitative/M013_phase_10_proxy_optimism_across_recording_logs.png)

- F014 Metric forecast sensitivity — Historical 3 s reference-supported forecast; omission of one log at a time, no new fit. (historical_media/01_checkpoint_quantitative/M014_metric_forecast_sensitivity.png)

- F015 Tesla forecast sensitivity — Matched detector-proxy 2 s endpoints; clips are not independent drives. (historical_media/01_checkpoint_quantitative/M015_tesla_forecast_sensitivity.png)

- F016 Cadence quality sensitivity — 65 processing clips; zero-reference clips excluded from equal-clip rates; pooled gate only. (historical_media/01_checkpoint_quantitative/M016_cadence_quality_sensitivity.png)

- F017 Paired scoped timing — Four clips × two repeats; not full pipeline FPS. Warmup removed. (historical_media/01_checkpoint_quantitative/M017_paired_scoped_timing.png)

- F018 Phase 1 — archived best-stratum lane segmentation, best_01_c8618b44-a824d6ae — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M018_phase_1_archived_best_stratum_lane_segmentation_best_01_c8618b44_a824d6ae.png)

- F019 Phase 1 — archived best-stratum lane segmentation, best_02_c6874e8e-439ea4de — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M019_phase_1_archived_best_stratum_lane_segmentation_best_02_c6874e8e_439ea4de.png)

- F020 Phase 1 — archived middle-stratum lane segmentation, middle_01_c6bb7ee7-9fec7fdb — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M020_phase_1_archived_middle_stratum_lane_segmentation_middle_01_c6bb7ee7_9fec7fdb.png)

- F021 Phase 1 — archived middle-stratum lane segmentation, middle_02_ba508231-1b6ab5b0 — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M021_phase_1_archived_middle_stratum_lane_segmentation_middle_02_ba508231_1b6ab5b0.png)

- F022 Phase 1 — archived worst-stratum lane segmentation, worst_01_b20b1e63-4d8478a4 — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M022_phase_1_archived_worst_stratum_lane_segmentation_worst_01_b20b1e63_4d8478a4.png)

- F023 Phase 1 — archived worst-stratum lane segmentation, worst_02_b20eae11-149766ce — Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate. (historical_media/02_phase1_original_measured/M023_phase_1_archived_worst_stratum_lane_segmentation_worst_02_b20eae11_149766ce.png)

- F024 Phase 2 — Official 3D-box projection context — Historical calibrated camera projection illustration, not a new validation. Projected box support differs from dense physical occupancy. (historical_media/03_phase2_original_measured/M024_phase_2_official_3d_box_projection_context.png)

- F025 Phase 2 — Sparse LiDAR projected over camera context — Original measured example; projected LiDAR support is sparse and correlated, not dense image truth. (historical_media/03_phase2_original_measured/M025_phase_2_sparse_lidar_projected_over_camera_context.png)

- F026 Phase 2 — Metric-depth output example — Historical single-frame metric-depth visualization; paired relative-depth rendering is a different representation of the same archived frame. Single case not aggregate accuracy. (historical_media/03_phase2_original_measured/M026_phase_2_metric_depth_output_example.png)

- F027 Phase 2 — Relative-depth output example — Historical relative-depth representation of the same archived camera frame; relative appearance does not indicate absolute metric calibration. (historical_media/03_phase2_original_measured/M027_phase_2_relative_depth_output_example.png)

- F028 Phase 2 — Near-range internal-validation depth example — Deterministic near-range internal-validation example; not frozen final holdout or independent object-ground-truth. (historical_media/03_phase2_original_measured/M028_phase_2_near_range_internal_validation_depth_example.png)

- F029 Phase 2 — Highest-error internal-validation depth example — Deterministically selected highest-error internal-validation frame; illustrates failure, not frequency or population prevalence. (historical_media/03_phase2_original_measured/M029_phase_2_highest_error_internal_validation_depth_example.png)

- F030 Phase 3 — false free visible support · R001_P3_scene-0630 — EXACT_SAVED_GRID_AND_REFERENCE. 20 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 0, while supported free TP changes 94 to 0. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M030_phase_3_false_free_visible_support_r001_p3_scene_0630.png)

- F031 Phase 3 — false free visible support · R002_P3_scene-1064 — EXACT_SAVED_GRID_AND_REFERENCE. 17 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 14, while supported free TP changes 68 to 58. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M031_phase_3_false_free_visible_support_r002_p3_scene_1064.png)

- F032 Phase 3 — false free visible support · R003_P3_scene-0102 — EXACT_SAVED_GRID_AND_REFERENCE. 17 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 8, while supported free TP changes 231 to 216. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M032_phase_3_false_free_visible_support_r003_p3_scene_0102.png)

- F033 Phase 3 — false free visible support · R004_P3_scene-0562 — EXACT_SAVED_GRID_AND_REFERENCE. 88 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 50, while supported free TP changes 172 to 162. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M033_phase_3_false_free_visible_support_r004_p3_scene_0562.png)

- F034 Phase 3 — false free visible support · R005_P3_scene-1068 — EXACT_SAVED_GRID_AND_REFERENCE. 31 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 2, while supported free TP changes 102 to 76. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M034_phase_3_false_free_visible_support_r005_p3_scene_1068.png)

- F035 Phase 3 — false free visible support · R006_P3_scene-0268 — EXACT_SAVED_GRID_AND_REFERENCE. 18 supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves 10, while supported free TP changes 112 to 104. Limit: This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M035_phase_3_false_free_visible_support_r006_p3_scene_0268.png)

- F036 Phase 6 — velocity or closing error · R021_P6_scene-0813 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 16.110m/s, HGB speed 3.803m/s; vector error 19.913m/s. Raw surface-to-reference-center offset 2.512m. Previous supported reference changed/unknown; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M036_phase_6_velocity_or_closing_error_r021_p6_scene_0813.png)

- F037 Phase 6 — velocity or closing error · R022_P6_scene-0580 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 15.321m/s, HGB speed 0.364m/s; vector error 15.628m/s. Raw surface-to-reference-center offset 1.681m. Previous supported reference changed/unknown; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M037_phase_6_velocity_or_closing_error_r022_p6_scene_0580.png)

- F038 Phase 6 — velocity or closing error · R023_P6_scene-0803 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 14.445m/s, HGB speed 0.410m/s; vector error 14.217m/s. Raw surface-to-reference-center offset 0.113m. Previous supported reference unchanged; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M038_phase_6_velocity_or_closing_error_r023_p6_scene_0803.png)

- F039 Phase 6 — velocity or closing error · R024_P6_scene-1053 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 9.087m/s, HGB speed 0.105m/s; vector error 9.188m/s. Raw surface-to-reference-center offset 6.352m. Previous supported reference changed/unknown; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M039_phase_6_velocity_or_closing_error_r024_p6_scene_1053.png)

- F040 Phase 6 — velocity or closing error · R025_P6_scene-0811 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 5.788m/s, HGB speed 0.205m/s; vector error 5.987m/s. Raw surface-to-reference-center offset 1.064m. Previous supported reference unchanged; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M040_phase_6_velocity_or_closing_error_r025_p6_scene_0811.png)

- F041 Phase 6 — velocity or closing error · R026_P6_scene-0380 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Reference speed 3.703m/s, HGB speed 0.297m/s; vector error 3.405m/s. Raw surface-to-reference-center offset 2.333m. Previous supported reference unchanged; paired baseline and history included. Limit: Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M041_phase_6_velocity_or_closing_error_r026_p6_scene_0380.png)

- F042 Phase 7 — trajectory anchor or motion error · R027_P7_scene-0447 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 38.841m falls to 0.431m when translated to the reference anchor; original anchor error 38.436m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M042_phase_7_trajectory_anchor_or_motion_error_r027_p7_scene_0447.png)

- F043 Phase 7 — trajectory anchor or motion error · R028_P7_scene-0947 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 36.678m falls to 0.325m when translated to the reference anchor; original anchor error 36.357m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M043_phase_7_trajectory_anchor_or_motion_error_r028_p7_scene_0947.png)

- F044 Phase 7 — trajectory anchor or motion error · R029_P7_scene-0450 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 36.428m falls to 0.623m when translated to the reference anchor; original anchor error 36.343m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M044_phase_7_trajectory_anchor_or_motion_error_r029_p7_scene_0450.png)

- F045 Phase 7 — trajectory anchor or motion error · R030_P7_scene-0363 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 20.576m falls to 12.487m when translated to the reference anchor; original anchor error 8.106m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M045_phase_7_trajectory_anchor_or_motion_error_r030_p7_scene_0363.png)

- F046 Phase 7 — trajectory anchor or motion error · R031_P7_scene-0945 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 16.497m falls to 0.258m when translated to the reference anchor; original anchor error 16.253m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M046_phase_7_trajectory_anchor_or_motion_error_r031_p7_scene_0945.png)

- F047 Phase 7 — trajectory anchor or motion error · R032_P7_scene-0448 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC_WITH_TRAJECTORIES. CV-HGB 3s absolute ADE 3.138m falls to 3.093m when translated to the reference anchor; original anchor error 6.180m. Limit: Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M047_phase_7_trajectory_anchor_or_motion_error_r032_p7_scene_0448.png)

- F048 Phase 8 — trajectory region miss · R033_P8_scene-0332 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=1, fixed propagated ellipse covered=0, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 2.252 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M048_phase_8_trajectory_region_miss_r033_p8_scene_0332.png)

- F049 Phase 8 — trajectory region miss · R034_P8_scene-0910 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=0, fixed propagated ellipse covered=1, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 1.046 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M049_phase_8_trajectory_region_miss_r034_p8_scene_0910.png)

- F050 Phase 8 — trajectory region miss · R035_P8_scene-0911 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=1, fixed propagated ellipse covered=1, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 1.067 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M050_phase_8_trajectory_region_miss_r035_p8_scene_0911.png)

- F051 Phase 8 — trajectory region miss · R036_P8_scene-0625 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=0, fixed propagated ellipse covered=0, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 1.861 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M051_phase_8_trajectory_region_miss_r036_p8_scene_0625.png)

- F052 Phase 8 — trajectory region miss · R037_P8_scene-0269 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=0, fixed propagated ellipse covered=0, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 1.235 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M052_phase_8_trajectory_region_miss_r037_p8_scene_0269.png)

- F053 Phase 8 — trajectory region miss · R038_P8_scene-0971 — EXACT_FRAME_CONTEXT_AND_SAVED_METRIC. Same forecast center; circle joint covered=0, fixed propagated ellipse covered=0, conditioned propagated ellipse covered=0; conditioned normalized residual peaks at 1.003 (>1 misses). Limit: Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim. Purpose-selected historical case, not random frequency estimation. (historical_media/04_historical_exact_case_review/M053_phase_8_trajectory_region_miss_r038_p8_scene_0971.png)

- F054 Phase 9 — lead braking · large recovery · fresh_lead_braking_02_challenge / 800 — Original CARLA large recovery case, episode fresh_lead_braking_02_challenge, frame 800. Original false FREE: 0 cells; adapted false FREE: 12; selected guard false FREE: 5; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M054_phase_9_lead_braking_large_recovery_fresh_lead_braking_02_challenge_800.png)

- F055 Phase 9 — lead braking · typical depth · fresh_lead_braking_07_challenge / 785 — Original CARLA typical depth case, episode fresh_lead_braking_07_challenge, frame 785. Original false FREE: 0 cells; adapted false FREE: 2; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M055_phase_9_lead_braking_typical_depth_fresh_lead_braking_07_challenge_785.png)

- F056 Phase 9 — lead braking · false free failure · fresh_lead_braking_05_challenge / 794 — Original CARLA false free failure case, episode fresh_lead_braking_05_challenge, frame 794. Original false FREE: 0 cells; adapted false FREE: 17; selected guard false FREE: 7; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M056_phase_9_lead_braking_false_free_failure_fresh_lead_braking_05_challenge_794.png)

- F057 Phase 9 — merge cut in · large recovery · fresh_merge_cut_in_04_challenge / 722 — Original CARLA large recovery case, episode fresh_merge_cut_in_04_challenge, frame 722. Original false FREE: 0 cells; adapted false FREE: 1; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M057_phase_9_merge_cut_in_large_recovery_fresh_merge_cut_in_04_challenge_722.png)

- F058 Phase 9 — merge cut in · typical depth · fresh_merge_cut_in_00_challenge / 715 — Original CARLA typical depth case, episode fresh_merge_cut_in_00_challenge, frame 715. Original false FREE: 0 cells; adapted false FREE: 0; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M058_phase_9_merge_cut_in_typical_depth_fresh_merge_cut_in_00_challenge_715.png)

- F059 Phase 9 — merge cut in · false free failure · fresh_merge_cut_in_01_challenge / 578 — Original CARLA false free failure case, episode fresh_merge_cut_in_01_challenge, frame 578. Original false FREE: 0 cells; adapted false FREE: 14; selected guard false FREE: 1; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M059_phase_9_merge_cut_in_false_free_failure_fresh_merge_cut_in_01_challenge_578.png)

- F060 Phase 9 — occlusion reappearance · large recovery · fresh_occlusion_reappearance_01_challenge / 945 — Original CARLA large recovery case, episode fresh_occlusion_reappearance_01_challenge, frame 945. Original false FREE: 11 cells; adapted false FREE: 3; selected guard false FREE: 3; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M060_phase_9_occlusion_reappearance_large_recovery_fresh_occlusion_reappearance_01_challenge_945.png)

- F061 Phase 9 — occlusion reappearance · typical depth · fresh_occlusion_reappearance_00_challenge / 684 — Original CARLA typical depth case, episode fresh_occlusion_reappearance_00_challenge, frame 684. Original false FREE: 11 cells; adapted false FREE: 1; selected guard false FREE: 1; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M061_phase_9_occlusion_reappearance_typical_depth_fresh_occlusion_reappearance_00_challenge_684.png)

- F062 Phase 9 — occlusion reappearance · false free failure · fresh_occlusion_reappearance_03_challenge / 906 — Original CARLA false free failure case, episode fresh_occlusion_reappearance_03_challenge, frame 906. Original false FREE: 8 cells; adapted false FREE: 7; selected guard false FREE: 7; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M062_phase_9_occlusion_reappearance_false_free_failure_fresh_occlusion_reappearance_03_challenge_906.png)

- F063 Phase 9 — pedestrian crossing · large recovery · fresh_pedestrian_crossing_04_challenge / 768 — Original CARLA large recovery case, episode fresh_pedestrian_crossing_04_challenge, frame 768. Original false FREE: 0 cells; adapted false FREE: 0; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M063_phase_9_pedestrian_crossing_large_recovery_fresh_pedestrian_crossing_04_challenge_768.png)

- F064 Phase 9 — pedestrian crossing · typical depth · fresh_pedestrian_crossing_06_challenge / 725 — Original CARLA typical depth case, episode fresh_pedestrian_crossing_06_challenge, frame 725. Original false FREE: 0 cells; adapted false FREE: 0; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M064_phase_9_pedestrian_crossing_typical_depth_fresh_pedestrian_crossing_06_challenge_725.png)

- F065 Phase 9 — pedestrian crossing · false free failure · fresh_pedestrian_crossing_01_challenge / 746 — Original CARLA false free failure case, episode fresh_pedestrian_crossing_01_challenge, frame 746. Original false FREE: 0 cells; adapted false FREE: 3; selected guard false FREE: 1; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M065_phase_9_pedestrian_crossing_false_free_failure_fresh_pedestrian_crossing_01_challenge_746.png)

- F066 Phase 9 — weather · large recovery · fresh_weather_00_challenge / 708 — Original CARLA large recovery case, episode fresh_weather_00_challenge, frame 708. Original false FREE: 0 cells; adapted false FREE: 1; selected guard false FREE: 1; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M066_phase_9_weather_large_recovery_fresh_weather_00_challenge_708.png)

- F067 Phase 9 — weather · typical depth · fresh_weather_02_challenge / 859 — Original CARLA typical depth case, episode fresh_weather_02_challenge, frame 859. Original false FREE: 0 cells; adapted false FREE: 0; selected guard false FREE: 0; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M067_phase_9_weather_typical_depth_fresh_weather_02_challenge_859.png)

- F068 Phase 9 — weather · false free failure · fresh_weather_04_challenge / 1087 — Original CARLA false free failure case, episode fresh_weather_04_challenge, frame 1087. Original false FREE: 0 cells; adapted false FREE: 10; selected guard false FREE: 10; all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution. (historical_media/05_phase9_case_plates/M068_phase_9_weather_false_free_failure_fresh_weather_04_challenge_1087.png)

- F069 Phase 9 — Unmatched eligible detection target — One purpose-selected eligible target missed by frozen detector; not population miss rate. (historical_media/06_phase9_downstream_cases/M069_phase_9_unmatched_eligible_detection_target.png)

- F070 Phase 9 — Identity-switch frame sequence — Adjacent-frame sequence; neighboring images are context, not independent switch incidents. (historical_media/06_phase9_downstream_cases/M070_phase_9_identity_switch_frame_sequence.png)

- F071 Phase 9 — Anchor/displacement cancellation case — Same archived case paths; absolute and displacement ADE differ, not a unique upstream cause. (historical_media/06_phase9_downstream_cases/M071_phase_9_anchor_displacement_cancellation_case.png)

- F072 Phase 9 — New false-positive risk region example — Exact intersection flag against a causal ego-disk proxy; geometric case, not probability. Do not use archived joint coverage. (historical_media/06_phase9_downstream_cases/M072_phase_9_new_false_positive_risk_region_example.png)

- F073 Phase 9 — Recovered positive risk-region example — Exact intersection flag against a causal ego-disk proxy; geometric case, not probability. Do not use archived joint coverage. (historical_media/06_phase9_downstream_cases/M073_phase_9_recovered_positive_risk_region_example.png)

- F074 Phase 10 — Figure 06 gmc high consensus accepted — GMC high-consensus accepted case; demonstrates conditional transform acceptance, not calibrated metric localization. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M074_phase_10_figure_06_gmc_high_consensus_accepted.png)

- F075 Phase 10 — Figure 07 gmc low consensus rejected — GMC low-consensus rejected case; demonstrates failure of correspondence gate on archived example. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M075_phase_10_figure_07_gmc_low_consensus_rejected.png)

- F076 Phase 10 — Figure 08 gmc all cadences rejected — GMC all-cadence rejection case; no successful track/geometry claim. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M076_phase_10_figure_08_gmc_all_cadences_rejected.png)

- F077 Phase 10 — Figure 09 gmc shorter cadence chain recovery — Shorter-cadence chain recovery example; motion transform acceptance is not position truth. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M077_phase_10_figure_09_gmc_shorter_cadence_chain_recovery.png)

- F078 Phase 10 — Figure 12 corrected depth correspondences — Corrected depth correspondence example; relative/image-space consistency does not establish absolute range. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M078_phase_10_figure_12_corrected_depth_correspondences.png)

- F079 Phase 10 — Figure 18 forecast actual frame examples — Archived forecast frame examples; illustrated trajectories use detector-proxy endpoints, not independent metric truth. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M079_phase_10_figure_18_forecast_actual_frame_examples.png)

- F080 Phase 10 — Figure 22 component propagation — Archived component-propagation figure; use original cohort and distinct metric units, not a universal causal proof. Existing original review figure; archived scope. May contain multiple related panels. (historical_media/07_phase10_local_demonstrators/M080_phase_10_figure_22_component_propagation.png)

- F081 Phase 10 — P10_003 Perception + tracks representative frame — Archived deterministic P10_003 review frame; visual perception and track outputs are not actual object truth. Deterministic middle archived review frame; private footage, model output not ground truth. (historical_media/07_phase10_local_demonstrators/M081_phase_10_p10_003_perception_tracks_representative_frame.png)

- F082 Phase 10 — P10_003 Segmentation mask representative frame — Archived deterministic P10_003 segmentation mask, paired with the perceptual frame only. Predicted class mask is not manual ground truth. Deterministic middle archived review frame; private footage, model output not ground truth. (historical_media/07_phase10_local_demonstrators/M082_phase_10_p10_003_segmentation_mask_representative_frame.png)

- F083 Phase 10 — P10_011 Perception + tracks representative frame — Archived deterministic P10_011 review frame; visual perception and track outputs are not actual object truth. Deterministic middle archived review frame; private footage, model output not ground truth. (historical_media/07_phase10_local_demonstrators/M083_phase_10_p10_011_perception_tracks_representative_frame.png)

- F084 Phase 10 — P10_011 Segmentation mask representative frame — Archived deterministic P10_011 segmentation mask, paired with the perceptual frame only. Predicted class mask is not manual ground truth. Deterministic middle archived review frame; private footage, model output not ground truth. (historical_media/07_phase10_local_demonstrators/M084_phase_10_p10_011_segmentation_mask_representative_frame.png)

- F085 Archived hash audit — records by provenance source — 901 records passed, including 32 snapshot references; 872 unique paths. Repeated paths are provenance checks, not independent data. (new_quantitative/Q001_hash_audit_provenance.png)

- F086 Historical artifact inventory — retained evidence types — 108 selected inventory rows; not a full inventory of every image, dataset or checkpoint. (new_quantitative/Q002_inventory_evidence_type.png)

- F087 Master comparison matrix — evidence kind by phase — 338 rows; repeated methods, metrics and cohorts are not distinct tests. Phase 1 is descriptive, not an ablation. (new_quantitative/Q003_comparison_matrix_coverage.png)

- F088 Cross-phase failure register — diagnostic record counts — 4,658 heterogeneous records. Counts have different diagnostic support and units, and cannot be compared as event prevalence. (new_quantitative/Q004_failure_register_record_coverage.png)

- F089 Targeted review — exact visual support versus unresolved media — 38 deterministic cases; 24 exact saved visual contexts, 14 unresolved. This is selected review coverage, not sampled risk. (new_quantitative/Q005_targeted_visual_support.png)

- F090 Phase 1 — lane disagreement among flagged images only — 31 flagged cases from recovered 1,000-image development set. Pixel counts are annotation disagreements, not physical lane failures. (new_quantitative/Q006_lane_flagged_pixel_counts.png)

- F091 Phase 2 — depth threshold accuracy by reference range — Two historical holdout scenes; range bin support is sparse projected LiDAR and correlated. Not a new holdout. (new_quantitative/Q007_depth_delta1_range.png)

- F092 Phase 2 — development calibration options — 244,639 projected reference samples per arm; development calibration only, not an independent selection result. (new_quantitative/Q008_depth_development_calibrators.png)

- F093 Phase 3 — temporal carry changes occupancy evidence — Matched sparse supported cells; scene-cluster intervals exploratory. Metric directions differ (false rates lower is better). (new_quantitative/Q009_occupancy_temporal_carry.png)

- F094 Phase 3 — compare aligned and unaligned temporal carry — Same evaluated frames; no claim of road traversability, scene-cluster intervals exploratory. (new_quantitative/Q010_occupancy_carry_alignment.png)

- F095 Phase 4 — full tracking design contrast — Identical frozen detector/evaluation cohort; changes design bundle. IDF1 higher is preferable; switch/error rates lower. (new_quantitative/Q011_tracking_design_delta.png)

- F096 Phase 5 — observed-only and selected learned persistence contrasts — Identical selected natural-gap cohort; burden uses observed denominator distinct from supported coverage; no physical ghost rate. (new_quantitative/Q012_persistence_selection_bundle.png)

- F097 Phase 6 — velocity estimator versus zero-motion baseline — 1,951 matched reference-supported windows; 5 recording logs. Reference targets are pose-derived. (new_quantitative/Q013_velocity_zero_motion.png)

- F098 Phase 7 — retained CV-HGB versus LSTM by horizon — Same 3,370 reference-valid windows; frozen expanded confirmation cohort. ADE absolute includes position; displacement removes initial offset. (new_quantitative/Q014_forecast_lstm_comparison.png)

- F099 Phase 7 — cancellation can make oracle anchor correction worse — 3,370 matched method-windows per method; exact squared decomposition, reference-only oracle is not a deployable intervention. (new_quantitative/Q015_oracle_anchor_cancellation.png)

- F100 Phase 9 — fresh CARLA depth regression by scenario family — All 80 frozen episodes, 16 per family; pooled all uses same projected support. Pixel counts are not independent samples. (new_quantitative/Q016_carla_depth_scenario_family.png)

- F101 Phase 9 — fresh CARLA false FREE by scenario family — 80 frozen episodes; within-family original/adapted matched support, sparse labels. False FREE is not collision probability. (new_quantitative/Q017_carla_false_free_family.png)

- F102 Phase 9 — free and occupied-surface recall by scenario family — All frozen 80 episodes; FREE and OCC denominators distinct. No road-readiness claim. (new_quantitative/Q018_carla_recall_family.png)

- F103 Phase 9 — sensitivity to event-supported pairs — Supported-pair subset changes occlusion coverage (6 of 16 episodes); no outcome-based new selection. Pairs overlap with full cohort. (new_quantitative/Q019_carla_event_support_sensitivity.png)

- F104 Phase 9 — original geometry: stress-induced forecast ADE change — Within each stress test nominal and candidate matched windows only; support counts differ across stress types (1,558 / 1,726 / 1,973). (new_quantitative/Q020_carla_original_stress_delta.png)

- F105 Phase 9 — adapted geometry: stress-induced forecast ADE change — Within each stress test nominal and candidate matched windows only; support counts differ across stress types (1,558 / 1,726 / 1,973). (new_quantitative/Q021_carla_adapted_stress_delta.png)

- F106 Phase 9 — original CARLA: absolute/displacement ranking reversal — Historical 40-pair holdout; 2,195 reference-supported windows. Absolute and displacement metrics answer different questions. (new_quantitative/Q022_carla_forecast_rank_reversal.png)

- F107 Phase 9 — oracle-only mechanism diagnostic — Original 40-pair CARLA matched cohort, 2,195 windows; oracle reference anchor/velocity not deployable nor a physical intervention. (new_quantitative/Q023_carla_oracle_diagnostics.png)

- F108 Phase 9 — historical CARLA tracking transfer — 40 matched scenario pairs; IDF1 prediction denominator differs between arms. Exploratory paired bootstrap; no equivalence or promotion. (new_quantitative/Q024_carla_tracking_transfer.png)

- F109 Phase 9 — historical risk-region flags: actual disk — 40 original scenario pairs; 90 positive and 2105 negative reference-supported flags. Not collision probabilities or independent safety outcomes. (new_quantitative/Q025_carla_risk_truth_actual_disk.png)

- F110 Phase 9 — historical risk-region flags: target footprint — 40 original scenario pairs; 131 positive and 1598 negative reference-supported flags. Not collision probabilities or independent safety outcomes. (new_quantitative/Q026_carla_risk_truth_target_footprint.png)

- F111 Phase 9 — corrected joint membership across retained cohorts — Correct unit-ellipse membership replaces archived wrong threshold. Cohorts overlap; no model change. Coverage is not risk probability. (new_quantitative/Q027_carla_corrected_membership_cohorts.png)

- F112 Phase 10 — projected-reference recall and dense-detector agreement — 7 historical nuScenes logs, 4,901 projected reference objects vs 4,143 dense detector objects, repeated across arms. Separate denominators. (new_quantitative/Q028_measurement_pooled_arms.png)

- F113 Phase 10 — shared blind spots on projected-reference objects — Four arms reuse the same projected reference objects and recording logs; counts are not independent. Projection is not complete Tesla gold truth. (new_quantitative/Q029_measurement_joint_miss.png)

- F114 Phase 10 — proxy/reference gap across log omission checks — Historical 7 logs, reference and dense denominators differ; leave-one-log-out and bootstrap are dependent sensitivity diagnostics, not new validation. (new_quantitative/Q030_measurement_gap_sensitivity.png)

- F115 Phase 10 — robust-gate comparison: Displacement FDE — Development: 1,398 anchors / 4 logs; confirmation: 3,370 / 7 logs. Exploratory matched log bootstrap; no new fit or retuning. (new_quantitative/Q031_robust_gate_disp_FDE.png)

- F116 Phase 10 — robust-gate comparison: Absolute FDE — Development: 1,398 anchors / 4 logs; confirmation: 3,370 / 7 logs. Exploratory matched log bootstrap; no new fit or retuning. (new_quantitative/Q032_robust_gate_absolute_FDE.png)

- F117 Phase 10 — coordinate forecast against all archived comparators — 15,941 same proxy anchors, 63 clips; image-space error, not a true calibrated metric-space Tesla reference. (new_quantitative/Q033_tesla_comparator_rank.png)

- F118 Phase 10 — weighting by proxy anchors versus equal clips — All groups use shared matched detector-proxy anchors; chronology groups not independent verified drives. (new_quantitative/Q034_tesla_group_weighting.png)

- F119 Phase 10 — proxy-anchor support and clip-level forecast regression — 63 clips; same-history paired targets are detector proxies, not independent truth. Anchors within clips are correlated. (new_quantitative/Q035_tesla_support_vs_regression.png)

- F120 Phase 10 — detector agreement loss across evaluation chronology groups — Chronology group diagnostics only. The 2 pp line is defined on pooled evaluation, not a gate per group. (new_quantitative/Q036_cadence_group_quality.png)

- F121 Phase 10 — per-clip cadence agreement loss and reference support — 64 eligible clips plus one zero-reference processed clip; zero-reference rates excluded. Dashed 2 pp line is pooled gate, not per-clip acceptance. (new_quantitative/Q037_cadence_clip_support.png)

- F122 Phase 10 — scoped timing versus evaluation agreement loss — Quality: 65 evaluation clips, 147,612 cached references. Timing: separate 4 clips x 2 repeats; not an end-to-end same-clip speed/quality curve. (new_quantitative/Q038_cadence_quality_latency_tradeoff.png)

- F123 Phase 10 historical — Accepted pair fraction (%) — Historical camera-plane matched/accepted pair diagnostics. Acceptance denominators are evaluated pairs; residuals use exact common accepted support. Not metric pose. (new_quantitative/Q039_motion_acceptance.png)

- F124 Phase 10 historical — Mean pair-median residual (px) — Historical camera-plane matched/accepted pair diagnostics. Acceptance denominators are evaluated pairs; residuals use exact common accepted support. Not metric pose. (new_quantitative/Q040_motion_common_residual.png)

- F125 Phase 10 historical — low-rate residual on all-rate common support — Historical common accepted pairs at all rates, per method and threshold. Selection-conditioned and image-plane only, not absolute pose. (new_quantitative/Q041_motion_lowrate_common_residual.png)

- F126 Phase 10 historical — mixed-cadence common sparse unobserved support — Matched common sparse-unobserved support; center residual conditional on successful common match. Proxy agreement is not ground truth. (new_quantitative/Q042_mixed_cadence_sparse_support.png)

- F127 Phase 10 historical — archived constant-acceleration forecast comparisons — Common CA support for D8_M8, each horizon uses its own matched cohort. Camera-plane detector-proxy residual, not metric physical motion. (new_quantitative/Q043_forecast_archive_common_ca.png)