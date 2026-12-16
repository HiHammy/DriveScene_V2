"""Phase 8F frozen development-only ablations. No confirmation data or numerical labels read outside train/development."""
from pathlib import Path
import json,hashlib,ast,itertools,collections
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path.home()/'DriveScene-phase8'; H=R.parent; P=H/'DriveScene-phase7'; V=P/'results/v2'; AE=R/'results/v2/phase8_AE'; O=R/'results/v2/phase8_F';O.mkdir(parents=True,exist_ok=True)
C=R/'configs/v2'; protocol=json.loads((C/'phase8F_protocol.json').read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def save(n,rows):pd.DataFrame(rows).to_csv(O/n,index=False)
def norm(x):return np.linalg.norm(x,axis=-1)
def q(x,p):return float(np.quantile(x,p,method='higher'))
def log(x):print(x,flush=True)
inputs={str(C/'phase8F_protocol.json'):sha(C/'phase8F_protocol.json')}
def track(p):inputs[str(p)]=sha(p);return p
# Verify previous outputs and every exact source used here.
for n,h in js(AE/'output_hashes.json').items():assert sha(AE/n)==h,n
old=js(AE/'input_hashes.json');audit=js(track(AE/'8A_contract.json'))
fit=set(audit['fit_logs']);cal=set(audit['calibration_logs'])
class D:
 def __init__(self,name):
  self.name=name; p=V/('phase67_scaling_data_'+name)
  for n in ['trajectory.npz','trajectory_index.csv','velocity.npz']:
   f=track(p/n);assert sha(f)==old[str(f)]
  self.t=dict(np.load(p/'trajectory.npz'));v=dict(np.load(p/'velocity.npz'))
  f=track(V/'phase67_scaling_models'/('train_oof_predictions.npz' if name=='train' else 'development_predictions_194.npz'));assert sha(f)==old[str(f)]
  pred=dict(np.load(f));self.v=pred['velocity'];self.pred=pred['cv_hgb'];self.meta=pd.read_csv(p/'trajectory_index.csv')
  self.arr=dict(np.load(track(AE/f'8CDE_{name}_arrays.npz')))
  self.e=self.arr['local_errors'];self.ego=self.arr['ego_projection'];self.times=self.t['query_times'];self.Q=self.t['rotation'];self.i=self.t['velocity_index']
  self.x=self.t['X'];self.known=np.isfinite(self.e).all((1,2));self.logs=self.meta.log.values
  self.r=np.digitize(self.x[:,5],[15,30,50]);self.h=(self.x[:,6]>=4).astype(int);self.g=self.r*2+self.h
  self.local_ego=np.einsum('nji,ntj->nti',self.Q,self.ego-self.pred)
  self.poserr=np.einsum('nji,nj->ni',self.Q,self.t['reference_anchor']-self.t['anchor'])
  self.velerr=v['Y'][self.i]-np.einsum('nji,nj->ni',self.Q,self.v[self.i])
  self.state=np.c_[self.poserr,self.velerr]
  self.f=np.isin(self.logs,list(fit))&self.known;self.c=np.isin(self.logs,list(cal))&self.known
  self.use=np.isin(self.logs,list(cal)) if name=='train' else np.ones(len(self.meta),bool)
  assert np.array_equal(self.known,self.meta.reference_valid.astype(bool))
  assert np.allclose(self.pred,self.arr['prediction'])
tr=D('train');dv=D('development')
assert not(set(dv.logs)&(fit|cal))
# Covariance/second-moment estimators, fixed and range/history-conditioned shrinkage.
f=tr.f; statef=f&np.isfinite(tr.state).all(1)
M=(tr.state[statef].T@tr.state[statef])/statef.sum()+np.eye(4)*1e-6
state_groups=[]; emp_groups=[]; circle_groups=[]; counts=[]
global_emp=np.einsum('nti,ntj->tij',tr.e[f],tr.e[f])/f.sum()+np.eye(2)*1e-6
global_circle=np.maximum(np.median(norm(tr.e[f]),axis=0),.01)
for i in range(8):
 a=statef&(tr.g==i);b=f&(tr.g==i);n=int(a.sum());m=int(b.sum())
 state_groups.append((tr.state[a].T@tr.state[a]+100*M)/(n+100))
 emp_groups.append((np.einsum('nti,ntj->tij',tr.e[b],tr.e[b])+100*global_emp)/(m+100))
 med=np.median(norm(tr.e[b]),axis=0) if m else global_circle
 circle_groups.append(np.maximum((m*med+100*global_circle)/(m+100),.01))
 counts.append(dict(bin=i,fit_state_n=n,fit_trajectory_n=m))
state_groups=np.array(state_groups);emp_groups=np.array(emp_groups);circle_groups=np.array(circle_groups)
save('fit_bin_support.csv',counts)
def base(d,method):
 if method=='fixed_circle':return np.broadcast_to(np.eye(2),(len(d.meta),6,2,2)).copy()
 if method=='conditioned_circle':return np.eye(2)*circle_groups[d.g,:,None,None]**2
 if method=='conditioned_empirical_ellipse':return emp_groups[d.g]
 A=np.zeros((len(d.meta),6,2,4)); A[:,:,:,:2]=np.eye(2);A[:,:,:,2:]=d.times[:,:,None,None]*np.eye(2)
 G=M if method=='fixed_propagated_ellipse' else state_groups[d.g,None,:,:]
 return A@G@A.transpose(0,1,3,2)
def scores(d,B):return np.sqrt(np.maximum(0,np.einsum('nti,ntij,ntj->nt',d.e,np.linalg.inv(B),d.e)))
methods=protocol['candidates'];levels=protocol['features']['interval_levels']
params={'method':{},'state_second_moment':M.tolist(),'conditioned_state_second_moment':state_groups.tolist(),'conditioned_empirical_second_moment':emp_groups.tolist(),'conditioned_circle_scale':circle_groups.tolist(),'fit_counts':counts}
coverage=[];conflicts=[];perlog=[];boot=[];geomrows=[];saved={};stats={}
def groups(d):
 return [('all','all',np.ones(len(d.meta),bool))]+[('log',str(i),d.logs==i) for i in sorted(set(d.logs))]+[('range',str(i),d.r==i) for i in range(4)]+[('history',str(i),d.h==i) for i in range(2)]+[('range_history',str(i),d.g==i) for i in range(8)]+[('class',str(i),d.meta.cls.values==i) for i in sorted(d.meta.cls.unique())]
def exact_distance(z,S):
 # z=ego center minus predicted actor center, local basis, S ellipse shape matrix.
 eig,U=np.linalg.eigh(S);assert (eig>0).all()
 zz=np.abs(np.einsum('ntji,ntj->nti',U,z));axes=np.sqrt(eig)
 inside=np.sum((zz/axes)**2,axis=2)<=1
 lo=np.zeros_like(inside,dtype=float);hi=norm(axes*zz)+1e-9
 for _ in range(36):
  mid=(lo+hi)/2
  fun=np.sum(eig*zz**2/(eig+mid[:,:,None])**2,axis=2)
  lo=np.where(fun>1,mid,lo);hi=np.where(fun>1,hi,mid)
 closest=eig*zz/(eig+hi[:,:,None])
 dist=norm(zz-closest);return np.where(inside,0,dist),axes.max(2)
# Analytic exact-distance tests, including anisotropic ellipse and circle.
Z=np.array([[[0.,0.],[5.,0.],[0.,5.],[4.,0.],[3.,4.]]]);S=np.array([[[[4.,0.],[0.,1.]],[[4.,0.],[0.,1.]],[[4.,0.],[0.,1.]],[[4.,0.],[0.,1.]],[[4.,0.],[0.,4.]]]])
test=exact_distance(Z,S)[0][0];assert np.allclose(test,[0,3,4,2,3],atol=1e-7),test
save('ellipse_analytic_tests.csv',dict(case=['inside','major axis','minor axis','tangent disk','circle 3-4-5'],actual=test,expected=[0,3,4,2,3]))
def classify(target,pred,m,meta):
 t=target[m];p=pred[m]
 pos=meta.loc[m&target,['scene','id','log']].drop_duplicates()
 return dict(n=int(m.sum()),positive=int(t.sum()),positive_unique_tracks=int(len(pos)),positive_logs=int(pos.log.nunique()),predicted=int(p.sum()),tp=int((t&p).sum()),fp=int((~t&p).sum()),fn=int((t&~p).sum()),tn=int((~t&~p).sum()),false_positive_rate=float((~t&p).sum()/max(1,(~t).sum())),precision=float((t&p).sum()/p.sum()) if p.sum() else None,recall=float((t&p).sum()/t.sum()) if t.sum() else None)
for method in methods:
 bt=base(tr,method); sc=scores(tr,bt); assert np.linalg.eigvalsh(bt).min()>0
 scale=np.maximum(np.median(sc[tr.f],axis=0),.001)
 qq={str(p):q(np.max(sc[tr.c]/scale,axis=1),p) for p in levels}
 params['method'][method]=dict(fit_score_scale=scale.tolist(),joint_quantile=qq)
 for d in [tr,dv]:
  part='calibration' if d.name=='train' else 'development'; B=base(d,method);s=scores(d,B)
  for level in levels:
   v=scale*qq[str(level)];S=B*v[None,:,None,None]**2; a=np.pi*np.sqrt(np.linalg.det(S)); inside=s<=v; joint=inside.all(1)
   for kind,g,m in groups(d):
    j=m&d.use&d.known
    if j.any():coverage.append(dict(method=method,partition=part,nominal=level,group_kind=kind,group=g,n=int(j.sum()),joint_coverage=float(joint[j].mean()),mean_area_m2=float(a[j].mean()),mean_3s_area_m2=float(a[j,-1].mean()),pointwise_3s=float(inside[j,-1].mean())))
   if level!=.9:continue
   dist,outer=exact_distance(d.local_ego,S);nomdist=norm(d.local_ego)
   assert np.all(dist<=nomdist+1e-6);assert np.all(dist+1e-6>=np.maximum(0,nomdist-outer))
   m=d.use&d.known
   exact=dist.min(1)<=2; out=(nomdist-outer).min(1)<=2;nom=nomdist.min(1)<=2
   contained=(nomdist+outer).min(1)<=2
   assert np.all(~nom|exact) and np.all(~exact|out) and np.all(~contained|nom)
   # Exact uncertainty region is used for ambiguity, not an affirmative warning.
   status=np.where(contained,'envelope_contained',np.where(nom,'nominal_hit_uncertain',np.where(exact,'potential_only','clear_within_envelope')))
   for radius in [1,2,3,4]:
    target=(d.arr['reference_distance']<=radius).any(1)
    modes={'nominal':nomdist.min(1)<=radius,'outer_circle':(nomdist-outer).min(1)<=radius,'exact_region':dist.min(1)<=radius,'contained_sufficient':(nomdist+outer).min(1)<=radius}
    for mode,pred in modes.items():
     conflicts.append(dict(method=method,partition=part,radius_m=radius,decision=mode,unlabeled=int((d.use&~d.known).sum()),**classify(target,pred,m,d.meta)))
     if radius==2:
      for logid in sorted(set(d.logs[d.use])):
       j=m&(d.logs==logid)
       if j.any():perlog.append(dict(method=method,partition=part,log=logid,decision=mode,**classify(target,pred,j,d.meta)))
   if d.name=='development':
    lg=[]
    for logid in sorted(set(d.logs)):
     j=m&(d.logs==logid);lg.append((joint[j].sum(),j.sum(),a[j].sum(),j.sum()*6))
    res=[]
    for idx in itertools.product(range(len(lg)),repeat=len(lg)):
     arr=np.array([lg[i] for i in idx]);res.append(arr[:,0].sum()/arr[:,1].sum())
    boot.append(dict(method=method,logs=len(lg),cluster_resamples=len(res),p025=float(np.quantile(res,.025)),p975=float(np.quantile(res,.975)),min_log_coverage=float(min(x[0]/x[1] for x in lg))))
   save(f'{method}_{part}_rows.csv',d.meta.assign(fit_log=np.isin(d.logs,list(fit)),calibration_log=np.isin(d.logs,list(cal)),reference_supported=d.known,joint_covered=np.where(d.known,joint.astype(float),np.nan),mean_area_m2=a.mean(1),area_3s_m2=a[:,-1],nominal_nu=nom,potential_exact=exact,potential_outer=out,envelope_contained=contained,decision_status=status,min_distance_to_region_m=dist.min(1),min_nominal_distance_m=nomdist.min(1),ref_proxy=np.where(d.known,(d.arr['reference_distance']<=2).any(1).astype(float),np.nan)))
   saved[d.name,method]=(S,dist,outer)
   if d.name=='development':
    np.savez_compressed(O/f'{method}_dev_geometry.npz',ellipse_shape=S,distance_to_region=dist,outer_radius=outer,query_times=d.times,local_ego=d.local_ego)
 log('COMPLETE '+method)
cov=pd.DataFrame(coverage); conf=pd.DataFrame(conflicts);save('coverage_ablation.csv',cov);save('conflict_geometry_ablation.csv',conf);save('conflict_grouped_by_log.csv',perlog);save('log_cluster_coverage.csv',boot)
dump(O/'fitted_uncertainty_parameters.json',params)
# Select uncertainty comparator ONLY, on predefined development coverage/width rules.
x=cov[(cov.partition=='development')&(cov.nominal==.9)]
allx=x[x.group_kind=='all'].set_index('method');baseline=float(allx.loc['fixed_propagated_ellipse','mean_area_m2'])
selection=[]
for method in methods:
 row=allx.loc[method];sub=x[(x.method==method)&(x.group_kind!='all')&(x.n>=100)]
 ratio=float(row.mean_area_m2/baseline)
 gates=dict(aggregate_coverage=bool(row.joint_coverage>=.88),subgroup_coverage=bool(len(sub)>0 and sub.joint_coverage.min()>=.8),area_reduction=bool(ratio<=.90))
 selection.append(dict(method=method,coverage=float(row.joint_coverage),mean_area_m2=float(row.mean_area_m2),area_ratio=ratio,min_supported_subgroup_coverage=float(sub.joint_coverage.min()),supported_subgroups=len(sub),**gates,qualified=all(gates.values())))
qualified=[z for z in selection if z['qualified']];selected=min(qualified,key=lambda z:z['mean_area_m2'])['method'] if qualified else 'fixed_propagated_ellipse'
save('selection_gates.csv',selection)
# Additional 8B current-state descriptive comparison; no refitting or re-selection.
b=pd.read_csv(track(AE/'8B_coverage.csv'));b=b[(b.partition=='development')&(b.nominal==.9)];save('current_state_90_ablation.csv',b)
# 8G cohort eligibility audit, metadata only. Official val, mini and historical protected logs cannot be repurposed silently.
scene_path=track(H/'datasets/nuscenes_trainval/v1.0-trainval/scene.json');scenes=js(scene_path);by={i['name']:i['log_token'] for i in scenes};by.update({i['token']:i['log_token'] for i in scenes})
alllogs=set(by.values()); splitpath=track(P/'configs/v2/phase4p_frozen_split.json');sp=js(splitpath)
splits=ast.parse(track(H/'DriveScene/.venv-phase2/lib/python3.10/site-packages/nuscenes/utils/splits.py').read_text())
lists={}
for node in splits.body:
 if isinstance(node,ast.Assign):
  for target in node.targets:
   if isinstance(target,ast.Name) and target.id in ['train_detect','train_track','val']:
    lists[target.id]=set(ast.literal_eval(node.value))
assert len(lists['val'])==150
def logs(names):return {by[n] for n in names if n in by}
official_val=logs(lists['val']); official_train=logs(lists['train_detect']|lists['train_track'])
p3=js(track(H/'DriveScene-phase3/docs/V2/artifacts/phase3/frozen_independent_validation_scenes.json'));p3logs=logs(i['name'] for i in p3)
mini=js(track(H/'datasets/nuscenes/v1.0-mini/scene.json'));minilogs=logs(i['name'] for i in mini)
p2splits=list((H/'DriveScene/results/v2/phase2_splits').glob('*.json'))
def strings(o):
 if isinstance(o,str):yield o
 elif isinstance(o,list):
  for i in o:yield from strings(i)
 elif isinstance(o,dict):
  for k,v in o.items():yield from strings(k);yield from strings(v)
p2logs=set()
for path in p2splits:p2logs|=logs(strings(js(track(path))))
protected=logs(i['name'] for i in sp['excluded'])
oldhold=logs(sp['historical_holdout']);historicalcache=logs(sp['historical_cache_scenes'])
potential=pd.read_csv(track(AE/'metadata_unallocated_diagnostic.csv'));potential_logs=set(potential.log)
# prior allocation claims recursively include true log tokens and names; except inventories.
allocated=set(); formerly_tests=set(); exposure_sources={}
for path in sorted((P/'configs/v2').glob('*.json')):
 obj=js(track(path));obj={k:v for k,v in obj.items() if k not in ('excluded','unused','remaining','candidate_pool')} if isinstance(obj,dict) else obj
 st=set(strings(obj));ls=logs(st)|(st&alllogs)
 if ls:exposure_sources[path.name]=sorted(ls);allocated|=ls
 if isinstance(obj,dict):
  for k,v in obj.items():
   if any(x in k.lower() for x in ['test','holdout','confirmation']):
    sv=set(strings(v));formerly_tests|=logs(sv)|(sv&alllogs)
# Cached scene paths only, no labels/results read; metadata of directory names.
cachelogs=set(); cache_n=0
for root in sorted(H.glob('DriveScene-phase*')):
 rv=root/'results/v2'
 if not rv.exists():continue
 for path in rv.glob('*/scene-*'):
  if path.is_dir() and path.name in by:cachelogs.add(by[path.name]);cache_n+=1
rows=[]
for l in sorted(alllogs):
 ns=[s for s in scenes if s['log_token']==l];flags=dict(prior_allocation=l in allocated,prior_test_or_holdout=l in formerly_tests or l in oldhold,official_val=l in official_val,mini=l in minilogs,phase2_split=l in p2logs,phase3_independent=l in p3logs,phase4p_protected=l in protected,historical_cache=l in historicalcache,cached_scene_directory=l in cachelogs,official_train=l in official_train)
 eligible=flags['official_train'] and not any(v for k,v in flags.items() if k!='official_train')
 rows.append(dict(log=l,n_scenes=len(ns),unallocated_candidate=l in potential_logs,**flags,eligible=eligible))
save('8G_recording_log_exposure_audit.csv',rows);df=pd.DataFrame(rows);fresh=df[df.eligible];assert not(set(fresh.log)&(fit|cal|set(dv.logs)))
cand=df[df.unallocated_candidate];reason={k:int(cand[k].sum()) for k in ['official_val','mini','phase2_split','phase3_independent','phase4p_protected','historical_cache','cached_scene_directory','prior_test_or_holdout']}
dump(O/'8G_cohort_audit.json',dict(scope='metadata only; no fresh confirmation labels accessed',all_scene_logs=len(alllogs),all_scene_count=len(scenes),candidate_logs=len(cand),candidate_scenes=int(cand.n_scenes.sum()),candidate_exclusion_reason_counts=reason,eligible_logs=len(fresh),eligible_scenes=int(fresh.n_scenes.sum()),cached_scene_directories_seen=cache_n,protected_policy='original officially protected validation, mini, former tests and historical allocations are excluded',prior_config_exposure=exposure_sources,disposition='Blocked: no eligible cohort under frozen protocol; acquire additional recording logs or explicitly approve revised weaker protocol; no fallback to consumed test.' if fresh.empty else 'Fresh candidate metadata exists; freeze scene manifest before labels.',eligible_log_ids=fresh.log.tolist()))
# Freeze G comparator identity, parameters, hashes and gates; no confirmation execution.
frozen=dict(status='8F complete; 8G not executed',uncertainty_candidate=selected,qualified_on_dev=bool(qualified),conflict_decision='No affirmative conflict model promoted. Report nominal, exact-region possible, outer-circle ablation, sufficient containment and unknown separately.',scientific_limit='Repeated windows and OOF dependence; development selection is not independent confirmation. Proxy label is not physical collision.',protocol_sha=sha(C/'phase8F_protocol.json'),parameter_sha=sha(O/'fitted_uncertainty_parameters.json'),source_code_sha=sha(Path(__file__)),baseline='fixed_propagated_ellipse',geometry=protocol['geometry'],confirmation_gates=protocol['confirmation']['preregistered_gates'],cohort_audit_sha=sha(O/'8G_cohort_audit.json'),eligible_logs=int(len(fresh)),eligible_scenes=int(fresh.n_scenes.sum()),confirmation_accessed=False)
dump(C/'phase8G_frozen_protocol.json',frozen)
log('SELECTION '+str(selection));log('AUDIT '+str(reason)+' eligible '+str(len(fresh)))
# Plots of main ablations including rare-positive context.
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def figsave(n):plt.tight_layout();plt.savefig(O/n,dpi=180,bbox_inches='tight');plt.close()
short={'fixed_circle':'Fixed circle','fixed_propagated_ellipse':'Fixed prop. ellipse','conditioned_circle':'Cond. circle','conditioned_propagated_ellipse':'Cond. prop. ellipse','conditioned_empirical_ellipse':'Cond. empirical ellipse'}
sel=pd.DataFrame(selection)
fig,ax=plt.subplots(1,2,figsize=(12,4));names=[short[x] for x in sel.method]
ax[0].barh(names,sel.coverage*100);ax[0].axvline(88,ls='--',color='black',label='Aggregate gate');ax[0].set(xlabel='All-six empirical coverage (%)',xlim=(70,100));ax[0].legend()
ax[1].barh(names,sel.mean_area_m2);ax[1].axvline(.9*baseline,color='black',ls='--',label='Area gate');ax[1].set(xlabel='Mean region area (m²)');ax[1].legend();figsave('8F_coverage_area_selection.png')
z=conf[(conf.partition=='development')&(conf.radius_m==2)&conf.decision.isin(['nominal','outer_circle','exact_region'])]
p=z.pivot(index='method',columns='decision',values='fp').reindex(methods);p.index=[short[i] for i in p.index];p.plot.barh(figsize=(10,5));plt.xlabel('False positive proxy flags (1,397 reference negatives)');plt.title('Development geometry ablation; only one reference positive');figsave('8F_exact_vs_outer_false_flags.png')
z=conf[(conf.partition=='development')&(conf.decision=='exact_region')]
fig,ax=plt.subplots(figsize=(8,4))
for m,g in z.groupby('method'):ax.plot(g.radius_m,g.fp,'o-',label=short[m])
ax.set(xlabel='Assumed combined radius (m)',ylabel='False positive proxy flags',title='Geometry sensitivity — same frozen development data');ax.legend(fontsize=8);figsave('8F_footprint_sensitivity.png')
z=x[x.group_kind=='log'].pivot(index='group',columns='method',values='joint_coverage').reindex(columns=methods)
fig,ax=plt.subplots(figsize=(10,4));im=ax.imshow(z.values*100,vmin=65,vmax=100,cmap='viridis');ax.set_xticks(range(len(methods)),[short[i] for i in methods],rotation=20,ha='right');ax.set_yticks(range(len(z)),[i[:8] for i in z.index]);ax.set_ylabel('Development recording log');fig.colorbar(im,ax=ax,label='All-six coverage (%)')
for i in range(len(z)):
 for j in range(len(methods)):ax.text(j,i,f'{100*z.values[i,j]:.1f}',ha='center',va='center',color='white' if z.values[i,j]<.83 else 'black')
figsave('8F_log_group_coverage.png')
log('8F COMPLETE; selected '+selected)
dump(O/'input_hashes.json',inputs)
dump(O/'summary.json',dict(selection=selection,selected=selected,qualified=bool(qualified),dev_geometry=json.loads(conf[(conf.partition=='development')&(conf.radius_m==2)].to_json(orient='records')),cohort_audit=js(O/'8G_cohort_audit.json'),frozen=frozen))
