# Phase 9 — Simulation transfer: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 9 concept illustration: CARLA simulation transfer">

*Concept illustration — CARLA simulation concept: illustrates a merging actor (a road user, here a vehicle) and spatial occupancy evidence. This is not a simulator screenshot, measured occupancy map, or calibrated motion envelope.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 9 moves the pipeline into CARLA simulation, where reference geometry and motion can be measured directly within the simulator. The examples trace upstream geometry, map classification and downstream forecasting. The purpose is to compare variants and expose failures under controlled scenarios, not claim real-world driving readiness.

In the map comparisons, the camera image gives context and the maps compare alternative methods at the **same instant**. The reference proxy is built from simulator evidence and is used to score the candidates; it is not supplied to the original camera-only pipeline. Read the map legend before comparing free and occupied cells.

## 1. Lead-vehicle braking: inspect the four occupancy maps

The top photo is the simulator camera with detector boxes. Below it are four top-down maps of the same scene: original, adapted, adapted plus frozen shadow guard, and reference proxy. Green = FREE; orange = OCCUPIED; magenta = false FREE on positive actor-surface support. The original map recovers 0/31 supported actor cells; the adapted map recovers 9/31 but marks 17/31 falsely FREE. The guard reduces the latter to 7/31 while keeping 9/31 occupied recovery. This is a selected failure case, not an overall improvement claim.

[Technical report, p. 7](Technical_Report.pdf).

![CARLA lead-braking maps](visuals/01-carla-lead-braking-maps.jpg)

## 2. Cut-in: a case where the adaptation recovers evidence

CARLA frame 722 is an archived large-recovery case. Inspect the recovered occupied support relative to the reference and compare it against the other variants. The improvement explains why geometry adaptation was investigated, but this selected frame alone does not establish general cut-in robustness.

[Technical report, p. 95](Technical_Report.pdf).

![Cut-in recovery](visuals/02-cut-in-recovery.jpg)

## 3. Cut-in: recovery does not eliminate false-free errors

CARLA frame 578 is the archived false-free failure. Compare reference-supported occupied cells with the predicted FREE cells. This pairs deliberately with the recovery example: an adaptation can improve one scene and still leave important classification failures in another.

[Technical report, p. 97](Technical_Report.pdf).

![Cut-in false-free failure](visuals/03-cut-in-false-free-failure.jpg)

## 4. Weather: separating motion quality from the starting-position error

CARLA frame 698 reconstructs three-second paths on a common true reference anchor. That controlled anchoring removes initial-position differences, making the residual motion error easier to inspect. Absolute forecast error can involve cancellation between anchor and motion errors; using the reference anchor is diagnostic, not a deployable fix.

[Technical report, p. 48](Technical_Report.pdf).

![Weather forecast cancellation](visuals/04-weather-forecast-cancellation.jpg)

## Additional simulation and transfer evidence

### Controlled pedestrian-crossing scenario

A CARLA pilot reference overlay demonstrates the simulation setup. The marked geometry comes from the reference, not model inference.

[![Controlled pedestrian-crossing scenario](visuals/expanded/01-carla-simulations-and-downstream-results/9-12-pilot-pedestrian-crossing-b42e9950.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-12-pilot-pedestrian-crossing-b42e9950.jpg)

### Original holdout — occlusion

Compare the predicted evidence map and reference proxy in a scene containing an occluding vehicle.

[![Original holdout — occlusion](visuals/expanded/01-carla-simulations-and-downstream-results/9-16-original-holdout-occlusion-frame-567-a8258e48.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-16-original-holdout-occlusion-frame-567-a8258e48.jpg)

### Original holdout — adverse lighting

The night example shows missing predicted evidence relative to the reference proxy; a missing cell is not automatically free space.

[![Original holdout — adverse lighting](visuals/expanded/01-carla-simulations-and-downstream-results/9-18-original-holdout-weather-frame-860-2a1a2371.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-18-original-holdout-weather-frame-860-2a1a2371.jpg)

### Fresh holdout — remaining occlusion error

The multi-panel comparison shows a residual failure despite candidate corrections.

[![Fresh holdout — remaining occlusion error](visuals/expanded/01-carla-simulations-and-downstream-results/9-70-occlusion-frame-906-residual-failure-f1477405.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-70-occlusion-frame-906-residual-failure-f1477405.jpg)

### Fresh holdout — pedestrian case recovery

A contrasting case where the candidate recovers substantially more of the reference-proxy evidence.

[![Fresh holdout — pedestrian case recovery](visuals/expanded/01-carla-simulations-and-downstream-results/9-71-pedestrian-frame-768-large-recovery-1fb57bf2.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-71-pedestrian-frame-768-large-recovery-1fb57bf2.jpg)

### Depth versus occupancy trade-off

Each point is a matched scenario pair. Negative depth-MAE change indicates improvement; positive false-FREE change indicates more obstacle evidence incorrectly called free. Better depth does not guarantee better downstream occupancy.

[![Depth versus occupancy trade-off](visuals/expanded/01-carla-simulations-and-downstream-results/9-59-paired-depth-and-occupancy-tradeoff-9450ff83.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-59-paired-depth-and-occupancy-tradeoff-9450ff83.jpg)

### Corrected uncertainty coverage

Compare the archived and corrected region-membership evaluations. This is an evaluator correction, not a new model training result.

[![Corrected uncertainty coverage](visuals/expanded/01-carla-simulations-and-downstream-results/9-79-uncertainty-coverage-correction-53ea713a.jpg)](visuals/expanded/01-carla-simulations-and-downstream-results/9-79-uncertainty-coverage-correction-53ea713a.jpg)

## Annotated video

Watch the sequence to inspect how results change across frames. Treat this as a demonstration; the corresponding quantitative evaluation establishes the measured performance.

[Open or download the annotated MP4](visuals/annotated-demo.mp4). GitHub may require downloading for playback.

## Expanded figure collections

**99 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [CARLA simulations and downstream results — part 1](gallery/01-carla-simulations-and-downstream-results-01.md) | 24 |
| [CARLA simulations and downstream results — part 2](gallery/01-carla-simulations-and-downstream-results-02.md) | 24 |
| [CARLA simulations and downstream results — part 3](gallery/01-carla-simulations-and-downstream-results-03.md) | 24 |
| [CARLA simulations and downstream results — part 4](gallery/01-carla-simulations-and-downstream-results-04.md) | 24 |
| [CARLA simulations and downstream results — part 5](gallery/01-carla-simulations-and-downstream-results-05.md) | 3 |

