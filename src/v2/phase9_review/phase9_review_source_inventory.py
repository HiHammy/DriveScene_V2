"""Hash principal direct review inputs; historical manifests remain unchanged.
This is a new scoped provenance manifest, not a full hash of the raw dataset.
"""
from pathlib import Path
import csv,json
from phase9_review_inventory import digest
R=Path(__file__).resolve().parent
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
X=B/'9X'; repo=Path('/home/michael/DriveScene-phase9')
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
p=set()
p.update([repo/'docs/V2/phase9_X_evidence/manifest.csv',B/'9H/manifest.csv',B/'9H/video_catalog.csv',X/'raw_clips/manifest.json',X/'collection/fresh_plan.json',X/'collection/audit.json',X/'visibility_guard/frozen.json',X/'visibility_guard/fresh_per_frame.csv'])
for n in ('phase9_EFG_transfer.py','phase9_C_score.py','phase9_X_visibility_guard.py','phase9_carla_geometry.py','export_phase3_candidate_interface.py'):
    p.add(repo/'src/v2'/n)
cohorts=[B/'9F/development',B/'9F/holdout']
for v in ('original','adapted'):
    o=X/v
    for n in ('per_frame.csv','per_actor.csv'):p.add(o/'9C/holdout/evaluation'/n)
    p.add(o/'9D/holdout/evaluation/events.csv')
    p.update([o/'9E/holdout/evaluation/scored.csv',o/'9E/holdout/predictions/prediction_rows.csv'])
    cohorts.append(o/'9F/holdout')
    for c in ('iid20','burst2s','depth_bias20'):cohorts.append(X/'stress'/v/c/'9F/holdout')
for q in cohorts:
    p.update([q/'coverage_risk.csv',q/'future_geometry.csv'])
for e in json.loads((X/'collection/fresh_plan.json').read_text()):
    q=X/'collection/holdout'/e['id']
    p.update([q/'reference/events.csv',q/'input/sensor_frames.csv'])
for r in rows(R/'case_plates/case_inventory.csv'):
    e,f=r['episode'],r['frame'];q=X/'collection/holdout'/e
    s=next(a for a in rows(q/'input/sensor_frames.csv') if a['frame']==f and a['primary_2hz']=='1')
    p.update([q/'input/calibration.json',q/s['rgb_path']])
    for v in ('original','adapted'):p.add(X/v/f'9C/holdout/predictions/{e}/{f}.npz')
    p.update([X/'adapted'/f'9C/holdout/predictions/{e}/{f}.json',X/'adapted'/f'9C/holdout/evaluation/grids/{e}/{f}.npz'])
for name in ('detector_unmatched_target.csv','tracking_id_switch_frames.csv','trajectory_error_cancellation_metrics.csv','risk_representative_cases.csv'):
    for r in rows(R/'downstream_cases'/name):
        e,f=r['episode'],r['frame'];q=X/'collection/holdout'/e
        s=next(a for a in rows(q/'input/sensor_frames.csv') if a['frame']==f and a['primary_2hz']=='1')
        p.update([q/'reference/actor_states.csv',q/'reference/reference_sensor_index.csv',q/'input/calibration.json',q/s['rgb_path']])
        if name=='tracking_id_switch_frames.csv':p.add(X/'original'/f'9D/holdout/predictions/{e}/tracks.csv')
        if name=='detector_unmatched_target.csv':
            p.add(X/'original'/f'9C/holdout/predictions/{e}/{f}.json')
            # The exact raw reference depth filename is read from reference_sensor_index by the case script.
            ref=next(a for a in rows(q/'reference/reference_sensor_index.csv') if a['frame']==f)
            for k,val in ref.items():
                if val and (q/val).is_file():p.add(q/val)
out=[]
for f in sorted(p):
    assert f.is_file(),f
    out.append((str(f),f.stat().st_size,digest(f)))
with (R/'review_source_manifest.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['absolute_source_path','bytes','sha256']);w.writerows(out)
print(f'{len(out)} principal direct source files hashed; MP4s use separately verified 9H and raw_clip manifests')
