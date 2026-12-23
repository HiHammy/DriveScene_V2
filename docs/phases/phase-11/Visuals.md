# Phase 11 — Cross-phase evidence synthesis: visual gallery

<img src="visuals/concept-cover.jpg" width="832" alt="Phase 11 concept illustration: Cross-phase evidence synthesis">

*Concept illustration — Illustrates experimental comparison and evidence review. The stylized plots are not numerical project results.*


[Phase guide](README.md) · [All visual galleries](../../VISUALS.md) · [Technical report](Technical_Report.pdf)

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

Actual archived figures, selected for quick inspection. They are illustrative cases, not independent performance estimates. Original files remain in the Windows science archive.

## How to read this gallery

Phase 11 consolidates and audits evidence from the earlier phases, rather than treating every recovered figure as a new experiment. The cases identify where errors entered the pipeline and what controlled numerical interventions can establish. Historical examples are purpose-selected; they cannot establish incident frequency or a safety rate.

The featured examples below are the recommended starting point. The expanded collections contain additional archived visual evidence, including diagrams, plots and additional cases.

## 1. A recovered Phase 3 false-free case

Left = saved predicted occupancy grid; middle = sparse reference grid. Gray means unknown, green free, red occupied, and purple cells in the predicted map are false FREE. In R001, all 20 supported occupied reference cells were called FREE. A numerical repeated-FREE intervention removed those 20 false-free cells, but also reduced supported-free true positives from 94 to zero. It illustrates the cost of a conservative fix, not a proven upstream cause.

![Historical Phase 3 exact-case failure audit](visuals/01-historical-phase-3-exact-case-failure-audit.jpg)

## 2. A recovered Phase 7 anchor-versus-motion error

In saved case R027 / scene 0447, CV-HGB's three-second absolute ADE was 38.841 m; translating the saved forecast to the reference anchor reduced it to 0.431 m. The original anchor error was 38.436 m. This numerical intervention isolates a major contributor in that case, but a true anchor is unavailable to a deployed model and the result does not identify depth as the sole cause.

![Historical Phase 7 trajectory error review](visuals/02-historical-phase-7-trajectory-error-review.jpg)

## 3. A recovered Phase 9 identity-switch sequence

These adjacent CARLA frames are context for one archived switch. Follow which physical actor is assigned which track ID across the frames. Do not count each neighboring image as a separate incident; this is a temporal case review, not an error-frequency estimate.

![Historical Phase 9 identity-switch sequence](visuals/03-historical-phase-9-identity-switch-sequence.jpg)

## 4. What evidence exists across the project

The comparison matrix counts kinds of evidence by phase: historical contrasts, evaluator corrections and reference diagnostics. It measures audit coverage, not model quality. A phase with more archived comparisons is not inherently better than a phase with fewer.

![Cross-phase comparison coverage](visuals/04-cross-phase-comparison-coverage.jpg)

## Additional evidence-audit examples

### Historical velocity and closing-rate error

The retained camera keyframe and audit note identify a high-error case for investigation. The note describes possible causes rather than establishing a causal diagnosis.

[![Historical velocity and closing-rate error](visuals/expanded/04-historical-exact-case-review/m036-phase-6-velocity-or-closing-error-r021-p6-scene-0813-2f49a8c3.jpg)](visuals/expanded/04-historical-exact-case-review/m036-phase-6-velocity-or-closing-error-r021-p6-scene-0813-2f49a8c3.jpg)

### Historical trajectory-region miss

A retained Phase 8 case in which the complete reference trajectory was not inside the predicted region. The camera keyframe provides context for the audit.

[![Historical trajectory-region miss](visuals/expanded/04-historical-exact-case-review/m048-phase-8-trajectory-region-miss-r033-p8-scene-0332-e32997c7.jpg)](visuals/expanded/04-historical-exact-case-review/m048-phase-8-trajectory-region-miss-r033-p8-scene-0332-e32997c7.jpg)

### Unmatched eligible CARLA detection target

Compare the reference proxy box and frozen detector output in a case where an eligible target was not matched.

[![Unmatched eligible CARLA detection target](visuals/expanded/06-phase9-downstream-cases/m069-phase-9-unmatched-eligible-detection-target-5cdab315.jpg)](visuals/expanded/06-phase9-downstream-cases/m069-phase-9-unmatched-eligible-detection-target-5cdab315.jpg)

### Global motion compensation — accepted correspondence

Green lines visualize the high-consensus feature correspondences accepted by the geometric gate. Acceptance indicates internal support rather than verified physical ego-motion accuracy.

[![Global motion compensation — accepted correspondence](visuals/expanded/07-phase10-local-demonstrators/m074-phase-10-figure-06-gmc-high-consensus-accepted-b8cbf916.jpg)](visuals/expanded/07-phase10-local-demonstrators/m074-phase-10-figure-06-gmc-high-consensus-accepted-b8cbf916.jpg)

### Global motion compensation — rejected correspondence

Red lines visualize a low-consensus example rejected by the gate. The system does not treat an unreliable fit as a trustworthy correction.

[![Global motion compensation — rejected correspondence](visuals/expanded/07-phase10-local-demonstrators/m075-phase-10-figure-07-gmc-low-consensus-rejected-d1c568b9.jpg)](visuals/expanded/07-phase10-local-demonstrators/m075-phase-10-figure-07-gmc-low-consensus-rejected-d1c568b9.jpg)

### Corrected CARLA coverage across cohorts

The audit consolidates joint region-membership results across retained cohorts after correcting the evaluator. These cohorts overlap; coverage is not collision-risk probability.

[![Corrected CARLA coverage across cohorts](visuals/expanded/08-new-quantitative-research-figures/q027-carla-corrected-membership-cohorts-4d30352c.jpg)](visuals/expanded/08-new-quantitative-research-figures/q027-carla-corrected-membership-cohorts-4d30352c.jpg)

### Cadence versus quality-loss trade-off

The plot compares scoped timing savings with pooled agreement loss and the frozen two-percentage-point quality criterion.

[![Cadence versus quality-loss trade-off](visuals/expanded/08-new-quantitative-research-figures/q038-cadence-quality-latency-tradeoff-f3b91dfe.jpg)](visuals/expanded/08-new-quantitative-research-figures/q038-cadence-quality-latency-tradeoff-f3b91dfe.jpg)

## Video archive

Phase 11 is an evidence synthesis, not another live perception pipeline. See Phase 1–10 galleries for original run videos.

## Expanded figure collections

**127 separate archived figures** in the categorized collections below (some are the preview figures above). Click a collection and then any individual figure. The full-resolution originals remain in their phase archive.

| Collection | Figures |
|---|---:|
| [checkpoint quantitative](gallery/01-checkpoint-quantitative.md) | 17 |
| [phase1 original measured](gallery/02-phase1-original-measured.md) | 6 |
| [phase2 original measured](gallery/03-phase2-original-measured.md) | 6 |
| [historical exact case review](gallery/04-historical-exact-case-review.md) | 24 |
| [phase9 case plates](gallery/05-phase9-case-plates.md) | 15 |
| [phase9 downstream cases](gallery/06-phase9-downstream-cases.md) | 5 |
| [phase10 local demonstrators](gallery/07-phase10-local-demonstrators.md) | 11 |
| [New quantitative research figures — part 1](gallery/08-new-quantitative-research-figures-01.md) | 24 |
| [New quantitative research figures — part 2](gallery/08-new-quantitative-research-figures-02.md) | 19 |

