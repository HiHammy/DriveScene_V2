from pathlib import Path
import json,hashlib,shutil,csv
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
O=R/'Final_Synthesis_20261218_v4'
D=Path('/home/michael/DriveScene-phase10/docs/V2')
r=json.loads((O/'phase11_checkpoint_receipt.json').read_text())
assert r['status']=='ANALYTIC_CHECKPOINT_VERIFIED_OWNER_REVIEW_PENDING'
assert r['cross_phase_failure_register']['rows']==4658
assert r['additional_reconciliation_checks']==184
assert r['editorial_summary']['individual_figures']==17
assert (O/'Phase11_Technical_Review_Draft.md').is_file()
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
# Output snapshot from previous stage must still match, ignoring later additive draft only.
with (O/'output_manifest.csv').open() as f:
    for z in csv.DictReader(f):
        p=O/z['relative_path'];assert p.stat().st_size==int(z['bytes']) and sha(p)==z['sha256'],p
entry=f"""# Phase 11 project log — System-level synthesis and architecture evaluation

## 2026-12-18 — Owner authorized research progression (PDF not authorized)
Recovered preliminary Phase11 A–E and swarm evidence plus Phase9 post-review correction rather than repeating work. The earlier 45 paired contrasts, 3,603 threshold flags, 38 case numerical review, 315 portable scalar checks and 169 error propagation checks are historical records, not new independent tests. Phase9 arithmetic audit 236 checks passed historically but incorrect scaled ellipse membership was corrected separately; corrected coverage authoritative. 14 of 38 earlier shortlist cases have no exact visual media; no fabricated substitute.

11A current rehash: 901/901 archived expected hashes passed, 872 unique files, 374,438,337 bytes. Phase10 416 included, 32 snapshots remain snapshot checks. Inventory 108 rows, 122 exact synthesis input paths. Not full raw dataset or clean-machine verification.
11B: 338 consolidated comparison/diagnostic rows (45 prior), 330 supplementary historical Phase10 comparison rows from six summary files; no implication of 668 unique experiments. Ten selected decision-level comparisons with scope/gates and explicit single-variable versus bundle distinctions. Phase1 descriptive audit retained separately. No model fitting.
11C: 18,002 per-method/window squared identity rows matched, residual max 1.364e-12 m². 15,941 matched Tesla forecast anchors/63 clips; metric forecast 3,370 anchors/seven logs. Reference sensitivity: D2 gap +35.67 to +39.02 pp leave-one-log-out; 7-log exploratory bootstrap +32.24 to +41.19 pp. Candidate metric forecast vs prior LSTM 3s displacement FDE +1.03 to +1.53 m leave-one-log-out. Tesla coordinate minus raw +2.79 to +3.17 px leave-one-clip-out; worse 54/63 means; equal-clip +4.97 px. Adaptive cadence pooled loss 2.274 pp, equal eligible clip 2.073 pp, 64 eligible/65 processed; 31 eligible clips >2 pp descriptive only. 195 paired quality rows, 24 paired timing rows; all quality/time and reference support scopes explicit. Unified register 4,658 heterogeneous diagnostic rows across all ten phases, no incident prevalence. 24 historical exact visual panels and all 15 Phase9 geometry case plates verified. 17 new individual quantitative PNGs decoded, hashed and thumbnail layouts reviewed. 184 follow-up source/figure reconciliation checks passed. No new raw inference, training, GPU experiment, fit, threshold selection or alteration of prior frozen archives. No new promotion.
11D: provisional architecture recommendations for ten phase components and eight research gaps. New evidence required for independent Tesla labels/drive holdout and metric calibration, not repeats on consumed data. Phase12 end-to-end frozen input reproduction and full-pipeline timing remain distinct tasks.
11E: checkpoint Markdown review draft, raw derived CSVs, source scripts and failed attempts, figure manifest and individual figures saved locally. PDF deliberately not generated until owner reviews and authorizes. Scientific/editorial review and exact-media gaps explicit; analytic checkpoint verified, not unconditional closure.

Local evidence root: {O}
Receipt SHA-256: {sha(O/'phase11_checkpoint_receipt.json')}
Prior first three builders stopped on script-level tuple/column/zero-reference handling; outputs retained in sibling Final_Synthesis_20261218, _v2, _v3 and run logs; v4 is the verified checkpoint. No publication/upload or git commit. No Phase12 work newly authorized here.
"""
log=D/'phase11_project_log.md'
assert not log.exists(), 'Do not overwrite existing Phase11 log'
log.write_text(entry,encoding='utf-8')
shutil.copy2(log,O/'phase11_project_log_snapshot.md')
dest=D/'phase11_final_synthesis_source'
dest.mkdir(exist_ok=False)
for n in ['phase11_final_synthesis_v4.py','phase11_editorial_evidence.py','phase11_finalize_checkpoint.py','phase11_checkpoint_receipt.json','key_synthesis_findings.json','analysis_summary.json','11A_integrity_summary.json','Phase11_Technical_Review_Draft.md','experiment_artifact_inventory.csv','master_ablation_matrix.csv','analysis_input_manifest.csv','cross_phase_failure_register_counts.csv','output_manifest.csv']:
    shutil.copy2(O/n,dest/n)
for n in ['selected_controlled_ablation_register.csv','architecture_decision_register.csv','research_gap_register.csv','phase10_historical_summary_index.csv','phase10_historical_matched_contrasts.csv','figure_manifest.csv','editorial_summary.json']:
    shutil.copy2(O/'editorial_evidence'/n,dest/n)
(dest/'README.md').write_text(f'# Phase11 source checkpoint\n\nFull local evidence: {O}. Private raw assets and decoded PNGs remain on the workstation. CSV source and figure paths refer to the original Windows/WSL archive, not relative copies inside this folder. No public claim or publication.\n')
check=D/'phase9_to_12_closeout_checklist.md'
with check.open('a') as f:
    f.write('\n## 2026-12-18 Phase11 analytic checkpoint update\nSee phase11_project_log.md and phase11_final_synthesis_source/phase11_checkpoint_receipt.json; selected historical evidence audited, controlled comparisons consolidated, numerical failure and propagation analyses verified, gaps explicitly labeled. Preliminary analytic work is complete at the stated scope; scientific/editorial review and final PDF remain pending. The earlier checklist is retained as historical scope; no fresh independent validation claimed.\n')
(O/'README.txt').write_text('PHASE 11 — verified analysis checkpoint (not final PDF)\n\nOpen Phase11_Technical_Review_Draft.md first, then key_synthesis_findings.json and phase11_checkpoint_receipt.json.\n\nExact decision-level comparisons: editorial_evidence/selected_controlled_ablation_register.csv.\nAll comparison rows: master_ablation_matrix.csv and editorial_evidence/phase10_historical_matched_contrasts.csv (not independent experiments).\nFailure index: cross_phase_failure_evidence_register.csv. Diagnostic records of DIFFERENT units, not distinct failures or prevalence.\nArchitecture and gaps: editorial_evidence/architecture_decision_register.csv and research_gap_register.csv.\nIndividual figures: editorial_evidence/individual_figures. Existing exact visual sources linked in case register. QA internal contact sheets are not delivery figures.\nOriginal raw/derived data retained elsewhere, all source paths preserved. No PDF yet. No new model training or inference.\n')
status={'status':'ANALYTIC_CHECKPOINT_VERIFIED_OWNER_REVIEW_PENDING','workstreams':{'11A':'verified selected archive inventory and integrity checks','11B':'verified consolidated comparison matrices','11C':'verified numerical reconciliation and failure evidence register; complete upstream causal attribution and 14 exact-media cases unresolved','11D':'provisional research architecture register and gap decisions','11E':'individual visual assets and Markdown draft verified; owner review and PDF pending'},'receipt_sha256':sha(O/'phase11_checkpoint_receipt.json'),'log':str(log),'pdf_generated':False}
(O/'checkpoint_status.json').write_text(json.dumps(status,indent=2)+'\n')
# Additive final folder manifest; original output_manifest remains an immutable intermediate snapshot.
with (O/'final_checkpoint_manifest.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['relative_path','bytes','sha256'])
    for p in sorted(O.rglob('*')):
        if p.is_file() and p.name!='final_checkpoint_manifest.csv':w.writerow([p.relative_to(O),p.stat().st_size,sha(p)])
print(json.dumps(status,indent=2))
