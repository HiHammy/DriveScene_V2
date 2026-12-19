# Phase 3 — Occupancy evidence: visual gallery

[Phase guide](README.md) · [All visual galleries](../../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 3 builds a top-down occupancy grid from camera geometry. A cell can be supported as occupied, supported as free, or unknown; unknown must not be confused with safe free space. Compare the predicted map with the available sparse reference. The most important failure here is labeling an occupied reference cell FREE.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. A typical occupied-cell recall case

Scene 1073, frame 20, is selected near the typical occupied-reference recall result. Compare occupied cells in the reference with the prediction; recall is the fraction of supported reference occupied cells detected. Missing occupied evidence does not automatically mean the model declared the space free.

![Typical occupied-cell recall](visuals/01-typical-occupied-cell-recall.jpg)

## 2. When an occupied cell is called free

Scene 0274, frame 20, is a near false-free example. Inspect locations with positive occupied reference support that the model marks FREE. This is a more concerning classification error than leaving those cells UNKNOWN, but the sparse reference cannot establish dense physical occupancy or safety.

![False-free challenge](visuals/02-false-free-challenge.jpg)

## 3. When occupied-cell recall is low

Scene 0927, frame 20, illustrates a lower-recall outcome. Locate reference occupied areas without corresponding predicted occupancy and distinguish unknown from false-free classifications. A low-recall case shows a specific weakness that aggregate scores may obscure.

![Lower occupied-cell recall](visuals/03-lower-occupied-cell-recall.jpg)

## 4. The camera-to-ground geometry before occupancy classification

This bird's-eye view illustrates the exact-geometry projection used for a saved frame. A calibrated projection maps image evidence into the ground coordinate frame, where the grid can be populated. Accurate geometry is not itself proof that every cell in the grid is occupied or free.

![Exact geometry bird's-eye view](visuals/04-exact-geometry-bird-s-eye-view.jpg)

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

