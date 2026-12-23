# Phase 8 — Uncertainty regions: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 8 concept illustration: Uncertainty regions">

*Concept illustration — Predicted centers of actors (road users such as vehicles, cyclists or pedestrians) and illustrative uncertainty ellipses at future horizons. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 8 adds uncertainty to future motion. A prediction region indicates candidate future positions; coverage measures how often the reference falls within that region, while region size measures specificity. The collision-related flags in these examples are offline region/label comparisons, not calibrated crash probabilities or safety guarantees.

### How to read the uncertainty graph

- **Cyan camera box:** selects the current actor; the gray boxes show other detections.
- **Dark-blue points and line:** predicted future positions of the selected actor, connected in time.
- **Orange points and line:** the reference future positions used for offline evaluation only.
- **Black points and circles:** projected future positions of the ego vehicle, with a 2 m radius disk around each position as a simplified geometric proxy, not the actual vehicle outline.
- **Light-blue ellipses:** uncertainty regions around the predicted actor positions at selected future steps. Each ellipse shows a set of possible positions, not the actor’s physical footprint. The displayed regions target 90% joint trajectory coverage, meaning the reference should be inside the corresponding region at every evaluated future step in roughly 90% of the target cohort if calibrated. It does not mean each ellipse is a 90% collision probability.

Both axes are in meters, with forward up and lateral position left/right. Compare corresponding future times, not just whether shapes overlap somewhere on the graph. The geometric overlap test can raise a potential-conflict flag; it cannot establish whether a collision will actually occur.

**Illustrated reading guide** — simplified teaching example, not experimental evidence.

[![Illustrative predicted track, reference track, ego disks and time-matched uncertainty ellipses](visuals/phase08-uncertainty-region-guide.png)](visuals/phase08-uncertainty-region-guide.png)

## 1. Nominal region correctly flags a positive case

Scene 0221, frame 23, actor 3, is the archived nominal true-positive case. The camera image provides current actor context; use the paired region figures to examine why the nominal region flags the reference-positive event. The label is from the offline evaluation, not an observed crash.

[Technical report, p. 57](Technical_Report.pdf).

**Camera — selected actor**

[![Camera — selected actor](visuals/01-camera-uncertainty-case-1.jpg)](visuals/01-camera-uncertainty-case-1.jpg)

**Matching uncertainty region** — **Region result:** nominal path flagged the reference-positive event; minimum nominal separation 0.86 m.

[![Matching uncertainty region](visuals/walkthroughs/case-01-region.png)](visuals/walkthroughs/case-01-region.png)

## 2. Nominal region misses a positive case

Scene 0928, frame 28, actor 33 is the archived nominal-miss, region-positive case. Compare the nominal region and the reference event in the detailed evidence; a narrow or misplaced region may fail to cover a relevant trajectory. The still is context, not a complete visualization of the future.

[Technical report, p. 59](Technical_Report.pdf).

**Camera — selected actor**

[![Camera — selected actor](visuals/02-camera-uncertainty-case-2.jpg)](visuals/02-camera-uncertainty-case-2.jpg)

**Matching uncertainty region** — **Region result:** nominal path did not flag the reference-positive event (4.11 m minimum separation), but the joint region intersects the ego disk and produces a potential flag.

[![Matching uncertainty region](visuals/walkthroughs/case-02-region.png)](visuals/walkthroughs/case-02-region.png)

## 3. A potential-only false flag

Scene 1073, frame 17, actor 1 is the archived potential-only false-flag case. A wider candidate region can flag a scenario that the reference label does not support. This shows the cost of increasing coverage without sufficient specificity.

[Technical report, p. 61](Technical_Report.pdf).

**Camera — selected actor**

[![Camera — selected actor](visuals/03-camera-uncertainty-case-3.jpg)](visuals/03-camera-uncertainty-case-3.jpg)

**Matching uncertainty region** — **Region result:** nominal path was 9.53 m away at its closest point, yet the region intersects and produces a potential flag while the reference proxy is negative.

[![Matching uncertainty region](visuals/walkthroughs/case-03-region.png)](visuals/walkthroughs/case-03-region.png)

## 4. Coverage versus region size

Read coverage and area together at each prediction horizon. Expanding a region can include more reference futures while becoming less informative. A coverage percentage is meaningful only for its defined horizon and cohort; it is not a collision probability.

[Technical report, p. 25](Technical_Report.pdf).

![Horizon coverage and area tradeoff](visuals/04-horizon-coverage-and-area-tradeoff.jpg)

## Additional uncertainty examples

### Camera context — clear within envelope

The cyan box identifies the selected observed actor. The saved case is a reference-negative example, not a collision prediction.

[![Camera context — clear within envelope](visuals/expanded/01-camera-uncertainty-cases/case-04-camera-overlay-118920fa.jpg)](visuals/expanded/01-camera-uncertainty-cases/case-04-camera-overlay-118920fa.jpg)

### Corresponding ground-plane uncertainty region

The matched case places the actor and its predicted region into a top-down metric coordinate frame. The decision is based on region geometry, not a verified collision label.

[![Corresponding ground-plane uncertainty region](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-case-04-4c77b0ca.jpg)](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-case-04-4c77b0ca.jpg)

### Three ground-plane examples

Compare reference-proxy conflict, potential conflict and clear cases using predicted and reference geometry. These are research proxy decisions.

[![Three ground-plane examples](visuals/expanded/02-uncertainty-evidence-and-diagrams/8e-real-data-bev-examples-5c2d3b9c.jpg)](visuals/expanded/02-uncertainty-evidence-and-diagrams/8e-real-data-bev-examples-5c2d3b9c.jpg)

### Ellipse geometry explained

Illustrative diagram: a circumscribed circle may intersect an assumed disk even when the exact ellipse does not. The region’s shape matters.

[![Ellipse geometry explained](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-ellipse-geometry-354a817e.jpg)](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-ellipse-geometry-354a817e.jpg)

### Pointwise versus joint coverage explained

Illustrative diagram: covering five of six individual steps still fails simultaneous coverage for the whole trajectory. Joint coverage requires every evaluated step to be inside.

[![Pointwise versus joint coverage explained](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-pointwise-vs-joint-0e24abea.jpg)](visuals/expanded/02-uncertainty-evidence-and-diagrams/8h-pointwise-vs-joint-0e24abea.jpg)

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

