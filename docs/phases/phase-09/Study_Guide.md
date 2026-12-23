# Phase 09 study guide — Simulation transfer, domain shift and evidence-driven failure analysis

**Target study time: 25 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (3 min)

Understand why we used CARLA after nuScenes, what frozen transfer experiments isolate, why detector/depth/occupancy/forecast metrics can disagree, and why the adaptation was rejected despite favorable individual results.

A simulator offers controlled scenarios with camera/pose/depth/reference data. It can generate rare stress conditions and expose failure mechanisms. But its renderings, sensor models, traffic and labels differ from real driving; success in simulation is not a road safety qualification.

## Experimental design (6 min)

- **Development vs frozen confirmation:** choose model/candidate/settings on development; evaluate on untouched planned cohorts. Keep failures and unsupported episodes; don't rerun the hard cases simply to improve support.
- **Domain shift:** the distribution of appearance, geometry, event timing, object size and sensor characteristics changes. A pretrained detector can fail on a simulated guardrail or camera view even if the geometry pipeline is unchanged. Reference eligibility describes which actors/cells can actually be scored.
- **Oracle diagnostic:** substitute exceptionally good reference information (e.g., rendered oracle depth or true anchor) to bound a potential failure mechanism. Oracle input is deliberately unavailable at deployment; it is a diagnosis, not a proposed deployable predictor.
- **Ablation:** compare candidates with the same frozen support and inputs except the named change (or acknowledge a bundle). Match frame/episode keys and compare supported denominators. Keep sensitivity tests separate from predeclared promotion conditions.

Phase 9 included simulator setup/event support, detection and spatial transfer, tracking, velocity/forecast transfer, uncertainty, fresh adaptation and visibility guard. Original 80 holdout episodes and fresh 80 confirmation episodes were collected; fresh sensor-integrity passed 80/80, but only 70/80 had event support. A supported-pair analysis and complete-cohort accounting answer different questions.

## Mechanics and mathematics (8 min)

Depth MAE and RMSE from Phase 2 can diverge with tails. Phase 3 occupancy is sparse-reference conditioned. For occupied reference $O_r$,

$$\mathrm{falseFREE}=\frac{|\hat F\cap O_r|}{|O_r|}.$$

The visibility/clearance veto changes selected FREE cells to UNKNOWN, not to OCC. Its role is to withdraw unsupported certainty; it does not positively recover an actor. A candidate must satisfy frozen acceptance on harmful errors and coverage, not only improve one percentage.

**Worked AB08:** fresh adapted geometry before guard had false-FREE $0.1813246867$ (18.1325%); clearance guard $0.1055085981$ (10.5509%). The difference is −7.5816 percentage points. Relative reduction = $(0.1813-0.1055)/0.1813\approx41.8\%$. Frozen maximum was 2%, so 10.55% fails. The combined guard achieved ~9.00%, also fails. Do not promote the best post-hoc combination from consumed confirmation data.

Metric trajectory error identity:

$$\hat p_k-p_k^*=(\hat p_0-p_0^*)+[(\hat p_k-\hat p_0)-(p_k^*-p_0^*)].$$

A depth correction may substantially improve initial localization but leave actual displacement prediction unchanged or slightly worse. Conversely, a wrong anchor and wrong dynamics may cancel. Report absolute ADE/FDE, displacement ADE/FDE, anchor error and matched support. Example from fresh CV-KF: absolute ADE **13.076 → 3.482 m** with adaptation; displacement ADE **1.481 → 1.511 m**, anchor MAE **13.615 → 3.156 m**. The large absolute gain was consistent with improved localization, not improved kinematic displacement.

Uncertainty membership check: if saved $S=q^2B$ already scales the ellipse, then $\sqrt{e^\top S^{-1}e}\le1$ is correct. Using $\le q$ again expands membership. For $B=\mathrm{diag}(1,1)$, $q=2$, saved circle radius 2 m. A 3 m error has scaled score=1.5; a wrong threshold 2 accepts it outside the saved circle. A mathematical evaluator can fail even when its input model is unchanged; fix the evaluation and preserve original outputs.

## Results and decision (5 min)

Fresh adapted pooled depth MAE improved **6.963 → 5.485 m**, but RMSE worsened **10.185 → 12.039 m** and 60–80 m depth MAE worsened **10.153 → 24.702 m**. Pooled averages hide range regressions. FREE and OCC recall rose, but false-FREE also increased **6.47 → 18.13%**. The clearance and shadow guards did not pass the 2% criterion. Adaptation and guard therefore received no promotion.

Fresh tracking remained exactly identical between original/adapted geometry for the image-space tracker; depth adaptation did not change the frozen detector or image-space association. This distinction avoids crediting a module for changes it could not cause. Under missing-history perturbations, surviving supported-window error and coverage attrition were both reported: losing hard windows can make conditional averages deceptively favorable.

Corrected Phase 9 uncertainty adapted coverage=97.26%, but this does not imply safe motion, and the geometric risk proxy had increased false alarms. No new calibration or retuning followed the consumed fresh set. Exact case panels and logs remain available; the 14 cross-phase unavailable historical visual cases were not fabricated.

## Retrieval practice (3 min)

1. What is the purpose of an oracle experiment? Why isn't it a deployable model?
2. A candidate improves average depth but doubles far MAE. Why must we avoid selecting it on pooled MAE alone?
3. Recompute the guard improvement in pp and compare to its 2% criterion.
4. Why could a tracking metric be identical after a large metric depth correction?
5. Explain support attrition versus conditional error under missing history.
6. Write correct ellipse membership for scaled $S$. What is wrong with applying $q$ again?

### Answers

1. Isolate/bound a contributing failure mechanism using reference information unavailable at runtime.
2. Population imbalance masks high-consequence errors; report range-specific support and frozen gates.
3. −7.58 pp; candidate remains 10.55%, above 2%, so fails.
4. Image-space detection/association inputs and variant may be unchanged.
5. Fewer valid targets remain; average over survivors is not performance on original population.
6. $\sqrt{e^\top S^{-1}e}\le1$; applying scale again tests a different, inflated region.

### Evidence navigation

- [Report pp. 9–16](Technical_Report.pdf#page=9): simulation and reference setup.
- [Report pp. 32–33](Technical_Report.pdf#page=32): occupancy and oracle evidence.
- [Report pp. 45–51](Technical_Report.pdf#page=45): motion/uncertainty and membership.
- [Report pp. 81–88](Technical_Report.pdf#page=81): false-FREE and clearance guard.
- [Report pp. 108–114](Technical_Report.pdf#page=108): stress/coverage correction.
- [Phase 11 pp. 23–28](../phase-11/Technical_Report.pdf#page=23): cross-domain geometry and evaluator correction.
- [Phase 9 scientific disposition](../../V2/phase9_scientific_disposition.md) and [AB08 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
