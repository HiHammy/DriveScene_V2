# Phase 02 — Metric geometry and depth

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 2 concept illustration: Metric geometry and depth"></a>

*Concept illustration — From camera observations to metric geometry and estimated depth. Not an experimental output.*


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
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 45 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
