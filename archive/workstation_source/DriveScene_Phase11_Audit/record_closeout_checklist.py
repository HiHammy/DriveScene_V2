from pathlib import Path
import subprocess
R=Path('/home/michael/DriveScene-phase9')
p=R/'docs/V2/phase9_to_12_closeout_checklist.md'
s="""# DriveScene V2 — remaining work and release gates
Recorded 2026-12-17 at Michael's request. This is the authoritative forward-looking closeout checklist, not a declaration of completion; refresh from live output/status files when resuming after a timeout.

## 1. Finish and close Phase 9
- [ ] Let the frozen 80-episode/40-pair fresh CARLA confirmation, original/adapted RGB replay, geometry/tracking/motion/uncertainty scores, stress tests and visibility guard finish. Resume from valid checkpoints; do not reroll unsupported scenes or tune on the confirmation cohort. The collection itself reached 80/80.
- [ ] Verify every terminal status, integrity manifest, matched sample/episode counts, source hashes and actual plots/videos. Retain unsupported-event and pre-tick initialization-repair provenance. Report the all-planned cohort and supported-pair sensitivity separately.
- [ ] Review geometry errors, false FREE/retention, tracking and downstream anchor-vs-displacement tradeoffs, stress-induced attrition, risk-region tradeoff, research promotion gates. A numerical execution PASS does not mean a model is promoted, calibrated, or safe. If a gate fails, document and retain the negative finding; only add a new frozen, purpose-designed experiment if it answers a material unresolved hypothesis with adequate independent data.
- [ ] Review and disposition Phase9 exports, update project log and final report evidence. Confirm follow-on Phase11 integration reaches terminal status.

## 2. Phase 10 — independent personal-footage transfer
- [ ] Ask Michael for the specific approved source folder/clips (never search unrelated personal media). Use the frozen plan in phase10_protocol_draft.md.
- [ ] Predefine at least 20 distinct event clips across different drives/conditions where available, target 20–30; freeze exact hashes, group IDs, and at least 100 deterministic review frames before inference. Do not tune on this evaluation set.
- [ ] Run appropriate frozen image-space perception/tracking, generate overlays and representative good/typical/poor cases, review temporal events and failure taxonomy. Record missing condition coverage. No metric-depth/world-coordinate/TTC or collision-risk claims without valid calibration/pose and labels.
- [ ] Verify privacy-reviewed release artifacts and raw media retention; archive actual run scripts/inputs and review records. Phase10 preparation currently exists, but actual personal footage is not yet selected or processed.

## 3. Phase 11 — consolidated controlled ablations and failure database
- [ ] Incorporate Phases1–8 archived quantitative audits, completed 38-case numerical review, 45 paired contrasts, swarm error decomposition, Phase9 fresh results and Phase10 review. Keep originally separate cohorts/supported denominators distinct; avoid pseudo-replication.
- [ ] Select at least six meaningful controlled ablations from the assignment; explicitly document each control, isolated variable, hypothesis, matched dataset/challenge grouping, metric/acceptance criterion, uncertainty and result. Reuse verified experiments when adequate; design additional runs only to resolve an identified evidence gap. Avoid random sweeps or expanding samples purely to burn time.
- [ ] Resolve or clearly label exact-media gaps, manual case review and causal attribution limitations. Threshold flags are not independent failure incidents. Separate observation, mechanism evidence, unresolved hypotheses and downstream effects.
- [ ] Compare cross-phase error propagation and stress robustness (absolute vs displacement forecast, coverage vs sharpness, missing histories); report unfavorable findings alongside improvements. Record external/generalization limits and sample adequacy with scene/log or pair-level uncertainty where justified.
- [ ] Verify consolidated CSV/PNG/evidence manifests and review scientific conclusions before closing Phase11.

## 4. Phase 12 — reproducibility, integration, publication package
- [ ] Two same-host downstream frozen evaluator replays already passed, plus resident CPU microbenchmark and portable metric checks. Preserve exact provenance.
- [ ] Complete/queue a frozen full raw-RGB-to-perception reproduction from archived input/checkpoint (Phase1 recovered 1000-image development set is the candidate), subject to exact provenance and an isolated output path. Do not claim historical original checkpoint parity, clean-machine reproducibility, or complete pipeline replay unless actually verified. No GPU overlap with active Phase9 evaluation. Reproduce numerical results, report discrepancy and accepted tolerances rather than hide it.
- [ ] Establish a controlled end-to-end runtime benchmark only where hardware/inputs and run boundaries are fixed; distinguish stage latency, preprocessing, I/O, and real throughput. Existing forecast microbenchmark is not end-to-end FPS.
- [ ] Audit Phases1–12 final artifacts and source/control versions. Verify report completeness (including previously drafted/expanded Phase4–8 evidence and videos); fill genuinely missing reports/figures. Preserve both small/expanded cohorts and raw CSV/NPZ, PNG plots, equations, original overlay videos, code/configs, checkpoints/manifests as appropriate; no accidental deleting original evidence.
- [ ] Deliver per-phase detailed visual PDF AND self-contained, text-first Markdown (12 pairs with consistent quantitative claims); follow phase12_text_first_documentation_requirements.md. Add one project-level indexed README and concise handoff, reproducibility commands, artifact references, dataset rationale and architecture-selection rationale.
- [ ] Produce final integrated report/demo, limitations and engineering defense; review all metrics/plots and verify linked artifacts. Add Michael's name and GitHub link where appropriate; keep unlicensed/private raw data out of public material.

## 5. After technical closure — optional publication/career assets
- [ ] Finalize concise phase one-pagers, portfolio README and curated overlay demos. Recover V1 artifacts before V1 public release. Plan phase-based 5–10 minute instructional YouTube series, prioritizing evidence and math, not polished visuals alone.
- [ ] No new DriveScene V3 work or scope expansion until V2 is formally closed unless Michael explicitly requests it. TELOS/interview prep remain separate.

## Standing rules
Do not equate time burned, model usage, or test volume with quality. Every experiment must start with a meaningful question, known inputs/controls, sample unit and stop/go criteria. Preserve checkpoints and raw evidence; log status and estimated runtimes. No automatic tuning on holdouts or unsupported safety/deployment claims. When resuming, check the live workstation rather than relying on old status transcripts.
"""
if p.exists():
 assert p.read_text()==s,'Existing checklist differs; do not overwrite'
else:p.write_text(s)
rel=str(p.relative_to(R))
subprocess.run(['git','-C',str(R),'add','--',rel],check=True)
if subprocess.run(['git','-C',str(R),'diff','--cached','--quiet','--',rel]).returncode:
 subprocess.run(['git','-C',str(R),'commit','-m','Record Phase 9–12 remaining-work and release gates','--',rel],check=True)
print('Verified',p,p.stat().st_size)
