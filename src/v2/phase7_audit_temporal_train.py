"""Verify Phase7C saved predictions and fold isolation; archive without dev/test access."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,subprocess
import numpy as np
import torch
from torch import nn
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';O=V/'phase7_temporal_train';A=R/'docs/V2/artifacts/phase7'
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def dump(p,q):p.write_text(json.dumps(q,indent=2,allow_nan=False)+'\n')
s=js(O/'summary.json');protocol=js(C/'phase7_temporal_protocol.json');assert protocol['source_sha']==sha(R/'src/v2/phase7_temporal_train.py')
for p,h in s['sha256'].items():assert sha(O/p)==h
data=np.load(O/'features.npz');X=data['X'];S=data['sequence'];Mask=data['mask'];T=data['query_times'];Y=data['target_local_displacement'];A0=data['anchor'];Ref=data['reference'];Q=data['rotation']
meta=read(O/'feature_index.csv');known=np.isfinite(Y).all((1,2));logs=np.array([r['log'] for r in meta]);key=lambda r:(r['scene'],r['frame'],r['id']);ix={key(r):i for i,r in enumerate(meta)}
assert len(ix)==len(meta)==4587 and known.sum()==2733
assert np.all(Mask.sum(1)>=2) and np.all(np.diff(Mask,axis=1)<=0)
assert np.allclose(np.einsum('nji,njk->nik',Q,Q),np.eye(2),atol=1e-12)
assert np.all(np.diff(T,axis=1)>0)
for i in range(len(meta)):
 n=int(Mask[i].sum());assert np.allclose(S[i,n-1,:3],0,atol=1e-7);assert np.all(np.diff(S[i,:n,2])>0)
base=collections.defaultdict(list)
for r in read(V/'phase7_kinematic_train/trajectory_points.csv'):
 if r['method']=='cv_hgb':base[key(r)].append(r)
for k,i in ix.items():
 rr=sorted(base[k],key=lambda r:int(r['step']));assert len(rr)==6
 assert np.allclose(T[i],[float(r['elapsed_s']) for r in rr],atol=2e-7,rtol=0)
 assert np.allclose(A0[i],[float(rr[0]['anchor_x']),float(rr[0]['anchor_y'])],atol=1e-10,rtol=0)
 assert known[i]==(rr[0]['reference_valid']=='1')
 if known[i]:
  rxy=np.array([[float(r['ref_x']),float(r['ref_y'])] for r in rr]);r0=np.array([float(rr[0]['reference_anchor_x']),float(rr[0]['reference_anchor_y'])])
  assert np.allclose(Ref[i],rxy,atol=1e-10,rtol=0)
  assert np.allclose(Y[i],(rxy-r0)@Q[i],atol=5e-6,rtol=0)
# Reuse the frozen model definition; do not run training.
src=(R/'src/v2/phase7_temporal_train.py').read_text();exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')])
torch.set_num_threads(1);pred={}
for kind in ['mlp','gru','lstm']:
 local=np.zeros_like(Y)
 for j,l in enumerate(sorted(set(logs))):
  fit=np.where(known&(logs!=l))[0];hold=np.where(logs==l)[0];assert not set(fit)&set(hold)
  c=torch.load(O/f'{kind}_fold{j}.pt',map_location='cpu',weights_only=False)
  sf=S[fit][Mask[fit]>0]
  for k,v in [('xm',X[fit].mean(0)),('xs',np.maximum(X[fit].std(0),1e-3)),('sm',sf.mean(0)),('ss',np.maximum(sf.std(0),1e-3))]:assert np.array_equal(c[k],v),(kind,j,k)
  model=Model(kind);model.load_state_dict(c['state_dict']);model.eval()
  with torch.no_grad():local[hold]=model(torch.from_numpy(np.clip((X[hold]-c['xm'])/c['xs'],-10,10)),torch.from_numpy(np.clip((S[hold]-c['sm'])/c['ss'],-10,10)*Mask[hold,:,None]),torch.from_numpy(Mask[hold]),torch.from_numpy(T[hold])).numpy()
 pred[kind]=A0[:,None,:]+np.einsum('nij,ntj->nti',Q,local)
seen=set();mx=0.;n=0
for r in read(O/'predictions.csv'):
 i=ix[key(r)];j=int(r['step'])-1;m=r['method'];k=(m,i,j);assert k not in seen;seen.add(k);n+=1
 p=np.array([float(r['pred_x']),float(r['pred_y'])]);mx=max(mx,float(np.max(np.abs(p-pred[m][i,j]))))
 if known[i]:
  ab=float(np.linalg.norm(p-Ref[i,j]));de=float(np.linalg.norm((p-A0[i])-Q[i]@Y[i,j]));assert abs(ab-float(r['absolute_error_m']))<1e-9 and abs(de-float(r['displacement_error_m']))<1e-8
assert n==3*len(meta)*6 and mx<1e-4
report=dict(verified_prediction_rows=n,verified_model_folds=24,verified_feature_rows=len(meta),reference_supported=int(known.sum()),maximum_replay_difference_m=mx,scope='Recomputed saved point errors and replayed every OOF fold from saved features and fit-only normalization; checked target parity against prior kinematic records. Does not independently rerun upstream detections, reference association, or feature extraction. Prior phase model selection not nested. No dev/test.')
dump(O/'audit.json',report)
selection=js(O/'proposed_selection.json');selection.update(protocol_sha=sha(C/'phase7_temporal_protocol.json'),split_sha=protocol['split_sha'],training_summary_sha=sha(O/'summary.json'),feature_schema_sha=sha(O/'feature_schema.json'))
p=C/'phase7_temporal_train_selection.json';assert not p.exists();dump(p,selection)
for n in ['summary.json','metrics.csv','training_history.csv','proposed_selection.json','feature_schema.json','audit.json']:shutil.copy2(O/n,A/('temporal_train_'+n))
# Save exact selected fit and training diagnostics in Git. All fold checkpoints retained in archive.
p=A/('selected_'+selection['candidate']+'_full.pt');shutil.copy2(O/(selection['candidate']+'_full.pt'),p);assert sha(p)==selection['model_sha']
inv=[]
for p in sorted(O.iterdir()):
 if p.is_file():
  rel=p.relative_to(R);t=W/rel;t.parent.mkdir(parents=True,exist_ok=True);assert not t.exists();shutil.copy2(p,t);h=sha(p);assert sha(t)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(W/'temporal_train_inventory.csv',inv)
dump(A/'temporal_train_archive_summary.json',dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),inventory_sha256=sha(W/'temporal_train_inventory.csv')))
with (R/'docs/V2/phase7_project_log.md').open('a') as f:
 f.write('\n7C training-only temporal comparison complete. '+json.dumps(dict(candidate=s['candidate'],qualified=s['qualified'],gates=s['gates'],metrics=[r for r in s['metrics'] if r['horizon_s']==3 and r['group'] in ['all','moving']],audit=report),separators=(',',':'))+'\nNo Phase7 development or test access. Training-selected candidate frozen for diagnostic or qualified development evaluation, not promoted. Compact selected weights pushed with protocol, code, summary and training history; all fold models, feature arrays, predictions and numerical evidence mirrored locally. No Phase7 PDF.\n')
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase7_audit_temporal_train.py','configs/v2/phase7_temporal_train_selection.json','docs/V2/phase7_project_log.md','docs/V2/artifacts/phase7'],check=True)
subprocess.run(cmd+['add','-f',str(p.relative_to(R))],check=True) if False else subprocess.run(cmd+['add','-f','docs/V2/artifacts/phase7/selected_'+selection['candidate']+'_full.pt'],check=True)
subprocess.run(cmd+['commit','-m','Audit-and-freeze-Phase-7-training-temporal-candidate'],check=True)
subprocess.run(cmd+['push','origin','phase7-work'],check=True)
local=subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip();remote=subprocess.check_output(cmd+['ls-remote','--heads','origin','phase7-work'],text=True).split()[0];assert local==remote
print('AUDIT',json.dumps(report),'ARCHIVE',len(inv),sum(r['bytes'] for r in inv),'REMOTE VERIFIED',local,flush=True)
print(subprocess.check_output(cmd+['status','--short','--branch'],text=True),flush=True)
