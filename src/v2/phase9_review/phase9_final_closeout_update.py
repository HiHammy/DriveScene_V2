"""Apply final technical disposition to repo AFTER archive audit pass. Does not modify frozen evidence."""
import json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent; repo=Path('/home/michael/DriveScene-phase9')
D=repo/'docs/V2'; E=D/'phase9_review_evidence'; S=repo/'src/v2/phase9_review'
z=json.loads((R/'phase9_9X_final_snapshot_summary.json').read_text())
assert z['status']=='PASS_WITH_DOCUMENTED_HISTORICAL_MUTABLE_EXCEPTIONS'
assert z['counts']=={'exact_hash_match':42140,'added_after_historical_snapshot':19418,'expected_mutable_change':4,'expected_transient_missing':3}
for name in ('phase9_final_archive_audit.py','phase9_final_closeout_update.py'):
    shutil.copy2(R/name,S/name)
for name in ('phase9_scientific_disposition.md','phase9_visual_and_uncertainty_closeout.md'):
    shutil.copy2(R/name,D/name)
for name in ('phase9_9X_final_snapshot_summary.json','review_manifest.csv'):
    shutil.copy2(R/name,E/name)
p=D/'phase9_to_12_closeout_checklist.md'; txt=p.read_text()
a='- [ ] Verify every terminal status, integrity manifest, matched sample/episode counts, source hashes and actual plots/videos.'
b='- [x] Verify terminal statuses, integrity manifests, matched sample/episode counts, source hashes and actual plots/video samples.'
if a in txt:txt=txt.replace(a,b,1)
a='sampled manifest verification (not full 9X rehash)'
b='final full 9X SHA-256 audit (61,562 current files; no unexpected historical drift)'
if a in txt:txt=txt.replace(a,b,1)
a='## 2. Phase 10'; b='Technical research execution, verification and representative review are closed with NO_PROMOTION; see [gate-by-gate scientific disposition](phase9_scientific_disposition.md). The comprehensive report and user review are still open.\n\n## 2. Phase 10'
if b not in txt:txt=txt.replace(a,b,1)
p.write_text(txt)
p=D/'phase9_project_log.md';txt=p.read_text()
heading='# Phase 9 final technical closeout — 2026-12-17'
if heading not in txt:
    txt=txt.rstrip()+'\n\n'+heading+'''
Live watchdog: 9X, stress, visibility guard and Phase11 integration all terminal and not live. Final read-only archive SHA-256 audit (native Windows Python 3.11, 100.5 s): all 61,562 present 9X files (16.40 GiB) hashed, 42,140 historical entries exact, 19,418 later files hashed, four expected mutable status/event changes and three expected missing transient locks, zero unexpected drift. Complete new snapshot CSV stays in REVIEW; hash and compact JSON summary committed. Source script retained. This supersedes earlier sampled 9X verification, without overwriting frozen historical manifest or original data. Source-level inspection of Phase8F/G uses inv(B) then <=q; unlike Phase9 transfer inv(S) then <=q, those two inspected paths are algebraically consistent; no Phase8 numerical rerun.
[Gate-by-gate scientific disposition](phase9_scientific_disposition.md) records demonstrated evidence, remaining unknown mechanisms and research stop/go choices for all major weaknesses. Technical experimental execution/verification/representative review closed; no pending Phase9 numerical jobs. No model/guard promotion; no safety or control claim. Fresh cohort remains untouched for tuning. Comprehensive report drafting and user review/PDF still pending. Do not repeat experiments merely to turn negative results positive.
'''
    p.write_text(txt.rstrip()+'\n')
p=D/'phase11_phase9_integration/coverage_correction_notice.md';txt=p.read_text()
if 'Phase8F/G source check' not in txt:
    p.write_text(txt.rstrip()+'\n\nPhase8F/G source check: inspected both score paths; each uses unscaled B for the norm then compares to q, consistent with the saved S=q²B. This is not a numeric replay of Phase8 or universal historical coverage verification. See ../phase9_scientific_disposition.md.\n')
print('Final technical disposition, full archive audit summary, scripts and checklist updated.')
