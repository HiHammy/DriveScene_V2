# Phase 05 study guide — Persistence, missing observations and state memory

**Target study time: 15 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (2 min)

Explain why an actor can remain in a persistent state even after losing a detector measurement, while keeping uncertainty and age explicit. Distinguish genuine observations, hypotheses, and reference-based evaluation.

## Concepts and algorithm (5 min)

A missed observation is not evidence of disappearance. In driving video, a vehicle may become partially occluded, leave the field of view, be missed by detection, or change apparent scale. Phase 4 predicts track states; Phase 5 examines how long to retain state and evidence after observations are missing.

Define the last genuine measurement timestamp $t_{last}$. State age is $\tau(t)=t-t_{last}$. A simple time-to-live (TTL) rule is

$$h(t)=\mathbf1[\tau(t)\le T_{TTL}].$$

This says a hypothesis remains eligible, not that it is still physically present. A new valid matched measurement resets age, a prediction does not. In particular, don't refresh last measurement time when a Kalman prediction is generated or a cached state is held. That would make memory permanent by accident.

Track state should distinguish:
- observed now (genuine detection and accepted association);
- predicted/hypothesized (no fresh accepted detection, valid until expiry);
- expired/unsupported (no longer retained by policy).

For metric occupancy, stale free or occupied evidence may also need separate age, ego alignment and actor-motion handling. A hypothesis can inform later recovery without being reported as a current confirmed observation.

A sensible memory policy balances recovery, computational/storage load, association ambiguity and incorrect carry. Increasing TTL may increase coverage of annotated natural gaps while also increasing unsupported hypotheses. Reference absence is ambiguous: it may be annotation unavailability, occlusion or actual disappearance. Do not call every unsupported retained hypothesis a real ghost.

## Mathematics and worked example (4 min)

Suppose a detector runs nominally at 4 Hz (interval 0.25 s). A track was last observed at $t=1.0$ s, then misses four scheduled measurements at 1.25, 1.50, 1.75, 2.0 s. With TTL=0.75 s and inclusive $\le$, it is retained at 1.75 s but expired at 2.0 s; with TTL=1.25 s it is eligible at 2 s. Both are hypotheses during the gap.

For a constant-velocity covariance, propagation over a gap $P^-=FPF^\top+Q$ allows position variance to grow with accumulated velocity uncertainty. If $P_{pp}=1$ m², $P_{vv}=4$ m²/s², covariance initially zero and we neglect additional process noise, $P_{pp}(\Delta t)=1+4\Delta t^2$. After 0.5 s it is 2 m²; after 2 s, 17 m². This example is illustrative; a longer TTL does not create better position estimates automatically.

Supported coverage is the fraction of eligible reference gap opportunities with a retained hypothesis. It must be reported alongside unsupported retention burden and the matched denominator. Comparing cohorts with different eligible gaps can confound the effect.

## What DriveScene established (2 min)

Phase 11 AB04 varied the recorded TTL settings on the same reference-supported natural gaps across five recording logs (233 opportunities). Supported coverage rose **69.53% → 87.55%** (about +18.03 percentage points). But unsupported burden also rose. Retain the separation between observations and hypotheses; do not conclude the longer horizon is universally optimal. This is a retrospective matched contrast on the documented opportunity support, not calibrated probability of existence.

The architecture implication is explicit flags/timestamps for downstream velocity/forecasting. Forecast training windows should not quietly treat a propagated point as an independent genuine measurement.

## Retrieval practice (2 min)

1. Why must TTL age depend on the last genuine observation rather than last state update?
2. With last measurement at 3 s and TTL=1 s, is a hypothesis eligible at 4 s under the inclusive rule? At 4.01 s?
3. Why can a longer TTL improve supported coverage but create a worse operational trade-off?
4. What happens to positional uncertainty after a long gap?
5. Why is an unannotated retained object not automatically a verified false-positive actor?

### Answers

1. Prediction/cache updates are not actual sensor evidence; resetting age would prevent meaningful expiry.
2. Yes at 4 s, no at 4.01 s.
3. More true temporarily missed actors can be retained, but stale states increase ambiguity and unsupported carry.
4. It normally grows with model and velocity uncertainty.
5. Annotation presence is conditional; independent physical truth is not established.

### Evidence navigation

- [Report pp. 7–12](Technical_Report.pdf#page=7): hypothesis states and TTL.
- [Report pp. 17–22](Technical_Report.pdf#page=17): observed versus persistent state.
- [Report pp. 35–38](Technical_Report.pdf#page=35): unsupported retention and horizon.
- [Report pp. 75–81](Technical_Report.pdf#page=75): case context and TTL.
- [Phase 11 pp. 16–18](../phase-11/Technical_Report.pdf#page=16): AB04 discussion.
- [AB04 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
