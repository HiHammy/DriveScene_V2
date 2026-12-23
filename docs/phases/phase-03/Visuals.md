# Phase 3 — Occupancy evidence: visual gallery

<img src="visuals/concept-cover.jpg" width="520" alt="Phase 3 concept illustration: Occupancy evidence">

*Concept illustration — A conceptual map of free space, occupied space and the ego vehicle. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

**The goal:** build a map of what the car sees from above. Camera detections, road/lane segmentation and metric depth are three inputs to **one predicted occupancy map**. A sparse reference map is a separate evaluation source, not a fourth model input.

**Map colors:** green = FREE evidence; amber = OCCUPIED surface; dark gray = UNKNOWN; magenta = conflict/abstain. The error map uses a different key: green = supported occupied cell not marked occupied, where the model abstained; amber = supported occupied cell wrongly called FREE. The vehicle is at the bottom; distance increases upward to 80 m.

## 1. Typical nighttime traffic

scene-1073 · image frame index 20 (displayed as frame 21 of 40). **Scene result:** 23.1% occupied-cell recall across the scene; 221 of 2,004 near occupied-reference cells were called FREE.

### Set A — three camera-derived inputs (same frame)

**A1. Object detector (YOLO)** — Amber boxes indicate detected actors. These provide candidate object locations; boxes are not a top-down occupancy map.

[![A1. Object detector (YOLO)](visuals/walkthroughs/case-1/01-camera-yolo.jpg)](visuals/walkthroughs/case-1/01-camera-yolo.jpg)

**A2. Road and lane segmentation** — Green road regions and lane markings provide semantic evidence used in the free-space calculation.

[![A2. Road and lane segmentation](visuals/walkthroughs/case-1/02-segformer.jpg)](visuals/walkthroughs/case-1/02-segformer.jpg)

**A3. Metric depth estimate** — Blue is nearer and red farther on the fixed 0–80 m scale. Depth plus camera calibration projects image evidence into ground coordinates.

[![A3. Metric depth estimate](visuals/walkthroughs/case-1/03-depth.jpg)](visuals/walkthroughs/case-1/03-depth.jpg)

### Set B — prediction, reference, and errors (same frame)

[![Three corresponding top-down maps](visuals/walkthroughs/case-1/07-map-comparison.png)](visuals/walkthroughs/case-1/07-map-comparison.png)

**1. Predicted map:** the combined output of A1, A2 and A3. **2. Sparse reference:** independent supported free/occupied cells used only for evaluation. **3. Missed occupied cells:** the comparison of map 1 against map 2; green means abstained, amber means false FREE.

Compare the orange surfaces in the predicted map with the orange patches at about 30 m in the reference. The green patches in the error map show occupancy the model did not recover; the amber near-field errors indicate it called occupied support FREE.

[Open only predicted map](visuals/walkthroughs/case-1/04-candidate.png) · [Open only reference](visuals/walkthroughs/case-1/05-reference.png) · [Open only misses](visuals/walkthroughs/case-1/06-misses.png)

## 2. Construction-zone false-free failure

scene-0274 · image frame index 20 (displayed as frame 21 of 40). **Scene result:** 99 of 183 near occupied-reference cells were called FREE across this scene (54.1%).

[Open all six enlarged, individually explained panels](gallery/occupancy-case-2.md)

### Set B — prediction, reference, and errors (same frame)

[![Three corresponding top-down maps](visuals/walkthroughs/case-2/07-map-comparison.png)](visuals/walkthroughs/case-2/07-map-comparison.png)

**1. Predicted map:** the combined output of A1, A2 and A3. **2. Sparse reference:** independent supported free/occupied cells used only for evaluation. **3. Missed occupied cells:** the comparison of map 1 against map 2; green means abstained, amber means false FREE.

The important region is the amber error-map cells: they indicate positive occupied reference support that the candidate marked FREE. Other missing cells may only be UNKNOWN.

[Open only predicted map](visuals/walkthroughs/case-2/04-candidate.png) · [Open only reference](visuals/walkthroughs/case-2/05-reference.png) · [Open only misses](visuals/walkthroughs/case-2/06-misses.png)

## 3. Low occupied-cell recall

scene-0927 · image frame index 20 (displayed as frame 21 of 40). **Scene result:** 1.32% occupied-cell recall across the scene (5,749 occupied reference cells). No near occupied-reference cells were eligible, so a near false-free rate is undefined.

[Open all six enlarged, individually explained panels](gallery/occupancy-case-3.md)

### Set B — prediction, reference, and errors (same frame)

[![Three corresponding top-down maps](visuals/walkthroughs/case-3/07-map-comparison.png)](visuals/walkthroughs/case-3/07-map-comparison.png)

**1. Predicted map:** the combined output of A1, A2 and A3. **2. Sparse reference:** independent supported free/occupied cells used only for evaluation. **3. Missed occupied cells:** the comparison of map 1 against map 2; green means abstained, amber means false FREE.

The sparse reference contains occupied surfaces that the candidate rarely recovers; do not confuse UNKNOWN with free space or physical absence.

[Open only predicted map](visuals/walkthroughs/case-3/04-candidate.png) · [Open only reference](visuals/walkthroughs/case-3/05-reference.png) · [Open only misses](visuals/walkthroughs/case-3/06-misses.png)

## 4. How the camera coordinates become a top-down map

This smaller diagram shows the geometry projection before occupancy classification. A calibrated coordinate transform places camera-derived evidence on the ground map; it does not establish that every mapped cell was observed.

[![Exact geometry bird’s-eye view](visuals/04-exact-geometry-bird-s-eye-view.jpg)](visuals/04-exact-geometry-bird-s-eye-view.jpg)

[Crop and source manifest](visuals/walkthroughs/manifest.json)

## Original archived figures

The previously featured composite figures are unchanged: [Typical occupied-cell recall](visuals/01-typical-occupied-cell-recall.jpg) · [False-free challenge](visuals/02-false-free-challenge.jpg) · [Lower occupied-cell recall](visuals/03-lower-occupied-cell-recall.jpg) · [Exact geometry bird's-eye view](visuals/04-exact-geometry-bird-s-eye-view.jpg).

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**66 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured occupancy case reviews](gallery/01-measured-occupancy-case-reviews.md) | 5 |
| [Quantitative plots](gallery/02-quantitative-plots.md) | 16 |
| [Occupancy geometry concepts](gallery/03-occupancy-geometry-concepts.md) | 15 |
| [Independent validation cases](gallery/04-independent-validation-cases.md) | 18 |
| [Expanded diagnostic cases](gallery/05-expanded-diagnostic-cases.md) | 12 |
