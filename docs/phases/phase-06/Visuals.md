# Phase 6 — Causal velocity: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 6 concept illustration: Causal velocity">

*Concept illustration — Estimating motion from changes in position over elapsed time. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

**Causal** means using only the current and past observations available at the moment of estimation, never looking ahead at future frames. Future annotation information is used only for offline evaluation, not as an estimator input.

Phase 6 estimates motion in metric coordinates using only information available up to the evaluation time. Velocity is a vector (direction and speed), not a multi-second forecast. The three overlays contrast error-ranked scene selections against annotation-derived motion; an annotation finite difference is a reference estimate, not a direct instantaneous speed measurement.

**How the pictures connect:** left = original camera view with cyan actor-ID boxes; right = the same actors’ locations and current velocity vectors in a top-down coordinate frame. Cyan arrows are the HGB velocity estimate; amber arrows are the annotation-derived reference. The arrow length shows one second of motion at the estimated velocity, not a predicted future trajectory. The car marked EGO is the camera vehicle. The error text beneath the picture compares velocity components in m/s.

## 1. A lower-error motion estimate

Scene 0376, frame 21. Track #19 in the left-camera view corresponds to a point and velocity estimate in the right-hand plot. The saved error table gives a 0.33 m/s vector error for ID 19 and 0.25 m/s for ID 7 in this frame. The lower-error scene average was 0.52 m/s over 60 labeled comparisons.

[Technical report, p. 63](Technical_Report.pdf).

![Lower-error velocity](visuals/01-lower-error-velocity.jpg)

**Other moments from the same scene**

[![Lower-error velocity — earlier frame](visuals/expanded/01-measured-motion-overlays/lower-error-scene-0376-frame06-a55dbddf.jpg)](visuals/expanded/01-measured-motion-overlays/lower-error-scene-0376-frame06-a55dbddf.jpg)

[![Lower-error velocity — later frame](visuals/expanded/01-measured-motion-overlays/lower-error-scene-0376-frame40-aa4cfbc9.jpg)](visuals/expanded/01-measured-motion-overlays/lower-error-scene-0376-frame40-aa4cfbc9.jpg)


## 2. A middle-error motion estimate

Scene 1045, frame 21. Use the same arrow interpretation as above and compare direction and size of the estimate with available reference motion. A visually reasonable arrow can still contribute substantial vector error.

[Technical report, p. 67](Technical_Report.pdf).

![Middle-error velocity](visuals/02-middle-error-velocity.jpg)

**Other moments from the same scene**

[![Middle-error velocity — earlier frame](visuals/expanded/01-measured-motion-overlays/middle-error-scene-1045-frame01-459699b1.jpg)](visuals/expanded/01-measured-motion-overlays/middle-error-scene-1045-frame01-459699b1.jpg)

[![Middle-error velocity — later frame](visuals/expanded/01-measured-motion-overlays/middle-error-scene-1045-frame40-276598ed.jpg)](visuals/expanded/01-measured-motion-overlays/middle-error-scene-1045-frame40-276598ed.jpg)


## 3. A higher-error motion estimate

Scene 0377, frame 23. The higher-error cohort illustrates the impact of noisy metric positions, association or time differences on velocity estimation. The scene ranking is measured; the image alone does not identify which upstream component caused the error.

[Technical report, p. 71](Technical_Report.pdf).

![Higher-error velocity](visuals/03-higher-error-velocity.jpg)

**Other moments from the same scene**

[![Higher-error velocity — earlier frame](visuals/expanded/01-measured-motion-overlays/higher-error-scene-0377-frame10-90a4a935.jpg)](visuals/expanded/01-measured-motion-overlays/higher-error-scene-0377-frame10-90a4a935.jpg)

[![Higher-error velocity — later frame](visuals/expanded/01-measured-motion-overlays/higher-error-scene-0377-frame36-63a0bf5d.jpg)](visuals/expanded/01-measured-motion-overlays/higher-error-scene-0377-frame36-63a0bf5d.jpg)


## What closing rate means

These three archived teaching diagrams are illustrative, not experimental measurements. Closing rate is the negative rate of change of distance between the ego vehicle and actor.

### The gap is growing

The leading actor moves faster than the ego car. The gap increases, so the closing rate is negative.

[![The gap is growing](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-away-97a6fd54.jpg)](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-away-97a6fd54.jpg)

### The gap stays constant

Both cars travel at the same speed in this simplified straight-line example, giving zero closing rate.

[![The gap stays constant](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-equal-b9504331.jpg)](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-equal-b9504331.jpg)

### The gap is shrinking

The leading actor is stopped while the ego car moves toward it, producing a positive closing rate.

[![The gap is shrinking](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-stopped-fc79264f.jpg)](visuals/expanded/03-motion-concepts-and-additional-visuals/x03-stopped-fc79264f.jpg)

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**65 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured motion overlays](gallery/01-measured-motion-overlays.md) | 9 |
| [Velocity results and diagrams — part 1](gallery/02-velocity-results-and-diagrams-01.md) | 24 |
| [Velocity results and diagrams — part 2](gallery/02-velocity-results-and-diagrams-02.md) | 23 |
| [Motion concepts and additional visuals](gallery/03-motion-concepts-and-additional-visuals.md) | 9 |

