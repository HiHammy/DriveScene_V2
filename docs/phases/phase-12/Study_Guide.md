# Phase 12 study guide — Integration and reproducibility — preparation only

**Target study time: 15 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

## Scope (2 min)

Phase 12 is not documented as a completed investigation in the current release. This lesson is a preparation guide, not a report of completed integration or new experimental outcomes. It explains how a credible final integration and reproduction effort should be structured.

## Frozen pipeline design (4 min)

A research pipeline connects segmentation/detection → metric geometry/occupancy → tracking → persistent state → velocity → forecast → uncertainty. Each interface needs a contract: coordinate frame, units, timestamp, confidence/reference status, missing-data mask, IDs and expiry. The final integration must not silently treat a cached pixel observation as a fresh metric label.

A reproducible run declares pinned code revision, model/checkpoint digests, input manifests, configs, software dependencies (Python, GPU driver, CUDA, library versions), random seeds, output directory, and expected metrics and tolerances. Build separate commands for data preparation, inference, aggregation and verification; record failures instead of deleting them. Separate actual end-to-end results from replay of stored intermediate values. A reproduction of reported arithmetic validates a narrower layer.

## Timing and validation (4 min)

For a serial pipeline with stage latency $t_i$, $t_{serial}=\sum_i t_i$ (subject to transfer/scheduling overhead). In a pipelined execution, throughput can be constrained by slowest stage and shared compute, not necessarily reciprocal total latency. Measure latency distributions and throughput separately under specified warmup, hardware, synchronization and workload. Mean latency alone hides tail behavior. With 8 Hz input, the nominal sample interval is 125 ms; meeting the nominal deadline requires evidence about the actual full execution path, not video export settings.

Illustrative stages 25, 60, 30, 15 ms sum to 130 ms, greater than 125 ms if serial. Optimizing the 15 ms stage by 50% yields 122.5 ms nominal sum, but real transfer costs and tail latency may still miss deadlines. This is reasoning practice, not measured Phase 12 performance.

Use predeclared reproducibility tolerances. Exact hashes are appropriate for frozen artifacts; floating-point inference across hardware may require numerical thresholds and task-level checks. Validate counts, timestamps, transform direction, state age, finite numbers and metric contracts independently.

## Preparation exercise (3 min)

The [portable AB08 summary replay](../../../REPRODUCIBILITY.md) is a bounded example: read a selected aggregate register, recompute the before/after difference, verify the frozen 2% rule. It ran in a fresh exported repository in the previous packaging work. It is **not** raw-cell reconstruction, actual perception inference, or Phase 12 end-to-end qualification.

Design a future clean test: choose one frozen input cohort, one model checkpoint, one config, a documented command, outputs, and expected checks. State which stages are reproduced and which are replayed. Explain why one good report is not road-ready evidence.

### Knowledge check (2 min)

1. Why must timestamps and frames be part of an interface contract?
2. Distinguish latency from throughput.
3. Does a matching aggregate SHA prove that inference is reproducible?
4. Why separate replay and raw-input inference?
5. What should remain unknown if an upstream measurement is unsupported?

### Answers

1. Otherwise a state can be compared at the wrong time or interpreted in the wrong coordinate system.
2. Latency is time for one item to complete; throughput is items completed per unit time.
3. No, it verifies that one artifact agrees with a recorded file.
4. Replay validates a stored downstream computation; raw inference tests upstream code/model/data/environment too.
5. Preserve invalid/unknown status instead of substituting a confirmed physical observation.

### Evidence navigation

- [Phase 11 research gaps](../phase-11/Technical_Report.pdf#page=46).
- [Phase 10 timing scope](../phase-10/Technical_Report.pdf#page=78).
- [V2 reproducibility instructions](../../../REPRODUCIBILITY.md).
- [Phase 12 status](README.md): no final PDF is claimed.
