# Phase 04 — Temporal object tracking

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 4 concept illustration: Temporal object tracking"></a>

*Concept illustration — Matching persistent object IDs across past observations. Not an experimental output.*


**Research question:** Keep the identities of actors (road users such as vehicles, cyclists or pedestrians) through changing observations.

**What we tried:** Custom hybrid motion/association tracker, multi-camera feasibility, and matched GMC on/off contrast.

**Decision:** Retain the frozen hybrid tracker; no global GMC promotion.

**Headline result:** Phase 11 AB03: the GMC contrast did not improve ID-switch performance reliably; the paired IDF1 interval spans zero.

**What this does not prove:** Reference-conditioned MOT scores do not establish perfect identity, or safe tracking across all cameras.

## Study

[Open the dedicated study guide (25 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 96 original page positions. Research report.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
