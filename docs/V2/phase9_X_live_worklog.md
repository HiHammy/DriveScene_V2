# Phase 9X engineering worklog — live checkpoint
Recorded 2026-12-17T21:58:22.327091+00:00. Snapshot of the currently running Phase 9 extension; this is not a completed final result.

## Motivation and decision boundary
Original Phase9C geometry failed performance acceptance, despite valid sensor data and successful execution. The original 9D–9H evaluation therefore transfers the frozen original metric inputs without silently substituting a corrected candidate. The 9C-B diagnostic record and original geometry dispositions are in phase9_CB_disposition.md and phase9_C_closeout.md. The 9X extension is a deliberately designed adaptation-and-confirmation experiment rather than an unbounded parameter search.
Two compact supervised metric-depth residual MLPs compare minimal depth/XY information with semantic/geometry features. Fit uses 20 pre-existing development episodes (pair identifiers 00/01) with 200 sampled frames; selection/validation uses separate 20 (02/03), 800 frames. The best checkpoint for each candidate was selected without fresh labels. The frozen selection is semantic_geometry. Neither candidate passed the complete development performance gate; thus neither was promoted. Fresh confirmation is still useful to measure transfer and propagation, not permission to relax prior gates.

## Development result: matched stride-four lattice
| Candidate | Depth MAE (m) | Known free recall | Occupied recall | False FREE / reference surface | Complete development gate |
|---|---:|---:|---:|---:|---|
| lattice_original | 8.2845 | 0.0089% | 2.7932% | 0.0542% | baseline |
| depth_xy | 4.0803 | 19.7787% | 33.3492% | 4.6441% | False |
| semantic_geometry | 3.8441 | 21.5396% | 35.4373% | 3.9932% | False |

Same 800 validation frames, identical denominators within the lattice comparison. These are not full-resolution original holdout numbers; do not confuse grid scales or false FREE rates from distinct reference supports. The improved geometry is substantial but the false-free surface rate remains a regression. No performance promotion.

## Conservative visibility guard
False FREE from missed or misprojected actor surface may be reduced by conservative occupied-cell clearance and line-of-sight shadow. Veto maps FREE to UNKNOWN, not OCCUPIED.
2x2 fixed factorial: neither guard, each individually, and combination. One-meter radial clearance around predicted occupied cells (two 0.5m cells); actor shadow starts 2m before median corrected center-box depth and extends behind its projected horizontal span plus 10% width on each side. Margins chosen a priori as physical uncertainty allowances, not tuned against fresh data.
Choose on preexisting fit pairs 00/01 only. Require false-free <=.02 and retain >=80% of adapted baseline free recall; select highest recall if feasible; otherwise minimize false-free among candidates retaining >=50% of baseline recall, report no promotion. Validate once on pairs 02/03 and separately on fresh 80 scenes. No adjustment after validation. Occupancy unchanged. Require same gates on development validation and fresh cohort; never certify safety.
| Guard | Validation FREE recall | False FREE on surface | FREE recall retention | Occupied recall |
|---|---:|---:|---:|---:|
| none | 21.5396% | 3.9932% | 100.0000% | 35.4373% |
| clearance | 21.1068% | 1.1390% | 97.9909% | 35.4373% |
| shadow | 21.1615% | 0.7390% | 98.2447% | 35.4373% |
| combined | 20.8897% | 0.3593% | 96.9828% | 35.4373% |

The fit-selected guard was shadow; the separate development validation gate was True. It withdraws FREE to UNKNOWN rather than fabricating occupancy. The guard is frozen and queued for the fresh cohort; this is not final acceptance.

## Frozen fresh confirmation design and capture
80 planned new episodes / 40 matched challenge-control pairs; 200 RGB frames per episode and 40 primary RGB/depth pairs (3,200 primary frames total). New scenario seeds, route starts and scripted event parameter draws; reused CARLA maps/assets and scenarios, so not a real-world or independent-map validation. Plan SHA-256: e898fc7125c6a8a42daf76f35e17b3ba57480b33f406dd7be356573cbe67fa46. No fresh result used to fit, choose thresholds, change model or reroll scenarios.
Five scenario families: lead braking, pedestrian crossing, occlusion/reappearance, merge cut-in, weather. Primary estimates retain all 80 fixed scenarios. Report exact realized scenario support and a separate complete-supported-pair sensitivity; pair-cluster bootstrap describes variability, not IID frames. Keep camera reference labels separate from prediction.

## Engineering failures and recovery decisions
1. CARLA collection initially stopped because of pre-first-tick simulator initialization/RPC failures. Frozen scenarios and previously completed data were preserved; exact-spec retries were bounded. The first interruption at 22 episodes ultimately recovered on an identical scenario retry.
2. At 36/80, fresh_occlusion_reappearance_02_challenge completed twice but neither capture contained the intended reappearance: occlusion proxy present in all 200 frames. This is a semantic/event-support failure, not sensor corruption. No third reroll, replacement or threshold adjustment. The first captured sensor-valid episode was retained and original logs preserved. Before fresh inference, the gate was revised to distinguish integrity from event support. The entire planned cohort stays in the primary evaluation; the complete-supported-pair subset is a sensitivity check. Any unsupported preregistered events preclude overall promotion.
3. At 50/80, fresh_merge_cut_in_01_challenge failed twice before first recorded camera pair at world.apply_settings, with refused simulator connection / RPC time-out. Hypothesis: asynchronous actor initialization timing implicated; not a proven engine root cause. A separate worker sets the identical fixed-delta synchronous settings before actor spawning. Only invoked after two documented equivalent pre-camera failures, with two bounded recovery attempts. No changes to map, seed, actors, trajectory, camera, weather, labels, plan or learned models. One episode used this revised initialization ordering and passed: fresh_merge_cut_in_01_challenge. Explicit engine-revision hash sidecars retained.
4. Supervisor resumed from 50 integrity-valid episodes without repeating them, completed capture, audited the dataset, then performed independent original/adapted RGB inference. Stress/guard/integration jobs only progress once the requisite upstream completion markers are verified; failures stop dependent jobs rather than treating stale/incomplete output as new evidence.

## Confirmed dataset and stage snapshot
- Sensor capture complete: 80/80; 3200 primary frames; 11,991,967,711 bytes counted within collection (includes retained attempts/provenance).
- Integrity audit status PASS; 19,680 verified recorded file hashes.
- Realized event support: 70/80 episodes, 35/40 complete supported pairs; unsupported episodes 10. The primary 80-episode cohort must still be included.
- Unsupported pairs: fresh_occlusion_reappearance_02, fresh_occlusion_reappearance_04, fresh_occlusion_reappearance_05, fresh_occlusion_reappearance_06, fresh_occlusion_reappearance_07.
- Original and adapted RGB replay completed: 3200 and 3200 frames respectively.
- Current supervisor stage as of checkpoint: original_geometry_score / RUNNING.
- Pending: original/adapted geometry, tracking, motion and uncertainty; fresh paired analysis and manifest; pre-registered robustness stress (deterministic IID 20% missing metric observations, 2-second burst, 20% depth offset) and guard; Phase11 independent matched accuracy/attrition verification. No final numerical result or scientific acceptance asserted here.

## Original-cohort diagnostic context during fresh run
Separate diagnostic on the original 80-episode holdout (not fresh results): 2,796 eligible actor-frame rows, 2,678 raw matches, 2,629 DS-Track-A matches, 2,531 motion-history rows, and 2,195 supported future/uncertainty rows. HGB absolute ADE 10.97 vs CV-KF 12.73 m while displacement ADE worsens to 2.97 from 1.61 m; anchor errors can cancel velocity error. Fixed circle area 1,513 vs conditioned ellipse 539 m2 at 100% joint coverage on scored windows. Exact intersection missed 11 of 90 positive actual-disk rows; outer intersection retained all but admitted more false positives. These observations are not deployment or probabilities. See Phase11 swarm_original_carla exact paired scenario and decision tables; original evaluated holdout remains immutable.

## Source and evidence map
This narrative is an audit index to the complete source ledgers and scripts, not a substitute for them. Canonical raw evidence: [LOCAL_ARCHIVE]/Downloads/DriveScene_Phase9_Evidence/9X. Earlier stages 9A–9H are retained adjacent. Repository sources: src/v2/phase9_X_*.py; original and revised controllers retained in collection repair directories. Keep exact image/video files locally; raw reference data never enters RGB inference.
| Evidence relative to 9X | SHA-256 at checkpoint |
|---|---|
| collection/fresh_plan.json | \`e898fc7125c6a8a42daf76f35e17b3ba57480b33f406dd7be356573cbe67fa46\` |
| collection/protocol.json | \`67b3e3bd9fdea32d925eb940d5e170406e6fe8aa648cf6229294028f6c667346\` |
| collection/semantic_support_revision.json | \`aac02eaacb4e55fa2f39d2af0001fe1d3e49cbf2bdf4bcc15c751c51fce9f787\` |
| collection/infrastructure_sync_recovery.json | \`808502c35ca10fb03b9796d9826a842495e1d689eabe4d8ffbd43bf405902c17\` |
| collection/guard_support_reporting_revision.json | \`d61849928acaea6bc772e51bc289d0d801090a19657d489b61ebacafdffcc8e4\` |
| collection/summary.json | \`3791b72066f72b28e94c2fafd78fe963eba24a4ad9c7a21a23b0d18e7f369d60\` |
| collection/audit.json | \`8ab75581229c20d99aa64e736f8d75de5f5d925bffdbdadb10954755d038f69e\` |
| fit/protocol.json | \`87804c9ddab9bbe851219b35e8ff2204c25ca2cd5bb54c36f58696b18df734d0\` |
| fit/summary.json | \`8f63ca69de0ddeb5244317b9b294566649a7b68b45487238eb1860f4c4274393\` |
| visibility_guard/design.json | \`4dab639cb4b6deaf3d59a345ba4ddc6f30f8199187b5c3bbeda893af410ac54e\` |
| visibility_guard/frozen.json | \`029ec8a8ed585a841f77a547097a0f2b9f4ce23e80211a736ccacb54e5da5efd\` |
| visibility_guard/development_summary.json | \`ed2872513e237abca5a00692a1855ad1a4fa47c24ddb54555ad9a60a8e4f82d0\` |
| stress/protocol.json | \`7b053bf395f9f43fb5adcc9d02f7f79a5e4c5e75e2458e022645825729daa933\` |
| original/9C/holdout/predictions/progress.json | \`acc79d433f1ffdeea12209929bb61aa9a734b13535e8d2cc0779e58f7950264f\` |
| adapted/9C/holdout/predictions/progress.json | \`8e1d49c4a1b3483e1a8c4a97223c59242fbdc1fdc5af131133ce0d13566fadf8\` |

Live transition history: supervisor/events.jsonl; stage output and attempt logs retained. All final reports must distinguish superseded/failed attempts and use original audited labels and exact denominators. Final 9X results and visual verification are still pending.
