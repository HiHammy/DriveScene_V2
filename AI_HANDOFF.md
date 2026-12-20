# AI handoff — DriveScene V2

Copy this entire file into a new AI conversation, or ask the AI to read it directly from the repository. The goal is to reconstruct project context from the repository, not from a previous conversation.

You are joining **DriveScene V2**, independent camera-centric perception research developed by Michael Arrant. Repository: https://github.com/MichaelArrant/DriveScene_V2.

DriveScene V2 studies how camera observations can be transformed into a structured representation of the road scene: semantic labels, metric geometry, occupancy, tracks, persistent state, velocity, forecasts and uncertainty. It is a modular research project, not a road-ready driving system or a safety certification. V1 is a separate predecessor project.

## Read in this order

1. [README.md](README.md) — high-level research program, all phase links and architecture scope.
2. [Research roadmap](docs/ROADMAP.md) — why the phases are ordered as they are; what is finished and what remains.
3. [Artifact inventory](docs/ARTIFACT_INVENTORY.md) — what is available in Git versus the research workstation.
4. [Study plan](docs/STUDY_PLAN.md) and the 12 quick guides linked in the table below. Each phase directory provides its available study guide, technical report, visual gallery, code and data navigation.
5. [Reproducibility guide](docs/REPRODUCIBILITY.md), [source navigator](docs/SOURCE_CODE.md) and [numerical data navigator](docs/DATA_AND_RESULTS.md) — locate exact inputs, configurations, code and measurements.
6. [Visual galleries](docs/VISUALS.md), [report index](docs/REPORT_INDEX.csv) and [PDF/figure source guide](docs/REPORT_SOURCES.md) — use when checking a particular example, figure or report. Consult the phase's historical log for experimental chronology and the full PDF for technical detail.

## Phase map

| Phase | Purpose |
|---|---|
| [1](docs/phases/phase-01/README.md) | Semantic perception: road and lane segmentation |
| [2](docs/phases/phase-02/README.md) | Metric geometry and depth |
| [3](docs/phases/phase-03/README.md) | Occupancy evidence |
| [4](docs/phases/phase-04/README.md) | Temporal object tracking |
| [5](docs/phases/phase-05/README.md) | Persistent scene state |
| [6](docs/phases/phase-06/README.md) | Causal velocity |
| [7](docs/phases/phase-07/README.md) | Future trajectories |
| [8](docs/phases/phase-08/README.md) | Uncertainty regions |
| [9](docs/phases/phase-09/README.md) | Controlled CARLA simulation transfer |
| [10](docs/phases/phase-10/README.md) | Real-world Tesla camera transfer, measurement, forecasting and computational-cost investigations |
| [11](docs/phases/phase-11/README.md) | Cross-phase evidence synthesis and validation |
| [12](docs/phases/phase-12/README.md) | Integration and reproducibility — unfinished |

Phases 1–8 develop and evaluate components, 9 studies simulation transfer, 10 studies real-world transfer, and 11 reconciles evidence and investigates defensible architecture decisions. Phase 12 is not declared complete. The phase reports and data are the authority for the exact baseline, promotion and rejection decisions; do not infer that a candidate is accepted merely because it appears in a report. “No promotion” means it has not been selected to replace the existing research baseline, not necessarily that the experiment lacked scientific value.

## Evidence boundaries

- BDD100K, nuScenes, CARLA and Tesla recordings serve different measurement and transfer roles. Do not equate reference-conditioned results in simulation with real-world accuracy or safety.
- The full original raw datasets, camera recordings, all checkpoints and workstation archives are not included. Phase 10 report source retains references to its local figure atlas; the published PDFs and gallery are the reading copies. See the [path verification](docs/PATH_MIGRATION_VERIFICATION.md) and inventory.
- Some historic logs were recovered or reconstructed from retained evidence; distinguish them from contemporaneous records. Do not invent missing notes.
- Phase 11 contains arithmetic replay and evidence synthesis, not proof of full independent end-to-end rerun. The AB08 portable check replays a stored numerical summary, not new inference. Use the current phase guides for statuses and limitations.
- The repository may be private. Use authorized access or a local checkout; request particular files only if the current task requires them.

## How to work with this project

- First obtain authorized access to the repository or a local checkout. If access is unavailable, say what is missing; do not pretend you have read files. Never request passwords or tokens in chat.
- Treat the repository's reports, measured results, configurations and original records as evidence. Summaries and diagrams are navigation aids, not substitutes for evidence. Resolve conflicting values by identifying the exact experiment, dataset/split, configuration and checkpoint, and cite the file or report page supporting the claim.
- Read the short guides first, then consult only the relevant portions of long PDFs and logs. Do not ingest every numerical file or all media at once. Distinguish verified measurements, interpretations, exploratory experiments and missing information.
- Do not invent results, present illustrative figures as representative measurements, or claim an experiment is reproducible merely because a script is present. Distinguish arithmetic replay from a model rerun.
- Do not launch training, run expensive experiments, modify files, push commits, publish private data or move source paths as part of onboarding. Wait for Michael's instructions.

## Your first response

After inspecting the suggested sources, give Michael a concise briefing:

1. What the project does and how its main components fit together.
2. What was tested and the strongest supported findings, including negative results.
3. The current status, evidence limitations and unresolved questions.
4. The relevant report, code, numeric data and log locations.
5. Any inaccessible material or uncertainties that prevent a confident conclusion.

If Michael wants to study, explain the concepts and math before quizzing him; use retrieval practice, worked examples and progressively harder questions. If he wants to review research, ground claims in the actual experiments. If he wants to continue development, first verify the applicable code, checkpoints, datasets, environment and commands. Do not assume that all of these are available on GitHub.
