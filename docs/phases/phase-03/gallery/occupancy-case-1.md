# Phase 3 · Typical nighttime traffic

[Back to featured gallery](../Visuals.md) · [Technical report](../Technical_Report.pdf)

scene-1073 · same frame index 20. 23.1% occupied-cell recall across the scene; 221 of 2,004 near occupied-reference cells were called FREE.

### Set A — three camera-derived inputs (same frame)

**A1. Object detector (YOLO)** — Amber boxes indicate detected actors. These provide candidate object locations; boxes are not a top-down occupancy map.

[![A1. Object detector (YOLO)](../visuals/walkthroughs/case-1/01-camera-yolo.jpg)](../visuals/walkthroughs/case-1/01-camera-yolo.jpg)

**A2. Road and lane segmentation** — Green road regions and lane markings provide semantic evidence used in the free-space calculation.

[![A2. Road and lane segmentation](../visuals/walkthroughs/case-1/02-segformer.jpg)](../visuals/walkthroughs/case-1/02-segformer.jpg)

**A3. Metric depth estimate** — Blue is nearer and red farther on the fixed 0–80 m scale. Depth plus camera calibration projects image evidence into ground coordinates.

[![A3. Metric depth estimate](../visuals/walkthroughs/case-1/03-depth.jpg)](../visuals/walkthroughs/case-1/03-depth.jpg)

### Set B — prediction, reference, and errors (same frame)

[![Three corresponding top-down maps](../visuals/walkthroughs/case-1/07-map-comparison.png)](../visuals/walkthroughs/case-1/07-map-comparison.png)

**1. Predicted map:** the combined output of A1, A2 and A3. **2. Sparse reference:** independent supported free/occupied cells used only for evaluation. **3. Missed occupied cells:** the comparison of map 1 against map 2; green means abstained, amber means false FREE.

Compare the orange surfaces in the predicted map with the orange patches at about 30 m in the reference. The green patches in the error map show occupancy the model did not recover; the amber near-field errors indicate it called occupied support FREE.

[Open only predicted map](../visuals/walkthroughs/case-1/04-candidate.png) · [Open only reference](../visuals/walkthroughs/case-1/05-reference.png) · [Open only misses](../visuals/walkthroughs/case-1/06-misses.png)

These archived evidence panels were separated at the original rendering boundaries. No cell values were changed. Sparse UNKNOWN is unverified; the maps do not establish dense physical occupancy.
