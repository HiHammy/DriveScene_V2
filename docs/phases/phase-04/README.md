# Phase 04 — Temporal object tracking

**Research question:** Keep actor identities through changing observations.

**What we tried:** Custom hybrid motion/association tracker, multi-camera feasibility, and matched GMC on/off contrast.

**Decision:** Retain the frozen hybrid tracker; no global GMC promotion.

**Headline result:** Phase 11 AB03: the GMC contrast did not improve ID-switch performance reliably; the paired IDF1 interval spans zero.

**What this does not prove:** Reference-conditioned MOT scores do not establish perfect identity, or safe tracking across all cameras.

## Study

[Open the dedicated study guide (25 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [Editable report-building source](Report_Source.md)
- [Technical report (PDF)](Technical_Report.pdf) — 96 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Phase-specific source code and configuration](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Numerical data, plot inputs and results](Data_and_Results.md) — exact preserved evidence and links.
- [Cross-phase comparison register](../phase-11/evidence/selected_controlled_ablation_register.csv) — aggregate evidence, not independent raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
