# Phase 1 visual technical review - preserved outline and figure index

The user approved the revised illustrated chat walkthrough in principle (2026-12-15) and requested preservation of all data and artwork before PDF creation. The assistant's completed review ended at section 22; client-side streaming display cannot be verified. This file is an index/condensed companion, not a verbatim export. Full original experiment narrative is in phase1_project_log.md and final_report/main.tex.

1. Project roadmap: Phase 0 baseline freeze; Phase 1 semantic road/lane; Phase 2 metric geometry; Phase 3 occupancy; Phase 4 tracking; 5 persistent world model; 6 motion-state; 7 trajectories; 8 uncertainty/conflict; 9 CARLA; 10 personal footage; 11 ablations; 12 integration and defense. Figures 1-2.
2. V1 baseline and representation differences: object detection, semantic pixels and structured lane identity. Figure 3.
3. Four-class semantic segmentation, pixel scores and argmax, 288x512 resolution. Figures 4-5.
4. BDD100K 8k/1k/1k train/development/designated holdout; headline results are development, not holdout. Figure 6.
5. IoU=TP/(TP+FP+FN); foreground mIoU excludes background; class imbalance makes pixel accuracy insufficient. Figures 7-8.
6. Controlled V1 baseline then 8k DeepLabV3-MobileNetV3: weighted cross entropy plus foreground Dice, 8 head-only and 20 fine-tuning epochs; lane IoU .1387 -> .2120; foreground mIoU .3298 -> .4904. Figures 9-10 and extra 10b.
7. SegFormer-B2: hierarchical Transformer encoder, lightweight decoder, 4 head-only + 8 full fine-tuning epochs, same split/resolution; original run 441.06 minutes. Figures 11-12.
8. Historical semantic progression: lane IoU .1387/.2120/.3524; foreground .3298/.4904/.5995. SegFormer best lane and foreground checkpoints differ; architecture and training configurations differ, not pure attention ablation. Figure 13.
9. Missing exact historical checkpoint; 12-epoch recovery run on RTX 2080 SUPER; development foreground .601028, lane .350115; not identical weights. Full-precision training CSV preserved. Figures 14-15.
10. Recovered class-level metrics and original better/typical/poor examples, per-image intersection/union data. Figures 16-17. 945 annotated-lane images, 8 with zero intersection; 55 no annotated lanes, 23 with false predictions. Original 12 panels saved.
11. Semantic mask is not lane topology, ego-lane identity, or actor-to-lane association. Figure 18.
12. UFLD V2 fixed-slot feasibility audit: 5,178/9,000 >4 raw boundaries, 3,790/9,000 after exploratory grouping; max grouped 25; no large training. Figures 19-21.
13. CLRerNet lane-prior approach and validated CUDA setup; smoke test 0.74 s model step. Figure 22.
14. BDD poly2d line/Bezier control semantics; original parser discarded point types. Correct cubic Bezier formula; interactive figure static at t=.5 in export. Figures 23-24.
15. Avoid invented bottom extrapolation and wrong row indices; corrected visible segments on 72 rows. 36,361 source markings audited; 501-image round-trip, zero failures. Figures 25-26.
16. Corrected eight-image memorization: 40 targets, DLA-34 pretrained, batch 4, 100 epochs, AdamW 0.0006; poor learned geometry on training images despite valid targets/optimizer. No-go for current formulation, not universal architecture failure. Figures 27-28; original roundtrip and failure images preserved.
17. Later isolated classical OpenCV supplement; paint filtering .023699, fitted boundaries .004370, improved line-segment .094347 on 800 selected dev images after 200 tuning; comparisons not matched independent test. Figures 29-31.
18. Robust fitting diagnostic: synthetic 20% contamination LS 10.851 px vs RANSAC .943; 40% 15.687 vs 3.692; privileged association, not end-to-end detector accuracy. Figures 32-33.
19. Phase 1 feeds Phase 3 semantic gating: depth-only 85.55% FREE recall/15.18% false-FREE; broad semantics 61.58%/5.44%; integrated candidate 61.02%/4.26%, additional actor vetoes. Figures 34-35.
20. Conclusion: semantic research milestone completed; structured lane instances, ego-lane assignment, connectivity/topology unresolved. No claim of production readiness.
21. Study checklist: segmentation/instance distinctions, IoU/mIoU, CE/Dice, CNN/ASPP, attention, transfer learning, representation audits, Bezier, memorization tests, RANSAC, split governance and error propagation.
22. Visual review status: all 35 numbered figures + extra DeepLab chart, 25 conceptual and 11 measured figures, PNG/SVG redraws, 14 original measured examples. Figure 17 replaces conceptual example cards with actual original screenshots. Exact chat UI export unavailable. Contact sheets reviewed; chart legends repositioned after QA. No Phase 1 PDF generated pending user review.

Data: results/v2/phase1_review_graphics/04_plot_source_data/; phase3_review_graphics/10_plot_source_data/. Original evidence archive: Windows Downloads/DriveScene_V2_Raw_Evidence. Source scripts: src/v2/export_phase1_review_graphics.py and export_phase3_plot_source_data.py. See raw_evidence_retention_standard.md.
