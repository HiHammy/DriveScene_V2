# Phase 01 — Semantic perception

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 1 concept illustration: Semantic perception"></a>

*Concept illustration — Semantic segmentation of road, drivable regions and lane markings. Not an experimental output.*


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
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 31 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
