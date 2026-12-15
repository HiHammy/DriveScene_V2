"""Archive Phase 4 iteration 3; source-driven plots, representative video, hash manifests."""
from pathlib import Path
import csv,json,collections,hashlib,shutil,time,subprocess
import numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';D=Path('/home/michael/datasets/nuscenes_trainval');W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/11_phase4_iteration3_final')
A=V/'phase4_iteration3_review';A.mkdir(exist_ok=False)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 if not rows:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,x):p.write_text(json.dumps(x,indent=2,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4194304),b''):h.update(b)
 return h.hexdigest()
def group(rows):
 g=collections.defaultdict(list)
 for r in rows:g[r['scene'],r['frame']].append(r)
 return g
I=V/'phase4_iteration3_final_holdout_cache';T=V/'phase4_iteration3_final_holdout';B=V/'phase4_iteration3_final_baselines';Q=V/'phase4_iteration3_verification';U=V/'phase4_iteration3_runtime';H=V/'phase4_crossview_handoff_pilot'
verification=json.loads((Q/'summary.json').read_text());assert verification['scene_variant_packets']==120
metrics=read(Q/'verified_comparison.csv');runtime=json.loads((U/'summary.json').read_text());cross=json.loads((V/'phase4_crossview_confirmation/summary.json').read_text());handoff=json.loads((H/'summary.json').read_text())
P=A/'plots';P.mkdir()
def save(fig,name):
 fig.tight_layout()
 for ext in ['png','svg']:fig.savefig(P/(name+'.'+ext),dpi=210)
 plt.close(fig)
name={'classical_raw':'DS-C (raw)','classical_filtered':'DS-C (filtered)','gmc_appearance_raw':'DS-Track-A','bytetrack_4_high040':'ByteTrack','ocsort':'OC-SORT','botsort_resnet_gmc':'BoT-SORT'}
order=['bytetrack_4_high040','ocsort','botsort_resnet_gmc','classical_filtered','classical_raw','gmc_appearance_raw'];by={r['variant']:r for r in metrics}
write(P/'final_comparison_source.csv',metrics)
fig,ax=plt.subplots(figsize=(10.5,5));x=np.arange(len(order));w=.24
for i,(key,col) in enumerate([('HOTA','#547180'),('idf1','#459282'),('mota','#b68349')]):
 vals=[float(by[k][key])*100 for k in order];bars=ax.bar(x+(i-1)*w,vals,w,label=key.upper(),color=col);ax.bar_label(bars,fmt='%.1f',padding=2,fontsize=8)
ax.set(xticks=x,xticklabels=[name[k] for k in order],ylabel='Score (%)',ylim=(0,55));ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);ax.set_title('Final reserved-scene benchmark | 803 frames',fontweight='bold');save(fig,'01_final_tracking_comparison')
rrows=[dict(stage=k,**v) for k,v in runtime['metrics'].items()];write(P/'runtime_source.csv',rrows)
fig,ax=plt.subplots(figsize=(9,4.8));rrows=[r for r in rrows if r['stage']!='total_ms'];labels=[r['stage'].replace('_ms','').replace('_',' ') for r in rrows];vals=[r['mean'] for r in rrows];bars=ax.barh(labels,vals,color='#547180');ax.bar_label(bars,fmt='%.2f ms',padding=4);ax.set(xlabel='Mean latency (ms)',xlim=(0,35));ax.grid(axis='x',alpha=.2);ax.set_title('RTX 2080 SUPER | 366 frame measurements',fontweight='bold');save(fig,'02_runtime_breakdown')
scene=read(Q/'scene_metrics.csv');sby={(r['variant'],r['scene']):r for r in scene};ss=list(dict.fromkeys(r['scene'] for r in scene))
paired=[dict(scene=s,ds_track_a=float(sby['gmc_appearance_raw',s]['HOTA']),botsort=float(sby['botsort_resnet_gmc',s]['HOTA']),delta=float(sby['gmc_appearance_raw',s]['HOTA'])-float(sby['botsort_resnet_gmc',s]['HOTA'])) for s in ss];write(P/'paired_hota_source.csv',paired)
fig,ax=plt.subplots(figsize=(9,6));p=sorted(paired,key=lambda r:r['delta']);ax.barh([r['scene'] for r in p],[100*r['delta'] for r in p],color=['#459282' if r['delta']>=0 else '#b96d56' for r in p]);ax.axvline(0,c='#475569');ax.set(xlabel='HOTA difference (percentage points)');ax.grid(axis='x',alpha=.2);ax.set_title('DS-Track-A minus BoT-SORT by final holdout scene',fontweight='bold');save(fig,'03_paired_hota')
cr=[]
for k,v in cross['variants'].items():cr.append(dict(variant=k,shared=v['shared'],opportunities=v['opportunities'],verified_same=v['same'],verified_different=v['different']))
write(P/'crossview_source.csv',cr)
fig,ax=plt.subplots(figsize=(8.5,4.6));vals=[100*r['shared']/r['opportunities'] for r in cr];bars=ax.bar(range(len(cr)),vals,color='#459282');ax.bar_label(bars,fmt='%.1f%%',padding=4);ax.set(xticks=range(len(cr)),xticklabels=[r['variant'].replace('_',' ') for r in cr],ylabel='Shared ID rate (%)',ylim=(0,110));ax.grid(axis='y',alpha=.2);ax.set_title('Independent two-camera overlap confirmation',fontweight='bold');save(fig,'04_crossview_overlap')
hr=[dict(variant=k,cohort=c,**v) for k,d in handoff['variants'].items() for c,v in d.items()];write(P/'handoff_source.csv',hr)
h=[r for r in hr if r['cohort']=='confirmation'];fig,ax=plt.subplots(figsize=(9,4.8));bars=ax.barh([r['variant'].replace('_',' ') for r in h],[r['handoff_correct'] for r in h],color='#547180');ax.bar_label(bars,padding=3);ax.set(xlabel='Correct handoffs out of 8 opportunities',xlim=(0,8.8));ax.grid(axis='x',alpha=.2);ax.set_title('Exploratory temporal handoff | not independent',fontweight='bold');save(fig,'05_handoff')
# Class and failure status breakdown, actual saved matching events; not causal ground truth.
refs=group(read(I/'references.csv'));frames=read(I/'frames.csv');classes=collections.defaultdict(collections.Counter)
for v,root in [('gmc_appearance_raw',T),('classical_filtered',T),('botsort_resnet_gmc',B)]:
 tracks=group(read(root/(v+'_tracks.csv')))
 for k,rr in refs.items():
  for r in rr:
   if r['status']=='eligible':classes[v,int(r['class_id'])]['eligible']+=1
 for r in read(root/(v+'_events.csv')):
  k=r['scene'],r['frame'];rid=r['reference_id'];tid=r['track_id']
  if rid:
   matches=[a for a in refs[k] if a['instance_id']==rid];assert len(matches)==1;cl=int(matches[0]['class_id']);classes[v,cl]['matched' if tid else 'missed']+=1;classes[v,cl]['switches']+=int(r['id_switch'] or 0)
  elif tid:
   matches=[a for a in tracks[k] if a['track_id']==tid];assert len(matches)==1;cl=int(matches[0]['class_id']);classes[v,cl]['ignored' if r.get('ignored')=='1' else 'unmatched']+=1
rows=[]
for (v,c),z in sorted(classes.items()):
 assert z['matched']+z['missed']==z['eligible']
 rows.append(dict(variant=v,class_id=c,**{k:z[k] for k in ['eligible','matched','missed','switches','unmatched','ignored']},recall=z['matched']/z['eligible'] if z['eligible'] else ''))
write(A/'class_failure_breakdown.csv',rows)
# Representative scenes selected post hoc by candidate HOTA rank, support >=25.
eligible=[s for s in ss if float(sby['gmc_appearance_raw',s]['gt'])>=25];eligible.sort(key=lambda s:float(sby['gmc_appearance_raw',s]['HOTA']));chosen=[('better',eligible[-1]),('typical',eligible[len(eligible)//2]),('poor',eligible[0])]
M=A/'representative_videos';M.mkdir();tracks=[group(read(root/(v+'_tracks.csv'))) for v,root in [('classical_filtered',T),('botsort_resnet_gmc',B),('gmc_appearance_raw',T)]];selection=[]
for category,s in chosen:
 ff=[f for f in frames if f['scene']==s];writer=cv2.VideoWriter(str(M/(category+'_'+s+'.mp4')),cv2.VideoWriter_fourcc(*'mp4v'),2,(1920,400));assert writer.isOpened()
 for idx,f in enumerate(ff):
  k=s,f['frame'];im=cv2.imread(str(D/f['image']));assert im is not None;panels=[]
  for label,g in zip(['DS-Track-C','BoT-SORT','DS-Track-A'],tracks):
   q=im.copy()
   for b in refs[k]:
    if b['status']!='eligible':continue
    x1,y1,x2,y2=[int(float(b[a])) for a in ['x1','y1','x2','y2']];cv2.rectangle(q,(x1,y1),(x2,y2),(180,145,80),2)
   for b in g[k]:
    x1,y1,x2,y2=[int(float(b[a])) for a in ['x1','y1','x2','y2']];cv2.rectangle(q,(x1,y1),(x2,y2),(75,210,110),3);cv2.putText(q,'ID '+b['track_id'],(x1,max(18,y1-4)),cv2.FONT_HERSHEY_SIMPLEX,.65,(75,210,110),2)
   q=cv2.resize(q,(640,360));canvas=np.zeros((400,640,3),np.uint8);canvas[40:]=q;cv2.putText(canvas,f'{label} | {s} frame {idx}',(10,26),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1);panels.append(canvas)
  pic=np.concatenate(panels,axis=1);writer.write(pic)
  if idx in [0,len(ff)//2,len(ff)-1]:assert cv2.imwrite(str(M/(category+'_'+s+'_'+str(idx)+'.jpg')),pic)
 writer.release();cap=cv2.VideoCapture(str(M/(category+'_'+s+'.mp4')));n=0
 while True:
  ok,_=cap.read()
  if not ok:break
  n+=1
 cap.release();assert n==len(ff)
 selection.append(dict(category=category,scene=s,frames=n,candidate_hota=float(sby['gmc_appearance_raw',s]['HOTA']),classical_hota=float(sby['classical_filtered',s]['HOTA']),botsort_hota=float(sby['botsort_resnet_gmc',s]['HOTA']),eligible_refs=int(float(sby['gmc_appearance_raw',s]['gt']))))
write(M/'selection.csv',selection)
for p in A.rglob('*.png'):
 with Image.open(p) as im:im.verify()
for p in A.rglob('*.jpg'):
 with Image.open(p) as im:im.verify()
# Frozen selected modules and exact configs; all original code remains in git.
S=A/'source_scripts';S.mkdir();C=A/'configs';C.mkdir()
for p in list((R/'src/v2').glob('*phase4*.py'))+list((R/'src/v2').glob('drivescene_tracker*.py')):shutil.copy2(p,S/p.name)
for p in (R/'configs/v2').glob('phase4*'):shutil.copy2(p,C/p.name)
# Reference model provenance: shared upstream weights not duplicated.
weights=[Path('/home/michael/.cache/torch/hub/checkpoints/resnet18-f37072fd.pth'),Path(json.loads((R/'configs/v2/phase4_detector_smoke.json').read_text())['model']),Path('/home/michael/DriveScene/models/v2/phase2_metric_depth_head_finetune_run2/epoch1_range_balanced.pth'),Path('/home/michael/DriveScene/models/v2/segformer_b2_8k_recovered_20261214_best.pt'),V/'phase4_iteration2_cross_view_learned/cross_view_mlp.pt']
write(A/'model_weight_provenance.csv',[dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size) for p in weights])
(A/'README.txt').write_text('Phase 4 iteration 3 evidence; all selected tracking and association results are frozen. DS-Track-A = our classical image-space filter with background motion compensation and frozen ResNet18 appearance similarity, raw boxes; DS-Track-X is a proposed working name for independently validated learned two-camera overlap scorer, not full surround or handoff. The previous single-camera final holdout and fresh 803-frame holdout are consumed; no retuning. Handoff exploratory only. All results use approximate projected reference and conditional matching; no production or official nuScenes tracking claim. Runtime measured separately on 122 fixed frames x3; no Phase1-3 processing or rendering. Videos are real measured overlays, 2fps playback, post-hoc selection. Source data saved alongside plots. Original source RGB and shared checkpoints remain at referenced paths. Windows mirror is local, not off-device backup.\n')
print('Review plots, source tables, class failure audit and three videos verified',selection,flush=True)
folders=['phase4_crossview_confirmation_cache','phase4_crossview_confirmation_appearance','phase4_crossview_confirmation','phase4_gmc_development','phase4_gmc_confirmation','phase4_ranking_development','phase4_iteration3_final_holdout_cache','phase4_iteration3_final_holdout','phase4_iteration3_final_baselines','phase4_crossview_handoff_pilot','phase4_iteration3_verification','phase4_iteration3_runtime','phase4_iteration3_review']
W.mkdir(exist_ok=False);inventory=[]
for i,n in enumerate(folders):
 src=V/n;dst=W/n;assert (src/'summary.json').exists() or n in ['phase4_crossview_confirmation_appearance','phase4_iteration3_review']
 shutil.copytree(src,dst)
 for p in sorted(src.rglob('*')):
  if p.is_file():
   rel=p.relative_to(src);h=sha(p);assert sha(dst/rel)==h
   inventory.append(dict(path=str(Path(n)/rel),source=str(p),bytes=p.stat().st_size,sha256=h))
 print('Verified mirror',i+1,'/',len(folders),n,'total files',len(inventory),flush=True)
write(W/'inventory.csv',inventory);write(A/'archive_inventory.csv',inventory)
summary=dict(files=len(inventory),bytes=sum(r['bytes'] for r in inventory),folders=folders,verified=True,videos=selection,scope='New iteration3 evidence only, not prior archives or original dataset. Every inventoried file hash compared against WSL. Manifest added after inventory.')
dump(W/'archive_summary.json',summary);dump(A/'archive_summary.json',summary)
print('ARCHIVE COMPLETE',json.dumps(summary),flush=True)
