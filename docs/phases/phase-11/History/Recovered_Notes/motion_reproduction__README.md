# Phase 12: sealed motion evaluator reproducibility

**PASS — actual executed replay, not a report-only check.**

The unchanged Phase67 causal motion evaluation code was replayed from retained 3-D actor observations, ego poses, and nuScenes metadata. The source SHA matched the previously frozen confirmation selection. The experiment used a separate sibling output root, one low-priority CPU thread (nice 15), and no GPU. It did not modify original archive inputs or output files.

- 58 fixed confirmation scenes, 2,327 frames, 7,835 observations with current metric measurement.
- 5 fixed causal estimators, each evaluated on 4,089 common-valid-history rows.
- 232 original input-manifest path/hash pairs verified before execution.
- 723,857 numeric CSV values checked; four primary CSV files byte-identical to archived results.
- The original output hashes remained unchanged; all substantive summary fields and the original self-test exactly matched.
- Path-normalized input manifest matched the original; differences in output manifest path strings are expected because the replay output root is isolated.
- Replay plus comparisons took approximately 15.07 seconds.

| Estimator | Vector MAE (m/s) |
|---|---:|
| Zero velocity | 1.510824 |
| Finite difference | 4.268957 |
| EMA | 2.910433 |
| Weighted least squares | 3.014109 |
| CV-KF | 2.325183 |

This is a negative result for dynamic motion estimators on this aggregate cohort, not evidence of their improvement. The evaluator is reproduced exactly; the result is not reinterpreted as a model-selection gate.

## Limitations

This is same-host reproduction with archived perception/actor observation inputs, not raw RGB, a clean-machine deployment or new training. The two nuScenes metadata hashes were not part of the historical input manifest; the current hashes are recorded and remained unchanged during replay, but historical byte identity of those metadata files cannot be asserted.

## Files

- `run_motion_replay.py`: experiment driver, verifies source/archived output/input hashes and executes unchanged frozen source in isolated directory.
- `protocol.json`: frozen replay provenance and environment.
- `verification.json`: full numerical parity and output hashes.
- `replay_outputs/`: newly generated evaluation files.
- `replay.log`: original evaluator stdout/stderr.
- `status.json`: terminal status.

The evidence is retained locally; no repository edit, commit, or push was performed.
