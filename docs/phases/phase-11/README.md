# Phase 11 — Cross-phase evidence synthesis

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 11 concept illustration: Cross-phase evidence synthesis"></a>

*Concept illustration — Illustrates experimental comparison and evidence review. The stylized plots are not numerical project results.*


**Research question:** Reconcile evidence across Phases 1–10 and make defensible architecture decisions.

**What we tried:** Hash audit, matched ablations, failure evidence, exact squared trajectory decomposition and robustness diagnostics.

**Decision:** Research campaign closed at its evidence scope; no new promotion.

**Headline result:** 901 provenance entries / 872 unique selected paths, 10 controlled comparison registers, 18,002 method-window decomposition rows and 127 verified figures.

**What this does not prove:** No independent new cohort/model training, causal proof for all failure mechanisms or full pipeline reproducibility.

## Study

[Open the dedicated study guide (20 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 142 original page positions. Full original report, including its original figures.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.
- [Portable arithmetic replay](../../REPRODUCIBILITY.md)

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.

**Public-edition disclosure:** original 142 page positions preserved; images withheld on 11 pages. Local filesystem path text redacted. The local full original remains the authoritative visual record.

- [Figure index](Figure_Index.csv) — figure identifiers, physical page numbers, and whether visual evidence was withheld in this public edition.

## Portable numerical replay

[Phase 11A sufficient-statistics replay](../../V2/phase11_A_preliminary/portable_metric_reproduction/) — the 45 recorded paired contrasts can be checked without camera data. Run the included verify.py with NumPy; this does not reproduce upstream inference or independently validate labels.
