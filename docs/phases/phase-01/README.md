# Phase 01 — Semantic perception

**Research question:** Learn road, drivable-area and lane segmentation.

**What we tried:** Compare training scale and segmentation approaches on BDD100K, with lane annotation support and qualitative failure review.

**Decision:** Keep segmentation as a research observation layer; lane support remains conditional.

**Headline result:** The Phase 1 lane-focused SegFormer-B2 result reached lane IoU 0.3524 in the documented evaluation; absent annotations are not proof that a lane does not exist.

**What this does not prove:** No full coverage of physical lane markings, arbitrary domains or road-ready accuracy.

## Study

[Open the dedicated study guide (15 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [Editable report-building source](Report_Source.md)
- [Technical report (PDF)](Technical_Report.pdf) — 31 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Phase-specific source code and configuration](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Numerical data, plot inputs and results](Data_and_Results.md) — exact preserved evidence and links.
- [Cross-phase comparison register](../phase-11/evidence/selected_controlled_ablation_register.csv) — aggregate evidence, not independent raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
