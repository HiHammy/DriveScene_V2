# Phase 10 final research closure campaign — 2026-12-18 (Central)

## Owner authorization and boundary
Michael authorized all three remaining workstreams and explicitly allowed delegated research: independent/reference validation, motion forecasting, and computation/measurement-cadence efficiency. Research only, local/private footage, no road deployment, no release/promotion. Original A–N pilot and all post-pilot runs remain immutable. No new PDF until results reviewed. Use separately versioned evidence and scripts; failures retained. No extra arbitrary sweeps or data acquisition without a concrete question.

## A — Are the measurements telling the truth?
- Audit actual 10M and 365-frame blind packets, provenance, label state, and available reference data.
- Use retained official nuScenes reference-backed camera projections and frozen historical cohorts to measure alignment between detector-proxy and annotation-backed detector/tracker scores. Explicitly distinguish historical confirmation from a fresh untouched test; avoid document/label leakage, use identical support and coverage.
- Frozen raw labels may be used only for evaluation as appropriate. No model-generated or AI-reviewed label is independent human truth. Tesla camera/pose and identity metrics remain unvalidated without human labels and independent drive splits.
- Produce a bounded, actionable human annotation and new-drive holdout protocol. A blocked scientific gate does not negate technical completion. Do not create invented labels.
- Decision: quantify agreement/disagreement with reference, report denominators and failure cases; define what proxy can and cannot support.

## B — Resolve motion-forecasting uncertainty
- Train causal regime/uncertainty-aware candidate only on original retained nuScenes training cohort; development selection and frozen choice before historical confirmation; no tune-on-confirmation or new independent test claim.
- Compare hold/constant-velocity and standard/gated KF and robust candidate where features exist. Match labeled anchors, report displacement vs absolute position errors, motion-group errors, tails and scene-level denominators. Test coordinate consistency only where it is physically supportable; Tesla pixel proxy remains diagnostic. Do not promote if candidate loses key baselines; a negative result is acceptable.
- Save executable protocol, input hashes, model/configuration, per-anchor results, summaries and figures.

## C — Can we reduce real computational cost without sacrificing quality?
- Freeze 4/6/8 Hz fixed and causal adaptive policy, avoiding oracle dense detection/masks for skipped frames. Define policy from past states and cheap current image evidence only. Development tuning/selection and separate previously inspected comparison groups (not independent Tesla holdout).
- Report same-frame dense reference agreement, coverage, unmatched predictions, common support center residual and tail. Pragmatic proxy success criterion: <=2 percentage point agreement loss relative to D8 baseline on fixed matched evaluation frames with reduced measurement calls, plus actual controlled full-pipeline latency/throughput savings where feasible. Report possible stale tracks, timing scope/warm-up/hardware and actual scheduling.
- No proxy conflation with true accuracy; no inference-cost claim from cached replay alone. If no candidate meets criterion, close the optimization as a negative result; do not keep tuning arbitrarily.

## Closure criteria
1. Every eligible workstream has immutable frozen protocol, completed/blocked receipt, actual denominators, replay and/or reference integrity checks, plots and underlying tabular evidence, and a clear result (including negative result).
2. Independently verify all new summary/protocol hashes and prior audited aggregate receipts; document any discrepancy rather than silently repair scientific definitions.
3. A promotion decision is distinct from technical/research closure. No new untouched Tesla drive split, verified human labels, or metric calibration implies NO_PROMOTION. We may close Phase 10 as a rigorous research study with such limitations explicitly documented; do not promise validated road performance.
4. Stop arbitrary new experiment generation after these questions are resolved to the extent supported by available reference/data. Compile final report outline, quantitative results, negative findings and residual gaps for Michael to review and study. No PDF or public publication during this campaign unless specifically requested.

## Workload controls
One GPU lane reserved for cadence; CPU validation/forecast low-priority bounded workers, conservative thread limits, independent unique run directories. At preflight C: ~133 GiB free, WSL 15 GiB available, RTX 2080 SUPER 8 GiB with ~2.2 GiB used by desktop. Preserve >=85 GiB disk reserve; no unrelated downloads or private export. No destructive overwriting. Root consolidates project log and completion receipt. 
