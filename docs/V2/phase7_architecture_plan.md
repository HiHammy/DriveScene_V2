# Phase 7  Trajectory prediction

Original assignment: implement kinematic baseline, then learned temporal predictor; evaluate ADE/FDE.

7A: reserve new exact-scene test split; audit Phase6 causal observed-actor interface and future annotation timing; train-only pilot.
7B: compare stationary, finite difference, EMA, WLS, CVKF and frozen Phase6 HGB velocity propagation on identical eligible windows. Report absolute position and displacement errors, horizon dependence, coverage and subgroup diagnostics. Do not use reference center to anchor inference.
7C: train a temporal sequence predictor (e.g. GRU/LSTM), using current and prior observed state only. Train by recording log, retain kinematic baselines and simple learned residual comparator. Fit target future displacement, then anchor at measured current point; direct absolute target can be a separate explicit experiment if justified.
7D: development comparison and ablations, including history length, upstream position/velocity reliability, stationary/moving balance, missing observations only as a separate diagnostic. Freeze selection and gates before test.
7E: evaluate once on reserved scenes with fixed upstream perception and Phase6 HGB model. Audit actual timestamps, future annotation linkage, metric calculations and model replay. No test tuning.
7F: preserve compact evidence, raw camera examples, plots, equations and video; in-chat technical review, save all approved visuals; PDF only after explicit approval. Commit and push milestones.

Phase7 forecasts trajectories; no ego steering/throttle, calibrated probability, collision probability or safety claim. Reference future centers and displacement are labels/scoring only; missing actor motion remains unpromoted in Phase6.
