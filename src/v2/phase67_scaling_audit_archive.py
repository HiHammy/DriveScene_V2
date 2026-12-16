"""Scaling evidence verification and archival. Runs only after complete sealed confirmation."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,subprocess,math
import numpy as np
import torch,joblib
from torch import nn
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';H=R.parent;A=V/'phase67_scaling_models';B=R/'docs/V2/artifacts/phase67_scaling';D=H/'datasets/nuscenes_trainval/v1.0-trainval'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
protocol=js(C/'phase67_scaling_model_protocol.json');f=js(C/'phase67_scaling_confirmation_selection.json');split=js(C/'phase67_scaling_split.json')
assert protocol['split_sha']==sha(C/'phase67_scaling_split.json')==f['split_sha']
assert f['training_selection_sha']==sha(A/'train_selection.json')
for n,h in js(A/'train_selection.json')['model_hashes'].items():assert sha(A/n)==h
for n,h in f['source_sha'].items():assert sha(R/n)==h
for n,h in [('phase67_scaling_models.py',protocol['source_sha']),('phase67_scaling_data.py',protocol['data_source_sha'])]:assert sha(R/'src/v2'/n)==h
O=V/'phase67_scaling_confirmation';q=js(O/'summary.json');Z=V/'phase67_scaling_audit';Z.mkdir(exist_ok=False)
roots=sorted(p for p in V.glob('phase67_scaling_*') if p.is_dir() and p!=Z)
nsource=0
for root in roots:
 for p in root.rglob('summary.json'):
  for n,h in js(p).get('sha256',{}).items():assert sha(p.parent/n)==h,(p,n);nsource+=1
# Independent model replay from stored arrays, using original model definitions and frozen checkpoints.
src=(R/'src/v2/phase7_temporal_train.py').read_text();exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')]);torch.set_num_threads(1)
src=(R/'src/v2/phase67_scaling_models.py').read_text();exec(src[src.index('class Data:'):src.index("kinds=['mlp'")])
dev=Data('development');train=Data('train');d=Data('test')
def compare(a,b):return float(np.max(np.abs(a-b)))
maxdiff=0.;replay_count=0
for size in split['nested_sizes']:
 p=np.load(A/f'development_predictions_{size}.npz')
 v=vpred(dev,joblib.load(A/f'velocity_{size}.joblib'));maxdiff=max(maxdiff,compare(v,p['velocity']))
 base=cv(dev,v);pred={'hold':cv(dev,np.zeros_like(v)),'cv_kf':cv(dev,dev.v['kf']),'cv_hgb':base}
 for k in ['mlp','gru','lstm']:pred[k]=infer_nn(dev,torch.load(A/f'{k}_{size}.pt',map_location='cpu',weights_only=False))
 for k in ['direct','residual']:pred[k]=infer_tree(dev,k,joblib.load(A/f'{k}_{size}.joblib'))
 pred['blend']=.5*(pred['direct']+base)
 for k,xy in pred.items():maxdiff=max(maxdiff,compare(xy,p[k]));replay_count+=len(xy)*6
# OOF fold isolation and replay of all full-data folds.
p=np.load(A/'train_oof_predictions.npz')
for i,l in enumerate(sorted(set(train.vlog))):
 vh=np.where(train.vlog==l)[0];th=np.where(train.tlog==l)[0];tf=np.where(train.tknown&(train.tlog!=l))[0]
 assert not set(th)&set(tf)
 v=vpred(train,joblib.load(A/f'velocity_fold{i}.joblib'));maxdiff=max(maxdiff,compare(v[vh],p['velocity'][vh]))
 for k in ['mlp','gru','lstm']:
  c=torch.load(A/f'{k}_fold{i}.pt',map_location='cpu',weights_only=False);t=train.t;sf=t['sequence'][tf][t['mask'][tf]>0]
  for n,val in [('xm',t['X'][tf].mean(0)),('xs',np.maximum(t['X'][tf].std(0),1e-3)),('sm',sf.mean(0)),('ss',np.maximum(sf.std(0),1e-3))]:assert np.array_equal(c[n],val)
  xy=infer_nn(train,c)[th];maxdiff=max(maxdiff,compare(xy,p[k][th]));replay_count+=len(xy)*6
 for k in ['direct','residual']:
  xy=infer_tree(train,k,joblib.load(A/f'{k}_fold{i}.joblib'))[th];maxdiff=max(maxdiff,compare(xy,p[k][th]));replay_count+=len(xy)*6
base=cv(train,p['velocity']);assert compare(base,p['cv_hgb'])<1e-9;assert compare(.5*(p['direct']+base),p['blend'])<1e-9
# Test labels reconstructed separately from annotation chains.
fr={}
for s in split['test']:
 for r in read(V/'phase67_scaling_test_cache'/s['name']/'frames.csv'):
  assert r['camera']=='CAM_FRONT';fr[r['scene'],int(r['frame'])]=r
tokens={r['sample_token'] for r in fr.values()};samples={r['token']:r for r in js(D/'sample.json') if r['token'] in tokens};ann={r['token']:r for r in js(D/'sample_annotation.json') if r['sample_token'] in tokens};by={(r['sample_token'],r['instance_token']):r for r in ann.values()}
for i,r in enumerate(d.ti):
 scene=r['scene'];frame=int(r['frame']);cur=fr[scene,frame];assert cur['sample_token']==r['sample_token']
 nxt=[fr[scene,frame+j]['sample_token'] for j in range(1,7)];dt=np.array([(samples[t]['timestamp']-int(cur['timestamp_us']))/1e6 for t in nxt])
 assert np.allclose(d.t['query_times'][i],dt,atol=2e-7,rtol=0)
 a=by.get((cur['sample_token'],r['reference_id']));chain=[]
 if a:
  last=a
  for tok in nxt:
   b=ann.get(last['next'])
   if not b or b['sample_token']!=tok or b['instance_token']!=a['instance_token']:break
   chain.append(b);last=b
 assert d.tknown[i]==(len(chain)==6)
 if d.tknown[i]:
  ref=np.array([r['translation'][:2] for r in chain]);r0=np.array(a['translation'][:2]);assert np.array_equal(ref,d.t['reference'][i]) and np.array_equal(r0,d.t['reference_anchor'][i])
  assert np.allclose(d.t['target_local_displacement'][i],(ref-r0)@d.t['rotation'][i],atol=8e-6,rtol=0)
raw={(r['scene'],r['frame'],r['id']):r for r in read(V/'phase67_scaling_motion_test/measurement_rows.csv')}
for i,r in enumerate(d.vi):
 rr=raw[r['scene'],r['frame'],r['id']];tok=fr[r['scene'],int(r['frame'])]['sample_token'];a=by.get((tok,rr['reference_id']));target=None
 if a:
  prev=ann.get(a['prev']);nxt=ann.get(a['next'])
  lo,hi=(prev,nxt) if prev and nxt else (prev,a) if prev else (a,nxt) if nxt else (None,None)
  if lo and hi:
   dt=(samples[hi['sample_token']]['timestamp']-samples[lo['sample_token']]['timestamp'])/1e6
   if 0<dt<=1.6:target=(np.array(hi['translation'][:2])-np.array(lo['translation'][:2]))/dt
 assert d.vknown[i]==(target is not None)
 if target is not None:assert np.allclose(d.vtruth[i],target,atol=1e-10,rtol=0)
# Recompute test forecasts and metrics on saved reference arrays.
p=np.load(O/'predictions.npz');old,ot=original(d);new=vpred(d,joblib.load(A/'velocity_194.joblib'));maxdiff=max(maxdiff,compare(old,p['old_velocity']),compare(new,p['new_velocity']))
base=cv(d,new);pred={'hold':cv(d,np.zeros_like(new)),'cv_kf':cv(d,d.v['kf']),'cv_hgb':base,**ot}
for k in ['mlp','gru','lstm']:pred[k]=infer_nn(d,torch.load(A/f'{k}_194.pt',map_location='cpu',weights_only=False))
for k in ['direct','residual']:pred[k]=infer_tree(d,k,joblib.load(A/f'{k}_194.joblib'))
pred['blend']=.5*(pred['direct']+base)
vm=[];tm=[]
for k,v in [('zero',np.zeros_like(new)),('cv_kf',d.v['kf']),('old_hgb',old),('hgb',new)]:vm+=vmetric(d,k,v,'confirmation',194)
for k,xy in pred.items():
 maxdiff=max(maxdiff,compare(xy,p[k]));replay_count+=len(xy)*6;tm+=tmetric(d,k,xy,'confirmation',194)
assert maxdiff<1e-5,maxdiff
for a,b in [(vm,q['velocity_metrics']),(tm,q['trajectory_metrics'])]:
 assert len(a)==len(b)
 for x,y in zip(a,b):
  for k in x:
   if isinstance(x[k],float):assert abs(x[k]-y[k])<1e-6,(k,x,y)
   else:assert x[k]==y[k]
# Explicitly compare against the old kinematic baseline if the expanded velocity failed.
cand=f['trajectory_candidate'];a=tget(tm,'confirmation',194,cand);b=tget(tm,'confirmation',194,'old_cv_hgb');mv=tget(tm,'confirmation',194,cand,'moving');bm=tget(tm,'confirmation',194,'old_cv_hgb','moving')
oldgate=dict(displacement_ade=a['displacement_ade_m']<=.95*b['displacement_ade_m'],displacement_fde=a['displacement_fde_m']<=.95*b['displacement_fde_m'],absolute_ade=a['absolute_ade_m']<=1.02*b['absolute_ade_m'],absolute_fde=a['absolute_fde_m']<=1.02*b['absolute_fde_m'],moving=mv['displacement_fde_m']<=1.05*bm['displacement_fde_m'])
report=dict(scope='Hash checks, saved feature model replay, fold normalization and independently reconstructed final future annotations and velocity targets. Does not independently rerun perception/tracker or feature extraction. No tuning.',verified_source_files=nsource,forecast_points_replayed=replay_count,max_model_replay_difference_m=maxdiff,confirmation_frames=len(fr),confirmation_velocity_labeled=int(d.vknown.sum()),confirmation_trajectory_labeled=int(d.tknown.sum()),old_kinematic_candidate_gates=oldgate)
dump(Z/'summary.json',report)
# Mirror all new evidence. Do not alter previous archives or PDFs.
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase67_Scaling_Evidence');assert not W.exists();W.mkdir()
inv=[]
for root in roots+[Z]:
 for p in sorted(root.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(R);dest=W/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);h=sha(p);assert sha(dest)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(W/'inventory.csv',inv)
archive=dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),inventory_sha256=sha(W/'inventory.csv'),scope='SHA-verified WSL and Windows copies, independent external backup pending')
dump(B/'archive_summary.json',archive)
for name in ['train','development','test']:
 shutil.copy2(V/f'phase67_scaling_data_{name}'/'summary.json',B/f'data_{name}_summary.json')
for name in ['summary.json','velocity_metrics.csv','trajectory_metrics.csv','paired_log_bootstrap.csv']:shutil.copy2(O/name,B/('confirmation_'+name))
shutil.copy2(Z/'summary.json',B/'audit_summary.json')
s=js(A/'train_selection.json')
disp=dict(scope='Scaling evidence complete, research decision pending in-chat review. No modification to frozen Phase6/7 original results or PDFs.',velocity_point_gates_pass=q['velocity_pass'],trajectory_point_gates_pass=q['trajectory_pass'],trajectory_candidate=cand,old_baseline_gates=oldgate,trajectory_qualified_prior=f['trajectory_qualified'],confirmation_consumed=True,audit_sha=sha(Z/'summary.json'),archive=archive)
dump(C/'phase67_scaling_disposition.json',disp)
# Save durable Phase6 addendum source and reference it in both logs; no premature PDF.
lines=['# Phase 6 scaling addendum (joint Phase 6/7 study)','Original Phase6 guide remains unchanged pending explicit review and PDF approval.','', '## Expanded dataset','| Partition | Scenes | Frames | Logs | Labeled velocity | Labeled trajectory |','|---|---:|---:|---:|---:|---:|']
for part in ['train','development','test']:
 a=js(V/f'phase67_scaling_data_{part}'/'summary.json');lines.append(f"| {part} | {a['scenes']} | {a['frames']} | {a['logs']} | {a['velocity_labeled']} | {a['trajectory_counts']['supported']} |")
lines+=['','## Phase6 confirmation velocity results','| Method | Vector MAE (m/s) | Closing MAE (m/s) |','|---|---:|---:|']
for r in vm:
 if r['group']=='all':lines.append(f"| {r['method']} | {r['vector_mae_mps']:.6f} | {r['closing_mae_mps']:.6f} |")
lines+=['','## Interpretation',f"Predeclared velocity point gates: {q['velocity_pass']}. Prior qualification: {f['velocity_qualified']}. See learning_curve_velocity.csv and confirmation_paired_log_bootstrap.csv for full results. No final integration before review; 7 recording logs, earlier project exposure, conditional reference support. Original Phase6 metrics remain separate.",'','## Evidence',json.dumps(report),'',json.dumps(archive)]
(R/'docs/V2/phase6_scaling_addendum.md').write_text('\n'.join(lines)+'\n')
for n in [6,7]:
 with (R/f'docs/V2/phase{n}_project_log.md').open('a') as fp:fp.write('\nJoint Phase6/7 scaling study complete, original results unchanged; see docs/V2/phase6_scaling_addendum.md, configs/v2/phase67_scaling_disposition.json and docs/V2/artifacts/phase67_scaling. '+json.dumps(disp)+'\nPDF update pending user review; Phase7 in-chat technical review must include new and original results.\n')
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','configs/v2/phase67_scaling_disposition.json','docs/V2/phase6_scaling_addendum.md','docs/V2/phase6_project_log.md','docs/V2/phase7_project_log.md','docs/V2/artifacts/phase67_scaling'],check=True);subprocess.run(cmd+['commit','-m','Archive-and-audit-joint-Phase-6-7-scaling-study'],check=True);subprocess.run(cmd+['push','origin','phase7-work'],check=True)
local=subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip();assert local==subprocess.check_output(cmd+['ls-remote','--heads','origin','phase7-work'],text=True).split()[0]
print('SCALING ARCHIVE COMPLETE',json.dumps(archive),json.dumps(report),'REMOTE VERIFIED',local,flush=True)
