# Phase 10 — Real-world transfer: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 10 concept illustration: Real-world transfer diagnostics">

*Concept illustration — Illustrates transfer of the perception pipeline to separate recorded real-vehicle observations. Not actual Tesla footage or independently ground-truthed results.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 10 tests whether the earlier methods transfer to recorded Tesla camera footage. These are offline outputs produced by DriveScene, not Tesla's internal perception. Read visual plausibility separately from measurement validity: unlabeled, incompletely calibrated footage cannot supply independent metric position, velocity or collision ground truth. Closure A, B and C investigate measurement truth, forecasting and compute cost, respectively.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. Lane perception on real Tesla camera footage

Clip P10-006, frame 1059: left is the original Tesla camera view; right is the frozen DriveScene prediction. Green = main drivable area, orange = alternate area, white = lane marking and yellow = tracked actor. Compare where the green mask begins and ends against the visible road; this is not a labeled segmentation benchmark.

[Technical report, p. 15](Technical_Report.pdf).

![Tesla lane perception P10-006](visuals/01-tesla-lane-perception-p10-006.jpg)

## 2. Relative depth on an unlabeled real-world clip

Clip P10-007 shows model-derived relative depth. Compare nearby and distant scene structure; the color or score encodes inferred depth ordering, not verified distance in meters. No independent calibrated distance labels are supplied by the footage demonstration.

[Technical report, p. 16](Technical_Report.pdf).

![Tesla relative depth P10-007](visuals/02-tesla-relative-depth-p10-007.jpg)

## 3. What the perception and tracking output looks like

The deterministic middle review frame of P10-007 shows detection and track overlays on the same recorded camera view. Boxes and IDs are DriveScene output; a continuous ID suggests a track hypothesis, not verified association. One frame cannot measure identity switches or recall.

[Technical report, p. 160](Technical_Report.pdf).

![Tesla perception and tracking](visuals/03-tesla-perception-and-tracking.jpg)

## 4. An image-space forecast rather than a metric trajectory

Clip P10-014, frame 1438: the left image shows the highway and the selected car (white anchor box). The right is a zoom of that same car. Orange dots are predicted image-space centers at 0.5, 1.0, 1.5 and 2.0 s; cyan dots are centers supplied by the later detector as a proxy reference. The recorded 2 s constant-velocity residual is 27.8 pixels, not meters or a verified lane-change forecast.

[Technical report, p. 110](Technical_Report.pdf).

![Tesla image-space forecast](visuals/04-tesla-image-space-forecast.jpg)

## 5. Checking coordinate restoration across variants

The closure figure compares archived coordinate-restoration alternatives. A coordinate mismatch can make a recovered track or predicted location appear wrong even when the underlying motion estimate is reasonable. Compare variants on their documented support; this diagnostic is not independent metric ground truth.

[Technical report, p. 144](Technical_Report.pdf).

![Coordinate restoration comparison](visuals/05-coordinate-restoration-comparison.jpg)

## Additional real-camera transfer evidence

Personal-vehicle footage is useful for transfer diagnostics and qualitative review; the separate annotation-backed dataset supports a different kind of evaluation.

### Lane and drivable-area perception

The raw camera frame is paired with frozen model predictions. Green marks predicted main drivable area; the overlay is not verified ground truth.

[![Lane and drivable-area perception](visuals/expanded/05-individual-original-demos/052-demo-03-lanes-p10-018-9e8af4be.jpg)](visuals/expanded/05-individual-original-demos/052-demo-03-lanes-p10-018-9e8af4be.jpg)

### Relative depth perception

The original camera frame is paired with relative depth output. The displayed scale is normalized per frame, not calibrated in meters.

[![Relative depth perception](visuals/expanded/05-individual-original-demos/057-demo-08-depth-p10-s005-9fbf6143.jpg)](visuals/expanded/05-individual-original-demos/057-demo-08-depth-p10-s005-9fbf6143.jpg)

### Two-second image-space position forecast

The selected actor and projected positions illustrate image-space forecasting. Later detector centers are a comparison proxy, not verified metric motion or a lane-change label.

[![Two-second image-space position forecast](visuals/expanded/05-individual-original-demos/060-demo-11-forecast-p10-018-1bcfd8b5.jpg)](visuals/expanded/05-individual-original-demos/060-demo-11-forecast-p10-018-1bcfd8b5.jpg)

### Tracked actors and perception under an overpass

Compare raw footage with the frozen perception outputs across a different lighting and roadway setting.

[![Tracked actors and perception under an overpass](visuals/expanded/11-individual-annotated-frame-examples/214-p10-s005-perception-tracks-representative-frame-5367acc1.jpg)](visuals/expanded/11-individual-annotated-frame-examples/214-p10-s005-perception-tracks-representative-frame-5367acc1.jpg)

### Detector agreement versus annotation-backed recall

The separate nuScenes annotation-backed cohort shows why agreement with a dense detector cannot be interpreted as ground-truth recall on personal-vehicle footage.

[![Detector agreement versus annotation-backed recall](visuals/expanded/08-closure-a-measurement-truth/116-detector-proxy-versus-annotation-backed-recall-2d3ddaa9.jpg)](visuals/expanded/08-closure-a-measurement-truth/116-detector-proxy-versus-annotation-backed-recall-2d3ddaa9.jpg)

### Coordinate restoration versus robust control

The distribution compares image-space endpoint errors against a simple control; positive differences mean worse candidate error. The comparison uses matched detector proxies.

[![Coordinate restoration versus robust control](visuals/expanded/09-closure-b-motion-forecast/140-coordinate-restoration-versus-simple-robust-control-2098e94c.jpg)](visuals/expanded/09-closure-b-motion-forecast/140-coordinate-restoration-versus-simple-robust-control-2098e94c.jpg)

### Quality versus measured compute savings

The candidate schedules are evaluated against a frozen quality-loss criterion and scoped timing measurements. These are not complete end-to-end latency measurements.

[![Quality versus measured compute savings](visuals/expanded/10-closure-c-computational-cost/154-quality-versus-measured-savings-no-candidate-passes-3683fd4a.jpg)](visuals/expanded/10-closure-c-computational-cost/154-quality-versus-measured-savings-no-candidate-passes-3683fd4a.jpg)

## Video archive

Source Tesla recordings are stored locally. This gallery includes annotated stills; raw recordings are not duplicated in Git.

## Expanded figure collections

**277 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Concepts and Roadmap](gallery/01-concepts-and-roadmap.md) | 15 |
| [Intake and Original Pilot](gallery/02-intake-and-original-pilot.md) | 10 |
| [Expanded 10G to 10N](gallery/03-expanded-10g-to-10n.md) | 20 |
| [Original Core Figures](gallery/04-original-core-figures.md) | 24 |
| [Individual Original Demos](gallery/05-individual-original-demos.md) | 12 |
| [Post Pilot Motion and Cadence](gallery/06-post-pilot-motion-and-cadence.md) | 18 |
| [Post Pilot Forecasting and Campaign](gallery/07-post-pilot-forecasting-and-campaign.md) | 16 |
| [Closure A Measurement Truth](gallery/08-closure-a-measurement-truth.md) | 10 |
| [Closure B Motion Forecast](gallery/09-closure-b-motion-forecast.md) | 18 |
| [Closure C Computational Cost](gallery/10-closure-c-computational-cost.md) | 14 |
| [Individual Annotated Frame Examples — part 1](gallery/11-individual-annotated-frame-examples-01.md) | 24 |
| [Individual Annotated Frame Examples — part 2](gallery/11-individual-annotated-frame-examples-02.md) | 24 |
| [Individual Annotated Frame Examples — part 3](gallery/11-individual-annotated-frame-examples-03.md) | 12 |
| [Individual Relative Depth Examples — part 1](gallery/12-individual-relative-depth-examples-01.md) | 24 |
| [Individual Relative Depth Examples — part 2](gallery/12-individual-relative-depth-examples-02.md) | 6 |
| [Optional Original Clip Review Plates — part 1](gallery/13-optional-original-clip-review-plates-01.md) | 24 |
| [Optional Original Clip Review Plates — part 2](gallery/13-optional-original-clip-review-plates-02.md) | 6 |

