"""Phase8G transfer-only evaluation. Frozen parameters, no fitting, no new selection."""
from pathlib import Path
import json,hashlib,shutil,collections
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path.home()/'DriveScene-phase8';V=R/'results/v2';C=R/'configs/v2';D=V/'phase8G_transfer_data_test';M=V/'phase8G_transfer_motion_test';O=V/'phase8_G';P=V/'phase8_F';AE=V/'phase8_AE'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def save(n,x):pd.DataFrame(x).to_csv(O/n,index=False)
def norm(x):return np.linalg.norm(x,axis=-1)
def log(x):print(x,flush=True)
sel=js(C/'phase8G_transfer_selection.json');frozen=js(C/'phase8G_frozen_protocol.json');params=js(P/'fitted_uncertainty_parameters.json')
assert sha(C/'phase8G_frozen_protocol.json')==sel['frozen_G_sha'] and sha(P/'fitted_uncertainty_parameters.json')==sel['fitted_parameter_sha']
assert sha(C/'phase8G_transfer_split.json')==sel['split_sha']
assert sha(Path(sel['model_path']))==sel['model_sha']
for n,h in sel['source_sha'].items():assert sha(R/n)==h,n
for n,h in js(D/'summary.json')['sha256'].items():assert sha(D/n)==h,n
for n,h in js(M/'summary.json')['sha256'].items():assert sha(M/n)==h,n
split=js(C/'phase8G_transfer_split.json');assert len(split['test'])==113 and len({s['log_token'] for s in split['test']})==14
assert js(V/'phase8G_transfer_test_cache/test_summary.json')['keyframes']==4538
v=dict(np.load(D/'velocity.npz'));t=dict(np.load(D/'trajectory.npz'));pred=dict(np.load(O/'frozen_predictions.npz'))
vi=pd.read_csv(D/'velocity_index.csv');ti=pd.read_csv(D/'trajectory_index.csv');raw=pd.read_csv(M/'measurement_rows.csv');fr=pd.read_csv(M/'frame_timing.csv')
i=t['velocity_index'];Q=t['rotation'];T=t['query_times'];vp=pred['velocity'];tp=pred['cv_hgb']
keys=['scene','frame','id'];assert np.array_equal(vi.iloc[i][keys].values,ti[keys].values)
assert np.allclose(v['Q'][i],Q);assert np.allclose(tp,t['anchor'][:,None,:]+T[:,:,None]*vp[i,None,:])
m=vi[keys].merge(raw,on=keys,how='left',validate='one_to_one').merge(fr,on=['scene','frame'],how='left',validate='many_to_one')
a=m[['raw_x','raw_y']].values; ref=m[['reference_center_x','reference_center_y']].values
ego=m[['ego_x','ego_y']].values;ev=v['ego'];vt=np.einsum('nij,nj->ni',v['Q'],v['Y'])
assert np.allclose(a[i],t['anchor']) and np.allclose(a-ego,vi[['los_x','los_y']].values,atol=1e-5)
assert np.allclose(ev,m[['ego_vx','ego_vy']].values)
proj=ego[i,None,:]+T[:,:,None]*ev[i,None,:]
te=np.einsum('nji,ntj->nti',Q,t['reference']-tp);known=np.isfinite(te).all((1,2))
assert np.array_equal(known,ti.reference_valid.astype(bool))
assert len(set(ti.log))==14
rg=np.digitize(v['X'][:,5],[15,30,50]);hg=(v['X'][:,6]>=4).astype(int);g=rg*2+hg;tg=g[i];x=t['X']
def groups(meta,rg,hg,g,classes):
 L=meta.log.values
 return [('all','all',np.ones(len(meta),bool))]+[('log',str(k),L==k) for k in sorted(set(L))]+[('range',str(k),rg==k) for k in range(4)]+[('history',str(k),hg==k) for k in range(2)]+[('range_history',str(k),g==k) for k in range(8)]+[('class',str(k),classes==k) for k in sorted(set(classes))]
coverage=[];geom=[];perlog=[];cur=[];bs=[];metrics={}
# Frozen current state, identical range/history conditioning and 90% quantile.
bp=js(AE/'8B_parameters.json')
pe=norm(ref-a);ve=norm(vt-vp);cur_r={}
for k,err in [('position',pe),('velocity',ve)]:
 for mode in ['fixed','conditioned']:
  rad=np.ones(len(vi)) if mode=='fixed' else np.array(bp[k]['scale_range_history'])[g]
  for nominal in [.5,.8,.9,.95]:
   r=rad*bp[k]['quantiles'][mode][str(nominal)]
   if nominal==.9:cur_r[k,mode]=r
   for kind,name,mask in groups(vi,rg,hg,g,m.cls.values):
    j=mask&np.isfinite(err)
    if j.any():cur.append(dict(quantity=k,method=mode,nominal=nominal,group_kind=kind,group=name,n=int(j.sum()),coverage=float((err[j]<=r[j]).mean()),mean_radius=float(r[j].mean()),mean_error=float(err[j].mean())))
save('8G_current_coverage.csv',cur)
# Frozen geometry; select no method based on transfer outcomes.
A=np.zeros((len(ti),6,2,4));A[:,:,:,:2]=np.eye(2);A[:,:,:,2:]=T[:,:,None,None]*np.eye(2)
M4=np.array(params['state_second_moment']);CG=np.array(params['conditioned_state_second_moment'])
def base(method):
 if method=='fixed_circle':return np.broadcast_to(np.eye(2),(len(ti),6,2,2))
 if method=='conditioned_circle':return np.eye(2)*np.array(params['conditioned_circle_scale'])[tg,:,None,None]**2
 if method=='conditioned_empirical_ellipse':return np.array(params['conditioned_empirical_second_moment'])[tg]
 return A@(M4 if method=='fixed_propagated_ellipse' else CG[tg,None,:,:])@A.transpose(0,1,3,2)
def exact_distance(z,S):
 eig,U=np.linalg.eigh(S);assert (eig>0).all()
 zz=np.abs(np.einsum('ntji,ntj->nti',U,z));axes=np.sqrt(eig);inside=np.sum((zz/axes)**2,axis=2)<=1
 lo=np.zeros_like(inside,dtype=float);hi=norm(axes*zz)+1e-9
 for _ in range(36):
  mid=(lo+hi)/2;fun=np.sum(eig*zz**2/(eig+mid[:,:,None])**2,axis=2);lo=np.where(fun>1,mid,lo);hi=np.where(fun>1,hi,mid)
 return np.where(inside,0,norm(zz-eig*zz/(eig+hi[:,:,None]))),axes.max(2)
def classify(target,pred,j,meta):
 t=target[j];p=pred[j];pos=meta.loc[j&target,['scene','id','log']].drop_duplicates()
 return dict(n=int(j.sum()),positive=int(t.sum()),positive_unique_tracks=int(len(pos)),positive_logs=int(pos.log.nunique()),predicted=int(p.sum()),tp=int((t&p).sum()),fp=int((~t&p).sum()),fn=int((t&~p).sum()),tn=int((~t&~p).sum()),precision=float((t&p).sum()/p.sum()) if p.sum() else None,recall=float((t&p).sum()/t.sum()) if t.sum() else None,false_positive_rate=float((~t&p).sum()/max(1,(~t).sum())))
z=np.einsum('nji,ntj->nti',Q,proj-tp);nomdist=norm(z);refdist=norm(t['reference']-proj)
classgroups=groups(ti,rg[i],hg[i],tg,ti.cls.values);chosen=frozen['uncertainty_candidate'];methods=['fixed_circle','fixed_propagated_ellipse',chosen]
for method in methods:
 B=base(method);score=np.sqrt(np.maximum(0,np.einsum('nti,ntij,ntj->nt',te,np.linalg.inv(B),te)));par=params['method'][method]
 for nominal in [.5,.8,.9,.95]:
  q=np.array(par['fit_score_scale'])*par['joint_quantile'][str(nominal)];S=B*q[None,:,None,None]**2
  joint=(score<=q).all(1);area=np.pi*np.sqrt(np.linalg.det(S))
  for kind,name,mask in classgroups:
   j=mask&known
   if not j.any():continue
   coverage.append(dict(method=method,nominal=nominal,group_kind=kind,group=name,n=int(j.sum()),joint_coverage=float(joint[j].mean()),mean_area_m2=float(area[j].mean()),mean_3s_area_m2=float(area[j,-1].mean()),pointwise_3s=float((score[j,-1]<=q[-1]).mean())))
  if nominal!=.9:continue
  dist,outer=exact_distance(z,S);assert np.all(dist+1e-6>=np.maximum(0,nomdist-outer));assert np.all(dist<=nomdist+1e-6)
  # Nominal, exact potential, outer ablation, sufficient contained. No affirmative conflict promotion.
  for radius in [1,2,3,4]:
   target=(refdist<=radius).any(1);modes={'nominal':nomdist.min(1)<=radius,'exact_region':dist.min(1)<=radius,'outer_circle':(nomdist-outer).min(1)<=radius,'contained_sufficient':(nomdist+outer).min(1)<=radius}
   for mode,p in modes.items():
    geom.append(dict(method=method,radius_m=radius,decision=mode,unlabeled=int((~known).sum()),**classify(target,p,known,ti)))
    if radius==2:
     for logid in sorted(set(ti.log)):
      j=known&(ti.log.values==logid)
      if j.any():perlog.append(dict(method=method,decision=mode,log=logid,**classify(target,p,j,ti)))
  logs=sorted(set(ti.log));pairs=np.array([[joint[known&(ti.log.values==l)].sum(),(known&(ti.log.values==l)).sum()] for l in logs])
  rng=np.random.default_rng(812);res=pairs[rng.integers(0,len(logs),size=(5000,len(logs)))].sum(1);b=res[:,0]/res[:,1]
  bs.append(dict(method=method,logs=len(logs),resamples=len(b),p025=float(np.quantile(b,.025)),p975=float(np.quantile(b,.975)),min_log_coverage=float(np.min(pairs[:,0]/pairs[:,1]))))
  nominalhit=nomdist.min(1)<=2;potential=dist.min(1)<=2;contain=(nomdist+outer).min(1)<=2
  assert np.all(~nominalhit|potential) and np.all(~contain|nominalhit)
  status=np.where(contain,'envelope_contained',np.where(nominalhit,'nominal_hit_uncertain',np.where(potential,'potential_only','clear_within_envelope')))
  ti.assign(covered=np.where(known,joint.astype(float),np.nan),mean_area_m2=area.mean(1),min_region_distance_m=dist.min(1),min_nominal_distance_m=nomdist.min(1),nominal_hit=nominalhit,potential_region=potential,contained=contain,decision_status=status,ref_proxy=np.where(known,(refdist<=2).any(1).astype(float),np.nan)).to_csv(O/f'{method}_rows.csv',index=False)
  np.savez_compressed(O/f'{method}_geometry.npz',ellipse_shape=S,distance_to_region=dist,outer_radius=outer,query_times=T,local_ego=z,reference_distance=refdist,prediction=tp,ego_projection=proj,reference=t['reference'])
 log('SCORED '+method)
def ttc(r,u,R=2.):
 a=np.sum(u*u,axis=-1);b=np.sum(r*u,axis=-1);c=np.sum(r*r,axis=-1)-R*R;valid=np.isfinite(r).all(-1)&np.isfinite(u).all(-1);disc=b*b-a*c
 out=np.full_like(a,np.inf,dtype=float);hit=valid&(c>0)&(a>1e-10)&(b<0)&(disc>=0)
 out[hit]=c[hit]/(-b[hit]+np.sqrt(disc[hit]));out[valid&(c<=0)]=0;out[~valid]=np.nan;return out
def radial(r,u,R=2.):
 dis=norm(r);closing=-np.sum(r*u,axis=-1)/np.maximum(dis,1e-9);ok=np.isfinite(r).all(-1)&np.isfinite(u).all(-1);o=np.full(len(r),np.inf);m=ok&(dis>R)&(closing>1e-9);o[m]=(dis[m]-R)/closing[m];o[ok&(dis<=R)]=0;o[~ok]=np.nan;return o
tt=ttc(a-ego,vp-ev);gt=ttc(ref-ego,vt-ev);rt=radial(a-ego,vp-ev);rgtt=radial(ref-ego,vt-ev)
j=~np.isnan(gt)&~np.isnan(tt);ttcrows=[]
for name,estimate,target in [('disk_entry',tt,gt),('radial_clearance',rt,rgtt),('radial_vs_disk',rt,gt)]:
 both=j&np.isfinite(estimate)&np.isfinite(target)&(estimate<=3)&(target<=3)
 ttcrows.append(dict(method=name,unknown=int((~j).sum()),both_within_3s=int(both.sum()),mae_within_3s=float(np.mean(abs(estimate[both]-target[both]))) if both.any() else None,clipped_3s_mae=float(np.mean(abs(np.minimum(estimate[j],3)-np.minimum(target[j],3)))),**classify(target<=3,estimate<=3,j,vi)))
vi.assign(position_error_m=pe,velocity_error_mps=ve,position_fixed90=cur_r['position','fixed'],position_conditioned90=cur_r['position','conditioned'],velocity_fixed90=cur_r['velocity','fixed'],velocity_conditioned90=cur_r['velocity','conditioned'],disk_ttc_s=tt,reference_disk_ttc_s=gt,radial_ttc_s=rt,reference_radial_ttc_s=rgtt).to_csv(O/'8G_current_TTC_rows.csv',index=False)
save('8G_TTC_metrics.csv',ttcrows);save('8G_future_coverage.csv',coverage);save('8G_geometry_conflicts.csv',geom);save('8G_conflicts_by_log.csv',perlog);save('8G_log_cluster_coverage.csv',bs)
# Apply unchanged numerical gates, descriptive transfer checks only; strict independent confirmation remains unmet.
cv=pd.DataFrame(coverage);co=pd.DataFrame(geom);all90=cv[(cv.group_kind=='all')&(cv.nominal==.9)].set_index('method');selrow=all90.loc[chosen];refrow=all90.loc['fixed_propagated_ellipse']
sub=cv[(cv.method==chosen)&(cv.nominal==.9)&(cv.group_kind!='all')&(cv.n>=100)]
g=frozen['confirmation_gates'];ratio=float(selrow.mean_area_m2/refrow.mean_area_m2)
geo=co[(co.method==chosen)&(co.radius_m==2)&(co.decision=='exact_region')].iloc[0]
gates=dict(aggregate_coverage=bool(selrow.joint_coverage>=g['aggregate_joint_coverage_min']),subgroup_coverage=bool(len(sub)>0 and sub.joint_coverage.min()>=g['group_coverage_min']),area_ratio=bool(ratio<=g['mean_area_ratio_max']),log_count=bool(len(set(ti.log))>=g['minimum_logs']),conflict_unique_track_support=bool(geo.positive_unique_tracks>=g['conflict_positive_unique_track_min']),conflict_log_support=bool(geo.positive_logs>=g['conflict_positive_log_min']),strict_independence=False)
summary=dict(scope='Cross-phase transfer only; prior Phase3 validation exposure. No independent end-to-end confirmation or new selection. No actual collision probability.',scenes=113,logs=14,keyframes=4538,velocity_windows=len(vi),velocity_labeled=int(np.isfinite(ve).sum()),position_labeled=int(np.isfinite(pe).sum()),trajectory_windows=len(ti),trajectory_labeled=int(known.sum()),unique_reference_trajectory_tracks=int(ti[known][['scene','id']].drop_duplicates().shape[0]),unlabeled_windows=int((~known).sum()),eligibility=js(D/'summary.json')['trajectory_counts'],candidate=chosen,selected_joint_coverage=float(selrow.joint_coverage),selected_area_m2=float(selrow.mean_area_m2),fixed_joint_coverage=float(refrow.joint_coverage),fixed_area_m2=float(refrow.mean_area_m2),area_ratio=ratio,min_supported_subgroup_coverage=float(sub.joint_coverage.min()),gates=gates,all_numeric_uncertainty_gates_pass=all(gates[k] for k in ['aggregate_coverage','subgroup_coverage','area_ratio','log_count']),future90=json.loads(all90.reset_index().to_json(orient='records')),geometry2=json.loads(co[co.radius_m==2].to_json(orient='records')),ttc=ttcrows,cluster_bootstrap=bs,disposition='No independently validated deployment or conflict model promotion. Compare frozen transfer metrics; Phase9 physical proxy validation separate.')
dump(O/'summary.json',summary);log('8G TRANSFER SUMMARY '+json.dumps(summary,separators=(',',':')))
# Plots
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def figsave(n):plt.tight_layout();plt.savefig(O/n,dpi=180,bbox_inches='tight');plt.close()
short={'fixed_circle':'Fixed circle','fixed_propagated_ellipse':'Fixed ellipse',chosen:'Conditioned ellipse'}
fig,ax=plt.subplots(1,2,figsize=(10,4))
for method in methods:
 w=cv[(cv.method==method)&(cv.group_kind=='all')];ax[0].plot(w.nominal,w.joint_coverage,'o-',label=short[method]);ax[1].plot(w.nominal,w.mean_area_m2,'o-',label=short[method])
ax[0].plot([.5,1],[.5,1],'k--');ax[0].set(xlabel='Nominal simultaneous coverage',ylabel='Observed coverage');ax[1].set(xlabel='Nominal simultaneous coverage',ylabel='Mean area (m²)');ax[0].legend();ax[1].legend();figsave('8G_reliability_area.png')
w=cv[(cv.nominal==.9)&(cv.group_kind=='log')].pivot(index='group',columns='method',values='joint_coverage').reindex(columns=methods)
w.index=[x[:8] for x in w.index];w.rename(columns=short).plot.bar(figsize=(13,5));plt.axhline(.8,color='k',ls='--');plt.ylabel('Joint coverage');plt.title('14 recording logs — transfer evaluation');figsave('8G_log_coverage.png')
w=co[(co.radius_m==2)&co.decision.isin(['nominal','exact_region','outer_circle'])].pivot(index='method',columns='decision',values='fp').reindex(methods);w.index=[short[x] for x in w.index];w.plot.barh(figsize=(10,4));plt.xlabel('False positive proxy flags');figsave('8G_conflict_confusion.png')
pd.DataFrame(ttcrows).set_index('method')[['tp','fp','fn']].plot.bar(figsize=(9,4),rot=0);plt.ylabel('Proxy event counts');figsave('8G_TTC_proxy.png')
# Preserve provenance and Windows mirror, no raw duplication on Git.
inputs={}
for p in [C/'phase8G_transfer_selection.json',C/'phase8G_transfer_split.json',C/'phase8G_frozen_protocol.json',P/'fitted_uncertainty_parameters.json',AE/'8B_parameters.json',Path(sel['model_path']),R/'src/v2/phase8G_predict.py',Path(__file__),D/'summary.json',M/'summary.json',V/'phase8G_transfer_test_cache/test_summary.json',V/'phase8G_transfer_actor_test/summary.json',V/'phase8G_transfer_geometry_test/summary.json']:
 inputs[str(p)]=sha(p)
dump(O/'input_hashes.json',inputs)
outs={p.name:sha(p) for p in O.iterdir() if p.is_file() and p.name!='output_hashes.json'};dump(O/'output_hashes.json',outs)
dest=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8G');dest.mkdir(parents=True,exist_ok=True)
for p in O.iterdir():
 if p.is_file():shutil.copy2(p,dest/p.name)
for p in [C/'phase8G_transfer_selection.json',C/'phase8G_transfer_split.json',C/'phase8G_frozen_protocol.json',R/'src/v2/phase8G_predict.py',Path(__file__)]:shutil.copy2(p,dest/p.name)
for n,h in outs.items():assert sha(dest/n)==h,n
log('VERIFIED G EVIDENCE '+str(len(outs))+' files')
