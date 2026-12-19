# 10K causal image-space forecast -  disposition (2026-12-18)

**Source-alignment caveat:** This document preserves the original analysis. Four cache-linked clips were later found to have shifted decoded content; use the separately corrected 10L_aligned_downstream_v1 full-cohort summaries for exact-source-linked results. See phase10_L_robustness_disposition.md and phase10_expanded_closeout.md.
Technical PASS on first attempt. 17,050 base anchor-horizon keys x 18 variants=306,900 rows; 253,470 past-history eligible; 193,212 repeat variant chain-survived rows (10,734 base keys, not independent); 179,892 joint eligible. Two primary clips P10_004/005 had zero high-confidence common anchors, preserved as empty-schema evidence. Six fixed case selections, five available plates (one unavailable; no replacement). All checkpoint hashes, exact row keys, masks/NaN slots, positive time deltas, forecast array shapes and independent recomputation of final centroid residual within float32 storage tolerance verified. Timing and target movement aggregate, omitted from originally generated cohort CSV because suffix selection only included _median fields, reproducibly derived in audit_timing_movement_summary.csv (source/derived hashes, separate script, original results unchanged).

Absolute endpoint detector agreement (pixels; medians of per-clip medians for identical matched CP/CV/KF within each row):
| Cohort | Variant | Nominal horizon | CP | CV | KF | Joint anchors / all | Eligible clips |
|---|---|---:|---:|---:|---:|---:|---:|
| Primary | Classical D2 M0 | .5s | 7.52 | 6.50 | 7.09 | 3348/5224 | 21 |
| Primary | Classical D2 M0 | 2s | 19.26 | 20.85 | 24.28 | 2505/4903 | 21 |
| Primary | Appearance D2 M2 | 2s | 19.26 | 21.36 | 24.51 | 2542/4903 | 21 |
| Primary | Appearance D8 M8 | .5s | 7.90 | 6.90 | 12.31 | 3659/5224 | 21 |
| Primary | Appearance D8 M8 | 2s | 20.49 | 21.68 | 41.32 | 2631/4903 | 21 |
| Supplement | Classical D2 M0 | .5s | 8.42 | 7.97 | 8.08 | 302/618 | 5 |
| Supplement | Classical D2 M0 | 2s | 17.19 | 26.24 | 27.91 | 229/584 | 3 |
| Supplement | Appearance D8 M8 | .5s | 8.42 | 8.25 | 10.24 | 331/618 | 5 |
| Supplement | Appearance D8 M8 | 2s | 17.19 | 25.54 | 48.06 | 240/584 | 3 |

At 2s appearance D8/M8, paired within-anchor equal-clip median KF-minus-CP +11.51 px primary and +22.16 px supplement; CV-minus-CP +.87 / +1.95 px. This is a negative detector-agreement result, not verified forecast error. At .5s CV-minus-CP paired median -.27 px primary / +.15 px supplement. KF displacement residual at 2s D8/M8 41.22/49.30 px, distinct from absolute center residual 41.32/48.06. Finer M at D2 (appearance M2->M8) paired common-anchor 2s KF median delta +.05px primary (2531 anchors/21 clips), +16.05px supplement (230/3), CV median zero on both; D2->8 fixed M8 KF +.64/+0.02px; do not interpret differing eligible subsets or medians as causal accuracy. No promotion.

Selection is substantial: primary chain survival 3814/5224 (.5s) ->2712/4903 (2s); supplement 354/618 ->250/584. Target chain is same-class overlap proxy, detector-confidence and visibility-conditioned, not independent identities or ground truth. Candidate high overlap favors small/slow image motion; CP can appear strong because of this. No inference of physical trajectory, speed, scale, TTC or safety. Actual recorded container dt used for analytical offline prediction of known requested sample time, not exposure/ego clock. All raw forecast paths, timing/horizon, attrition, matched comparison deltas and cases remain local in 10K_causal_forecast_v1. Next 10L.
