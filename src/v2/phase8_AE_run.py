"""Phase 8A-E: exploratory uncertainty and geometric conflict proxies, no confirmation access."""
from pathlib import Path
import csv, json, hashlib, collections, math, time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path.home()/'DriveScene-phase8'; P=R.parent/'DriveScene-phase7'; V=P/'results/v2'; C=P/'configs/v2'
O=R/'results/v2/phase8_AE'; O.mkdir(parents=True,exist_ok=True)
def js(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x): (O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def tab(n,x): pd.DataFrame(x).to_csv(O/n,index=False)
def df(p): return pd.read_csv(p,low_memory=False)
def norm(x): return np.linalg.norm(x,axis=-1)
def local(Q,x): return np.einsum('nji,nj->ni',Q,x)
def quant(x,p): return float(np.quantile(x,p,method='higher'))
def log(s): print(s,flush=True)
manifest=js(R/'configs/v2/phase8_initial_input_manifest.json')
for p,h in manifest['inputs'].items(): assert sha(P/p)==h,p
inputs={str(P/p):h for p,h in manifest['inputs'].items()}
def track(p): inputs[str(p)]=sha(p); return p
class Data:
 def __init__(self,co):
  D=V/('phase67_scaling_data_'+co); M=V/'phase67_scaling_motion_train' if co=='train' else R.parent/'DriveScene-phase6/results/v2/phase6_motion_development'
  for f in ['measurement_rows.csv','frame_timing.csv']:
   p=M/f; expected=js(M/'summary.json')['sha256'][f]; assert sha(p)==expected; track(p)
  self.vi=df(D/'velocity_index.csv'); self.ti=df(D/'trajectory_index.csv')
  self.v=dict(np.load(D/'velocity.npz')); self.t=dict(np.load(D/'trajectory.npz'))
  p=V/'phase67_scaling_models'/('train_oof_predictions.npz' if co=='train' else 'development_predictions_194.npz')
  self.pred=dict(np.load(p)); self.vp=self.pred['velocity']; self.tp=self.pred['cv_hgb']
  self.i=self.t['velocity_index']; self.Q=self.v['Q']; self.T=self.t['query_times']
  self.x=self.v['X']; self.tx=self.t['X']; self.vt=np.einsum('nij,nj->ni',self.Q,self.v['Y'])
  assert len(self.vi)==len(self.x)==len(self.vp); assert len(self.ti)==len(self.i)==len(self.tp)
  keys=['scene','frame','id']; assert not self.vi.duplicated(keys).any()
  assert not self.ti.duplicated(keys).any(); assert np.array_equal(self.vi.iloc[self.i][keys].values,self.ti[keys].values)
  assert np.allclose(self.Q.transpose(0,2,1)@self.Q,np.eye(2),atol=1e-5)
  assert np.allclose(self.Q[self.i],self.t['rotation']); assert np.allclose(self.x[self.i],self.tx)
  assert np.isfinite(self.vp).all() and np.isfinite(self.tp).all()
  assert np.allclose(self.tp,self.t['anchor'][:,None,:]+self.T[:,:,None]*self.vp[self.i,None,:],atol=2e-4,rtol=0)
  assert np.all(self.T[:,0]>0) and np.all(np.diff(self.T)>0)
  assert np.all((self.T[:,-1]>=2.8)&(self.T[:,-1]<=3.2))
  assert np.all(self.t['sequence'][:,:,2][self.t['mask']>0]<=1e-5)
  assert np.allclose(self.t['mask'].sum(1),self.ti.history_count)
  assert np.isfinite(self.x).all()
  self.raw=df(M/'measurement_rows.csv'); frames=df(M/'frame_timing.csv')
  self.m=self.vi[keys].merge(self.raw,on=keys,how='left',validate='one_to_one').merge(frames,on=['scene','frame'],how='left',validate='many_to_one')
  self.a=self.m[['raw_x','raw_y']].values; self.ref=self.m[['reference_center_x','reference_center_y']].values
  self.ego=self.m[['ego_x','ego_y']].values; self.ev=self.v['ego']
  assert np.isfinite(self.a).all() and np.isfinite(self.ego).all()
  assert np.allclose(self.a[self.i],self.t['anchor'])
  assert np.allclose(self.ev,self.m[['ego_vx','ego_vy']].values,atol=1e-6)
  assert np.allclose(self.a-self.ego,self.vi[['los_x','los_y']].values,atol=1e-5)
  self.pe=local(self.Q,self.ref-self.a); self.ve=local(self.Q,self.vt-self.vp)
  self.tk=np.isfinite(self.t['reference']).all((1,2)); self.pk=np.isfinite(self.pe).all(1); self.vk=np.isfinite(self.ve).all(1)
  assert np.array_equal(self.tk,self.ti.reference_valid.astype(bool).values)
  self.te=np.einsum('nji,ntj->nti',self.Q[self.i],self.t['reference']-self.tp)
  self.elig=df(D/'eligibility.csv')
  self.logs=self.vi.log.values; self.tlogs=self.ti.log.values
  self.groups=np.digitize(self.x[:,5],[15,30,50])*2+(self.x[:,6]>=4).astype(int)
  self.tgroups=self.groups[self.i]
  self.co=co
tr=Data('train'); dv=Data('development')
logs=sorted(set(tr.logs),key=lambda x:hashlib.sha256(('phase8-AE-v1'+x).encode()).hexdigest())
fit=set(logs[:8]); cal=set(logs[8:]); assert len(fit)==8 and len(cal)==4 and not (set(dv.logs)&set(logs))
def mask(d,part,trajectory=False):
 a=d.tlogs if trajectory else d.logs
 return np.isin(a,list(fit if part=='fit' else cal)) if d.co=='train' else np.ones(len(a),bool)
# Metadata only: all scene and log identifiers appearing in tracked split/config manifests.
scenes=js(track(R.parent/'datasets/nuscenes_trainval/v1.0-trainval/scene.json'))
mapping={s['name']:s['log_token'] for s in scenes}; mapping.update({s['token']:s['log_token'] for s in scenes})
logset=set(mapping.values()); exposures=collections.defaultdict(set)
def strings(x):
 if isinstance(x,str): yield x
 elif isinstance(x,dict):
  for k,v in x.items(): yield from strings(k); yield from strings(v)
 elif isinstance(x,list):
  for v in x: yield from strings(v)
for p in sorted(C.glob('*.json')):
 z=set(strings(js(p))); matched={mapping[s] for s in z if s in mapping}|(z&logset)
 if matched: exposures[p.name]|=matched; track(p)
used=set().union(*exposures.values())
# Excluded inventories are not proof of use. Keep conservative all-mentions and separate allocation-only candidates.
allocated=set()
for p in sorted(C.glob('*.json')):
 obj=js(p)
 if isinstance(obj,dict): obj={k:v for k,v in obj.items() if k not in ('excluded','unused','remaining','candidate_pool')}
 z=set(strings(obj)); allocated|={mapping[x] for x in z if x in mapping}|(z&logset)
apool=[dict(scene=x['name'],scene_token=x['token'],log=x['log_token'],n_samples=x['nbr_samples']) for x in scenes if x['log_token'] not in allocated]
pd.DataFrame(apool,columns=['scene','scene_token','log','n_samples']).to_csv(O/'metadata_unallocated_diagnostic.csv',index=False)
pool=[dict(scene=s['name'],scene_token=s['token'],log=s['log_token'],n_samples=s['nbr_samples']) for s in scenes if s['log_token'] not in used]
pd.DataFrame(pool,columns=['scene','scene_token','log','n_samples']).to_csv(O/'metadata_candidate_pool.csv',index=False)
audit=dict(status='exploratory only',frozen_inputs_verified=len(manifest['inputs']),fit_logs=sorted(fit),calibration_logs=sorted(cal),development_logs=sorted(set(dv.logs)),known_config_log_count=len(used),allocated_log_count=len(allocated),unallocated_diagnostic_logs=len({p['log'] for p in apool}),unallocated_diagnostic_scenes=len(apool),metadata_candidate_logs=len({p['log'] for p in pool}),metadata_candidate_scenes=len(pool),config_log_counts={k:len(v) for k,v in exposures.items()},metadata_pool_limitation='All mentions conservatively include excluded/protected inventories; separate unallocated diagnostic ignores those inventories but is NOT a fresh cohort. Historical Phase 2/3 exposure not exhaustively certified. No confirmation cohort selected or labels accessed.',cohorts={})
for d in [tr,dv]:
 audit['cohorts'][d.co]=dict(velocity_rows=len(d.vi),position_labeled=int(d.pk.sum()),velocity_labeled=int(d.vk.sum()),trajectory_rows=len(d.ti),trajectory_labeled=int(d.tk.sum()),full_eligibility={k:int(v) for k,v in d.elig.status.value_counts().items()},metric_rows=len(d.raw),max_query_jitter_s=float(np.max(np.abs(d.T-np.arange(1,7)*.5))),max_camera_sample_skew_s=float(np.max(np.abs(d.m.camera_minus_sample_s))))
dump('8A_contract.json',audit); log('8A PASS '+str(audit['cohorts']))
# Current-state uncertainty: fixed vs causal range/history bin scale. No bias correction.
levels=[.5,.8,.9,.95]; metrics=[]; parameters={}; current={}
def metrics_row(stage,method,part,level,group,score,radius):
 if len(score):
  metrics.append(dict(stage=stage,method=method,partition=part,nominal=level,group=group,n=len(score),coverage=float(np.mean(score<=radius)),mean_radius=float(np.mean(radius)),median_radius=float(np.median(radius)),mean_area=float(np.mean(np.pi*radius**2))))
def parts(d,trajectory=False):
 return [('calibration',mask(d,'cal',trajectory))] if d.co=='train' else [('development',mask(d,'dev',trajectory))]
def strata(d,trajectory=False):
 g=d.tgroups if trajectory else d.groups
 return [('all',np.ones(len(g),bool))]+[(f'range_bin_{i//2}_history_{i%2}',g==i) for i in range(8)]
for kind,err,k in [('position','pe','pk'),('velocity','ve','vk')]:
 e=getattr(tr,err); known=getattr(tr,k); f=mask(tr,'fit')&known; c=mask(tr,'cal')&known
 base=max(float(np.median(norm(e[f]))),.01); scales=[]
 for b in range(8):
  z=norm(e[f&(tr.groups==b)]); med=float(np.median(z)) if len(z) else base
  scales.append(max(.01,(len(z)*med+100*base)/(len(z)+100)))
 scales=np.array(scales); inputs_scale={'fixed':np.ones(len(tr.vi)),'conditioned':scales[tr.groups]}
 parameters[kind]=dict(fit_n=int(f.sum()),calibration_n=int(c.sum()),fit_bias_local=e[f].mean(0).tolist(),fit_covariance=np.cov(e[f].T).tolist(),scale_range_history=scales.tolist(),quantiles={})
 for method,s in inputs_scale.items():
  qs={str(p):quant(norm(e[c])/s[c],p) for p in levels}; parameters[kind]['quantiles'][method]=qs
  for d in [tr,dv]:
   ss=np.ones(len(d.vi)) if method=='fixed' else scales[d.groups]
   for p in levels:
    rad=ss*qs[str(p)]
    for part,m in parts(d):
     for group,g in strata(d):
      j=m&g&getattr(d,k); metrics_row('8B_'+kind,method,part,p,group,norm(getattr(d,err)[j]),rad[j])
    if p==.9: current[d.co,kind,method]=rad
# Real actor statuses: read only train/dev gap0 logs, no test. Missing/occluded never assigned fabricated center.
statusrows=[]; age_rows=[]
for d in [tr,dv]:
 root=V/'phase67_scaling_actor_train' if d.co=='train' else R.parent/'DriveScene-phase5/results/v2/phase5_actor_development'
 for scene in sorted(set(d.vi.scene)):
  p=root/scene/'actors_gap0.csv'
  if not p.exists(): continue
  t=df(track(p)); t=t[t.variant=='ttl_20'].copy(); t['cohort']=d.co; assert not t.duplicated(['scene','frame','id']).any()
  t['metric_finite']=np.isfinite(t[['global_x','global_y']]).all(1)
  t['cov_trace']=t.cov_xx+t.cov_yy
  t['metric_eligible']=(t.status=='observed')&(t.metric_age_s<=1e-5)&t.metric_finite
  statusrows.extend(t[['cohort','scene','frame','id','status','metric_age_s','metric_finite','metric_eligible','cov_trace']].to_dict('records'))
if statusrows:
 s=pd.DataFrame(statusrows); tab('8B_actor_status_rows.csv',s)
 for keys,g in s.groupby(['cohort','status'],dropna=False):
  age_rows.append(dict(cohort=keys[0],status=keys[1],rows=len(g),finite_metric=int(g.metric_finite.sum()),metric_eligible=int(g.metric_eligible.sum()),max_age_s=float(g.metric_age_s.max()) if g.metric_age_s.notna().any() else None))
 tab('8B_actor_status_summary.csv',age_rows)
 # Actual emitted covariance by age; no claim calibrated.
 g=s.assign(age_bin=pd.cut(s.metric_age_s,[-.01,.01,.5,1,1.5,2,10])).groupby(['cohort','status','age_bin'],observed=True).cov_trace.agg(['size','median']).reset_index(); tab('8B_covariance_by_age.csv',g)
 # Pair hypothesis covariance to the same track's preceding observed metric row.
 s=s.sort_values(['cohort','scene','id','frame'])
 s['last_observed_trace']=s.cov_trace.where(s.metric_eligible).groupby([s.cohort,s.scene,s.id]).ffill()
 h=s[(s.status=='hypothesis')&s.last_observed_trace.notna()].copy()
 h['trace_change']=h.cov_trace-h.last_observed_trace
 h['age_bin']=pd.cut(h.metric_age_s,[0,.5,1,1.5,2,10],include_lowest=True)
 tab('8B_paired_age_growth.csv',h.groupby(['cohort','age_bin'],observed=True).trace_change.agg(['size','median','min','max']).reset_index())
 tab('8B_proxy_scale.csv',[dict(cohort=d.co,rows=int(d.pk.sum()),median_proxy_m=float(np.median(d.x[d.pk,4])),median_error_m=float(np.median(norm(d.pe[d.pk]))),fraction_error_within_proxy=float(np.mean(norm(d.pe[d.pk])<=d.x[d.pk,4])),corr=float(np.corrcoef(d.x[d.pk,4],norm(d.pe[d.pk]))[0,1])) for d in [tr,dv]])
# Explicitly hypothetical age growth, no position imputation.
age=np.arange(0,3.01,.25); p0=parameters['position']['quantiles']['fixed']['0.9']; v0=parameters['velocity']['quantiles']['fixed']['0.9']
assert np.all(np.diff(p0+age*v0)>=0)
tab('8B_age_growth_synthetic.csv',dict(age_s=age,illustrative_radius_m=p0+age*v0))
dump('8B_parameters.json',parameters); log('8B COMPLETE status rows '+str(len(statusrows)))
# Forecast error covariance: state residual [position,velocity] in causal local frame.
f=mask(tr,'fit',True)&tr.tk&tr.vk[tr.i]
r0=np.einsum('nji,nj->ni',tr.Q[tr.i],tr.t['reference_anchor']-tr.t['anchor'])
res=np.c_[r0,tr.ve[tr.i]]
P4=np.cov(res[f].T); assert np.linalg.eigvalsh(P4).min()>-1e-9
# Uncentered second moment retains bias, covariance is archived separately.
M4=res[f].T@res[f]/f.sum()+np.eye(4)*1e-6
def ellipse(d):
 A=np.zeros((len(d.ti),6,2,4)); A[:,:,:,:2]=np.eye(2); A[:,:,:,2:]=d.T[:,:,None,None]*np.eye(2)
 E=A@M4@A.transpose(0,1,3,2)
 assert np.linalg.eigvalsh(E).min()>0
 scores=np.sqrt(np.einsum('nti,ntij,ntj->nt',d.te,np.linalg.inv(E),d.te))
 return E,scores
calmask=mask(tr,'cal',True)&tr.tk
te=norm(tr.te)
E,es=ellipse(tr)
trajpar=dict(fit_n=int(f.sum()),calibration_n=int(calmask.sum()),state_bias=res[f].mean(0).tolist(),state_covariance=P4.tolist(),state_second_moment=M4.tolist(),pointwise={},simultaneous={})
bands={}
trajrows=[]
for method in ['empirical_circle','propagated_ellipse']:
 score=te if method=='empirical_circle' else es
 # Normalize by per-horizon scale learned on disjoint fit logs for joint score.
 scale=np.median(score[mask(tr,'fit',True)&tr.tk],axis=0); scale=np.maximum(scale,.001)
 trajpar['pointwise'][method]={str(p):[quant(score[calmask,j],p) for j in range(6)] for p in levels}
 trajpar['simultaneous'][method]=dict(scale=scale.tolist(),quantiles={str(p):quant(np.max(score[calmask]/scale,axis=1),p) for p in levels})
 for d in [tr,dv]:
  F,sc=ellipse(d); sc=norm(d.te) if method=='empirical_circle' else sc
  for p in levels:
   for typ in ['pointwise','simultaneous']:
    q=np.array(trajpar['pointwise'][method][str(p)]) if typ=='pointwise' else scale*trajpar['simultaneous'][method]['quantiles'][str(p)]
    rad=np.broadcast_to(q,sc.shape) if method=='empirical_circle' else q*np.sqrt(np.linalg.eigvalsh(F)[:,:,-1])
    area=np.pi*rad**2 if method=='empirical_circle' else np.pi*q**2*np.sqrt(np.linalg.det(F))
    if typ=='simultaneous' and p==.9: bands[d.co,method]=rad
    for part,m in parts(d,True):
     for group,g in strata(d,True):
      j=m&g&d.tk
      if not j.any(): continue
      for h in range(6):
       trajrows.append(dict(method=method,band=typ,partition=part,nominal=p,group=group,horizon_step=h+1,nominal_s=(h+1)*.5,n=int(j.sum()),coverage=float(np.mean(sc[j,h]<=q[h])),mean_radius_m=float(rad[j,h].mean()),mean_area_m2=float(area[j,h].mean())))
      trajrows.append(dict(method=method,band=typ,partition=part,nominal=p,group=group,horizon_step=0,nominal_s=0,n=int(j.sum()),coverage=float(np.mean(np.all(sc[j]<=q,axis=1))),mean_radius_m=float(rad[j].mean()),mean_area_m2=float(area[j].mean())))
dump('8C_parameters.json',trajpar); tab('8B_coverage.csv',metrics); tab('8C_coverage.csv',trajrows)
log('8C COMPLETE')
# 8D: assumed combined disk R=2m, contact time under constant relative motion.
# infinity = no future disk entry under model; NaN = unknown.
def ttc(r,u,R=2.):
 a=np.sum(u*u,axis=-1); b=np.sum(r*u,axis=-1); c=np.sum(r*r,axis=-1)-R*R
 valid=np.isfinite(r).all(-1)&np.isfinite(u).all(-1)
 disc=b*b-a*c
 out=np.full_like(a,np.inf,dtype=float); hit=valid&(c>0)&(a>1e-10)&(b<0)&(disc>=0)
 out[hit]=c[hit]/(-b[hit]+np.sqrt(disc[hit])); out[valid&(c<=0)]=0; out[~valid]=np.nan
 return out
def radial(r,u,R=2.):
 dist=norm(r); close=-np.sum(r*u,axis=-1)/np.maximum(dist,1e-9)
 val=np.isfinite(r).all(-1)&np.isfinite(u).all(-1)
 out=np.full(len(r),np.inf); m=val&(dist>R)&(close>1e-9); out[m]=(dist[m]-R)/close[m]; out[val&(dist<=R)]=0; out[~val]=np.nan
 return out
tests=np.array([[10,0,-2,0,4],[10,0,2,0,np.inf],[10,3,-2,0,np.inf],[1,0,0,0,0],[10,2,-2,0,5],[10,0,0,0,np.inf],[np.nan,0,-2,0,np.nan]])
actual=ttc(tests[:,:2],tests[:,2:4]); assert np.allclose(actual,tests[:,4],equal_nan=True)
tab('8D_analytic_tests.csv',dict(rx=tests[:,0],ry=tests[:,1],vx=tests[:,2],vy=tests[:,3],expected=tests[:,4],actual=actual))
def segment_distance(x,e,v,t):
 d=v*t; frac=np.clip(np.sum((x-e)*d,axis=-1)/np.maximum(np.sum(d*d,axis=-1),1e-12),0,1)
 return norm(x-e-frac[...,None]*d)
assert np.allclose(segment_distance(np.array([[3.,4.],[-2.,0.],[12.,0.]]),np.zeros((3,2)),np.array([[1.,0.]]*3),10),[4,2,2])
assert segment_distance(np.array([[5.,0.]]),np.zeros((1,2)),np.array([[1.,0.]]),10)[0]==0
assert norm(np.array([[5.,0.]])-np.array([[1.,0.]]))[0]>2
def classification(y,p):
 return dict(n=int(len(y)),positive=int(y.sum()),predicted_positive=int(p.sum()),tp=int((y&p).sum()),fp=int((~y&p).sum()),fn=int((y&~p).sum()),tn=int((~y&~p).sum()))
ttcs=[]; conflicts=[]; raw_outputs={}
for d in [tr,dv]:
 r=d.a-d.ego; u=d.vp-d.ev; ref=d.ref-d.ego; ru=d.vt-d.ev
 t=ttc(r,u); rad=radial(r,u); gt=ttc(ref,ru); gt_rad=radial(ref,ru)
 relKnown=np.isfinite(gt)&np.isfinite(t); known=np.isfinite(ref).all(1)&np.isfinite(ru).all(1)
 for part,m in parts(d):
  for method,p,target in [('disk_entry',t,gt),('radial_clearance',rad,gt_rad),('radial_vs_disk',rad,gt)]:
   j=known&m; both=j&np.isfinite(p)&np.isfinite(target)
   within=both&(p<=3)&(target<=3)
   ttcs.append(dict(partition=part,method=method,unknown=int((m&~known).sum()),both_finite=int(both.sum()),mae_s=float(np.mean(abs(p[both]-target[both]))) if both.any() else None,median_absolute_error_s=float(np.median(abs(p[both]-target[both]))) if both.any() else None,both_within_3s=int(within.sum()),mae_both_within_3s=float(np.mean(abs(p[within]-target[within]))) if within.any() else None,clipped_3s_mae_s=float(np.mean(abs(np.minimum(p[j],3)-np.minimum(target[j],3)))),**classification(target[j]<=3,p[j]<=3)))
 # CV ego at annotation query offsets: schedule used only as evaluation grid, not a learnt feature.
 ego=d.ego[d.i,None,:]+d.T[:,:,None]*d.ev[d.i,None,:]
 dis=norm(d.tp-ego); truth=norm(d.t['reference']-ego)
 corridor=segment_distance(d.tp,d.ego[d.i,None,:],d.ev[d.i,None,:],3.)
 refcor=segment_distance(d.t['reference'],d.ego[d.i,None,:],d.ev[d.i,None,:],3.)
 nominal=np.any(dis<=2,axis=1); spatial=np.any(corridor<=2,axis=1); target=np.any(truth<=2,axis=1)
 refspatial=np.any(refcor<=2,axis=1)
 for method in ['empirical_circle','propagated_ellipse']:
  radius=bands[d.co,method]; potential=np.any(dis-radius<=2,axis=1); certain=np.any(dis+radius<=2,axis=1)
  assert np.all(~nominal|potential) and np.all(~certain|nominal)
  for part,m in parts(d,True):
   j=m&d.tk
   for name,pred,tar in [('nominal_time_matched',nominal,target),('potential_time_matched',potential,target),('contained_time_matched',certain,target),('nominal_spatial_corridor',spatial,refspatial)]:
    conflicts.append(dict(partition=part,method=method,decision=name,unlabeled=int((m&~d.tk).sum()),**classification(tar[j],pred[j])))
  raw_outputs[d.co,method]=dict(radius=radius,potential=potential,contained=certain)
  d.ti.assign(min_nominal_distance_m=dis.min(1),min_spatial_distance_m=corridor.min(1),nominal_conflict=nominal,spatial_overlap=spatial,potential_conflict=potential,contained_conflict=certain,reference_time_matched=np.where(d.tk,target.astype(float),np.nan),reference_spatial=np.where(d.tk,refspatial.astype(float),np.nan)).to_csv(O/f'8E_{d.co}_{method}_rows.csv',index=False)
 d.vi.assign(position_error_m=norm(d.pe),velocity_error_mps=norm(d.ve),position_fixed90=current[d.co,'position','fixed'],position_conditioned90=current[d.co,'position','conditioned'],velocity_fixed90=current[d.co,'velocity','fixed'],velocity_conditioned90=current[d.co,'velocity','conditioned'],disk_ttc_s=t,radial_ttc_s=rad,reference_disk_ttc_s=gt,reference_radial_ttc_s=gt_rad,reference_known=known,radial_closing_mps=-np.sum(r*u,axis=-1)/np.maximum(norm(r),1e-9),disk_status=np.where(t==0,'current_overlap',np.where(np.isfinite(t),'future_entry',np.where(np.isnan(t),'unknown',np.where(np.sum(r*u,axis=-1)>=0,'nonclosing','closing_miss'))))).to_csv(O/f'8BD_{d.co}_rows.csv',index=False)
 np.savez_compressed(O/f'8CDE_{d.co}_arrays.npz',query_times=d.T,prediction=d.tp,reference=d.t['reference'],ego_projection=ego,local_errors=d.te,simultaneous_circle90=bands[d.co,'empirical_circle'],simultaneous_ellipse_outer90=bands[d.co,'propagated_ellipse'],disk_distance=dis,reference_distance=truth,spatial_corridor_distance=corridor)
tab('8D_proxy_metrics.csv',ttcs); tab('8E_proxy_metrics.csv',conflicts)
dump('8DE_geometry_contract.json',dict(combined_disk_radius_m=2,horizon_s=3,ego_projection='constant causal backward ego velocity; actual future poses not read',actor_geometry='observed surface anchor treated as proxy disk center; reference annotation center for scoring',TTC='continuous constant relative velocity disk entry; radial clearance approximation separate; infinity no entry under model, NaN unknown',corridor='distance to swept ego center segment vs time-matched distance at six archived annotation offsets; no continuous guarantee',uncertainty='90 percent empirical simultaneous calibrated envelope; ellipse outer circle conservative geometry; potential not probability; contained not physical certainty',unknown='unavailable metric or motion outside archive remains unknown, no fabricated center; missing reference affects scoring only',tests_passed=10))
log('8D/E COMPLETE')
# Report plots, entirely sourced from saved numerical evidence.
b=pd.DataFrame(metrics); cc=pd.DataFrame(trajrows); ttcdf=pd.DataFrame(ttcs); con=pd.DataFrame(conflicts)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':140})
def save(n): plt.tight_layout(); plt.savefig(O/n,dpi=180,bbox_inches='tight'); plt.close()
for k in ['position','velocity']:
 z=b[(b.stage=='8B_'+k)&(b.partition=='development')&(b.group=='all')]
 fig,ax=plt.subplots(1,2,figsize=(10,4))
 for name,g in z.groupby('method'):
  ax[0].plot(g.nominal,g.coverage,'o-',label=name); ax[1].plot(g.nominal,g.mean_radius,'o-',label=name)
 ax[0].plot([.5,1],[.5,1],'k--',label='ideal'); ax[0].set(xlabel='Nominal coverage',ylabel='Observed coverage',title='Development reliability'); ax[1].set(xlabel='Nominal coverage',ylabel='Radius (m)' if k=='position' else 'Radius (m/s)',title='Interval size'); ax[0].legend(); ax[1].legend(); save('8B_'+k+'_reliability.png')
z=cc[(cc.partition=='development')&(cc.group=='all')&(cc.nominal==.9)&(cc.horizon_step>0)]
fig,ax=plt.subplots(1,2,figsize=(11,4))
for (m,t),g in z.groupby(['method','band']):
 ax[0].plot(g.nominal_s,g.coverage,'o-',label=m+' '+t); ax[1].plot(g.nominal_s,g.mean_area_m2,'o-',label=m+' '+t)
ax[0].axhline(.9,color='k',ls='--'); ax[0].set(xlabel='Nominal horizon (s)',ylabel='Coverage'); ax[1].set(xlabel='Nominal horizon (s)',ylabel='Mean region area (m²)'); ax[0].legend(fontsize=7); save('8C_horizon_coverage_area.png')
z=ttcdf[ttcdf.partition=='development'].set_index('method')
z[['tp','fp','fn']].plot.bar(figsize=(9,4),rot=0); plt.ylabel('Proxy events (rows)'); save('8D_TTC_conflict_counts.png')
z=con[(con.partition=='development')&(con.method=='empirical_circle')].set_index('decision')
z[['tp','fp','fn']].plot.bar(figsize=(10,5),rot=15); plt.ylabel('Proxy events (windows)'); save('8E_corridor_event_counts.png')
plt.figure(figsize=(7,4)); plt.plot(age,p0+age*v0,'o-'); plt.xlabel('Hypothetical time without observation (s)'); plt.ylabel('Illustrative radius (m)'); plt.title('Growth illustration — not calibrated for occlusion'); save('8B_age_growth.png')
dump('input_hashes.json',inputs)
dump('summary.json',dict(status='8A-8E exploratory executed; no acceptance selection or confirmation',cohorts=audit['cohorts'],metadata_candidate_logs=audit['metadata_candidate_logs'],metadata_candidate_scenes=audit['metadata_candidate_scenes'],unallocated_diagnostic_logs=audit['unallocated_diagnostic_logs'],unallocated_diagnostic_scenes=audit['unallocated_diagnostic_scenes'],current90=b[(b.nominal==.9)&(b.group=='all')].to_dict('records'),future90=cc[(cc.nominal==.9)&(cc.group=='all')&(cc.horizon_step.isin([0,2,4,6]))].to_dict('records'),ttc=ttcs,conflicts=conflicts,actor_status=age_rows))
log('ALL DONE: '+str(O))
