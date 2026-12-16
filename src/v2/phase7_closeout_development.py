"""Phase7D closeout: independent saved-output audit and descriptive subgroup slices."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,subprocess
import numpy as np
import joblib,torch
from torch import nn
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=R/'docs/V2/artifacts/phase7';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Evidence')
P=Path('/home/michael/DriveScene-phase6/results/v2')
O=V/'phase7_development_audit';O.mkdir(exist_ok=False)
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
key=lambda r:(r['scene'],r['frame'],r['id'])
roots=['phase7_kinematic_development','phase7_temporal_development','phase7_refinement_train','phase7_refinement_development']
nfiles=0
for name in roots:
 for n,h in js(V/name/'summary.json')['sha256'].items():assert sha(V/name/n)==h,(name,n);nfiles+=1
sel=js(C/'phase7_refinement_selection.json');assert sel['source_sha']==sha(R/'src/v2/phase7_refinement.py')
assert sel['model_sha']==sha(V/'phase7_refinement_train/direct_full.joblib')
assert sel['train_summary_sha']==sha(V/'phase7_refinement_train/summary.json')
reports=[];slices=[]
src=(R/'src/v2/phase7_temporal_train.py').read_text();exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')]);torch.set_num_threads(1)
for co in ['train','development']:
 p=V/('phase7_temporal_'+co);d=np.load(p/'features.npz');X=d['X'];S=d['sequence'];Mask=d['mask'];T=d['query_times'];Y=d['target_local_displacement'];Anchor=d['anchor'];Ref=d['reference'];Q=d['rotation'];Base=d['baseline'];known=np.isfinite(Y).all((1,2))
 meta=read(p/'feature_index.csv');ix={key(r):i for i,r in enumerate(meta)};logs=np.array([r['log'] for r in meta]);Z=np.concatenate([np.broadcast_to(X[:,None,:],(len(X),6,46)),T[:,:,None]],2)
 assert len(ix)==len(X) and np.all(Mask.sum(1)>=2)
 truth=np.einsum('nij,ntj->nti',Q,Y)
 pred={}
 for kind in ['direct','residual'] if co=='train' else ['direct']:
  local=np.zeros_like(Y) if co=='train' else np.zeros(Y.shape,dtype=np.float64)
  for j,l in enumerate(sorted(set(logs))) if co=='train' else [(None,None)]:
   h=np.where(logs==l)[0] if co=='train' else np.arange(len(X))
   f=V/'phase7_refinement_train'/(kind+('_fold'+str(j) if co=='train' else '_full')+'.joblib')
   m=joblib.load(f);v=m.predict(Z[h].reshape(-1,47)).reshape(-1,6,2)
   if kind=='residual':v+=X[h,21:23][:,None,:]
   local[h]=v*T[h,:,None]
  pred[kind]=Anchor[:,None,:]+np.einsum('nij,ntj->nti',Q,local)
 pred['blend']=.5*(pred['direct']+Base)
 folders=[V/('phase7_refinement_'+co)]
 if co=='development':
  c=torch.load(V/'phase7_temporal_train/lstm_full.pt',map_location='cpu',weights_only=False);m=Model('lstm');m.load_state_dict(c['state_dict']);m.eval()
  short=np.zeros_like(S);sm=np.zeros_like(Mask)
  for i in range(len(S)):
   n=int(Mask[i].sum());short[i,:2]=S[i,n-2:n];sm[i,:2]=1
  for name,seq,mask in [('lstm',S,Mask),('lstm_last2_stress',short,sm)]:
   with torch.no_grad():local=m(torch.from_numpy(np.clip((X-c['xm'])/c['xs'],-10,10)),torch.from_numpy(np.clip((seq-c['sm'])/c['ss'],-10,10)*mask[:,:,None]),torch.from_numpy(mask),torch.from_numpy(T)).numpy()
   pred[name]=Anchor[:,None,:]+np.einsum('nij,ntj->nti',Q,local)
  folders.append(p)
 seen=set();mx=0.;counts=collections.Counter()
 for folder in folders:
  for r in read(folder/'predictions.csv'):
   i=ix[key(r)];j=int(r['step'])-1;name=r['method'];k=(name,i,j);assert k not in seen;seen.add(k);counts[name]+=1
   a=np.array([float(r['pred_x']),float(r['pred_y'])]);mx=max(mx,float(np.max(np.abs(a-pred[name][i,j]))))
   if known[i]:
    assert abs(np.linalg.norm(a-Ref[i,j])-float(r['absolute_error_m']))<1e-9
    assert abs(np.linalg.norm(a-Anchor[i]-truth[i,j])-float(r['displacement_error_m']))<1e-8
  for r in read(folder/'metrics.csv'):
   name=r['method']
   if name not in counts:continue
   h=int(float(r['horizon_s'])*2);g=r['group'];mask=known&np.array([g=='all' or x['motion_group']==g for x in meta])
   ab=np.linalg.norm(pred[name]-Ref,axis=2);de=np.linalg.norm(pred[name]-Anchor[:,None,:]-truth,axis=2)
   assert mask.sum()==int(r['n'])
   for k,v in [('absolute_ade_m',ab[mask,:h].mean()),('absolute_fde_m',ab[mask,h-1].mean()),('displacement_ade_m',de[mask,:h].mean()),('displacement_fde_m',de[mask,h-1].mean())]:assert abs(float(r[k])-v)<1e-6,(co,name,k)
 assert mx<1e-5 and all(n==len(meta)*6 for n in counts.values())
 reports.append(dict(cohort=co,rows=len(seen),model_replay_max_difference_m=mx,methods=dict(counts)))
 if co=='development':
  raw={key(r):r for r in read(P/'phase6_motion_development/measurement_rows.csv')}
  # Independent baseline formula replay and exact reference target parity.
  base=collections.defaultdict(list);nbase=0
  for r in read(V/'phase7_kinematic_development/trajectory_points.csv'):
   v=np.array([float(r['vx']),float(r['vy'])]);a=np.array([float(r['anchor_x']),float(r['anchor_y'])]);xy=np.array([float(r['pred_x']),float(r['pred_y'])]);assert np.allclose(xy,a+v*float(r['elapsed_s']),atol=1e-10,rtol=0);nbase+=1
   if r['method'] in ['cv_hgb','cv_kf','hold']:base[r['method'],key(r)].append(r)
  for name in ['cv_hgb','cv_kf','hold']:
   pred[name]=np.array([[[float(r['pred_x']),float(r['pred_y'])] for r in sorted(base[name,key(x)],key=lambda r:int(r['step']))] for x in meta])
  assert np.array_equal(pred['cv_hgb'],Base)
  for name in ['hold','cv_kf','cv_hgb','lstm','lstm_last2_stress','blend']:
   a=pred[name];ab=np.linalg.norm(a-Ref,axis=2);de=np.linalg.norm(a-Anchor[:,None,:]-truth,axis=2)
   groups=collections.defaultdict(list)
   for i,x in enumerate(meta):
    if not known[i]:continue
    rr=raw[key(x)];dist=float(rr['ego_range_m']);n=int(Mask[i].sum())
    for k in ['all','history_2' if n==2 else 'history_3plus','range_0_10' if dist<10 else 'range_10_30' if dist<30 else 'range_30plus','same_prior_reference' if rr['prev_reference_same']=='1' else 'other_prior_reference',x['motion_group'],'class_'+x['cls']]:groups[k].append(i)
   for k,ids in sorted(groups.items()):
    slices.append(dict(method=name,group=k,n=len(ids),absolute_ade_m=float(ab[ids].mean()),absolute_fde_m=float(ab[ids,-1].mean()),displacement_ade_m=float(de[ids].mean()),displacement_fde_m=float(de[ids,-1].mean())))
  reports[-1]['verified_kinematic_points']=nbase
write(O/'subgroups.csv',slices)
q=dict(reports=reports,verified_source_files=nfiles,scope='Saved-output error recalculation, replayed all 16 refinement OOF models plus frozen direct and LSTM models, development baseline formula parity. Not independent upstream feature extraction or association. History-last2 stress retains original static history. No test access.')
dump(O/'summary.json',q)
d=js(V/'phase7_refinement_development/summary.json');assert not d['qualified'] and not sel['qualified']
disposition=dict(scope='7D complete; no learned forecast passes training/development gates. Reserve final test for diagnostic comparison without promotion. Keep Phase6 CVHGB as provisional kinematic reference, not a validated Phase7 final selection.',learned_candidates=['lstm','blend'],gates=d['gates'],development_summary_sha=sha(V/'phase7_refinement_development/summary.json'),audit_sha=sha(O/'summary.json'),test_accessed=False)
dump(C/'phase7_development_disposition.json',disposition)
for name in roots+['phase7_development_audit']:
 for p in (V/name).iterdir():
  if p.name in ['summary.json','comparison.csv','metrics.csv','feature_schema.json','source_manifest.csv','proposed_selection.json','subgroups.csv']:shutil.copy2(p,A/(name.removeprefix('phase7_')+'_'+p.name))
shutil.copy2(V/'phase7_refinement_train/direct_full.joblib',A/'selected_refinement_direct_full.joblib')
inv=[]
for name in roots+['phase7_development_audit']:
 for p in sorted((V/name).iterdir()):
  if not p.is_file():continue
  rel=p.relative_to(R);t=W/rel;t.parent.mkdir(parents=True,exist_ok=True);assert not t.exists();shutil.copy2(p,t);h=sha(p);assert sha(t)==h;inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(W/'development_inventory.csv',inv);dump(A/'development_archive_summary.json',dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),inventory_sha256=sha(W/'development_inventory.csv')))
with (R/'docs/V2/phase7_project_log.md').open('a') as f:
 f.write('\n7D completed. Frozen LSTM and last-two recurrent-history stress on 19 development scenes, 1398 common windows. Direct HGB, CVKF-residual HGB and fixed 50/50 blend evaluated in 8 training OOF folds; blend frozen as best refinement diagnostic, none qualified. Development LSTM and blend fail motion-only and moving gates. Absolute position error can improve through cancellation with biased anchor; no claim of better displacement. '+json.dumps(disposition)+'\n'+json.dumps(q)+'\nAll development slices descriptive; dev already used in Phase6. No new fit after development comparison, no final test access. Phase7E next. Raw evidence locally mirrored and compact selected model and metrics backed up to GitHub.\n')
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase7_closeout_development.py','configs/v2/phase7_development_disposition.json','docs/V2/phase7_project_log.md','docs/V2/artifacts/phase7'],check=True)
subprocess.run(cmd+['add','-f','docs/V2/artifacts/phase7/selected_refinement_direct_full.joblib'],check=True)
subprocess.run(cmd+['commit','-m','Close-Phase-7D-with-negative-results-and-audit'],check=True);subprocess.run(cmd+['push','origin','phase7-work'],check=True)
local=subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip();assert local==subprocess.check_output(cmd+['ls-remote','--heads','origin','phase7-work'],text=True).split()[0]
print('AUDIT',json.dumps(q),'ARCHIVE',len(inv),sum(r['bytes'] for r in inv),'REMOTE',local,flush=True)
for r in slices:
 if r['method'] in ['cv_hgb','lstm','blend'] and r['group'] in ['history_2','history_3plus','range_0_10','range_10_30','range_30plus','moving']:print(r,flush=True)
print(subprocess.check_output(cmd+['status','--short','--branch'],text=True),flush=True)
