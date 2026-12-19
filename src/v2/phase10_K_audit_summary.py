"""Derive predeclared cohort timing/target movement from frozen K clip summary; no rerun."""
import csv,collections,numpy as np,pathlib,sys,hashlib,json
E=pathlib.Path(sys.argv[1])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
g=collections.defaultdict(list)
for x in rows(E/'all_clip_summary.csv'):g[(x['cohort'],x['variant'],x['hops'])].append(x)
a=[]
for k,v in sorted(g.items()):
 def vals(key):return [float(x[key]) for x in v if x[key]!='']
 lo=vals('actual_dt_min_s');hi=vals('actual_dt_max_s');mv=vals('target_movement_median_px')
 a.append(dict(cohort=k[0],variant=k[1],hops=k[2],actual_dt_min_s=min(lo) if lo else None,actual_dt_max_s=max(hi) if hi else None,target_movement_equal_clip_median_px=float(np.median(mv)) if mv else None,target_movement_eligible_clips=len(mv)))
p=E/'audit_timing_movement_summary.csv';t=p.with_suffix('.tmp')
with t.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
if p.exists():assert sha(t)==sha(p),'Summary reproduction mismatch'
t.replace(p)
v=dict(script_sha256=sha(pathlib.Path(__file__)),source_summary_sha256=sha(E/'all_clip_summary.csv'),derived_summary_sha256=sha(p),rows=len(a),scope='Predeclared timing and movement aggregate derived from original immutable clip summaries')
t=E/'audit_timing_movement_provenance.json.tmp';t.write_text(json.dumps(v,indent=2));t.replace(E/'audit_timing_movement_provenance.json')
print(v)
