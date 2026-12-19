"""Deliberately designed conservative visibility guard; independent diagnostic.
Hypothesis: false FREE on actor surfaces can be reduced by local occupied clearance
and camera-ray shadow veto. Never infer OCCUPIED from a veto; withdraw FREE to UNKNOWN.
Preregister a 2x2 factorial ablation and fixed physical margins, no fresh-label tuning.
"""
import sys,time,os,datetime,collections,traceback,hashlib,subprocess,shutil
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
sys.path[:0]=['/home/michael/.cache/drivescene-yolo-py','/home/michael/.cache/drivescene-segformer-py']
import numpy as np,cv2,torch
from phase9_X_adapt import X,M,DATA,COLLECTION,ROOT,S,U,V,read,rows,dump,source,load,cohort,masks,grids,metrics,features,model,check,sha,save_csv
from phase9_carla_geometry import ds_ego_from_optical
G=X/'visibility_guard';G.mkdir(exist_ok=True)
NAMES=['none','clearance','shadow','combined']
def preregister():
 path=G/'design.json'
 if path.exists():
  z=read(X/'collection/guard_support_reporting_revision.json')
  assert read(path)['source_sha256']==z['original_source_sha256']
  assert z['original_source_sha256']==sha(X/'collection/semantic_support_revision_original/phase9_X_visibility_guard.py')
  assert z['revised_source_sha256']==sha(Path(__file__))
  assert z['original_design_sha256']==sha(path)
  return
 dump(path,dict(status='PREREGISTERED_BEFORE_FRESH_MODEL_EVALUATION',hypothesis='False FREE from missed or misprojected actor surface may be reduced by conservative occupied-cell clearance and line-of-sight shadow. Veto maps FREE to UNKNOWN, not OCCUPIED.',design='2x2 fixed factorial: neither guard, each individually, and combination. One-meter radial clearance around predicted occupied cells (two 0.5m cells); actor shadow starts 2m before median corrected center-box depth and extends behind its projected horizontal span plus 10% width on each side. Margins chosen a priori as physical uncertainty allowances, not tuned against fresh data.',selection='Choose on preexisting fit pairs 00/01 only. Require false-free <=.02 and retain >=80% of adapted baseline free recall; select highest recall if feasible; otherwise minimize false-free among candidates retaining >=50% of baseline recall, report no promotion. Validate once on pairs 02/03 and separately on fresh 80 scenes. No adjustment after validation. Occupancy unchanged. Require same gates on development validation and fresh cohort; never certify safety.',scope='Original adapter already fitted; no additional learned parameters or weights; development-evidence fit and validation only. Fresh model results inaccessible until design and selection frozen. Same CARLA assets, sparse reference support, no deployment claims.',source_sha256=sha(Path(__file__)),adapter_protocol_sha256=sha(M/'protocol.json'),fresh_plan_sha256=sha(COLLECTION/'fresh_plan.json')))
def status(stage,state,**kw):
 q=dict(stage=stage,status=state,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw);dump(G/'status.json',q);print(q,flush=True)
def get_guards(po,dep,K,T,dets):
 # Euclidean clearance: cells with predicted occupancy within 1m.
 if po.any():clear=cv2.distanceTransform((~po).astype(np.uint8),cv2.DIST_L2,cv2.DIST_MASK_PRECISE)*.5<=1.
 else:clear=np.zeros(po.shape,bool)
 rr,cc=np.indices(S.shape);gx,gy=S.grid_to_ego_center(rr,cc)
 p=np.stack([gx,gy,np.zeros_like(gx)],-1)
 camera=(p-T[:3,3])@T[:3,:3];z=camera[:,:,2]
 with np.errstate(divide='ignore',invalid='ignore'):u=K[0,0]*camera[:,:,0]/z+K[0,2]
 shadow=np.zeros(po.shape,bool)
 for b in dets:
  x1,y1,x2,y2=[float(b[k]) for k in ('x1','y1','x2','y2')]
  width=x2-x1;height=y2-y1
  if min(width,height)<12:continue
  cx=(x1+x2)/2;cy=(y1+y2)/2;r=np.clip(.1*min(width,height),4,12)
  patch=(np.abs(U-cx)<=r)&(np.abs(V-cy)<=r)&np.isfinite(dep)&(dep>=1)&(dep<80)
  if not patch.any():continue
  depth=float(np.median(dep[patch]))
  shadow |= (z>=max(1.,depth-2.)) & (u>=x1-.1*width) & (u<=x2+.1*width)
 return {'none':np.zeros(po.shape,bool),'clearance':clear,'shadow':shadow,'combined':clear|shadow}
def summarize(rr):
 out={}
 for name in NAMES:
  a=[r for r in rr if r['variant']==name]
  z={k:sum(int(r[k]) for r in a) for k in ('free_tp','free_false','free_ref','occ_tp','occ_ref','free_pred','free_unknown','occ_false','occ_pred','occ_unknown')}
  z.update(frames=len(a),episodes=len({r['episode'] for r in a}),free_recall=z['free_tp']/max(z['free_ref'],1),occ_recall=z['occ_tp']/max(z['occ_ref'],1),false_free=z['free_false']/max(z['occ_ref'],1),known_free_precision=z['free_tp']/max(z['free_tp']+z['free_false'],1))
  out[name]=z
 for z in out.values():z['recall_retention']=z['free_recall']/max(out['none']['free_recall'],1e-12)
 return out
def gate(z):return z['false_free']<=.02 and z['recall_retention']>=.8
def select(s):
 feasible=[n for n in NAMES[1:] if gate(s[n])]
 if feasible:return max(feasible,key=lambda n:s[n]['free_recall'])
 pool=[n for n in NAMES[1:] if s[n]['recall_retention']>=.5]
 return min(pool or NAMES[1:],key=lambda n:(s[n]['false_free'],-s[n]['free_recall']))
def dev():
 preregister();p=check();assert read(G/'design.json')['adapter_protocol_sha256']==sha(M/'protocol.json')
 torch.set_num_threads(1);cv2.setNumThreads(1)
 ck=torch.load(M/(p['selected']+'.pt'),weights_only=True,map_location='cpu');n=ck['n'];net=model(n).eval();net.load_state_dict(ck['state'])
 eps=sorted(DATA.iterdir());assert len(eps)==40
 result={};chosen=None
 for group in ('fit','validation'):
  rr=[]
  for i,e in enumerate([e for e in eps if cohort(e)==group]):
   R,frames,refs=source(e);K=np.array(read(e/'input/calibration.json')['K'])
   for r in frames:
    T,d,sg,st,t,det,rf,ro=load(e,r,refs);b,c=masks(det);f=features(d,R,T,sg,b,c)
    with torch.inference_mode():
     z=torch.from_numpy(f.reshape(-1,f.shape[-1])[:,:n].copy())
     corrected=(z[:,0]+net(z).squeeze(1).clamp(-2,2)).exp().clamp(.1,150).numpy().reshape(d.shape)
    pf,po=grids(corrected,R,T,sg,b,c)
    for name,mask in get_guards(po,corrected,K,T,det).items():
     rr.append(dict(episode=e.name,frame=r['frame'],variant=name,**metrics(pf&~mask,po,rf,ro)))
   status('dev_'+group,'RUNNING',episodes=i+1,planned=20)
  save_csv(G/(group+'_per_frame.csv'),rr);result[group]=summarize(rr);assert len(rr)==20*40*4
  if group=='fit':
   chosen=select(result[group]);dump(G/'selection.json',dict(status='FROZEN_GUARD_SELECTION',selected=chosen,fit=result[group],design_sha256=sha(G/'design.json')))
  else:assert chosen==read(G/'selection.json')['selected']
 dump(G/'development_summary.json',dict(status='PASS_EXECUTION',selected=chosen,validation_gate_pass=gate(result['validation'][chosen]),results=result))
 dump(G/'frozen.json',dict(status='FROZEN_BEFORE_FRESH_GUARD_EVALUATION',selected=chosen,design_sha256=sha(G/'design.json'),selection_sha256=sha(G/'selection.json'),development_sha256=sha(G/'development_summary.json')))
def fresh():
 frozen=read(G/'frozen.json')
 for name,key in [('design.json','design_sha256'),('selection.json','selection_sha256'),('development_summary.json','development_sha256')]:assert sha(G/name)==frozen[key]
 selection=frozen['selected'];pred=X/'adapted'/'9C'/'holdout'/'predictions';ref=X/'adapted'/'9C'/'holdout'/'evaluation'/'grids'
 assert read(pred/'progress.json')['status']=='PASS'
 eps=sorted((COLLECTION/'holdout').iterdir());assert len(eps)==80
 rr=[];review=G/'review';review.mkdir(exist_ok=True)
 from export_phase3_candidate_interface import bev
 for i,e in enumerate(eps):
  K=np.array(read(e/'input/calibration.json')['K'])
  for j,r in enumerate(q for q in rows(e/'input/sensor_frames.csv') if q['primary_2hz']=='1'):
   f=r['frame'];T=ds_ego_from_optical(json.loads(r['ego_world_matrix']),json.loads(r['camera_world_matrix']))
   with np.load(pred/e.name/(f+'.npz'),allow_pickle=False) as z:dep=z['depth_stride4'];state=z['state']
   det=read(pred/e.name/(f+'.json'))['detections'];pf=state==1;po=state==2
   variants=get_guards(po,dep,K,T,det)
   # reference enters only after prediction and all counterfactual masks are complete
   with np.load(ref/e.name/(f+'.npz'),allow_pickle=False) as z:rf=z['reference_ground'];ro=z['reference_visible_actor_surface']
   for name,mask in variants.items():rr.append(dict(episode=e.name,frame=f,variant=name,**metrics(pf&~mask,po,rf,ro)))
   if j in (10,20) and i%4==0:
    new=state.copy();new[pf&variants[selection]]=0
    a=bev(state,np.zeros(S.shape,bool),'Adapted');b=bev(new,np.zeros(S.shape,bool),'Visibility guard')
    assert cv2.imwrite(str(review/(e.name+'_'+f+'.png')),np.hstack([a,b]))
  status('fresh','RUNNING',episodes=i+1,planned=80)
 assert len(rr)==80*40*4;save_csv(G/'fresh_per_frame.csv',rr)
 plan={s['id']:s for s in read(COLLECTION/'fresh_plan.json')}
 overall=summarize(rr)
 families={f:summarize([r for r in rr if plan[r['episode']]['family']==f]) for f in sorted({s['family'] for s in plan.values()})}
 devpass=read(G/'development_summary.json')['validation_gate_pass'];freshpass=gate(overall[selection])
 dump(G/'summary.json',dict(status='PASS_EXECUTION',selected=selection,development_gate_pass=devpass,fresh_gate_pass=freshpass,scenario_support=read(X/'collection/audit.json'),disposition='CANDIDATE_FOR_REVIEW' if devpass and freshpass and not read(X/'collection/audit.json')['unsupported_pairs'] else 'NO_PROMOTION',overall=overall,families=families,limitations='Only FREE withdrawals; occupancy and object tracking unchanged. Fresh evaluation uses original full resolution adapted occupancy grids, compared to their own baseline; development uses matched stride-four lattice. Proxy labels; no safety claim. CARLA maps and actors repeated. No post-hoc parameter selection.'))
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(8,5))
 for k,v in overall.items():ax.scatter(v['free_recall']*100,v['false_free']*100,s=70,label=k)
 ax.axhline(2,color='red',linestyle='--',label='Predeclared false-free gate');ax.axvline(overall['none']['free_recall']*80,color='gray',linestyle='--',label='80% recall retention')
 ax.set_xlabel('Free-space recall (%)');ax.set_ylabel('False FREE on visible actor surface (%)');ax.legend();fig.tight_layout();fig.savefig(G/'guard_tradeoff.png',dpi=180);plt.close(fig)
def main():
 preregister()
 if '--prepare' in sys.argv:return
 lock=G/'lock'
 with lock.open('x') as f:f.write(str(os.getpid()))
 try:
  status('development','RUNNING')
  if not (G/'frozen.json').exists():dev()
  status('await_fresh','QUEUED',selected=read(G/'frozen.json')['selected'])
  start=time.monotonic()
  while True:
   a=read(X/'supervisor/status.json')
   if a['status']=='STOPPED_WITH_ERROR':raise RuntimeError('Original expansion failed; no fresh scoring')
   if a['status']=='NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING':
    # Do not contend with the scheduled stress evaluation.
    b=read(X/'stress/status.json')
    if b['status'] in ('NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING','STOPPED_WITH_ERROR'):break
   if time.monotonic()-start>10*3600:raise TimeoutError('Predecessor wait exceeded')
   time.sleep(45)
  fresh()
  status('visibility_guard','NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING',disposition=read(G/'summary.json')['disposition'])
 except BaseException as e:traceback.print_exc();status('visibility_guard','STOPPED_WITH_ERROR',error=repr(e));raise
 finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
