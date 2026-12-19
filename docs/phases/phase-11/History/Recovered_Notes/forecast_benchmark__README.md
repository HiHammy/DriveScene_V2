# Phase 12 computational benchmark — Phase 7 forecast head
**Status:** PASS_BOUNDED_INFERENCE_MICROBENCHMARK, numerical parity and contention gates passed.

## Research question
What resident-memory CPU computation cost is incurred by the selected frozen forecast implementations when every algorithm receives the same pre-sliced historical window and returns six forecast XY points? How does this vary between a single-window call and a 128-window batched call? This is a stage-level latency/throughput study; not comparative camera-to-trajectory throughput.

## Test design and provenance
- Exact frozen Phase 7 scaling-confirmation checkpoints from 194 training scenes and saved feature-to-trajectory evaluation inputs. Source, checkpoint, input, frozen selection, split and archive-output hashes checked before execution. No fit, checkpoint changes, or new prediction tuning.
- Intel Core i7-9700K CPU, 8 physical/logical cores; WSL Ubuntu, one CPU logical core pinned; nice priority +10; CPU-only, BLAS and PyTorch threads limited to one; exact package versions in protocol.json and threadpools.json.
- 7 methods × 2 batch sizes × 6 predetermined data blocks × 6 repeats = 504 timed invocations. Every method receives identical batch content and size at each block/repeat. Method order cyclically rotated and alternately reversed, with 3 warm-up calls per method and batch-size group before timing. Model loading, inputs and batches already resident.
- 773 distinct saved windows, covering 51 of 58 original confirmation scenes. Deterministic windows spaced across archival row order without label-based selection. Sample manifest records exact scene, frame, track IDs.
- Numerical parity 84 method/batch/block checks; all passed, maximum absolute world-coordinate deviation 4.83e-6 m against archived predictions (frozen tolerance 1e-4 m). Tiny floating differences can arise from batching arithmetic. 
- Simultaneous per-call wall and process CPU time. Every group passed preregistered contention gate (median processCPU/wall >=0.90, at least 80% of calls >=0.80). The host was not an independently isolated idle machine: other jobs, including the CARLA workflow, were active or could intervene; success means this bounded observation passed a contention screen, not an idle-host certification.
- Benchmark computation (validation and timing) 1.04 s; whole invocation including loading, validation, timing, and plotting ~5.51 s observed by process tool. No GPU, no new raw-camera processing, no interference with existing Phase9 outputs.

## Measured wall-clock latency
Median in milliseconds, 36 calls per method and batch size. Batch-128 total is latency per batched call; amortized values are divided by 128, not a single streaming-window latency.

| Method | Single (ms) | 128-window batch (ms) | Amortized ms/window at 128 |
|---|---:|---:|---:|
| Hold | 0.01431 | 0.02706 | 0.000211 |
| CV-KF | 0.00544 | 0.01639 | 0.000128 |
| CV-HGB | 1.79409 | 3.02723 | 0.023650 |
| MLP | 0.25872 | 0.42516 | 0.003322 |
| GRU | 0.49722 | 0.90652 | 0.007082 |
| LSTM | 0.47197 | 0.91159 | 0.007122 |
| Direct HGB | 1.67036 | 9.17067 | 0.071646 |

The LSTM has 3.80x lower median per-call latency than CV-HGB in the single-window setting and 3.32x lower in the 128-window setting (given the included operations). CV-KF uses already computed state and costs far less; its upstream Kalman update is not benchmarked. CV-HGB invokes the frozen velocity estimator once per forecast input window; no precomputed velocity optimization is assumed in this microbenchmark. Direct HGB evaluates six horizons and includes horizon-feature broadcasting. Neural methods include input normalization and world-coordinate transformation. MLP intentionally consumes no recurrent state even though the input windows are the same.

## Accuracy/compute interpretation
On the separately archived full labeled confirmation cohort (3,370 windows), LSTM absolute 3s ADE was 5.657 m, displacement ADE 1.549 m; CV-HGB absolute ADE 5.687 m, displacement ADE 1.629 m. LSTM's absolute error advantage is very small (0.031 m); these point summaries do not establish a significant accuracy benefit. The compute numbers are from a 773-window subset and the quality numbers from the full labeled set, not a matched speed/quality subpopulation. Point estimates indicate a useful candidate for full-system profiling, not an architecture-promotion conclusion.

## Limitations and next benchmark
- This benchmark is resident-memory CPU forecasting, **not** end-to-end real-time performance, GPU timing, vehicle deployment latency, or an inference total including disk, camera decoding, upstream detection, depth, tracking, feature construction, batching/queuing, and scoring.
- All methods start after feature extraction; CV-KF consumes state already present in the archive and CV-HGB performs velocity prediction; their measured costs cannot be compared as total tracker runtimes. Identical tasks and output dimensions, not identical upstream computational history.
- 36 calls per group across 6 repeated input blocks: reported sample p95 is descriptive, not guaranteed production tail latency. No independence claim for repeated measurements of identical blocks. Short-run timer overhead affects the fastest baselines particularly.
- Sustained thermal behavior, variable actor count, interleaved camera pipelines, realistic system load and real-world memory pressure have not been stress-tested. For final system claims run a longer controlled benchmark after Phase9 on an idle machine with frozen camera input and synchronized GPU timing, monitor resource occupancy and wall latency by stage, warm and cold start separately, and retain frame-level throughput, latency and reference output parity.

## Files
- benchmark.py, protocol.json: executable and exact pre-timing design
- sample_manifest.csv, prediction_parity.csv: input and correctness evidence
- timings.csv, benchmark_summary.csv, forecast_latency.png: raw/summarized performance evidence
- status.json, threadpools.json: result and runtime configuration
- accuracy_latency_tradeoff.csv: archived overall quality metrics alongside independent latency summaries (different cohorts explicitly labeled)
- artifact_manifest.json: integrity hashes from verification pass
