# DriveScene V2 - Phase 10: Real-world transfer & measurement validation

Michael Arrant | 18 December 2026 | Technical closeout: NO_PROMOTION

Project: https://github.com/MichaelArrant/DriveScene_V2


## 1. What is DriveScene?

DriveScene V2 is Michael Arrant's independent camera-centric autonomous-perception research project. It investigates how monocular RGB measurements, semantic segmentation, object detection, calibration and scene geometry, temporal tracking, persistent spatial evidence, velocity estimation, forecasting and uncertainty propagate through an integrated perception stack. The goal is to understand the engineering and mathematical limits of each interface, not to build or certify a road-ready autonomous-driving system.

The predecessor, DriveScene V1, was a 2D perception and multi-object tracking prototype using YOLOv8m and ByteTrack on BDD100K footage, including explicit failure analysis. V2 extends that work from image-space masks and local track IDs toward calibrated metric coordinates where reference data exist. BDD100K retains the original 2D semantic task; nuScenes contributes calibrated cameras, ego pose, LiDAR and 3D annotation references; CARLA supplies controlled simulated scenarios. Phase 10 asks what survives transfer to Michael's personal Tesla dashcam footage, where calibration, independent identity annotations and metric pose truth are absent.

The system is modular so failures can be isolated instead of hidden inside aggregate visual scores. A technically successful replay, low residual, or high detector agreement is not proof that a car, lane, position or future trajectory is correct. Every scientific claim in this report is tied to its measurement support, reference source and scope.

- F002 [Perception to forecasting pipeline](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/002_perception_to_forecasting_pipeline.png) — Conceptual signal-flow diagram; not a measured accuracy result. (PDF p. 5)

Phase 0 is not a new phase; historical V1 is the predecessor. Repo: https://github.com/MichaelArrant/DriveScene_V2 (origin verified; private footage not published).

Evidence: Project logs 1-9; final_report_context_notes.md; Phase 10 project log.


## 2. Twelve-phase roadmap

Only Phase 10 is treated in depth here. Earlier phases are contextual dependencies; later phases are the consolidation and reproducibility activities, not a claim that all remaining gates have passed.

| Phase | One-sentence purpose |
| --- | --- |
| 1 · Semantics | Learn and evaluate road, alternative drivable-area and lane segmentation in image space. |
| 2 · Metric geometry | Use camera calibration and depth/geometry references to place image observations in physical coordinates where supported. |
| 3 · Occupancy | Convert aligned perception and depth into ego-centric FREE, OCCUPIED and UNKNOWN evidence. |
| 4 · Tracking | Associate detections through time with motion, appearance and local identity state. |
| 5 · Persistent state | Maintain separate observed and hypothesized actor/occupancy memory under temporarily missing observations. |
| 6 · Velocity | Estimate metric actor velocity and closing motion from noisy temporal measurements. |
| 7 · Forecast | Compare causal kinematic and learned temporal trajectory predictors over future horizons. |
| 8 · Uncertainty | Propagate trajectory uncertainty and assess potential geometric conflict without claiming calibrated risk. |
| 9 · Simulation | Exercise the frozen camera stack under controlled, reference-supported CARLA challenges. |
| 10 · Real footage | Investigate domain transfer, timebase, reference validity, forecasting and measured computational cost on personal footage. |
| 11 · Ablations / failure database | Consolidate controlled contrasts and cross-phase error mechanisms with explicit support and failure evidence. |
| 12 · Reproducibility / integration | Assemble reproducible source, numerical and visual evidence, documented runtime and publication-ready reports. |

Phase 10 research computation is closed with NO_PROMOTION; the independently labeled Tesla benchmark and public release remain open. Phases 11-12 are contextual next-stage objectives; previously completed preliminary replays are not full closure.

Evidence: Phase 1-9 project logs; phase9_to_12_closeout_checklist.md; phase12_text_first_documentation_requirements.md.


## 3. Executive summary: the conclusion

The thesis of Phase 10 is not that higher frequency, more sensors or a more complex predictor automatically improve autonomy. It is that an engineering change must improve a well-defined quantity on comparable evidence without moving the goalposts. Three final research questions were frozen: (A) do detector-based measurements tell the truth relative to independent projected references? (B) can a causal forecasting estimator beat strong simpler and learned controls? (C) can computation be reduced while retaining a predeclared quality threshold?

| Question | What was learned | Decision |
| --- | --- | --- |
| A · truth | D2 proxy agreement 81.63%; reference recall 44.91%; common misses 47.05%. | Proxy is not truth. |
| B · forecast | Metric LSTM 2.711 m vs new gate 4.045 m; Tesla raw robust 20.635 px vs coordinate candidate 23.677 px. | No new candidate promoted. |
| C · efficiency | Adaptive saves 5.67% scoped compute; loses 2.27 pp agreement vs 2 pp gate. | D8 retained. |

The private archive contains 420 unique recordings (15.653 GB) across four camera positions. Coverage extension processed the 105 accessible front-camera clips (49,474 sampled frames, capped nested 8 Hz schedule), not 420 camera model runs or 105 independent drives. The 73 new-development clips are the principal post-pilot research cohort; the 32 complementary clips complete coverage, not a fresh holdout.

All final technical workstreams and 416 integrity checks passed. Several substantive negative findings persisted. No metric Tesla depth, true trajectory accuracy, independently verified identity, safety, collision avoidance, or deployment validation is claimed.

- F006 [Validation and promotion gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/006_validation_and_promotion_gate.png) — Conceptual workflow. All closure candidates retain NO_PROMOTION. (PDF p. 8)

Evidence: Phase10_FinalClosure_20261218/aggregate_closure_receipt.json; phase10_final_research_disposition.md.


## 4. Phase 10 evolution: why reopen the original work?

A-F was the first inspectable transfer checkpoint: freeze personal footage windows, run frozen image-space perception/tracking, inspect coarse visual outputs and audit motion. G-N expanded into calibration feasibility, true media timestamps, relative depth, motion, temporal state, causal forecasts, robustness and a blind annotation packet. That was already technically closed, but the author deferred the PDF because too many scientific statements remained proxy-bound and the sample was shallow.

| 10A-F | 10G-N | Subsequent work |
| --- | --- | --- |
| A intake / B freeze | G calibration / timebase | Campaign A intake, B BDD audit |
| C frozen inference | H relative depth / I motion | Campaign C nuScenes, D CARLA |
| D diagnostics | J tracking / K forecast | Campaign E Tesla scale-up |
| E assisted visual review | L corruption / alignment | Motion, KF, SIFT, low Hz |
| F GMC synthesis | M blind review / N propagation | Closure A truth, B forecast, C cost |

The lettered Phase 10 stages, initial five-workstream campaign A-E and final three closure workstreams A-C are different naming systems; the naming reflects chronology rather than competing definitions of Phase 10. No earlier baseline was silently replaced.

- F001 [Phase 10 roadmap — original to final closure](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/001_phase_10_roadmap_original_to_final_closure.png) — Conceptual roadmap; no claim of independent Tesla validation. (PDF p. 10)

Evidence: phase10_project_log.md; phase10_post_pilot_decision_record.md; phase10_final_closure_plan.md.


## 5. Sources, cohort design and accessible footage

Original source ZIPs were privately decrypted/extracted. The verified accessible copy held 420 unique camera recordings, 15,653,360,080 bytes, 105 front candidates and 3,922,196,885 front bytes. Automated scan found 92 near-duplicate candidate pairs, two short clips and 19 low-change flags; those flags are screening cues, not human labels. An earlier approximately 70 GB reference was not fully accessible, so this report does not claim 70 GB analysis.

| Cohort | Clips or windows | Sampled frames | Role |
| --- | --- | --- | --- |
| Pilot primary | 24 | 1,200 nominal 2 Hz | Frozen original windows |
| Pilot supplement | 6 | 300 nominal 2 Hz | Separate raw-only roadway freeze |
| Expanded pilot | 30 | 5,910 nominal 8 Hz | Nested same original windows |
| New development | 73 | 34,929 | Primary expanded research cohort |
| Complementary | 32 | 14,545 | Remaining accessible front clips |
| Full accessible front | 105 | 49,474 | Coverage extension; not independent test |

These counts overlap: pilot windows are earlier subsets and should not be added to 49,474. Raw screening preceded model-output selection. Three provisional chronological groups, correlated windows/actors and near-duplicate clusters do not constitute 105 independent drives. All cameras retained in the archive, but the expanded inference is front-camera only.

- F016 [Archive inventory by camera](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/016_archive_inventory_by_camera.png) — All-camera archive inventory; not all cameras run through every model. (PDF p. 12)

Evidence: Phase10_Intake/all_camera_inventory_private.csv; campaign/A_intake/result.json; FullCoverage receipt; phase10_project_log.md.


## 6. 10A-10E: frozen pilot design

10A intake and 10B freeze used raw-only maximin screening of 103 eligible candidates, chronologically separated windows, file/frame hashes and an explicit 24-window primary split. Six roadway windows were separately frozen after the initial set exposed non-road controls; selection was raw-only and the primary was not overwritten. Combined 22 roadway and eight non-road/parking/access controls, 1,500 sampled frames and 150 AI-assisted visual-review frames.

10C froze SegFormer-B2 semantic masks (drivable, alternative, lane classes), YOLOv8m operating point, ImageNet ResNet18 appearance descriptors and the DS-Track-A/raw classical control. 10D derived detector counts, predicted mask occupancy, GMC acceptance, track support and diagnostic flags. 10E coarse AI-assisted review sought plausible and anomalous behaviors, not manually verified errors. 11,431 emitted observation rows across two variants and 858 flagged frame rows are dependent measurements, not distinct physical actors, ID switches or proven failures.

- F027 [Figure 02 condition coverage](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/027_figure_02_condition_coverage.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 13)
- F020 [Pilot sample frames by context](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/020_pilot_sample_frames_by_context.png) — Pilot windows only; repeated and correlated frames. (PDF p. 14)

Evidence: Phase10_10B_E_Evidence/condition_coverage.csv; combined_clip_summary_private.csv; phase10_project_log.md.


## 7. What the actual pilot imagery showed

Clear highways, underpasses and some night scenes often showed spatially plausible masks and local tracks. Potential failure leads include glare-related missing boxes, lane boundaries confused with road edges, alternative-drivable extension toward shoulders, near-foreground holes and intersection/parking fragmentation. Non-road controls are diagnostic context, not evidence of road competence. None of the 150 reviewed frames has independent verified human labels.

Segmentation and detector outputs may be internally consistent while wrong; visual plausibility is not IoU, precision, recall or safety. The examples below illustrate lane and depth outputs. The per-clip appendix retains an individual overlay, mask, relative-depth map and optional review plate for the 30 original windows. The model outputs must remain private until reviewed.

- F050 [Demo 01 lanes P10 006](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/050_demo_01_lanes_p10_006.png) — Original local footage demonstration; model outputs are not ground truth. (PDF p. 15)
- F054 [Demo 05 depth P10 007](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/054_demo_05_depth_p10_007.png) — Original local footage demonstration; model outputs are not ground truth. (PDF p. 16)

Evidence: Phase10_Research_Run_v1; Phase10_Research_Supplement_v1; original review figure manifest.


## 8. 10F: global motion compensation (GMC) audit

Image-space GMC estimates dominant camera-induced background motion, not physical camera pose. With same-class tracking and temporal warps, an accepted transform may maintain consistent image coordinates; false acceptances and rejections can both hurt downstream predictions. The original frozen gate considered geometric fit and inlier support. All 1,470 original Tesla transitions reproduced archived decisions and transforms; 7,800 Phase 9 ledger rows were compared as the same internal gate construct, never as cross-domain accuracy.

$$
\mathbf{p}'\approx A\mathbf{p}+\mathbf{b},\qquad r_i=\|\mathbf{p}'_i-(A\mathbf{p}_i+\mathbf{b})\|_2
$$

Illustrative affine transform; residual in pixels, not meters or calibrated vehicle displacement.

| Pilot roadway cadence | Accepted complete chains | Fraction |
| --- | --- | --- |
| 2 Hz | 100 / 264 | 37.9% |
| 4 Hz | 137 / 264 | 51.9% |
| 8 Hz | 186 / 264 | 70.5% |

Original masked roadway acceptance was 459/1,078; 595/600 quality-gate roadway rejections violated the inlier-ratio gate. The all-pixel matched intervals above have a different support and mask convention, so their rates are not interchangeable. Higher cadence improved the gate, not validated ego pose. Original 1,003 archived files (366,581,599 bytes) later rehashed exactly.

- F030 [Figure 05 roadway gmc cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/030_figure_05_roadway_gmc_cadence.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 18)

Evidence: Phase10_10F_Evidence/cadence_summary.csv; phase10_F_scientific_disposition.md.


## 9. 10G: calibration feasibility and actual time

The camera's onboard calibration is not available as verified intrinsics, extrinsics or synchronized ego pose. A camera pixel can define a ray under an assumed camera model, but not a metric location without depth/geometry. A ground plane is hypothetical unless its height, pose and validity are known. Prior nuScenes calibration cannot be reused for Tesla footage.

$$
\lambda\tilde{\mathbf{u}}=K[R\mid\mathbf{t}]\tilde{\mathbf{X}},\qquad \mathbf{r}=K^{-1}[u,v,1]^T
$$

Calibrated pinhole projection and back-projected ray; K, R and t require valid camera-specific calibration.

$$
\mathbf{X}(\alpha)=\mathbf{C}+\alpha\mathbf{r},\qquad \alpha=-\frac{\mathbf{n}^T\mathbf{C}+d}{\mathbf{n}^T\mathbf{r}}
$$

Illustrative ray-plane intersection. Near the horizon nᵀr approaches zero; sensitivity becomes large, and arbitrary camera assumptions cannot be treated as measurements.

G checked 30 source hashes, 5,910 sequential timestamps and 189 hypothetical normalized ray cases. Worst primary elapsed nominal-to-container deviation 2.2147 s (P10_019). This made actual presentation timestamps (PTS) essential: nominal sample frequency determines spacing targets, but state propagation uses measured media deltas, not synchronized vehicle clock.

- F035 [Figure 10 calibration sensitivity](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/035_figure_10_calibration_sensitivity.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 20)

Evidence: 10G_calibration_feasibility_v1; phase10_G_calibration_feasibility_disposition.md.


## 10. 10H: relative depth, not calibrated range

Depth Anything V2 ViTS produced 5,910 stride-4 relative signal maps from 30 windows. The purpose was to study temporal consistency when true depth is absent. A monocular relative prediction can be stable but geometrically wrong; the signal scale and offset are nuisance quantities, not meters. We use adjacent frame correspondence points rather than blindly subtracting maps at identical pixels.

Frozen correspondences: 640×480 grayscale; up to 400 Shi-Tomasi features, pyramidal LK 21×21 window/level 3; forward-backward residual <=1 half-resolution px; remove invalid/brightness mismatch >35. Six actor classes (confidence >=.35), 8-original-pixel expanded masks exclude candidate moving actors from background fit. Actor-box points are not static/dynamic labels or verified identities.

$$
\hat a,\hat b=\arg\min_{a>0,b}\sum_{i\in \mathcal{F}}\rho_\delta(d_{t,i}-a d_{t+\Delta,i}-b)
$$

Positive affine fit on disjoint checkerboard background fit cells, with least squares and three Huber reweightings; at least 20 fit and 20 held-out background points.

$$
e_{\rm rel}=\frac{\frac{1}{|\mathcal{T}|}\sum_{i\in\mathcal{T}}|d_{t,i}-(\hat a d_{t+\Delta,i}+\hat b)|}{P_{95}(d_t)-P_{05}(d_t)}
$$

Evaluate on held-out background or actor-box points, using source signal range. Invalid scale/support yields attrition, not imputation.

- F036 [Figure 11 relative depth examples](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/036_figure_11_relative_depth_examples.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 22)

Evidence: phase10_H_relative_temporal_protocol.md; 10H_relative_depth_cache; 10H_relative_temporal_v1 and corrected summaries.


## 11. 10H results: consistency has an important boundary

Across 10,290 pairs (49/98/196 per window at nominal 2/4/8 Hz), original run yielded 9,233 valid fits and retained 2,362,680 raw sparse correspondence rows. The primary 2 Hz original background normalized raw/aligned medians were .01015/.00816; corrected all-30 summaries show the 8 Hz primary .00764/.00604 and supplement .00871/.00692. Equal-clip medians avoid letting long/dense windows dominate. Source alignment correction later superseded the affected original linkage.

Background alignment generally improved the held-out background residual but worsened primary actor-box residual at every tested cadence. This is consistent with an affine nuisance transform learned on a background proxy not capturing independently moving actors or changing depth. It does not establish which network produced true metric depth. P10_010 had no valid fits after actor-mask exclusions, P10_004 showed correspondence attrition; those cases must remain visible.

- F065 [10H background relative-depth aligned temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/065_10h_background_relative_depth_aligned_temporal_error.png) — Equal-clip median relative-depth consistency; normalized values, not metric depth error. (PDF p. 23)
- F067 [10H actor relative-depth aligned temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/067_10h_actor_relative_depth_aligned_temporal_error.png) — Equal-clip median relative-depth consistency; normalized values, not metric depth error. (PDF p. 24)

Evidence: 10L_aligned_downstream_v1/H_summary; phase10_expanded_closeout.md; 10H cohort_equal_clip_summary.csv (original preserved).


## 12. 10I: motion estimation and correspondence design

Lucas-Kanade tracks local image patches assuming approximate brightness constancy and coherent local flow. ORB uses binary oriented features and descriptor matching; SIFT uses scale-space keypoints and gradient descriptors. Their support and geometric hypotheses differ. To isolate the estimator, use identical endpoint pairs, RANSAC acceptance gates and disjoint evaluation correspondences. LK-derived held-out points can favor LK, a known proxy bias.

$$
I_x u+I_y v+I_t\approx0,\qquad \hat{\mathbf{v}}=(G^TG)^{-1}G^T\mathbf{b}
$$

Conceptual local LK linear system for a patch; pyramid and forward-backward filtering mitigate large displacement and bad support.

$$
r_i=\|\mathbf{q}_i-T(\mathbf{p}_i)\|_2,\qquad \mathcal{I}=\{i:r_i\leq\tau\}
$$

RANSAC evaluates geometric hypotheses using thresholded residuals; consensus is not physical camera-pose truth.

I tested 10,290 original masked affine steps, 2,520 predefined matched steps, 7,560 essential-hypothesis rows at three hypothetical centered intrinsics and 1,080 matched chains. Initial OpenCV assertion came from non-contiguous NPZ slices; the versioned fix materialized identical float32 coordinates, not new thresholds. Primary matched chain acceptance 175/288, 200/288, 210/288 at 2/4/8 Hz; supplement 20/72, 33/72, 44/72. Hypothetical FOV caused extreme direction instability in tails, so no calibrated visual odometry or translation scale.

- F012 [Feature correspondence and RANSAC outliers](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/012_feature_correspondence_and_ransac_outliers.png) — Illustrative point matches; RANSAC rejects inconsistent hypotheses, not independent camera pose truth. (PDF p. 26)

Evidence: phase10_I_motion_protocol.md; phase10_I_motion_disposition.md; 10I_motion_v1_iofix.


## 13. 10J: factorized tracking architecture

Phase 4 hybrid tracker state enters Phase 10 in image coordinates: raw detector centroid, log width/height, velocity, covariance and local ID; appearance association vs classical association, D2/D4/D8 detections crossed with motion disabled M0 or motion frequency >= detector cadence. In D2/M8, four fine affine steps form one chain before the next detection update. All substeps must pass or the chain is skipped. This design separates motion cadence within a fixed detection cadence; changing D also changes confirmation latency and observation opportunities.

$$
\hat x_{k|k-1}=F(\Delta t)x_{k-1},\quad P^-_k=F P_{k-1}F^T+Q
$$

Conceptual Kalman prediction: propagated uncertainty and velocity use measured media time.

$$
K_k=P^-_k H^T(HP^-_kH^T+R)^{-1},\quad x_k=x^-_k+K_k(z_k-Hx^-_k)
$$

Measurement update against detector observation; Q/R are model/process and measurement covariance, not learned safety uncertainty.

$$
\mathrm{IoU}(B_1,B_2)=\frac{|B_1\cap B_2|}{|B_1\cup B_2|}
$$

Overlap is one association aid, not a physical identity guarantee. Same-class high-confidence detector links use IoU >= .30; matching maximizes cardinality before total IoU.

- F010 [Kalman association and uncertainty gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/010_kalman_association_and_uncertainty_gate.png) — Illustrative circular gate; the real tracker uses its configured association rules. (PDF p. 28)

Evidence: phase10_J_tracking_protocol.md; phase10_J_tracking_design_handoff.md; 10J_tracking_v1.


## 14. 10J results: more observations, not necessarily better motion

All 18 variants across 30 windows executed: 53,460 updates, 222,597 emitted observation rows, 342,794 state rows, 75,024 variant link rows (4,168 raw candidate links repeated across variants), six fixed comparison videos. Two-update confirmation, max age 2 s, unchanged detector/appearance/frozen tracker.

| Compared factor | Common-endpoint finding |
| --- | --- |
| D2→D8, fixed appearance M8 | Corrected +6.31 pp primary / +16.54 pp supplement paired median high-conf coverage |
| M2→M8, fixed D2 appearance | Zero median common high-conf endpoint coverage change both cohorts |
| Appearance vs classical D8/M8 | +0.66 / +0.85 pp paired median coverage (primary / supplement) |

More detector observations improved emitted high-confidence coverage. Finer GMC acceptance did not independently improve median fixed-D2 emission coverage. The metrics use detector candidates and local assigned IDs; same ID does not prove true identity and different IDs do not prove switches. A track state can be internally consistent and physically wrong.

- F042 [Figure 17 tracker common endpoint proxies](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/042_figure_17_tracker_common_endpoint_proxies.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 30)

Evidence: 10L_aligned_downstream_v1/J_summary; phase10_expanded_closeout.md; 10J_tracking_v1.


## 15. 10K: causal prediction and error definitions

The original forecast problem is image-space, because real 3D target coordinates and ego pose are missing. Anchors are high-confidence detector candidates at common 2 Hz endpoints; require emitted track linked to anchor and at least two observed same local-ID history centers within trailing 2 s. CP holds raw box, CV extrapolates anchored least-squares velocity in raw (x,y,log width,log height), KF extrapolates filtered position/velocity. No future image or transform is consumed by a causal predictor.

$$
\hat v=\frac{\sum_{i<t}\Delta t_i(z_i-z_t)}{\sum_{i<t}(\Delta t_i)^2},\quad\hat z(t+h)=z_t+h\hat v
$$

Anchored least squares using actual media time; z is raw image state. CP is the special case v=0; KF uses its filtered origin instead.

$$
\mathrm{ADE}=\frac{1}{J}\sum_{j=1}^J\|\hat{\mathbf{p}}_j-\mathbf{p}_j^*\|_2,\qquad\mathrm{FDE}=\|\hat{\mathbf{p}}_J-\mathbf{p}_J^*\|_2
$$

Pixel residual on linked future detector centers for Tesla; same equations with labeled metric coordinates for nuScenes displacement errors.

Future overlap chain is class-compatible high-confidence (>=.4) clean detections, IoU >=.30, Hungarian maximum cardinality then overlap; it must survive every intervening endpoint. The future chain is independent of tested tracker IDs, not independent truth. Report emission, history eligibility, future-chain survival and matched errors separately.

- F009 [ADE versus FDE](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/009_ade_versus_fde.png) — Illustrative trajectories: ADE averages pointwise distances; FDE is the final distance. (PDF p. 32)

Evidence: phase10_K_causal_forecast_protocol.md; 10K_causal_forecast_v1.


## 16. 10K results: why causal motion did not automatically win

17,050 base anchor-horizon keys, 306,900 variant rows and 179,892 jointly eligible were retained in the original run; two clips with no eligible high-confidence anchors were kept. On source-aligned primary/supplement, appearance D8/M8 2 s absolute detector-agreement medians (equal-clip aggregation) CP/CV/KF 20.49/21.68/41.32 px vs 17.19/25.54/48.06 px. Corrected joint eligible counts 2,658/4,913 and 240/585 anchors respectively for this arm.

A longer horizon requires repeated overlap survival, preferentially retaining stable visible detections. Comparing residuals among survivors without reporting attrition can reward a method that loses hard anchors. The image-space filtered origin and compensated velocity can be inconsistent with raw moving-image target. This observation motivated later exact coordinate diagnostics, not a claim of true motion cause.

- F043 [Figure 18 forecast actual frame examples](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/043_figure_18_forecast_actual_frame_examples.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 33)
- F048 [Figure 23 forecast eligibility](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/048_figure_23_forecast_eligibility.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 34)

Evidence: 10L_aligned_downstream_v1/K_summary; phase10_K_causal_forecast_disposition.md; phase10_L_robustness_disposition.md.


## 17. 10L: paired perturbation, not weather simulation

For each of 1,500 original endpoints the sequential decoder fed clean, synthetic dim and synthetic blur images through the same frozen detector. 4,500 calls, 31,065 raw boxes, 37,898 ledger rows, 18 fixed plates. Class-compatible IoU >=.5 and both confidences >=.4 determined high-confidence retention relative to clean detector output. No true recall claim, because clean detector can itself miss an actor.

| Cohort | Dim retention | Blur retention | Paired dim-minus-blur |
| --- | --- | --- | --- |
| Primary (22/24 eligible) | 94.39% | 80.01% | +13.70 pp |
| Supplement (6/6) | 87.68% | 63.34% | +25.28 pp |

Primary pooled counts: 5,321 clean-high, 5,024 dim, 4,188 blur; supplement 631, 572, 429. Blur was more damaging than this fixed dimming operation on these images; neither synthetic corruption is physical weather, night driving, or a safety benchmark. Observational condition labels remain AI-assisted coarse labels.

- F045 [Figure 20 controlled robustness](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/045_figure_20_controlled_robustness.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 35)

Evidence: 10L_robustness_v1; phase10_L_robustness_disposition.md.


## 18. 10L: exact-source alignment failure and repair

Clean re-inference failed parity on four clips. A separate pixel-SHA audit found 788/5,910 requested sampled pixels (200/1,500 common endpoints) matched earlier sequential frames rather than their nominal cache indices. P10_007/P10_023/P10_S002 were one frame earlier; P10_019 was 87 frames earlier (2.407-3.636 s). Twenty-six clips matched exactly. The backend's reported index was not proof of decoded pixel identity.

Recomputed four affected caches only with the identical frozen models and exact sequential source assertion: 788 depth/perception frames, 5,221 detections, four overlays. Reran H/I/J/K and aligned L summary routes for affected clips, merged with unchanged 26. Corrected cache-clean replay 10,111/10,111 primary plus 1,519/1,519 supplement detector rows. Audited 26 summary files and 150 clip-stage marker sets. Original evidence retained verbatim; corrected 10L_aligned_downstream_v1 summaries authoritative for exact source linkage. A defect in data provenance is not a model failure, but uncorrected downstream scientific comparisons would be invalid.

- F046 [Figure 21 decoder alignment audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/046_figure_21_decoder_alignment_audit.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 36)
- F072 [10L frame-index pixel mismatch audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/072_10l_frame_index_pixel_mismatch_audit.png) — Original archive versus canonical decoder; affected clips require aligned replay. (PDF p. 37)

Evidence: 10L_decoder_alignment_v1; 10L_corrected_depth_cache_v1; 10L_corrected_perception_cache_v1; 10L_aligned_downstream_v1.


## 19. 10M: blind independent reference was prepared, not completed

Thirty exact-source blind sequences, nine 2 Hz frames each, 270 primary box/identity frame slots and 60 mask slots. Six sequences were duplicated for independent secondary review (54 box frames, 12 masks). Existing 150+150 historical queues remained pending. The private identity key is segregated from the raw annotation package; no model-assisted labels masquerade as independent human truth.

Later motion studies produced 365 additional exact raw stills from 73 clips, five per clip; all remained unlabeled. Secondary duplicate frames are quality-control reviews, not extra independent footage. The proposed workflow needs blind annotation, independent agreement, adjudication and a separately frozen drive-level split before any trusted Tesla precision/recall or identity claim. Do not use the private key or inferred labels to choose successful examples.

- F124 [Tesla independent label readiness](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/124_tesla_independent_label_readiness.png) — Overlapping secondary reviews are not extra independent frames. No model-inferred labels treated as truth. (PDF p. 38)

Evidence: 10M_blind_benchmark_v1; phase10_M_annotation_rubric.md; closure A annotation_readiness_audit.json.


## 20. 10N: downstream propagation, matched support and synthesis

Feed the same clean/dim/blur detector outputs into fixed classical D2/M0 tracker and causal forecast, with identical clean raw anchor universe, no appearance/GMC or metric geometry. 17,074 clean anchor-horizon keys, 51,222 variants. Clean replay exactly matched corrected K on all 17,074 keys; 27,990 NPZ error rows independently recomputed (max float32 roundoff .000154 px). Final synthesis audited 1,003 original files, 1,775 expanded artifacts, 68,296 linked component forecast rows.

| 2 s arm | Primary joint / clean anchors | Supplement joint / clean anchors |
| --- | --- | --- |
| Clean | 2,538 / 4,913 | 229 / 585 |
| Dim | 2,502 / 4,913 | 224 / 585 |
| Blur | 2,326 / 4,913 | 221 / 585 |

Blur reduced candidate support more than dim even when surviving paired FDE changes looked tiny or negative. The paired survivor counts differ (blur 2,309 and 220). Therefore condition on support and report attrition jointly with residual; a small conditional error does not validate robustness. N initial synthesis blocked because a provenance SHA referred to complete.json, not alignment.csv; the versioned repair changed only pathname and independently checked marker and file.

- F073 [10N perturbation propagation to forecast eligibility](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/073_10n_perturbation_propagation_to_forecast_eligibility.png) — Equal-clip median joint eligibility, not physical safety or calibrated error. (PDF p. 40)
- F047 [Figure 22 component propagation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/047_figure_22_component_propagation.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 41)

Evidence: 10N_detector_propagation_v1; 10N_aligned_synthesis_v1_iofix; phase10_expanded_closeout.md.


## 21. Post-pilot campaign A-E: what was actually expanded

Following the technically closed G-N pilot the author authorized a separate bounded campaign, not a deployment run. One GPU lane, capped 60 s/clip nominal 8 Hz sample grid; CPU jobs independent; minimum free disk reserve. A checked archive manifests/CRC/SHA and raw candidate screening. B audited existing BDD100K training/dev/holdout and frozen checkpoints. C trained bounded supervised KF shrinkage on nested frozen nuScenes cohorts. D compared controlled historical CARLA pairs. E processed 73 previously unused but development-only front clips using identical frozen perception/tracking and relative depth.

| Campaign | Completed result |
| --- | --- |
| A | 420 hashes, 105 front recordings, 73 dev, 30 prior, 2 short review |
| B | 8,000 train / 1,000 dev / 1,000 holdout; 16k unavailable |
| C | 32/194 roster; 2,169/15,238 supervised rows; 30/189 reference-supported scenes |
| D | 35 supported pairs, 5 unsupported; historical paired effects |
| E | 73/73 clips, 34,929 samples, 0 blocked |

C initial scene denominator assertion preceded fitting: 194 roster, 192 represented, 189 reference-supported; versioned repair preserved frozen roster and reported empty scene counts. E used a versioned repair sibling and subsequent 32 complementary coverage extension. No holdout reused for training; no Tesla fine-tuning; no new simulated training masquerading as independent support.

- F018 [Chronology groups and candidate clips](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/018_chronology_groups_and_candidate_clips.png) — Provisional drive groups, not independently verified drives. (PDF p. 43)

Evidence: Phase10_Campaign_20261218_1045/{A_intake,B_audit,C_nuscenes_repair_v2,D_carla,E_tesla_repair_v2}/result.json.


## 22. Campaign B and D: frozen BDD and simulated contrast

Both recovered 8k SegFormer-B2 frozen checkpoint variants, best and best-lane, gave the same old 1,000-development-image evaluation: pixel accuracy 0.95194, mean IoU 0.69107, foreground mean IoU 0.60103, drivable IoU 0.77672, alternative IoU 0.67625, lane IoU 0.35012. This is a frozen reevaluation, not a new 16k training result or fresh holdout. The local original 8k/1k/1k data lacked additional official labeled samples.

Historical CARLA D used 35 supported paired challenge-control comparisons, five unsupported explicitly excluded. Difference-in-differences for adaptation relative to control captures a scoped simulation contrast, not a Tesla or closed-loop safety result. Weather MAE effect +1.9761 (archived units, bootstrap [1.5064,2.5813]); lead braking +.1340 [.0795,.2050]; pedestrian crossing +.0129 [-.0187,.0382]. Pair bootstrap is descriptive, not independent real-world testing.

- F107 [CARLA paired challenge effects — mae](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/107_carla_paired_challenge_effects_mae.png) — Supported simulation episode pairs; not a Tesla or real-road benchmark. (PDF p. 44)
- F110 [CARLA paired challenge effects — false_free](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/110_carla_paired_challenge_effects_false_free.png) — Supported simulation episode pairs; not a Tesla or real-road benchmark. (PDF p. 45)

Evidence: B_frozen_dev/result.json; D_carla/paired_challenge_effects.csv and supported_episode_deltas.csv.


## 23. Campaign C: larger labeled roster, not automatically better

Fit two bounded shrinkage gates using the same original nested selection procedure and actual past features on 32 and 194-scene rosters. Larger roster yields 15,238 supervised rows, not 194 fully represented labeled scenes. On the identical historical confirmation support (3,370 anchors, 56 scenes), hold 3.779 m, standard CV-KF 7.182 m, gated KF 32 4.037 m, gated KF 194 4.110 m (3 s displacement FDE). The larger fit loses to the smaller one and to stationary hold pooled. It is the right question to compare with a fixed common cohort, not a reason to repeatedly tune on historical confirmation.

$$
\hat{\mathbf{p}}(h)=\mathbf{p}_0+h\,g(\boldsymbol{\phi})\hat{\mathbf{v}}_{\rm KF},\qquad 0\leq g\leq1
$$

Conceptual bounded KF-shrinkage gate, which reduces extrapolation when current/history features indicate unreliable motion.

Reference labels supply targets during training only; test time features are causal. Historical confirmation was previously used and is not an untouched split. Sparse/stationary prevalence and anchor localization complicate pooled results. Strong learned controls are brought back in final workstream B.

- F106 [Expanded nuScenes metric forecast comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/106_expanded_nuscenes_metric_forecast_comparison.png) — Historical confirmation cohort, not an untouched test; labeled metric displacement. (PDF p. 46)

Evidence: C_nuscenes_repair_v2/comparison.csv; frozen_fits.json; phase10_project_log.md.


## 24. Post-campaign motion forecast: acceleration is not free

On 73 new-development clips the cache-only ablation verified 598,480 archived CP/CV ADE/FDE values exactly. Constant acceleration (CA) and fixed 25% blend were added to CP/CV/KF/robust median-slope; all controls restricted to same detector proxy anchor support. 21,428 two-second CA-eligible anchors per variant across 66 clips. More degrees of freedom amplify noisy image measurements and changing camera motion.

$$
\hat{\mathbf{p}}(h)=\mathbf{p}_0+h\hat{\mathbf{v}}+\frac{h^2}{2}\hat{\mathbf{a}}
$$

Constant acceleration can amplify estimation noise quadratically with horizon; the 25% blend was fixed before scoring.

| 2 s mean FDE proxy (px) | M0 (no GMC) | M8 (GMC) |
| --- | --- | --- |
| CP | 24.51 | 24.51 |
| CV | 22.15 | 22.38 |
| KF | 24.57 | 41.11 |
| Robust | 20.20 | 20.40 |
| CA | 47.68 | 48.29 |
| 25% CA blend | 23.74 | 23.70 |

CA is a negative result in this tested setting. Robust history performs best on this support, but still agrees with a noisy detector chain, not physical paths. On the distinct 21,748 matched baseline anchors, KF M0/M8 25.49/42.31 px; robust 21.58/21.86 px. Do not compare cohorts as if numerically identical.

- F113 [Figure P10 matched forecast ablation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/113_figure_p10_matched_forecast_ablation.png) — Archived forecast diagnostic; detector agreement proxy. (PDF p. 48)

Evidence: Phase10_Research_Forecast_v1/summary.csv; matched_anchor_all_methods.csv; coverage.csv.


## 25. LK versus ORB versus SIFT: method and threshold sweep

73 clips × eight predefined endpoints × three nested gaps = 1,752 selected pairs. LK/ORB at 1/2/4 half-res-px RANSAC thresholds and later SIFT (mutual L2 ratio .75) produced 10,512 and 5,256 setting rows, respectively. Exact source hashes verified and 365 blind stills prepared. Compare accepted coverage and residual on common held-out LK correspondences, require >=15 held-out points; holdout is not independent metric pose.

| Gap4 (~2 Hz), threshold2 | Accepted of 584 | Common 3-method pair median residual (px) |
| --- | --- | --- |
| LK | 345 (59.1%) | 0.946 |
| ORB | 441 (75.5%) | 1.122 |
| SIFT | 345 (59.1%) | 1.124 |

Common three-method support 298 pairs. ORB accepts more, LK has lower residual on LK-derived evaluation points; SIFT shows no clear advantage on this particular proxy. The earlier LK/ORB pair comparison uses 331 common accepted pairs (1.272 vs 1.605 px). All-six threshold common pairs are a different survival cohort; lower residual on fewer pairs may be selection bias, not better actual pose.

- F096 [Figure P10 motion parameter sweep](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/096_figure_p10_motion_parameter_sweep.png) — Archived diagnostic with original support and proxy limitations. (PDF p. 50)
- F097 [Figure P10 SIFT comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/097_figure_p10_sift_comparison.png) — Archived diagnostic with original support and proxy limitations. (PDF p. 51)

Evidence: Phase10_Research_Motion_v1; Phase10_Research_SIFT_v1; cross_threshold_common_support.csv.


## 26. How low can we go? Matched cadence down to 0.5 Hz

511 fixed endpoints across 73 clips; 1,022 new direct pairs at 1 and 0.5 Hz, higher rates reused on exact anchor keys. At threshold 2 half-res px, the common all-rate residual cohort has only 196 endpoints; more difficult pairs disappear at long gaps. Coverage is the key paired counterpart to conditional residual.

| Rate | LK accepted | ORB accepted | SIFT accepted | LK common residual px |
| --- | --- | --- | --- | --- |
| 8 Hz | 83.0% | 90.6% | 84.7% | 0.143 |
| 4 Hz | 72.2% | 85.7% | 73.0% | 0.090 |
| 2 Hz | 59.1% | 75.9% | 59.1% | 0.111 |
| 1 Hz | 50.9% | 56.9% | 49.3% | 0.129 |
| 0.5 Hz | 41.7% | 43.6% | 42.9% | 0.208 |

The longer-gap matching problem loses support from viewpoint/appearance change, occlusion and displacement. At 0.5 Hz a nominal measurement arrives every 2 seconds, close to tracker expiry; that is distinct from image motion solver success. No tested range establishes ground-truth camera motion. The lowest cadence is not the best just because it saves detector calls.

- F084 [Motion matching acceptance — 2 px RANSAC threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/084_motion_matching_acceptance_2_px_ransac_threshold.png) — 511 matched endpoints per rate; threshold in half-resolution pixels. Proxy acceptance, not ground truth. (PDF p. 53)
- F085 [All-rate common-support residual — 2 px threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/085_all_rate_common_support_residual_2_px_threshold.png) — Same surviving common support across rates; residual from held-out LK points, survivor bias. (PDF p. 54)

Evidence: Phase10_Research_LowCadence_v1/summary.csv; all_rates_common_anchors.csv.


## 27. Mixed measurement and state rates

Freeze an 8 Hz state timeline, then change observation cadence while holding prediction cadence fixed. D8/D2/D1/D0.5 measurements, M0 and cached M8 affine motion, expiry 2.0 s plus 2.25 s sensitivity at 0.5 Hz. Matched dense detector proxy and assignments exactly replayed. Cached full-rate appearance/motion-mask data are an optimistic research replay, not measured compute or a deployable sparse policy.

| Arm | Agreement % | Common-center residual px |
| --- | --- | --- |
| D8 M0 / M8 | 92.25 / 93.29 | 1.95 / 1.65 |
| D2 M0 / M8 | 75.75 / 77.38 | 3.36 / 2.87 |
| D1 M0 / M8 | 64.65 / 64.84 | 4.02 / 3.54 |
| D0.5 M0 / M8 | 29.04 / 28.19 | 4.17 / 3.97 |
| D0.5 age2.25 M0 / M8 | 51.28 / 49.03 | 4.54 / 4.29 |

Common support 26,144 for the archived comparison above. Extended expiry recovers some sparse agreement but can preserve stale tracks. A prediction step is not a measurement; model-only extrapolation does not reveal new objects. Workstream A later quantifies proxy bias against independent projected annotation references.

- F007 [Detection cadence is not prediction cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/007_detection_cadence_is_not_prediction_cadence.png) — Illustrative schedule; actual detector counts are measured separately. (PDF p. 56)
- F094 [Tracking proxy agreement — common sparse unobserved](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/094_tracking_proxy_agreement_common_sparse_unobserved.png) — Dense cached detector reference; M8 uses dense masks; not independent tracking accuracy. (PDF p. 57)

Evidence: Phase10_Research_MixedCadence_v1/summary.csv; frame_summary.csv; phase10_project_log.md.


## 28. Kalman regression: investigate the coordinate mismatch

Matched 21,748 two-second anchors, 66 clips, 51 near-duplicate clusters and three provisional chronology groups: original M0 KF mean 25.4866 px versus M8 KF 42.3139 px, mean paired delta +16.8273 px but median +0.01775. 62.70% worse, 35.24% worse by >5px; p90 delta +66.00, p99 +216.29 px; 56/66 clip means worse. Tail behavior and paired support matter more than a flattering median.

Hypothesis: M8 applies affine background warps before KF updates, but forecasting compensated velocity in the raw moving image omits future relative camera motion. This coordinate consistency problem is plausible, not independently established. Exact replay verified 298,712 stored residuals and 252,420 state/covariance checks. Tested anchor origin, past affine chain restoration, fixed association Q multipliers .25/4, R .5/2 and motion covariance variants. Future transform is noncausal oracle only, never a deployable forecast.

| Common cohort | M0 KF | M8 KF | Candidate |
| --- | --- | --- | --- |
| All 21,748 | 25.487 | 42.314 | Q4: 40.302 |
| 15,952 causal 1 s histories | 26.293 | 42.243 | Restored KF: 28.006 |

The anchored causal restoration reduced M8 mean residual by 33.7%, still 6.5% worse than M0 on exact same support. Merely tuning noise covariance did not close the gap. This demonstrates how to test a specific root-cause hypothesis instead of running arbitrary sweeps.

- F105 [Causal restoration — 1-second transform history](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/105_causal_restoration_1_second_transform_history.png) — Matched 15,952 anchors only; causal restore compared with matched M0/M8 KF. (PDF p. 58)
- F114 [Figure P10 KF baseline regression audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/114_figure_p10_kf_baseline_regression_audit.png) — Archived forecast diagnostic; detector agreement proxy. (PDF p. 59)

Evidence: Phase10_Research_Kalman_v1/summary.csv; matched_kf_predictions.csv; baseline regression audit.


## 29. Final workstream A: measurement truth and proxy optimism

A selected 58 historical nuScenes confirmation scenes across seven recording logs (2,327 keyframes), using frozen detector/appearance and projected official eligible 3D annotation boxes. These are reference-backed projected boxes, not manually tight 2D human boxes, not independent fresh test and not Tesla labels. Common unobserved odd frames: 1,152; 4,901 reference boxes and 4,143 detector proxy boxes. Same evaluation frame support across sparse arms.

$$
A_{\rm proxy}=\frac{N_{\rm tracker\leftrightarrow detector}}{N_{\rm eligible\ detector}},\qquad R_{\rm reference}=\frac{N_{\rm tracker\leftrightarrow reference}}{N_{\rm eligible\ reference}}
$$

Different denominators, different estimands. Class-compatible geometric matching against detector versus projected annotations. Neither proxy agreement nor identity consistency equals physical safety.

| Measurement arm | Detector agreement | Reference recall |
| --- | --- | --- |
| D2 age2 | 81.63% | 44.91% |
| D1 age2 | 41.95% | 26.95% |
| D0.5 age2 | 22.57% | 14.87% |
| D0.5 age2.25 | 27.42% | 18.36% |

- F116 [Detector proxy versus annotation-backed recall](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/116_detector_proxy_versus_annotation_backed_recall.png) — Common 1,152 odd frames; 4,901 projected nuScenes reference boxes; not Tesla labels. (PDF p. 60)

Evidence: Phase10_Closure_ReferenceValidation_v1/summary.csv; protocol.json; result.json.


## 30. A: shared misses, denominator traps and label plan

Dense detector annotation-backed recall is only 49.07%. D2 and dense detector both miss 2,306 of 4,901 eligible reference boxes (47.05%). D2 has 1,101 predictions matching only the proxy versus 149 matching only truth. The detector and tracker share errors; agreement is directional diagnostic rather than ground truth. Projected-reference identity diagnostic IDF1 all frames 38.73/32.04/18.42/23.41% across D2/D1/D0.5/D0.5 age2.25. These are not official nuScenes benchmark scores or Tesla identity accuracy.

$$
\mathrm{IDF1}=\frac{2\,\mathrm{IDTP}}{2\,\mathrm{IDTP}+\mathrm{IDFP}+\mathrm{IDFN}}
$$

Identity match counts require reference identities; projected-reference camera diagnostic only.

The seven-log bootstrap for D1 versus D2 proxy/reference change difference was -21.73 pp (interval [-25.54,-17.51] pp under archived contrast convention). This is descriptive historical cluster evidence, not proof of new Tesla generalization. The 270 primary/54 secondary box frames, 60/12 mask slots and 365 stills remain unannotated. A is closed as diagnostic; human validation and independent drive split are the true blockers.

- F118 [Shared misses against independent projected reference](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/118_shared_misses_against_independent_projected_reference.png) — Both dense detector and sparse tracker miss the same eligible objects. (PDF p. 61)
- F121 [Scene-level proxy optimism](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/121_scene_level_proxy_optimism.png) — Each dot is one historical scene; marker size reflects reference support. Not independent Tesla truth. (PDF p. 62)

Evidence: Phase10_Closure_ReferenceValidation_v1; human_reference_completion_protocol.md; phase10_final_research_disposition.md.


## 31. Final workstream B: metric-space causal training design

The metric nuScenes study uses a retained 194/19/58 scene training/development/historical-confirmation roster, 12/4/7 logs. Metric histories use orthonormal local transforms Qᵀ(past global surface measurement - current surface anchor); coordinate roundtrip and reference target checks verified. No Tesla camera calibration is borrowed. Train-only fitted robust shrinkage gate and motion-regime conditional convex mixture, selected minimum equally weighted group macro 3 s displacement FDE on development before opening historical confirmation.

$$
\hat v_{\rm robust,j}=\operatorname{median}_{a<b}\left(\frac{p_{b,j}-p_{a,j}}{t_b-t_a}\right)
$$

Componentwise median pairwise slope, less sensitive than least squares to some outlier histories; shrinkage and learned weighting remain causal.

$$
\hat{\mathbf{v}}=\sum_{k}w_k(\boldsymbol{\phi})\mathbf{v}_k,\quad w_k\geq0,\quad\sum_k w_k=1
$$

Regime mixture experts are hold, robust slope and KF; stationary expert holds, slow/moving experts fit on train. True regime never provided at inference.

19 reference-free features: history support/span, range/sigma, speed estimates, pairwise disagreement, direction cosine, slope spread, position-fit error, last-step speed and median dt. HGB parameters max_iter 80, 12 leaves, min leaf 30, L2 5, RNG 42, early stop false. Original float32 expression was vital: float64 reconstruction differed up to ~3e-7 and changed tree splits; v1 aborted before confirmation, v2 restored historical arithmetic without changing candidate models/training.

- F005 [Frozen model selection protocol](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/005_frozen_model_selection_protocol.png) — Conceptual study design; no tune-on-confirmation. (PDF p. 64)
- F013 [Robust motion estimation versus least squares](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/013_robust_motion_estimation_versus_least_squares.png) — Illustrative history with an outlier; schematic estimator comparison, not measured Phase 10 errors. (PDF p. 65)

Evidence: Phase10_Closure_Forecast_v2/protocol.json; v1 blocked receipt; original train split and freeze.


## 32. B: metric error versus displacement, and strong controls

Correct comparison uses same eligible anchors; absolute position error incorporates initial surface-to-reference offset, while displacement assesses motion prediction separately. 3,370 supported windows/56 confirmation scenes/seven logs out of 5,889 complete queries. Prior Phase 7 CV-HGB and LSTM are fixed stronger controls; this is historical, already-exposed confirmation.

$$
e_{\rm abs}(h)=\|\hat p(t+h)-p^*(t+h)\|_2,\quad e_{\rm disp}(h)=\|[\hat p(t+h)-\hat p(t)]-[p^*(t+h)-p^*(t)]\|_2
$$

Absolute and displacement estimates have different physical meanings; meters on nuScenes labeled data, not pixels.

| 3 s pooled displacement FDE | Mean m |
| --- | --- |
| Prior LSTM | 2.711 |
| Prior CV-HGB | 2.850 |
| Hold | 3.779 |
| New robust gate | 4.045 |
| Old gated KF | 4.110 |
| Standard KF | 7.182 |
| Raw CV LS | 9.453 |
| Robust median | 9.270 |

New gate minus old -0.066 m; paired cluster-log bootstrap (10,000 draws) [-0.204,+0.119] m. Not a robust improvement over old and loses to hold, HGB and LSTM. The five frozen Phase 7 acceptance gates all fail on development and historical confirmation: >=5% pooled disp ADE/FDE gain vs best hold/CV-HGB, abs ADE/FDE within +2% CV-HGB, moving FDE within +5% best CV-KF/CV-HGB. Negative result; no adoption.

- F126 [Metric forecasting ranking — 3-second displacement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/126_metric_forecasting_ranking_3_second_displacement.png) — 3,370 eligible anchors; historical confirmation, no untouched test. Lower is better. (PDF p. 67)
- F135 [Paired historical cluster-log bootstrap](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/135_paired_historical_cluster_log_bootstrap.png) — Seven historical logs; conditional bootstrap interval, not independent Tesla generalization. (PDF p. 68)

Evidence: Phase10_Closure_Forecast_v2/historical_confirmation_metrics.csv; paired_log_bootstrap.csv; protocol.json.


## 33. B: why motion regimes and tail support matter

Pooled aggregate can favor stationary objects. On common reference-supported 3 s anchors, 2,349 stationary examples dominate the cohort. New gate FDE stationary 1.842 m, slow 3.877 m, moving 13.488 m; standard KF 6.012/6.113/13.019 m; LSTM .920/3.345/9.746 m. Gate helps stationary relative to standard KF but loses moving and stronger learned candidates. Regime classifier had weak slow-motion recall.

Group-wise errors and tail distributions should accompany pooled metrics; macro selection gives each true motion group equal weight on development, not at inference. Paired log bootstrap samples whole recording logs, preserving within-log correlation; only seven clusters means intervals describe the retained evidence and should not be presented as generalization guarantees. A lower point estimate cannot establish a genuine gain without uncertainty and matched support.

- F129 [Motion-regime forecast error — stationary](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/129_motion_regime_forecast_error_stationary.png) — Historical confirmation; support differs across regimes; compare methods within regime. (PDF p. 69)
- F131 [Motion-regime forecast error — moving](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/131_motion_regime_forecast_error_moving.png) — Historical confirmation; support differs across regimes; compare methods within regime. (PDF p. 70)
- F133 [Metric forecasting tail errors](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/133_metric_forecasting_tail_errors.png) — Empirical distribution, correlated historical anchors; not independent confidence intervals. (PDF p. 71)

Evidence: Phase10_Closure_Forecast_v2/historical_confirmation_metrics.csv; historical_confirmation_anchor_metrics.csv; paired_log_bootstrap.csv.


## 34. B: causal coordinate-restoration diagnostic on Tesla

Freeze a single additional causal candidate after the metric result: transform past observed M8 centers into the current anchor image using only fully accepted one-second past affine chain. Estimate component median slopes with existing noise shrinkage in the anchor image; restore estimated past camera-induced velocity using inverse chain and actual PTS. Extrapolate from raw anchor; no future warp or new tuning. The earlier KF restoration partially supported coordinate mismatch but still lost to M0.

$$
\tilde{\mathbf{p}}_i=T_{i\rightarrow t}(\mathbf{p}_i),\qquad \hat{\mathbf{p}}(t+h)=\mathbf{p}_t+h(\hat{\mathbf{v}}_{\rm aligned}+\hat{\mathbf{v}}_{\rm camera,past})
$$

Conceptual decomposition: past transform chain maps history into anchor frame; restore estimated past camera-induced raw-image component. The true future motion and physical coordinates remain unknown.

Cohort funnel: 73 clips scanned; 21,748 common 2 s anchors; 15,952 valid one-second chains; 15,941 matched after excluding 11 insufficient history; 63 contributing clips. Both control and candidate use identical same-class raw detector overlap-chain proxy. Cached dense actor masks are not a measured compute method.

- F004 [Causal coordinate restoration](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/004_causal_coordinate_restoration.png) — Conceptual algorithm schematic; not motion ground truth. (PDF p. 72)
- F141 [Tesla causal forecast eligibility funnel](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/141_tesla_causal_forecast_eligibility_funnel.png) — No future transform; excluded missing transform chain and insufficient past history. (PDF p. 73)

Evidence: Phase10_Closure_Forecast_TeslaCoordinate_v2/protocol.json; coverage.csv; matched_anchor_metrics.csv.


## 35. B: final Tesla negative result, not an unresolved experiment

| 2 s mean FDE proxy (px) | Matched 15,941 anchors |
| --- | --- |
| M0 raw robust 2 s | 21.734 |
| M8 raw robust 2 s | 21.956 |
| M8 KF | 42.132 |
| M8 restored KF | 27.885 |
| M8 raw robust 1 s | 20.635 |
| Coordinate robust 1 s | 23.677 |

Coordinate robust beats both tested KF controls but loses the simpler equal-history raw robust control by 3.042 px and worsens clip means in 54/63. This is a valuable negative result. We cannot promote camera-compensated forecasting merely because it reduces the specific KF failure.

v1 completed all clips but failed only final receipt serialization on numpy int64. v2 changed output version and integer cast only; 127,528 archived numeric predictions exactly reproduced; six experimental CSV/PNG outputs byte-identical between attempts, max difference 0 px. This is an infrastructure repair, not a scientific rerun with retuned parameters. The result remains detector agreement, not true Tesla motion accuracy.

- F136 [Tesla causal coordinate forecast — final error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/136_tesla_causal_coordinate_forecast_final_error.png) — 15,941 matched anchors across 63 contributing clips; detector proxy, not metric truth. (PDF p. 74)
- F140 [Coordinate restoration versus simple robust control](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/140_coordinate_restoration_versus_simple_robust_control.png) — Positive indicates worse candidate; matched detector proxy only. (PDF p. 75)

Evidence: Phase10_Closure_Forecast_TeslaCoordinate_v1/blocked.json; v2 result.json; paired_deltas.csv; final_integrity_checks.csv.


## 36. Final workstream C: adaptive scheduling protocol

The question changed from reducing detector calls in cached replay to actual scoped computation whilst preserving predeclared proxy quality. All arms retain 8 Hz state prediction, M0 no GMC (no unavailable full-rate mask oracle), unchanged age 2 s, real media PTS. D8 every sample; D6 three of four indexed samples; D4 two of four. Adaptive A4to8 begins at 4 Hz and adds a measurement when current cheap grayscale change exceeds frozen threshold.

$$
c_k=\frac{1}{HW}\sum_{u,v}|G_k(u,v)-G_{k-1}(u,v)|,\quad\tau=\mathrm{median}_{k\in\mathcal{C}_{\rm odd}}c_k
$$

Unmasked 160×120 grayscale absolute difference; calibration group only (8 clips, 3,825 samples), odd samples; threshold 5.0877604 frozen before evaluation.

65 remaining developmental evaluation clips, 31,104 nominal samples, 147,612 dense detector reference boxes. Class-compatible maximum-cardinality IoU >=.5 against dense cached detections confidence >=.4; compare all same frames, report unmatched predictions and common-support center errors. D8 observes the reference detector; agreement is circular. Gate <=2 percentage points absolute agreement loss vs D8 plus reduced calls and actual scoped saving >0; no promotion even if met because no independent labels.

- F007 [Detection cadence is not prediction cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/007_detection_cadence_is_not_prediction_cadence.png) — Illustrative schedule; actual detector counts are measured separately. (PDF p. 56)
- F145 [Adaptive cadence dense agreement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/145_adaptive_cadence_dense_agreement.png) — 65 evaluation development clips; 31,104 frames, 147,612 dense detector references. (PDF p. 76)

Evidence: Phase10_Closure_AdaptiveCadence_v1/protocol.json; schedule_frozen.json; proxy_summary.csv.


## 37. C: measured quality/cost tradeoff

| Arm | Agreement | Loss pp | Calls saved | Latency ms | Saving |
| --- | --- | --- | --- | --- | --- |
| D8 | 92.314% | 0.000 | 0% | 128.252 | 0% |
| D6 | 89.911% | 2.404 | 25.03% | 122.272 | 4.66% |
| D4 | 86.846% | 5.468 | 49.96% | 117.006 | 8.77% |
| A4→8 | 90.041% | 2.274 | 29.10% | 120.979 | 5.67% |

The adaptive policy loses 2.274 pp at 29.10% detector-call reduction; it outperforms fixed D6 in proxy agreement by 0.13 pp despite fewer calls, but fails the frozen 2 pp limit. Fixed D4 saves most measured computation and loses most quality. No candidate passes. Keep D8 reference and reject moving the threshold after observing results.

$$
S=100\left(1-\frac{\overline{t}_{\rm candidate}}{\overline{t}_{D8}}\right),\qquad L=A_{D8}-A_{\rm candidate}
$$

Scoped measured mean compute saving in %, with agreement loss expressed in percentage points, not percent relative decrease.

- F154 [Quality versus measured savings — no candidate passes](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/154_quality_versus_measured_savings_no_candidate_passes.png) — Evaluation detector proxy versus separate scoped timing benchmark; no independent Tesla accuracy. (PDF p. 78)

Evidence: Phase10_Closure_AdaptiveCadence_v1/proxy_summary.csv; timing_summary.csv; result.json.


## 38. C: actual timing scope and bottleneck

Four deterministic evaluation clips (low/high motion from each of two groups), 2 repeats per arm, 48 timed samples after 8 warmup; 32 runs, 1,536 timed samples and 1,792 rows including warmup. RTX 2080 SUPER CUDA synchronized real timing includes decode, cheap cue, live YOLO and appearance when measured, dense SegFormer segmentation and relative depth every sample, tracker. Excludes verification hashes, evaluation/matching, forecasting, camera compensation, export, visualization, deployment and closed-loop feedback. CPU jobs may share CPU.

D8 segmentation plus depth 100.658 ms = 78.49% of 128.252 ms scoped baseline. Detector frequency alone cannot eliminate dominant dense stages. Latency measured per sampled frame, not camera capture FPS; the timing experiment does not prove hard real-time or complete system throughput. Timing block 32 snapshots exactly reconciled to independently hashed aggregate frame CSV; 1,792 rows verified.

- F153 [Measured stage-by-stage latency profile](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/153_measured_stage_by_stage_latency_profile.png) — Scoped synchronized compute; segmentation and depth remain active at every state update. (PDF p. 79)
- F155 [Measured latency distribution](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/155_measured_latency_distribution.png) — 1,536 timed samples across 32 runs; warmup excluded; correlated repeated measurements. (PDF p. 80)

Evidence: Phase10_Closure_AdaptiveCadence_v1/timing_environment.json; timing_runs.csv; timing_frames.csv; timing_summary.csv.


## 39. Engineering findings, failures and corrective actions

| Observation | Root cause or evidence | Disposition |
| --- | --- | --- |
| Pilot nonroad and night ambiguity | Raw-only screening and assisted review; no human labels | Preserve controls; no truth claim |
| Increased GMC cadence | Acceptance up; fixed-D2 endpoint coverage unchanged | Do not equate gate with pose |
| Depth alignment | Background residual improves; actor proxy worsens | No metric depth promotion |
| Incorrect cache pixels | Exact byte matches to earlier sequential frames | 788 corrected; retain original |
| Long gap motion | Coverage loss at 1/0.5 Hz, conditional support shrinks | Reject blanket low-rate claim |
| KF M8 regression | Tail-dominated paired error; past restoration partly recovers | No new forecast promoted |
| Detector proxy optimism | Shared misses 2,306/4,901 | Independent reference required |
| Adaptive cadence | Efficiency gain; quality loss > fixed gate | Retain D8 reference |

Infrastructure blockers were preserved and repaired only with evidence-preserving changes: non-contiguous OpenCV points, producer-marker path, C scene denominator bookkeeping, E versioned receipt repair, float32 historical baseline, Tesla int64 JSON. Plotting attempts were also versioned. Technical recovery does not excuse negative model results. All repeatable evidence is retained.

- F049 [Figure 24 scientific boundary](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/049_figure_24_scientific_boundary.png) — Existing original review figure; archived scope. May contain multiple related panels. (PDF p. 82)

Evidence: phase10_project_log.md; phase10_final_research_disposition.md; final_integrity_checks.csv.


## 40. What the 416 integrity checks do and do not establish

Closure independently reverified 39 baseline files plus one audit receipt; 46 new aggregate artifact hashes (11 A, 16 metric B, 9 Tesla B, 10 C); six byte-identical Tesla numerical/figure outputs between attempts; 73 C cue files, 73 replay markers, 146 underlying raw replay files, 32 timing block integrity snapshots. Timing block snapshots were not pre-existing expected hashes; exact row equality with independently hashed aggregate timing_frames.csv supplies independent consistency evidence. Sum 416 checks, not 416 independent scientific experiments.

All 277 atlas PNGs unique by SHA; 101 newly generated (14 schematics, 87 plots), 176 byte-identical preserved PNGs; 209 source files verified and 277 navigation targets. Original native 320 × 240 depth maps were retained without manufactured resolution. The figure index lists interpretation, source, dimensions and checksum; representative spot-checks do not replace a full manual editorial review. Core report references each figure using the stable atlas ID (F001-F277). The appendix supplies the remaining individually enumerated figures, including diagnostic panels and optional original clip plates.

Each reproduction must start with frozen protocol, exact input/model hashes and source version; use recorded run directories and read-only audit scripts before considering a new independently versioned experiment. Preserve failure logs and masks, tables, markers, frame PTS, NPZ, overlay videos and raw source. Videos are intentionally not embedded in this PDF.

- F006 [Validation and promotion gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/006_validation_and_promotion_gate.png) — Conceptual workflow. All closure candidates retain NO_PROMOTION. (PDF p. 8)

Evidence: Phase10_FinalClosure_20261218/aggregate_closure_receipt.json; final_integrity_checks.csv; figure_atlas_v3_atlas_verification_receipt.json.


## 41. Reproduction map and evidence locations

Private root: C:/Users/Michael/Downloads/DriveScene_Phase10_Footage (WSL /mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage). Repo /home/michael/DriveScene-phase10, origin github.com/MichaelArrant/DriveScene_V2. The original model checkpoints, raw Tesla data, calibration-free assumptions and versioned repairs are retained locally. Do not share private footage, keys or raw manifests publicly.

| Question / run | Evidence files and code (relative to recorded roots) |
| --- | --- |
| Original 10A-F | Phase10_Research_Run_v1; Phase10_Research_Supplement_v1; Phase10_10B_E_Evidence; Phase10_10F_Evidence |
| Expanded G-N | Phase10_Expanded_Evidence/10L_aligned_downstream_v1; 10N_aligned_synthesis_v1_iofix; 10M blind packet |
| Campaign | Phase10_Campaign_20261218_1045/A_intake, B_audit, B_frozen_dev, C_nuscenes_repair_v2, D_carla, E_tesla_repair_v2 |
| Motion studies | Phase10_Research_Motion_v1, SIFT_v1, LowCadence_v1, MixedCadence_v1, Kalman_v1, Forecast_v1, FullCoverage_v1 |
| Closure A | Phase10_Closure_ReferenceValidation_v1; src/v2/phase10_closure_reference_validation_v1.py |
| Closure B | Phase10_Closure_Forecast_v2; Phase10_Closure_Forecast_TeslaCoordinate_v2; src/v2/phase10_closure_forecast_v2.py and coordinate v2 source |
| Closure C | Phase10_Closure_AdaptiveCadence_v1; src/v2/phase10_adaptive_cadence.py |
| Audit / atlas | Phase10_FinalClosure_20261218/final_integrity_checks.csv; src/v2/phase10_closure_final_audit.py; figure atlas v3 manifest |

Verify evidence prior to reproduction, do not blindly re-run the original immutable folders: review each frozen protocol and environment, use a separately versioned output directory and require the old baseline receipt to match. The same-host numerical replay is not a clean-machine reproduction; no Git push or public publication is implied by this document.

Evidence: phase10_project_log.md; phase10_final_research_disposition.md; final_integrity_checks.csv.


## 42. Final disposition and next research boundary

Phase 10 is computationally closed: original A-N, the bounded five-workstream expansion, post-pilot targeted ablations and the three final closure questions have terminal evidence. NO_PROMOTION is an affirmative research conclusion, not an invitation to tune until a gate passes. The most consequential remaining uncertainty is independent reference validity on truly held-out Tesla drives. Acquire human-confirmed boxes, classes, identities and masks, adjudicate double review and freeze drive-level holdout; verify metric calibration and synchronized camera/pose reference before claiming real 3D trajectory accuracy.

Forecasting needs better measurement localization, coordinate consistency, causal ego motion and strong learned/kinematic controls. Efficiency work should isolate the true bottleneck (segmentation/depth) and compare new candidate methods on independent criteria rather than sacrificing unmeasured recall to detector cadence. These are next-phase or future project research tasks, not unfinished arbitrary Phase 10 sweeps. Phase 11 can consolidate controlled failures and Phase 12 package reproducibility.

Study takeaway: explain each failure from inputs and coordinate frames through estimator support to evaluation denominators. A tracker agreeing with a detector is not a truthful world model. High frequency is not accuracy, motion compensation is not metric odometry, shared missing evidence is not a success, and hypothetical calibration is not verified physical geometry. Stop here to study and defend the work.

- F003 [Independent reference vs detector proxy](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/003_independent_reference_vs_detector_proxy.png) — Conceptual comparison. Independent Tesla labels remain unavailable. (PDF p. 85)
- F154 [Quality versus measured savings — no candidate passes](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/154_quality_versus_measured_savings_no_candidate_passes.png) — Evaluation detector proxy versus separate scoped timing benchmark; no independent Tesla accuracy. (PDF p. 78)

Evidence: phase10_final_research_disposition.md; phase9_to_12_closeout_checklist.md; user requirements.


## Individual evidence figure appendix

All images are individually preserved. See [figure index](pdf_figure_index.csv) for page, source, limitations and checksums.

- F001 [Phase 10 roadmap — original to final closure](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/001_phase_10_roadmap_original_to_final_closure.png) — PDF p. 10, Conceptual roadmap; no claim of independent Tesla validation.
- F002 [Perception to forecasting pipeline](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/002_perception_to_forecasting_pipeline.png) — PDF p. 5, Conceptual signal-flow diagram; not a measured accuracy result.
- F003 [Independent reference vs detector proxy](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/003_independent_reference_vs_detector_proxy.png) — PDF p. 85, Conceptual comparison. Independent Tesla labels remain unavailable.
- F004 [Causal coordinate restoration](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/004_causal_coordinate_restoration.png) — PDF p. 72, Conceptual algorithm schematic; not motion ground truth.
- F005 [Frozen model selection protocol](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/005_frozen_model_selection_protocol.png) — PDF p. 64, Conceptual study design; no tune-on-confirmation.
- F006 [Validation and promotion gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/006_validation_and_promotion_gate.png) — PDF p. 8, Conceptual workflow. All closure candidates retain NO_PROMOTION.
- F007 [Detection cadence is not prediction cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/007_detection_cadence_is_not_prediction_cadence.png) — PDF p. 56, Illustrative schedule; actual detector counts are measured separately.
- F008 [Bounding-box intersection over union](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/008_bounding_box_intersection_over_union.png) — PDF p. 87, Illustrative rectangles; true references and detector proxies are distinct.
- F009 [ADE versus FDE](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/009_ade_versus_fde.png) — PDF p. 32, Illustrative trajectories: ADE averages pointwise distances; FDE is the final distance.
- F010 [Kalman association and uncertainty gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/010_kalman_association_and_uncertainty_gate.png) — PDF p. 28, Illustrative circular gate; the real tracker uses its configured association rules.
- F011 [Projection ambiguity and calibration](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/011_projection_ambiguity_and_calibration.png) — PDF p. 87, Illustrative geometry, not Tesla calibration or stereo reconstruction.
- F012 [Feature correspondence and RANSAC outliers](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/012_feature_correspondence_and_ransac_outliers.png) — PDF p. 26, Illustrative point matches; RANSAC rejects inconsistent hypotheses, not independent camera pose truth.
- F013 [Robust motion estimation versus least squares](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/013_robust_motion_estimation_versus_least_squares.png) — PDF p. 65, Illustrative history with an outlier; schematic estimator comparison, not measured Phase 10 errors.
- F014 [Lucas–Kanade, ORB and SIFT comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/014_lucas_kanade_orb_and_sift_comparison.png) — PDF p. 88, Conceptual algorithm overview; held-out LK support can favor LK.
- F015 [World space versus image space prediction](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/01_Concepts_and_Roadmap/015_world_space_versus_image_space_prediction.png) — PDF p. 88, Existing explanatory geometry diagram; schematic, not a metric Tesla calibration.
- F016 [Archive inventory by camera](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/016_archive_inventory_by_camera.png) — PDF p. 12, All-camera archive inventory; not all cameras run through every model.
- F017 [Archived bytes by camera](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/017_archived_bytes_by_camera.png) — PDF p. 89, Bytes from archived manifest; data quantity is not independent sample count.
- F018 [Chronology groups and candidate clips](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/018_chronology_groups_and_candidate_clips.png) — PDF p. 43, Provisional drive groups, not independently verified drives.
- F019 [Pilot clips by illumination](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/019_pilot_clips_by_illumination.png) — PDF p. 90, Coarse AI-reviewed conditions, not independently annotated categories.
- F020 [Pilot sample frames by context](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/020_pilot_sample_frames_by_context.png) — PDF p. 14, Pilot windows only; repeated and correlated frames.
- F021 [Pilot detector counts](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/021_pilot_detector_counts.png) — PDF p. 91, Per-clip pilot proxy; model output, not independently verified truth.
- F022 [Pilot GMC accepted fraction](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/022_pilot_gmc_accepted_fraction.png) — PDF p. 91, Per-clip pilot proxy; model output, not independently verified truth.
- F023 [Pilot predicted lane occupancy](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/023_pilot_predicted_lane_occupancy.png) — PDF p. 92, Per-clip pilot proxy; model output, not independently verified truth.
- F024 [Pilot lane warp agreement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/024_pilot_lane_warp_agreement.png) — PDF p. 92, Per-clip pilot proxy; model output, not independently verified truth.
- F025 [Pilot motion step versus complete-chain acceptance](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/02_Intake_and_Original_Pilot/025_pilot_motion_step_versus_complete_chain_acceptance.png) — PDF p. 93, Matched pilot intervals; eligibility/acceptance is not motion accuracy.
- F026 [Figure 01 intake and sample](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/026_figure_01_intake_and_sample.png) — PDF p. 94, Existing original review figure; archived scope. May contain multiple related panels.
- F027 [Figure 02 condition coverage](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/027_figure_02_condition_coverage.png) — PDF p. 13, Existing original review figure; archived scope. May contain multiple related panels.
- F028 [Figure 03 scene gallery](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/028_figure_03_scene_gallery.png) — PDF p. 95, Existing original review figure; archived scope. May contain multiple related panels.
- F029 [Figure 04 original gmc by clip](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/029_figure_04_original_gmc_by_clip.png) — PDF p. 96, Existing original review figure; archived scope. May contain multiple related panels.
- F030 [Figure 05 roadway gmc cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/030_figure_05_roadway_gmc_cadence.png) — PDF p. 18, Existing original review figure; archived scope. May contain multiple related panels.
- F031 [Figure 06 gmc high consensus accepted](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/031_figure_06_gmc_high_consensus_accepted.png) — PDF p. 97, Existing original review figure; archived scope. May contain multiple related panels.
- F032 [Figure 07 gmc low consensus rejected](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/032_figure_07_gmc_low_consensus_rejected.png) — PDF p. 98, Existing original review figure; archived scope. May contain multiple related panels.
- F033 [Figure 08 gmc all cadences rejected](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/033_figure_08_gmc_all_cadences_rejected.png) — PDF p. 99, Existing original review figure; archived scope. May contain multiple related panels.
- F034 [Figure 09 gmc shorter cadence chain recovery](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/034_figure_09_gmc_shorter_cadence_chain_recovery.png) — PDF p. 100, Existing original review figure; archived scope. May contain multiple related panels.
- F035 [Figure 10 calibration sensitivity](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/035_figure_10_calibration_sensitivity.png) — PDF p. 20, Existing original review figure; archived scope. May contain multiple related panels.
- F036 [Figure 11 relative depth examples](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/036_figure_11_relative_depth_examples.png) — PDF p. 22, Existing original review figure; archived scope. May contain multiple related panels.
- F037 [Figure 12 corrected depth correspondences](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/037_figure_12_corrected_depth_correspondences.png) — PDF p. 101, Existing original review figure; archived scope. May contain multiple related panels.
- F038 [Figure 13 relative depth cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/038_figure_13_relative_depth_cadence.png) — PDF p. 102, Existing original review figure; archived scope. May contain multiple related panels.
- F039 [Figure 14 motion correspondence examples](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/039_figure_14_motion_correspondence_examples.png) — PDF p. 103, Existing original review figure; archived scope. May contain multiple related panels.
- F040 [Figure 15 matched motion gates](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/040_figure_15_matched_motion_gates.png) — PDF p. 104, Existing original review figure; archived scope. May contain multiple related panels.
- F041 [Figure 16 local track history](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/041_figure_16_local_track_history.png) — PDF p. 105, Existing original review figure; archived scope. May contain multiple related panels.
- F042 [Figure 17 tracker common endpoint proxies](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/042_figure_17_tracker_common_endpoint_proxies.png) — PDF p. 30, Existing original review figure; archived scope. May contain multiple related panels.
- F043 [Figure 18 forecast actual frame examples](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/043_figure_18_forecast_actual_frame_examples.png) — PDF p. 33, Existing original review figure; archived scope. May contain multiple related panels.
- F044 [Figure 19 causal forecast agreement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/044_figure_19_causal_forecast_agreement.png) — PDF p. 106, Existing original review figure; archived scope. May contain multiple related panels.
- F045 [Figure 20 controlled robustness](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/045_figure_20_controlled_robustness.png) — PDF p. 35, Existing original review figure; archived scope. May contain multiple related panels.
- F046 [Figure 21 decoder alignment audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/046_figure_21_decoder_alignment_audit.png) — PDF p. 36, Existing original review figure; archived scope. May contain multiple related panels.
- F047 [Figure 22 component propagation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/047_figure_22_component_propagation.png) — PDF p. 41, Existing original review figure; archived scope. May contain multiple related panels.
- F048 [Figure 23 forecast eligibility](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/048_figure_23_forecast_eligibility.png) — PDF p. 34, Existing original review figure; archived scope. May contain multiple related panels.
- F049 [Figure 24 scientific boundary](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03_Original_Core_Figures/049_figure_24_scientific_boundary.png) — PDF p. 82, Existing original review figure; archived scope. May contain multiple related panels.
- F050 [Demo 01 lanes P10 006](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/050_demo_01_lanes_p10_006.png) — PDF p. 15, Original local footage demonstration; model outputs are not ground truth.
- F051 [Demo 02 lanes P10 014](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/051_demo_02_lanes_p10_014.png) — PDF p. 107, Original local footage demonstration; model outputs are not ground truth.
- F052 [Demo 03 lanes P10 018](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/052_demo_03_lanes_p10_018.png) — PDF p. 107, Original local footage demonstration; model outputs are not ground truth.
- F053 [Demo 04 lanes P10 S005](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/053_demo_04_lanes_p10_s005.png) — PDF p. 108, Original local footage demonstration; model outputs are not ground truth.
- F054 [Demo 05 depth P10 007](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/054_demo_05_depth_p10_007.png) — PDF p. 16, Original local footage demonstration; model outputs are not ground truth.
- F055 [Demo 06 depth P10 015](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/055_demo_06_depth_p10_015.png) — PDF p. 108, Original local footage demonstration; model outputs are not ground truth.
- F056 [Demo 07 depth P10 018](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/056_demo_07_depth_p10_018.png) — PDF p. 109, Original local footage demonstration; model outputs are not ground truth.
- F057 [Demo 08 depth P10 S005](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/057_demo_08_depth_p10_s005.png) — PDF p. 109, Original local footage demonstration; model outputs are not ground truth.
- F058 [Demo 09 forecast P10 007](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/058_demo_09_forecast_p10_007.png) — PDF p. 110, Original local footage demonstration; model outputs are not ground truth.
- F059 [Demo 10 forecast P10 014](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/059_demo_10_forecast_p10_014.png) — PDF p. 110, Original local footage demonstration; model outputs are not ground truth.
- F060 [Demo 11 forecast P10 018](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/060_demo_11_forecast_p10_018.png) — PDF p. 111, Original local footage demonstration; model outputs are not ground truth.
- F061 [Demo 12 forecast P10 S005](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/04_Individual_Original_Demos/061_demo_12_forecast_p10_s005.png) — PDF p. 111, Original local footage demonstration; model outputs are not ground truth.
- F062 [10G camera timebase deviation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/062_10g_camera_timebase_deviation.png) — PDF p. 112, Retained container-time audit; frame index alone can misrepresent actual elapsed time.
- F063 [10G ground-plane sensitivity to hypothetical geometry](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/063_10g_ground_plane_sensitivity_to_hypothetical_geometry.png) — PDF p. 113, Hypothetical camera model only; no verified Tesla metric calibration.
- F064 [10H background relative-depth raw temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/064_10h_background_relative_depth_raw_temporal_error.png) — PDF p. 113, Equal-clip median relative-depth consistency; normalized values, not metric depth error.
- F065 [10H background relative-depth aligned temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/065_10h_background_relative_depth_aligned_temporal_error.png) — PDF p. 23, Equal-clip median relative-depth consistency; normalized values, not metric depth error.
- F066 [10H actor relative-depth raw temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/066_10h_actor_relative_depth_raw_temporal_error.png) — PDF p. 114, Equal-clip median relative-depth consistency; normalized values, not metric depth error.
- F067 [10H actor relative-depth aligned temporal error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/067_10h_actor_relative_depth_aligned_temporal_error.png) — PDF p. 24, Equal-clip median relative-depth consistency; normalized values, not metric depth error.
- F068 [10I essential motion sensitivity to hypothetical FOV](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/068_10i_essential_motion_sensitivity_to_hypothetical_fov.png) — PDF p. 114, Original pilot cohort; fraction passing essential gate assumes hypothetical field of view.
- F069 [10J common endpoint track consistency](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/069_10j_common_endpoint_track_consistency.png) — PDF p. 115, Equal-clip median; matched detector association proxy, not ground truth identities.
- F070 [10J common endpoint coverage](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/070_10j_common_endpoint_coverage.png) — PDF p. 115, Common endpoint detector proxy; report coverage with consistency.
- F071 [10K causal forecasting eligibility](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/071_10k_causal_forecasting_eligibility.png) — PDF p. 116, Joint eligibility requires causal history and surviving future detector chain.
- F072 [10L frame-index pixel mismatch audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/072_10l_frame_index_pixel_mismatch_audit.png) — PDF p. 37, Original archive versus canonical decoder; affected clips require aligned replay.
- F073 [10N perturbation propagation to forecast eligibility](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/073_10n_perturbation_propagation_to_forecast_eligibility.png) — PDF p. 40, Equal-clip median joint eligibility, not physical safety or calibrated error.
- F074 [hypothetical ground sensitivity](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/074_hypothetical_ground_sensitivity.png) — PDF p. 116, Original experiment-specific visual, not a new measurement.
- F075 [relative temporal cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/075_relative_temporal_cadence.png) — PDF p. 117, Original experiment-specific visual, not a new measurement.
- F076 [matched motion gates](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/076_matched_motion_gates.png) — PDF p. 117, Original experiment-specific visual, not a new measurement.
- F077 [common endpoint proxies](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/077_common_endpoint_proxies.png) — PDF p. 118, Original experiment-specific visual, not a new measurement.
- F078 [forecast agreement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/078_forecast_agreement.png) — PDF p. 118, Original experiment-specific visual, not a new measurement.
- F079 [detector retention](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/079_detector_retention.png) — PDF p. 119, Original experiment-specific visual, not a new measurement.
- F080 [matched component propagation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/080_matched_component_propagation.png) — PDF p. 120, Original experiment-specific visual, not a new measurement.
- F081 [detector to forecast propagation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/03B_Expanded_10G_to_10N/081_detector_to_forecast_propagation.png) — PDF p. 120, Original experiment-specific visual, not a new measurement.
- F082 [Motion matching acceptance — 1 px RANSAC threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/082_motion_matching_acceptance_1_px_ransac_threshold.png) — PDF p. 121, 511 matched endpoints per rate; threshold in half-resolution pixels. Proxy acceptance, not ground truth.
- F083 [All-rate common-support residual — 1 px threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/083_all_rate_common_support_residual_1_px_threshold.png) — PDF p. 121, Same surviving common support across rates; residual from held-out LK points, survivor bias.
- F084 [Motion matching acceptance — 2 px RANSAC threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/084_motion_matching_acceptance_2_px_ransac_threshold.png) — PDF p. 53, 511 matched endpoints per rate; threshold in half-resolution pixels. Proxy acceptance, not ground truth.
- F085 [All-rate common-support residual — 2 px threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/085_all_rate_common_support_residual_2_px_threshold.png) — PDF p. 54, Same surviving common support across rates; residual from held-out LK points, survivor bias.
- F086 [Motion matching acceptance — 4 px RANSAC threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/086_motion_matching_acceptance_4_px_ransac_threshold.png) — PDF p. 122, 511 matched endpoints per rate; threshold in half-resolution pixels. Proxy acceptance, not ground truth.
- F087 [All-rate common-support residual — 4 px threshold](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/087_all_rate_common_support_residual_4_px_threshold.png) — PDF p. 122, Same surviving common support across rates; residual from held-out LK points, survivor bias.
- F088 [Low-rate usable holdout coverage](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/088_low_rate_usable_holdout_coverage.png) — PDF p. 123, Coverage requires accepted transform and held-out point support.
- F089 [Low-rate common surviving support](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/089_low_rate_common_surviving_support.png) — PDF p. 123, Counts of common matched endpoints; do not interpret lower residual without coverage.
- F090 [Tracking proxy agreement — all 8hz frames](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/090_tracking_proxy_agreement_all_8hz_frames.png) — PDF p. 124, Dense cached detector reference; M8 uses dense masks; not independent tracking accuracy.
- F091 [Matched center residual — all 8hz frames](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/091_matched_center_residual_all_8hz_frames.png) — PDF p. 124, Identical surviving references across compared arms; not physical position error.
- F092 [Tracking proxy agreement — all arms measured](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/092_tracking_proxy_agreement_all_arms_measured.png) — PDF p. 125, Dense cached detector reference; M8 uses dense masks; not independent tracking accuracy.
- F093 [Matched center residual — all arms measured](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/093_matched_center_residual_all_arms_measured.png) — PDF p. 125, Identical surviving references across compared arms; not physical position error.
- F094 [Tracking proxy agreement — common sparse unobserved](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/094_tracking_proxy_agreement_common_sparse_unobserved.png) — PDF p. 57, Dense cached detector reference; M8 uses dense masks; not independent tracking accuracy.
- F095 [Matched center residual — common sparse unobserved](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/095_matched_center_residual_common_sparse_unobserved.png) — PDF p. 126, Identical surviving references across compared arms; not physical position error.
- F096 [Figure P10 motion parameter sweep](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/096_figure_p10_motion_parameter_sweep.png) — PDF p. 50, Archived diagnostic with original support and proxy limitations.
- F097 [Figure P10 SIFT comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/097_figure_p10_sift_comparison.png) — PDF p. 51, Archived diagnostic with original support and proxy limitations.
- F098 [cadence acceptance residual](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/098_cadence_acceptance_residual.png) — PDF p. 126, Archived diagnostic with original support and proxy limitations.
- F099 [mixed cadence](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/05_Post_Pilot_Motion_and_Cadence/099_mixed_cadence.png) — PDF p. 127, Archived diagnostic with original support and proxy limitations.
- F100 [Forecast FDE by horizon — D8_M0](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/100_forecast_fde_by_horizon_d8_m0.png) — PDF p. 128, Common baseline anchors; future detector chain is a proxy, not physical trajectory truth.
- F101 [Forecast ADE by horizon — D8_M0](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/101_forecast_ade_by_horizon_d8_m0.png) — PDF p. 128, Common baseline anchors; average pixel displacement proxy.
- F102 [Forecast FDE by horizon — D8_M8](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/102_forecast_fde_by_horizon_d8_m8.png) — PDF p. 129, Common baseline anchors; future detector chain is a proxy, not physical trajectory truth.
- F103 [Forecast ADE by horizon — D8_M8](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/103_forecast_ade_by_horizon_d8_m8.png) — PDF p. 129, Common baseline anchors; average pixel displacement proxy.
- F104 [Kalman sensitivity — identical 2-second anchors](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/104_kalman_sensitivity_identical_2_second_anchors.png) — PDF p. 130, Only configurations on the same 21,748 anchors; no claim of true motion accuracy.
- F105 [Causal restoration — 1-second transform history](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/105_causal_restoration_1_second_transform_history.png) — PDF p. 58, Matched 15,952 anchors only; causal restore compared with matched M0/M8 KF.
- F106 [Expanded nuScenes metric forecast comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/106_expanded_nuscenes_metric_forecast_comparison.png) — PDF p. 46, Historical confirmation cohort, not an untouched test; labeled metric displacement.
- F107 [CARLA paired challenge effects — mae](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/107_carla_paired_challenge_effects_mae.png) — PDF p. 44, Supported simulation episode pairs; not a Tesla or real-road benchmark.
- F108 [CARLA paired challenge effects — free](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/108_carla_paired_challenge_effects_free.png) — PDF p. 130, Supported simulation episode pairs; not a Tesla or real-road benchmark.
- F109 [CARLA paired challenge effects — occupied](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/109_carla_paired_challenge_effects_occupied.png) — PDF p. 131, Supported simulation episode pairs; not a Tesla or real-road benchmark.
- F110 [CARLA paired challenge effects — false_free](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/110_carla_paired_challenge_effects_false_free.png) — PDF p. 45, Supported simulation episode pairs; not a Tesla or real-road benchmark.
- F111 [Expanded Tesla forecast horizon — D8_M0](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/111_expanded_tesla_forecast_horizon_d8_m0.png) — PDF p. 131, Development footage; detector chain endpoint agreement, not ground truth.
- F112 [Expanded Tesla forecast horizon — D8_M8](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/112_expanded_tesla_forecast_horizon_d8_m8.png) — PDF p. 132, Development footage; detector chain endpoint agreement, not ground truth.
- F113 [Figure P10 matched forecast ablation](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/113_figure_p10_matched_forecast_ablation.png) — PDF p. 48, Archived forecast diagnostic; detector agreement proxy.
- F114 [Figure P10 KF baseline regression audit](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/114_figure_p10_kf_baseline_regression_audit.png) — PDF p. 59, Archived forecast diagnostic; detector agreement proxy.
- F115 [Figure P10 KF final diagnostic](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/06_Post_Pilot_Forecasting_and_Campaign/115_figure_p10_kf_final_diagnostic.png) — PDF p. 132, Archived forecast diagnostic; detector agreement proxy.
- F116 [Detector proxy versus annotation-backed recall](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/116_detector_proxy_versus_annotation_backed_recall.png) — PDF p. 60, Common 1,152 odd frames; 4,901 projected nuScenes reference boxes; not Tesla labels.
- F117 [Detector proxy versus annotation precision](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/117_detector_proxy_versus_annotation_precision.png) — PDF p. 133, Historical common support; projected official 3D annotations, not manual 2D Tesla labels.
- F118 [Shared misses against independent projected reference](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/118_shared_misses_against_independent_projected_reference.png) — PDF p. 61, Both dense detector and sparse tracker miss the same eligible objects.
- F119 [Ground truth hit categories](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/119_ground_truth_hit_categories.png) — PDF p. 134, Counts on common unobserved odd frames. Prediction categories omit ignored predictions.
- F120 [Prediction agreement categories](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/120_prediction_agreement_categories.png) — PDF p. 135, Counts on common unobserved odd frames. Prediction categories omit ignored predictions.
- F121 [Scene-level proxy optimism](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/121_scene_level_proxy_optimism.png) — PDF p. 62, Each dot is one historical scene; marker size reflects reference support. Not independent Tesla truth.
- F122 [Projected-reference identity consistency](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/122_projected_reference_identity_consistency.png) — PDF p. 136, Projected camera-reference diagnostic on all frames, not official nuScenes tracking metric.
- F123 [Identity switches and fragments](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/123_identity_switches_and_fragments.png) — PDF p. 137, Historical projected-reference matching; not true Tesla identity evaluation.
- F124 [Tesla independent label readiness](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/124_tesla_independent_label_readiness.png) — PDF p. 38, Overlapping secondary reviews are not extra independent frames. No model-inferred labels treated as truth.
- F125 [Reference diagnostic archived comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/07_Closure_A_Measurement_Truth/125_reference_diagnostic_archived_comparison.png) — PDF p. 138, Original final reference comparison; historical projected annotations only.
- F126 [Metric forecasting ranking — 3-second displacement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/126_metric_forecasting_ranking_3_second_displacement.png) — PDF p. 67, 3,370 eligible anchors; historical confirmation, no untouched test. Lower is better.
- F127 [Metric forecasting — 3-second average error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/127_metric_forecasting_3_second_average_error.png) — PDF p. 139, Same historical confirmation anchors; lower is better.
- F128 [Displacement versus absolute position error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/128_displacement_versus_absolute_position_error.png) — PDF p. 139, Absolute position error additionally reflects anchor localization; distinct estimands.
- F129 [Motion-regime forecast error — stationary](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/129_motion_regime_forecast_error_stationary.png) — PDF p. 69, Historical confirmation; support differs across regimes; compare methods within regime.
- F130 [Motion-regime forecast error — slow](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/130_motion_regime_forecast_error_slow.png) — PDF p. 140, Historical confirmation; support differs across regimes; compare methods within regime.
- F131 [Motion-regime forecast error — moving](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/131_motion_regime_forecast_error_moving.png) — PDF p. 70, Historical confirmation; support differs across regimes; compare methods within regime.
- F132 [Metric displacement FDE versus horizon](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/132_metric_displacement_fde_versus_horizon.png) — PDF p. 140, Historical confirmation, identical eligible support per horizon as archived.
- F133 [Metric forecasting tail errors](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/133_metric_forecasting_tail_errors.png) — PDF p. 71, Empirical distribution, correlated historical anchors; not independent confidence intervals.
- F134 [Paired robust gate versus old gate](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/134_paired_robust_gate_versus_old_gate.png) — PDF p. 141, Same anchors; negative is improvement. Correlated samples.
- F135 [Paired historical cluster-log bootstrap](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/135_paired_historical_cluster_log_bootstrap.png) — PDF p. 68, Seven historical logs; conditional bootstrap interval, not independent Tesla generalization.
- F136 [Tesla causal coordinate forecast — final error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/136_tesla_causal_coordinate_forecast_final_error.png) — PDF p. 74, 15,941 matched anchors across 63 contributing clips; detector proxy, not metric truth.
- F137 [Tesla coordinate forecast — equal clip weight](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/137_tesla_coordinate_forecast_equal_clip_weight.png) — PDF p. 141, Same anchors; each contributing clip weighted equally, not each anchor.
- F138 [Tesla coordinate forecast — tail error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/138_tesla_coordinate_forecast_tail_error.png) — PDF p. 142, Same 15,941 anchors; future detector endpoints, not independent labels.
- F139 [Tesla coordinate forecast error distribution](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/139_tesla_coordinate_forecast_error_distribution.png) — PDF p. 143, Matched development detector anchors; descriptive, not independent trajectory accuracy.
- F140 [Coordinate restoration versus simple robust control](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/140_coordinate_restoration_versus_simple_robust_control.png) — PDF p. 75, Positive indicates worse candidate; matched detector proxy only.
- F141 [Tesla causal forecast eligibility funnel](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/141_tesla_causal_forecast_eligibility_funnel.png) — PDF p. 73, No future transform; excluded missing transform chain and insufficient past history.
- F142 [forecast reference comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/142_forecast_reference_comparison.png) — PDF p. 143, Original closure figure; archived interpretation and support.
- F143 [coordinate robust comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/08_Closure_B_Motion_Forecast/143_coordinate_robust_comparison.png) — PDF p. 144, Original closure figure; archived interpretation and support.
- F144 [Adaptive cadence detector measurement reduction](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/144_adaptive_cadence_detector_measurement_reduction.png) — PDF p. 145, 65 evaluation development clips; 31,104 frames, 147,612 dense detector references.
- F145 [Adaptive cadence dense agreement](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/145_adaptive_cadence_dense_agreement.png) — PDF p. 76, 65 evaluation development clips; 31,104 frames, 147,612 dense detector references.
- F146 [Adaptive cadence quality loss versus D8](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/146_adaptive_cadence_quality_loss_versus_d8.png) — PDF p. 146, 65 evaluation development clips; 31,104 frames, 147,612 dense detector references.
- F147 [Adaptive cadence matched center error](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/147_adaptive_cadence_matched_center_error.png) — PDF p. 147, 65 evaluation development clips; 31,104 frames, 147,612 dense detector references.
- F148 [Adaptive cadence unmatched predictions](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/148_adaptive_cadence_unmatched_predictions.png) — PDF p. 148, 65 evaluation development clips; 31,104 frames, 147,612 dense detector references.
- F149 [Measured mean perception latency](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/149_measured_mean_perception_latency.png) — PDF p. 149, RTX 2080 SUPER; 4 clips x 2 repeats, 48 measured samples/arm/run. Scoped compute, not deployment pipeline.
- F150 [Measured tail latency](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/150_measured_tail_latency.png) — PDF p. 150, RTX 2080 SUPER; 4 clips x 2 repeats, 48 measured samples/arm/run. Scoped compute, not deployment pipeline.
- F151 [Measured scoped compute savings](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/151_measured_scoped_compute_savings.png) — PDF p. 151, RTX 2080 SUPER; 4 clips x 2 repeats, 48 measured samples/arm/run. Scoped compute, not deployment pipeline.
- F152 [Measured scoped sample throughput](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/152_measured_scoped_sample_throughput.png) — PDF p. 152, RTX 2080 SUPER; 4 clips x 2 repeats, 48 measured samples/arm/run. Scoped compute, not deployment pipeline.
- F153 [Measured stage-by-stage latency profile](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/153_measured_stage_by_stage_latency_profile.png) — PDF p. 79, Scoped synchronized compute; segmentation and depth remain active at every state update.
- F154 [Quality versus measured savings — no candidate passes](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/154_quality_versus_measured_savings_no_candidate_passes.png) — PDF p. 78, Evaluation detector proxy versus separate scoped timing benchmark; no independent Tesla accuracy.
- F155 [Measured latency distribution](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/155_measured_latency_distribution.png) — PDF p. 80, 1,536 timed samples across 32 runs; warmup excluded; correlated repeated measurements.
- F156 [Clip-level agreement-loss distribution](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/156_clip_level_agreement_loss_distribution.png) — PDF p. 153, All 73 clips; includes calibration clips. The frozen gate uses only the 65 evaluation clips.
- F157 [Archived adaptive cadence comparison](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/09_Closure_C_Computational_Cost/157_archived_adaptive_cadence_comparison.png) — PDF p. 153, Original measured scoped timing versus proxy agreement.
- F158 [P10_001 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/158_p10_001_perception_tracks_representative_frame.png) — PDF p. 154, Deterministic middle archived review frame; private footage, model output not ground truth.
- F159 [P10_001 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/159_p10_001_segmentation_mask_representative_frame.png) — PDF p. 154, Deterministic middle archived review frame; private footage, model output not ground truth.
- F160 [P10_002 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/160_p10_002_perception_tracks_representative_frame.png) — PDF p. 155, Deterministic middle archived review frame; private footage, model output not ground truth.
- F161 [P10_002 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/161_p10_002_segmentation_mask_representative_frame.png) — PDF p. 155, Deterministic middle archived review frame; private footage, model output not ground truth.
- F162 [P10_003 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/162_p10_003_perception_tracks_representative_frame.png) — PDF p. 156, Deterministic middle archived review frame; private footage, model output not ground truth.
- F163 [P10_003 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/163_p10_003_segmentation_mask_representative_frame.png) — PDF p. 156, Deterministic middle archived review frame; private footage, model output not ground truth.
- F164 [P10_004 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/164_p10_004_perception_tracks_representative_frame.png) — PDF p. 157, Deterministic middle archived review frame; private footage, model output not ground truth.
- F165 [P10_004 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/165_p10_004_segmentation_mask_representative_frame.png) — PDF p. 157, Deterministic middle archived review frame; private footage, model output not ground truth.
- F166 [P10_005 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/166_p10_005_perception_tracks_representative_frame.png) — PDF p. 158, Deterministic middle archived review frame; private footage, model output not ground truth.
- F167 [P10_005 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/167_p10_005_segmentation_mask_representative_frame.png) — PDF p. 158, Deterministic middle archived review frame; private footage, model output not ground truth.
- F168 [P10_006 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/168_p10_006_perception_tracks_representative_frame.png) — PDF p. 159, Deterministic middle archived review frame; private footage, model output not ground truth.
- F169 [P10_006 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/169_p10_006_segmentation_mask_representative_frame.png) — PDF p. 159, Deterministic middle archived review frame; private footage, model output not ground truth.
- F170 [P10_007 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/170_p10_007_perception_tracks_representative_frame.png) — PDF p. 160, Deterministic middle archived review frame; private footage, model output not ground truth.
- F171 [P10_007 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/171_p10_007_segmentation_mask_representative_frame.png) — PDF p. 160, Deterministic middle archived review frame; private footage, model output not ground truth.
- F172 [P10_008 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/172_p10_008_perception_tracks_representative_frame.png) — PDF p. 161, Deterministic middle archived review frame; private footage, model output not ground truth.
- F173 [P10_008 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/173_p10_008_segmentation_mask_representative_frame.png) — PDF p. 161, Deterministic middle archived review frame; private footage, model output not ground truth.
- F174 [P10_009 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/174_p10_009_perception_tracks_representative_frame.png) — PDF p. 162, Deterministic middle archived review frame; private footage, model output not ground truth.
- F175 [P10_009 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/175_p10_009_segmentation_mask_representative_frame.png) — PDF p. 162, Deterministic middle archived review frame; private footage, model output not ground truth.
- F176 [P10_010 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/176_p10_010_perception_tracks_representative_frame.png) — PDF p. 163, Deterministic middle archived review frame; private footage, model output not ground truth.
- F177 [P10_010 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/177_p10_010_segmentation_mask_representative_frame.png) — PDF p. 163, Deterministic middle archived review frame; private footage, model output not ground truth.
- F178 [P10_011 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/178_p10_011_perception_tracks_representative_frame.png) — PDF p. 164, Deterministic middle archived review frame; private footage, model output not ground truth.
- F179 [P10_011 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/179_p10_011_segmentation_mask_representative_frame.png) — PDF p. 164, Deterministic middle archived review frame; private footage, model output not ground truth.
- F180 [P10_012 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/180_p10_012_perception_tracks_representative_frame.png) — PDF p. 165, Deterministic middle archived review frame; private footage, model output not ground truth.
- F181 [P10_012 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/181_p10_012_segmentation_mask_representative_frame.png) — PDF p. 165, Deterministic middle archived review frame; private footage, model output not ground truth.
- F182 [P10_013 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/182_p10_013_perception_tracks_representative_frame.png) — PDF p. 166, Deterministic middle archived review frame; private footage, model output not ground truth.
- F183 [P10_013 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/183_p10_013_segmentation_mask_representative_frame.png) — PDF p. 166, Deterministic middle archived review frame; private footage, model output not ground truth.
- F184 [P10_014 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/184_p10_014_perception_tracks_representative_frame.png) — PDF p. 167, Deterministic middle archived review frame; private footage, model output not ground truth.
- F185 [P10_014 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/185_p10_014_segmentation_mask_representative_frame.png) — PDF p. 167, Deterministic middle archived review frame; private footage, model output not ground truth.
- F186 [P10_015 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/186_p10_015_perception_tracks_representative_frame.png) — PDF p. 168, Deterministic middle archived review frame; private footage, model output not ground truth.
- F187 [P10_015 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/187_p10_015_segmentation_mask_representative_frame.png) — PDF p. 168, Deterministic middle archived review frame; private footage, model output not ground truth.
- F188 [P10_016 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/188_p10_016_perception_tracks_representative_frame.png) — PDF p. 169, Deterministic middle archived review frame; private footage, model output not ground truth.
- F189 [P10_016 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/189_p10_016_segmentation_mask_representative_frame.png) — PDF p. 169, Deterministic middle archived review frame; private footage, model output not ground truth.
- F190 [P10_017 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/190_p10_017_perception_tracks_representative_frame.png) — PDF p. 170, Deterministic middle archived review frame; private footage, model output not ground truth.
- F191 [P10_017 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/191_p10_017_segmentation_mask_representative_frame.png) — PDF p. 170, Deterministic middle archived review frame; private footage, model output not ground truth.
- F192 [P10_018 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/192_p10_018_perception_tracks_representative_frame.png) — PDF p. 171, Deterministic middle archived review frame; private footage, model output not ground truth.
- F193 [P10_018 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/193_p10_018_segmentation_mask_representative_frame.png) — PDF p. 171, Deterministic middle archived review frame; private footage, model output not ground truth.
- F194 [P10_019 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/194_p10_019_perception_tracks_representative_frame.png) — PDF p. 172, Deterministic middle archived review frame; private footage, model output not ground truth.
- F195 [P10_019 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/195_p10_019_segmentation_mask_representative_frame.png) — PDF p. 172, Deterministic middle archived review frame; private footage, model output not ground truth.
- F196 [P10_020 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/196_p10_020_perception_tracks_representative_frame.png) — PDF p. 173, Deterministic middle archived review frame; private footage, model output not ground truth.
- F197 [P10_020 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/197_p10_020_segmentation_mask_representative_frame.png) — PDF p. 173, Deterministic middle archived review frame; private footage, model output not ground truth.
- F198 [P10_021 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/198_p10_021_perception_tracks_representative_frame.png) — PDF p. 174, Deterministic middle archived review frame; private footage, model output not ground truth.
- F199 [P10_021 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/199_p10_021_segmentation_mask_representative_frame.png) — PDF p. 174, Deterministic middle archived review frame; private footage, model output not ground truth.
- F200 [P10_022 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/200_p10_022_perception_tracks_representative_frame.png) — PDF p. 175, Deterministic middle archived review frame; private footage, model output not ground truth.
- F201 [P10_022 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/201_p10_022_segmentation_mask_representative_frame.png) — PDF p. 175, Deterministic middle archived review frame; private footage, model output not ground truth.
- F202 [P10_023 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/202_p10_023_perception_tracks_representative_frame.png) — PDF p. 176, Deterministic middle archived review frame; private footage, model output not ground truth.
- F203 [P10_023 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/203_p10_023_segmentation_mask_representative_frame.png) — PDF p. 176, Deterministic middle archived review frame; private footage, model output not ground truth.
- F204 [P10_024 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/204_p10_024_perception_tracks_representative_frame.png) — PDF p. 177, Deterministic middle archived review frame; private footage, model output not ground truth.
- F205 [P10_024 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/205_p10_024_segmentation_mask_representative_frame.png) — PDF p. 177, Deterministic middle archived review frame; private footage, model output not ground truth.
- F206 [P10_S001 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/206_p10_s001_perception_tracks_representative_frame.png) — PDF p. 178, Deterministic middle archived review frame; private footage, model output not ground truth.
- F207 [P10_S001 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/207_p10_s001_segmentation_mask_representative_frame.png) — PDF p. 178, Deterministic middle archived review frame; private footage, model output not ground truth.
- F208 [P10_S002 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/208_p10_s002_perception_tracks_representative_frame.png) — PDF p. 179, Deterministic middle archived review frame; private footage, model output not ground truth.
- F209 [P10_S002 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/209_p10_s002_segmentation_mask_representative_frame.png) — PDF p. 179, Deterministic middle archived review frame; private footage, model output not ground truth.
- F210 [P10_S003 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/210_p10_s003_perception_tracks_representative_frame.png) — PDF p. 180, Deterministic middle archived review frame; private footage, model output not ground truth.
- F211 [P10_S003 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/211_p10_s003_segmentation_mask_representative_frame.png) — PDF p. 180, Deterministic middle archived review frame; private footage, model output not ground truth.
- F212 [P10_S004 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/212_p10_s004_perception_tracks_representative_frame.png) — PDF p. 181, Deterministic middle archived review frame; private footage, model output not ground truth.
- F213 [P10_S004 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/213_p10_s004_segmentation_mask_representative_frame.png) — PDF p. 181, Deterministic middle archived review frame; private footage, model output not ground truth.
- F214 [P10_S005 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/214_p10_s005_perception_tracks_representative_frame.png) — PDF p. 182, Deterministic middle archived review frame; private footage, model output not ground truth.
- F215 [P10_S005 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/215_p10_s005_segmentation_mask_representative_frame.png) — PDF p. 182, Deterministic middle archived review frame; private footage, model output not ground truth.
- F216 [P10_S006 Perception + tracks representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/216_p10_s006_perception_tracks_representative_frame.png) — PDF p. 183, Deterministic middle archived review frame; private footage, model output not ground truth.
- F217 [P10_S006 Segmentation mask representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/10_Individual_Annotated_Frame_Examples/217_p10_s006_segmentation_mask_representative_frame.png) — PDF p. 183, Deterministic middle archived review frame; private footage, model output not ground truth.
- F218 [P10_001 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/218_p10_001_relative_depth_representative_frame.png) — PDF p. 184, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F219 [P10_002 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/219_p10_002_relative_depth_representative_frame.png) — PDF p. 184, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F220 [P10_003 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/220_p10_003_relative_depth_representative_frame.png) — PDF p. 185, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F221 [P10_004 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/221_p10_004_relative_depth_representative_frame.png) — PDF p. 185, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F222 [P10_005 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/222_p10_005_relative_depth_representative_frame.png) — PDF p. 186, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F223 [P10_006 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/223_p10_006_relative_depth_representative_frame.png) — PDF p. 186, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F224 [P10_007 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/224_p10_007_relative_depth_representative_frame.png) — PDF p. 187, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F225 [P10_008 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/225_p10_008_relative_depth_representative_frame.png) — PDF p. 187, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F226 [P10_009 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/226_p10_009_relative_depth_representative_frame.png) — PDF p. 188, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F227 [P10_010 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/227_p10_010_relative_depth_representative_frame.png) — PDF p. 188, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F228 [P10_011 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/228_p10_011_relative_depth_representative_frame.png) — PDF p. 189, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F229 [P10_012 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/229_p10_012_relative_depth_representative_frame.png) — PDF p. 189, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F230 [P10_013 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/230_p10_013_relative_depth_representative_frame.png) — PDF p. 190, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F231 [P10_014 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/231_p10_014_relative_depth_representative_frame.png) — PDF p. 190, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F232 [P10_015 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/232_p10_015_relative_depth_representative_frame.png) — PDF p. 191, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F233 [P10_016 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/233_p10_016_relative_depth_representative_frame.png) — PDF p. 191, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F234 [P10_017 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/234_p10_017_relative_depth_representative_frame.png) — PDF p. 192, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F235 [P10_018 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/235_p10_018_relative_depth_representative_frame.png) — PDF p. 192, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F236 [P10_019 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/236_p10_019_relative_depth_representative_frame.png) — PDF p. 193, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F237 [P10_020 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/237_p10_020_relative_depth_representative_frame.png) — PDF p. 193, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F238 [P10_021 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/238_p10_021_relative_depth_representative_frame.png) — PDF p. 194, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F239 [P10_022 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/239_p10_022_relative_depth_representative_frame.png) — PDF p. 194, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F240 [P10_023 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/240_p10_023_relative_depth_representative_frame.png) — PDF p. 195, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F241 [P10_024 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/241_p10_024_relative_depth_representative_frame.png) — PDF p. 195, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F242 [P10_S001 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/242_p10_s001_relative_depth_representative_frame.png) — PDF p. 196, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F243 [P10_S002 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/243_p10_s002_relative_depth_representative_frame.png) — PDF p. 196, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F244 [P10_S003 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/244_p10_s003_relative_depth_representative_frame.png) — PDF p. 197, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F245 [P10_S004 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/245_p10_s004_relative_depth_representative_frame.png) — PDF p. 197, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F246 [P10_S005 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/246_p10_s005_relative_depth_representative_frame.png) — PDF p. 198, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F247 [P10_S006 relative depth representative frame](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/11_Individual_Relative_Depth_Examples/247_p10_s006_relative_depth_representative_frame.png) — PDF p. 198, Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.
- F248 [Figure 25 clip P10 001](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/248_figure_25_clip_p10_001.png) — PDF p. 199, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F249 [Figure 26 clip P10 002](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/249_figure_26_clip_p10_002.png) — PDF p. 200, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F250 [Figure 27 clip P10 003](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/250_figure_27_clip_p10_003.png) — PDF p. 201, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F251 [Figure 28 clip P10 004](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/251_figure_28_clip_p10_004.png) — PDF p. 202, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F252 [Figure 29 clip P10 005](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/252_figure_29_clip_p10_005.png) — PDF p. 203, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F253 [Figure 30 clip P10 006](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/253_figure_30_clip_p10_006.png) — PDF p. 204, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F254 [Figure 31 clip P10 007](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/254_figure_31_clip_p10_007.png) — PDF p. 205, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F255 [Figure 32 clip P10 008](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/255_figure_32_clip_p10_008.png) — PDF p. 206, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F256 [Figure 33 clip P10 009](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/256_figure_33_clip_p10_009.png) — PDF p. 207, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F257 [Figure 34 clip P10 010](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/257_figure_34_clip_p10_010.png) — PDF p. 208, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F258 [Figure 35 clip P10 011](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/258_figure_35_clip_p10_011.png) — PDF p. 209, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F259 [Figure 36 clip P10 012](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/259_figure_36_clip_p10_012.png) — PDF p. 210, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F260 [Figure 37 clip P10 013](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/260_figure_37_clip_p10_013.png) — PDF p. 211, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F261 [Figure 38 clip P10 014](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/261_figure_38_clip_p10_014.png) — PDF p. 212, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F262 [Figure 39 clip P10 015](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/262_figure_39_clip_p10_015.png) — PDF p. 213, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F263 [Figure 40 clip P10 016](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/263_figure_40_clip_p10_016.png) — PDF p. 214, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F264 [Figure 41 clip P10 017](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/264_figure_41_clip_p10_017.png) — PDF p. 215, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F265 [Figure 42 clip P10 018](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/265_figure_42_clip_p10_018.png) — PDF p. 216, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F266 [Figure 43 clip P10 019](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/266_figure_43_clip_p10_019.png) — PDF p. 217, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F267 [Figure 44 clip P10 020](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/267_figure_44_clip_p10_020.png) — PDF p. 218, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F268 [Figure 45 clip P10 021](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/268_figure_45_clip_p10_021.png) — PDF p. 219, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F269 [Figure 46 clip P10 022](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/269_figure_46_clip_p10_022.png) — PDF p. 220, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F270 [Figure 47 clip P10 023](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/270_figure_47_clip_p10_023.png) — PDF p. 221, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F271 [Figure 48 clip P10 024](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/271_figure_48_clip_p10_024.png) — PDF p. 222, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F272 [Figure 49 clip P10 S001](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/272_figure_49_clip_p10_s001.png) — PDF p. 223, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F273 [Figure 50 clip P10 S002](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/273_figure_50_clip_p10_s002.png) — PDF p. 224, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F274 [Figure 51 clip P10 S003](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/274_figure_51_clip_p10_s003.png) — PDF p. 225, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F275 [Figure 52 clip P10 S004](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/275_figure_52_clip_p10_s004.png) — PDF p. 226, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F276 [Figure 53 clip P10 S005](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/276_figure_53_clip_p10_s005.png) — PDF p. 227, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
- F277 [Figure 54 clip P10 S006](../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/12_Optional_Original_Clip_Review_Plates/277_figure_54_clip_p10_s006.png) — PDF p. 228, Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.
