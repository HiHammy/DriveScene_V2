# DriveScene V2 - User requirements and continuity register

Last reconciled: 2026-12-14 (Central time), after Phase 3 closeout at 2b207dd.
Purpose: retain user decisions, questions, requests and unresolved items independently of chat availability. This is a curated register, not a verbatim transcript. Update it alongside phase logs whenever the user changes scope or preferences.

## 1. Authorization and workflow (user-directed)
- Desktop Commander access is not blanket permission. Operate only within the task authorized by the user; do not modify unrelated projects or launch unrelated work.
- The user delegated Phase 3 implementation decisions and requested that the assistant lead the engineering work, then stop for review/study/defense.
- Obtain explicit permission BEFORE any new run estimated at 30 minutes or longer. Explain purpose, estimated runtime, data, compute/resources, and alternatives; estimates are not guarantees. User authorized the approximately 45 GB trainval keyframe download and follow-on benchmark specifically.
- Continue already-authorized dependent steps without asking again merely because a step finished. After the full benchmark, proceed with failure analysis, final measured visualization, documentation, evidence retention and Git closeout; this sequence is complete.
- Preserve logs and report context as work happens. Before advancing phases, reconcile outstanding user questions, requests, assumptions, decisions, failures, and evidence into durable project documentation.
- No Phase 4 implementation has been authorized by the latest request to catch up and reconcile documentation; next planned milestone is the Phase 3 technical review.

## 2. User questions and decisions (recovered from prior conversations)
| Question/request | Answer/decision and status |
|---|---|
| Is the OpenCV/classical lane pipeline easier/harder, better/worse than V1, and can we replicate and understand the algorithm? | Separate exploratory work, not adopted. Classical benchmark reported best mask IoU 2.37% (1,000 dev images), improved 9.43% on a frozen 800-image subset; SegFormer historical lane IoU 35.24% is not a matched-subset comparison. Clean-highway overlays alone are insufficient; difficult-scene and oracle-mask geometry failures remain. Source report path from prior chat: C:/Users/Michael/Downloads/ClassicalLane_Test_20261214/EXPERIMENT_SUMMARY.md (verify directly before citing). Math/algorithm review remains open if revisited. |
| Why use nuScenes rather than BDD100K; should the project switch datasets? | No. BDD100K remains the 2D semantic/detection/tracking continuity dataset. nuScenes adds calibrated geometry, poses, metric LiDAR and 3D annotation evaluation. Reference LiDAR/annotations must not leak into camera prediction. |
| Can we use a bigger evaluation set and obtain more meaningful statistics? | Approved and completed: 146 official validation scenes, 5,857 keyframes; exclude all mini overlap; frozen candidate; scene-cluster bootstrap and range breakdown. No tuning against this consumed test. |
| Can we make the camera + YOLO + SegFormer visual easier to inspect? | User liked this style and requested clearer legend/playback layout. Final measured six-panel sequence uses legend above player overlay; 120/120 frames decoded; preserve video and its source evidence. User review still pending. |
| Can the assistant lead implementation and then teach/review the work? | Yes. Implementation completed; review is the next milestone, not automatically another coding phase. Prepare elevator pitch, five-minute explanation, ten-minute explanation, and full technical paper/log-level explanation. Do not imply these were already delivered. |
| What should happen after benchmark completion? | User explicitly said proceed without waiting. Failure analysis, visualization, evidence archive, report and Git checkpoint completed at 2b207dd. |
| Can we avoid losing user requests when chats time out? | Maintain this register, cross-link relevant phase log entries, record new decisions and open questions before phase transitions. Latest explicit request: 2026-12-14 23:03 Central. |

## 3. Presentation and study expectations
- Preserve representative successes and failures, raw metrics, manifests, screenshots, plots, videos, and exact artifact paths. Distinguish conceptual graphics from actual measured outputs. Do not invent visuals or results.
- Explain math, geometry, algorithm choices, what inputs/outputs mean, why each baseline or ablation was selected, and why unsuccessful alternatives were rejected. User should be able to defend the project without relying on assistant-generated code.
- Explain how every phase feeds the integrated system, not a set of disconnected demos; follow final_report_context_notes.md.
- For long training instructions, include a workload-specific runtime estimate and note variation by hardware, batch size and early stopping; use compact periodic milestones, not a line per sample.

## 4. Explicitly open at Phase 3 handoff
- User technical review / study / defense: all four explanation lengths above; include projection and coordinate math, sparse reference assumptions, evidence arbitration, temporal warp and pose source, evaluation denominators, split hygiene, bootstrap, failures and downstream implications.
- Clarify exact Phase 4 design and approval after review. Compare a custom temporal tracker with V1 ByteTrack; do not treat surface measurements as physical centroids or current occupancy as a persistent map.
- Research limitations, not completion blockers: near-field false-FREE, low occupied recall, long-range degradation, sparse UNKNOWN-heavy reference, surface-vs-footprint mismatch, external pose dependency for temporal warp; CARLA dense validation reserved for Phase 9. Improvements require development data and a new sealed test.
- Git contains source and selected evidence, not the large datasets, model weights or local media archive. Preserve these; full external backup is not verified.
- This register was reconstructed from available conversation retrieval and project files, not a full original chat export. Additional user requests may exist in the timed-out chat; append them if recovered. No need to ask the user to repeat documented facts.

## 5. Where to update
- Experiment details: phase1_project_log.md, phase2_project_log.md, phase3_project_log.md (later create the corresponding phase log).
- Cross-phase explanation requirements: final_report_context_notes.md.
- User decisions and open questions: this register.
- Phase 3 measured results and reproducibility: artifacts/phase3/ and final_report/phase3.tex.

## 6. Follow-up source verification
- Verified the classical experiment report on the Windows machine. A copy is preserved as artifacts/classical_lane_exploration.md; source file remains unchanged. In addition to the metrics above, the report records the oracle support-density ablation, oracle lane-instance fitting, RANSAC contamination control, oracle row association and adaptive vanishing-point ROI. Adaptive ROI improved optimistic annotation support from 9/1,000 to 20/1,000; neither is verified ego-lane accuracy. These are separate exploratory experiments, not Phase 3 candidate inputs. The checkpoint gap noted in that report was subsequently addressed by metric reproduction of SegFormer in Phase 3 (not recovery of the identical original weights).
- Phase 1 log contains repeated historical sections; retained as-is rather than deleting provenance. Phase 3 report source exists and is included by final_report/main.tex. Current compiled report PDF was not verified during this reconciliation; do not treat the earlier Phase2Complete.pdf as a Phase 3 report.
- Frozen YOLOv8m, adapted depth-head and recovered SegFormer files exist locally. The Phase 3 experiment used the recovered foreground checkpoint (lane IoU .350115), not the historical best-lane checkpoint (.3524).

## 7. Recover V1 Project State reconciliation (2026-12-14 23:36 Central)
- Recovered the Dec 14 classical-lane discussion: user authorized a bounded isolated experiment on the same footage, without V2 changes/retraining, and requested documentation for V2 and comparison with prior lane work. The full 11-experiment report had already been archived; the missing Phase 1 cross-reference and final-report requirement are now added.
- User requested a Phase 3 data summary before deciding whether to authorize further data collection. No further experiments or Phase 4 implementation authorized by that request. Preserve the current frozen independent benchmark and distinguish additional sample volume from additional evidence types.

## 8. Phase 3 supplemental diagnostic (2026-12-14 23:40 Central)
- User approved the bounded root-cause investigation after seeing Phase 3 results and asked ETA. Completed the 81-frame development diagnostic; 17.60 s evaluation, 26.65 s process runtime. Results, caveats, class coverage and reproduction steps recorded in Phase 3 log. No additional data collection, training, or independent benchmark changes. Next: review findings with user before Phase 4.

## 9. Technical review artwork preservation (2026-12-14 23:56 Central)
- User liked the inline explanatory illustrations and requested a single folder containing all diagrams and plots. Exported redraws as PNG/SVG with source and manifest, plus original measured examples; Windows Downloads and Phase 3 worktree copies verified. Prefer this visual style in subsequent technical reviews. No PDF requested.

## 10. Visual evidence retention and curation (2026-12-15 00:06 Central)
- User explicitly wants both exploratory technical diagrams and original measured visual evidence, including model overlays and separate better, typical and poor examples for presentations. Retain original screenshots/videos, preserve provenance, and provide easy-to-find curated clips rather than only summary graphs. Sparse-reference figure approved after revision; keep visible cell borders and legend.

## 11. Technical understanding outstanding (2026-12-15 00:14 Central)
- User has elected to defer Phase 3 study; most concepts are not yet understood. Implementation and evidence closeout are complete, but technical mastery and independent defense are explicitly open. Resume study later using the saved graphics, measured examples, and phase3_project_log.md; do not infer mastery from milestone completion. No Phase 4 implementation authorization given in this request.

## 12. Standalone phase study guides (2026-12-15 00:16 Central)
- User requested self-contained PDF study guides, starting with Phase 3 only. Write for an unfamiliar technical reader, not just the user; include all 12 phases briefly, distinguish the current phase and dive into it. Embed prior conceptual images, measured plots and camera output examples. Phase 3 guide complete (29 pages, 42 figures); later create Phase 1 and 2 guides using recovered artwork or generate additional diagrams where necessary. Preserve these as study resources separate from the final formal report.

## 13. Phase 1 and Phase 2 visual study guide preparation (2026-12-15 00:30 Central)
- User reviewed the Phase 3 PDF favorably, with minor adjustments possible later, and requested the same treatment for Phase 1 and Phase 2. Before rendering either guide, inventory existing measured evidence and plan additional conceptual graphics in the Phase 3 style. Each guide should stand alone for an unfamiliar reader, introduce the complete 12-phase roadmap, explain its own phase in depth, and distinguish conceptual illustrations from actual model outputs and measured plots.
- Initial inventory: Phase 1/2 original worktree contains 64 visual files (47 lane/CLRerNet images and 17 geometry/depth images); Phase 3 recovered SegFormer development evaluation includes 12 additional visualization PNGs and per-image metrics. Classical lane exploration retains 48 stills and 29 videos. Historical exact SegFormer checkpoint is missing; recovered weights exist and must be labeled as such. Phase 2 original calibrated depth weights, six selected visual examples plus contact sheet and selection metadata are present. BDD source and nuScenes mini/trainval roots exist; individual data completeness for new rendering has not yet been checked.
- Proposed Phase 1 visual scope: RGB/ground truth/prediction/error panels, semantic versus instance lanes, IoU/mIoU, DeepLab data scaling, SegFormer architecture and training, BDD L/C Bezier path semantics, UFLD/CLRerNet row representation and failed memorization, classical/OpenCV and oracle-fitting caveats. Proposed Phase 2 scope: camera model and coordinate transforms, relative versus metric depth, sparse projected LiDAR, scale/affine calibration, frozen encoder and trainable depth head, range-balanced loss, depth error by distance, raw/adapted comparisons, object surface versus centroid, and XYZ error decomposition. Use existing measured outputs first; new inference/rendering only where necessary and label reconstructed evidence. Preserve frozen models and consumed holdouts; no training, tuning or new benchmark collection authorized by planning alone. No new PDFs or figures produced in this initial audit.

## 14. Raw evidence retention and Phase 1 visual review (2026-12-15)
- User approved revised illustrated Phase 1 review in principle, but requires preservation of all original raw data, figures and calculation sources for every phase before PDF production. Permanent standard: raw_evidence_retention_standard.md. Save original unrounded per-image/frame/actor/cell data, model checkpoints, split manifests, raw predictions/reference, CSV/JSON/NPZ, code/configs, failed experiments, and figure inputs/formulas; do not discard raw source when producing summaries.
- 8,167 original files, 5.35 GB copied and hash verified into Windows Downloads/DriveScene_V2_Raw_Evidence; 5,857 independent Phase 3 grids preserved. Full original source datasets remain in place; archive is local only. Historical missing Phase 1 checkpoint and raw records are not recovered. Phase 2 per-pixel holdout raw preservation not established.
- Phase 1 review exported 36 redrawn graphics (35 numbered + extra comparison) and 14 original measured images, PNG/SVG, source code, manifests and calculation tables. The complete chat response ended at section 22; cannot verify phone streaming display. No PDF yet. Phase 1 review index preserved in phase1_visual_review.md. Phase 3 exact source data table (298 rows) saved. Phase 2 review/PDF deferred.

## 15. Numerical provenance proof (2026-12-15)
- User explicitly requests proof of graph integrity, raw data origins and what Python evaluation scripts actually process. All 5,857 selected Phase 3 grids independently checked against CSV counts; six headline metrics reproduced, all 15 frozen hashes match, 92/92 plotted source inputs in figures 21-35 match rounding. Legacy chart generator manually entered rounded summary values; require source-driven plotting going forward. Figure 36 Phase 1 context excluded from this audit. No inference rerun; intermediate dense arrays not saved per frame. See phase3_numerical_provenance.md and two verification scripts/reports.

## 16. Raw-data review and Phase 2 chat review (2026-12-15)
- User agrees to reviewing raw source measurements and arrays together before each phase PDF; preserve targeted complete-chain examples in future with explicit regenerated provenance when needed. User authorizes Phase 2 illustrated technical review inside chat only, same structure as Phases 1 and 3. Wait for approval before exporting graphics or creating PDF. No new inference or training authorized in this request.

## 17. Save every review visual and equation (2026-12-15)
- User explicitly requests all chat visuals, quantitative plots, conceptual illustrations (including point weighting versus equal-bin weighting and logarithmic depth example), and equations preserved as PNG; also retain SVG for editability. Save all numbered figures and separate equation cards, original measured media unchanged, source inputs and formulas, and previews. Phase 2 export verified: 52 numbered visuals, 19 equation cards, 15 original measured files, 376 plot-source entries. No PDF or replay requested yet.

## 18. Publication idea - modular YouTube series (2026-12-15)
- User is brainstorming a DriveScene V2 series of approximately twelve shorter videos, potentially one per numbered phase, instead of a single ~30-minute walkthrough. Each episode would have its own informative title and thumbnail so viewers can browse the series and select topics they care about.
- Consider applying the same modular approach to the older V1 video. Preserve the existing V1 video/animation assets and scripts; no editing, splitting, recording, or publishing is authorized by this idea.
- Revisit during publication planning: compare standalone episodes, a playlist, and an optional consolidated overview; prioritize clear narrative and useful content rather than forcing equal runtimes or exactly twelve episodes.

## 19. Phase 1-3 documentation closeout (2026-12-15)
- User authorizes final Phase 2 PDF and closure of Phases 1-3 unless explicitly reopened. 45-page Phase 2 guide includes all 86 assets; all three PDFs independently rendered and verified, 105 pages total. 31 original Phase 2 numerical files including 11 CSVs verified across both review copies; 244 original CSV entries in shared evidence archive hash-verified. Research closure is not proof of solved perception or recovery of all historical raw data. Preserve limitations and independent-backup requirement; no new inference or Phase 4 implementation. See phase1_2_3_closeout.md.

## 20. Author attribution and repository link (2026-12-15)
- User requests author name Michael Arrant and the primary repository URL https://github.com/HiHammy/DriveScene_V2 on every Phase 1-3 PDF and future guides. Use a consistent unobtrusive footer with a clickable link, and set PDF author metadata.
- All three PDFs revised in place on WSL and Windows; 105 pages independently raster-compared at 72 dpi, only the attribution footer changed. Original pre-attribution copies retained in results/v2/study_guide_attribution_originals. No changes to content, figures, experimental results, or page counts. Current hashes and previous hashes recorded in study_guide_attribution_verification.json and individual manifests. Repository URL obtained from git origin; public visibility not verified or changed.
- Phase 1 OpenCV images are a future documentation enhancement: actual clean-highway, challenging-road and BDD comparison images were reviewed; the existing three-page classical supplement remains unchanged by this attribution update. Retain all original archived media for future use.

## 21. Phase 4 planning discussion and artwork (2026-12-15)
- User requested preservation of all six Phase 4 planning visuals, especially 2D versus metric association, the custom tracking loop, and six-camera surround view. Saved six PNG/SVG pairs in Windows Downloads/DriveScene_Phase4_Planning_Graphics and WSL results/v2/phase4_planning_graphics, with manifest, exact Phase 2 chart inputs, and generator. PNG decode and mirror hashes verified; three requested diagrams visually inspected. Static redraws, not pixel-identical chat exports.
- Phase 4 architecture remains under discussion. Proposed sequence: freeze identical detections and scene splits; ByteTrack reference; custom 2D tracking; uncertainty-aware metric association (ego-motion compensated); optional semantic/occupancy context and cross-camera extension only after controlled tests. No tracker implementation, dataset download or evaluation authorized by artwork request. Phases 1-3 remain closed.

## 22. Architecture-selection rationale (2026-12-15)
- User requires a dedicated architecture selection and justification section in every future phase log and PDF: researched alternatives, reasons for choosing/rejecting, constraints, hypothesis, validation plan, measured final decision. Follow MetaDrive precedent. Hybrid 2D/metric tracker approved as preferred hypothesis, not yet demonstrated. Research/preflight saved in phase4_architecture_selection.md; no installs, downloads or tracker implementation in this turn. Existing six-camera mini and trainval keyframes sufficient to start. Keep closed Phases 1-3 unchanged unless explicitly reopened.

## 23. Phase 4 started (2026-12-15)
- User authorized start. Separate phase4-work branch and worktree created, split frozen before evaluation. Gate 4A smoke data generated and preserved: 81 frames, 983 raw detections, 713 projected reference rows including 462 eligible, 8 synthetic cases and 4 analytical projection tests passed. All source and archive paths recorded in phase4_project_log.md. Provisional evaluator requires independent standard cross-check; no tracker or holdout evaluation yet.

## 24. Phase 4B baseline and visual preference (2026-12-15)
- User requests continued work, preserve Kalman filter prediction/new measurement/updated estimate illustration, prefers less futuristic blue styling for later adjustment. Saved static PNG/SVG redraw; generated alternative remains a chat attachment, not transferred. Candidate algorithm names only until contribution established. Phase 4B smoke ByteTrack run and motmetrics cross-check complete, no HOTA yet. All evidence and sources archived; no holdout accessed. See phase4_project_log.md.

## 25. Phase 4 gates 4C-4G authorized and executed (2026-12-15)
- User explicitly says no need to ask for 4C, 4D, 4E, 4F or 4G separately; proceed through dependent gates, preserve raw evidence and do not force an architecture to pass. Custom tracker and comparative experiments complete through frozen final holdout; current 2D selected, hybrid/metric/context not adopted, two-view pilot exploratory and full surround deferred. No Phase 5 implementation authorized. Phase 4 guide and user review remain outstanding. Record architecture rationale and negative findings as required, and retain all future charts/equations.

## 26. Phase 4 extension discussion (2026-12-15)
- User considers closing Phase 4 premature; requests 5-10 further research tasks including deep learning and clarification of algorithm ownership. Proposed 4H-4O in phase4_second_iteration_proposal.md; planning only, no implementation or new training. Preserve consumed holdout and original candidate; fresh split required.

## Phase4 iteration-two requirements
User requested three diagram PNGs, exact crops in chat and high-res redraws on Windows. Approval before jobs expected over30-40min; use30min conservative threshold. Preserve original benchmark, all model/data/code/plot evidence. No Phase5.

## 27. Phase 4 runtime approval lifted (2026-12-15)
- User explicitly removed 30-minute approval threshold for Phase 4 only and authorized continuing 4H-4O. Preserve prior experimental results and sealed single-camera holdout. No authorization to begin Phase 5. New independent cross-camera confirmation on eight scenes from four unused logs, frozen checkpoint and thresholds before inference.

## 28. Phase 4 verification and final disposition (2026-12-15)
- User removed runtime approval threshold for Phase4 only and authorized completing remaining gates. Recovered both interrupted experiments without restarting WSL. Final candidate, library baselines, independent metrics, runtime and class-specific failures verified; selected working names DS-Track-A and DS-Track-X. Both final holdouts consumed; do not tune using them. No Phase5. Preserve source-driven figures and actual good/typical/poor videos; visual study-guide/PDF requires separate review. Windows mirror verification separate. See phase4_project_log.md and phase4_research_disposition.json.

## Phase 4 comprehensive review asset preservation (2026-12-15)
User reviewed the 37-section chat technical review and approved its direction. Requires a standalone guide for a reader who has not studied Phases 1-3: explain notation, units, assumptions, mathematical symbols and dimensions, architecture selection, comparison and negative outcomes, prior component refresher, supervised vs reinforcement learning distinction, real nuScenes examples. Properly typeset equations; include file reference and source-code appendix. Include all conceptual diagrams, figures, charts and plots, with exact underlying data and source scripts. Especially preserve low/high uncertainty gate, inside/outside gate, front/front-right shared actor and MLP nodes. No new training or PDF initiated; user requested status before PDF.
Review export: 32 conceptual PNG/SVG pairs, 26 new measured PNG/SVG pairs, 38 equation PNG/SVG pairs and reusable LaTeX fragments; 119 unique original image/plot assets including 45 measured JPG stills (original bytes), 6039 raw evidence paths, 59 source files cataloged. All 449 review bundle files mirrored and SHA256 verified in Windows Downloads/DriveScene_Phase4_Review_Graphics; original numerical archive unchanged. Static redraws are not pixel-identical exports of chat UI. Chart inputs load saved original CSV/JSON data; conceptual examples separately labeled. Raw evidence catalog uses sampled same-name CSV schemas, not exhaustive per-file field semantics. Original data/weights remain external; local archive not independent backup.
Training verified from exact split configs: single-camera 26 train scenes/1046 keyframes, 9982 pairs; 525 development pairs; ranking uses 2749 within-track comparisons; cross-view 8 train scenes/321 keyframes,613 pairs/70 positives; handoff345 pairs/33 positives. Whole 850-scene dataset not used. No RL performed. Larger training is a possible future experiment only, with newly sealed recording-log-disjoint evaluation data. No Phase 5.

2026-12-15: User requested larger eligible nuScenes dataset experiment and analysis before Phase 4 PDF. Preserve current 449-file review archive (reverified) and all small-data results. Record scaling rationale, protect independent holdouts, compare on a common newly reserved cohort, and document negative results. Metadata-only preliminary audit and proposed protocol: docs/V2/phase4_dataset_scaleup_plan.md and artifacts/phase4_comprehensive_review_20261215/scaleup_availability_audit.json. No training/inference or final split started; PDF deferred.
