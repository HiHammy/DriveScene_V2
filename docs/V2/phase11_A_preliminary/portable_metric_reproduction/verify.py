"""Portable Phase 11A numerical reproduction from sufficient statistics.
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
(P/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))
