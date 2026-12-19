# Phase 3 · Low occupied-cell recall

[Back to featured gallery](../Visuals.md) · [Technical report](../Technical_Report.pdf)

scene-0927 · same frame index 20. 1.32% occupied-cell recall across the scene (5,749 occupied reference cells). No near occupied-reference cells were eligible, so a near false-free rate is undefined.

### Set A — three camera-derived inputs (same frame)

**A1. Object detector (YOLO)** — Amber boxes indicate detected actors. These provide candidate object locations; boxes are not a top-down occupancy map.

[![A1. Object detector (YOLO)](../visuals/walkthroughs/case-3/01-camera-yolo.jpg)](../visuals/walkthroughs/case-3/01-camera-yolo.jpg)

**A2. Road and lane segmentation** — Green road regions and lane markings provide semantic evidence used in the free-space calculation.

[![A2. Road and lane segmentation](../visuals/walkthroughs/case-3/02-segformer.jpg)](../visuals/walkthroughs/case-3/02-segformer.jpg)

**A3. Metric depth estimate** — Blue is nearer and red farther on the fixed 0–80 m scale. Depth plus camera calibration projects image evidence into ground coordinates.

[![A3. Metric depth estimate](../visuals/walkthroughs/case-3/03-depth.jpg)](../visuals/walkthroughs/case-3/03-depth.jpg)

### Set B — prediction, reference, and errors (same frame)

[![Three corresponding top-down maps](../visuals/walkthroughs/case-3/07-map-comparison.png)](../visuals/walkthroughs/case-3/07-map-comparison.png)

**1. Predicted map:** the combined output of A1, A2 and A3. **2. Sparse reference:** independent supported free/occupied cells used only for evaluation. **3. Missed occupied cells:** the comparison of map 1 against map 2; green means abstained, amber means false FREE.

The sparse reference contains occupied surfaces that the candidate rarely recovers; do not confuse UNKNOWN with free space or physical absence.

[Open only predicted map](../visuals/walkthroughs/case-3/04-candidate.png) · [Open only reference](../visuals/walkthroughs/case-3/05-reference.png) · [Open only misses](../visuals/walkthroughs/case-3/06-misses.png)

These archived evidence panels were separated at the original rendering boundaries. No cell values were changed. Sparse UNKNOWN is unverified; the maps do not establish dense physical occupancy.
