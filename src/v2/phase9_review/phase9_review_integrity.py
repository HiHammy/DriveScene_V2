"""Repeatable integrity audit; report per-path outcome, never rewrite historical input manifests."""
from pathlib import Path
import csv,json,os,hashlib
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
R=Path(__file__).resolve().parent
B=R.parent/'DriveScene_Phase9_Evidence';X=B/'9X'
M=Path(r'\\wsl.localhost\Ubuntu-22.04\home\michael\DriveScene-phase9\docs\V2\phase9_X_evidence\manifest.csv') if os.name=='nt' else Path('/home/michael/DriveScene-phase9/docs/V2/phase9_X_evidence/manifest.csv')
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
missing={'stress/lock','visibility_guard/lock','watchdog/watchdog.lock'}
mutable={'stress/status.json','visibility_guard/status.json','watchdog/events.jsonl','watchdog/status.json'}
out=[];tested=0
for i,r in enumerate(rows(M)):
    rel=r['relative_path'];p=X/rel;size=p.stat().st_size if p.exists() else None
    flag='size_match' if size==int(r['bytes']) else ('expected_transient_missing' if size is None and rel in missing else 'expected_mutable_drift' if size is not None and rel in mutable else 'UNEXPECTED')
    # Deterministic new repeat check: zero-based historical manifest index modulo 503;
    # skip exceptions. Separately hash principal case sources using source_inventory.
    h=''
    if flag=='size_match' and i%503==0:
        tested+=1;h=digest(p);assert h==r['sha256'],p
    out.append(('9X_frozen',rel,r['bytes'],size,flag,r['sha256'],h))
    assert flag!='UNEXPECTED',p
for r in rows(B/'9H/manifest.csv'):
    p=B/'9H'/r['path'];h=digest(p);assert p.stat().st_size==int(r['bytes']) and h==r['sha256']
    out.append(('9H',r['path'],r['bytes'],p.stat().st_size,'full_hash_match',r['sha256'],h))
clips=json.loads((X/'raw_clips/manifest.json').read_text())['clips'];assert len(clips)==80 and sum(x['frames'] for x in clips)==16000
for r in clips:
    p=X/'raw_clips'/r['file'];h=digest(p);assert p.stat().st_size==int(r['bytes']) and h==r['sha256']
    out.append(('9X_raw_clips',r['file'],r['bytes'],p.stat().st_size,'full_hash_match',r['sha256'],h))
with (R/'review_integrity_ledger.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['manifest','relative_path','expected_bytes','actual_bytes','status','expected_sha256','checked_sha256']);w.writerows(out)
from collections import Counter
print('integrity rows:',len(out),'9X sampled hashes:',tested,'statuses:',dict(Counter(r[4] for r in out)),flush=True)
