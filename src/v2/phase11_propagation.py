"""Descriptive cross-stage paired error decomposition; no model fit or inference."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',CUDA_VISIBLE_DEVICES='')
from pathlib import Path
import csv, json, hashlib, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT=Path(__file__).resolve().parent
P7=Path('/home/michael/DriveScene-phase7/results/v2')
P8=Path('/home/michael/DriveScene-phase8/results/v2')
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(n,q):(OUT/n).write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(n,a):
 assert a
 with (OUT/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]));w.writeheader();w.writerows(a)
def key(r):return tuple(r[k] for k in ('scene','frame','id'))
def index(rows):
 a={key(r):r for r in rows};assert len(a)==len(rows)
 return a
def arr(rows,k):return np.array([float(r[k]) if r[k] else np.nan for r in rows])
def norm(x):return np.linalg.norm(x,axis=-1)
PROV={};CHECKS=[]
def verify(p,expected=None):
 h=sha(p)
 if expected is not None:
  assert h==expected,(p,h,expected)
 PROV[str(p)]=dict(path=str(p),bytes=p.stat().st_size,sha256=h)
 return h
def close(name,a,b,atol=1e-8):
 aa=np.asarray(a);bb=np.asarray(b)
 assert aa.shape==bb.shape and np.array_equal(np.isnan(aa),np.isnan(bb)),name
 valid=np.isfinite(aa)&np.isfinite(bb)
 assert np.allclose(aa,bb,equal_nan=True,rtol=1e-10,atol=atol),(name,float(np.max(abs(aa[valid]-bb[valid]))))
 err=float(np.max(abs(aa[valid]-bb[valid]))) if valid.any() else 0.
 CHECKS.append(dict(check=name,elements=int(valid.sum()),max_abs_error=err,passed=True))
def load(root,data,actor,motion):
 d=root/data;m=root/motion;a=root/actor
 verify(d/'summary.json');verify(m/'summary.json')
 for name,h in js(d/'summary.json')['sha256'].items():verify(d/name,h)
 # Raw measurement table ties Phase5-style replay tracks to Phase6-style metric/velocity features.
 verify(m/'measurement_rows.csv',js(m/'summary.json').get('sha256',{}).get('measurement_rows.csv'))
 ti=read(d/'trajectory_index.csv');vi=read(d/'velocity_index.csv');raw=index(read(m/'measurement_rows.csv'))
 t=dict(np.load(d/'trajectory.npz',allow_pickle=False));v=dict(np.load(d/'velocity.npz',allow_pickle=False))
 index(ti);index(vi)
 ii=t['velocity_index'];assert [key(vi[i]) for i in ii]==[key(r) for r in ti]
 assert all(vi[i]['log']==r['log'] for i,r in zip(ii,ti));close(root.name+':velocity_rotation_link',v['Q'][ii],t['rotation'])
 rows=[raw[key(r)] for r in ti];assert all(a['reference_id']==b['reference_id'] for a,b in zip(rows,ti))
 close(root.name+':raw_motion_anchor',np.column_stack([arr(rows,'raw_x'),arr(rows,'raw_y')]),t['anchor'])
 known=np.isfinite(t['target_local_displacement']).all((1,2));assert np.array_equal(known,np.array([int(r['reference_valid'])==1 for r in ti]))
 assert known.sum()==js(d/'summary.json')['trajectory_counts']['supported']
 close(root.name+':raw_motion_reference_anchor',np.column_stack([arr(rows,'reference_center_x'),arr(rows,'reference_center_y')])[known],t['reference_anchor'][known])
 # One-to-one archived Phase5-style track rows: only unmasked observed TTL20 measurements.
 actors={}
 for scene in sorted({r['scene'] for r in ti}):
  p=a/scene/'actors_gap0.csv';verify(p)
  for r in read(p):
   if r['variant']=='ttl_20' and r['status']=='observed':
    k=key(r);assert k not in actors;actors[k]=r
 aa=[actors[key(r)] for r in ti];assert all(x['reference_id']==y['reference_id'] for x,y in zip(aa,ti))
 close(root.name+':actor_raw_surface_anchor',np.column_stack([arr(aa,'raw_surface_x'),arr(aa,'raw_surface_y')]),t['anchor'])
 assert np.allclose(t['query_times'],np.arange(1,7)*.5,atol=.101)==True or np.all(np.diff(t['query_times'],axis=1)>0)
 print(root, 'verified track/anchor windows',len(ti),'known',known.sum(),flush=True)
 return t,v,ti,vi,known
# predeclared fixed components; no thresholds chosen from outcomes
protocol=dict(status='DESIGNED_BEFORE_OWN_ANALYSIS',hypothesis='Upstream surface-to-reference-center anchor error can remain in world-coordinate trajectory error even if predicted displacement improves; downstream uncertainty coverage may degrade for large anchor errors.',formula='e=P-Y; a=A-R0; d=(P-A)-(Y-R0); e=a+d; mean_t ||e||^2=||a||^2+mean_t||d||^2+2 mean_t a dot d. Means of Euclidean distances are NOT additive.',cohorts='Phase7 frozen 58-scene confirmation and Phase8G frozen transfer (separate, never pooled).',models='Primary Phase7 CV-KF to CV-HGB; LSTM shown as archived frozen alternative, no re-selection; Phase8G uses the existing CV-HGB only.',bands='Anchor norm: [0,2), [2,5), [5,10), [10,infinity) m (descriptive physical-distance strata, reference-dependent, not deployable filters). Motion strata from archived labels.',uncertainty='Compare frozen conditioned ellipse against fixed propagated ellipse, plus fixed circle reference, at nominal joint 90%; same supported rows.',boot='3000 recording-log cluster bootstrap draws, weighted by supported windows; descriptive intervals, not IID frame uncertainty; fixed seed.',limits='Prior matched records only; geometric anchor includes surface-vs-center reference semantics and localization error. Oracle anchor subtraction is an identity diagnostic, never a deployable method. No physical collision probability, causal attribution, calibration tuning, or out-of-sample guarantee.')
dump('protocol.json',protocol)
t7,v7,i7,vi7,k7=load(P7,'phase67_scaling_data_test','phase67_scaling_actor_test','phase67_scaling_motion_test')
t8,v8,i8,vi8,k8=load(P8,'phase8G_transfer_data_test','phase8G_transfer_actor_test','phase8G_transfer_motion_test')
# Confirm independent scene/log identities of cohorts, without assuming prior exposure-free data.
cohort_overlap=dict(scenes=len({r['scene'] for r in i7}&{r['scene'] for r in i8}),logs=len({r['log'] for r in i7}&{r['log'] for r in i8}))
p7=P7/'phase67_scaling_confirmation'
p8=P8/'phase8_G'
verify(p7/'summary.json');verify(p8/'summary.json')
for n in ('predictions.npz','trajectory_metrics.csv'):verify(p7/n,js(p7/'summary.json')['sha256'][n])
hash8=js(p8/'output_hashes.json');verify(p8/'output_hashes.json')
def verify8(n):
 expected=hash8.get(n)
 if expected is None:expected=hash8.get(str(p8/n))
 assert isinstance(expected,str) and len(expected)==64,(n,list(hash8)[:5])
 verify(p8/n,expected)
verify8('frozen_predictions.npz')
a7=dict(np.load(p7/'predictions.npz',allow_pickle=False));a8=dict(np.load(p8/'frozen_predictions.npz',allow_pickle=False))
def cvverify(label,t,p,velocity):
 close(label,t['anchor'][:,None,:]+t['query_times'][:,:,None]*velocity[t['velocity_index'],None,:],p)
cvverify('phase7_cv_kf_frozen',t7,a7['cv_kf'],v7['kf'])
cvverify('phase7_cv_hgb_frozen',t7,a7['cv_hgb'],a7['new_velocity'])
cvverify('phase8G_cv_hgb_frozen',t8,a8['cv_hgb'],a8['velocity'])
rng=np.random.default_rng(617817)
def boot(x,mask,logs):
 ids=sorted(set(logs[mask]))
 if len(ids)<2:return dict(p025=None,p975=None,clusters=len(ids))
 a=np.array([x[mask&(logs==r)].sum() for r in ids]);n=np.array([(mask&(logs==r)).sum() for r in ids])
 ix=rng.integers(0,len(ids),(3000,len(ids)));b=a[ix].sum(1)/n[ix].sum(1)
 return dict(p025=float(np.quantile(b,.025)),p975=float(np.quantile(b,.975)),clusters=len(ids))
def strata(anchor,meta):
 motion=np.array([r['motion_group'] for r in meta])
 return [('all','all',np.ones(len(meta),bool))]+[('anchor_error_m',n,(anchor>=lo)&(anchor<hi)) for n,lo,hi in [('0-<2',0,2),('2-<5',2,5),('5-<10',5,10),('>=10',10,np.inf)]]+[('motion_group',n,motion==n) for n in ('stationary','slow','moving')]
archive7={(r['method'],r['horizon_s'],r['group']):r for r in read(p7/'trajectory_metrics.csv')}
allrows=[];agg=[];pair=[];data={}
for cohort,t,meta,known,preds in [('phase7_confirmation',t7,i7,k7,{m:a7[m] for m in ('cv_kf','cv_hgb','lstm')}),('phase8G_transfer',t8,i8,k8,{'cv_hgb':a8['cv_hgb']})]:
 logs=np.array([r['log'] for r in meta]);A=t['anchor']-t['reference_anchor'];an=norm(A)
 groups=strata(an,meta);zz={}
 for method,p in preds.items():
  e=p-t['reference'];D=(p-t['anchor'][:,None,:])-(t['reference']-t['reference_anchor'][:,None,:]);close(cohort+'_'+method+'_vector_identity',e[known],(A[:,None,:]+D)[known])
  anchor_sq=an*an;d_sq=(D*D).sum(2).mean(1);xterm=2*(D*A[:,None,:]).sum(2).mean(1);e_sq=(e*e).sum(2).mean(1)
  close(cohort+'_'+method+'_squared_identity',e_sq[known],(anchor_sq+d_sq+xterm)[known],atol=1e-7)
  z=dict(anchor_error_m=an,anchor_sq_m2=anchor_sq,displacement_sq_m2=d_sq,cross_m2=xterm,absolute_sq_m2=e_sq,absolute_ade_m=norm(e).mean(1),displacement_ade_m=norm(D).mean(1),absolute_fde_m=norm(e)[:,-1],displacement_fde_m=norm(D)[:,-1])
  z['oracle_anchor_change_ade_m']=z['displacement_ade_m']-z['absolute_ade_m']
  zz[method]=z
  for j in np.where(known)[0]:
   r=meta[j];allrows.append(dict(cohort=cohort,method=method,**{k:r[k] for k in ['scene','frame','id','log','reference_id','sample_token','range_m','history_count','motion_group']},**{k:float(v[j]) for k,v in z.items()}))
  for kind,name,mask in groups:
   j=known&mask
   if not j.any():continue
   xx=dict(cohort=cohort,method=method,group_kind=kind,group=name,n=int(j.sum()),logs=len(set(logs[j])),**{k:float(v[j].mean()) for k,v in z.items()},oracle_anchor_worsened_fraction=float((z['oracle_anchor_change_ade_m'][j]>1e-9).mean()))
   xx['anchor_sq_over_total_sq']=xx['anchor_sq_m2']/xx['absolute_sq_m2']
   agg.append(xx)
  if cohort=='phase7_confirmation':
   for h in (2,4,6):
    for group in ('all','stationary','slow','moving'):
     j=known if group=='all' else known&(np.array([r['motion_group'] for r in meta])==group)
     ar=archive7[method,str(h/2),group];assert int(ar['n'])==int(j.sum())
     for metric,x in [('absolute_ade_m',norm(e)[j,:h].mean()),('absolute_fde_m',norm(e)[j,h-1].mean()),('displacement_ade_m',norm(D)[j,:h].mean()),('displacement_fde_m',norm(D)[j,h-1].mean())]:close('archive7:'+method+':'+str(h/2)+':'+group+':'+metric,np.array(x),np.array(float(ar[metric])))
  if method=='cv_hgb':
   for kind,group,mask in groups:
    j=known&mask
    if j.any():
     for metric in ('oracle_anchor_change_ade_m','cross_m2'):
      x=z[metric];pair.append(dict(cohort=cohort,comparison='diagnostic_zero_anchor_or_cross_term',metric=metric,group_kind=kind,group=group,n=int(j.sum()),mean_delta=float(x[j].mean()),**boot(x,j,logs)))
 if cohort=='phase7_confirmation':
  for cand in ('cv_hgb','lstm'):
   for kind,group,mask in groups:
    j=known&mask
    if not j.any():continue
    for metric in ('absolute_ade_m','displacement_ade_m','absolute_sq_m2','displacement_sq_m2','cross_m2'):
     diff=zz[cand][metric]-zz['cv_kf'][metric];pair.append(dict(cohort=cohort,comparison=cand+'_minus_cv_kf',metric=metric,group_kind=kind,group=group,n=int(j.sum()),mean_delta=float(diff[j].mean()),**boot(diff,j,logs)))
 data[cohort]=(zz,an,groups,logs,known)
# Phase8G: exact identity join downstream regions to trajectory windows.
zz,an,groups,logs,known=data['phase8G_transfer']
coverage={}
for method in ('fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse'):
 name=method+'_rows.csv';verify8(name);rows=read(p8/name);assert len(rows)==len(i8)
 assert [key(r) for r in rows]==[key(r) for r in i8]
 assert all(x['reference_id']==y['reference_id'] and x['sample_token']==y['sample_token'] and x['log']==y['log'] for x,y in zip(rows,i8))
 c=arr(rows,'covered');area=arr(rows,'mean_area_m2');assert np.array_equal(np.isfinite(c),known) and np.all(np.isin(c[known],[0.,1.]));assert np.all(np.isfinite(area)&(area>0))
 ref=next(z for z in js(p8/'summary.json')['future90'] if z['method']==method)
 close('archive8:'+method+':coverage',np.array(c[known].mean()),np.array(ref['joint_coverage']),atol=1e-9)
 close('archive8:'+method+':area',np.array(area[known].mean()),np.array(ref['mean_area_m2']),atol=1e-6)
 coverage[method]=(c,area)
ur=[];uncpair=[];uraw=[]
for method,(c,area) in coverage.items():
 for j in np.where(known)[0]:
  r=i8[j];uraw.append(dict(method=method,**{k:r[k] for k in ['scene','frame','id','log','reference_id','sample_token','motion_group']},anchor_error_m=float(an[j]),absolute_ade_m=float(zz['cv_hgb']['absolute_ade_m'][j]),displacement_ade_m=float(zz['cv_hgb']['displacement_ade_m'][j]),covered=int(c[j]),area_m2=float(area[j])))
 for kind,group,mask in groups:
  j=known&mask
  if not j.any():continue
  ur.append(dict(method=method,group_kind=kind,group=group,n=int(j.sum()),mean_anchor_m=float(an[j].mean()),mean_absolute_ade_m=float(zz['cv_hgb']['absolute_ade_m'][j].mean()),joint_coverage=float(c[j].mean()),mean_area_m2=float(area[j].mean()),**boot(c,j,logs)))
for candidate in ('conditioned_propagated_ellipse',):
 for base in ('fixed_propagated_ellipse','fixed_circle'):
  for kind,group,mask in groups:
   j=known&mask
   if j.any():
    for n,k in [('joint_coverage_change',0),('mean_area_m2_change',1)]:
     diff=coverage[candidate][k]-coverage[base][k];uncpair.append(dict(comparison=candidate+'_minus_'+base,metric=n,group_kind=kind,group=group,n=int(j.sum()),mean_delta=float(diff[j].mean()),**boot(diff,j,logs)))
write('trajectory_window_errors.csv',allrows);write('trajectory_strata.csv',agg);write('paired_log_bootstrap.csv',pair)
write('phase8_uncertainty_window_join.csv',uraw);write('phase8_uncertainty_strata.csv',ur);write('phase8_uncertainty_paired_bootstrap.csv',uncpair)
write('input_provenance.csv',list(PROV.values()));write('numeric_parity.csv',CHECKS)
# Figures: mean-square contributions are signed; do not present as absolute-percentage stacked bars.
pick=[r for r in agg if r['group_kind']=='all']
fig,ax=plt.subplots(figsize=(10,5))
x=np.arange(len(pick));width=.20
for k,label,color in [('anchor_sq_m2','Anchor squared','#3178b5'),('displacement_sq_m2','Displacement squared','#e98a42'),('cross_m2','Cross term (signed)','#6d9960'),('absolute_sq_m2','Total squared','#514887')]:
 j=['anchor_sq_m2','displacement_sq_m2','cross_m2','absolute_sq_m2'].index(k)
 ax.bar(x+(j-1.5)*width,[r[k] for r in pick],width,label=label,color=color)
ax.set_xticks(x,[('Phase 7\n' if r['cohort']=='phase7_confirmation' else 'Phase 8G\n')+r['method'] for r in pick]);ax.axhline(0,color='k',lw=.7);ax.set_ylabel('Window-mean squared error (m²)');ax.set_title('Exact geometric error decomposition — separate cohorts');ax.legend(ncol=2);fig.tight_layout();fig.savefig(OUT/'trajectory_error_decomposition.png',dpi=180);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(12,5));groupset=['0-<2','2-<5','5-<10','>=10']
for m,(label,col) in {'fixed_circle':('Fixed circle','#777777'),'fixed_propagated_ellipse':('Fixed ellipse','#3178b5'),'conditioned_propagated_ellipse':('Conditioned ellipse','#e98a42')}.items():
 rr=[next(r for r in ur if r['group_kind']=='anchor_error_m' and r['group']==g and r['method']==m) for g in groupset]
 axs[0].plot(groupset,[r['joint_coverage'] for r in rr],'o-',label=label,color=col)
 axs[1].plot(groupset,[r['mean_area_m2'] for r in rr],'o-',label=label,color=col)
axs[0].axhline(.9,ls='--',color='black',lw=.8,label='Nominal 90%')
axs[0].set_ylim(0,1.04);axs[0].set_ylabel('Observed 6-step joint coverage');axs[1].set_ylabel('Mean region area (m²)')
for ax in axs:ax.set_xlabel('Reference-dependent anchor error (m)');ax.legend(fontsize=8)
fig.suptitle('Phase 8G transfer: upstream anchor-error strata and downstream uncertainty');fig.tight_layout();fig.savefig(OUT/'phase8_coverage_by_anchor_error.png',dpi=180);plt.close(fig)
summary=dict(status='PASS_NUMERICAL_REVIEW',cohort_overlap=cohort_overlap,trajectory_records=len(allrows),uncertainty_records=len(uraw),source_files=len(PROV),numeric_checks=len(CHECKS),trajectory_overall=pick,phase8_uncertainty_overall=[r for r in ur if r['group_kind']=='all'],phase8_uncertainty_anchor_strata=[r for r in ur if r['group_kind']=='anchor_error_m'],trajectory_primary_contrasts=[r for r in pair if r['comparison']=='cv_hgb_minus_cv_kf' and r['group_kind']=='all'],phase8_primary_contrasts=[r for r in uncpair if r['group_kind']=='all'],scope=protocol['limits'])
dump('summary.json',summary);print(json.dumps(summary,indent=2),flush=True)
