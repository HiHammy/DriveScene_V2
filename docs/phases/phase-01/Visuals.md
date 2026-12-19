# Phase 1 — Semantic perception: visual gallery

[Phase guide](README.md) · [All visual galleries](../../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

The first task is to turn camera pixels into meaningful road regions and lane markings. Start with the three measured examples to see why recognizing the broad drivable area is not the same as locating thin lane paint. Then compare the quantitative lane metric. These examples are selected, not random.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. A strong nighttime lane example

Read the five panels left to right: original camera frame, human-annotated ground truth, model prediction, prediction overlay on the frame, and the lane-overlap comparison. In this case, the predicted narrow lane marking follows the labeled boundary closely. Green shows the drivable-region mask; the final panel isolates lane-marking agreement. The useful result is alignment, not simply the amount of green.

![Higher-performing measured segmentation](visuals/01-higher-performing-measured-segmentation.jpg)

## 2. A mixed daytime example

The model identifies much of the broad road corridor, but the lane-marking comparison exposes disagreements at individual lines and edges. Compare the annotated and predicted masks before looking at the overlay: a visually plausible green road mask can coexist with inaccurate lane markings.

![Middle-performing measured segmentation](visuals/02-middle-performing-measured-segmentation.jpg)

## 3. A nighttime lane failure

The broad green region still looks plausible, while the thin lane markings in the reference and prediction overlap poorly. The rightmost panel makes the mismatch more apparent than the road overlay. This is why the lane score must be evaluated separately from drivable-area segmentation.

![Lower-performing measured segmentation](visuals/03-lower-performing-measured-segmentation.jpg)

## 4. How the lane-marking methods compare

Intersection over Union (IoU) is the shared predicted-and-labeled lane area divided by their union. Higher is better; extra lane pixels and missed lane pixels both reduce it. The bars compare archived classical and learned results. The original evaluations used different subsets, so read them as documented checkpoints rather than a perfectly matched model comparison.

![Lane-marking IoU comparison](visuals/04-lane-marking-iou-comparison.jpg)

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

