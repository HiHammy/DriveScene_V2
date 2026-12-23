# Phase 1 — Semantic perception: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 1 concept illustration: Semantic perception">

*Concept illustration — Semantic segmentation of road, drivable regions and lane markings. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**The goal:** from an ordinary camera photo, identify the drivable road region and thin lane markings. The model predicts a class for each pixel.

**Color key:** green = main drivable area; orange = alternative drivable area; white = lane markings; black = background. In the lane-overlap panel only: yellow = correct lane overlap; red = labeled lane that was missed; cyan = extra predicted lane.

**Dataset notice:** Original BDD100K camera frames and annotation-derived masks shown here remain subject to the [BDD100K data license and copyright notice](visuals/BDD100K_DATA_LICENSE.rst). The notice is reproduced from the official dataset repository.

## Choose your preferred examples

Fifteen numbered candidates are grouped by archived lane-marking IoU (intersection over union, or overlap with the labeled lane pixels; higher is better). Each pair below shows the **original camera frame** and **model overlay** separately. Open the case title for the individually labeled ground-truth mask, predicted mask and lane-overlap diagnostic as well.

All candidates come from the archived 1,000-frame BDD100K development evaluation of the recovered SegFormer-B2 checkpoint. We loaded that checkpoint and regenerated the 15 predictions; each lane IoU matched its archived score exactly. The original images are shown at their camera resolution, with the 512 × 288 model masks enlarged using nearest-neighbor for display. No retraining or new benchmark was conducted.

[Candidate scores and source verification](visuals/selection/candidate_manifest.json)

## 1. Strong nighttime lane examples

High lane IoU among eligible nighttime frames; these are strong relative examples, not perfect masks.

### [1.0 — Highway](gallery/case-1-0.md)

Highway · clear · lane IoU **66.4%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-1-0/01-original.jpg)](visuals/selection/case-1-0/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-1-0/04-prediction-overlay.jpg)](visuals/selection/case-1-0/04-prediction-overlay.jpg)

[Open 1.0: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-1-0.md)

### [1.1 — City street](gallery/case-1-1.md)

City street · clear · lane IoU **62.2%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-1-1/01-original.jpg)](visuals/selection/case-1-1/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-1-1/04-prediction-overlay.jpg)](visuals/selection/case-1-1/04-prediction-overlay.jpg)

[Open 1.1: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-1-1.md)

### [1.2 — City street](gallery/case-1-2.md)

City street · clear · lane IoU **58.7%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-1-2/01-original.jpg)](visuals/selection/case-1-2/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-1-2/04-prediction-overlay.jpg)](visuals/selection/case-1-2/04-prediction-overlay.jpg)

[Open 1.2: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-1-2.md)

### [1.3 — City street](gallery/case-1-3.md)

City street · clear · lane IoU **58.4%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-1-3/01-original.jpg)](visuals/selection/case-1-3/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-1-3/04-prediction-overlay.jpg)](visuals/selection/case-1-3/04-prediction-overlay.jpg)

[Open 1.3: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-1-3.md)

### [1.4 — City street](gallery/case-1-4.md)

City street · clear · lane IoU **58.0%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-1-4/01-original.jpg)](visuals/selection/case-1-4/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-1-4/04-prediction-overlay.jpg)](visuals/selection/case-1-4/04-prediction-overlay.jpg)

[Open 1.4: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-1-4.md)

## 2. Mixed daytime lane examples

Daytime cases close to the median archived score. They help show partial agreement and missed or extra lane pixels.

### [2.0 — City street](gallery/case-2-0.md)

City street · undefined · lane IoU **34.9%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-2-0/01-original.jpg)](visuals/selection/case-2-0/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-2-0/04-prediction-overlay.jpg)](visuals/selection/case-2-0/04-prediction-overlay.jpg)

[Open 2.0: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-2-0.md)

### [2.1 — City street](gallery/case-2-1.md)

City street · snowy · lane IoU **34.9%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-2-1/01-original.jpg)](visuals/selection/case-2-1/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-2-1/04-prediction-overlay.jpg)](visuals/selection/case-2-1/04-prediction-overlay.jpg)

[Open 2.1: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-2-1.md)

### [2.2 — City street](gallery/case-2-2.md)

City street · rainy · lane IoU **35.1%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-2-2/01-original.jpg)](visuals/selection/case-2-2/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-2-2/04-prediction-overlay.jpg)](visuals/selection/case-2-2/04-prediction-overlay.jpg)

[Open 2.2: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-2-2.md)

### [2.3 — City street](gallery/case-2-3.md)

City street · clear · lane IoU **35.2%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-2-3/01-original.jpg)](visuals/selection/case-2-3/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-2-3/04-prediction-overlay.jpg)](visuals/selection/case-2-3/04-prediction-overlay.jpg)

[Open 2.3: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-2-3.md)

### [2.4 — Highway](gallery/case-2-4.md)

Highway · undefined · lane IoU **34.7%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-2-4/01-original.jpg)](visuals/selection/case-2-4/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-2-4/04-prediction-overlay.jpg)](visuals/selection/case-2-4/04-prediction-overlay.jpg)

[Open 2.4: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-2-4.md)

## 3. Weak nighttime lane examples

Low lane IoU despite both labeled lane pixels and nonzero model lane predictions. This group makes failures visible instead of treating an image with no labeled lanes as a failure.

### [3.0 — Highway](gallery/case-3-0.md)

Highway · snowy · lane IoU **0.0%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-3-0/01-original.jpg)](visuals/selection/case-3-0/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-3-0/04-prediction-overlay.jpg)](visuals/selection/case-3-0/04-prediction-overlay.jpg)

[Open 3.0: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-3-0.md)

### [3.1 — Undefined](gallery/case-3-1.md)

Undefined · rainy · lane IoU **1.8%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-3-1/01-original.jpg)](visuals/selection/case-3-1/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-3-1/04-prediction-overlay.jpg)](visuals/selection/case-3-1/04-prediction-overlay.jpg)

[Open 3.1: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-3-1.md)

### [3.2 — City street](gallery/case-3-2.md)

City street · rainy · lane IoU **2.8%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-3-2/01-original.jpg)](visuals/selection/case-3-2/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-3-2/04-prediction-overlay.jpg)](visuals/selection/case-3-2/04-prediction-overlay.jpg)

[Open 3.2: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-3-2.md)

### [3.3 — City street](gallery/case-3-3.md)

City street · clear · lane IoU **4.6%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-3-3/01-original.jpg)](visuals/selection/case-3-3/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-3-3/04-prediction-overlay.jpg)](visuals/selection/case-3-3/04-prediction-overlay.jpg)

[Open 3.3: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-3-3.md)

### [3.4 — Highway](gallery/case-3-4.md)

Highway · clear · lane IoU **4.8%**

**Before — original camera frame**

[![Before — original camera frame](visuals/selection/case-3-4/01-original.jpg)](visuals/selection/case-3-4/01-original.jpg)

**After — DriveScene prediction overlay**

[![After — DriveScene prediction overlay](visuals/selection/case-3-4/04-prediction-overlay.jpg)](visuals/selection/case-3-4/04-prediction-overlay.jpg)

[Open 3.4: labeled ground truth, prediction mask and lane-overlap comparison](gallery/case-3-4.md)

## How lane-marking performance is measured

IoU is the number of lane pixels shared by prediction and annotation divided by the number marked as lane by either. The bar chart compares archived methods; evaluation subsets differ, so it is not a perfectly matched head-to-head.

[![Lane marking IoU comparison](visuals/04-lane-marking-iou-comparison.jpg)](visuals/04-lane-marking-iou-comparison.jpg)

## Original archived figures

The previously featured composite figures are unchanged: [Higher-performing measured segmentation](visuals/01-higher-performing-measured-segmentation.jpg) · [Middle-performing measured segmentation](visuals/02-middle-performing-measured-segmentation.jpg) · [Lower-performing measured segmentation](visuals/03-lower-performing-measured-segmentation.jpg) · [Lane-marking IoU comparison](visuals/04-lane-marking-iou-comparison.jpg).

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**43 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured segmentation cases](gallery/01-measured-segmentation-cases.md) | 14 |
| [Quantitative plots](gallery/02-quantitative-plots.md) | 11 |
| [Concepts and algorithm diagrams](gallery/03-concepts-and-algorithm-diagrams.md) | 18 |
