"""Independent timestamp/reference consistency check for Phase6 sealed test.
No training, threshold selection or prediction alterations.
"""
from pathlib import Path
import csv,json,hashlib
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2';D=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
O=V/'phase6_reference_audit';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
f=js(R/'configs/v2/phase6_frozen_test_selection.json')
frames={(n,r['frame']):r for n in f['test_scenes'] for r in read(V/'phase6_test_cache'/n/'frames.csv')}
tokens={r['sample_token'] for r in frames.values()}
samples={r['token']:r for r in js(D/'sample.json') if r['token'] in tokens}
ann={r['token']:r for r in js(D/'sample_annotation.json') if r['sample_token'] in tokens}
by={(a['sample_token'],a['instance_token']):a for a in ann.values()}
def velocity(a,center):
 if a is None:return None
 prev=ann.get(a['prev']);nxt=ann.get(a['next'])
 if center and prev and nxt:b,c=prev,nxt
 elif prev:b,c=prev,a
 elif center and nxt:b,c=a,nxt
 else:return None
 dt=(samples[c['sample_token']]['timestamp']-samples[b['sample_token']]['timestamp'])/1e6
 if not 0<dt<=1.6:return None
 return (np.array(c['translation'][:2])-np.array(b['translation'][:2]))/dt
def eq(x,r,keys):
 if x is None:assert not any(r[k] for k in keys)
 else:assert np.allclose(x,[float(r[k]) for k in keys],atol=1e-10,rtol=0)
counts={'measurement_rows':0,'centered_valid':0,'backward_valid':0,'frame_timing_rows':0}
for r in read(V/'phase6_motion_test/measurement_rows.csv'):
 a=by.get((frames[r['scene'],r['frame']]['sample_token'],r['reference_id']))
 v=velocity(a,True);b=velocity(a,False)
 eq(v,r,['ref_vx','ref_vy']);eq(b,r,['ref_backward_vx','ref_backward_vy'])
 if a is not None:eq(np.array(a['translation'][:2]),r,['reference_center_x','reference_center_y'])
 counts['measurement_rows']+=1;counts['centered_valid']+=int(v is not None);counts['backward_valid']+=int(b is not None)
prev={};offset=[]
for r in read(V/'phase6_motion_test/frame_timing.csv'):
 f0=frames[r['scene'],r['frame']];s=samples[f0['sample_token']]
 assert int(r['camera_timestamp_us'])==int(f0['timestamp_us'])
 assert int(r['sample_timestamp_us'])==s['timestamp']
 dt=(int(f0['timestamp_us'])-s['timestamp'])/1e6;assert abs(dt-float(r['camera_minus_sample_s']))<1e-12;offset.append(dt)
 t=int(r['camera_timestamp_us'])/1e6;p=np.array([float(r['ego_x']),float(r['ego_y'])])
 if r['scene'] in prev:
  t0,p0=prev[r['scene']];eq((p-p0)/(t-t0),r,['ego_vx','ego_vy'])
 else:eq(None,r,['ego_vx','ego_vy'])
 prev[r['scene']]=(t,p);counts['frame_timing_rows']+=1
q=dict(**counts,camera_sample_offset_abs_max_s=max(map(abs,offset)),scope='Recomputed annotation finite-difference velocity targets and backward ego derivative from exact saved reference identities and sample/camera timing. Does not independently regenerate detector, tracker or association; annotation centroid derivative is not exact instantaneous ground truth.')
(O/'summary.json').write_text(json.dumps(q,indent=2)+'\n');print('REFERENCE AUDIT',json.dumps(q),flush=True)
