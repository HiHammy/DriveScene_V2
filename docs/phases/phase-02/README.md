# Phase 02 — Metric geometry and depth

**Research question:** Recover supported metric depth and project camera observations.

**What we tried:** Relative depth, calibration using projected LiDAR, and range-sensitive aggregation.

**Decision:** Retain the calibrated interface for research; report range regressions rather than hiding them.

**Headline result:** Phase 11 AB01: matched point-weighted depth MAE 4.714 m raw to 2.856 m adapted, on two frozen holdout scenes.

**What this does not prove:** Not general calibrated physical range on Tesla; point and equal-bin weighting differ.

## Study

[Open the dedicated study guide (18 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [Editable report-building source](Report_Source.md)
- [Technical report (PDF)](Technical_Report.pdf) — 45 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Phase-specific source code and configuration](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Numerical data, plot inputs and results](Data_and_Results.md) — exact preserved evidence and links.
- [Cross-phase comparison register](../phase-11/evidence/selected_controlled_ablation_register.csv) — aggregate evidence, not independent raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
