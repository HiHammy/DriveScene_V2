# Phase 10 study guide — Real-world Tesla transfer: measurement truth, forecasting and cadence

**Target study time: 30 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective and phase map (3 min)

Explain why access to abundant real-world video does not automatically provide ground truth, why world/image-space forecasting needs distinct targets, and how to evaluate computational scheduling with a frozen quality gate. Phase 10 was a real-world transfer investigation, not a full Tesla autonomy system.

Original pilot A–F covered intake, perception, temporal analysis and GMC auditing, extensions G–N addressed calibration feasibility, relative depth, motion, tracking, forecasting, robustness, human-reference protocol and downstream propagation. The final three workstreams A/B/C are **different labels**: A measurement truth, B forecasting, C computational efficiency. Do not conflate historical letters and final closure letters.

Tesla footage supplies real images from the user's vehicle; it does not supply verified calibration, synchronized independent metric actor trajectories, or exhaustive manually annotated boxes/masks. Historical nuScenes and BDD/CARLA controlled cohorts supplied limited complementary references. 420 archived camera files and 49,474 front sampled frames reported on the cover are intake/sample counts, not millions of independent labels. Chronological footage and repeated frames are correlated.

## Workstream A: Are our measurements telling the truth? (7 min)

A sparse detector schedule can be compared against a dense execution of the same detector. That supplies agreement and useful engineering regression tests. It does not supply independent truth: if both executions miss the same pedestrian, the proxy may classify the schedule as consistent without detecting the real actor.

For eligible projected-reference boxes $N_{proj}$ and dense detector boxes $N_{dense}$,

$$R_{ref}=\frac{TP_{proj}}{N_{proj}},\qquad A_{proxy}=\frac{TP_{dense}}{N_{dense}}.$$

The denominators are different reference populations and should not be combined or described as a bias estimate against physical Tesla truth. A match also depends on IoU/class/time eligibility. For projected reference, 3D annotations from time-synchronized nuScenes can be projected into cameras; visible extent, occlusion, projection and label definitions restrict the reference. Independent Tesla human annotation queues remained pending. Thus reference diagnostic and real Tesla proxy must keep separate labels.

**Actual matched diagnostic:** 58 historical nuScenes scenes, seven logs, 2,327 keyframes; common odd frames =1,152. D2 (2 Hz scheduled measurements) matched 2,201 of 4,901 eligible projected boxes =44.91%; 3,382 of 4,143 dense detector proxy boxes =81.63%. Gap =36.72 percentage points. Dense detector reference recall =49.07%; jointly missed by D2 and dense =2,306/4,901 (~47.05%). Even leave-one-log-out comparisons left the gap large. This supports proxy optimism on the historical reference contract; it does not tell us the exact Tesla recall.

**Illustrative counterexample:** 100 real actors, detector executes densely and sees 60. A sparse schedule recovers those exact 60, so agreement=100% against its proxy but recall=60% against the hypothetical complete reference. A second detector or more frequent execution is not automatically independent truth; reference labels and protocol matter.

Measurement truth workflow: define target eligibility, sample frame/scene independently, match candidate to frozen labels, log TP/FP/FN and joint misses, separate zero eligible rows, and compare cluster-level uncertainty. Expand samples only if target uncertainty is actually addressed. More correlated detector outputs cannot manufacture independent ground truth.

## Workstream B: Causal motion and coordinates (8 min)

Phase 7 predicts metric world positions with an anchor and motion history. On Tesla camera footage, image-space points/track centroids are measured in **pixels**, not meters. Camera egomotion, perspective, depth, object shape and detection box jitter affect pixel displacement. To restore coordinates, an estimated transform maps consecutive frame points to a common image reference. Correspondence methods include:
- Lucas–Kanade optical flow: track local brightness patterns under small-motion and smoothness assumptions.
- ORB/SIFT-style features: match salient keypoints; descriptors and matching/error filters determine support.
- RANSAC robust fitting: sample geometric model candidates, choose a consensus of inlier matches; reject poor support rather than fabricating a transform.

A 2D affine/homography warp may describe image motion of an approximately planar surface or rotating camera, not exact vehicle 3D pose. Parallax produces depth-dependent motion. Causal chaining combines earlier transformations; each link adds error, and missing/poor transforms reduce eligible history. Never align using a future observation during live forecasting.

Forecast equation (Phase 7 CV):

$$\hat{\mathbf p}_k=\hat{\mathbf p}_0+\tau_k\hat{\mathbf v}_0.$$

Raw history can contain both target motion and camera motion, while restored coordinates may remove some apparent motion at the expense of transform error. At the future target time, evaluation must use the same coordinate convention. Metric-space error is in meters; pixel-space FDE is in pixels. Neither can be converted simply by one global multiplier without known depth/calibration.

**Metric diagnostic:** 3,370 eligible anchors / seven historical logs, 3s matched displacement FDE: hold 3.779 m, standard KF 7.182, old gated KF 4.110, new robust gate 4.045, CV-HGB 2.850, LSTM 2.711. New gate beats old by 0.066 m, but paired interval spans zero and it loses stronger controls. No promotion. This is historical reference-supported diagnostic, not a Tesla trajectory metric.

**Tesla diagnostic:** 73 clips scanned, 21,748 common 2s candidate anchors, 15,941 matched after causal support/valid history filtering (63 contributing clips). Same 1s history: raw robust FDE 20.635 px, coordinate-restored robust 23.677 px. Difference +3.042 px, candidate worse in 54/63 clip means; leave-one-clip-out results preserve the conclusion. It beat some weaker KF controls but not the strong raw robust baseline. Independent future physical actor labels and verified ego pose are lacking, so this is detector-target agreement.

**Worked thought experiment:** a stationary pole moves 8 pixels due to ego camera motion; a real actor also moves 4 pixels relative to the pole. Raw apparent shift=12 pixels. Suppose a camera warp estimates 10 instead of 8 pixels. Restored estimate=2 pixels, error −2 from the intended relative motion. If the estimated warp is noisier than the original observation history's usefulness for forecasting the detector target, correction can hurt. This example is illustrative, not the measured Phase 10 transform.

Temporal tests lowered rates and evaluated accepted motion chains. High single-step acceptance can hide low full-chain acceptance; a missing transform makes a composed history invalid. A lower cadence can increase frame-to-frame movement and decrease feature agreement. Do not interpret a surviving subset as overall improvement.

## Workstream C: Computational efficiency (7 min)

Distinguish sampling, model inference, state update and export playback. At nominal 8 Hz, samples arrive every 125 ms; 4 Hz is 250 ms. A lower detector invocation rate need not lower the state update/forecast rate if states are propagated in between. Cached detections can be reused but their age must be explicit. Skipping inference is not skipping all work: decoding/preprocessing, segmentation, relative depth, state propagation, matching and export may remain.

If reference agreement for baseline and candidate on common support is $q_B,q_C$ in percentage units,

$$\Delta_{loss}=q_B-q_C,\qquad s_t=\frac{t_B-t_C}{t_B}\cdot100\%.$$

Percentage points are differences between percentages; relative speed saving is a percentage of baseline latency. For 128 ms → 121 ms, saving=5.47%, not 7%. An end-to-end loop at 128 ms cannot be assumed steady 8 Hz simply by nominal input timestamps; timing scope and throughput/concurrency must be considered.

**Actual frozen C results:** 73 clips, calibration 8 clips (3,825 nominal samples), frozen motion cue threshold 5.08776; evaluation 65 remaining clips, 31,104 samples and 147,612 dense-reference boxes.

| Arm | Agreement | Loss vs D8 | Scoped detector/pipeline mean latency |
|---|---:|---:|---:|
| D8 | 92.3143% | — | 128.252 ms |
| D6 | 89.9107% | 2.4036 pp | 122.272 ms |
| D4 | 86.8459% | 5.4684 pp | 117.006 ms |
| Adaptive 4→8 | 90.0408% | 2.2735 pp | 120.979 ms |

Adaptive reduced measurement calls ~29.10%; scoped mean timing saved ~5.67%, but failed the frozen pooled agreement loss $\le2$ pp criterion. A real paired timing test used 4 deterministic clips, 2 repeats per arm and 48 timed samples/run (warmup excluded); the timing sample is not the same as the quality cohort. CUDA synchronization and warmup matter. Segmentation + relative depth averaged 100.658 ms (78.49% of D8 scope), so detector scheduling alone cannot substantially eliminate the dominant work. Motion compensation, forecasting, matching/audit, export and deployment context were excluded from this timing; no full-pipeline FPS claim.

**Engineering rule:** prioritize a hypothesis targeting the biggest remaining uncertainty: independent labels/pose and a true matched reference, fair causal baseline comparison, or a measured bottleneck. Do not perform arbitrary threshold sweeps on consumed development footage until a metric improves.

## Retrieval practice (5 min)

1. Compute the proxy/reference gap from 81.63% and 44.91%; can it be labeled Tesla true recall bias?
2. How can a sparse schedule agree perfectly with a dense detector while both miss the same actor?
3. Why does pixel motion not automatically yield physical velocity?
4. Why compare a coordinate-restored robust method to the *same history and raw robust control* rather than a weaker KF?
5. For adaptive D4→8, calculate loss and timing saving from the table. Does it pass?
6. If 29.1% fewer detector calls save 5.67% scoped latency, what does that suggest about bottlenecks?
7. If a 2 Hz detector is used but the state is updated at 8 Hz, are missing measurements at 6 Hz newly observed targets?
8. Name two data needs before claiming true Tesla metric prediction accuracy.

### Answer key

1. 36.72 pp; no, denominators differ and reference is historical projected nuScenes, not Tesla labels.
2. Shared detector errors; proxy is not independent physical truth.
3. Perspective, depth, camera ego pose, projection and actual timestamps affect the pixel coordinate.
4. Matched support and method control isolate the coordinate restoration contribution; beating weaker methods doesn't establish added value.
5. $92.3143-90.0408=2.2735$ pp; $(128.252-120.979)/128.252=5.67\%$. Fails $\le2$ pp gate.
6. Much of the scoped computation remains outside detector invocation; measured segmentation/depth dominant.
7. No; propagated/cached states are hypotheses or held measurements, not new evidence.
8. Independent label/trajectory reference with synchronized calibration/ego pose; drive-level held-out split and eligible reference protocol.

### Evidence navigation

- [Report pp. 9–18](Technical_Report.pdf#page=9): original pilot, cohorts, motion/GMC and phase evolution.
- [Report pp. 19–41](Technical_Report.pdf#page=19): expanded transfer G–N, calibration and downstream issues.
- [Report pp. 48–58](Technical_Report.pdf#page=48): forecast and post-pilot experiments.
- [Report pp. 59–62](Technical_Report.pdf#page=59): measurement truth and projected-reference recall.
- [Report pp. 72–75](Technical_Report.pdf#page=72): coordinate restoration diagnostics.
- [Report pp. 76–80](Technical_Report.pdf#page=76): cadence, timing and computational scope.
- [Report pp. 83–86](Technical_Report.pdf#page=83): reproducibility and final disposition.
- [Phase 11 pp. 29–38](../phase-11/Technical_Report.pdf#page=29): measurement, forecast and cadence sensitivity.
- [Phase 10 final research disposition](../../V2/phase10_final_research_disposition.md) and [AB09–AB10 register](../phase-11/evidence/selected_controlled_ablation_register.csv).

**Evidence note:** GitHub now includes the complete original PDF with its original visuals. The full individual figure archive and raw recordings remain on the workstation.
