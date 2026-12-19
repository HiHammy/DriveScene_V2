# 10I motion feasibility -  disposition (2026-12-18)

**Source-alignment caveat:** This document preserves the original analysis. Four cache-linked clips were later found to have shifted decoded content; use the separately corrected 10L_aligned_downstream_v1 full-cohort summaries for exact-source-linked results. See phase10_L_robustness_disposition.md and phase10_expanded_closeout.md.
Technical PASS under infrastructure-only revision 10I_motion_v1_iofix, original failed attempt records preserved. 30 clips / 10,290 frozen affine steps / 7,560 essential hypothesis rows (2,520 matched steps x 3 hypothetical focal models) / 1,080 matched chains. All 30 checkpoint hashes, exact per-rate counts, unique geometry keys, positive container dt and 30 fixed case PNGs independently verified. Original 10F unaffected.

| Cohort | Nominal Hz | Full frozen affine accepted / attempted | Matched chains accepted | Essential diagnostic gate at hypothetical 90deg |
|---|---:|---:|---:|---:|
| Primary | 2 | 704/1176 | 175/288 | 114/288 |
| Primary | 4 | 1687/2352 | 200/288 | 213/576 |
| Primary | 8 | 3819/4704 | 210/288 | 334/1152 |
| Supplement | 2 | 79/294 | 20/72 | 45/72 |
| Supplement | 4 | 327/588 | 33/72 | 103/144 |
| Supplement | 8 | 897/1176 | 44/72 | 175/288 |

The exact frozen GMC gates and masked detection boxes (raw conf 0.1) accepted more often at higher cadence, including matched chain endpoints. This is not proof of correct motion, actual pose or tracking accuracy. 10F all-pixel chain variant differs in mask policy and is not numerically interchangeable. The essential alternative used H's sparse background proxy (conf .35 box exclusion), disjoint fit/test points, and three hypothetical FOVs. Diagnostic gates differ between models and are not a ranking of pose accuracy. Example: primary 8Hz 546/1152 homography-dominant match steps, essential gate 299-334/1152 across hypothetical focal models; supplement 8Hz 24/288 homography-dominant, gates 153-175/288. Such support is conditional on presumed K, visibility and geometry.

Focal-sweep translation-direction sensitivity: primary p95 max direction spread 175.46/121.38/153.61 degrees (166/349/711 common recovered matched steps at 2/4/8 Hz); supplement 101.44/78.46/48.14 degrees (51/128/279). Median spreads notably smaller (primary 8.45/7.61/7.91deg). This is a material warning against selecting a focal hypothesis by convenience. No independent camera geometry, metric scale or trajectory reference. Reverse fit uses the same correspondences and is not independent truth; near-zero median reverse closure does not establish accuracy. Median held-out affine endpoint and essential Sampson residuals quantify different observables and must not be compared as pose errors.

Retain full step transforms for 10J with identity fallback explicitly invalid when GMC rejects; do not replace frozen tracker motion with essential pose, no promotion. 10I scientific disposition HYPOTHETICAL_RELATIVE_MOTION_NO_REFERENCE_POSE_OR_SCALE. Raw CSV, case PNG, summary plot, input/cache hash bindings, original failed logs and infrastructure-revision receipt are private under Phase10_Expanded_Evidence. Next: 10J causal matched-cadence association, actual time deltas, normalized identity continuity proxies, independent human truth pending.
