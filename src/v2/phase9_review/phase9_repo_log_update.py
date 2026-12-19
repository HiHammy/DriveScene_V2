"""Apply this milestone to the current repository; only modifies the three named docs and copies review evidence."""
from pathlib import Path
import shutil
R=Path(__file__).resolve().parent
repo=Path('/home/michael/DriveScene-phase9')
D=repo/'docs/V2'; S=repo/'src/v2/phase9_review'; E=D/'phase9_review_evidence'
S.mkdir(exist_ok=True);E.mkdir(exist_ok=True)
for p in R.glob('phase9_*.py'):shutil.copy2(p,S/p.name)
shutil.copy2(R/'phase9_visual_and_uncertainty_closeout.md',D/'phase9_visual_and_uncertainty_closeout.md')
shutil.copy2(R/'phase11_coverage_correction_notice.md',D/'phase11_phase9_integration/coverage_correction_notice.md')
for p in [R/'case_plates/case_inventory.csv',R/'uncertainty_coverage_all_cohorts_summary.csv',R/'review_source_manifest.csv',R/'review_manifest.csv',*sorted((R/'downstream_cases').glob('*.csv'))]:
    shutil.copy2(p,E/p.name)
log=D/'phase9_project_log.md';entry=(R/'phase9_project_log_entry.md').read_text()
if '# Phase 9 representative-case and independent uncertainty review' not in log.read_text():
    with log.open('a') as f:f.write('\n'+entry.rstrip()+'\n')
log.write_text(log.read_text().rstrip()+'\n')
p=D/'phase9_to_12_closeout_checklist.md';txt=p.read_text()
edits=[
('- [ ] Let the frozen 80-episode/40-pair fresh CARLA confirmation, original/adapted RGB replay, geometry/tracking/motion/uncertainty scores, stress tests and visibility guard finish.','- [x] Let the frozen 80-episode/40-pair fresh CARLA confirmation, original/adapted RGB replay, geometry/tracking/motion/uncertainty scores, stress tests and visibility guard finish.'),
('- [ ] Review geometry errors, false FREE/retention, tracking and downstream anchor-vs-displacement tradeoffs, stress-induced attrition, risk-region tradeoff, research promotion gates.','- [x] Review geometry errors, false FREE/retention, tracking and downstream anchor-vs-displacement tradeoffs, stress-induced attrition, risk-region tradeoff, research promotion gates.'),
('- [ ] Review and disposition Phase9 exports, update project log and final report evidence. Confirm follow-on Phase11 integration reaches terminal status.','- [ ] Final report and user scientific review still pending. Phase9 exports reviewed, diagnostic evidence and project log updated, and Phase11 integration confirmed terminal (archived arithmetic parity only). Correct uncertainty coverage using the new audit before reporting.'),
('## 2. Phase 10','See [Phase 9 visual and uncertainty closeout](phase9_visual_and_uncertainty_closeout.md) for completed representative review, sampled manifest verification (not full 9X rehash), corrected coverage, reproducibility commands and negative promotion disposition.\n\n## 2. Phase 10')]
for a,b in edits:
    if b not in txt:
        assert txt.count(a)==1,a
        txt=txt.replace(a,b)
p.write_text(txt)
print('Review scripts, compact evidence, project log, checklist and Phase11 correction notice updated.')
