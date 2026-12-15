"""Cross-view and fresh-baseline evidence archive, including actual camera videos."""
from pathlib import Path
import csv,json,hashlib,collections,shutil
import numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from scipy.stats import rankdata
R=Path(__file__).resolve().parents[2];V=R/'results/v2';O=V/'phase4_iteration2_cross_view_learned';B=V/'phase4_iteration2_fresh_baselines';E=V/'phase4_iteration2_expanded';D=V/'phase4_iteration2_cross_view_review';D.mkdir(exist_ok=False)
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/09_phase4_iteration2_cross_view')
DATA=Path('/home/michael/datasets/nuscenes_trainval')
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
s=json.loads((O/'summary.json').read_text());b=json.loads((B/'summary.json').read_text());e=json.loads((E/'expanded_summary.json').read_text())
split=json.loads((R/'configs/v2/phase4_iteration2_crossview_split.json').read_text())
cohort={x['name']:k for k in ['train','development'] for x in split[k]}
assert not {x['log_token'] for x in split['train']}&{x['log_token'] for x in split['development']}
frames=read(O/'camera_frames.csv');assert len(frames)==962
for f in frames:assert sha(DATA/f['image'])==f['source_sha']
count=0
for p in sorted((O/'right_depth').glob('*.npz')):
 with np.load(p,allow_pickle=False) as z:assert z['depth'].shape==(900,1600) and np.isfinite(z['depth']).all()
 count+=1
 if count%160==0:print('Cross-view depth arrays verified',count,'/481',flush=True)
assert count==481
side=read(O/'right_detections.csv');emb=np.load(O/'right_embeddings.npy',allow_pickle=False)
assert len(side)==len(emb)==s['side_detections'] and emb.shape[1]==512 and np.allclose(np.linalg.norm(emb,axis=1),1,atol=1e-4)
local=read(O/'local_tracks.csv');lm={(x['scene'],x['frame'],x['camera'],x['local_id']):x for x in local};pairs=read(O/'scored_candidate_pairs.csv')
for r in pairs:
 a=lm[r['scene'],r['frame'],'CAM_FRONT',r['front_local_id']]['reference_id'];z=lm[r['scene'],r['frame'],'CAM_FRONT_RIGHT',r['right_local_id']]['reference_id']
 assert a==r['front_ref'] and z==r['right_ref'] and int(r['label'])==(-1 if not a or not z else int(a==z))
 assert cohort[r['scene']]==r['cohort']
dv=[r for r in pairs if r['cohort']=='development' and int(r['label'])>=0];y=np.array([int(r['label']) for r in dv]);p=np.array([float(r['learned_score']) for r in dv]);n=y.sum();auc=(rankdata(p)[y==1].sum()-n*(n+1)/2)/(n*(len(y)-n));assert abs(auc-s['pair_auc'])<1e-10
links=read(O/'links.csv');glob=read(O/'global_ids.csv')
for v,q in s['variants'].items():
 r=[x for x in links if x['variant']==v and x['accepted']=='1'];c=collections.Counter(int(x['label']) for x in r);assert (c[1],c[0],c[-1])==(q['same'],q['different'],q['unverified'])
 g=[x for x in glob if x['variant']==v];dups=sum(x-1 for x in collections.Counter((r['scene'],r['frame'],r['camera'],r['global_id']) for r in g).values() if x>1);assert dups==q['same_view_duplicates']
 z=collections.defaultdict(dict)
 for r in g:
  if r['reference_id']:z[r['scene'],r['frame'],r['reference_id']][r['camera']]=r['global_id']
 opp=[x for x in z.values() if len(x)==2];assert len(opp)==q['opportunities'] and sum(len(set(x.values()))==1 for x in opp)==q['shared']
for k,v in b.items():
 c=collections.Counter()
 for r in read(B/(k+'_events.csv')):
  if r.get('reference_id') and r.get('track_id'):c['tp']+=1
  elif r.get('reference_id'):c['fn']+=1
  elif r.get('ignored')=='1':c['ignored_predictions']+=1
  else:c['fp']+=1
  c['id_switches']+=int(r.get('id_switch',0) or 0);c['fragments']+=int(r.get('fragment',0) or 0)
 assert all(c[x]==v['aggregate'][x] for x in ['tp','fn','fp','ignored_predictions','id_switches','fragments'])
dump(D/'verification.json',dict(camera_source_hashes_verified=len(frames),right_depth_arrays=count,side_embeddings=len(emb),scored_candidate_labels_verified=len(pairs),pair_auc_recomputed=float(auc),link_metrics_reconstructed=True,fresh_baseline_packets=len(b),scope='Conditional projected-reference verification; no independent final holdout and no safety claims.'))
plots=D/'plots';plots.mkdir()
def save(fig,name):
 fig.tight_layout()
 for ext in ['png','svg']:fig.savefig(plots/(name+'.'+ext),dpi=200)
 plt.close(fig)
rr=[dict(variant=k,**v) for k,v in s['variants'].items()];write(plots/'crossview_source.csv',rr)
fig,aa=plt.subplots(1,2,figsize=(10,4.6));x=np.arange(len(rr));labels=['Metric','Metric+app','Learned .50','Learned .70','Two-hit']
for i,(key,label) in enumerate([('verified_precision','Verified pair precision (%)'),('shared','Shared ID / 45 opportunities (%)')]):
 vals=[100*(r[key] if i==0 else r[key]/r['opportunities']) for r in rr];ax=aa[i];bars=ax.bar(x,vals,color=['#547180','#547180','#459282','#459282','#459282']);ax.bar_label(bars,fmt='%.1f',padding=2,fontsize=9);ax.set(xticks=x,xticklabels=labels,ylabel=label,ylim=(0,112));ax.tick_params(axis='x',rotation=25);ax.grid(axis='y',alpha=.2)
fig.suptitle('Learned cross-view overlap association | 4 development scenes',fontweight='bold');save(fig,'cross_view_link_comparison')
fig,ax=plt.subplots(figsize=(8,4.4));hh=read(O/'training_history.csv');shutil.copy2(O/'training_history.csv',plots/'cross_view_loss_source.csv');ax.plot([int(r['epoch']) for r in hh],[float(r['train_loss']) for r in hh],c='#459282',lw=2);ax.set(xlabel='Epoch',ylabel='Weighted BCE',title='Cross-view MLP training loss (613 labeled pairs)');ax.grid(alpha=.2);save(fig,'cross_view_training_loss')
rr=[dict(variant=k,**v['aggregate']) for k,v in b.items()]+[dict(variant=k,**v['aggregate']) for k,v in e['fresh_development'].items()]
write(plots/'fresh_baselines_source.csv',rr);rr.sort(key=lambda r:r['HOTA'])
fig,ax=plt.subplots(figsize=(10,7));y=np.arange(len(rr));w=.33
for i,k in enumerate(['HOTA','idf1']):
 bars=ax.barh(y+(i-.5)*w,[100*r[k] for r in rr],w,label=k.upper(),color=['#547180','#459282'][i]);ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=8)
ax.set(yticks=y,yticklabels=[r['variant'] for r in rr],xlabel='Score (%)',xlim=(0,65),title='Fresh development: matched-input tracker comparison');ax.legend(frameon=False);ax.grid(axis='x',alpha=.2);save(fig,'fresh_baseline_comparison')
# Measured front/right clips with linked IDs, one video per development scene.
vis=D/'representative_videos';vis.mkdir();fm={(r['scene'],r['frame'],r['camera']):r for r in frames};track=collections.defaultdict(list)
for r in local:track[r['scene'],r['frame'],r['camera']].append(r)
ids={(r['scene'],r['frame'],r['camera'],r['local_id']):r['global_id'] for r in glob if r['variant']=='learned_070'}
chosen=[]
for lab in ['1','0','-1']:
 q=[r for r in links if r['variant']=='learned_070' and r['accepted']=='1' and r['label']==lab]
 if q:chosen.append(q[0])
def color(g):
 h=int(g)*67%180
 return tuple(map(int,cv2.cvtColor(np.uint8([[[h,150,225]]]),cv2.COLOR_HSV2BGR)[0,0]))
def draw(s,fr,focus=None):
 views=[]
 for cam,k in [('CAM_FRONT','front_local_id'),('CAM_FRONT_RIGHT','right_local_id')]:
  f=fm[s,fr,cam];im=cv2.imread(str(DATA/f['image']));assert im is not None
  for r in track[s,fr,cam]:
   g=ids[s,fr,cam,r['local_id']];c=color(g) if focus is None or r['local_id']==focus[k] else (150,150,150)
   x1,y1,x2,y2=map(lambda a:int(float(r[a])),['x1','y1','x2','y2']);cv2.rectangle(im,(x1,y1),(x2,y2),c,3);cv2.putText(im,'G'+g+' / L'+r['local_id'],(x1,max(20,y1-4)),cv2.FONT_HERSHEY_SIMPLEX,.65,c,2)
  im=cv2.resize(im,(800,450));q=np.zeros((490,800,3),np.uint8);q[40:]=im;cv2.putText(q,cam+' | '+s+' frame '+fr,(12,27),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1);views.append(q)
 return np.concatenate(views,axis=1)
for r in chosen:
 label={'1':'verified_same','0':'verified_different','-1':'unverified'}[r['label']];assert cv2.imwrite(str(vis/(label+'_'+r['scene']+'_'+r['frame']+'.jpg')),draw(r['scene'],r['frame'],r))
write(vis/'still_selection.csv',chosen)
vr=[]
for scene in split['development']:
 sname=scene['name'];fr=sorted({r['frame'] for r in frames if r['scene']==sname},key=int);p=vis/(sname+'_learned070.mp4');w=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'mp4v'),2,(1600,490));assert w.isOpened()
 for f in fr:w.write(draw(sname,f))
 w.release();c=cv2.VideoCapture(str(p));num=0
 while True:
  ok,_=c.read()
  if not ok:break
  num+=1
 c.release();assert num==len(fr);vr.append(dict(scene=sname,frames=num,filename=p.name,playback_fps=2))
write(vis/'video_manifest.csv',vr)
src=D/'source_scripts';src.mkdir()
for n in ['run_phase4_iteration2_cross_view_learned.py','run_phase4_iteration2_fresh_baselines.py','archive_phase4_iteration2_cross_view.py','verify_phase4_iteration2_fresh_metrics.py']:shutil.copy2(R/'src/v2'/n,src/n)
shutil.copy2(R/'configs/v2/phase4_iteration2_crossview_split.json',D/'phase4_iteration2_crossview_split.json')
(D/'README.txt').write_text('Learned front/front-right pilot, 8 training and 4 log-disjoint development scenes. Same-camera local trackers unchanged across linking variants. Reference labels used only offline; unverified links counted separately. Five actual matched-view handoffs; no general handoff or surround claim. Source-driven charts, full right depth arrays, embeddings, local states, candidate/link records and four development videos retained. Playback 2fps, not runtime.\\n')
assert not W.exists();W.mkdir();inv=[]
for tag,root in [('cross_view',O),('fresh_baselines',B),('review',D)]:
 shutil.copytree(root,W/tag)
 for p in sorted(root.rglob('*')):
  if p.is_file():
   rel=p.relative_to(root);h=sha(p);assert h==sha(W/tag/rel);inv.append(dict(path=str(Path(tag)/rel),source=str(p),bytes=p.stat().st_size,sha256=h))
 print('Cross-view mirror verified',tag,len(inv),'files',flush=True)
write(W/'inventory.csv',inv)
dump(D/'archive_summary.json',dict(files=len(inv),bytes=sum(x['bytes'] for x in inv),mirror_verified=True))
print('CROSS VIEW ARCHIVE COMPLETE',len(inv),sum(x['bytes'] for x in inv),flush=True)
