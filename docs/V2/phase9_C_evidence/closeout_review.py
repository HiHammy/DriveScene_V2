"""Read-only post-run evidence review; no model scoring or protocol changes."""
import csv,json,hashlib
from pathlib import Path
P=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence/9C')
W=P/'holdout'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
s=json.loads((W/'evaluation/summary.json').read_text())
q=json.loads((W/'qa.json').read_text())
status=json.loads((P/'holdout_run_status.json').read_text())
assert status['status']=='MEASURED_AND_QA_PASS_REVIEW_PENDING'
assert status['summary_sha']==sha(W/'evaluation/summary.json')
assert status['qa_sha']==sha(W/'qa.json')
assert status['protocol_sha']==sha(P/'phase9_C_frozen_protocol.json')
man=read(W/'sha256_manifest.csv');assert len(man)==10405==q['files_hashed']
for i,r in enumerate(man):
    p=W/r['relative_path'];assert p.is_file() and p.stat().st_size==int(r['bytes']) and sha(p)==r['sha256'],p
    if (i+1)%2000==0:print('Verified',i+1,'holdout evidence files',flush=True)
assert sum(int(r['bytes']) for r in man)==q['bytes']
frames=read(W/'evaluation/per_frame.csv');actors=read(W/'evaluation/per_actor.csv');depth=read(W/'evaluation/depth_ranges.csv')
assert len(frames)==3200 and len(depth)==16000 and len({(r['episode'],r['frame']) for r in frames})==3200
assert len({r['episode'] for r in frames})==80
assert all(sum(r['episode']==e for r in frames)==40 for e in {r['episode'] for r in frames})
from collections import Counter
assert Counter(r['episode'] for r in frames)==Counter({e:40 for e in s['per_episode']})
for k in ('depth_n','ground_ref','surface_ref','free_tp','false_free_surface','occ_tp','false_occ_ground','pred_free','pred_occ','pred_free_unknown','pred_occ_unknown','visible_actors','matched_actors','detections'):
    assert sum(int(r[k]) for r in frames)==s['overall'][k],k
assert sum(int(r['eligible']) for r in actors)==s['overall']['visible_actors']
assert sum(int(r['matched']) for r in actors)==s['overall']['matched_actors']
assert sum(int(r['n']) for r in depth)==s['overall']['depth_n']
result=dict(status='PASS',scope='Read-only post-run review: rehash all frozen holdout evidence, independently reconcile aggregate CSV counts and frame/episode completeness; no performance gate',hashes_verified=len(man),bytes=q['bytes'],frames=len(frames),episodes=80,actor_rows=len(actors),depth_range_rows=len(depth),summary_sha=status['summary_sha'],qa_sha=status['qa_sha'],protocol_sha=status['protocol_sha'])
(P/'holdout_closeout_review.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
for k,v in s['family_condition'].items():
    print(k,round(v['depth_mae_m'],3),v['pred_occ'],v['occ_tp'],v['surface_ref'],v['matched_actors'],v['visible_actors'],flush=True)
