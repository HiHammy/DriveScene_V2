"""Causal image-space forecasts against independent-of-tracker detector overlap proxy."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import csv,collections,hashlib,json,math,pathlib,sys
import numpy as np,cv2
from drivescene_tracker import image_z,image_box
from phase4_diagnostic_metrics import iou
B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')
V=[f'{a}_D{d}_M{m}' for a in ('classical','appearance') for d in (2,4,8) for m in (0,2,4,8) if m==0 or m>=d]
METHODS=('CP','CV','KF')
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def rd(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def read(p):return json.loads(p.read_text())
def put(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,allow_nan=False));t.replace(p)
def table(p,data,fields=None):
 assert data or fields
 t=p.with_suffix('.tmp')
 with t.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields or list(data[0]));w.writeheader();w.writerows(data)
 t.replace(p)
def box(r):return np.array([float(r[k]) for k in ('x1','y1','x2','y2')])
def med(a):
 z=[float(x) for x in a if x is not None and x!=''];return float(np.median(z)) if z else None
def walk(key,h,links):
 chain=[]
 for _ in range(h):
  if key not in links:break
  key=links[key];chain.append(key)
 return chain
def predict(zz,tt,xf,dt):
 z=zz[-1];t=tt-tt[-1];den=float(t@t)
 assert len(zz)>=2 and den>0 and np.all(t[:-1]<0)
 v=(t[:,None]*(zz-z)).sum(axis=0)/den
 origins=np.array([z,z,xf[:4]])
 velocities=np.array([np.zeros(4),v,xf[4:8]])
 states=origins[:,None,:]+velocities[:,None,:]*dt[None,:,None]
 projected=np.array([[image_box(x) for x in m] for m in states])
 clipping=np.sum((states[:,:,2:]<0)|(states[:,:,2:]>10),axis=(1,2))
 return origins,states,projected,clipping
def measure(orig,states,bb,raw_z,target):
 center=np.array([image_z(x)[:2] for x in target]);end=center[-1]
 e=np.linalg.norm(states[:,:2]-center,axis=1)
 disp=float(np.linalg.norm((states[-1,:2]-orig[:2])-(end-raw_z[:2])))
 return dict(abs_error_px=float(e[-1]),displacement_error_px=disp,ADE_px=float(e.mean()),box_iou=float(iou(bb[-1],target[-1])))
def test():
 z=np.array([[20,30,3,3],[21,32,3,3],[22,34,3,3]],float);t=np.array([0.,.5,1.]);xf=np.r_[z[-1],[2,4,0,0]]
 o,s,b,c=predict(z,t,xf,np.array([.5,1.]))
 assert np.allclose(s[1],s[2]) and np.allclose(s[1,-1,:2],[24,38])
 m=measure(o[1],s[1],b[1],z[-1],b[1]);assert m['abs_error_px']<1e-8 and m['displacement_error_px']<1e-8
 assert walk((0,1),2,{(0,1):(4,0)})==[(4,0)]
 print('synthetic causal velocity/KF and missing chain tests PASS')
def caseplate(dest,c,frames,row,bb,target):
 source=B/'Phase10_Intake'/c['relative_path'];assert sha(source)==c['sha256'];cap=cv2.VideoCapture(str(source));assert cap.isOpened()
 seek=frames[int(row['anchor_idx'])+4*int(row['hops'])];im=None
 try:
  for n in range(seek+1):
   assert cap.grab()
   if n==seek:
    ok,im=cap.retrieve();assert ok and round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
 finally:cap.release()
 assert im is not None
 colors=[(0,255,255),(255,160,20),(255,70,255)];h=int(row['hops'])
 for k,m in enumerate(METHODS):
  q=bb[k,h-1];x1,y1,x2,y2=np.clip(q,[-10000]*4,[10000]*4).astype(int);cv2.rectangle(im,(x1,y1),(x2,y2),colors[k],2);cv2.putText(im,m,(x1,max(20,y1)),0,.7,colors[k],2)
 q=target[h-1];x1,y1,x2,y2=q.astype(int);cv2.rectangle(im,(x1,y1),(x2,y2),(0,255,0),2);cv2.putText(im,'Detector link candidate (not GT)',(x1,max(20,y1-15)),0,.55,(0,255,0),2)
 cv2.putText(im,f"{row['variant']} | {row['actual_dt_s']:.3f}s | candidate agreement only",(10,25),0,.7,(255,255,255),2)
 assert cv2.imwrite(str(dest/'fixed_forecast_candidate.png'),im)
def clip(c,run,d,root,select):
 mark=d/'complete.json'
 if mark.exists():
  m=read(mark);assert m['source_sha']==c['sha256'] and all(sha(d/f)==h for f,h in m['hashes'].items());return rd(d/'summary.csv'),rd(d/'paired_variants.csv')
 cid=c['clip_id'];J=root/'10J_tracking_v1'/cid;D=root/'10J_perception_cache'/cid;G=root/'10G_calibration_feasibility_v1'/cid
 for f in ('tracks.csv','states.npz','proxy_links.csv'):assert sha(J/f)==read(J/'complete.json')['hashes'][f]
 assert sha(D/'detections.csv')==read(D/'complete.json')['hashes']['detections.csv'];assert sha(G/'timestamps.csv')==read(G/'complete.json')['timestamp_sha']
 time=rd(G/'timestamps.csv');tt=np.array([float(x['container_elapsed_s']) for x in time]);frames=[int(x['source_frame']) for x in time];assert len(frames)==197 and np.all(np.diff(tt)>0)
 raw={}
 for x in rd(D/'detections.csv'):
  i=int(x['sample_idx']);k=int(x['detection_id']);assert frames[i]==int(x['source_frame'])
  if i%4==0 and float(x['confidence'])>=.4:raw[(i,k)]=box(x)
 # First variant's raw links must be identical to every other variant; ignore assigned IDs.
 by=collections.defaultdict(dict)
 for x in rd(J/'proxy_links.csv'):
  k=(int(x['i']),int(x['det_i']));v=(int(x['j']),int(x['det_j']));assert k in raw and v in raw and v[0]==k[0]+4
  assert k not in by[x['variant']];by[x['variant']][k]=v
 links=by.get(V[0],{});assert all(by.get(v,{})==links for v in V)
 raw= dict(sorted(raw.items()))
 track=collections.defaultdict(dict);history=collections.defaultdict(lambda:collections.defaultdict(list))
 for x in rd(J/'tracks.csv'):
  v=x['variant'];i=int(x['sample_idx']);k=int(x['detection_id']);tid=int(x['track_id']);assert v in V and frames[i]==int(x['source_frame'])
  track[v][(i,k)]=tid;history[v][tid].append((i,box(x)))
 for v in V:
  for h in history[v].values():h.sort(key=lambda x:x[0]);assert len({x[0] for x in h})==len(h)
 state=collections.defaultdict(dict)
 with np.load(J/'states.npz') as z:
  assert z['variants'].tolist()==V
  for a in z['states']:
   v=V[int(a[0])];i=int(a[1]);tid=int(a[2])
   if i%4==0 and int(a[3]) and int(a[5]):state[v][(i,tid)]=a[6:14].copy()
 anchors=[]
 for key,bb in raw.items():
  i,k=key
  for h in (1,2,4):
   if i+4*h<=196:
    chain=walk(key,h,links);dt=tt[np.arange(i+4,i+4*h+1,4)]-tt[i];target=np.full((4,4),np.nan)
    for j,q in enumerate(chain):target[j]=raw[q]
    anchors.append((key,h,bb,chain,dt,target))
 result=[];forecasts=[];targets=[];dts=[];case=None
 for v in V:
  for key,h,bb,chain,dt,target in anchors:
   i,k=key;tid=track[v].get(key);hist=[] if tid is None else [(j,b) for j,b in history[v][tid] if j<=i and tt[i]-tt[j]<=2.+1e-9]
   eligible=bool(len(hist)>=2);survived=len(chain)==h;arr=np.full((3,4,4),np.nan)
   one=dict(clip_id=cid,cohort=run,variant=v,anchor_idx=i,anchor_det=k,hops=h,nominal_horizon_s=h*.5,actual_dt_s=float(dt[-1]),anchor_emitted=int(tid is not None),track_id=tid,past_observations=len(hist),past_span_s=float(tt[i]-tt[hist[0][0]]) if hist else None,history_eligible=int(eligible),chain_hops=len(chain),chain_survived=int(survived),joint_eligible=int(eligible and survived),target_det_ids=';'.join(str(q[1]) for q in chain),target_movement_px=float(np.linalg.norm(image_z(target[h-1])[:2]-image_z(bb)[:2])) if survived else None)
   measures={m:{k:None for k in ('abs_error_px','displacement_error_px','ADE_px','box_iou','log_size_clips')} for m in METHODS}
   if eligible:
    assert hist[-1][0]==i and np.allclose(hist[-1][1],bb);xf=state[v][(i,tid)]
    zz=np.array([image_z(b) for j,b in hist]);times=np.array([tt[j] for j,b in hist])
    origin,s,projection,clipping=predict(zz,times,xf,dt);arr[:,:h]=projection
    for k0,m in enumerate(METHODS):
     if survived:measures[m].update(measure(origin[k0],s[k0],projection[k0],zz[-1],target[:h]))
     measures[m]['log_size_clips']=int(clipping[k0])
   for m in METHODS:one.update({m+'_'+k:v for k,v in measures[m].items()})
   one['array_row']=len(result);result.append(one);forecasts.append(arr);targets.append(target);dd=np.full(4,np.nan);dd[:h]=dt;dts.append(dd)
   if select and case is None and v=='appearance_D8_M8' and h==4 and eligible and survived:case=(one,arr.copy(),target.copy())
 # Record empty-anchor clips as valid empty evidence, with consistent schema.
 fields=['clip_id','cohort','variant','anchor_idx','anchor_det','hops','nominal_horizon_s','actual_dt_s','anchor_emitted','track_id','past_observations','past_span_s','history_eligible','chain_hops','chain_survived','joint_eligible','target_det_ids','target_movement_px']+[m+'_'+k for m in METHODS for k in ('abs_error_px','displacement_error_px','ADE_px','box_iou','log_size_clips')]+['array_row']
 table(d/'forecasts.csv',result,fields)
 tmp=d/'forecast_paths.tmp.npz';np.savez_compressed(tmp,predicted_boxes=np.asarray(forecasts,np.float32).reshape(-1,3,4,4),target_boxes=np.asarray(targets,np.float32).reshape(-1,4,4),dt_s=np.asarray(dts,np.float64).reshape(-1,4),methods=np.array(METHODS));tmp.replace(d/'forecast_paths.npz')
 if case is not None:caseplate(d,c,frames,*case)
 ss=[];pair=[]
 for v in V:
  for h in (1,2,4):
   rr=[x for x in result if x['variant']==v and x['hops']==h]
   joint=[x for x in rr if x['joint_eligible']];s=dict(clip_id=cid,cohort=run,variant=v,hops=h,anchors=len(rr),emitted=sum(x['anchor_emitted'] for x in rr),history_eligible=sum(x['history_eligible'] for x in rr),chain_survived=sum(x['chain_survived'] for x in rr),joint_eligible=len(joint),actual_dt_min_s=min([x['actual_dt_s'] for x in rr],default=None),actual_dt_max_s=max([x['actual_dt_s'] for x in rr],default=None),target_movement_median_px=med([x['target_movement_px'] for x in joint]))
   for m in METHODS:
    for metric in ('abs_error_px','displacement_error_px','ADE_px','box_iou'):s[m+'_'+metric+'_median']=med([x[m+'_'+metric] for x in joint])
   for a,b in [('CP','CV'),('CP','KF'),('CV','KF')]:
    for metric in ('abs_error_px','displacement_error_px','ADE_px','box_iou'):s[b+'_minus_'+a+'_'+metric+'_median']=med([x[b+'_'+metric]-x[a+'_'+metric] for x in joint])
   ss.append(s)
 lookup={(x['variant'],x['hops'],x['anchor_idx'],x['anchor_det']):x for x in result}
 pairs=[]
 for a in ('classical','appearance'):
  pairs +=[(f'{a}_D2_M2',f'{a}_D2_M8'),(f'{a}_D2_M8',f'{a}_D8_M8')]
 pairs +=[(v,v.replace('classical','appearance')) for v in V if v.startswith('classical')]
 for a,b in pairs:
  for h in (1,2,4):
   common=[]
   for key,h0,bb,chain,dt,target in anchors:
    if h0!=h:continue
    x=lookup[(a,h,*key)];y=lookup[(b,h,*key)]
    if x['joint_eligible'] and y['joint_eligible']:common.append((x,y))
   for m in METHODS:pair.append(dict(clip_id=cid,cohort=run,base=a,comparison=b,hops=h,method=m,matched_joint_anchors=len(common),median_paired_abs_error_delta_px=med([y[m+'_abs_error_px']-x[m+'_abs_error_px'] for x,y in common])))
 table(d/'summary.csv',ss);table(d/'paired_variants.csv',pair)
 put(mark,dict(source_sha=c['sha256'],anchors_base=len(anchors),variant_rows=len(result),joint_rows=sum(x['joint_eligible'] for x in result),selected_case=select,case_saved=case is not None,hashes={p.name:sha(p) for p in d.iterdir() if p.is_file() and p!=mark}))
 print('checkpoint',cid,'anchors',len(anchors),'variant rows',len(result),'joint',sum(x['joint_eligible'] for x in result),flush=True)
 return ss,pair
def aggregate(ss,pairs,d):
 co=[];pp=[]
 for run in RUNS:
  for v in V:
   for h in (1,2,4):
    rr=[x for x in ss if x['cohort']==run and x['variant']==v and int(x['hops'])==h]
    out=dict(cohort=run,variant=v,hops=h,clips=len(rr),**{k:sum(int(x[k]) for x in rr) for k in ('anchors','emitted','history_eligible','chain_survived','joint_eligible')},eligible_clips=sum(int(x['joint_eligible'])>0 for x in rr))
    for k in rr[0]:
     if k.endswith('_median'):out[k+'_equal_clip_median']=med([x[k] for x in rr])
    co.append(out)
  keys=sorted({(x['base'],x['comparison'],int(x['hops']),x['method']) for x in pairs if x['cohort']==run})
  for a,b,h,m in keys:
   rr=[x for x in pairs if x['cohort']==run and x['base']==a and x['comparison']==b and int(x['hops'])==h and x['method']==m]
   pp.append(dict(cohort=run,base=a,comparison=b,hops=h,method=m,eligible_clips=sum(int(x['matched_joint_anchors'])>0 for x in rr),matched_joint_anchors=sum(int(x['matched_joint_anchors']) for x in rr),equal_clip_median_paired_abs_error_delta_px=med([x['median_paired_abs_error_delta_px'] for x in rr])))
 table(d/'cohort_forecast_summary.csv',co);table(d/'cohort_paired_variant_deltas.csv',pp)
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axs=plt.subplots(2,2,figsize=(10,7),constrained_layout=True)
 for ai,run in enumerate(RUNS):
  for aj,v in enumerate(('classical_D2_M0','appearance_D8_M8')):
   ax=axs[ai,aj];rr=[x for x in co if x['cohort']==run and x['variant']==v]
   for m in METHODS:ax.plot([x['hops']*.5 for x in rr],[x[m+'_abs_error_px_median_equal_clip_median'] for x in rr],'-o',label=m)
   ax.set_title(('Primary' if ai==0 else 'Supplement')+' '+v);ax.set_xlabel('Nominal horizon (s)');ax.set_ylabel('Pixel endpoint residual');ax.legend();ax.grid(alpha=.25)
 fig.suptitle('Future detector overlap-chain agreement, not true forecast accuracy');fig.savefig(d/'forecast_agreement.png',dpi=170);plt.close(fig)
 return co
def main():
 cv2.setNumThreads(1)
 if len(sys.argv)==2 and sys.argv[1]=='--selftest':test();return
 d=pathlib.Path(sys.argv[1]);job=sys.argv[2];p=read(d/'protocol.json');assert sha(__file__)==p['script_sha256']
 for f,h in p['frozen_files'].items():assert sha(f)==h,f
 ss=[];pairs=[]
 for run in RUNS:
  cc=rd(B/run/'freeze/clip_manifest_private.csv');sel={0,len(cc)//2,len(cc)-1}
  for i,c in enumerate(cc):
   sub=d/c['clip_id'];sub.mkdir(exist_ok=True);a,b=clip(c,run,sub,d.parent,i in sel);ss+=a;pairs+=b
 assert len(ss)==30*18*3
 table(d/'all_clip_summary.csv',ss);table(d/'paired_variant_details.csv',pairs);co=aggregate(ss,pairs,d)
 put(d/'result.json',dict(status='PASS',job_id=job,clips=30,variant_horizon_rows=len(ss),cohort_summary=co,disposition='CAUSAL_IMAGE_SPACE_FUTURE_DETECTOR_AGREEMENT_ONLY'))
if __name__=='__main__':main()
