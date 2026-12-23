# Phase 5 — Persistent state: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 5 concept illustration: Persistent state">

*Concept illustration — Remembering the estimated state of an actor (a road user such as a vehicle, cyclist or pedestrian) during missed observations. The translucent cars denote remembered hypotheses, not new detections. Not an experimental output.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**The goal:** if a tracked car is not observed for a moment, the world model needs a way to remember where it might be without pretending it is still directly measured. Phase 5 keeps current observations separate from time-limited memory hypotheses.

**Color key:** cyan = currently observed actor box or ground point; magenta = remembered actor point (hypothesis, not current evidence); green = FREE evidence; yellow/amber = OCCUPIED surface evidence; dark gray = UNKNOWN. The top-down map is 80 m forward and 50 m wide. The ego vehicle is at the bottom center. The magenta layer is separate from occupancy and does not turn an area into occupied or free space.

**Illustrated reading guide** — simplified teaching example, not experimental evidence.

[![Illustrative map of free evidence, remembered actor hypotheses and unknown cells](visuals/phase05-sparse-map-guide.png)](visuals/phase05-sparse-map-guide.png)

## 1. Watch a track disappear and return

The following three camera frames and maps are reconstructed from the saved natural-observation run of scene 0132. The white ring on the map identifies **track ID 20**. The camera shows only current detections for that chosen actor, while the map preserves the actual saved actor layers and occupancy evidence. This is a one-measurement gap; the saved data do not establish why the detection was absent.

### Frame 28 — Observed

The camera contains a current box for ID 20. The map shows its cyan observed ground point.

**Camera — current measurement for ID 20**

[![Camera — current measurement for ID 20](visuals/walkthroughs/timeline/01-frame-28/camera.jpg)](visuals/walkthroughs/timeline/01-frame-28/camera.jpg)

**Top-down map — white ring identifies ID 20**

[![Top-down map — white ring identifies ID 20](visuals/walkthroughs/timeline/01-frame-28/bev.png)](visuals/walkthroughs/timeline/01-frame-28/bev.png)

### Frame 29 — Temporarily remembered

There is no current observed box for ID 20. Its remembered point remains on the map in magenta, aged 0.5 seconds.

**Camera — current measurement absent for ID 20**

[![Camera — current measurement absent for ID 20](visuals/walkthroughs/timeline/02-frame-29/camera.jpg)](visuals/walkthroughs/timeline/02-frame-29/camera.jpg)

**Top-down map — white ring identifies ID 20**

[![Top-down map — white ring identifies ID 20](visuals/walkthroughs/timeline/02-frame-29/bev.png)](visuals/walkthroughs/timeline/02-frame-29/bev.png)

### Frame 30 — Observed again

A current detection is linked to ID 20 again. The point becomes cyan and its memory age resets to zero.

**Camera — current measurement for ID 20**

[![Camera — current measurement for ID 20](visuals/walkthroughs/timeline/03-frame-30/camera.jpg)](visuals/walkthroughs/timeline/03-frame-30/camera.jpg)

**Top-down map — white ring identifies ID 20**

[![Top-down map — white ring identifies ID 20](visuals/walkthroughs/timeline/03-frame-30/bev.png)](visuals/walkthroughs/timeline/03-frame-30/bev.png)

This is the difference between tracking and memory. Phase 4 links the identity when a measurement exists; Phase 5 allows a separate hypothesis during a gap. A retained hypothesis is not a new measurement or a verified obstacle.

## 2. Compare three retention cohorts

The three scenes were originally selected by how much supported memory the learned policy retained compared with a fixed two-second policy across paired evaluation scenarios. They are not ranked by the attractiveness of a single frame.

### Stronger retention — scene-1010

Retained 15 of 15 supported emissions; no unsupported baseline emissions in this scene (reduction undefined). The displayed natural-observation frame 22 contains 0 current-point cells and 1 remembered-point cell.

**What the sparse map means:** the small green patch about 6–12 m ahead is supported FREE evidence, not the outline of a vehicle. The single magenta (pink) dot about 24 m ahead and left of the ego vehicle is a remembered actor location, not a current detection or confirmed occupied cell. The remaining dark-gray grid is UNKNOWN: the system has not established free or occupied evidence there. This is an evidence map, not a complete rendering of the street. The ego vehicle is at the bottom center, at 0 m forward.

**Current camera observations**

[![Current camera observations](visuals/walkthroughs/case-1/camera.jpg)](visuals/walkthroughs/case-1/camera.jpg)

**Corresponding top-down map**

[![Saved bird’s-eye-view map — retention case 1](visuals/walkthroughs/case-1/bev.png)](visuals/walkthroughs/case-1/bev.png)

[Open the corresponding saved top-down map and context](gallery/memory-case-1.md)

### Typical retention — scene-0132

Retained 247 of 251 supported emissions (98.4%); unsupported emissions fell from 268 to 174. The displayed natural-observation frame 36 contains 7 current-point cells and 9 remembered-point cells.

**Current camera observations**

[![Current camera observations](visuals/walkthroughs/case-2/camera.jpg)](visuals/walkthroughs/case-2/camera.jpg)

**Corresponding top-down map**

[![Saved bird’s-eye-view map — retention case 2](visuals/walkthroughs/case-2/bev.png)](visuals/walkthroughs/case-2/bev.png)

[Open the corresponding saved top-down map and context](gallery/memory-case-2.md)

### Weaker retention — scene-0047

Retained 25 of 36 supported emissions (69.4%); unsupported emissions fell from 9 to 3. The displayed natural-observation frame 15 contains 2 current-point cells and 3 remembered-point cells.

**Current camera observations**

[![Current camera observations](visuals/walkthroughs/case-3/camera.jpg)](visuals/walkthroughs/case-3/camera.jpg)

**Corresponding top-down map**

[![Saved bird’s-eye-view map — retention case 3](visuals/walkthroughs/case-3/bev.png)](visuals/walkthroughs/case-3/bev.png)

[Open the corresponding saved top-down map and context](gallery/memory-case-3.md)

## 3. Why there is a trade-off

Each dot in this plot is a held-out scene. Moving right means reducing unsupported hypotheses; moving up means preserving more supported hypotheses. The upper-right region is desirable, but some scenes lose useful memory when the gate becomes more selective. The lines are the research thresholds, not safety thresholds.

[![Scene-level supported retention versus unsupported reduction](visuals/04-scene-to-scene-variation.jpg)](visuals/04-scene-to-scene-variation.jpg)

[Saved-row and grid provenance](visuals/walkthroughs/manifest.json)

## Additional memory evaluation

### Retention across observation gaps

Compare held-out supported-gap coverage for different memory policies as nominal outage duration increases. This measures retained support, not certainty about an unobserved car.

[![Retention across observation gaps](visuals/expanded/02-measured-temporal-memory-plots/02-test-gap-coverage-38d61614.jpg)](visuals/expanded/02-measured-temporal-memory-plots/02-test-gap-coverage-38d61614.jpg)

### Composition of retained hypotheses

The stacked bars separate supported emissions from outside-projection, absent-annotation and unanchored categories. A policy should preserve useful memory without retaining unsupported hypotheses indefinitely.

[![Composition of retained hypotheses](visuals/expanded/02-measured-temporal-memory-plots/06-test-hypothesis-composition-43a7d780.jpg)](visuals/expanded/02-measured-temporal-memory-plots/06-test-hypothesis-composition-43a7d780.jpg)

## Original archived figures

The previously featured composite figures are unchanged: [Better temporal-state case](visuals/01-better-temporal-state-case.jpg) · [Typical temporal-state case](visuals/02-typical-temporal-state-case.jpg) · [Poor temporal-state case](visuals/03-poor-temporal-state-case.jpg) · [Scene-to-scene variation](visuals/04-scene-to-scene-variation.jpg).

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**64 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [Measured memory cases](gallery/01-measured-memory-cases.md) | 9 |
| [Measured temporal-memory plots](gallery/02-measured-temporal-memory-plots.md) | 11 |
| [Review figures — part 1](gallery/03-review-figures-01.md) | 24 |
| [Review figures — part 2](gallery/03-review-figures-02.md) | 4 |
| [Additional concepts and diagrams](gallery/04-additional-concepts-and-diagrams.md) | 16 |
