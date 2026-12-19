from pathlib import Path
import csv,json,hashlib,shutil,subprocess,sys
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
audit=base/'11A';pkg=base/'portable_metric_reproduction';pkg.mkdir(exist_ok=True)
for n in ['paired_cluster_inputs.csv','numeric_parity_checks.csv','failure_counts.csv']:
 shutil.copy2(audit/n,pkg/n)
with (audit/'paired_ablation_metrics.csv').open() as f:rs=list(csv.DictReader(f))
for r in rs:r['source']=Path(r['source']).name
with (pkg/'paired_ablation_metrics.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
(pkg/'verify.py').write_text('''"""Portable Phase 11A numerical reproduction from sufficient statistics.
Does not require CARLA, GPU, datasets, model weights or personal footage.
Does not claim independent raw-label verification.
"""
from pathlib import Path
import csv,collections,json
import numpy as np
P=Path(__file__).resolve().parent
def rows(name):
 with (P/name).open(newline='') as f:return list(csv.DictReader(f))
metrics=rows('paired_ablation_metrics.csv')
by=collections.defaultdict(list)
for r in rows('paired_cluster_inputs.csv'):by[r['id']].append(r)
rng=np.random.default_rng(1102026);results=[]
for r in metrics:
 a=sorted(by[r['id']],key=lambda x:x['cluster'])
 assert len(a)==int(r['clusters']) and len({x['cluster'] for x in a})==len(a)
 x=np.array([[float(z['baseline_num']),float(z['baseline_den'])] for z in a])
 y=np.array([[float(z['candidate_num']),float(z['candidate_den'])] for z in a])
 xx=x[:,0].sum()/x[:,1].sum();yy=y[:,0].sum()/y[:,1].sum()
 ix=rng.integers(0,len(a),(3000,len(a)))
 sx=x[ix].sum(1);sy=y[ix].sum(1)
 lo,hi=np.quantile(sy[:,0]/sy[:,1]-sx[:,0]/sx[:,1],[.025,.975])
 calc=dict(baseline=xx,candidate=yy,delta=yy-xx,ci_low=lo,ci_high=hi,baseline_denominator=x[:,1].sum(),candidate_denominator=y[:,1].sum())
 diffs={k:abs(float(v)-float(r[k])) for k,v in calc.items()}
 ok=all(np.isclose(v,float(r[k]),atol=1e-9,rtol=1e-12) for k,v in calc.items())
 assert ok,(r['id'],diffs)
 results.append(dict(id=r['id'],pass_check=True,max_abs_difference=max(diffs.values())))
assert len(results)==45
out=dict(status='PASS',contrasts=len(results),scalar_checks=len(results)*7,max_abs_difference=max(x['max_abs_difference'] for x in results),results=results)
(P/'verification.json').write_text(json.dumps(out,indent=2)+'\\n')
print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))
''')
(pkg/'requirements.txt').write_text('numpy>=1.24,<3\n')
(pkg/'README.md').write_text('''# DriveScene V2 — Phase 11A metric reproduction
Install the listed requirement with python -m pip install -r requirements.txt,
followed by python verify.py.
This verifies 45 matched retrospective contrasts and their 3,000-draw grouped
bootstrap intervals from compact cluster-level sufficient statistics. It does
not require any models, private footage, data downloads or GPU.

The separate original audit verified 62 numerical values against archival
results, 160 input files, and generated 3,603 threshold-flagged failure records.
The portable package verifies recomputation from exported inputs, not the
original raw images or annotations. Input source basenames are retained for
traceability; original full paths and SHA-256 hashes are in the local 11A audit.
Do not interpret the exploratory contrasts as independent significance tests,
certified system performance, or proof of causal failure propagation. Phase
3–8 only; exact data provenance, Phase 1–2 and Phase 9–10 integration still pending.
No raw dataset imagery or personal footage was copied.
''')
subprocess.run([sys.executable,str(pkg/'verify.py')],check=True)
manifest={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in pkg.iterdir() if f.is_file() and f.name!='manifest.json'}
(pkg/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('PORTABLE PACKAGE VERIFIED',pkg)
