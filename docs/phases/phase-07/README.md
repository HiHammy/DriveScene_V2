# Phase 07 — Future trajectories

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 7 concept illustration: Future trajectories"></a>

*Concept illustration — Predicted future positions of actors (road users such as vehicles, cyclists or pedestrians); dotted paths are forecasts, not ego driving commands. Not an experimental output.*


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
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 81 original page positions. Research report.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
