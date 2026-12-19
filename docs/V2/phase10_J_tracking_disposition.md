# 10J causal tracking/cadence ablation  -  disposition (2026-12-18)

**Source-alignment caveat:** This document preserves the original analysis. Four cache-linked clips were later found to have shifted decoded content; use the separately corrected 10L_aligned_downstream_v1 full-cohort summaries for exact-source-linked results. See phase10_L_robustness_disposition.md and phase10_expanded_closeout.md.
Technical PASS on first attempt. 30 clips * 18 combinations, 53,460 updates, 222,597 emitted detection-linked rows, 342,794 state/covariance rows, 75,024 variant-specific overlap-link rows, six 50-frame fixed comparison videos. All 30 checkpoint hashes, 18 variant schedules, exact 50 common endpoints, positive timestamp increments, distinct per-frame track/detection IDs, state shape/count/finite values, readable figure/video frame counts verified. Original 10A-F preserved; exact original tracker logic with measured container time and frozen cache separately named.

Common original 2Hz endpoints; equal-clip medians (eligible clips differ because empty detector/link denominators are NA).
| Cohort | Association / D / M Hz | High-conf emitted coverage | Both proxy endpoints emitted | Same assigned ID among both | Same assigned ID among all proxy links |
|---|---|---:|---:|---:|---:|
| Primary | Classical / 2 / off | .849 | .938 | .997 | .924 |
| Primary | Appearance / 2 / 2 | .885 | .950 | .980 | .920 |
| Primary | Appearance / 2 / 8 | .885 | .945 | .973 | .905 |
| Primary | Appearance / 4 / 4 | .922 | .972 | .977 | .940 |
| Primary | Appearance / 8 / 8 | .952 | .990 | .964 | .951 |
| Supplement | Classical / 2 / off | .640 | .955 | 1.000 | .939 |
| Supplement | Appearance / 2 / 2 | .724 | 1.000 | 1.000 | .985 |
| Supplement | Appearance / 2 / 8 | .720 | 1.000 | 1.000 | .985 |
| Supplement | Appearance / 4 / 4 | .824 | 1.000 | .985 | .985 |
| Supplement | Appearance / 8 / 8 | .933 | .985 | 1.000 | .985 |

Exact overlap candidates: 3,814 primary and 354 supplement links per variant; linked detections are geometric, high-conf same class, IoU>=.30, not physical identity. Across all rate variants the common endpoint links are identical; 18 repeats are not independent links. Appearance vs classical with D2 motion off improves primary paired high-conf coverage median +3.14 percentage points (22 eligible clips) and supplement +6.33pp (6), but paired same-assigned-ID/all median delta 0 in both. At fixed D2 appearance, increasing GMC 2->8 yields paired median delta zero for high-conf coverage and same/all on both cohorts. No claim finer GMC improves tracking. At fixed M8 appearance, D2->8 improves paired coverage +6.31pp primary (22 clips) and +17.37pp supplement (6); same/all paired median +1.85pp primary (22), zero supplement (5). More detection updates change time to two-update confirmation, opportunity counts and track dynamics. E.g., primary local emitted ID count/minute median 40.38 at appearance D2/M2 vs 50.65 at D8/M8, not unique actors or confirmed fragmentation. Higher endpoint coverage can coexist with worse conditional persistence; no automatic promotion.

Scientific disposition DETECTION_LINK_AND_LOCAL_ID_CONTINUITY_PROXIES_NO_HUMAN_IDENTITY_TRUTH. No independent identities, IDF1, MOTA, switches, physical trajectory or safety claims. Preserve exact per-variant raw/filtered boxes, states, all-update/common counts, CPU times, motion provenance, link ledgers, support and paired deltas; figure and private fixed overlays in 10J_tracking_v1. Next 10K causal image-space forecasts against future detector-agreement link proxy only; no verified human target trajectory.
