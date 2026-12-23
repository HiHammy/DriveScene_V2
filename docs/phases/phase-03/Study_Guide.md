# Phase 03 study guide — Occupancy evidence and temporal carry

**Target study time: 18 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (2 min)

Know the distinction between a depth-derived point cloud, an occupancy evidence grid and a true dense world map. Understand why UNKNOWN must be an explicit state for a camera-centric stack.

## Concepts and algorithms (6 min)

Start with calibrated pixels/metric points from Phase 2. Rasterize them onto a ground-plane or voxel grid in a named frame. A ray from the sensor to a supported return can suggest free space before the observed surface; the surface provides occupied evidence. Occluded areas behind returns are not observed.

- **Point evidence:** mark cells directly hit by samples. It can be very sparse, especially at range.
- **Surface evidence:** infer a bounded footprint or local support around measured points; can recover more occupied cells, but broad extrapolation creates false occupied cells and unsupported free claims.
- **UNKNOWN:** neither sufficient occupied nor free evidence. Unknown is not a third physical substance; it is an epistemic state.
- **FREE:** supported evidence that a cell is traversable/empty under the specific representation. It is not a guarantee of safety.
- **OCCUPIED:** supported surface/actor evidence under the reference contract.

Temporal carry tries to preserve useful past observations after aligning frames. If $T_{t\leftarrow t-1}$ maps prior ego-frame points into the current ego frame, transform the old evidence before combining. Unaligned carry places a static world at the wrong coordinates as the ego vehicle moves. Reserve a validity/age channel: an earlier observation is not necessarily a current one, particularly for moving actors.

A common probabilistic mapping formulation uses log odds:

$$\ell_t(c)=\ell_{t-1}(c)+\log\frac{p(c\mid z_t)}{1-p(c\mid z_t)}-\ell_0(c).$$

Here $c$ is a cell, $z_t$ the measurement, and $\ell=\log(p/(1-p))$. This is Bayesian intuition for accumulating evidence under assumptions such as conditional independence; DriveScene's research representation should **not** be described as a fully calibrated probabilistic map. Correlated frames and reference sparsity break simplistic independence assumptions.

## Metrics and worked example (5 min)

Use explicit support masks. Let $O_r$ denote cells with eligible occupied reference, $F_r$ reference-supported free, and $U_r$ unknown reference. Then

$$R_{OCC}=\frac{|\hat O\cap O_r|}{|O_r|},\quad
F_{FREE}=\frac{|\hat F\cap O_r|}{|O_r|},\quad
R_{FREE}=\frac{|\hat F\cap F_r|}{|F_r|}.$$

These denominators are important: false-FREE here is the fraction of *supported occupied reference* predicted free, not a fraction of all predicted FREE cells. Do not count UNKNOWN reference as free or correct prediction. A false-OCC rate similarly asks how much supported free reference was marked occupied.

**Illustrative example:** $|O_r|=100$: predicted 30 OCC, 10 FREE, 60 UNKNOWN. OCC recall =30%, false-FREE=10%. If a guard turns those 10 FREE into UNKNOWN, occupied recall is still 30%, false-FREE falls to zero, and UNKNOWN rises. Thus a guard can reduce one dangerous error without recovering actual occupancy or improving navigation coverage.

**Coordinate exercise:** a static pole is 10 m ahead in the old ego frame. Ego moves forward 2 m with no rotation. The pole belongs at 8 m ahead in the current frame. Directly copying its old occupied cell creates a 2 m spatial error.

## What DriveScene established (2 min)

AB02 on matched reference-supported frames (146 scene clusters; 1,849,940 occupied-reference cells) showed point → surface occupied recall **0.474% → 23.096%**. This is a large relative improvement, but low absolute recall and a false-occupied trade-off remain. Spatial coverage must be balanced against incorrect certainty. Keep the representation as research evidence, not full dense occupancy truth. The replay also examined alignment and temporal carry; neither supplies evidence in every cell.

The Phase 9 simulation study later exposed large geometry failures and showed that false-FREE cannot be solved simply by declaring more cells free. This directly connects the Phase 3 design to later system-level safety limitations.

## Retrieval practice (3 min)

1. Why should a ray behind an opaque obstacle be UNKNOWN?
2. In the example, what changes if 10 UNKNOWN cells become correct OCC?
3. Why is 99% cell accuracy on a mostly empty grid potentially meaningless?
4. Explain why temporal fusion must align coordinate frames and account for motion.
5. Does a low false-FREE value prove that a useful free-space map exists?

### Answers

1. There is no direct measurement behind the obstacle; unobserved is not empty.
2. OCC recall rises to 40%; false-FREE stays 10%. UNKNOWN falls to 50%.
3. Dominant classes or unsupported cells can mask missing actors; evaluate per-class supported denominators.
4. Ego motion changes the sensor frame; dynamic actor positions change even in world coordinates. Carry introduces stale evidence.
5. No. A map declaring everything UNKNOWN could score zero false-FREE while providing no usable free-space coverage.

### Evidence navigation

- [Report pp. 7–10](Technical_Report.pdf#page=7): evidence representation and surface support.
- [Report pp. 11–15](Technical_Report.pdf#page=11): UNKNOWN/FREE/OCCUPIED, ego motion, reference semantics.
- [Report pp. 18–23](Technical_Report.pdf#page=18): false-FREE and occupied results.
- [Phase 11 pp. 13–15](../phase-11/Technical_Report.pdf#page=13): matched surface and carry analysis.
- [AB02 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
