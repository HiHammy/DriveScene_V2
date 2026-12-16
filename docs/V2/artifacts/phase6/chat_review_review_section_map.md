# Phase 6 approved for preservation — in-chat review content map
Preserve the standalone reading order and all manifest IDs. Do not generate PDF until explicit greenlight. Reuse prior Phase 1–5 technical study guide formatting and reopen them before PDF assembly.
1. Overview and roadmap: X01, F01, T01.
2. Apparent vs physical motion: F02, F03, X03_*; full 336-state slider CSV.
3. Mathematical foundations: F04–F07 including F06A/B; E01–E09. Distinguish surface and centroid; dataset ego pose, not independently solved localization.
4. Experimental design and reference: F08–F09, T02, E10. 32/19/25 scenes, 1281/768/1009 frames, 8/4/5 logs. Same exact test scenes not previously documented, prior recording-log exposure. Reference center derivative, asynchronous camera/sample (40.065 ms max test).
5. Classical estimators: E11–E23, F10–F14, T03. Pilot CVKF 2.516 vs zero 2.663; full training CVKF 3.189 vs zero 2.117. 2105 stationary,450 slow,899 moving. No stale hypotheses as new observations.
6. Adaptive gate: F15–F18, E24–E27, T04. 19 causal features, logistic AUC .7722 OOF, no gate passed train or dev moving requirement. Best gate .7.
7. Missing-observation propagation: F19–F21, E28–E30, T05. TTL2 pool diagnostic, not selected Phase5 MLP population, no learned-gap predictor. Test hold 7.2294, full CV 7.5006, scaled .25 CV 7.1838 m; natural scaled regresses slightly. No promotion.
8. Direct velocity regression: F22–F23, T06, E31–E37. 46 causal features, static reprojection residual, local yaw-aligned outputs and global conversion. No reference features.
9. Architecture: F24A–D, F25, T07, E38–E40. Ridge, ExtraTrees, HGB absolute loss, MLP convergence warning. HGB independent two-component regression.
10. Training and selection: F26–F29. Eight leave-one-log-out training predictions; HGB and ExtraTrees qualify; HGB chosen. Development previously examined, exploratory.
11. Sealed test: F30–F36, T08–T09, E41–E43. 1951 common labeled rows / 3851 observed / 3444 sufficient history. HGB 1.573781 vector MAE,1.351421 closing MAE; improvements 17.3389% and 16.2804%. All four point gates pass; intervals [0.9197,30.2809]%,[-1.9128,30.8777]% cross 5% requirement. Four of five logs improve both, one regresses.
12. Failure slices: F37–F39,T10. Near range worse than baseline; far worse than mid. Car dominated, bicycle n12, motorcycle n0. Prior reference group not a verified ID-switch count.
13. Actual camera examples: F40–F44, F41A/B F42A/B F43A/B, T11–T12, X13_1–3, X14, CAM_* (12 extra raw/overlay images). All nine pairs required. 3 videos separately retained. Arrows represent velocity scaled one second, not forecast. Lower scene0376 .5159344 n60; middle1045 1.2399629 n231; higher0377 5.8473075 n30. Crossing actor 5.91 m/s error; distant actor 8.25 m/s error.
14. Final architecture: F45,T13. HGB research integration only; no change to Phase5 persistence, identity or observed occupancy.
15. Audit: F46. 10332 predictions,3850 measurement rows,1009 timings,400 shard files,614 original evidence files, zero replay difference. Saved feature/model replay and reference derivative audit, not complete independent upstream inference.
16. Technical defense: noise amplification, CV KF derivation, image geometry, structured-data tree vs MLP, pooled vs subgroup performance and uncertainty. X15 review checkpoint.
All 130 manifest entries required. Each must get actual PDF page number and rendered verification. All raw numerical source values and the complete original evidence inventory are retained.
