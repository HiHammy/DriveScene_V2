# Phase 10 — Real-world transfer

<a href="Visuals.md"><img src="visuals/concept-cover.jpg" width="832" alt="Phase 10 concept illustration: Real-world transfer diagnostics"></a>

*Concept illustration — Illustrates transfer of the perception pipeline to separate recorded real-vehicle observations. Not actual Tesla footage or independently ground-truthed results.*


**Research question:** Test measurement truth, causal forecasts and detector scheduling on Tesla recordings and historical reference-supported diagnostics.

**What we tried:** Original pilot, expanded transfer tests, measurement reference audit, metric and image-space forecasting, adaptive cadence.

**Decision:** No candidate promoted; retain existing research baselines.

**Headline result:** Dense proxy versus projected-reference recall diverged; 2 s coordinate restoration was worse than raw robust by 3.042 px. Adaptive 4→8 agreement loss 2.274 pp exceeded 2 pp gate despite 5.67% scoped latency savings.

**What this does not prove:** No independent Tesla labels, calibrated physical trajectory or road-readiness; raw recordings remain local; selected original report visuals are included.

## Study

[Open the dedicated study guide (30 min)](Study_Guide.md) — algorithms, mathematical explanations, worked examples, retrieval practice and report references.

## Visual demonstrations

[Open screenshots, figures and annotated videos](Visuals.md).

## Evidence and navigation
- [PDF generation code](Report_Source.md) — scripts and editable files used to build the report.
- [Technical report (PDF)](Technical_Report.pdf) — 228 original page positions. Full original report, including its original figures.
- [Project log](Project_Log.md)
- [Source code](Source_Code.md) — file-by-file purpose, interface and research roles.
- [Raw data (numerical data, plot inputs and results)](Data_and_Results.md) — saved experimental measurements and plot inputs; raw sensor recordings are not included.
- [Experiment comparison summary](../phase-11/evidence/selected_controlled_ablation_register.csv) — selected controlled comparisons from across the research phases; aggregate results, not separate raw trials.
- [Final research disposition](../../V2/phase10_final_research_disposition.md)

- [Page navigator](Page_Index.csv) — exact physical PDF pages and textual headings.

**Public-edition disclosure:** original 228 page positions preserved; images withheld on 123 pages. Local filesystem path text redacted. The local full original remains the authoritative visual record.

- [Figure index](Figure_Index.csv) — figure identifiers, physical page numbers, and whether visual evidence was withheld in this public edition.
