# Phase 4 dataset scale-up  proposed, not started

2026-12-15. User approved the review direction and requested larger-dataset experimentation before the final PDF. Preserve the small-data development history and negative results; the final report can condense early experiments but must not omit material comparisons or select results retrospectively. Review archive verified again: 449 files. No existing evidence overwritten.

## Availability and preliminary eligibility
850 scenes, 34,149 annotated keyframes per camera; 6 complete camera directory counts, 204,894 images. Current single-camera training: 26 scenes, 1,046 keyframes, 9,982 supervised pairs. Cross-camera: 8 scenes, 321 keyframes, 613 pairs, 70 positives; handoff 345 pairs, 33 positives. Previously evaluated 40 Phase 4 holdout scenes remain excluded from further learning/tuning. Phase 4 split manifests cover 90 trainval scenes in 45 recording logs. 195 scenes in 23 logs remain outside those Phase 4 logs. Conservatively excluding Phase 3 independent benchmark logs too leaves 53 candidate scenes in 6 logs (2111 keyframes). This is only preliminary eligibility, not a sealed split or proof of no historical exposure. Before any full-scale run audit all Phase 1-4 exposures, mini overlap, recording-log overlap, official split membership and source files. If a cross-phase untouched test cannot be secured, disclose prior phase use and reserve a new task-specific test or acquire additional independent data. Never claim foundation-model pretraining independence.

## Proposed research protocol
- Preserve original checkpoints, configs, archives and metrics. Do not overwrite or retune the consumed holdouts. Use all eligible available data across training/development/test rather than train on every scene.
- Freeze a recording-log-disjoint training/development/test allocation before inference or training; exclude historical holdouts from training/selection, preserve old results as historical benchmarks. Stratify by location, lighting, class and camera overlap as feasible. Record actual counts rather than force an arbitrary ratio. If constraints conflict, choose more conservative separation and state the tradeoff.
- Run a representative cache pilot to measure actual time, GPU memory and disk usage. Retain camera/frame IDs, image hashes, detections, appearance features, metric points/uncertainty where applicable, labels, candidate costs, predictions, losses, checkpoints and per-frame outputs. Stream/cache in resumable shards; avoid saving redundant full dense arrays unless required for reproducibility. Document raw array schema, shape, dtype and provenance.
- First scale supervised single-camera pair association, cross-view overlap, and temporal handoff independently. Use existing frozen detector and encoders for controlled comparison. Compare small and large training data with same architecture, optimization budget documented, same new test cohort and matching evaluation protocol. Suggested nested learning curves (existing size, intermediate, largest eligible); exact counts and thresholds frozen before testing.
- Keep DS-Track-A, DS-Track-X, classical and external baselines as frozen comparators. Compare HOTA, IDF1, MOTA, switches, precision/recall, class/range failures, conditional overlap and handoff with support counts and duplicate/false link rates. Require independent generalization and predeclared promotion gates. If learned model still fails, report it.
- Full six-camera input availability does not authorize an integrated surround system claim. Begin with front/front-right for controlled scale-up, then evaluate additional pairs only as a separately specified experiment. Higher-rate sweeps not present in full keyframe archive.
- Update study guide and final report only after scale-up evidence reviewed. Include data-scale learning curve, actual examples, failure analysis, source and raw data catalogs. No Phase 5 work.

## Status
Planning only. No new inference, training, split freeze, download or PDF. User to discuss scope before execution. No runtime estimates asserted without a pilot.

## Frozen 4P allocation and retention
{
  "train": {
    "scenes": 257,
    "logs": 16,
    "frames": 10348
  },
  "development": {
    "scenes": 55,
    "logs": 4,
    "frames": 2223
  },
  "test": {
    "scenes": 46,
    "logs": 5,
    "frames": 1832
  },
  "excluded": {
    "scenes": 492,
    "frames": 19746
  }
}
Original train scenes preserved; excluded logs include official validation, prior holdouts and mini. Pilot two training scenes only; no test access before model freeze. User approved 35 GB incremental permanent target and selective retention; existing evidence unchanged. Two external 1 TB SSDs available for later redundant backup, not currently connected or used. Compact per-scene caches, no dense map persistence; keep raw labels, features, predictions, configs and representative diagnostics.
