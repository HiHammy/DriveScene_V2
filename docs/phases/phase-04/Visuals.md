# Phase 4 — Temporal object tracking: visual gallery

[Phase guide](README.md) · [All visual galleries](../../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 4 adds temporal association: the aim is to preserve the same actor identity across observations and camera views. A detection box describes where an actor is now; an ID links it to past observations. The selected cases illustrate association quality, not simply whether boxes look plausible.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. A higher-quality tracking example

Scene 0806 is selected from the better-performing tracking cohort. Follow actor identifiers and their associated positions; the same identity should persist across observations. The frame is a useful snapshot, but the full sequence and identity metrics establish temporally consistent tracking.

![Better tracking](visuals/01-better-tracking.jpg)

## 2. A representative tracking example

Scene 0008 is a typical case. Notice that actors may be visible in the current frame while the harder problem is linking those observations to existing IDs across time. Compare the associated video and metric collections for missed links, switches and fragmentation.

![Typical tracking](visuals/02-typical-tracking.jpg)

## 3. A weaker tracking example

Scene 1054 belongs to the poorer tracking cohort. Look for breaks or inconsistencies in identity continuity, especially around crowded or interrupted observations; do not infer a specific switch just from a single box. The scene selection is based on saved tracking evaluation, not appearance.

![Poor tracking](visuals/03-poor-tracking.jpg)

## 4. Checking identity across camera views

Scene 0021 provides a verified same-identity cross-view example. The goal is to associate projections of the same physical actor rather than creating duplicate tracks from overlapping views. One verified correspondence does not establish complete multi-camera association performance.

![Cross-view identity review](visuals/04-cross-view-identity-review.jpg)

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

