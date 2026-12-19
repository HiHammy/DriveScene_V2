# Phase 7 — Future trajectories: visual gallery

[Phase guide](README.md) · [All visual galleries](../../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 7 extends current motion into future positions, comparing simple baselines with learned corrections. Read the trajectories at the same prediction horizon and distinguish absolute position error from displacement error: a bad starting position can make otherwise accurate motion look wrong. Improved examples are not evidence for promoting a model across all scenes.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. A case where the learned correction helps

Scene 1108 illustrates an improved forecast under the archived comparison. Compare future paths with the reference at corresponding times and ask whether the correction reduces error relative to the baseline. The cohort label describes a selected result, not overall superiority.

[Technical report, p. 72](Technical_Report.pdf).

![Improved forecast](visuals/01-improved-forecast.jpg)

## 2. When the correction changes little

Scene 0369 is near parity between compared forecasts. Similar trajectories can mean the simpler baseline already captures the motion adequately. Complexity should be justified by aggregate held-out improvement, not by isolated attractive examples.

[Technical report, p. 73](Technical_Report.pdf).

![Near-parity forecast](visuals/02-near-parity-forecast.jpg)

## 3. When the learned correction makes the forecast worse

Scene 0371 is a regression case: compare the corrected path and baseline against the same future reference. This is important because corrections can overfit motion patterns or inherit upstream errors. The observed regression is not evidence of its exact cause.

[Technical report, p. 75](Technical_Report.pdf).

![Regressed forecast](visuals/03-regressed-forecast.jpg)

## 4. Forecasting several actors at once

Scene 1108 shows multiple CV and HGB actor paths (constant velocity and histogram gradient boosting). Read each actor's own history and future path separately; these overlays illustrate simultaneous predictions, not joint interaction modeling or a validated driving decision.

[Technical report, p. 78](Technical_Report.pdf).

![Multiple-actor forecasts](visuals/04-multiple-actor-forecasts.jpg)

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**54 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Camera forecast overlays](gallery/01-camera-forecast-overlays.md) | 3 |
| [Forecast and error plots — part 1](gallery/02-forecast-and-error-plots-01.md) | 24 |
| [Forecast and error plots — part 2](gallery/02-forecast-and-error-plots-02.md) | 21 |
| [Forecast stills and actor trajectories](gallery/03-forecast-stills-and-actor-trajectories.md) | 6 |

