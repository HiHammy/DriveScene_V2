# Phase 8 — Uncertainty regions: visual gallery

[Phase guide](README.md) · [All visual galleries](../../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 8 adds uncertainty to future motion. A prediction region indicates candidate future positions; coverage measures how often the reference falls within that region, while region size measures specificity. The collision-related flags in these examples are offline region/label comparisons, not calibrated crash probabilities or safety guarantees.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. Nominal region correctly flags a positive case

Scene 0221, frame 23, actor 3, is the archived nominal true-positive case. The camera image provides current actor context; use the paired region figures to examine why the nominal region flags the reference-positive event. The label is from the offline evaluation, not an observed crash.

[Technical report, p. 57](Technical_Report.pdf).

![Camera uncertainty case 1](visuals/01-camera-uncertainty-case-1.jpg)

## 2. Nominal region misses a positive case

Scene 0928, frame 28, actor 33 is the archived nominal-miss, region-positive case. Compare the nominal region and the reference event in the detailed evidence; a narrow or misplaced region may fail to cover a relevant trajectory. The still is context, not a complete visualization of the future.

[Technical report, p. 59](Technical_Report.pdf).

![Camera uncertainty case 2](visuals/02-camera-uncertainty-case-2.jpg)

## 3. A potential-only false flag

Scene 1073, frame 17, actor 1 is the archived potential-only false-flag case. A wider candidate region can flag a scenario that the reference label does not support. This shows the cost of increasing coverage without sufficient specificity.

[Technical report, p. 61](Technical_Report.pdf).

![Camera uncertainty case 3](visuals/03-camera-uncertainty-case-3.jpg)

## 4. Coverage versus region size

Read coverage and area together at each prediction horizon. Expanding a region can include more reference futures while becoming less informative. A coverage percentage is meaningful only for its defined horizon and cohort; it is not a collision probability.

[Technical report, p. 25](Technical_Report.pdf).

![Horizon coverage and area tradeoff](visuals/04-horizon-coverage-and-area-tradeoff.jpg)

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**58 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Camera uncertainty cases](gallery/01-camera-uncertainty-cases.md) | 12 |
| [Uncertainty evidence and diagrams — part 1](gallery/02-uncertainty-evidence-and-diagrams-01.md) | 24 |
| [Uncertainty evidence and diagrams — part 2](gallery/02-uncertainty-evidence-and-diagrams-02.md) | 7 |
| [Initial uncertainty and TTC](gallery/03-initial-uncertainty-and-ttc.md) | 7 |
| [Calibration and region analysis](gallery/04-calibration-and-region-analysis.md) | 4 |
| [Transfer and held-out evidence](gallery/05-transfer-and-held-out-evidence.md) | 4 |

