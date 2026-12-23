# Phase 08 study guide — Forecast uncertainty, ellipses and geometric risk

**Target study time: 25 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (3 min)

Understand predictive uncertainty, why an ellipse captures direction-dependent errors, how to check membership and coverage, and why a geometric conflict flag is not a calibrated collision probability.

A deterministic trajectory gives one predicted center per future time. Real error can differ with horizon, anchor quality, observation history and motion regime. Phase 8 compares geometric regions around predictions. Distinguish uncertainty from error: uncertainty characterizes a distribution or region before the future outcome is seen; error is realized afterward.

## Math of ellipses (7 min)

Let $\hat{\mathbf p}_k$ be a predicted position, and $B_k$ a symmetric positive definite base shape matrix in m². For a positive scale $q$,

$$\mathcal E_k=\{\mathbf p:(\mathbf p-\hat{\mathbf p}_k)^\top B_k^{-1}(\mathbf p-\hat{\mathbf p}_k)\le q^2\}.$$

If $B=V\Lambda V^\top$, where $\Lambda=\mathrm{diag}(\lambda_1,\lambda_2)$, ellipse axes have lengths $q\sqrt{\lambda_i}$; eigenvectors give orientation. A circle uses equal eigenvalues; directional uncertainty is represented by unequal eigenvalues.

An already scaled shape $S=q^2 B$ gives equivalent membership

$$\mathbf e^\top S^{-1}\mathbf e\le1,$$

where $\mathbf e=\mathbf p^*-\hat{\mathbf p}$. Note the two equivalent forms with square roots:

$$\sqrt{\mathbf e^\top B^{-1}\mathbf e}\le q\quad\Leftrightarrow\quad\sqrt{\mathbf e^\top S^{-1}\mathbf e}\le1.$$

Do not compare the scaled score to $q$ again. That would apply the scale twice and expand the supposed region. Phase 9 discovered exactly this logical error in a separate transfer evaluator, not evidence that all Phase 8 scoring was wrong.

$$A=\pi q^2\sqrt{\det B}=\pi\sqrt{\det S}.$$

Area is a sharpness measure: smaller regions can be informative if coverage remains acceptable. A huge region obtains high coverage trivially but gives little actionable specificity. In a calibrated Gaussian 2D model, a chi-square quantile can define a probability-content ellipse; this depends on correct distribution and covariance. Empirical quantile calibration instead fits a scale from held-out error scores. Neither is automatically calibrated in new domains.

**Worked example:** $B=\mathrm{diag}(4,1)$ m², $q=2$. Semi-axes=4 m and 2 m; area=$8\pi\approx25.13$ m². The scaled $S=\mathrm{diag}(16,4)$. Reference error $(3,1)$ m yields $d_S^2=9/16+1/4=0.8125\le1$, hence covered. Error $(5,0)$ yields $25/16=1.5625>1$, not covered. If the evaluator incorrectly compares its square-root score 1.25 to $q=2$, it accepts that point even though it is visibly outside the saved region.

## Coverage, calibration and risk (7 min)

For eligible evaluation units $i$ and future steps $k$:

$$C_k=\frac1N\sum_i\mathbf1[\mathbf p^*_{ik}\in\mathcal E_{ik}],$$
$$C_{joint}=\frac1N\sum_i\mathbf1[\mathbf p^*_{ik}\in\mathcal E_{ik}\ \forall k].$$

Joint coverage requires every step within the corresponding ellipse. It is usually lower than marginal coverage because a single miss fails the entire window. Conditional coverage (motion regime, range, anchor quality, horizon) can reveal uneven error support. Correlated points/logs require cluster-aware interpretation. If target support is missing, the window should not be marked as a success.

The approximate covariance propagation $P^-=FPF^\top+Q$ from Phase 4 provides intuition: longer horizons and velocity uncertainty enlarge regions. But a filter covariance derived from a misspecified process model is not proof of calibrated forecast uncertainty. Empirical errors, scale fitting and genuinely held-out coverage checks are needed.

A geometric conflict test intersects an estimated actor region or forecast envelope with a target footprint/disk at matched time. The geometry might produce a binary warning flag. Precision/recall must compare to the explicitly supported reference conflict definition. A disk is a proxy for a true footprint, and time alignment and localization matter. High coverage does not imply low false alarms, reliable motion, or collision frequency.

**Example:** assume a predicted circular region intersects 80 true conflicts and 160 non-conflicts, misses 20 conflicts, and correctly rejects 740 non-conflicts. TP=80, FP=160, FN=20, TN=740. Recall=80%, precision=33.3%, false-positive rate=160/(160+740)=17.8%. These are rates for the reference-defined geometric flags, not crash probabilities. Expanding the region can increase TP and FP simultaneously.

## What DriveScene established (5 min)

Phase 11 AB07 matched 7,892 eligible actor windows across 14 logs. Joint coverage for fixed circle versus conditioned propagated ellipse was **94.54% → 93.03%**, a decline of about 1.51 pp. Shape and conditioning changed together; cannot isolate one mechanism. Report area/sharpness alongside coverage, and inspect regimes. Keep uncertainty as research geometry rather than a calibrated risk module.

Phase 9 later corrected a membership evaluator using the already-scaled shape matrix. Historical corrected joint coverages were **85.97% original holdout, 86.77% fresh original, 97.26% fresh adapted**; old 100% values are superseded for that evaluator. This was an evaluator correction, not new training or calibration. Phase 11 preserves that distinction. Coverage and area alone do not establish probability or safety.

## Retrieval practice (3 min)

1. What are the units of $B,S$ and the quadratic membership score?
2. For $S=\mathrm{diag}(9,1)$ and error $(2,0)$ m, is the point inside?
3. What is the area of that ellipse?
4. Why can 95% coverage be a poor uncertainty estimator?
5. If a 3-step window is covered at steps 1 and 3 but not 2, does it count as joint coverage?
6. Explain why an already-scaled ellipse must use a unit threshold.
7. Why can't a geometric false-positive rate be called probability of a collision?

### Answers

1. Matrices are m²; the quadratic score is dimensionless.
2. Yes: $4/9<1$.
3. $3\pi$ m².
4. The region could be excessively large, under-cover a critical subgroup, or be evaluated on exposed/biased support.
5. No.
6. $S=q^2B$ already incorporates the scale; comparing to $q$ again changes the region.
7. The reference is a geometric predicate on available support, not independently observed physical collision outcomes.

### Evidence navigation

- [Report pp. 6–12](Technical_Report.pdf#page=6): uncertainty construction and quantiles.
- [Report pp. 22–25](Technical_Report.pdf#page=22): shape, area and joint coverage.
- [Report pp. 35–49](Technical_Report.pdf#page=35): ellipse performance and coverage.
- [Phase 11 pp. 21–22](../phase-11/Technical_Report.pdf#page=21): uncertainty comparison.
- [Phase 11 pp. 27–28](../phase-11/Technical_Report.pdf#page=27): corrected membership derivation.
- [AB07 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
