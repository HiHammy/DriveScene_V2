"""Diverse, deterministic failure review shortlist. Not a new metric or causal proof."""
from pathlib import Path
import csv,collections,json,hashlib
P=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A')
with (P/'failure_database.csv').open() as f: rs=list(csv.DictReader(f))
groups=collections.defaultdict(list)
for r in rs:groups[int(r['phase']),r['failure_type']].append(r)
short=[]
for (phase,kind),rr in sorted(groups.items()):
 # Distinct scenes: one worst representative per scene (ties deterministic).
 # Severity and value comparable only within the same recorded failure type.
 # Region area for coverage misses is not an error magnitude; rank that group
 # by distinct-scene count rather than claim larger area means worse.
 scene=collections.defaultdict(list)
 for r in rr:scene[r['scene']].append(r)
 ordered=[]
 for name,items in scene.items():
  if kind=='trajectory_region_miss':
   rep=min(items,key=lambda r:(r['frame'],r['actor_id'],r['reference_key']))
   score=len(items)
  else:
   rep=max(items,key=lambda r:(r['severity']=='high',float(r['value']),r['frame'],r['actor_id']))
   score=float(rep['value'])
  ordered.append((score,name,rep,len(items)))
 ordered.sort(key=lambda a:(-a[0],a[1]))
 n=len(ordered);idx=[]
 for k in list(range(min(3,n)))+[int((n-1)*.5),int((n-1)*.75),n-1]:
  if k not in idx:idx.append(k)
 for k in idx:
  score,name,r,count=ordered[k];short.append(dict(**r,scene_rank=k+1,scene_count=n,flagged_records_in_scene=count,selection_rule='scene-level occurrence count for region miss' if kind=='trajectory_region_miss' else 'worst recorded same-type value in distinct scene',review_priority='worst' if k<3 else 'middle/lower ranked failure',visual_status='PENDING exact-frame/clip provenance check; do not substitute unrelated footage'))
with (P/'failure_review_shortlist.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(short[0]));w.writeheader();w.writerows(short)
(P/'triage_summary.json').write_text(json.dumps(dict(status='REVIEW_PENDING',source_failures=len(rs),selected_records=len(short),failure_types=len(groups),rule='Deterministic distinct-scene shortlist: top three, median, 75th percentile and bottom ranked flagged scene, deduplicated; no cross-type numerical ranking; not a random sample of typical driving or evidence of prevalence. Exact visual review and causal attribution pending.'),indent=2)+'\n')
print('TRIAGE',len(short),'records across',len(groups),'types')
