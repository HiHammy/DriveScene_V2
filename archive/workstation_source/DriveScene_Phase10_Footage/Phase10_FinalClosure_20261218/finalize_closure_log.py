from pathlib import Path
import shutil,hashlib,json
R=Path('/home/michael/DriveScene-phase10/docs/V2')
E=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage/Phase10_FinalClosure_20261218')
assert json.loads((E/'aggregate_closure_receipt.json').read_text())['status']=='TECHNICAL_RUNS_VERIFIED_RESEARCH_CLOSEOUT'
src=E/'phase10_final_research_disposition.md'
dst=R/src.name
if dst.exists(): assert dst.read_bytes()==src.read_bytes()
else: shutil.copy2(src,dst)
log=R/'phase10_project_log.md'
marker='## 2026-12-18 — Final research closure (A/B/C complete; NO_PROMOTION)'
if marker not in log.read_text():
    with log.open('a',encoding='utf-8') as f:
        f.write('\n\n'+marker+'\n\nSee [final research disposition](phase10_final_research_disposition.md) for full results, interruption recovery, integrity receipt, report outline, negative findings, and remaining scientific blockers. This entry supersedes the running status above, not historical results.\n\n'+src.read_text()+'\n')
snapshot=E/'phase10_project_log_final_snapshot.md'
if snapshot.exists(): assert snapshot.read_bytes()==log.read_bytes()
else: shutil.copy2(log,snapshot)
assert marker in log.read_text()
for p in [src,dst,log,snapshot,E/'aggregate_closure_receipt.json',E/'final_integrity_checks.csv']:
    print(hashlib.sha256(p.read_bytes()).hexdigest(),p)
assert hashlib.sha256(log.read_bytes()).digest()==hashlib.sha256(snapshot.read_bytes()).digest()
print('CLOSEOUT LOG VERIFIED')
