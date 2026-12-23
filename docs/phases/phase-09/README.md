# Phase 09 — Simulation transfer

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 9 concept illustration: CARLA simulation transfer"></a>

*Concept illustration — CARLA simulation concept: illustrates a merging actor (a road user, here a vehicle) and spatial occupancy evidence. This is not a simulator screenshot, measured occupancy map, or calibrated motion envelope.*


**Research question:** Stress frozen perception and motion components under CARLA scenarios.

**What we tried:** Original and fresh cohorts, depth/geometry adaptation, visibility guards, transfer stress and uncertainty audit.

**Decision:** Reject adaptation/guard promotion; preserve failed candidates and evaluator correction.

**Headline result:** Fresh clearance guard false-FREE improved 18.13% to 10.55%, but failed the 2% criterion. Corrected adapted joint coverage 97.26% (not 100%).

**What this does not prove:** Rendered/sparse reference support does not establish dense occupancy or safety.

## Study

[Open the dedicated study guide (25 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 140 original page positions. Research report.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.
- [Gate-by-gate scientific disposition](../../V2/phase9_scientific_disposition.md)

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.

This public report removes local path text where detected; original report remains unchanged locally.
