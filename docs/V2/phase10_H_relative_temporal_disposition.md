# 10H relative-depth temporal agreement -  disposition (2026-12-18)

**Source-alignment caveat:** This document preserves the original analysis. Four cache-linked clips were later found to have shifted decoded content; use the separately corrected 10L_aligned_downstream_v1 full-cohort summaries for exact-source-linked results. See phase10_L_robustness_disposition.md and phase10_expanded_closeout.md.
Technical PASS, reference-free sparse relative signal agreement only. No metric depth truth or aligned true-distance accuracy. The existing frozen Depth Anything V2 ViTS cache contains 5,910 stride-4 relative maps; exact nested indices, source hashes, and 10G container dt retained. Temporal diagnostic completed first attempt, 10,290 pairs, 9,233 valid affine fits (89.73%), 2,362,680 finite raw correspondence rows, 90 fixed case plates. Independently verified every per-clip checkpoint hash, exact pair counts, NPZ shape/count/finite values, PNG decode and result receipt.

| Cohort | Nominal Hz | Fits / attempted | Background paired raw / affine-aligned | Actor-box paired raw / affine-aligned |
|---|---:|---:|---:|---:|
| Primary 24 | 2 | 1005 / 1176 | .01015 / .00816 | .01327 / .01608 |
| Primary 24 | 4 | 2171 / 2352 | .00912 / .00681 | .00971 / .01087 |
| Primary 24 | 8 | 4200 / 4704 | .00764 / .00604 | .00792 / .00880 |
| Supplement 6 | 2 | 197 / 294 | .01134 / .00915 | .00751 / .01504 |
| Supplement 6 | 4 | 519 / 588 | .00911 / .00738 | .01496 / .01170 |
| Supplement 6 | 8 | 1141 / 1176 | .00871 / .00716 | .01069 / .00899 |

Values: medians of clip medians on common available fits within each comparison, residual normalized by earlier frame's relative-signal p95-p05. Actor eligible clips differ across cadence (primary 21/24; supplement 3/6, 5/6, 6/6), so across-rate differences are descriptive only. Background eligible primary 23/24, supplement 6/6. Points are dependent sparse optical-flow survivors, not independent truth, and changed viewpoint or object motion can change true depth. Alignment reduced aggregate background disagreement but increased actor-box residual in primary at each cadence and supplement at 2 Hz. Do not equate improved relative consistency with depth accuracy or promotion. Background Spearman equal-clip medians primary .976/.981/.983 and supplement .966/.975/.984; rank agreement of predicted signal, not verified distance ordering.

Attrition reveals hard counterexamples: P10_010 zero valid fits at all rates because median fit/test background counts only 3/3 while median box-covered count 386 (actor mask coverage, not proven dynamic); P10_011 155/343 valid fits with median background split counts near/below threshold. P10_004 49/49 at 2 Hz, 96/98 at 4 Hz, but only 3/196 at 8 Hz; median FB survivors 154,156,15 respectively. This is real observed correspondence attrition, its cause unverified; no thresholds changed and no omitted clips. Retain as a follow-up lead in VO/cadence study. Fixed condition brightness/saturation proxies saved, not verified glare/night labels; primary 2 Hz has zero >=2% saturated pairs, so no inference for that empty stratum.

Local evidence: Phase10_Expanded_Evidence/10H_relative_temporal_v1 with raw NPZ, pairs CSV, per-clip/condition/cohort summaries, fixed case plates and cadence PNG. Relative maps in 10H_relative_depth_cache, hashes and protocol linked. No metrics of physical proximity, road readiness, or true motion.
