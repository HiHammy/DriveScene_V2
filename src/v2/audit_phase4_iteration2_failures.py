"""4H diagnostic audit on iteration-1 development, not the consumed holdout."""
from pathlib import Path
import csv,collections,json,numpy as np
from phase4_diagnostic_metrics import assign,iou
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4_development_cache';C=R/'results/v2/phase4_development_comparison';O=R/'results/v2/phase4_iteration2'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def group(rows):
 d=collections.defaultdict(list)
 for r in rows:d[r['scene'],r['frame']].append(r)
 return d
def obj(r,k):return dict(id=r[k],class_id=int(r['class_id']),box=[float(r[a]) for a in ['x1','y1','x2','y2']])
refs=group(read(I/'references.csv'));dets=group(read(I/'detections.csv'));frames=read(I/'frames.csv')
tracks=collections.defaultdict(list);ev=collections.defaultdict(list)
for p in C.glob('scene-*'):
 for r in read(p/'custom_2d_high040_tracks.csv'):tracks[r['scene'],r['frame']].append(r)
 for r in read(p/'custom_2d_high040_events.csv'):ev[r['scene'],str(r['frame'])].append(r)
rows=[];outrows=[]
for f in frames:
 k=f['scene'],f['frame'];g=[r for r in refs[k] if r['status']=='eligible'];ds=dets[k];obs=[obj(r,'detection_id') for r in ds];gt=[obj(r,'instance_id') for r in g];raw={a:b for a,b in assign(gt,obs)}
 # Per-reference detection coverage before tracker; existence of any qualifying overlap is not a causal diagnosis.
 match={r['reference_id']:r for r in ev[k] if r.get('reference_id')}
 for i,r in enumerate(g):
  e=match.get(r['instance_id'],{});best=max([iou(gt[i]['box'],d['box']) for d in obs if d['class_id']==gt[i]['class_id']]+[0.]);raw_id=raw.get(i)
  z=float(r['center_cam_z']);rng='0-10' if z<10 else '10-20' if z<20 else '20-40' if z<40 else '40-60' if z<60 else '60+'
  rows.append(dict(scene=k[0],frame=k[1],reference_id=r['instance_id'],class_id=r['class_id'],visibility=r['visibility'],range=rng,raw_match=int(raw_id is not None),best_raw_iou=best,raw_confidence='' if raw_id is None else ds[raw_id]['confidence'],track_match=int(bool(e.get('track_id'))),switch=int(e.get('id_switch',0) or 0),fragment=int(e.get('fragment',0) or 0)))
 # Determine source detector-match status of emitted box and filtered-box overlap.
 source_status={ds[b]['detection_id'] for a,b in raw.items()}
 predstatus={r['track_id']:('matched' if r.get('reference_id') else 'ignored' if r.get('ignored')=='1' else 'unmatched') for r in ev[k] if r.get('track_id')}
 rawmap={r['detection_id']:r for r in ds}
 for t in tracks[k]:
  assert t['detection_id'] in rawmap
  d=rawmap[t['detection_id']]
  outrows.append(dict(scene=k[0],frame=k[1],track_id=t['track_id'],detection_id=t['detection_id'],confidence=d['confidence'],raw_match=int(d['detection_id'] in source_status),filtered_status=predstatus[t['track_id']],raw_filtered_iou=iou(obj(d,'detection_id')['box'],obj(t,'track_id')['box'])))
write(O/'failure_reference_events.csv',rows);write(O/'failure_output_events.csv',outrows)
result={}
for col in ['range','visibility','class_id']:
 summary=[]
 for v in sorted({r[col] for r in rows}):
  q=[r for r in rows if r[col]==v];n=len(q)
  summary.append(dict(group=col,value=v,n=n,raw_matches=sum(x['raw_match'] for x in q),track_matches=sum(x['track_match'] for x in q),missed_despite_raw_match=sum(x['raw_match'] and not x['track_match'] for x in q),switches=sum(x['switch'] for x in q)))
 result[col]=summary
write(O/'failure_breakdown.csv',[r for x in result.values() for r in x])
summary=dict(reference_rows=len(rows),raw_matches=sum(r['raw_match'] for r in rows),track_matches=sum(r['track_match'] for r in rows),missed_despite_raw_match=sum(r['raw_match'] and not r['track_match'] for r in rows),missed_without_raw_match=sum(not r['raw_match'] and not r['track_match'] for r in rows),unmatched_outputs=sum(r['filtered_status']=='unmatched' for r in outrows),unmatched_outputs_with_raw_match=sum(r['filtered_status']=='unmatched' and r['raw_match'] for r in outrows),groups=result,note='Reference overlap/match statuses under approximate projected-box protocol, not definitive physical false positives or causal attribution.')
(O/'failure_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary),flush=True)
