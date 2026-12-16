# Phase 6  Motion-state estimation

Assignment: estimate world-coordinate velocity and approach rate; handle ego motion.

6A: audit frozen Phase5 interfaces, sample/camera timestamps, reference and pose semantics; establish train-only smoke tests.
6B: compare zero-world-motion, finite differences, causal smoothing and constant-velocity state estimation; evaluate metric position/velocity coupling and reset rules.
6C: evaluate development candidates on common supported observed rows, separately report coverage, stationary/moving, range/class, identity contamination, and causal ego-relative approach. Calibrate tuning only on fit data.
6D: extend to missing measurements using prediction only; do not insert stale memory as independent observation. Quantify error versus age and covariance reliability. Compare observation loss scenarios.
6E: consider learned residual model only if development failures justify it; no mandatory neural architecture. Preserve fixed baselines.
6F: freeze selected candidate and gates, evaluate on previously unconsumed exact test scenes with log-disjoint Phase6 partitions. Audit saved outputs, report uncertainty and representative failures. No test tuning.
6G: archive compact numerical evidence and real image/video examples; comprehensive in-chat review with all visuals, save approved collection, only then PDF after explicit approval.

Global XY velocity is estimated from visible-surface measurements, not guaranteed physical centroids. Ego-relative projected longitudinal velocity and radial closing rate are different; use supplied ego pose and causal backward ego velocity. Do not claim TTC or future trajectories. Reference annotation velocity is finite-difference based and asynchronous with camera timestamps; quantify limitations. Separate development from sealed evaluation. Keep Phase5 frozen.
