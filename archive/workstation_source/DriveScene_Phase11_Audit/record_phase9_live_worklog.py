from pathlib import Path
import json,hashlib,subprocess,datetime
R=Path('/home/michael/DriveScene-phase9');D=R/'docs/V2';E=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9X')
def read(rel):return json.loads((E/rel).read_text())
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def pct(v):return f'{100*v:.4f}%'
fit=read('fit/summary.json');fitp=read('fit/protocol.json');a=read('collection/audit.json');c=read('collection/summary.json')
g=read('visibility_guard/development_summary.json');gp=read('visibility_guard/design.json');syn=read('collection/infrastructure_sync_recovery.json');sem=read('collection/semantic_support_revision.json')
s=read('supervisor/status.json');o=read('original/9C/holdout/predictions/progress.json');b=read('adapted/9C/holdout/predictions/progress.json')
assert (E/'collection/fresh_plan.json').is_file()
assert sha(E/'collection/fresh_plan.json')==fitp['fresh_plan_sha256']==a['plan_sha256']==syn['fresh_plan_sha256']==sem['plan_sha256']==gp['fresh_plan_sha256']
assert a['status']==c['status']=='PASS' and a['episodes']==80 and o['status']==b['status']=='PASS'
timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
lines=[
'# Phase 9X engineering worklog — live checkpoint',
f'Recorded {timestamp}. Snapshot of the currently running Phase 9 extension; this is not a completed final result.',
'',
'## Motivation and decision boundary',
'Original Phase9C geometry failed performance acceptance, despite valid sensor data and successful execution. The original 9D–9H evaluation therefore transfers the frozen original metric inputs without silently substituting a corrected candidate. The 9C-B diagnostic record and original geometry dispositions are in phase9_CB_disposition.md and phase9_C_closeout.md. The 9X extension is a deliberately designed adaptation-and-confirmation experiment rather than an unbounded parameter search.',
'Two compact supervised metric-depth residual MLPs compare minimal depth/XY information with semantic/geometry features. Fit uses 20 pre-existing development episodes (pair identifiers 00/01) with 200 sampled frames; selection/validation uses separate 20 (02/03), 800 frames. The best checkpoint for each candidate was selected without fresh labels. The frozen selection is semantic_geometry. Neither candidate passed the complete development performance gate; thus neither was promoted. Fresh confirmation is still useful to measure transfer and propagation, not permission to relax prior gates.',
'',
'## Development result: matched stride-four lattice',
'| Candidate | Depth MAE (m) | Known free recall | Occupied recall | False FREE / reference surface | Complete development gate |',
'|---|---:|---:|---:|---:|---|']
for k,v in fit['results'].items():
 lines.append(f"| {k} | {v['depth_mae']:.4f} | {pct(v['free_recall'])} | {pct(v['occ_recall'])} | {pct(v['false_free'])} | {fit['development_gate'].get(k,'baseline')} |")
lines+=['','Same 800 validation frames, identical denominators within the lattice comparison. These are not full-resolution original holdout numbers; do not confuse grid scales or false FREE rates from distinct reference supports. The improved geometry is substantial but the false-free surface rate remains a regression. No performance promotion.',
'',
'## Conservative visibility guard',
gp['hypothesis'],gp['design'],gp['selection'],
'| Guard | Validation FREE recall | False FREE on surface | FREE recall retention | Occupied recall |',
'|---|---:|---:|---:|---:|']
for k,v in g['results']['validation'].items():
 lines.append(f"| {k} | {pct(v['free_recall'])} | {pct(v['false_free'])} | {pct(v['recall_retention'])} | {pct(v['occ_recall'])} |")
lines+=['',f"The fit-selected guard was {g['selected']}; the separate development validation gate was {g['validation_gate_pass']}. It withdraws FREE to UNKNOWN rather than fabricating occupancy. The guard is frozen and queued for the fresh cohort; this is not final acceptance.",
'',
'## Frozen fresh confirmation design and capture',
f"80 planned new episodes / 40 matched challenge-control pairs; 200 RGB frames per episode and 40 primary RGB/depth pairs (3,200 primary frames total). New scenario seeds, route starts and scripted event parameter draws; reused CARLA maps/assets and scenarios, so not a real-world or independent-map validation. Plan SHA-256: {a['plan_sha256']}. No fresh result used to fit, choose thresholds, change model or reroll scenarios.",
'Five scenario families: lead braking, pedestrian crossing, occlusion/reappearance, merge cut-in, weather. Primary estimates retain all 80 fixed scenarios. Report exact realized scenario support and a separate complete-supported-pair sensitivity; pair-cluster bootstrap describes variability, not IID frames. Keep camera reference labels separate from prediction.',
'',
'## Engineering failures and recovery decisions',
'1. CARLA collection initially stopped because of pre-first-tick simulator initialization/RPC failures. Frozen scenarios and previously completed data were preserved; exact-spec retries were bounded. The first interruption at 22 episodes ultimately recovered on an identical scenario retry.',
'2. At 36/80, fresh_occlusion_reappearance_02_challenge completed twice but neither capture contained the intended reappearance: occlusion proxy present in all 200 frames. This is a semantic/event-support failure, not sensor corruption. No third reroll, replacement or threshold adjustment. The first captured sensor-valid episode was retained and original logs preserved. Before fresh inference, the gate was revised to distinguish integrity from event support. The entire planned cohort stays in the primary evaluation; the complete-supported-pair subset is a sensitivity check. Any unsupported preregistered events preclude overall promotion.',
'3. At 50/80, fresh_merge_cut_in_01_challenge failed twice before first recorded camera pair at world.apply_settings, with refused simulator connection / RPC time-out. Hypothesis: asynchronous actor initialization timing implicated; not a proven engine root cause. A separate worker sets the identical fixed-delta synchronous settings before actor spawning. Only invoked after two documented equivalent pre-camera failures, with two bounded recovery attempts. No changes to map, seed, actors, trajectory, camera, weather, labels, plan or learned models. One episode used this revised initialization ordering and passed: '+', '.join(c['sync_repaired_episodes'])+'. Explicit engine-revision hash sidecars retained.',
'4. Supervisor resumed from 50 integrity-valid episodes without repeating them, completed capture, audited the dataset, then performed independent original/adapted RGB inference. Stress/guard/integration jobs only progress once the requisite upstream completion markers are verified; failures stop dependent jobs rather than treating stale/incomplete output as new evidence.',
'',
'## Confirmed dataset and stage snapshot',
f"- Sensor capture complete: {c['episodes']}/80; {c['primary_frames']} primary frames; {c['bytes']:,} bytes counted within collection (includes retained attempts/provenance).",
f"- Integrity audit status {a['status']}; {a['hashes']:,} verified recorded file hashes.",
f"- Realized event support: {a['supported_episodes']}/80 episodes, {40-len(a['unsupported_pairs'])}/40 complete supported pairs; unsupported episodes {len(a['unsupported_episodes'])}. The primary 80-episode cohort must still be included.",
'- Unsupported pairs: '+', '.join(a['unsupported_pairs'])+'.',
f"- Original and adapted RGB replay completed: {o['frames']} and {b['frames']} frames respectively.",
f"- Current supervisor stage as of checkpoint: {s['stage']} / {s['status']}.",
'- Pending: original/adapted geometry, tracking, motion and uncertainty; fresh paired analysis and manifest; pre-registered robustness stress (deterministic IID 20% missing metric observations, 2-second burst, 20% depth offset) and guard; Phase11 independent matched accuracy/attrition verification. No final numerical result or scientific acceptance asserted here.',
'',
'## Original-cohort diagnostic context during fresh run',
'Separate diagnostic on the original 80-episode holdout (not fresh results): 2,796 eligible actor-frame rows, 2,678 raw matches, 2,629 DS-Track-A matches, 2,531 motion-history rows, and 2,195 supported future/uncertainty rows. HGB absolute ADE 10.97 vs CV-KF 12.73 m while displacement ADE worsens to 2.97 from 1.61 m; anchor errors can cancel velocity error. Fixed circle area 1,513 vs conditioned ellipse 539 m2 at 100% joint coverage on scored windows. Exact intersection missed 11 of 90 positive actual-disk rows; outer intersection retained all but admitted more false positives. These observations are not deployment or probabilities. See Phase11 swarm_original_carla exact paired scenario and decision tables; original evaluated holdout remains immutable.',
'',
'## Source and evidence map',
'This narrative is an audit index to the complete source ledgers and scripts, not a substitute for them. Canonical raw evidence: C:/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9X. Earlier stages 9A–9H are retained adjacent. Repository sources: src/v2/phase9_X_*.py; original and revised controllers retained in collection repair directories. Keep exact image/video files locally; raw reference data never enters RGB inference.',
'| Evidence relative to 9X | SHA-256 at checkpoint |','|---|---|']
for rel in ['collection/fresh_plan.json','collection/protocol.json','collection/semantic_support_revision.json','collection/infrastructure_sync_recovery.json','collection/guard_support_reporting_revision.json','collection/summary.json','collection/audit.json','fit/protocol.json','fit/summary.json','visibility_guard/design.json','visibility_guard/frozen.json','visibility_guard/development_summary.json','stress/protocol.json','original/9C/holdout/predictions/progress.json','adapted/9C/holdout/predictions/progress.json']:
 p=E/rel
 if p.exists():lines.append(f'| {rel} | \`{sha(p)}\` |')
lines+=['','Live transition history: supervisor/events.jsonl; stage output and attempt logs retained. All final reports must distinguish superseded/failed attempts and use original audited labels and exact denominators. Final 9X results and visual verification are still pending.']
p=D/'phase9_X_live_worklog.md';assert not p.exists();p.write_text('\n'.join(lines)+'\n')
main=D/'phase9_project_log.md'
with main.open('a') as f:f.write('\n\n# Phase 9X live checkpoint — 2026-12-17\nSee [Phase 9X engineering worklog](phase9_X_live_worklog.md): frozen development adaptation and visibility ablation, original cohort propagation, 80/80 fresh capture, 70 supported-event episodes / 35 complete pairs, two bounded failure recovery decisions, 19,680 sensor hashes, and completed original/adapted RGB replay. Downstream scoring still running. Full numerical and visual review remains pending; no performance promotion.\n')
req=D/'phase12_text_first_documentation_requirements.md'
workflow="""

## Resource-efficient visual evidence workflow (owner request 2026-12-17)
- Generate quantitative plots, actual frame panels, overlays, annotated screenshots and videos from retained raw data locally via deterministic scripts. Save publication-resolution PNG originals and numerical source tables directly on the workstation. Do not substitute fabricated images for measured evidence.
- Avoid displaying all full-resolution figures in ChatGPT solely to save them later. Work from compact text manifests, captions, sample IDs and numeric QA; review a targeted, deliberately selected set of representative good/typical/poor cases and contact sheets, zooming individual figures when necessary. Do not equate programmatic decode or hash checks with visual interpretation.
- Construct the PDF locally by embedding the verified original figure files rather than round-tripping each image through chat. Review rendered final layout, verify data/figure correspondence and legibility; preserve the same high-resolution original assets. Inspect unusual/failure cases explicitly, and record any unreviewed figures or limitations.
- Markdown reports link the underlying evidence and preserve equations/metrics rather than embed every binary image. Produce a small consolidated figure index with paths, captions, metrics, provenance and inclusion decisions. No specific token/usage savings claimed, and no relaxation of data retention or scientific quality.
"""
assert 'Resource-efficient visual evidence workflow' not in req.read_text()
with req.open('a') as f:f.write(workflow)
rels=[str(q.relative_to(R)) for q in (p,main,req)]
subprocess.run(['git','-C',str(R),'add','--',*rels],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Consolidate Phase 9X live narrative and low-usage visual evidence workflow','--',*rels],check=True)
md=[q for q in D.glob('phase9*') if q.is_file() and q.suffix=='.md']
print('Verified new live worklog',len(p.read_text().split()),'words; main log',len(main.read_text().split()),'words; phase9 Markdown total',sum(len(q.read_text().split()) for q in md),'words in',len(md),'files')
