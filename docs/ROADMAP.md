# Research roadmap

This is the **technical progression of DriveScene V2**: the question each phase was designed to answer, how it builds on the earlier phases, and what decision the evidence supported. It is a retrospective outline plus the remaining integration work, not a calendar or a promise that every candidate was successful. For measurements, experiments, code and limitations, open the [individual phase guides](../README.md#research-phases-and-reports). A retained research method is a baseline selected for further research; it does not imply road-ready performance. A candidate that was not promoted remains experimental rather than replacing the baseline.

## Phases 1–8 — Develop the individual algorithms

The pipeline starts with camera pixels, reconstructs metric scene geometry, builds scene occupancy and actor identities, retains temporal state, then estimates motion, future trajectories and uncertainty. Each phase tests a specific link in that chain.

1. **Semantic perception** — Label pixels as road regions and lane markings so later phases know which image evidence to project. Keep segmentation as an observation layer; lane predictions remain limited by label support.
2. **Metric geometry and depth** — Convert camera observations into distances and positions in meters, using the available range references. Keep the calibrated interface for research and document where distance estimates become less accurate.
3. **Occupancy evidence** — Use the metric geometry to build a top-down map of free, occupied and unknown space. Keep the surface representation provisionally and measure both falsely free and falsely occupied cells.
4. **Temporal object tracking** — Link detections of the same actor across frames. Keep the frozen hybrid tracker; the global motion compensation (GMC) variant was not adopted as the default.
5. **Persistent state** — Carry a track through temporary gaps in observations. Separate current measurements from remembered hypotheses; retaining them longer can leave more unsupported states.
6. **Causal velocity** — Estimate how actors are moving using only current and earlier genuine metric observations. Keep histogram gradient boosting (HGB) as a provisional velocity estimator on the evaluated, reference-supported group.
7. **Future trajectories** — Use past and current motion to predict positions one to three seconds ahead. Keep constant-velocity forecasting with HGB-estimated velocity (CV-HGB) as a provisional baseline; learned forecasting alternatives did not meet their required displacement-error thresholds.
8. **Uncertainty regions** — Represent possible future positions with regions. Assess both how often they contain the reference position and how large they are; keep this as research uncertainty geometry, not a calibrated collision-risk predictor.

## Phase 9 — Test the combined pipeline in simulation

Use controlled CARLA scenarios and simulator-provided reference measurements to expose cross-component errors before transferring to physical recordings.

9. **Simulation transfer** — Stress the frozen perception and motion components in CARLA. The tested adaptation and guarded variants were not adopted as new defaults. Preserve the unsuccessful results and evaluation correction.

## Phase 10 — Examine real-world transfer

Apply the research components to actual recorded camera footage. Unlike CARLA, the Tesla recordings do not supply independent calibrated metric ground truth for every object, so separate visual and proxy measures from verified physical measurements.

10. **Real-world transfer** — Investigate whether the measurements are reliable, whether motion forecasts improve, and whether detection can run less frequently without excessive degradation. Retain the existing baselines; no new candidate met the adoption criteria.

## Phase 11 — Audit and consolidate the evidence

Revisit earlier results, compare failures across components and identify which conclusions the evidence actually supports.

11. **Cross-phase evidence synthesis** — Reconcile evidence across Phases 1–10, replay selected numerical comparisons and diagnose error propagation. Close the research campaign within its documented evidence scope without adopting a new algorithm.

## Phase 12 — Remaining integration work

Consolidate existing research into a documented, repeatable pipeline. This phase is open; the earlier numerical replays are not a demonstration of complete end-to-end reproduction.

12. **Integration and reproducibility** — Bring the selected components together, document how to reproduce the frozen pipeline, and benchmark timing. The phase is not declared complete.
