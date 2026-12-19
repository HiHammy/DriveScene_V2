"""Read-only final-closure baseline receipt verification. Does not re-run scientific workloads."""
import csv,hashlib,json
from pathlib import Path
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=B/'Phase10_FinalClosure_20261218'
C=B/'Phase10_Campaign_20261218_1045'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(p.read_text())
rows=[]
def verify(stage,p,expected,provenance):
    actual=sha(p) if p.is_file() else 'MISSING'
    rows.append(dict(stage=stage,file=str(p.relative_to(B)),expected_sha=expected,actual_sha=actual,status='PASS' if expected==actual else 'FAIL',provenance=provenance))
for n in ('A_intake','B_audit','B_frozen_dev','C_nuscenes_repair_v2','D_carla','E_tesla_repair_v2'):
    p=C/n;j=read(p/'receipt.json')
    verify(n,p/'result.json',j['result_sha'],'completion receipt')
    if 'protocol_sha' in j:verify(n,p/'protocol.json',j['protocol_sha'],'completion receipt')
    if 'e_protocol_sha' in j:verify(n,p/'protocol.json',j['e_protocol_sha'],'completion receipt')
p=B/'Phase10_Research_FullCoverage_v1';j=read(p/'receipt.json')
verify('FullCoverage',p/'E_remaining'/'result.json',j['result_sha'],'completion receipt')
verify('FullCoverage',p/'protocol.json',j['protocol_sha'],'completion receipt')
for n in ('Forecast','Motion','SIFT','Kalman','LowCadence','MixedCadence'):
    p=B/('Phase10_Research_'+n+'_v1');j=read(p/'result.json');assert j['status']=='COMPLETE'
    for f,h in j.get('hashes',{}).items():verify(n,p/f,h,'result receipt')
    if 'summary_sha' in j:verify(n,p/'summary.csv',j['summary_sha'],'result receipt')
assert rows
with (OUT/'baseline_receipt_audit.csv').open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
summary=dict(status='PASS' if all(x['status']=='PASS' for x in rows) else 'FAIL',files_checked=len(rows),verified=sum(x['status']=='PASS' for x in rows),audit_sha=sha(OUT/'baseline_receipt_audit.csv'),scope='Aggregate baseline receipts and their named outputs only; prior per-clip audits preserved; not an independent ground truth check.')
(OUT/'baseline_receipt_audit.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
assert summary['status']=='PASS'
