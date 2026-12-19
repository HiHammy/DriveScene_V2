import sys,json
from pathlib import Path
sys.path.insert(0,'/home/michael/DriveScene-phase10/src/v2')
import phase10_closure_forecast as f
import numpy as np,joblib
d=f.data('development',f.load(f.S));t=d['t'];seq=t['sequence'];mask=t['mask'].astype(bool);n=mask.sum(1);local=d['kf'];sp=np.linalg.norm(local,axis=1);latest=seq[np.arange(len(n)),n-1];span=-seq[:,0,2];disp=seq[:,0,:2];fd=-disp/np.maximum(span[:,None],.05)
x=np.column_stack([n,np.maximum(span,0),np.log1p(np.maximum(latest[:,3],0)),np.log1p(np.maximum(latest[:,4],0)),np.log1p(sp),np.log1p(np.linalg.norm(fd,axis=1)),np.log1p(np.linalg.norm(fd-local,axis=1)),np.log1p(np.maximum(np.abs(seq[:,:,3])*mask,0).sum(1)/n)])
m=joblib.load(f.C/'gate_194_scenes.joblib');k=d['known'];orig=m.predict(x);new=m.predict(d['old']);prior=next(r for r in f.load(f.C/'result.json')['metrics'] if r['partition']=='development' and r['method']=='gated_kf_194')['displacement_FDE_m']
old=float(f.errs(d,f.traj(d,d['kf']*np.clip(orig,0,1)[:,None]))[0][k,-1].mean())
alt=float(f.errs(d,f.traj(d,d['kf']*np.clip(new,0,1)[:,None]))[0][k,-1].mean())
rec=dict(status='VERIFIED_ORIGINAL_EXPRESSION',prior_metric=prior,recomputed_original=old,recomputed_float64=alt,old_feature_diff_max=float(np.max(np.abs(x-d['old']))),original_replay_metric_diff=abs(old-prior),predicted_weight_changes=int(np.sum(orig!=new)),max_weight_difference=float(np.max(np.abs(orig-new))),note='Development only. No confirmation read. No fit; only restore old baseline original expression/dtype if verified.')
print(json.dumps(rec,indent=2));assert abs(old-prior)<1e-5
f.put(Path(__file__).with_name('baseline_replay_diagnosis.json'),rec)
