# DriveScene V2 - 2027

[![Illustrated camera-to-scene perception pipeline](docs/assets/drivescene-banner.jpg)](docs/VISUALS.md)


Independent camera-centric perception research by **Michael Arrant**. DriveScene explores segmentation, depth, occupancy, tracking, temporal memory, velocity, forecasting and uncertainty using BDD100K, nuScenes, CARLA and private real-world transfer recordings. It is a modular research project, **not a road-ready driving system or safety certification**.

[AI handoff — catch up a new AI on this project](AI_HANDOFF.md)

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

Start with the [structured study plan](docs/STUDY_PLAN.md) for a guided 15–30 minute lesson per phase.

## See DriveScene in action

**[Visual galleries — screenshots and annotated videos by phase](docs/VISUALS.md)**

## Research phases and reports

| Phase | Research area | Visuals | Quick guide | PDF |
| ---: | --- | --- | --- | --- |
| 1 | Semantic perception | [Gallery](docs/phases/phase-01/Visuals.md) | [Guide](docs/phases/phase-01/README.md) | [PDF · 31 pages](docs/phases/phase-01/Technical_Report.pdf) |
| 2 | Metric geometry and depth | [Gallery](docs/phases/phase-02/Visuals.md) | [Guide](docs/phases/phase-02/README.md) | [PDF · 45 pages](docs/phases/phase-02/Technical_Report.pdf) |
| 3 | Occupancy evidence | [Gallery](docs/phases/phase-03/Visuals.md) | [Guide](docs/phases/phase-03/README.md) | [PDF · 29 pages](docs/phases/phase-03/Technical_Report.pdf) |
| 4 | Temporal object tracking | [Gallery](docs/phases/phase-04/Visuals.md) | [Guide](docs/phases/phase-04/README.md) | [PDF · 96 pages](docs/phases/phase-04/Technical_Report.pdf) |
| 5 | Persistent state | [Gallery](docs/phases/phase-05/Visuals.md) | [Guide](docs/phases/phase-05/README.md) | [PDF · 87 pages](docs/phases/phase-05/Technical_Report.pdf) |
| 6 | Causal velocity | [Gallery](docs/phases/phase-06/Visuals.md) | [Guide](docs/phases/phase-06/README.md) | [PDF · 116 pages](docs/phases/phase-06/Technical_Report.pdf) |
| 7 | Future trajectories | [Gallery](docs/phases/phase-07/Visuals.md) | [Guide](docs/phases/phase-07/README.md) | [PDF · 81 pages](docs/phases/phase-07/Technical_Report.pdf) |
| 8 | Uncertainty regions | [Gallery](docs/phases/phase-08/Visuals.md) | [Guide](docs/phases/phase-08/README.md) | [PDF · 68 pages](docs/phases/phase-08/Technical_Report.pdf) |
| 9 | Simulation transfer | [Gallery](docs/phases/phase-09/Visuals.md) | [Guide](docs/phases/phase-09/README.md) | [PDF · 140 pages](docs/phases/phase-09/Technical_Report.pdf) |
| 10 | Real-world transfer | [Gallery](docs/phases/phase-10/Visuals.md) | [Guide](docs/phases/phase-10/README.md) | [PDF · 228 pages](docs/phases/phase-10/Technical_Report.pdf) |
| 11 | Cross-phase evidence synthesis | [Gallery](docs/phases/phase-11/Visuals.md) | [Guide](docs/phases/phase-11/README.md) | [PDF · 142 pages](docs/phases/phase-11/Technical_Report.pdf) |
| 12 | Integration and reproducibility | [Gallery](docs/phases/phase-12/Visuals.md) | [Guide](docs/phases/phase-12/README.md) | Not final |

## Find code, data and documentation

Use the phase table above for individual research reports and explanations. The links below bring together supporting materials across all phases. [Browse all documentation](docs/README.md).

| Research material | Location and purpose |
|---|---|
| Algorithm implementations, scripts and experiment settings | [Source code by phase](docs/SOURCE_CODE.md) — explains what each file does and where its configuration lives. |
| Experimental measurements, chart inputs and result tables | [Raw data (numerical data, plot inputs and results)](docs/DATA_AND_RESULTS.md) — the numerical files behind the reports, not the original camera recordings or full datasets. |
| Code used to create the PDFs and research figures | [PDF and figure generation code](docs/REPORT_SOURCES.md) — Python, plotting scripts and LaTeX used to construct the reports. |
| Repeat a calculation or learn what is needed to rerun an experiment | [How to reproduce results](docs/REPRODUCIBILITY.md) — tested numerical checks and the requirements and limits of a full rerun. |
| What is on GitHub and what remains on the research PC | [Files and data inventory](docs/ARTIFACT_INVENTORY.md) — counts, storage sizes and what was verified. |
| Why the phases are arranged in this order and what remains unfinished | [Research roadmap](docs/ROADMAP.md) — the research progression, decisions and remaining integration work. |

### Older development files

These are preserved for research history or compatibility, not required for reading the current reports.

- [Archived research and utility scripts](archive/workstation_source/README.md) — older experiment helpers, data preparation, troubleshooting and figure-building scripts recovered from the research PC.
- [Archived Git versions](docs/CHECKPOINTS.md) — snapshots of former development branches; not a list of completed phases.
- [Older V2 files](docs/V2/README.md) — original protocols and result paths kept so existing scripts and references continue to work.
- [DriveScene V1](https://github.com/HiHammy/DriveScene_V1) — the separate predecessor project.

## Data and privacy

The full original reports, including the original Phase 10–11 visuals, are included. Raw camera recordings, bulk datasets, model checkpoints and full analysis archives remain on the research workstation unless explicitly listed as tracked evidence. Dataset use is subject to source terms; consult original providers. Phase-specific metrics are reference-conditioned and not a road-readiness qualification.

The [report verification index](docs/REPORT_INDEX.csv) records PDF page counts, hashes, and restoration status. All reports are opened and verified before publication.
