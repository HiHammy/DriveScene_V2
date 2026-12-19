# DriveScene V2

Independent camera-centric perception research by **Michael Arrant**. DriveScene explores segmentation, depth, occupancy, tracking, temporal memory, velocity, forecasting and uncertainty using BDD100K, nuScenes, CARLA and private real-world transfer recordings. It is a modular research project, **not a road-ready driving system or safety certification**.

## Research program

DriveScene V2 was organized into four major research stages, followed by an unfinished integration phase:

| Stage | Phases | Purpose |
|---|---|---|
| Algorithm development and component-level evaluation | 1–8 | Develop, compare and validate the individual algorithms: semantic segmentation, metric depth, occupancy evidence, multi-object tracking, temporal memory, causal velocity, motion forecasting and uncertainty. |
| Simulation and system transfer | 9 | Exercise the research components together in controlled CARLA scenarios, with separate simulated reference measurements and stress cases. |
| Real-world transfer | 10 | Test transfer on real Tesla camera recordings, investigate measurement truth and motion forecasting, and evaluate computational-cost tradeoffs. |
| Research synthesis and validation | 11 | Reconcile the evidence across Phases 1–10, reproduce selected numerical results, diagnose failure propagation and determine defensible architecture decisions. |
| Integration and reproducibility | 12 | Planned final integration and reproducibility closeout. Some frozen replay work exists; the phase is not declared complete. |

Start with a phase guide, then open its technical report. Phases 1–11 are documented research investigations; Phase 12 remains unfinished.

Start with the [structured study plan](STUDY_PLAN.md) for a guided 15–30 minute lesson per phase.

## See DriveScene in action

**[Visual galleries — screenshots and annotated videos by phase](VISUALS.md)**

[![Illustrated camera-to-scene perception pipeline](docs/assets/drivescene-banner.jpg)](VISUALS.md)

*Conceptual illustration of the research pipeline; not an experimentally measured output.*

## Research phases and reports

| Phase | Research area | Visuals | Quick guide | Study guide | PDF | Code / data |
|---:|---|---|---|---|---|---|
| 1 | Semantic perception | [Gallery](docs/phases/phase-01/Visuals.md) | [Guide](docs/phases/phase-01/README.md) | [Study · 15 min](docs/phases/phase-01/Study_Guide.md) | [PDF · 31 pages](docs/phases/phase-01/Technical_Report.pdf) | [Code](docs/phases/phase-01/Source_Code.md) · [Data](docs/phases/phase-01/Data_and_Results.md) |
| 2 | Metric geometry and depth | [Gallery](docs/phases/phase-02/Visuals.md) | [Guide](docs/phases/phase-02/README.md) | [Study · 18 min](docs/phases/phase-02/Study_Guide.md) | [PDF · 45 pages](docs/phases/phase-02/Technical_Report.pdf) | [Code](docs/phases/phase-02/Source_Code.md) · [Data](docs/phases/phase-02/Data_and_Results.md) |
| 3 | Occupancy evidence | [Gallery](docs/phases/phase-03/Visuals.md) | [Guide](docs/phases/phase-03/README.md) | [Study · 18 min](docs/phases/phase-03/Study_Guide.md) | [PDF · 29 pages](docs/phases/phase-03/Technical_Report.pdf) | [Code](docs/phases/phase-03/Source_Code.md) · [Data](docs/phases/phase-03/Data_and_Results.md) |
| 4 | Temporal object tracking | [Gallery](docs/phases/phase-04/Visuals.md) | [Guide](docs/phases/phase-04/README.md) | [Study · 25 min](docs/phases/phase-04/Study_Guide.md) | [PDF · 96 pages](docs/phases/phase-04/Technical_Report.pdf) | [Code](docs/phases/phase-04/Source_Code.md) · [Data](docs/phases/phase-04/Data_and_Results.md) |
| 5 | Persistent state | [Gallery](docs/phases/phase-05/Visuals.md) | [Guide](docs/phases/phase-05/README.md) | [Study · 15 min](docs/phases/phase-05/Study_Guide.md) | [PDF · 87 pages](docs/phases/phase-05/Technical_Report.pdf) | [Code](docs/phases/phase-05/Source_Code.md) · [Data](docs/phases/phase-05/Data_and_Results.md) |
| 6 | Causal velocity | [Gallery](docs/phases/phase-06/Visuals.md) | [Guide](docs/phases/phase-06/README.md) | [Study · 20 min](docs/phases/phase-06/Study_Guide.md) | [PDF · 116 pages](docs/phases/phase-06/Technical_Report.pdf) | [Code](docs/phases/phase-06/Source_Code.md) · [Data](docs/phases/phase-06/Data_and_Results.md) |
| 7 | Future trajectories | [Gallery](docs/phases/phase-07/Visuals.md) | [Guide](docs/phases/phase-07/README.md) | [Study · 25 min](docs/phases/phase-07/Study_Guide.md) | [PDF · 81 pages](docs/phases/phase-07/Technical_Report.pdf) | [Code](docs/phases/phase-07/Source_Code.md) · [Data](docs/phases/phase-07/Data_and_Results.md) |
| 8 | Uncertainty regions | [Gallery](docs/phases/phase-08/Visuals.md) | [Guide](docs/phases/phase-08/README.md) | [Study · 25 min](docs/phases/phase-08/Study_Guide.md) | [PDF · 68 pages](docs/phases/phase-08/Technical_Report.pdf) | [Code](docs/phases/phase-08/Source_Code.md) · [Data](docs/phases/phase-08/Data_and_Results.md) |
| 9 | Simulation transfer | [Gallery](docs/phases/phase-09/Visuals.md) | [Guide](docs/phases/phase-09/README.md) | [Study · 25 min](docs/phases/phase-09/Study_Guide.md) | [PDF · 140 pages](docs/phases/phase-09/Technical_Report.pdf) | [Code](docs/phases/phase-09/Source_Code.md) · [Data](docs/phases/phase-09/Data_and_Results.md) |
| 10 | Real-world transfer | [Gallery](docs/phases/phase-10/Visuals.md) | [Guide](docs/phases/phase-10/README.md) | [Study · 30 min](docs/phases/phase-10/Study_Guide.md) | [PDF · 228 pages](docs/phases/phase-10/Technical_Report.pdf) | [Code](docs/phases/phase-10/Source_Code.md) · [Data](docs/phases/phase-10/Data_and_Results.md) |
| 11 | Cross-phase evidence synthesis | [Gallery](docs/phases/phase-11/Visuals.md) | [Guide](docs/phases/phase-11/README.md) | [Study · 20 min](docs/phases/phase-11/Study_Guide.md) | [PDF · 142 pages](docs/phases/phase-11/Technical_Report.pdf) | [Code](docs/phases/phase-11/Source_Code.md) · [Data](docs/phases/phase-11/Data_and_Results.md) |
| 12 | Integration and reproducibility | [Gallery](docs/phases/phase-12/Visuals.md) | [Guide](docs/phases/phase-12/README.md) | [Study · 15 min](docs/phases/phase-12/Study_Guide.md) | Not final | [Code](docs/phases/phase-12/Source_Code.md) · [Data](docs/phases/phase-12/Data_and_Results.md) |

## Repository map

- **[Artifact coverage and inventory](ARTIFACT_INVENTORY.md)** — code and data retention scope, counts, verification limits.
- **[Editable report sources](REPORT_SOURCES.md)** — report-building Python and LaTeX source organized by phase.
- **docs/phases/** — canonical phase-by-phase guides, reports and selected evidence.
- **docs/V2/** — historical protocol/compatibility paths retained for code and results; see [archive notes](docs/V2/README.md).
- **[Historical workstation source archive](archive/workstation_source/README.md)** — local-only research utilities preserved separately from active code.
- **[Source code by phase](SOURCE_CODE.md)** — detailed code and configuration navigators, including the purpose of each script; original implementations remain in src/v2/.
- **[Numerical data and results by phase](DATA_AND_RESULTS.md)** — original plot-input files, matched numerical results, and calibration/analysis tables.
- **configs/v2/** — experiment configuration; **scripts/** — run/utility scripts.
- **[Reproducibility](REPRODUCIBILITY.md)** — a dependency-light arithmetic replay and explicit limitations.
- **[Historical checkpoints](CHECKPOINTS.md)** — archived tags for prior experimental work; use main for current research.
- **[Roadmap](ROADMAP.md)** — dependency sequence and research scope.
- **[DriveScene V1](https://github.com/HiHammy/DriveScene_V1)** — separate predecessor repository.

## Data and privacy

The full original reports, including the original Phase 10–11 visuals, are included. Raw camera recordings, bulk datasets, model checkpoints and full analysis archives remain on the research workstation unless explicitly listed as tracked evidence. Dataset use is subject to source terms; consult original providers. Phase-specific metrics are reference-conditioned and not a road-readiness qualification.

The [report verification index](docs/REPORT_INDEX.csv) records PDF page counts, hashes, and restoration status. All reports are opened and verified before publication.
