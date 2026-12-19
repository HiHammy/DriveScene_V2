from pathlib import Path
import shutil, subprocess, json, hashlib
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
a=base/'Phase10_Automation'
out=base/'Phase10_10F_Evidence'
repo=Path('/home/michael/DriveScene-phase10')
assert json.loads((out/'supervisor_status.json').read_text())['status']=='COMPLETE'
audit=json.loads((out/'final_archive_summary.json').read_text())
assert audit['status']=='PASS' and audit['verified']['frames']==1500
def git(*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
assert git('branch','--show-current')=='phase10-work'
paths=['src/v2/phase10_F_diagnostics.py','src/v2/phase10_F_claims_and_figures.py','scripts/phase10_F_watchdog.ps1','scripts/register_F_watchdog.ps1','docs/V2/phase10_F_scientific_disposition.md','docs/V2/phase10_project_log.md','docs/V2/phase9_to_12_closeout_checklist.md']
for rel in paths[:5]:
    src=a/Path(rel).name
    dst=repo/rel
    if dst.exists(): assert dst.read_bytes()==src.read_bytes(),str(dst)
    else: shutil.copy2(src,dst)
assert hashlib.sha256((repo/paths[0]).read_bytes()).hexdigest()==json.loads((out/'protocol.json').read_text())['script_sha']
p=repo/paths[5]
s=p.read_text()
if '## 10F scientific closeout' not in s:
    p.write_text(s+'\n## 10F scientific closeout — 2026-12-17\nTechnical execution complete, NO_PROMOTION. All 1470 Tesla GMC transition replays reproduced the archived decisions and transforms; 7800 original Phase9 transition ledger rows compared. Roadway original masked acceptance 459/1078; 595/600 quality-gate roadway rejections violate inlier-ratio gate. Controlled all-pixel matched roadway interval chain acceptance 100/264 (2Hz), 137/264 (4Hz), 186/264 (8Hz). Not reference pose or tracking accuracy. All four diagnostic stages passed first attempt. Final audit: 30 selected source hashes, 1500 masks/overlay frames, 11634 linked detections/embeddings, 11431 track rows; 1003 files / 366581599 bytes captured in generated-evidence snapshot. See [10F scientific disposition](phase10_F_scientific_disposition.md) and Windows Phase10_10F_Evidence for raw CSV, PNG, case plates, protocol, hashes and logs. Human ground truth 0; no metric 3D, forecasting or risk claims. PDF and publication review intentionally deferred; Phase11 not started.\n')
p=repo/paths[6]
s=p.read_text()
start=s.index('## 2. Phase 10')
end=s.index('## 3. Phase 11',start)
new='''## 2. Phase 10 — independent personal-footage transfer
- [x] Michael provided the approved source footage; authorized intake complete. Protocol and private sources retained locally.
- [x] Frozen primary 24 plus separate raw-screened 6-window supplement; 30 windows, 1500 inference frames, 150 assisted review frames, exact hashes. Three provisional chronology groups, not 30 distinct drives.
- [x] Frozen image-space inference/tracking, diagnostic flags, overlays and AI-assisted representative review; no model tuning or metric-depth/world-coordinate/TTC claim.
- [x] 10F cross-phase GMC archive comparison, instrumented replay and matched-cadence diagnostic; all 1470 replay decisions and transforms match archive. All technical stages passed first attempt.
- [x] Retain and verify generated evidence, raw selected source hashes, run scripts/manifests, 30 videos, plots and review records; private materials remain local.
- [ ] Independent human truth/visual verification and privacy review before public release; no human-verified ground-truth frames, no precision/recall or 3D/prediction/safety qualification.
- [ ] Final visual PDF and user review (explicitly deferred).

Technical research execution is closed with NO_PROMOTION; see [Phase 10 scientific disposition](phase10_F_scientific_disposition.md). Phase 11 is not started here.

'''
p.write_text(s[:start]+new+s[end:])
print(git('status','--short'))
print(git('diff','--check'))
subprocess.run(['git','-C',str(repo),'add','--',*paths],check=True)
print(git('diff','--cached','--stat'))
subprocess.run(['git','-C',str(repo),'commit','-m','Close Phase 10F cross-domain diagnostics and evidence audit'],check=True)
print('FINAL HEAD',git('rev-parse','--short','HEAD'))
print('FINAL STATUS',git('status','--short'))
