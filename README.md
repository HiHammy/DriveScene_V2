# DriveScene V2

Independent camera-centric perception research by **Michael Arrant**. DriveScene explores segmentation, depth, occupancy, tracking, temporal memory, velocity, forecasting and uncertainty using BDD100K, nuScenes, CARLA and private real-world transfer recordings. It is a modular research project, **not a road-ready driving system or safety certification**.

Start with a phase guide, then open its technical report. Phases 1–11 are documented research investigations; Phase 12 is not declared complete.

Start with the [structured study plan](STUDY_PLAN.md) for a guided 15–30 minute lesson per phase.

## See DriveScene in action

**[Visual galleries — screenshots and annotated videos by phase](VISUALS.md)**

[![Lane segmentation example](docs/phases/phase-01/visuals/01-higher-performing-measured-segmentation.jpg)](docs/phases/phase-01/Visuals.md)

## Research phases and reports

| Phase | Research area | Visuals | Quick guide | Study guide | PDF |
|---:|---|---|---|---|---|
| 1 | Semantic perception | [Gallery](docs/phases/phase-01/Visuals.md) | [Guide](docs/phases/phase-01/README.md) | [Study · 15 min](docs/phases/phase-01/Study_Guide.md) | [PDF · 31 pages](docs/phases/phase-01/Technical_Report.pdf) |
| 2 | Metric geometry and depth | [Gallery](docs/phases/phase-02/Visuals.md) | [Guide](docs/phases/phase-02/README.md) | [Study · 18 min](docs/phases/phase-02/Study_Guide.md) | [PDF · 45 pages](docs/phases/phase-02/Technical_Report.pdf) |
| 3 | Occupancy evidence | [Gallery](docs/phases/phase-03/Visuals.md) | [Guide](docs/phases/phase-03/README.md) | [Study · 18 min](docs/phases/phase-03/Study_Guide.md) | [PDF · 29 pages](docs/phases/phase-03/Technical_Report.pdf) |
| 4 | Temporal object tracking | [Gallery](docs/phases/phase-04/Visuals.md) | [Guide](docs/phases/phase-04/README.md) | [Study · 25 min](docs/phases/phase-04/Study_Guide.md) | [PDF · 96 pages](docs/phases/phase-04/Technical_Report.pdf) |
| 5 | Persistent state | [Gallery](docs/phases/phase-05/Visuals.md) | [Guide](docs/phases/phase-05/README.md) | [Study · 15 min](docs/phases/phase-05/Study_Guide.md) | [PDF · 87 pages](docs/phases/phase-05/Technical_Report.pdf) |
| 6 | Causal velocity | [Gallery](docs/phases/phase-06/Visuals.md) | [Guide](docs/phases/phase-06/README.md) | [Study · 20 min](docs/phases/phase-06/Study_Guide.md) | [PDF · 116 pages](docs/phases/phase-06/Technical_Report.pdf) |
| 7 | Future trajectories | [Gallery](docs/phases/phase-07/Visuals.md) | [Guide](docs/phases/phase-07/README.md) | [Study · 25 min](docs/phases/phase-07/Study_Guide.md) | [PDF · 81 pages](docs/phases/phase-07/Technical_Report.pdf) |
| 8 | Uncertainty regions | [Gallery](docs/phases/phase-08/Visuals.md) | [Guide](docs/phases/phase-08/README.md) | [Study · 25 min](docs/phases/phase-08/Study_Guide.md) | [PDF · 68 pages](docs/phases/phase-08/Technical_Report.pdf) |
| 9 | Simulation transfer | [Gallery](docs/phases/phase-09/Visuals.md) | [Guide](docs/phases/phase-09/README.md) | [Study · 25 min](docs/phases/phase-09/Study_Guide.md) | [PDF · 140 pages](docs/phases/phase-09/Technical_Report.pdf) |
| 10 | Real-world transfer | [Gallery](docs/phases/phase-10/Visuals.md) | [Guide](docs/phases/phase-10/README.md) | [Study · 30 min](docs/phases/phase-10/Study_Guide.md) | [PDF · 228 pages](docs/phases/phase-10/Technical_Report.pdf) |
| 11 | Cross-phase evidence synthesis | [Gallery](docs/phases/phase-11/Visuals.md) | [Guide](docs/phases/phase-11/README.md) | [Study · 20 min](docs/phases/phase-11/Study_Guide.md) | [PDF · 142 pages](docs/phases/phase-11/Technical_Report.pdf) |
| 12 | Integration and reproducibility | [Gallery](docs/phases/phase-12/Visuals.md) | [Guide](docs/phases/phase-12/README.md) | [Study · 15 min](docs/phases/phase-12/Study_Guide.md) | Not final |

## Repository map

- **[Artifact coverage and inventory](ARTIFACT_INVENTORY.md)** — code and data retention scope, counts, verification limits.
- **[Editable report sources](REPORT_SOURCES.md)** — report-building Python and LaTeX source organized by phase.
- **docs/phases/** — canonical phase-by-phase guides, reports and selected evidence.
- **docs/V2/** — historical protocol/compatibility paths retained for code and results; see [archive notes](docs/V2/README.md).
- **[Historical workstation source archive](archive/workstation_source/README.md)** — local-only research utilities preserved separately from active code.
- **src/v2/** — research implementations, experiment scripts and diagnostic tools; shared baseline helpers remain in src/.
- **configs/v2/** — experiment configuration; **scripts/** — run/utility scripts.
- **[Reproducibility](REPRODUCIBILITY.md)** — a dependency-light arithmetic replay and explicit limitations.
- **[Roadmap](ROADMAP.md)** — dependency sequence and research scope.
- **[DriveScene V1](https://github.com/HiHammy/DriveScene_V1)** — separate predecessor repository.

## Data and privacy

The full original reports, including the original Phase 10–11 visuals, are included. Raw camera recordings, bulk datasets, model checkpoints and full analysis archives remain on the research workstation unless explicitly listed as tracked evidence. Dataset use is subject to source terms; consult original providers. Phase-specific metrics are reference-conditioned and not a road-readiness qualification.

The [report verification index](docs/REPORT_INDEX.csv) records PDF page counts, hashes, and restoration status. All reports are opened and verified before publication.
