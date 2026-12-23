# Phase 05 — Persistent state

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 5 concept illustration: Persistent state"></a>

*Concept illustration — Remembering the estimated state of an actor (a road user such as a vehicle, cyclist or pedestrian) during missed observations. The translucent cars denote remembered hypotheses, not new detections. Not an experimental output.*


**Research question:** Preserve observed versus hypothesized state during missing measurements.

**What we tried:** Time-to-live (TTL) persistence and natural-gap support, separating actual observations from hypotheses.

**Decision:** Keep observed/hypothesis separation; longer retention increases unsupported burden.

**Headline result:** AB04 shows retention/unsupported-state trade-off on matched reference-supported gaps.

**What this does not prove:** A retained hypothesis is not confirmation of actor existence or an independently calibrated probability.

## Study

[Open the dedicated study guide (15 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 87 original page positions. Research report.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
