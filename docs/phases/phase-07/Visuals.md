# Phase 7 — Future trajectories: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 7 concept illustration: Future trajectories">

*Concept illustration — Predicted future positions of actors (road users such as vehicles, cyclists or pedestrians); dotted paths are forecasts, not ego driving commands. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 7 extends current motion into future positions, comparing simple baselines with learned corrections. Read the trajectories at the same prediction horizon and distinguish absolute position error from displacement error: a bad starting position can make otherwise accurate motion look wrong. Improved examples are not evidence for promoting a model across all scenes.

### How to read the ground-plane graphs

The horizontal and vertical axes are in meters, aligned with the camera vehicle’s heading. Up means forward; left means lateral movement to the left. There are two different coordinate origins in these figures.

**Single-actor comparison (cases 1–3):**

- The teal camera box selects the evaluated car; other currently observed tracks are gray.
- **Circle at (0, 0):** the selected actor’s current position. This is a displacement plot, not an ego-centered map.
- **Small dots along each path:** positions at successive future times. Lines connect the sampled positions over the forecast horizon of about three seconds; they do not show additional measured observations.
- **Path colors:** amber = offline reference future, gray = original CV-HGB (constant velocity using the Phase 6 HGB estimate), teal = expanded CV-HGB, blue = LSTM. Compare each prediction with the reference at the same future time.
- **Motion ADE:** the average distance between predicted and reference future positions over the supported horizon; smaller is better.

**Multi-actor ground-plane view (case 4 and the additional multi-actor examples):**

- **White triangle labeled EGO:** the camera vehicle at (0, 0), pointing forward. Unlike the single-actor plot, this is an ego-centered map of estimated positions.
- **Large colored circles:** the current measured surface anchors (estimated points on observed actors), not full vehicle footprints.
- **Smaller dots connected by colored lines:** predicted positions at successive future query times, up to three seconds. The color and track ID match the box in the camera image.
- These are independent actor forecasts from the retained constant-velocity baseline; they are not the ego vehicle’s planned route or verified future motion. Empty parts of the graph are not certified free space.

For example, #22 in case 4 starts roughly 47 m ahead and 10 m left of EGO. The orange line extends to a predicted future position farther ahead. The large circle is the current location; the remaining dots are what the model thinks will happen next.

**Illustrated reading guide** — simplified teaching example, not experimental evidence.

[![Illustrative comparison of actor-relative and ego-centered trajectory plots](visuals/phase07-trajectory-plot-guide.png)](visuals/phase07-trajectory-plot-guide.png)

## 1. A case where the learned correction helps

Scene 1108, target #22: the teal box identifies the white van. In the right-hand plot the blue LSTM trajectory lies closer to the amber reference than the CV-HGB paths for this selected frame. The displayed motion ADE is 24.71 m (original CV-HGB), 18.22 m (expanded), and 3.64 m (LSTM). This is one favorable example, not the aggregate model decision.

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

Scene 1108, frame 30: the camera boxes and plotted paths use matching colors and IDs. Follow the orange #22 car from its box to its orange ground-plane path. Circles mark current surface anchors and smaller points mark future query times. Unlike the single-actor comparison, this plot is ego-centered, and all seven paths use the expanded CV-HGB baseline—not a joint interaction model or driving decision.

[Technical report, p. 78](Technical_Report.pdf).

![Multiple-actor forecasts](visuals/04-multiple-actor-forecasts.jpg)

## Additional forecast cases

The first two panels present multi-actor constant-velocity forecasts using Phase 6 HGB velocity. The last three show selected actors from the separate learned-forecast comparison.

### Multi-actor forecast — scene 0369

The camera panel identifies observed tracks; the top-down panel displays their current positions and eligible frozen forecasts.

[![Multi-actor forecast — scene 0369](visuals/expanded/03-forecast-stills-and-actor-trajectories/scene-0369-all-actor-cv-hgb-271c8967.jpg)](visuals/expanded/03-forecast-stills-and-actor-trajectories/scene-0369-all-actor-cv-hgb-271c8967.jpg)

### Multi-actor forecast — scene 0371

Compare the spatial layout of actor forecasts in another scene. The plotted paths are actor trajectories, not the ego vehicle’s planned route.

[![Multi-actor forecast — scene 0371](visuals/expanded/03-forecast-stills-and-actor-trajectories/scene-0371-all-actor-cv-hgb-ee808036.jpg)](visuals/expanded/03-forecast-stills-and-actor-trajectories/scene-0371-all-actor-cv-hgb-ee808036.jpg)

### Camera context — near parity

A selected actor for the archived constant-velocity versus LSTM comparison. The highlighted box identifies the evaluated actor; the header reports the forecast errors.

[![Camera context — near parity](visuals/expanded/01-camera-forecast-overlays/scene-0369-frame18-track1-32d14ed6.jpg)](visuals/expanded/01-camera-forecast-overlays/scene-0369-frame18-track1-32d14ed6.jpg)

### Camera context — regression

A case where the LSTM forecast performed worse than the constant-velocity control.

[![Camera context — regression](visuals/expanded/01-camera-forecast-overlays/scene-0371-frame17-track19-a7247bf4.jpg)](visuals/expanded/01-camera-forecast-overlays/scene-0371-frame17-track19-a7247bf4.jpg)

### Camera context — improvement

A contrasting case where the LSTM forecast performed better. These individual cases do not establish aggregate superiority.

[![Camera context — improvement](visuals/expanded/01-camera-forecast-overlays/scene-1108-frame28-track22-984e4f4b.jpg)](visuals/expanded/01-camera-forecast-overlays/scene-1108-frame28-track22-984e4f4b.jpg)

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

