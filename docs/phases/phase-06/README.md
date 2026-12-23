# Phase 06 — Causal velocity

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 6 concept illustration: Causal velocity"></a>

*Concept illustration — Estimating motion from changes in position over elapsed time. Not an experimental output.*


**Research question:** Estimate the velocity and closing motion of actors (road users such as vehicles, cyclists or pedestrians) from historical genuine metric observations.

**Causal** means using only the current and past observations available at the moment of estimation, never looking ahead at future frames. Future annotation information is used only for offline evaluation, not as an estimator input.

**What we tried:** Classical KF, zero and learned HGB controls; expanded 194-scene training with frozen confirmation.

**Decision:** HGB retained as a provisional research velocity estimator on its supported cohort.

**Headline result:** Expanded confirmation vector MAE 1.075823 m/s and closing MAE 0.973595 m/s for HGB; zero 1.510824/1.382064 m/s.

**What this does not prove:** Conditional reference support; no universal physical velocity accuracy. The scaling addendum is included in the canonical 116-page report.

## Study

[Open the dedicated study guide (20 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 116 original page positions. Research report.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.
