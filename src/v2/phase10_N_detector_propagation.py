"""Frozen clean/dim/blur detector-output substitution through classical tracking and causal forecasts."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import pathlib,sys,collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import phase10_J_tracking as J
import phase10_K_causal_forecast as K
from phase10_K_causal_forecast import sha,rd,read,put,table,med,box,image_z,predict,measure,walk,METHODS
B=J.B;RUNS=J.RUNS
ARMS=('clean','dim','blur')
HOPS=(1,2,4)
FIELDS=['clip_id','cohort','arm','anchor_idx','clean_anchor_det','hops','actual_dt_s','match_any','match_high','matched_det','matched_iou','matched_conf','emitted_any','emitted_high','track_id','past_observations','history_eligible','chain_survived','joint_eligible','target_det_ids','anchor_center_delta_px','target_movement_px']+[m+'_'+k for m in METHODS for k in ('abs_error_px','displacement_error_px','ADE_px','box_iou')]+['array_row']
STEPS=('match_high','emitted_high','history_eligible','joint_eligible')
def ratio(n,d):return n/d if d else None
def obs(r,embedding):
 return dict(id=int(r['detection_id']),class_id=int(r['class_id']),confidence=float(r['confidence']),box=box(r),key=(int(r['sample_idx']),int(r['detection_id'])),embedding=embedding,metric=None,R=None,depth=0.,sigma=0.)
def clip(c,cohort,d,E):
 cid=c['clip_id'];d.mkdir(exist_ok=True);marker=d/'complete.json'
 if marker.exists():
  m=read(marker);assert m['source_sha']==c['sha256'] and all(sha(d/f)==h for f,h in m['hashes'].items());return rd(d/'summary.csv')
 L=E/'10L_robustness_v1'/cid;G=E/'10G_calibration_feasibility_v1'/cid
 lm=read(L/'complete.json');gm=read(G/'complete.json');assert lm['source_sha']==gm['source_sha']==c['sha256']
 for n in ('raw_detections.csv','match_ledger.csv','frame_comparisons.csv'):assert sha(L/n)==lm['hashes'][n]
 assert sha(G/'timestamps.csv')==gm['timestamp_sha']
 ttrows=rd(G/'timestamps.csv');tt=np.array([float(r['container_elapsed_s']) for r in ttrows]);frames=[int(r['source_frame']) for r in ttrows];assert len(tt)==197 and np.all(np.diff(tt)>0)
 # All frozen L detections, including low-confidence rows; zero dummy embedding is unused in classical cost.
 obs_by={a:[[] for _ in range(197)] for a in ARMS};lookup={a:{} for a in ARMS};embedding=np.zeros(512,np.float32)
 for r in rd(L/'raw_detections.csv'):
  a=r['variant'];i=int(r['sample_idx']);assert a in ARMS and i%4==0 and frames[i]==int(r['source_frame'])
  x=obs(r,embedding);assert x['key'] not in lookup[a]
  lookup[a][x['key']]=x;obs_by[a][i].append(x)
 for a in ARMS:
  for q in obs_by[a]:q.sort(key=lambda x:x['id'])
 raw={k:v['box'] for k,v in sorted(lookup['clean'].items()) if v['confidence']>=.4}
 # Same clean raw overlap chain, independent of all tested tracker IDs and perturbation arms.
 links={(r['i'],r['det_i']):(r['j'],r['det_j']) for r in J.geometric(obs_by['clean'])}
 assert all(x in raw and y in raw for x,y in links.items())
 matches={a:{} for a in ARMS};matches['clean']={k:(k,1.) for k in raw}
 for r in rd(L/'match_ledger.csv'):
  a=r['comparison']
  if a not in ('dim','blur') or r['status']!='matched':continue
  i=int(r['sample_idx']);k=(i,int(r['reference_id']));q=(i,int(r['comparison_id']))
  assert k in lookup['clean'] and q in lookup[a] and lookup['clean'][k]['class_id']==lookup[a][q]['class_id'] and float(r['iou'])>=.5-1e-9
  if k in raw:assert k not in matches[a];matches[a][k]=(q,float(r['iou']))
 # Full tracker streams and states, one run per arm (no warp, no appearance or metric geometry).
 track={};history={};state={};tracks=[];updates=[];states=[]
 for ix,a in enumerate(ARMS):
  up,out,st,_,_,_=J.run_variant(('classical',2,0),obs_by[a],tt,frames,{},J.geometric(obs_by[a]),None)
  track[a]={};history[a]=collections.defaultdict(list);state[a]={}
  for r in out:
   i=r['sample_idx'];k=r['detection_id'];tid=r['track_id'];track[a][(i,k)]=tid;history[a][tid].append((i,box(r)))
   tracks.append(dict(arm=a,**r))
  for r in up:updates.append(dict(arm=a,**r))
  for r in st:
   states.append([ix,*r]);i,tid,confirmed,hits,matched=r[:5]
   if confirmed and matched:state[a][(i,tid)]=np.array(r[5:13])
  assert len(up)==50
 anchors=[]
 for k,bb in raw.items():
  i,_=k
  for h in HOPS:
   if i+4*h>196:continue
   chain=walk(k,h,links);dt=tt[np.arange(i+4,i+4*h+1,4)]-tt[i];target=np.full((4,4),np.nan)
   for j,q in enumerate(chain):target[j]=raw[q]
   anchors.append((k,h,bb,chain,dt,target))
 allrows=[];arrays=[];targets=[];dts=[]
 for a in ARMS:
  for k,h,clean,chain,dt,target in anchors:
   i,_=k;match=matches[a].get(k);q=match[0] if match else None;x=lookup[a].get(q);high=bool(x and x['confidence']>=.4)
   tid=track[a].get(q);hist=[] if tid is None else [(j,b) for j,b in history[a][tid] if j<=i and tt[i]-tt[j]<=2.+1e-9]
   eligible=bool(high and len(hist)>=2);survived=len(chain)==h;arr=np.full((3,4,4),np.nan)
   r=dict(clip_id=cid,cohort=cohort,arm=a,anchor_idx=i,clean_anchor_det=k[1],hops=h,actual_dt_s=float(dt[-1]),match_any=int(match is not None),match_high=int(high),matched_det=q[1] if q else None,matched_iou=match[1] if match else None,matched_conf=x['confidence'] if x else None,emitted_any=int(tid is not None),emitted_high=int(high and tid is not None),track_id=tid,past_observations=len(hist),history_eligible=int(eligible),chain_survived=int(survived),joint_eligible=int(eligible and survived),target_det_ids=';'.join(str(v[1]) for v in chain),anchor_center_delta_px=float(np.linalg.norm(image_z(x['box'])[:2]-image_z(clean)[:2])) if x else None,target_movement_px=float(np.linalg.norm(image_z(target[h-1])[:2]-image_z(clean)[:2])) if survived else None)
   for m in METHODS:
    for metric in ('abs_error_px','displacement_error_px','ADE_px','box_iou'):r[m+'_'+metric]=None
   if eligible:
    assert hist[-1][0]==i and np.allclose(hist[-1][1],x['box'])
    zz=np.array([image_z(b) for j,b in hist]);times=np.array([tt[j] for j,b in hist])
    origin,s,projection,_=predict(zz,times,state[a][(i,tid)],dt);arr[:,:h]=projection
    if survived:
     for j,m in enumerate(METHODS):
      r.update({m+'_'+name:v for name,v in measure(origin[j],s[j],projection[j],zz[-1],target[:h]).items()})
   r['array_row']=len(allrows);allrows.append(r);arrays.append(arr);targets.append(target);dd=np.full(4,np.nan);dd[:h]=dt;dts.append(dd)
 assert len(allrows)==len(anchors)*3
 # Fixed cohort summaries; explicit attrition; conditional residuals use identical clean reference keys.
 by={(r['arm'],r['anchor_idx'],r['clean_anchor_det'],r['hops']):r for r in allrows}
 paired=[];summary=[]
 for a in ARMS:
  for h in HOPS:
   rr=[r for r in allrows if r['arm']==a and r['hops']==h];base=[by['clean',r['anchor_idx'],r['clean_anchor_det'],h] for r in rr]
   joint=[(x,y) for x,y in zip(base,rr) if x['joint_eligible'] and y['joint_eligible']]
   z=dict(clip_id=cid,cohort=cohort,arm=a,hops=h,anchors=len(rr),chain_survived=sum(r['chain_survived'] for r in rr),**{k:sum(r[k] for r in rr) for k in STEPS},paired_joint=len(joint))
   z.update({k+'_fraction':ratio(z[k],z['anchors']) for k in STEPS})
   for k in STEPS:z[k+'_delta_fraction']=ratio(sum(y[k]-x[k] for x,y in zip(base,rr)),len(rr))
   for m in METHODS:
    for metric in ('abs_error_px','displacement_error_px','ADE_px','box_iou'):
     key=m+'_'+metric;z[key+'_median']=med([r[key] for r in rr]);z[key+'_paired_delta_median']=med([y[key]-x[key] for x,y in joint])
   summary.append(z)
   for x,y in zip(base,rr):
    assert x['target_det_ids']==y['target_det_ids'] and x['chain_survived']==y['chain_survived']
    q=dict(arm=a,anchor_idx=y['anchor_idx'],clean_anchor_det=y['clean_anchor_det'],hops=h,clean_joint=x['joint_eligible'],arm_joint=y['joint_eligible'],paired_joint=int(x['joint_eligible'] and y['joint_eligible']))
    for m in METHODS:q[m+'_paired_abs_delta_px']=y[m+'_abs_error_px']-x[m+'_abs_error_px'] if q['paired_joint'] else None
    paired.append(q)
 table(d/'forecasts.csv',allrows,FIELDS)
 table(d/'paired_anchor_ledger.csv',paired,['arm','anchor_idx','clean_anchor_det','hops','clean_joint','arm_joint','paired_joint']+[m+'_paired_abs_delta_px' for m in METHODS])
 table(d/'tracks.csv',tracks,['arm','sample_idx','source_frame','elapsed_s','track_id','detection_id','class_id','confidence','x1','y1','x2','y2','filtered_x1','filtered_y1','filtered_x2','filtered_y2']);table(d/'updates.csv',updates);table(d/'summary.csv',summary)
 temp=d/'forecast_paths.tmp.npz';np.savez_compressed(temp,predicted_boxes=np.asarray(arrays,np.float32).reshape(-1,3,4,4),target_boxes=np.asarray(targets,np.float32).reshape(-1,4,4),dt_s=np.asarray(dts,np.float64).reshape(-1,4),methods=np.array(METHODS));temp.replace(d/'forecast_paths.npz')
 temp=d/'states.tmp.npz';np.savez_compressed(temp,states=np.asarray(states,np.float64).reshape(-1,78),arms=np.array(ARMS));temp.replace(d/'states.npz')
 put(marker,dict(source_sha=c['sha256'],anchors=len(anchors),rows=len(allrows),joint=sum(r['joint_eligible'] for r in allrows),hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=marker}))
 print('checkpoint',cid,len(anchors),'anchors',len(allrows),'rows',flush=True);return summary
def aggregate(rows,d):
 q=[]
 for cohort in RUNS:
  for a in ARMS:
   for h in HOPS:
    rr=[r for r in rows if r['cohort']==cohort and r['arm']==a and int(r['hops'])==h]
    out=dict(cohort=cohort,arm=a,hops=h,clips=len(rr),eligible_clips=sum(int(r['anchors'])>0 for r in rr),paired_joint_clips=sum(int(r['paired_joint'])>0 for r in rr))
    for k in ('anchors','chain_survived','paired_joint',*STEPS):out[k]=sum(int(r[k]) for r in rr)
    for k in rr[0]:
     if k.endswith(('_fraction','_median')):out[k+'_equal_clip_median']=med([r[k] for r in rr])
    q.append(out)
 table(d/'cohort_summary.csv',q)
 fig,axs=plt.subplots(2,2,figsize=(12,8))
 for i,cohort in enumerate(RUNS):
  rr=[r for r in q if r['cohort']==cohort and r['hops']==4];x=np.arange(4)
  for r in rr:axs[i,0].plot(x,[r[k+'_fraction_equal_clip_median'] for k in STEPS],'-o',label=r['arm'])
  axs[i,0].set_xticks(x,['matched high','emitted high','history','joint']);axs[i,0].set_ylim(0,1.04);axs[i,0].set_ylabel('Equal-clip median fraction');axs[i,0].legend();axs[i,0].set_title(('Primary' if i==0 else 'Supplement')+' | 2s clean-anchor attrition')
  for j,m in enumerate(METHODS):
   vals=[r[m+'_abs_error_px_paired_delta_median_equal_clip_median'] for r in rr];axs[i,1].bar(np.arange(3)+(j-1)*.23,[np.nan if v is None else v for v in vals],.23,label=m)
  axs[i,1].set_xticks(range(3),ARMS);axs[i,1].axhline(0,color='k',lw=.7);axs[i,1].set_ylabel('Paired absolute residual delta (px)');axs[i,1].set_title('Joint survivors only | not truth');axs[i,1].legend()
 fig.tight_layout();fig.savefig(d/'detector_to_forecast_propagation.png',dpi=150);plt.close(fig)
 return q
def test():
 J.test();K.test()
 # Classical matching invariant to the dummy embedding; only diagnostics compute cosine.
 det=[[dict(id=0,class_id=2,confidence=.9,box=np.array([10.+i/4,20.,40.+i/4,60.]),key=(i,0),embedding=np.zeros(512,np.float32),metric=None,R=None,depth=0.,sigma=0.)] if i%4==0 else [] for i in range(197)]
 ts=np.arange(197)*.125;frames=list(range(197))
 a=J.run_variant(('classical',2,0),det,ts,frames,{},J.geometric(det),None)
 for q in det:
  for r in q:r['embedding']=np.ones(512,np.float32)/np.sqrt(512)
 b=J.run_variant(('classical',2,0),det,ts,frames,{},J.geometric(det),None)
 assert a[1]==b[1] and np.array_equal(a[2],b[2])
 assert len(a[2][0])==77
 print('classical embedding-invariance and state shape PASS')
def main():
 d=pathlib.Path(sys.argv[1]);jid=sys.argv[2];E=d.parent;p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 allrows=[]
 for run in RUNS:
  for c in rd(B/run/'freeze/clip_manifest_private.csv'):allrows+=clip(c,run,d/c['clip_id'],E)
 assert len(allrows)==270
 table(d/'all_clip_summary.csv',allrows);co=aggregate(allrows,d)
 put(d/'result.json',dict(status='PASS',job_id=jid,clips=30,arms=3,clip_arm_horizon_rows=len(allrows),anchor_horizon_keys=sum(int(r['anchors']) for r in allrows if r['arm']=='clean'),forecast_rows=sum(int(r['anchors']) for r in allrows),scope='Controlled detector-output substitution only; clean detector overlap chain proxy and joint survivor attrition; no physical corruption or ground-truth accuracy',summary_hashes={f:sha(d/f) for f in ('all_clip_summary.csv','cohort_summary.csv','detector_to_forecast_propagation.png')}))
if __name__=='__main__':
 if sys.argv[1:]==['--selftest']:test()
 else:main()
