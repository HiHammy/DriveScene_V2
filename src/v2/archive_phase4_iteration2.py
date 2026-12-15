"""Verify and archive completed Phase4 iteration2 pilot/expanded single-camera evidence."""
from pathlib import Path
import csv,json,collections,hashlib,shutil,time
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from PIL import Image
R=Path(__file__).resolve().parents[2];V=R/'results/v2';P=V/'phase4_iteration2';E=V/'phase4_iteration2_expanded';C=V/'phase4_iteration2_expanded_cache';Q=V/'phase4_iteration2_expanded_appearance';G=V/'phase4_iteration2_planning_graphics';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence')
D=V/'phase4_iteration2_review';assert not D.exists();D.mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
split=json.loads((R/'configs/v2/phase4_iteration2_expanded_split.json').read_text());cohort={x['name']:k for k in ['train','development','fresh_development'] for x in split[k]}
hold={x['name'] for k in ['fresh_holdout','prior_holdout'] for x in split[k]}
assert not set(cohort)&hold
for root in [P,E]:
 labels=read(root/'detection_labels.csv');emb=np.load(root/'appearance_embeddings.npy',allow_pickle=False);assert len(emb)==len(labels) and emb.shape[1]==512 and np.isfinite(emb).all()
 assert np.allclose(np.linalg.norm(emb,axis=1),1,atol=1e-4)
 idx={(x['scene'],x['frame'],x['detection_id']):x for x in labels};assert len(idx)==len(labels)
 pairs=read(root/'training_pairs.csv');arrays=np.load(root/'training_arrays.npz',allow_pickle=False);assert len(pairs)==len(arrays['labels']) and np.isfinite(arrays['features']).all()
 for i,p in enumerate(pairs):
  a=idx[p['scene'],p['prior_frame'],p['prior_detection']];b=idx[p['scene'],p['current_frame'],p['current_detection']]
  assert a['cohort']==b['cohort']==p['cohort'] and a['reference_id'] and b['reference_id']
  assert int(p['label'])==int(a['reference_id']==b['reference_id'])==arrays['labels'][i]
  assert p['cohort'] in ['train','development'] and p['scene'] not in hold
  assert np.allclose([float(p[k]) for k in arrays['feature_names']],arrays['features'][i],rtol=1e-6,atol=1e-7)
 print('Pair provenance and embedding norm verified',root.name,len(pairs),len(labels),flush=True)
count=0
for p in sorted(C.glob('*/grids/*.npz')):
 with np.load(p,allow_pickle=False) as z:
  assert z['depth'].shape==(900,1600) and z['semantic'].shape==(900,1600) and z['occupied_surface'].shape==(160,100)
  assert np.isfinite(z['depth']).all() and set(np.unique(z['semantic']))<=set(range(4))
 count+=1
 if count%200==0:print('Expanded arrays verified',count,'/803',flush=True)
assert count==803
ff=read(C/'frames.csv');det=read(C/'detections.csv');ms=read(C/'measurements.csv');assert len(ff)==803 and len(det)==len(ms)
assert {(r['scene'],r['frame'],r['detection_id']) for r in det}=={(r['scene'],r['frame'],r['detection_id']) for r in ms}
for row in read(C/'source_image_hashes.csv'):assert sha(Path(row['path']))==row['sha256']
def audit_events(root,metrics):
 n=0
 for k,v in metrics.items():
  ev=read(root/(k+'_events.csv'));c=collections.Counter()
  for r in ev:
   if r.get('reference_id') and r.get('track_id'):c['tp']+=1
   elif r.get('reference_id'):c['fn']+=1
   elif r.get('ignored')=='1':c['ignored_predictions']+=1
   else:c['fp']+=1
   c['id_switches']+=int(r.get('id_switch',0) or 0);c['fragments']+=int(r.get('fragment',0) or 0)
  m=v['aggregate'];assert all(c[z]==m[z] for z in ['tp','fn','fp','id_switches','fragments'])
  if 'ignored_predictions' in m:assert c['ignored_predictions']==m['ignored_predictions']
  n+=1
 return n
p0=json.loads((P/'pilot_summary.json').read_text());e0=json.loads((E/'expanded_summary.json').read_text());cad=json.loads((P/'cadence_all_mini/summary.json').read_text());b0=json.loads((P/'stronger_baselines/summary.json').read_text())
packets=audit_events(P/'online_development',p0['online'])+audit_events(E/'online_development',e0['online_selection'])+audit_events(E/'fresh_development_confirmation',e0['fresh_development'])+audit_events(P/'stronger_baselines',b0)+audit_events(P/'cadence_all_mini',cad['results'])
assert not e0['eligible_for_final_holdout']
dump(D/'verification.json',dict(expanded_npz_decoded=count,source_image_hashes_verified=len(ff),event_metric_packets=packets,pilot_pairs=p0['n_pairs'],expanded_pairs=e0['n_pairs'],fresh_final_holdout_untouched=True,scope='Source rows and events reconciled; no independent off-device backup. Metrics still use projected cuboid diagnostics.'))
plots=D/'plots';plots.mkdir()
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
colors=['#547180','#459282','#b68349','#b96d56']
def save(fig,name):
 fig.tight_layout()
 for ext in ['png','svg']:fig.savefig(plots/(name+'.'+ext),dpi=200)
 plt.close(fig)
# Source-driven training loss and ROC.
for root,tag in [(P,'pilot'),(E,'expanded')]:
 h=read(root/'training_history.csv');shutil.copy2(root/'training_history.csv',plots/(tag+'_training_loss_source.csv'))
 names=list(dict.fromkeys(r['model'] for r in h));fig,aa=plt.subplots(2,2,figsize=(10,7))
 for ax,name in zip(aa.ravel(),names):
  q=[r for r in h if r['model']==name];ax.plot([int(r['epoch']) for r in q],[float(r['train_loss']) for r in q],label='Training',c=colors[0]);ax.plot([int(r['epoch']) for r in q],[float(r['development_loss']) for r in q],label='Development',c=colors[1]);ax.set(title=name,xlabel='Epoch',ylabel='Weighted BCE');ax.grid(alpha=.2);ax.legend(frameon=False)
 fig.suptitle(tag.capitalize()+' association training histories',fontweight='bold');save(fig,tag+'_training_curves')
 fig,ax=plt.subplots(figsize=(7.6,5.3));roc=[]
 for name,col in zip(names,colors):
  rr=[r for r in read(root/(name+'_pair_predictions.csv')) if r['cohort']=='development'];y=np.array([int(r['label']) for r in rr]);p=np.array([float(r['score']) for r in rr]);o=np.argsort(-p);y=y[o];p=p[o];end=np.r_[np.flatnonzero(np.diff(p)!=0),len(p)-1]
  tpr=np.r_[0,np.cumsum(y)[end]/y.sum()];fpr=np.r_[0,np.cumsum(1-y)[end]/(1-y).sum()]
  ax.plot(fpr,tpr,label=name,c=col)
  roc.extend(dict(model=name,fpr=float(x),tpr=float(z)) for x,z in zip(fpr,tpr))
 ax.plot([0,1],[0,1],'--',c='#888888');ax.set(xlabel='False-positive rate',ylabel='True-positive rate',title=tag.capitalize()+' development pair ROC (not tracking metrics)');ax.grid(alpha=.2);ax.legend(frameon=False);write(plots/(tag+'_roc_source.csv'),roc);save(fig,tag+'_roc')
# Failure diagnostic by range.
rr=[r for r in read(P/'failure_breakdown.csv') if r['group']=='range'];write(plots/'range_failure_source.csv',rr)
fig,ax=plt.subplots(figsize=(8,4.4));x=np.arange(len(rr));w=.35
for j,(k,label) in enumerate([('raw_matches','Detector'),('track_matches','Tracker')]):
 vals=[100*int(r[k])/int(r['n']) for r in rr];b=ax.bar(x+(j-.5)*w,vals,w,label=label,color=colors[j]);ax.bar_label(b,fmt='%.1f',padding=2)
ax.set(xticks=x,xticklabels=[r['value'] for r in rr],xlabel='Reference depth range (m)',ylabel='Matched reference observations (%)',ylim=(0,82),title='Original development: range-dependent coverage');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);save(fig,'range_failure')
# Fresh confirmation: same candidate preselected on old dev.
winner=e0['confirmation_selection']['selected'];rr=[]
for tag,obj in [('Old development',e0['online_selection']),('Fresh development',e0['fresh_development'])]:
 for k in ['classical','classical_raw',winner]:rr.append(dict(cohort=tag,variant=k,**obj[k]['aggregate']))
write(plots/'confirmation_source.csv',rr)
fig,aa=plt.subplots(1,2,figsize=(10,4.8),sharey=True)
for ax,tag in zip(aa,['Old development','Fresh development']):
 q=[r for r in rr if r['cohort']==tag];x=np.arange(3);w=.24
 for i,k in enumerate(['HOTA','idf1','mota']):
  vals=[100*r[k] for r in q];b=ax.bar(x+(i-1)*w,vals,w,color=colors[i],label=k.upper());ax.bar_label(b,fmt='%.1f',fontsize=8,padding=2)
 ax.set(xticks=x,xticklabels=['Classical','Raw boxes','Learned'],title=tag,ylabel='Score (%)',ylim=(0,68));ax.grid(axis='y',alpha=.2)
aa[0].legend(frameon=False);fig.suptitle('Expanded learned candidate fails fresh development gate',fontweight='bold');save(fig,'fresh_confirmation')
# Stronger published baselines.
rr=[dict(variant=k,**v['aggregate']) for k,v in b0.items()]+[dict(variant='DS-Track-C',**p0['online']['classical']['aggregate'])]
write(plots/'stronger_baseline_source.csv',rr);fig,ax=plt.subplots(figsize=(9,4.6));x=np.arange(len(rr));w=.35
for i,k in enumerate(['HOTA','idf1']):
 b=ax.bar(x+(i-.5)*w,[100*r[k] for r in rr],w,color=colors[i],label=k.upper());ax.bar_label(b,fmt='%.1f',fontsize=8,padding=2)
ax.set(xticks=x,xticklabels=['OC-SORT','OC-SORT+low','Deep OC-SORT','BoT-SORT','BoT-SORT+GMC','DS-Track-C'],ylabel='Score (%)',ylim=(0,65),title='Matched-threshold development baseline comparison');ax.tick_params(axis='x',rotation=15);ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);save(fig,'stronger_baselines')
# Cadence experiment.
rr=[dict(variant=k,**v['aggregate']) for k,v in cad['results'].items()];write(plots/'all_mini_cadence_source.csv',rr)
fig,ax=plt.subplots(figsize=(9,4.7));x=np.arange(len(rr));w=.24
for i,k in enumerate(['HOTA','idf1','mota']):
 b=ax.bar(x+(i-1)*w,[100*r[k] for r in rr],w,label=k.upper(),color=colors[i]);ax.bar_label(b,fmt='%.1f',fontsize=9,padding=2)
ax.set(xticks=x,xticklabels=['Keyframes','Full stream','Keyframes + drops','Full stream + drops'],ylabel='Score (%)',ylim=(0,52),title='All 10 mini scenes: cadence and missing detections');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);save(fig,'all_mini_cadence')
# Empirical coverage, not a calibrated distribution.
rr=read(E/'metric_reliability_coverage.csv');shutil.copy2(E/'metric_reliability_coverage.csv',plots/'metric_reliability_source.csv');fig,aa=plt.subplots(1,2,figsize=(10,4.4))
for j,tag in enumerate(['train','development','fresh_development']):
 q=[r for r in rr if r['cohort']==tag];aa[0].plot(range(5),[100*float(r['coverage']) for r in q],marker='o',label=tag,c=colors[j])
aa[0].axhline(90,c='#888888',ls='--');aa[0].set(xticks=range(5),xticklabels=['0-10','10-20','20-40','40-60','60+'],xlabel='Predicted depth (m)',ylabel='Empirical coverage (%)',ylim=(55,105));aa[0].legend(frameon=False,fontsize=8)
q=[r for r in rr if r['cohort']=='train'];aa[1].bar(range(5),[float(r['training_p90_bound_m']) for r in q],color=colors[1]);aa[1].set(xticks=range(5),xticklabels=['0-10','10-20','20-40','40-60','60+'],xlabel='Predicted depth (m)',ylabel='Training 90th-percentile error (m)')
for ax in aa:ax.grid(alpha=.2)
fig.suptitle('Metric surface-to-center error: training-derived bounds',fontweight='bold');save(fig,'metric_reliability')
# Exact trained appearance MLP layer counts, as a diagram not a measured result.
param=json.loads((E/'mlp_appearance_numpy.json').read_text());shapes=[np.asarray(x['weight']).shape for x in param['params']];assert shapes==[(32,10),(16,32),(1,16)]
fig,ax=plt.subplots(figsize=(10,7),facecolor='#1c1c1c');ax.set_facecolor('#1c1c1c');ax.axis('off');ax.set(xlim=(-.9,3.6),ylim=(-.2,1.2))
ys=[np.linspace(.92,.08,n) for n in [10,32,16,1]]
for layer in range(3):
 for a in ys[layer]:
  for b in ys[layer+1]:ax.plot([layer,layer+1],[a,b],c='#459282',alpha=.10,lw=.45,zorder=1)
for layer,y in enumerate(ys):
 ax.scatter(np.full(len(y),layer),y,s=45 if layer==1 else 65 if layer==2 else 120,c='#459282' if layer in [1,2] else '#8fa0b5' if layer==0 else '#b68349',edgecolors='#e5e7eb',linewidths=.4,zorder=3)
features=['IoU','Log image residual','Center delta','Log width ratio','Log height ratio','Appearance cosine','Detection confidence','Previous confidence','Time gap','Log hit count']
for t,y in zip(features,ys[0]):ax.text(-.08,y,t,ha='right',va='center',color='white',fontsize=8)
for layer,t in enumerate(['10 inputs','32 ReLU units','16 ReLU units','1 logit']):ax.text(layer,-.06,t,ha='center',color='white',weight='bold')
ax.text(1.5,1.12,'Trained DS-Track appearance association MLP',ha='center',color='white',weight='bold',fontsize=15);ax.text(1.5,1.04,'897 trainable parameters | frozen ResNet-18 embedding similarity',ha='center',color='#b7c2c9',fontsize=10)
for ext in ['png','svg']:fig.savefig(plots/('trained_appearance_mlp.'+ext),dpi=200,facecolor=fig.get_facecolor(),bbox_inches='tight',pad_inches=.25)
plt.close(fig)
# Source scripts and configs.
src=D/'source_scripts';src.mkdir()
for p in (R/'src/v2').glob('*phase4_iteration2*.py'):shutil.copy2(p,src/p.name)
for p in (R/'src/v2').glob('drivescene_tracker_iteration2*.py'):shutil.copy2(p,src/p.name)
for p in (R/'configs/v2').glob('phase4_iteration2*.json'):shutil.copy2(p,D/p.name)
(D/'README.txt').write_text('Iteration2 research artifacts. Actual original screenshots cropped to PNG in chat; high-resolution redraws in planning graphics. Measured plots generated directly from source CSV/JSON; source tables preserved. Pilot/expanded model weights, pair labels, feature arrays, embeddings, all new dense depth/semantic/surface data, online tracks/events/costs and expanded state snapshots retained. All-mini cadence uses prior-exposed scenes and common annotated keyframes, not independent final holdout. Fresh development confirmation failed; holdout stays sealed.\\n')
for p in plots.glob('*.png'):
 with Image.open(p) as im:im.verify()
def mirror(groups,dest):
 assert not dest.exists();dest.mkdir();inv=[]
 for key,root in groups:
  target=dest/key;shutil.copytree(root,target)
  for p in sorted(root.rglob('*')):
   if p.is_file():
    rel=p.relative_to(root);h=sha(p);assert h==sha(target/rel);inv.append(dict(path=str(Path(key)/rel),source=str(p),bytes=p.stat().st_size,sha256=h))
  print('Mirror verified',key,len(inv),'files',flush=True)
 write(dest/'inventory.csv',inv);return inv
i=mirror([('pilot',P),('planning_graphics',G),('review',D)],W/'07_phase4_iteration2_pilot')
j=mirror([('new_cache',C),('new_appearance',Q),('expanded_training',E)],W/'08_phase4_iteration2_expanded')
dump(D/'archive_summary.json',dict(pilot_files=len(i),pilot_bytes=sum(x['bytes'] for x in i),expanded_files=len(j),expanded_bytes=sum(x['bytes'] for x in j),mirror_verified=True))
print('ITERATION2 ARCHIVES COMPLETE',len(i),sum(x['bytes'] for x in i),len(j),sum(x['bytes'] for x in j),flush=True)
