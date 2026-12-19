# DriveScene V2 — Study plan

These are active learning lessons, not just short phase summaries. Work the equations by hand and attempt the retrieval questions before looking at answers. Read the linked report pages where you need deeper explanation. **Completed phases: 236 minutes (3 h 56 min), plus 15 min Phase 12 preparation.** Phase 12 is explicitly not a completed experimental phase.

| Phase | Topic | Target time |
|---:|---|---:|
| 1 | [Semantic segmentation](docs/phases/phase-01/Study_Guide.md) | 15 min |
| 2 | [Camera calibration and metric depth](docs/phases/phase-02/Study_Guide.md) | 18 min |
| 3 | [Occupancy evidence and temporal carry](docs/phases/phase-03/Study_Guide.md) | 18 min |
| 4 | [Multi-object tracking and the Kalman filter](docs/phases/phase-04/Study_Guide.md) | 25 min |
| 5 | [Persistence, missing observations and state memory](docs/phases/phase-05/Study_Guide.md) | 15 min |
| 6 | [Causal velocity, closing rate and learned estimation](docs/phases/phase-06/Study_Guide.md) | 20 min |
| 7 | [Causal trajectory forecasting](docs/phases/phase-07/Study_Guide.md) | 25 min |
| 8 | [Forecast uncertainty, ellipses and geometric risk](docs/phases/phase-08/Study_Guide.md) | 25 min |
| 9 | [Simulation transfer, domain shift and evidence-driven failure analysis](docs/phases/phase-09/Study_Guide.md) | 25 min |
| 10 | [Real-world Tesla transfer: measurement truth, forecasting and cadence](docs/phases/phase-10/Study_Guide.md) | 30 min |
| 11 | [Cross-phase evidence synthesis and research validation](docs/phases/phase-11/Study_Guide.md) | 20 min |
| 12 | [Integration and reproducibility — preparation only](docs/phases/phase-12/Study_Guide.md) | 15 min |

## Suggested study sequence

1. Segmentation and depth (1–2): image → metric observation.
2. Occupancy and tracking (3–5): how evidence and identity persist.
3. Velocity, forecasting and uncertainty (6–8): derive prediction and evaluation equations.
4. Simulation and real-world transfer (9–10): failure mechanisms, reference truth and computing cost.
5. Evidence synthesis (11): assess whether experimental claims are justified.
6. Phase 12 preparation: design a frozen reproducibility and integration protocol; do not confuse preparation with a completed result.

The most valuable habit is to explain **what a measurement means, what its denominator is, what the control is, and what it cannot prove** before memorizing a number.
