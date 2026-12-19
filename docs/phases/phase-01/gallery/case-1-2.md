# Phase 1 · candidate 1.2 — Strong nighttime lane examples

[Back to featured gallery](../Visuals.md) · [Technical report](../Technical_Report.pdf)

City street · clear · lane IoU **58.7%**. BDD100K sample: c1924b4e-d9f9aca2. Archived IoU and regenerated IoU: 0.587213 (exact match).

**1. Original camera frame** — Unmodified scene before model output; the camera resolution is 1280 × 720.

[![1. Original camera frame](../visuals/selection/case-1-2/01-original.jpg)](../visuals/selection/case-1-2/01-original.jpg)

**2. Ground-truth mask (dataset annotations)** — Green = main drivable area; orange = alternative area; white = labeled lane markings; black = background. These are labels transformed to the model target; missing labels are not proof that physical paint is absent.

[![2. Ground-truth mask (dataset annotations)](../visuals/selection/case-1-2/02-ground-truth.png)](../visuals/selection/case-1-2/02-ground-truth.png)

**3. Model prediction mask** — Same classes and color key as the ground truth, produced by the frozen model. Compare white lane pixels against the preceding mask.

[![3. Model prediction mask](../visuals/selection/case-1-2/03-prediction.png)](../visuals/selection/case-1-2/03-prediction.png)

**4. Prediction laid over the original photo** — Green, orange and white show where the model predicts each road/lane class; this image makes spatial alignment easy to inspect.

[![4. Prediction laid over the original photo](../visuals/selection/case-1-2/04-prediction-overlay.jpg)](../visuals/selection/case-1-2/04-prediction-overlay.jpg)

**5. Lane-only correctness map** — Yellow = labeled and predicted lane; red = labeled lane missed; cyan = predicted lane not in the label. A large green road mask does not improve this lane-specific score.

[![5. Lane-only correctness map](../visuals/selection/case-1-2/05-lane-overlap.jpg)](../visuals/selection/case-1-2/05-lane-overlap.jpg)

The archived intersection was 845 pixels and union was 1,439 pixels at model resolution. Shown masks use nearest-neighbor display enlargement; no high-resolution model inference is implied.
