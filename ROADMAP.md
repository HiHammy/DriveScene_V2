# Research roadmap

1. **Semantic perception** — Learn road, drivable-area and lane segmentation. Keep segmentation as a research observation layer; lane support remains conditional.
2. **Metric geometry and depth** — Recover supported metric depth and project camera observations. Retain the calibrated interface for research; report range regressions rather than hiding them.
3. **Occupancy evidence** — Represent observed FREE, OCCUPIED and UNKNOWN space without declaring unsupported cells free. Retain the surface representation as provisional research; track false FREE and false OCC.
4. **Temporal object tracking** — Keep actor identities through changing observations. Retain the frozen hybrid tracker; no global GMC promotion.
5. **Persistent state** — Preserve observed versus hypothesized state during missing measurements. Keep observed/hypothesis separation; longer retention increases unsupported burden.
6. **Causal velocity** — Estimate actor velocity and closing motion from historical genuine metric observations. HGB retained as a provisional research velocity estimator on its supported cohort.
7. **Future trajectories** — Compare causal kinematic and learned 1–3 second forecasts. Retain CV-HGB as the provisional kinematic default; learned methods did not pass their displacement gates.
8. **Uncertainty regions** — Represent future trajectory uncertainty with geometric regions and assess sharpness/coverage. Retain uncertainty as research geometry; not a calibrated collision-risk predictor.
9. **Simulation transfer** — Stress frozen perception and motion components under CARLA scenarios. Reject adaptation/guard promotion; preserve failed candidates and evaluator correction.
10. **Real-world transfer** — Test measurement truth, causal forecasts and detector scheduling on Tesla recordings and historical reference-supported diagnostics. No candidate promoted; retain existing research baselines.
11. **Cross-phase evidence synthesis** — Reconcile evidence across Phases 1–10 and make defensible architecture decisions. Research campaign closed at its evidence scope; no new promotion.
12. **Integration and reproducibility** — Consolidate frozen pipeline reproduction, benchmark timing and final documentation. Not declared complete by this publication.
