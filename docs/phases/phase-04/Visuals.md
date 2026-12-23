# Phase 4 — Temporal object tracking: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 4 concept illustration: Temporal object tracking">

*Concept illustration — Matching persistent object IDs across past observations. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

**The goal:** detection tells us where a vehicle is in one camera frame. Tracking assigns an ID and preserves that identity as the vehicle moves across multiple frames. A new ID for the same vehicle is a tracking error, even if its box still looks correct.

**Color key:** green boxes with ID numbers are the tracker output; muted blue boxes are projected dataset annotation references used for evaluation. The blue reference is not a second tracker. The same numeric ID is meaningful within one tracker and sequence, not across different algorithms.

## 1. Follow one car through time

At a rainy intersection, the dark SUV is assigned **ID 9** by DS-Track-A. These three successive images come from the same saved sequence (scene 0806). Only the chosen car is highlighted so that the tracking behavior is easy to see. Saved matching records link ID 9 to the same annotated vehicle on all three frames.

**Frame 6 — track ID 9** — The same car has the same ID; tracker/reference box overlap is 96.3%.

[![Frame 6 — track ID 9](visuals/walkthroughs/timeline/01-frame-6.jpg)](visuals/walkthroughs/timeline/01-frame-6.jpg)

**Frame 7 — track ID 9** — The same car has the same ID; tracker/reference box overlap is 89.4%.

[![Frame 7 — track ID 9](visuals/walkthroughs/timeline/02-frame-7.jpg)](visuals/walkthroughs/timeline/02-frame-7.jpg)

**Frame 8 — track ID 9** — The same car has the same ID; tracker/reference box overlap is 87.3%.

[![Frame 8 — track ID 9](visuals/walkthroughs/timeline/03-frame-8.jpg)](visuals/walkthroughs/timeline/03-frame-8.jpg)

## What an identity failure looks like

Even in this higher-scoring scene, a different annotated vehicle was assigned IDs **5 → 3 → 1** in frames 9–11. The bounding boxes remain close to the car, but its identity changes. This is exactly why looking at a single detection image cannot tell us whether tracking succeeded.

[See the three full-size frames of the verified identity switch](gallery/identity-switch.md).

## 2. Compare three trackers on the same camera frame

DS-Track-C is the classical DriveScene tracker; BoT-SORT is an existing tracking baseline; DS-Track-A includes an appearance-based association and camera-motion candidate. All three receive the same saved scene observations. The three pictures in each comparison are **different algorithms on one moment**, not successive frames.

### Higher-scoring scene — scene 0806

Scene-level HOTA (a combined detection/association score) for DS-Track-C **46.7%**, BoT-SORT **45.0%**, DS-Track-A **52.4%**. These percentages are for the sequence, not the still.

**DS-Track-A — saved candidate result, frame 20**

[![DS-Track-A — saved candidate result, frame 20](visuals/walkthroughs/case-1/ds-track-a.jpg)](visuals/walkthroughs/case-1/ds-track-a.jpg)

[Compare all three algorithms at full size](gallery/tracker-case-1.md)

### Middle-scoring scene — scene 0008

Scene-level HOTA (a combined detection/association score) for DS-Track-C **31.3%**, BoT-SORT **27.2%**, DS-Track-A **34.8%**. These percentages are for the sequence, not the still.

**DS-Track-A — saved candidate result, frame 20**

[![DS-Track-A — saved candidate result, frame 20](visuals/walkthroughs/case-2/ds-track-a.jpg)](visuals/walkthroughs/case-2/ds-track-a.jpg)

[Compare all three algorithms at full size](gallery/tracker-case-2.md)

### Lower-scoring scene — scene 1054

Scene-level HOTA (a combined detection/association score) for DS-Track-C **8.5%**, BoT-SORT **9.9%**, DS-Track-A **10.3%**. These percentages are for the sequence, not the still.

**DS-Track-A — saved candidate result, frame 20**

[![DS-Track-A — saved candidate result, frame 20](visuals/walkthroughs/case-3/ds-track-a.jpg)](visuals/walkthroughs/case-3/ds-track-a.jpg)

[Compare all three algorithms at full size](gallery/tracker-case-3.md)

## 3. One car, two different cameras

In the verified same-actor example (scene 0021, frame 0), the silver car can be seen at the right-hand edge of the front camera and the left-hand side of the front-right camera. The highlighted boxes are accepted as the same physical actor: global ID **G1**, local ID **L1** in both views. Other tracks are gray here because the original renderer is focusing on this pair.

**Front camera — silver car at the right edge**

[![Front camera — silver car at the right edge](visuals/walkthroughs/cross-view/front.jpg)](visuals/walkthroughs/cross-view/front.jpg)

**Front-right camera — same silver car at the left**

[![Front-right camera — same silver car at the left](visuals/walkthroughs/cross-view/front-right.jpg)](visuals/walkthroughs/cross-view/front-right.jpg)

The verified pair demonstrates an overlap association, not a claim that every multi-camera handoff succeeds. The selected numerical results and full benchmark remain in the report.

[Rendering and saved-row provenance](visuals/walkthroughs/manifest.json)

## Original archived figures

The previously featured composite figures are unchanged: [Better tracking](visuals/01-better-tracking.jpg) · [Typical tracking](visuals/02-typical-tracking.jpg) · [Poor tracking](visuals/03-poor-tracking.jpg) · [Cross-view identity review](visuals/04-cross-view-identity-review.jpg).

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**99 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured tracker cases — part 1](gallery/01-measured-tracker-cases-01.md) | 24 |
| [Measured tracker cases — part 2](gallery/01-measured-tracker-cases-02.md) | 11 |
| [Tracking metrics and ablations — part 1](gallery/02-tracking-metrics-and-ablations-01.md) | 24 |
| [Tracking metrics and ablations — part 2](gallery/02-tracking-metrics-and-ablations-02.md) | 2 |
| [Tracking and association concepts](gallery/03-tracking-and-association-concepts.md) | 18 |
| [Dataset scale-up results](gallery/04-dataset-scale-up-results.md) | 20 |
