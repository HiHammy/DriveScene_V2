"""Phase6D diagnostic: propagate prior metric state across missing observations.
Uses development replay only. No reference data enters estimation; no final test access.
"""
from pathlib import Path
import csv,json,hashlib,collections,math
import numpy as np
R=Path(__file__).resolve().parents[2];V=R/'results/v2'
P=V/'phase6_actor_test'
K=V/'phase6_test_cache'
D=Path('/home/michael/datasets/nuscenes_trainval/v1.0-trainval')
O=V/'phase6_gap_test';O.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
split=js(R/'configs/v2/phase6_frozen_split.json')
assert (R/'configs/v2/phase6_adaptive_frozen_train_selection.json').exists()
selection=js(R/'configs/v2/phase6_frozen_test_selection.json');assert selection['source_sha']['src/v2/phase6_gap_test.py']==sha(Path(__file__));names=selection['test_scenes']
# Reuse the exact already tested State implementation, no execution of pilot runner.
source=(R/'src/v2/phase6_motion_pilot.py').read_text()
exec(source[source.index('class State:'):source.index('# Synthetic causality sanity')])
frames={n:{int(r['frame']):r for r in read(K/n/'frames.csv') if r['camera']=='CAM_FRONT'} for n in names}
tokens={f['sample_token'] for g in frames.values() for f in g.values()}
ann={(a['sample_token'],a['instance_token']):a for a in js(D/'sample_annotation.json') if a['sample_token'] in tokens}
rows=[];sources=[];counts=collections.Counter()
for n in names:
 for gap in [0,1,2,4,6]:
  p=P/n/f'actors_gap{gap}.csv';assert sha(p)==js(P/n/'summary.json')['sha256'][p.name];sources.append(dict(path=str(p),sha256=sha(p)))
  tracks={}
  for r in read(p):
   if r['variant']!='ttl_20':continue
   t=float(r['ts']);tid=r['id'];i=int(r['frame']);current=r['status']=='observed' and bool(r['raw_surface_x']) and bool(r['raw_surface_y'])
   if current:
    point=np.array([float(r['raw_surface_x']),float(r['raw_surface_y'])]);sigma=math.sqrt(max(float(r['cov_xx']),1))
    if tid not in tracks:tracks[tid]=(State(),None,None,None)
    st,_,_,_=tracks[tid];pred=st.step(t,point,sigma)
    tracks[tid]=(st,t,point,pred['cv_kf']);counts['measurement_updates']+=1
    continue
   counts['nonmeasurement_rows']+=1
   if r['status']!='hypothesis':continue
   counts['hypothesis_rows']+=1
   if tid not in tracks:continue
   st,last,point,v=tracks[tid];age=t-last
   if not 0<age<=2.05:continue
   if v is None:counts['no_velocity_history']+=1;continue
   counts['velocity_history']+=1
   # Prediction first, strictly no state update or synthetic measurement.
   pred={'hold':point,'cv_raw_anchor':point+v*age,'cv_scaled_025':point+.25*v*age}
   F=np.eye(4);F[:2,2:]=np.eye(2)*age;L=np.vstack((np.eye(2)*age**2/2,np.eye(2)*age));cov=F@st.P@F.T+4*L@L.T
   a=ann.get((frames[n][i]['sample_token'],r['reference_id']))
   supported=r['reference_status'].startswith('projected_') and a is not None
   if supported:counts['supported_with_history']+=1
   for method,xy in pred.items():
    ref=np.array(a['translation'][:2]) if supported else None
    e=float(np.linalg.norm(xy-ref)) if ref is not None else None
    rows.append(dict(scene=n,frame=i,gap_frames=gap,id=tid,reference_status=r['reference_status'],supported=int(supported),age_s=age,method=method,x=xy[0],y=xy[1],last_x=point[0],last_y=point[1],vx=v[0],vy=v[1],position_cov_trace_proxy=float(np.trace(cov[:2,:2])) if method=='cv_raw_anchor' else '',reference_x=ref[0] if ref is not None else '',reference_y=ref[1] if ref is not None else '',surface_to_centroid_error_m=e))
 print('GAP DEV',n,flush=True)
write(O/'predictions.csv',rows);write(O/'source_manifest.csv',sources)
agg=[]
for scenario in ['natural','masked','all']:
 for agebin in ['all','0-0.75','0.75-1.25','1.25-2.05']:
  for method in ['hold','cv_raw_anchor','cv_scaled_025']:
   a=[r for r in rows if r['supported'] and r['method']==method and (scenario=='all' or (r['gap_frames']==0)==(scenario=='natural')) and (agebin=='all' or (agebin=='0-0.75' and r['age_s']<=.75) or (agebin=='0.75-1.25' and .75<r['age_s']<=1.25) or (agebin=='1.25-2.05' and r['age_s']>1.25))]
   if a:
    e=np.array([r['surface_to_centroid_error_m'] for r in a]);agg.append(dict(scenario=scenario,age_bin=agebin,method=method,n=len(a),mean_error_m=float(e.mean()),rmse_m=float(np.sqrt(np.mean(e**2))),median_m=float(np.median(e))))
write(O/'comparison.csv',agg)
dump(O/'summary.json',dict(scope='Sealed test diagnostic, TTL2 candidate hypotheses with prior velocity history, reference projected support, natural and masked separately. Raw surface anchor plus causal velocity; no updates on missing rows. Does not evaluate candidate relevance or full physical centroids. Covariance is uncalibrated KF proxy, not covariance of raw-anchored point. No learned gate application. No post-test tuning.',counts=dict(counts),comparison=agg,sha256={p.name:sha(p) for p in O.iterdir()}))
print('GAP COMPLETE',dict(counts),flush=True)
for r in agg:
 if r['age_bin']=='all':print(r,flush=True)
