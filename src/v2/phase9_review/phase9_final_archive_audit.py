"""Final read-only 9X archive SHA-256 reconciliation. Run with native Windows Python 3.11.
Preserves the historical manifest. Records complete current snapshot and differences separately.
"""
import csv,hashlib,json,time,os
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parent
X=R.parent/'DriveScene_Phase9_Evidence'/'9X'
M=Path(r'\\wsl.localhost\Ubuntu-22.04\home\michael\DriveScene-phase9\docs\V2\phase9_X_evidence\manifest.csv') if os.name=='nt' else Path('/home/michael/DriveScene-phase9/docs/V2/phase9_X_evidence/manifest.csv')
EXPECTED_MISSING={'stress/lock','visibility_guard/lock','watchdog/watchdog.lock'}
EXPECTED_MUTABLE={'stress/status.json','visibility_guard/status.json','watchdog/events.jsonl','watchdog/status.json'}
def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()
def main():
    t=time.monotonic()
    with M.open(newline='') as f: old={r['relative_path']:r for r in csv.DictReader(f)}
    assert len(old)==42147
    current={p.relative_to(X).as_posix():p for p in X.rglob('*') if p.is_file()}
    paths=sorted(current); total=sum(current[p].stat().st_size for p in paths)
    print(f'Current files: {len(paths):,}; {total/2**30:.2f} GiB. Historical files: {len(old):,}',flush=True)
    counts=Counter(); nbytes=0; differences=[]
    tmp=R/'phase9_9X_final_snapshot.csv.tmp'; dest=R/'phase9_9X_final_snapshot.csv'
    with tmp.open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['relative_path','bytes','sha256','historical_status','historical_bytes','historical_sha256'])
        for i,rel in enumerate(paths,1):
            p=current[rel]; before=p.stat(); digest=hash_file(p); after=p.stat()
            if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError(f'File changed during read: {rel}')
            o=old.get(rel); size=before.st_size
            status='added_after_historical_snapshot' if o is None else ('exact_hash_match' if size==int(o['bytes']) and digest==o['sha256'] else ('expected_mutable_change' if rel in EXPECTED_MUTABLE else 'UNEXPECTED_CHANGE'))
            counts[status]+=1; nbytes+=size
            if status in ('expected_mutable_change','UNEXPECTED_CHANGE'):differences.append(dict(path=rel,status=status,expected_size=o['bytes'],actual_size=size,expected_sha256=o['sha256'],actual_sha256=digest))
            w.writerow([rel,size,digest,status,o['bytes'] if o else '',o['sha256'] if o else ''])
            if i%4000==0 or i==len(paths):print(f'{i:,}/{len(paths):,} files | {nbytes/2**30:.2f}/{total/2**30:.2f} GiB | {time.monotonic()-t:.1f}s',flush=True)
    tmp.replace(dest)
    for rel in sorted(set(old)-set(current)):
        status='expected_transient_missing' if rel in EXPECTED_MISSING else 'UNEXPECTED_MISSING'
        counts[status]+=1; differences.append(dict(path=rel,status=status,expected_size=old[rel]['bytes'],expected_sha256=old[rel]['sha256']))
    final=set(p.relative_to(X).as_posix() for p in X.rglob('*') if p.is_file())
    if final!=set(current):raise RuntimeError('Archive path set changed during snapshot')
    ok=not any(k.startswith('UNEXPECTED') and v for k,v in counts.items())
    summary=dict(status='PASS_WITH_DOCUMENTED_HISTORICAL_MUTABLE_EXCEPTIONS' if ok else 'FAIL_UNEXPECTED_DRIFT',historical_manifest=str(M),historical_manifest_sha256=hash_file(M),historical_rows=len(old),current_files=len(paths),total_bytes=nbytes,counts=dict(counts),differences=differences,elapsed_s=time.monotonic()-t,snapshot_sha256=hash_file(dest),scope='Full SHA-256 of every currently present 9X file; absent historical transient locks and changed mutable status/events retained as explicit exceptions. No historical manifest or source data modified.')
    (R/'phase9_9X_final_snapshot_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k] for k in ('status','historical_rows','current_files','total_bytes','counts','elapsed_s','snapshot_sha256')},indent=2),flush=True)
    if not ok:raise SystemExit(2)
if __name__=='__main__':main()
