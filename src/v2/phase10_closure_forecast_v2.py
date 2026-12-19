"""Frozen closure forecasting: causal velocity experts, train-only fit, dev-only selection.
Historical confirmation is explicitly previously consumed; no promotion or Tesla truth."""
import os
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
import csv,json,hashlib,time,fcntl,shutil
from pathlib import Path
from collections import Counter
from itertools import combinations
import numpy as np
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor,HistGradientBoostingClassifier
from sklearn.metrics import log_loss
H=Path('/home/michael'); R=H/'DriveScene-phase10'; P=H/'DriveScene-phase7/results/v2'
S=H/'DriveScene-phase7/configs/v2/phase67_scaling_split.json'
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
OUT=B/'Phase10_Closure_Forecast_v2'
C=B/'Phase10_Campaign_20261218_1045/C_nuscenes_repair_v2'
GROUPS=('stationary','slow','moving')
CONTROL=('hold','kf','cv_ls','robust_median','old_gated_kf','prior_cv_hgb','prior_lstm')
NEW=('robust_gate','regime_mixture')
FEATURES=('n','history_span_s','last_sigma','last_range','mean_sigma','median_sigma','kf_speed','robust_speed','ls_speed','first_last_speed','kf_robust_disagreement','robust_ls_disagreement','kf_robust_cos','slope_spread','robust_position_fit_rmse','last_step_speed','last_robust_disagreement','kf_history_disagreement','median_step_dt')
HYP=dict(max_iter=80,max_leaf_nodes=12,min_samples_leaf=30,l2_regularization=5,random_state=42,early_stopping=False)
START=time.monotonic()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for x in iter(lambda:f.read(1<<20),b''):h.update(x)
    return h.hexdigest()
def read(p):
    with Path(p).open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def load(p):return json.loads(Path(p).read_text())
def write(p,rows):
    assert rows
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def put(p,data):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n');tmp.replace(p)
def ensure():
    assert shutil.disk_usage(OUT).free>=85*2**30
    assert not (OUT/'STOP').exists() and time.monotonic()-START<3600
def norm(x):return np.linalg.norm(x,axis=-1)
def lg(x):return np.log1p(np.maximum(x,0))
def to_local(Q,p):return np.einsum('nji,ntj->nti',Q,p)
def to_world(Q,p):return np.einsum('nij,ntj->nti',Q,p)
def velproj(t,y):return np.sum(t[:,:,None]*y,axis=1)/np.sum(t*t,axis=1)[:,None]
def project_segment(v,a,b):
    diff=b-a
    t=np.clip(np.sum((v-a)*diff,axis=1)/np.maximum(np.sum(diff*diff,axis=1),1e-12),0,1)
    return t,a+t[:,None]*diff
def project_triangle(v,r,k):
    # Nearest convex point of {0, robust slope, KF}; analytic interior or closest edge.
    z=np.zeros_like(r);a,p1=project_segment(v,z,r);b,p2=project_segment(v,z,k);c,p3=project_segment(v,r,k)
    det=r[:,0]*k[:,1]-r[:,1]*k[:,0];ok=np.abs(det)>1e-9
    dr=np.where(ok,det,1.)
    uu=(v[:,0]*k[:,1]-v[:,1]*k[:,0])/dr;vv=(r[:,0]*v[:,1]-r[:,1]*v[:,0])/dr
    inside=ok&(uu>=0)&(vv>=0)&(uu+vv<=1)
    costs=np.column_stack([norm(v-p1)**2,norm(v-p2)**2,norm(v-p3)**2,np.where(inside,0.,np.inf)])
    weights=np.stack([np.column_stack([a,np.zeros_like(a)]),np.column_stack([np.zeros_like(b),b]),np.column_stack([1-c,c]),np.column_stack([uu,vv])],1)
    w=weights[np.arange(len(v)),np.argmin(costs,axis=1)]
    assert np.all(w>=-1e-7) and np.all(w.sum(1)<=1+1e-7)
    return np.clip(w,0,1)
def simplex(w):
    w=np.clip(w,0.,1.)
    return w/np.maximum(w.sum(1),1.)[:,None]
def features(t,v):
    seq=t['sequence'].astype(float);mask=t['mask'].astype(bool);n=mask.sum(1)
    assert np.all(n>=2) and np.all(mask==(np.arange(5)[None,:]<n[:,None])) # contiguous valid history
    m=seq[np.arange(len(seq)),n-1];p=seq[:,:,:2];ts=seq[:,:,2]
    assert np.max(np.abs(m[:,:3]))<1e-5 # last observed local origin, time 0
    valid=np.stack([mask[:,i]&mask[:,j] for i,j in combinations(range(5),2)],1)
    dt=np.stack([ts[:,j]-ts[:,i] for i,j in combinations(range(5),2)],1)
    assert np.all(dt[valid]>0)
    dp=np.stack([p[:,j]-p[:,i] for i,j in combinations(range(5),2)],1)
    slopes=np.where(valid[:,:,None],dp/np.maximum(dt[:,:,None],1e-9),np.nan)
    robust=np.nanmedian(slopes,axis=1);spread=np.nanmedian(norm(slopes-robust[:,None,:]),axis=1)
    ls=np.sum(ts[:,:,None]*p*mask[:,:,None],axis=1)/np.sum(ts*ts*mask,axis=1)[:,None]
    assert np.isfinite(ls).all() and np.isfinite(robust).all()
    firstlast=-p[:,0]/np.maximum(-ts[:,0,None],.05)
    jj=np.arange(len(seq));ii=n-2
    last=vstep=(p[jj,n-1]-p[jj,ii])/(ts[jj,n-1]-ts[jj,ii])[:,None]
    resid=np.sqrt(np.sum(norm(p-ts[:,:,None]*robust[:,None,:])**2*mask,axis=1)/n)
    medsig=np.nanmedian(np.where(mask,seq[:,:,3],np.nan),axis=1)
    meansig=np.sum(np.abs(seq[:,:,3])*mask,axis=1)/n
    cos=np.sum(v*robust,1)/np.maximum(norm(v)*norm(robust),1e-9)
    stepdt=np.diff(ts,axis=1);vm=mask[:,1:]&mask[:,:-1]
    meddt=np.nanmedian(np.where(vm,stepdt,np.nan),axis=1)
    x=np.column_stack([n,-ts[:,0],lg(m[:,3]),lg(m[:,4]),lg(meansig),lg(medsig),lg(norm(v)),lg(norm(robust)),lg(norm(ls)),lg(norm(firstlast)),lg(norm(v-robust)),lg(norm(robust-ls)),cos,lg(spread),lg(resid),lg(norm(last)),lg(norm(last-robust)),lg(norm(v-firstlast)),meddt])
    # Exact prior C-campaign baseline feature expression: preserve original float32 sequence/log1p arithmetic.
    oldseq=t['sequence'];latest=oldseq[np.arange(len(n)),n-1];span=-oldseq[:,0,2];disp=oldseq[:,0,:2];fd=-disp/np.maximum(span[:,None],.05)
    old=np.column_stack([n,np.maximum(span,0),np.log1p(np.maximum(latest[:,3],0)),np.log1p(np.maximum(latest[:,4],0)),np.log1p(np.linalg.norm(v,axis=1)),np.log1p(np.linalg.norm(fd,axis=1)),np.log1p(np.linalg.norm(fd-v,axis=1)),np.log1p(np.maximum(np.abs(oldseq[:,:,3])*mask,0).sum(1)/n)])
    assert x.shape==(len(seq),len(FEATURES)) and np.isfinite(x).all() and np.isfinite(old).all()
    return x,robust,ls,old
def data(co,split):
    p=P/f'phase67_scaling_data_{co}';r=load(p/'summary.json')
    for n,h in r['sha256'].items():assert sha(p/n)==h,(co,n)
    t=dict(np.load(p/'trajectory.npz',allow_pickle=False));v=dict(np.load(p/'velocity.npz',allow_pickle=False))
    idx=read(p/'trajectory_index.csv');vis=read(p/'velocity_index.csv')
    key=lambda x:(x['scene'],x['frame'],x['id'])
    assert len(idx)==len(t['sequence'])==r['trajectory_counts']['complete_query_window']
    assert len({key(x) for x in idx})==len(idx)
    assert all(key(a)==key(vis[int(j)]) for a,j in zip(idx,t['velocity_index']))
    sc=np.array([x['scene'] for x in idx]);logs=np.array([x['log'] for x in idx]);grp=np.array([x['motion_group'] for x in idx])
    assert set(sc)<={x['name'] for x in split[co]}
    assert all(dict((x['name'],x['log_token']) for x in split[co])[a]==b for a,b in zip(sc,logs))
    known=np.isfinite(t['target_local_displacement']).all((1,2));assert np.array_equal(known,np.array([x['reference_valid']=='1' for x in idx]));assert known.sum()==r['trajectory_counts']['supported']
    assert set(grp[known])==set(GROUPS) and np.all(grp[~known]=='unlabeled')
    Q=t['rotation'];assert np.max(np.abs(Q@np.swapaxes(Q,1,2)-np.eye(2)))<1e-5
    vk=v['kf'][t['velocity_index']];vlocal=np.einsum('nji,nj->ni',Q,vk)
    assert np.isfinite(vlocal).all()
    rot_diff=float(np.max(np.abs(np.einsum('nij,nj->ni',Q,vlocal)-vk)));assert rot_diff<1e-4
    assert np.all(np.diff(t['query_times'],axis=1)>0) and np.min(t['query_times'])>0
    ref_local=to_local(Q[known],t['reference'][known]-t['reference_anchor'][known,None,:])
    target_diff=float(np.max(np.abs(ref_local-t['target_local_displacement'][known])));assert target_diff<1e-4
    x,rb,ls,old=features(t,vlocal)
    return dict(co=co,t=t,idx=idx,known=known,grp=grp,sc=sc,logs=logs,x=x,robust=rb,ls=ls,old=old,kf=vlocal,Q=Q,summary=r,roundtrip_mps=rot_diff,reference_rotation_max_m=target_diff)
def traj(d,v):return v[:,None,:]*d['t']['query_times'][:,:,None]
def errs(d,p):
    t=d['t'];rel=norm(p-t['target_local_displacement'])
    ab=norm(t['anchor'][:,None,:]+to_world(t['rotation'],p)-t['reference'])
    return rel,ab
def evalrows(d,models,part):
    ret=[]
    for k,p in models.items():
        assert p.shape==d['t']['reference'].shape and np.isfinite(p).all()
        rel,ab=errs(d,p)
        for h in (2,4,6):
            for g in ('all',*GROUPS):
                m=d['known']&(True if g=='all' else d['grp']==g)
                ret.append(dict(partition=part,method=k,group=g,horizon_s=h/2,n=int(m.sum()),scenes=len(set(d['sc'][m])),logs=len(set(d['logs'][m])),disp_ADE_m=float(rel[m,:h].mean()),disp_FDE_m=float(rel[m,h-1].mean()),absolute_ADE_m=float(ab[m,:h].mean()),absolute_FDE_m=float(ab[m,h-1].mean()),mean_actual_dt_s=float(d['t']['query_times'][m,h-1].mean())))
    return ret
def ctrl(d,oldgate):
    assert d['co'] in ('development','test')
    pred={'hold':traj(d,np.zeros_like(d['kf'])),'kf':traj(d,d['kf']),'cv_ls':traj(d,d['ls']),'robust_median':traj(d,d['robust']),'old_gated_kf':traj(d,d['kf']*np.clip(oldgate.predict(d['old']),0,1)[:,None])}
    if d['co']=='development':
        p=P/'phase67_scaling_models/development_predictions_194.npz';mt=P/'phase67_scaling_models/learning_curve_trajectory.csv';part='development'
    else:
        rp=P/'phase67_scaling_confirmation';r=load(rp/'summary.json')
        for n,h in r['sha256'].items():assert sha(rp/n)==h,(n,'historic pred')
        p=rp/'predictions.npz';mt=rp/'trajectory_metrics.csv';part='confirmation'
    # Frozen cache baselines: verify current row order and recomputed metrics match prior records.
    a=dict(np.load(p,allow_pickle=False));t=d['t'];k=d['known'];al={}
    assert np.max(np.abs(a['hold']-t['anchor'][:,None,:]))<1e-5
    for cname,name in [('cv_kf','kf'),('cv_hgb','prior_cv_hgb'),('lstm','prior_lstm')]:
        q=to_local(t['rotation'],a[cname]-t['anchor'][:,None,:]);assert q.shape==t['reference'].shape
        rr=next(x for x in read(mt) if x['partition']==part and int(x['size'])==194 and x['method']==cname and float(x['horizon_s'])==3 and x['group']=='all')
        rel,ab=errs(d,q);diff=max(abs(float(rr['displacement_ade_m'])-rel[k].mean()),abs(float(rr['displacement_fde_m'])-rel[k,-1].mean()),abs(float(rr['absolute_ade_m'])-ab[k].mean()),abs(float(rr['absolute_fde_m'])-ab[k,-1].mean()))
        assert diff<1e-4,(name,part,diff)
        if name=='kf':assert np.max(np.abs(pred[name]-q))<1e-4
        else:pred[name]=q
        al[name]=float(diff)
    old=next(r for r in load(C/'result.json')['metrics'] if r['partition']==('historical_confirmation' if d['co']=='test' else 'development') and r['method']=='gated_kf_194')
    rel,ab=errs(d,pred['old_gated_kf']);al['old_gated_kf']=float(abs(rel[k,-1].mean()-float(old['displacement_FDE_m'])));assert al['old_gated_kf']<1e-5
    return pred,dict(cache=str(p),cache_sha=sha(p),metrics_sha=sha(mt),max_prior_metric_diff_m=al)
def design(d):
    k=d['known'];vstar=velproj(d['t']['query_times'][k],d['t']['target_local_displacement'][k]);rb=d['robust'][k];kf=d['kf'][k];tt=d['t']['query_times'][k];x=d['x'][k];g=d['grp'][k]
    denom=norm(rb)**2;gate=np.clip(np.sum(vstar*rb,1)/np.maximum(denom,1e-9),0,1)
    fit1=HistGradientBoostingRegressor(**HYP).fit(x,gate,sample_weight=np.clip(denom*np.sum(tt**2,axis=1),.01,100))
    clf=HistGradientBoostingClassifier(**HYP).fit(x,g)
    w=project_triangle(vstar,rb,kf);mods={}
    for regime in ('slow','moving'):
        mask=g==regime
        wt=np.clip(np.maximum(norm(rb)**2,norm(kf)**2)*np.sum(tt**2,axis=1),.01,100)
        mods[regime]=[HistGradientBoostingRegressor(**HYP).fit(x[mask],w[mask,j],sample_weight=wt[mask]) for j in range(2)]
    return dict(robust_gate=fit1,regime_classifier=clf,conditional_expert_weights=mods)
def newpred(d,md):
    x=d['x'];rb=d['robust'];kf=d['kf'];w=np.clip(md['robust_gate'].predict(x),0,1)
    p=md['regime_classifier'].predict_proba(x);names=md['regime_classifier'].classes_
    assert set(names)==set(GROUPS)
    mix=np.zeros_like(rb)
    for g,models in md['conditional_expert_weights'].items():
        ww=simplex(np.column_stack([m.predict(x) for m in models]))
        uv=ww[:,0,None]*rb+ww[:,1,None]*kf
        mix+=p[:,list(names).index(g),None]*uv
    return dict(robust_gate=traj(d,w[:,None]*rb),regime_mixture=traj(d,mix)),p,list(names)
def row(rows,m,g='all',h=3):return next(r for r in rows if r['method']==m and r['group']==g and r['horizon_s']==h)
def scores(rows,methods):
    return {m:dict(macro_FDE_m=float(np.mean([row(rows,m,g)['disp_FDE_m'] for g in GROUPS])),pooled_FDE_m=row(rows,m)['disp_FDE_m']) for m in methods}
def gates(rows,c):
    a=row(rows,c);h=row(rows,'hold');b=row(rows,'prior_cv_hgb');m=row(rows,c,'moving');km=row(rows,'kf','moving');hm=row(rows,'prior_cv_hgb','moving')
    return dict(disp_ADE_5pct=a['disp_ADE_m']<=.95*min(h['disp_ADE_m'],b['disp_ADE_m']),disp_FDE_5pct=a['disp_FDE_m']<=.95*min(h['disp_FDE_m'],b['disp_FDE_m']),abs_ADE_2pct=a['absolute_ADE_m']<=1.02*b['absolute_ADE_m'],abs_FDE_2pct=a['absolute_FDE_m']<=1.02*b['absolute_FDE_m'],moving_FDE_5pct=m['disp_FDE_m']<=1.05*min(km['disp_FDE_m'],hm['disp_FDE_m']))
def detailed(d,models,part,p,classes):
    k=np.flatnonzero(d['known']);records=[];es={m:errs(d,v) for m,v in models.items()}
    for i in k:
        rec=dict(partition=part,scene=d['sc'][i],log=d['logs'][i],frame=d['idx'][i]['frame'],id=d['idx'][i]['id'],group=d['grp'][i],p_stationary=float(p[i,classes.index('stationary')]),p_slow=float(p[i,classes.index('slow')]),p_moving=float(p[i,classes.index('moving')]))
        for m,(rel,ab) in es.items():
            rec[m+'_3s_disp_FDE_m']=float(rel[i,-1]);rec[m+'_3s_disp_ADE_m']=float(rel[i].mean());rec[m+'_3s_abs_FDE_m']=float(ab[i,-1])
        records.append(rec)
    return records
def uncertainty(d,p,classes):
    k=d['known'];a=np.array(classes)[np.argmax(p,axis=1)];y=d['grp']
    return dict(log_loss=float(log_loss(y[k],p[k],labels=classes)),accuracy=float(np.mean(a[k]==y[k])),confusion={g:{h:int(np.sum(k&(y==g)&(a==h))) for h in GROUPS} for g in GROUPS})
def paired(d,pred,c,part):
    assert c in pred
    k=d['known'];logs=sorted(set(d['logs'][k]));rng=np.random.default_rng(42);draw=rng.integers(0,len(logs),(10000,len(logs)))
    e={m:errs(d,v) for m,v in pred.items()};res=[];daily=[]
    for base in CONTROL:
        for i,(metric,ca,ba) in enumerate([('disp_FDE',e[c][0][:,-1],e[base][0][:,-1]),('disp_ADE',e[c][0].mean(1),e[base][0].mean(1)),('absolute_FDE',e[c][1][:,-1],e[base][1][:,-1])]):
            dlt=ca-ba
            gsum=np.array([dlt[k&(d['logs']==g)].sum() for g in logs]);gn=np.array([np.sum(k&(d['logs']==g)) for g in logs]);boot=gsum[draw].sum(1)/gn[draw].sum(1)
            lo,hi=np.quantile(boot,[.025,.975])
            res.append(dict(partition=part,baseline=base,candidate=c,metric=metric,n=int(k.sum()),logs=len(logs),mean_delta_m=float(dlt[k].mean()),mean_baseline_m=float(ba[k].mean()),mean_candidate_m=float(ca[k].mean()),paired_improvement_pct=float(100*(1-ca[k].mean()/ba[k].mean())) if ba[k].mean()>1e-9 else '',p025_delta_m=float(lo),p975_delta_m=float(hi),draws=10000,candidate_worse_pct=float(100*np.mean(dlt[k]>1e-6))))
            for lg_,s,n in zip(logs,gsum,gn):daily.append(dict(partition=part,baseline=base,candidate=c,metric=metric,log=lg_,n=int(n),mean_delta_m=float(s/n)))
    return res,daily
def coverage(d):
    r=d['summary'];n=r['trajectory_counts']
    return dict(partition=d['co'],frozen_scenes=r['scenes'],represented_scenes=len(set(d['sc'])),supported_scenes=len(set(d['sc'][d['known']])),logs=len(set(d['logs'])),metric_rows=n['metric_rows'],history_rows=n['history_rows'],complete_query_window=n['complete_query_window'],reference_supported=n['supported'],no_anchor_reference=n['no_anchor_reference'],no_complete_query_window=n['no_complete_query_window'],incomplete_future_reference=n['incomplete_future_reference'],no_history=n['no_history'],reference_support_pct=float(100*n['supported']/n['complete_query_window']),rotation_roundtrip_mps=d['roundtrip_mps'],target_rotation_max_m=d['reference_rotation_max_m'])
def main():
    lock=(OUT/'run.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);assert not (OUT/'protocol.json').exists()
    ensure();split=load(S);names={a:{r['name'] for r in split[a]} for a in ['train','development','test']};logs={a:{r['log_token'] for r in split[a]} for a in names}
    for a,b in combinations(names,2):assert not names[a]&names[b] and not logs[a]&logs[b],(a,b,'partition overlap')
    c=load(C/'result.json');baseline_sha=next(r['model_sha'] for r in c['fits'] if r['size']==194);gatepath=C/'gate_194_scenes.joblib';assert sha(gatepath)==baseline_sha
    # Check primitive math independently of label cohorts.
    tt=np.array([[.5,1.,1.5,2.,2.5,3.]])
    v=np.array([[3.,-1.]])
    assert np.allclose(velproj(tt,tt[:,:,None]*v[:,None,:]),v)
    w=project_triangle(np.array([[.5,.5],[2.,2.],[-1.,-1.]]),np.tile([1.,0.],(3,1)),np.tile([0.,1.],(3,1)))
    assert np.allclose(w,[[.5,.5],[.5,.5],[0.,0.]])
    put(OUT/'protocol.json',dict(status='FROZEN',source_sha=sha(Path(__file__)),repair='v1 blocked at old gated KF baseline replay; exact historical float32 expression restores prior development aggregate, no change to new candidate inputs, training, selection or metrics. v1 evidence untouched.',v1_protocol_sha=sha(B/'Phase10_Closure_Forecast_v1/protocol.json'),v1_blocked_sha=sha(B/'Phase10_Closure_Forecast_v1/blocked.json'),baseline_diagnosis_sha=sha(B/'Phase10_Closure_Forecast_v1/baseline_replay_diagnosis.json'),split_sha=sha(S),partition_scene_counts={a:len(n) for a,n in names.items()},partition_log_counts={a:len(l) for a,l in logs.items()},old_gate_sha=baseline_sha,learned_features=FEATURES,hyperparameters=HYP,controls=CONTROL,new_candidates=NEW,targets='Train-only: projection of labeled future local displacement onto robust history slope, and onto convex hull of hold, robust median slope and KF velocity. Regime classifier train labels from retained motion_group; conditional slow/moving expert weights from train only. Stationary expert hold. Inference motion_group never provided.',selection='Choose lowest macro 3s displacement FDE averaged equally over three true motion groups on development; tie-break pooled FDE then name. Diagnostic selected even if development gates fail. Compare prior frozen Phase7 CV-HGB and preselected LSTM, prior Phase10 gate and simple baselines on exact support.',gates='Retained Phase7 criteria: >=5% pooled displacement ADE/FDE improvement over better of hold / CV-HGB; abs ADE/FDE within +2% CV-HGB; moving FDE within +5% better of CV-KF/CV-HGB. Report dev/historical confirmation gates but no promotion because confirmation previously consumed.',uncertainty='Paired bootstrap by recording log, 10000 draws, descriptive for small cluster count. Class probabilities reported as risk diagnostic, not calibrated uncertainty.',coordinate='nuScenes metric local history is Q.T @ (past global measurement - current surface anchor). Explicit orthonormal/rotation/target parity assertions; no Tesla camera compensation applied. Absolute error inherits surface-anchor error.',limits='Historical confirmation previously used; no new untouched holdout, no claim end-to-end accuracy or Tesla metric transfer; eligible references only; no new dataset, no neural training, no raw export.',deadline_s=3600))
    oldgate=joblib.load(gatepath);tr=data('train',split);dv=data('development',split);assert tr['known'].sum()==15238 and dv['known'].sum()==1398
    print('TRAIN',coverage(tr),'DEV',coverage(dv),flush=True)
    md=design(tr);modelpaths=[]
    for n,obj in md.items():
        p=OUT/(n+'.joblib');joblib.dump(obj,p,compress=3);modelpaths.append(p)
    base,da=ctrl(dv,oldgate);npred,dp,classes=newpred(dv,md);pred={**base,**npred}
    dev=evalrows(dv,pred,'development');sc=scores(dev,(*CONTROL,*NEW))
    sel=min(NEW,key=lambda m:(sc[m]['macro_FDE_m'],sc[m]['pooled_FDE_m'],m));dg=gates(dev,sel)
    write(OUT/'development_metrics.csv',dev);write(OUT/'development_anchor_metrics.csv',detailed(dv,pred,'development',dp,classes))
    np.savez_compressed(OUT/'development_predictions.npz',**pred,regime_probabilities=dp,classes=np.array(classes))
    selection=dict(status='FROZEN_BEFORE_HISTORICAL_CONFIRMATION_READ',selected=sel,selection_criterion='minimum new candidate dev macro FDE, pooled tie-break, no test-based tuning',scores=sc,development_gates=dg,development_probability_diagnostics=uncertainty(dv,dp,classes),training_source_hashes=tr['summary']['sha256'],dev_source_hashes=dv['summary']['sha256'],control_replay=da,model_hashes={p.name:sha(p) for p in modelpaths},dev_metrics_sha=sha(OUT/'development_metrics.csv'),dev_predictions_sha=sha(OUT/'development_predictions.npz'),protocol_sha=sha(OUT/'protocol.json'))
    put(OUT/'frozen_selection.json',selection)
    print('DEV FROZEN',json.dumps(selection,allow_nan=False),flush=True)
    ensure()
    # No historical confirmation read or fit before file above is atomically frozen.
    assert all(sha(OUT/n)==h for n,h in selection['model_hashes'].items())
    md={k:joblib.load(OUT/(k+'.joblib')) for k in md}
    te=data('test',split);assert te['known'].sum()==3370
    base,ta=ctrl(te,oldgate);npred,tp,tc=newpred(te,md);assert classes==tc
    pred2={**base,sel:npred[sel]}
    conf=evalrows(te,pred2,'historical_confirmation');hg=gates(conf,sel)
    write(OUT/'historical_confirmation_metrics.csv',conf);write(OUT/'historical_confirmation_anchor_metrics.csv',detailed(te,pred2,'historical_confirmation',tp,classes))
    np.savez_compressed(OUT/'historical_confirmation_predictions.npz',**pred2,regime_probabilities=tp,classes=np.array(classes))
    paireddev,logdev=paired(dv,pred,sel,'development');pairedtest,logtest=paired(te,pred2,sel,'historical_confirmation')
    write(OUT/'paired_log_bootstrap.csv',paireddev+pairedtest);write(OUT/'per_log_delta.csv',logdev+logtest)
    cov=[coverage(d) for d in [tr,dv,te]];write(OUT/'coverage.csv',cov)
    up=uncertainty(te,tp,classes)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    methods=[*CONTROL,sel];labels=['Hold','KF','CV LS','Robust','Old gate','Prior HGB','Prior LSTM',sel.replace('_',' ').title()]
    fig,ax=plt.subplots(2,2,figsize=(14,10),constrained_layout=True)
    for aa,g in zip(ax.flat,['all',*GROUPS]):
        z=np.arange(len(methods));dd=[row(dev,m,g)['disp_FDE_m'] for m in methods];tt=[row(conf,m,g)['disp_FDE_m'] for m in methods]
        aa.bar(z-.18,dd,.36,label='Development');aa.bar(z+.18,tt,.36,label='Historical confirmation')
        aa.set_xticks(z,labels,rotation=30,ha='right');aa.set_ylabel('3-second mean displacement FDE (m)');aa.set_title(g.capitalize());aa.legend(fontsize=8);aa.grid(axis='y',alpha=.2)
    fig.suptitle('Phase 10 closure: causal forecasting | selected on dev only | metric nuScenes references | historical confirmation, not new test')
    fig.savefig(OUT/'forecast_reference_comparison.png',dpi=180);plt.close(fig)
    files=[x.name for x in OUT.iterdir() if x.is_file() and x.name not in ('run.lock','run.log','blocked.json','result.json')]
    rec=dict(status='COMPLETE',selected=sel,development_gates=dg,historical_confirmation_gates=hg,development_scores=sc,historical_confirmation_scores=scores(conf,methods),coverage=cov,historical_probability_diagnostics=up,control_replay_historical=ta,source_hashes_historical=te['summary']['sha256'],source_sha=sha(Path(__file__)),runtime_s=float(time.monotonic()-START),hashes={n:sha(OUT/n) for n in files},limits='No new untouched test or promotion. Metric references exist on retained matched nuScenes tracks, not verified Tesla world trajectories. Historical confirmation previously consumed. Forecast absolute error inherits raw surface anchor.')
    put(OUT/'result.json',rec);print('COMPLETE',json.dumps({k:v for k,v in rec.items() if k!='hashes'},allow_nan=False),flush=True)
if __name__=='__main__':
    try:main()
    except Exception as e:put(OUT/'blocked.json',dict(status='BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e)));raise
