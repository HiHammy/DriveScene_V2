# Phase 4 — Tracking and association concepts

[Back to phase gallery](../Visuals.md) · [All phases](../../../../VISUALS.md)

Archived evidence. Every image is separately clickable; filenames/IDs follow the original analysis. These are selected viewing copies, not newly measured results.

**Reading this collection:** Follow the measurement, predicted track and association rule. A gate rejects implausible matches; a successful match is still only an identity hypothesis. Open any image for the larger viewing copy. Captions distinguish archived evidence from interpretation; selected cases do not estimate failure frequency.

### 01 roadmap

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** All twelve phases.

[![01 roadmap](../visuals/expanded/03-tracking-and-association-concepts/01-roadmap-45aead8c.jpg)](../visuals/expanded/03-tracking-and-association-concepts/01-roadmap-45aead8c.jpg)

### 03 hybrid hypothesis

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Original architecture hypothesis.

[![03 hybrid hypothesis](../visuals/expanded/03-tracking-and-association-concepts/03-hybrid-hypothesis-acf8dc63.jpg)](../visuals/expanded/03-tracking-and-association-concepts/03-hybrid-hypothesis-acf8dc63.jpg)

### 05 projected reference

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Camera calibration and ego-pose transformation.

[![05 projected reference](../visuals/expanded/03-tracking-and-association-concepts/05-projected-reference-5561742d.jpg)](../visuals/expanded/03-tracking-and-association-concepts/05-projected-reference-5561742d.jpg)

### 06 iou overlap

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** 100 x 65 boxes, shift 30 px.

[![06 iou overlap](../visuals/expanded/03-tracking-and-association-concepts/06-iou-overlap-dcb574d2.jpg)](../visuals/expanded/03-tracking-and-association-concepts/06-iou-overlap-dcb574d2.jpg)

### 08 metric relationship

Read the stated tracking metric: detection coverage and identity continuity measure different things. Compare on the same evaluated scene set. **Archived context:** LocA separately measures localization.

[![08 metric relationship](../visuals/expanded/03-tracking-and-association-concepts/08-metric-relationship-beab5556.jpg)](../visuals/expanded/03-tracking-and-association-concepts/08-metric-relationship-beab5556.jpg)

### 10 custom tracker loop

Follow actor IDs and positions across the sequence, not just the boxes within one still. A still cannot establish the switch rate. **Archived context:** Retained state feeds the next frame.

[![10 custom tracker loop](../visuals/expanded/03-tracking-and-association-concepts/10-custom-tracker-loop-c98bb1d1.jpg)](../visuals/expanded/03-tracking-and-association-concepts/10-custom-tracker-loop-c98bb1d1.jpg)

### 12 kalman update

Follow the measurement, predicted track and association rule. A gate rejects implausible matches; a successful match is still only an identity hypothesis. **Archived context:** Prior mean 4 variance 4, measurement 7 variance 4.

[![12 kalman update](../visuals/expanded/03-tracking-and-association-concepts/12-kalman-update-0ec4ca85.jpg)](../visuals/expanded/03-tracking-and-association-concepts/12-kalman-update-0ec4ca85.jpg)

### 14 assignment matrix

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Synthetic association example.

[![14 assignment matrix](../visuals/expanded/03-tracking-and-association-concepts/14-assignment-matrix-3f41b373.jpg)](../visuals/expanded/03-tracking-and-association-concepts/14-assignment-matrix-3f41b373.jpg)

### 16 metric backprojection

Read the stated tracking metric: detection coverage and identity continuity measure different things. Compare on the same evaluated scene set. **Archived context:** Point is not necessarily object centroid.

[![16 metric backprojection](../visuals/expanded/03-tracking-and-association-concepts/16-metric-backprojection-b8f729ab.jpg)](../visuals/expanded/03-tracking-and-association-concepts/16-metric-backprojection-b8f729ab.jpg)

### 17 surface vs center

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Different measurement targets.

[![17 surface vs center](../visuals/expanded/03-tracking-and-association-concepts/17-surface-vs-center-a2333664.jpg)](../visuals/expanded/03-tracking-and-association-concepts/17-surface-vs-center-a2333664.jpg)

### 19 appearance embedding

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Pretrained backbone remained frozen.

[![19 appearance embedding](../visuals/expanded/03-tracking-and-association-concepts/19-appearance-embedding-89fe2cf6.jpg)](../visuals/expanded/03-tracking-and-association-concepts/19-appearance-embedding-89fe2cf6.jpg)

### 21 overfitting schematic

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Synthetic schematic, not actual loss data.

[![21 overfitting schematic](../visuals/expanded/03-tracking-and-association-concepts/21-overfitting-schematic-b8b2bdf2.jpg)](../visuals/expanded/03-tracking-and-association-concepts/21-overfitting-schematic-b8b2bdf2.jpg)

### 23 camera cadence

Follow actor IDs and positions across the sequence, not just the boxes within one still. A still cannot establish the switch rate. **Archived context:** Same annotated keyframes plus intermediate images.

[![23 camera cadence](../visuals/expanded/03-tracking-and-association-concepts/23-camera-cadence-2891913a.jpg)](../visuals/expanded/03-tracking-and-association-concepts/23-camera-cadence-2891913a.jpg)

### 25 gmc pipeline

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Image-space compensation, not full physical ego-motion.

[![25 gmc pipeline](../visuals/expanded/03-tracking-and-association-concepts/25-gmc-pipeline-f6b34999.jpg)](../visuals/expanded/03-tracking-and-association-concepts/25-gmc-pipeline-f6b34999.jpg)

### 27 front front right shared actor

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** User-favored shared actor illustration.

[![27 front front right shared actor](../visuals/expanded/03-tracking-and-association-concepts/27-front-front-right-shared-actor-b085375c.jpg)](../visuals/expanded/03-tracking-and-association-concepts/27-front-front-right-shared-actor-b085375c.jpg)

### 28 local global identity

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Local IDs linked to shared global ID.

[![28 local global identity](../visuals/expanded/03-tracking-and-association-concepts/28-local-global-identity-a7c2f49d.jpg)](../visuals/expanded/03-tracking-and-association-concepts/28-local-global-identity-a7c2f49d.jpg)

### 30 temporal handoff

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Dormant identity across a gap.

[![30 temporal handoff](../visuals/expanded/03-tracking-and-association-concepts/30-temporal-handoff-3925b380.jpg)](../visuals/expanded/03-tracking-and-association-concepts/30-temporal-handoff-3925b380.jpg)

### 32 phase5 integration

Use the diagram to follow the information flow or model logic. It explains the method rather than independently measuring performance. **Archived context:** Future integration.

[![32 phase5 integration](../visuals/expanded/03-tracking-and-association-concepts/32-phase5-integration-cdaca4af.jpg)](../visuals/expanded/03-tracking-and-association-concepts/32-phase5-integration-cdaca4af.jpg)

