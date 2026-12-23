# Phase 03 — Occupancy evidence

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="520" alt="Phase 3 concept illustration: Occupancy evidence"></a>

*Concept illustration — A conceptual map of free space, occupied space and the ego vehicle. Not an experimental output.*


**Research question:** Represent observed FREE, OCCUPIED and UNKNOWN space without declaring unsupported cells free.

**What we tried:** Point versus surface evidence, ego-aligned temporal carry, sparse reference checks.

**Decision:** Retain the surface representation as provisional research; track false FREE and false OCC.

**Headline result:** Phase 11 AB02 records an increased supported occupied recall for the surface representation, with a false-occupied trade-off.

**What this does not prove:** Sparse reference support cannot certify dense traversability or collision risk.

## Study

[Open the dedicated study guide (18 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 29 original page positions. Research report.
- [Historical project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
