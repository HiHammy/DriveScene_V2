# Phase 11 study guide — Cross-phase evidence synthesis and research validation

**Target study time: 20 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

## Study objective (2 min)

Learn the difference between a large research archive and defensible evidence. Understand controlled comparisons, integrity hashes, conditional support, cluster-aware sensitivity, error propagation and the architecture decision register.

Phase 11 is not another model. It reconciles Phases 1–10, preserves negative results, checks provenance and tests which conclusions survive plausible changes in aggregation/reference support. A "closed" research campaign can legitimately reject a candidate.

## Integrity and experimental reasoning (6 min)

A hash such as SHA-256 is a deterministic digest of bytes. Matching a recorded digest confirms inspected bytes agree with the recorded file; it does not certify the file is scientifically correct, that a measurement is physical truth or that all raw sources exist. A repeated hash check on the same path is provenance verification, not another independent experimental sample.

A controlled contrast compares named baseline $B$ and candidate $C$ on matched reference support where feasible:

$$\Delta=\hat m_C-\hat m_B.$$

For pooled counts, $\hat m=\frac{\sum_i n_i}{\sum_i d_i}$; equal-cluster average is the mean of $n_i/d_i$ over clusters with positive support. Both answer different questions. A candidate's favorable signed difference in one metric does not automatically satisfy a frozen multi-metric gate.

**Example:** three logs have control recall 90%, 60%, 40% with denominators 100,10,10. Pooled recall=(90+6+4)/120=83.33%; equal-log=(90+60+40)/3=63.33%. High pooled accuracy is dominated by one log. A log with zero support cannot contribute an individual rate.

Paired leave-one-log-out computes $\Delta_{-j}$ after omitting log $j$ from *both* arms. If sign flips, conclusion is sensitive to a cluster; stable sign does not prove independent generalization. A cluster bootstrap samples logs/scenes with replacement and recomputes paired contrast. Treat intervals as exploratory when logs are few/previously exposed; do not claim thousands of correlated frames are independent. Also distinguish exploratory diagnostics from predeclared hypothesis tests.

## Error propagation and worked example (5 min)

Forecast pointwise error separates anchor and dynamics:

$$\mathbf a=\hat{\mathbf p}_0-\mathbf p_0^*,\quad
\mathbf d_k=(\hat{\mathbf p}_k-\hat{\mathbf p}_0)-(\mathbf p_k^*-\mathbf p_0^*),$$
$$\|\mathbf e_k\|^2=\|\mathbf a\|^2+\|\mathbf d_k\|^2+2\mathbf a^\top\mathbf d_k.$$

Example: localization error $(3,0)$ m, displacement error $(-2,1)$ m. Squared contributions=9+5+2(−6)=2 m²; $\mathbf e=(1,1)$, magnitude $\sqrt2$ m. The cross term is negative: components partially cancel. If displacement instead $(2,1)$, cross term +12 and total=26. The latter's absolute error is large even though displacement error norm is equal. A change in absolute ADE alone cannot isolate motion accuracy.

This is a rigorous squared-vector identity, not an additive ADE decomposition. Phase 11 reconciled 18,002 method/window rows (matching stored positions) with max residual roughly $1.364\times10^{-12}$ m². That checks arithmetic, not independent performance.

## Results and architecture decision (4 min)

- **901/901 provenance checks**, 872 unique selected paths. 338 consolidated + 330 supplementary comparison/diagnostic rows are not 668 independent experiments.
- 10 decision-level contrasts (AB01–10) recorded control, candidate, criterion, scope and decision. A controlled variable and a multi-component design bundle are explicitly different.
- 4,658 heterogeneous failure-evidence records, not distinct incidents or denominator-normalized incidence.
- D2 dense-proxy/projected-reference gap remained +35.67 to +39.02 pp after single-log omissions; new metric gate versus LSTM displacement FDE remained worse (+1.03 to +1.53 m); Tesla coordinate minus raw stayed +2.79 to +3.17 px under clip omissions.
- Adaptive cadence remained outside its $2$ pp pooled criterion; no new promotion.
- Phase 9 ellipse-membership correction reconciled previously overstated coverage; the old incorrect evaluated values are not authoritative.
- 127 verified figures archive the original evidence and new derived visualizations. 14 historical cases lacking exact visual media were excluded rather than reconstructed falsely.

An architecture decision names the component kept for *research*, the rejected alternative and what new evidence could justify change. The honest boundary is no independent true Tesla reference, no universal forecasting generalization, and no full end-to-end deployment validation. Phase 12 is a separate integration/reproducibility problem. It is a mistake to reopen arbitrary parameters until an exposed metric becomes favorable.

## Retrieval practice (3 min)

1. What exactly does a successful SHA-256 recheck guarantee?
2. Why are 901 checks not 901 independent samples?
3. In the worked example, compute the cross term and total squared error.
4. Why resample by scenes/logs rather than individual frames?
5. Is stable leave-one-clip-out performance evidence of independent held-out generalization?
6. What is the difference between "no promotion" and "failed to finish research"?

### Answer key

1. Current inspected file bytes match the expected digest, subject to the recorded reference; not scientific validity.
2. Some paths repeat; files and observations can be correlated, and provenance checks aren't experiments.
3. −12 m²; total $9+5-12=2$ m².
4. Neighboring observations are dependent; cluster sampling better reflects recording structure, though assumptions remain.
5. No; it establishes descriptive robustness to one omission on the current cohort.
6. A complete experiment may reject a candidate on its predefined gate. Research completion describes the investigation, not accepted deployment performance.

### Evidence navigation

- [Report pp. 4–10](Technical_Report.pdf#page=4): roadmap, study design and audit.
- [Report pp. 10–38](Technical_Report.pdf#page=10): cross-phase matched evidence.
- [Report pp. 39–43](Technical_Report.pdf#page=39): failure-evidence register and exact error decomposition.
- [Report pp. 44–47](Technical_Report.pdf#page=44): robustness, decision register and gaps.
- [Individual evidence appendix](Technical_Report.pdf#page=48): figure plates.
- [Figure index](Figure_Index.csv), [selected comparison register](evidence/selected_controlled_ablation_register.csv), [architecture register](evidence/architecture_decision_register.csv), [portable replay](../../../REPRODUCIBILITY.md).
