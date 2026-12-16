"""Frozen CV-HGB inference for the transfer cohort, no fit or selection."""
from pathlib import Path
import numpy as np,joblib,json,hashlib
R=Path.home()/'DriveScene-phase8';V=R/'results/v2';C=R/'configs/v2';D=V/'phase8G_transfer_data_test';O=V/'phase8_G';O.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
sel=js(C/'phase8G_transfer_selection.json');model=Path(sel['model_path']);assert sha(model)==sel['model_sha']
for name,h in js(D/'summary.json')['sha256'].items():assert sha(D/name)==h,name
v=dict(np.load(D/'velocity.npz')); t=dict(np.load(D/'trajectory.npz'))
reg=joblib.load(model); vp=np.einsum('nij,nj->ni',v['Q'],reg.predict(v['X']))
assert np.isfinite(vp).all()
tp=t['anchor'][:,None,:]+t['query_times'][:,:,None]*vp[t['velocity_index'],None,:]
np.savez_compressed(O/'frozen_predictions.npz',velocity=vp,cv_hgb=tp)
print('FROZEN CV-HGB ONLY',len(vp),'velocity histories',len(tp),'trajectory windows',flush=True)
