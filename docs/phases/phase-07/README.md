# Phase 07 — Future trajectories

**Research question:** Compare causal kinematic and learned 1–3 second forecasts.

**What we tried:** CV-HGB, stationary, KF and recurrent learned models; holdouts and expanded training.

**Decision:** Retain CV-HGB as the provisional kinematic default; learned methods did not pass their displacement gates.

**Headline result:** On the sealed 25-scene diagnostic test, 3 s displacement FDE was 4.999 m for CV-HGB and 4.977 m for LSTM; point differences did not justify promotion.

**What this does not prove:** Not a calibrated multimodal trajectory planner; absolute error also inherits the initial localization error.

## Study

[Open the dedicated study guide (25 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [Editable report-building source](Report_Source.md)
- [Technical report (PDF)](Technical_Report.pdf) — 81 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Phase-specific source code and configuration](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Numerical data, plot inputs and results](Data_and_Results.md) — exact preserved evidence and links.
- [Cross-phase comparison register](../phase-11/evidence/selected_controlled_ablation_register.csv) — aggregate evidence, not independent raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
