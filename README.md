# DriveScene V2

[![Illustrated camera-to-scene perception pipeline](docs/assets/drivescene-banner.jpg)](docs/VISUALS.md)

**Michael Arrant | Independent camera-centric perception research**

DriveScene V2 is an independent engineering research project investigating how camera-based perception components combine into a scene representation, from segmentation and depth to tracking, forecasting and uncertainty. The project began as an exploration of perception algorithms using BDD100K and nuScenes, followed by CARLA simulation and transfer diagnostics on recordings from the author’s own vehicle. Across the investigations, one pattern emerged: improvements in individual components do not necessarily improve downstream representations, and favorable metrics can conceal important failure mechanisms.

## Key research findings

**1. Better depth can worsen occupancy (Phase 9).** On 3,200 paired CARLA frames (196.8 million common valid depth pixels), a learned multiplicative depth correction improved typical near-surface localization while increasing larger depth errors and incorrect free-space assertions. Detector boxes and occupancy gates were unchanged.

| Metric | Original | Adapted | Change |
|---|---:|---:|---:|
| Depth mean absolute error (MAE) | 6.96 m | 5.49 m | −21.23% |
| Median matched near-surface error | 12.82 m | 1.04 m | −91.88% |
| Depth root mean square error (RMSE) | 10.18 m | 12.04 m | +18.20% |
| Actor-surface cells incorrectly FREE | 6.47% | 18.13% | +11.66 pp |

*Evidence: [Phase 9 report, pp. 60–61, 73–74, 82](docs/phases/phase-09/Technical_Report.pdf#page=73) · [Adaptation implementation](src/v2/phase9_X_adapt.py). MAE/RMSE summarize depth pixels; the median summarizes matched actor surfaces. False-free cells are simulator-supported obstacle-surface cells incorrectly classified as free.*

**2. A stronger lane segmentation baseline (Phase 1).** With 8,000 training images and the same 1,000-image BDD100K development split, DeepLabV3 versus the recovered SegFormer-B2 checkpoint achieved lane intersection-over-union (IoU) of 21.20% versus 35.01% (+13.81 pp) and foreground mean IoU of 49.04% versus 60.10%. Lane markings are a thin, difficult class. The original historical lane result was 35.24%, but its exact weights are missing; the recovered checkpoint was used in Phase 3. These are development-set results, not an independent test.

*Evidence: [Phase 1 report, pp. 11–13](docs/phases/phase-01/Technical_Report.pdf#page=11) · [DeepLabV3 training CSV](results/v2/deeplabv3_data_scale_history.csv) · [Recovered checkpoint evaluation CSV](docs/phases/phase-01/data/DriveScene_Phase1_Review_Graphics/04_plot_source_data/summary.csv).*

**3. Detector agreement can overstate measurement validity (Phase 10).** On 1,152 common odd frames without a scheduled detection from 58 nuScenes scenes (seven logs), the 2 Hz schedule (D2) matched 81.63% of dense-detector proxy boxes (3,382/4,143) but only 44.91% of eligible projected reference boxes (2,201/4,901). Both the schedule and the dense detector missed 2,306 of the 4,901 eligible reference boxes (47.05%). Agreement with another detector is not equivalent to recall against independent annotations; this reference diagnostic was not performed on the author’s own vehicle footage.

*Evidence: [Phase 10 report, pp. 60–62](docs/phases/phase-10/Technical_Report.pdf#page=60) · [Reference-validation CSV](docs/phases/phase-10/data/DriveScene_Phase10_Footage/Phase10_Closure_ReferenceValidation_v1/summary.csv) (aggregate D2 row, common unobserved odd frames).*

**4. Uncertainty coverage fell below its target (Phase 9).** A membership-evaluator audit of 53,001 method-windows across ten cohorts invalidated the archived 100% joint coverage. Corrected conditioned-ellipse coverage (regions scaled by range and track history) was 85.97% on 2,195 original-holdout windows, 4.03 percentage points below the 90% target. Joint coverage requires all six forecast horizons to fall inside their corresponding regions.

*Evidence: [Phase 9 report, pp. 51, 111–113](docs/phases/phase-09/Technical_Report.pdf#page=111) · [Corrected coverage CSV](docs/phases/phase-09/data/DriveScene_Phase9_Report_Review/uncertainty_coverage_all_cohorts_summary.csv).*

## Core perception pipeline

![Conceptual perception architecture: detections feed association and geometry; metric and temporal state inform forecasting and uncertainty](docs/assets/readme/architecture.png)

*Simplified position-to-forecast research interfaces (Phase 9, Fig. 9.0B); reference information is for evaluation or supervision, not an inference input.*

<details>
<summary>See a real simulation example: predicted occupancy vs. reference</summary>

![Four overhead occupancy maps from the same CARLA frame: original prediction, adapted prediction, guarded prediction, and reference proxy](docs/assets/readme/carla-occupancy-maps.png)

Four occupancy maps from CARLA frame 794 (lead-braking scenario); top row: original and adapted predictions; bottom row: guarded prediction and simulator-derived reference proxy. Green = free; orange = occupied; magenta = incorrectly free actor surface; dark = unknown. The original misses the supported actor surface rather than marking it free; adaptation incorrectly marks 17 of the 31 actor-surface cells free, and the guard reduces that to seven. Labels enlarged from Figure 9.02; map data are unchanged. This is one illustrative case, not an aggregate benchmark.

</details>

## Phase 10 — Real-world transfer and validation

The existing perception and temporal components were evaluated offline on recordings from the author's vehicle. Phase 10 investigates three distinct questions: measurement validity, causal forecasting, and computational cadence.

```mermaid
flowchart TD
    T["Recorded personal-vehicle camera footage"] --> P["Existing perception and temporal components"]
    P --> A["A · Measurement validity<br/>Detector agreement"]
    P --> B["B · Causal forecasting<br/>Raw vs coordinate-restored image history"]
    P --> C["C · Computational efficiency<br/>Detector cadence, quality and scoped latency"]
    N["Separate historical nuScenes scenes<br/>Camera data and projected annotations"] --> R["Reference-supported comparison<br/>Proxy agreement vs annotation-backed matching"]
    R -. "Companion reference diagnostic" .-> A
```

*Conceptual Phase 10 evaluation workflow, not a new integrated deployment architecture. The historical nuScenes reference diagnostic is separate from the personal-vehicle clips; those clips lack independent metric ground truth. See the [Phase 10 guide](docs/phases/phase-10/README.md) and [technical report](docs/phases/phase-10/Technical_Report.pdf).*

## Limitations

The four headline findings come from simulation, a development split or nuScenes reference data; none establishes real-world accuracy. Phase 10 is a transfer and measurement diagnostic, not an independently ground-truthed real-world accuracy benchmark. Phases 1–11 are documented research investigations; Phase 12 is unfinished. DriveScene V2 is not a road-ready driving system or a safety certification.

## Start here

Start with a phase guide, then open its technical report. [Visual galleries](docs/VISUALS.md) and the [structured study plan](docs/STUDY_PLAN.md) are available for deeper exploration.

- **[Phase 7](docs/phases/phase-07/README.md):** How motion predictors are evaluated against trajectory references.
- **[Phase 9](docs/phases/phase-09/README.md):** What CARLA simulation reveals about downstream trade-offs and measurement validity.
- **[Phase 11](docs/phases/phase-11/README.md):** How the completed investigations fit together, including limitations and unresolved questions.

## Research phases and reports

| Phase | Research area | Visuals | Quick guide | PDF |
|---:|---|---|---|---|
| | **Algorithm development (1–8)** | | | |
| 1 | Semantic perception | [Gallery](docs/phases/phase-01/Visuals.md) | [Guide](docs/phases/phase-01/README.md) | [PDF · 31 pages](docs/phases/phase-01/Technical_Report.pdf) |
| 2 | Metric geometry and depth | [Gallery](docs/phases/phase-02/Visuals.md) | [Guide](docs/phases/phase-02/README.md) | [PDF · 45 pages](docs/phases/phase-02/Technical_Report.pdf) |
| 3 | Occupancy evidence | [Gallery](docs/phases/phase-03/Visuals.md) | [Guide](docs/phases/phase-03/README.md) | [PDF · 29 pages](docs/phases/phase-03/Technical_Report.pdf) |
| 4 | Temporal object tracking | [Gallery](docs/phases/phase-04/Visuals.md) | [Guide](docs/phases/phase-04/README.md) | [PDF · 96 pages](docs/phases/phase-04/Technical_Report.pdf) |
| 5 | Persistent state | [Gallery](docs/phases/phase-05/Visuals.md) | [Guide](docs/phases/phase-05/README.md) | [PDF · 87 pages](docs/phases/phase-05/Technical_Report.pdf) |
| 6 | Causal velocity | [Gallery](docs/phases/phase-06/Visuals.md) | [Guide](docs/phases/phase-06/README.md) | [PDF · 116 pages](docs/phases/phase-06/Technical_Report.pdf) |
| 7 | Future trajectories | [Gallery](docs/phases/phase-07/Visuals.md) | [Guide](docs/phases/phase-07/README.md) | [PDF · 81 pages](docs/phases/phase-07/Technical_Report.pdf) |
| 8 | Uncertainty regions | [Gallery](docs/phases/phase-08/Visuals.md) | [Guide](docs/phases/phase-08/README.md) | [PDF · 68 pages](docs/phases/phase-08/Technical_Report.pdf) |
| | **Simulation transfer** | | | |
| 9 | CARLA simulation | [Gallery](docs/phases/phase-09/Visuals.md) | [Guide](docs/phases/phase-09/README.md) | [PDF · 140 pages](docs/phases/phase-09/Technical_Report.pdf) |
| | **Real-world transfer** | | | |
| 10 | Real-world transfer diagnostics | [Gallery](docs/phases/phase-10/Visuals.md) | [Guide](docs/phases/phase-10/README.md) | [PDF · 228 pages](docs/phases/phase-10/Technical_Report.pdf) |
| | **Research synthesis** | | | |
| 11 | Cross-phase evidence synthesis | [Gallery](docs/phases/phase-11/Visuals.md) | [Guide](docs/phases/phase-11/README.md) | [PDF · 142 pages](docs/phases/phase-11/Technical_Report.pdf) |
| | **Final integration** | | | |
| 12 | Integration and reproducibility | [Gallery](docs/phases/phase-12/Visuals.md) | [Guide](docs/phases/phase-12/README.md) | Not final |

## Find code, data and documentation

Use the phase table above for individual reports and explanations. [Browse all documentation](docs/README.md).

- [Source code by phase](docs/SOURCE_CODE.md) — algorithm implementations, experimental scripts and configuration.
- [Raw data (numerical data, plot inputs and results)](docs/DATA_AND_RESULTS.md) — measurements and result tables, not full sensor recordings.
- [PDF and figure generation code](docs/REPORT_SOURCES.md) — retained Python, plotting scripts and LaTeX.
- [How to reproduce results](docs/REPRODUCIBILITY.md) — tested numerical checks and full-rerun requirements.
- [Files and data inventory](docs/ARTIFACT_INVENTORY.md) — tracked and local-only artifacts.
- [Research roadmap](docs/ROADMAP.md) — progression, decisions and remaining integration work.
- [AI handoff](AI_HANDOFF.md) — context for continuing the project with another AI.

### Older development files

- [Archived research and utility scripts](archive/workstation_source/README.md)
- [Archived Git versions](docs/CHECKPOINTS.md)
- [Older V2 files](docs/V2/README.md)
- [DriveScene V1](https://github.com/MichaelArrant/DriveScene_V1)

## Data and privacy

The full original reports, including the original Phase 10–11 visuals, are included. Raw camera recordings, bulk datasets, model checkpoints and full analysis archives remain on the research workstation unless explicitly listed as tracked evidence. Dataset use is subject to source terms; consult original providers. Phase-specific metrics are reference-conditioned and not a road-readiness qualification.

The [report verification index](docs/REPORT_INDEX.csv) records PDF page counts, hashes, and restoration status.
