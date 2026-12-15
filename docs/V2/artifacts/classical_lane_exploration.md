# DriveScene classical lane investigation — 2026-12-14

## Scope and research question
Can classical lane extraction reproduce a clean highway demonstration, and does it outperform our learned lane segmentation on diverse driving data? All new work is isolated under Downloads/ClassicalLane_Test_20261214. Existing DriveScene v2 source, checkpoints, Git history and original holdout remain untouched; reused existing WSL .venv-phase2, no installations. This is an exploratory development study, not an automotive safety validation. Do not deploy for vehicle control.

## 1. Qualitative reproduction and robustness
Inputs: public Udacity CarND-Advanced-Lane-Lines project_video.mp4, challenge_video.mp4 and harder_challenge_video.mp4. The first appears similar to the Instagram reference; exact video identity not established. Default fixed ROI .43,.63,.57,.63,.91,.95,.09,.95 (TL,TR,BR,BL); Sobel/HLS, histogram, nine windows, quadratic fits, heuristic geometry gates. No calibrated metric outputs. Original script at ../classical_lane_baseline.py, current SHA256 cfb9444185b2ace20fd7205c266c4a49d39e423cd5e26626375f14ed4ef3d1b4.

| Input | Accepted / frames | Acceptance |
|---|---:|---:|
| Clean highway | 1251/1260 | 99.3% |
| Difficult highway | 100/484 | 20.7% |
| Mountain road | 563/1199 | 47.0% |

Acceptance is NOT accuracy. Clean clip first 120 frames accepted; 12 sampled full-clip overlays visually plausible. Difficult/mountain clips include false fits and failures due to shadows, seams, faded markings, guardrails and curves. BDD initial nine stills 1/9 accepted, revised ROI 2/9 with visually unreliable fits. No independent labels on Udacity clips.

## 2. Parameter and temporal experiments
Paint filter did not improve aggregate acceptance on 48 sampled frames per video. Five geometry configurations x 72 frames x 3 clips = 1080 fits. Narrow ROI improved difficult highway full clip to 243/484 (50.2%) but degraded clean and mountain clips. See highway/geometry_sweep/acceptance.csv.
Temporal method uses candidate continuity gate, local prior-guided search, EMA, 0.2s maximum held state explicitly amber. Full runs:
| Clip | Original fresh fits | Temporal fresh fits | Held | Rejected |
|---|---:|---:|---:|---:|
| Clean | 1251 | 1218 | 39 | 3 |
| Difficult | 100 | 122 | 61 | 301 |
| Mountain | 563 | 603 | 229 | 367 |
Fewer overlay transitions (16->6,19->8,108->46 respectively), not proof of geometric accuracy. Temporal can preserve wrong curves (mountain frame 980/1089). See highway/temporal/notes.txt and state CSVs.

## 3. Actual semantic lane IoU
Full original V2 development split 1000 images, historical target rasterizer src/build_road_masks.py, native 6px all lane/* classes, nearest resize to 512x288. Original split verified 8000 train/1000 dev/1000 holdout; holdout not evaluated. Pixel micro IoU = TP/(TP+FP+FN). Full-image score penalizes an ego-only method for missing other lanes and categories; this is explicitly NOT an ego-lane-region metric.

| Method | IoU | Precision | Recall |
|---|---:|---:|---:|
| Sobel/HLS full | .008943 | .009793 | .093350 |
| Sobel/HLS ROI | .013634 | .034234 | .022155 |
| Paint full | .023699 | .026841 | .168351 |
| Paint ROI | .018910 | .050362 | .029390 |
| Fitted ego boundaries | .004370 | .086340 | .004582 |
| Empty baseline | 0 | undefined | 0 |
Historical Phase 1 log verifies SegFormer-B2 best-lane epoch12 .3524 IoU on all 1000 dev, input 288x512; historical 8k DeepLabV3 .212. Checkpoint not found in three inspected WSL DriveScene folders; no fresh model inference. Historical V1 metrics .160 U-Net/.138 DeepLabV3 on different evaluation subset. Do not treat as identical-split V1 comparison. See bdd_dev_metrics/summary.csv, per_image.csv and qualitative sheets.

## 4. Stronger classical detector: line segment + perspective convergence
14 configurations; fixed seed 20261214 random partition of dev into 200 tuning and 800 later comparison. Select max tuning micro IoU; winner lsd_convergence (.085674 on 200). On 800: IoU .094347, precision .169207, recall .175769. Paint reference .023272; Sobel reference .008943. Winner improves paint IoU by ~4.05x. Entire dev split was previously explored: not independent final test. Highway .126970 (191), city .084249 (502), residential .078590 (95), rainy .072107 (63), snowy .046253 (65). Tuning plus later pooled exploratory score .09258; do not present as independent evaluation. See classical_pixel_sweep/ CSVs, protocol and montage.

## 5. Annotation semantics and false acceptance diagnostic
Use existing src/v2/bdd_lane_geometry.py C/L-preserving dense curves, same historical 6px lane width and 512x288 evaluation. 1000/1000 parsed without error; 501 images have C curves. Legacy/corrected target IoU .765583. Paint full IoU .023699 -> .024196; fitted ego lines .004370 -> .004305. Label semantics materially affect masks but do not explain poor classical scores.
Default fitter accepted 131/1000 images. An optimistic proximity check requires each fitted boundary to have >=70% of predicted pixels within 4 evaluation pixels of ANY corrected lane annotation. Only 9/131 accepted pairs met this criterion (9/1000 all). Does not verify ego-lane identity, penalizes extrapolation, and annotations may be incomplete; cannot call all remaining pairs false positives without manual labels. Accepted/supported counts: highway 33/4 of 251; city 81/5 of 610; rainy 9/0 of 72; snowy 11/0 of 82. See bdd_geometry_audit/ accepted_alignment.csv, groups.csv, mask_sensitivity.csv.

## 6. Oracle evidence ablation
Input perfect corrected annotation masks directly to existing fitter (label-conditioned diagnostic, not deployable prediction or an accuracy benchmark). Same support criterion.
| Evidence and ROI | Geometric accepted | Optimistically supported |
|---|---:|---:|
| Default Sobel/HLS | 131 | 9 |
| Classical line segments + convergence, default ROI | 50 | 4 |
| Oracle all lane categories, default ROI | 66 | 32 |
| Oracle white/yellow categories, default ROI | 45 | 27 |
| Oracle white/yellow, broader ROI | 56 | 18 |
All denominators 1000. Perfect label input does not automatically make fixed homography and histogram/window selection robust. Annotation masks have different width/density than filter outputs; test support-density sensitivity separately. No exact ego ground truth. See oracle_geometry/summary.csv and per_image.csv.

## Recommendation
Keep classical method as educational and lightweight fixed-camera baseline, not replacement for SegFormer. Retain historical SegFormer semantic baseline; restore checkpoint before direct hybrid comparison. Design lane-instance association / row-based or image-space geometry robust to camera variation; use calibrated camera info where available. Evaluate actual ego boundary identity, localization, rejection and uncertainty using independently annotated ego pairs. Separate observed from held temporal predictions. Freeze parameters before untouched holdout evaluation. No more tuning purely for visually convincing polygons or acceptance counts.

## 7. Oracle support-density control (completed)
All 1,000 dev images; corrected all-lane oracle masks. Baseline thin mask 66 accepted / 32 supported. 9x9 dilation 85/31; lowering minpix from nominal 30 to 10 gives 69/34; both gives 87/31; both plus broader ROI gives 109/23. Thickness/support-density changes increase acceptance but do not substantially improve annotation proximity. Strong evidence that merely replacing Sobel with learned masks cannot solve this particular geometry pipeline; still not a proof about every possible geometric reconstruction, nor an actual SegFormer hybrid test. See oracle_geometry/support_ablation/summary.csv, per_image.csv. All jobs finished; original dev and holdout protocol unchanged.

## 8. Correctly associated lane-instance fitting control
Source instance_geometry.py; corrected C/L painted-lane annotation instances, unique row crossings at 32 normalized rows .48–.95. Eligible: >=8 crossings; 2516 instances from 644/1000 dev images, 19457 held interior row points, endpoints always train. Oracle labels, not detection accuracy. Direct quadratic image fit MAE .196 px at width 512, 100% of eligible points, 99.24% <=4 px. Default IPM MAE .049 on 5583 points (28.69% coverage), paired direct image fit .063 on same points/support; broad IPM .131 on 14211 (73.04%), paired direct .166. ROI support uses oracle coordinates and is not a deployable selection rule. Interpolation on existing label curves, not extrapolation or physical lane localization. Fixed IPM excludes substantial evidence; direct image fitting is a useful baseline. See instance_geometry/fit_summary.csv.

## 9. Robust fitting with synthetic contamination
Same 19457 held rows; 1.5px Gaussian input noise, 0/20/40% additional random signed 30–90px offsets, seeded RNG; 48 RANSAC hypotheses, 4px inlier tolerance, least-squares refit. MAE LS/RANSAC: noise only .723/.748; 20% 10.851/.943; 40% 15.687/3.692. 20% reduction 91.3%; 40% RANSAC p90 3.319 but tail failures raise MAE. Synthetic corruption is not equivalent to real image errors. No model inference.

## 10. Oracle row association
Two correctly labeled seeds per eligible instance, candidate crossings from all annotated painted lanes, target-visible rows known. Nearest vs two-point slope extrapolation, 0.09 normalized x gate. Opportunities 37683 each. Nearest: exact 24862, wrong 12790, reject31. Slope: exact 37602, wrong77, reject4. Correct fractions including rejects 65.98% vs 99.79%. Oracle seeds and candidates are privileged; no actual clustering accuracy claim. See instance_geometry/association_summary.csv.

## 11. Image-driven adaptive perspective diagnostic
adaptive_roi_test.py estimates vanishing point from opposite-slope line-segment consensus, adapts upper trapezoid center/width/height, fallback to unchanged fixed ROI if no estimate. Fixed rules, all 1000 dev images, identical Sobel/HLS and window fitter. Fixed accepted131/supported9; adaptive203/20. VP found341 (fixed50/8 vs adaptive122/19), fallback659 (81/1 both). Support = >=70% predicted pixels within 4 eval px of ANY corrected lane on BOTH boundaries; not verified ego identity or accuracy. Absolute supported fraction 0.9%->2.0%; majority of accepted still fail diagnostic. Image-only VP estimator is not camera calibration. All outputs in adaptive_roi/. No final holdout or SegFormer inference. Recommendation: prioritize learned evidence, instance association and RANSAC in image space, evaluate fixed/adaptive IPM only with genuine ego-lane labels; avoid further tuning acceptance. All runs completed.
