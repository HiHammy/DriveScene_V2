"""4P figures from actual saved tables and test frames; no inference."""
from pathlib import Path
import csv,json,collections,hashlib,shutil,time
import numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];V=R/'results/v2';O=V/'phase4p_review_graphics';O.mkdir(exist_ok=True);P=O/'plot_sources';P.mkdir(exist_ok=True);F=O/'plots';F.mkdir(exist_ok=True);J=O/'measured_examples';J.mkdir(exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def js(p):return json.loads(p.read_text())
def source(p,n):shutil.copy2(p,P/(n+p.suffix))
def save(fig,n):
 fig.tight_layout();fig.savefig(F/(n+'.png'),dpi=220);fig.savefig(F/(n+'.svg'));plt.close(fig)
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
blue='#547180';green='#459282';amber='#b68349';red='#b96d56'
t=V/'phase4p_training/comparison.csv';source(t,'training_comparison');rows=read(t)
for task,model,n in [('single','appearance','01_single_learning_curve'),('cross','cross_mlp','02_cross_learning_curve'),('handoff','handoff_mlp','03_handoff_learning_curve')]:
 a=[r for r in rows if r['task']==task and r['model']==model];write(P/(n+'_plotted.csv'),a);fig,ax=plt.subplots(figsize=(8.5,4.4))
 for k,c,label in [('development_auc',blue,'ROC AUC'),('development_ap',green,'Average precision'),('development_accuracy',amber,'Accuracy at 0.5')]:
  ax.plot([int(r['scenes']) for r in a],[100*float(r[k]) for r in a],'-o',c=c,label=label)
 ax.set(xlabel='Training scenes',ylabel='Development pair score (%)',title=task.capitalize()+' association: scaling');ax.set_xticks([int(r['scenes']) for r in a]);ax.legend(frameon=False);ax.grid(alpha=.2);save(fig,n)
for cohort in ['development','test']:
 p=V/('phase4p_online_'+cohort)/'single_comparison.csv';source(p,cohort+'_single_comparison');a=read(p);n=('04' if cohort=='development' else '05')+'_'+cohort+'_single_online'
 fig,ax=plt.subplots(figsize=(10,6));y=np.arange(len(a))
 for i,k in enumerate(['HOTA','idf1','mota']):
  ax.barh(y+(i-1)*.23,[100*float(r[k]) for r in a],.23,label=k.upper(),color=[green,blue,amber][i])
 ax.set(yticks=y,yticklabels=[r['variant'].replace('_',' ') for r in a],xlabel='Score (%)',title=cohort.capitalize()+' online single-camera tracking');ax.invert_yaxis();ax.legend(frameon=False);ax.grid(axis='x',alpha=.15);save(fig,n)
 p=V/('phase4p_online_'+cohort)/'cross_comparison.csv';source(p,cohort+'_cross_comparison');a=read(p)
 fig,ax=plt.subplots(figsize=(9,5));a=[r for r in a if r['variant'] in ['metric','metric_appearance','small_overlap','intermediate_overlap','large_overlap']];y=np.arange(len(a));ax.barh(y-.15,[100*float(r['shared_rate']) for r in a],.3,label='Shared identity rate',color=green);ax.barh(y+.15,[100*float(r['overlap_precision']) for r in a],.3,label='Verified link precision',color=blue)
 for i,r in enumerate(a):ax.text(102,i,'dup '+r['duplicates'],va='center',fontsize=9)
 ax.set(yticks=y,yticklabels=[r['variant'].replace('_',' ') for r in a],xlim=(0,120),xlabel='Percent',title=cohort.capitalize()+' cross-camera overlap');ax.invert_yaxis();ax.legend(frameon=False,loc='lower right');save(fig,('06' if cohort=='development' else '07')+'_'+cohort+'_overlap')
 a=read(p);a=[r for r in a if 'handoff' in r['variant'] or r['variant']=='large_overlap'];fig,ax=plt.subplots(figsize=(9,5));y=np.arange(len(a));ax.barh(y,[100*float(r['handoff_rate']) for r in a],color=green)
 for i,r in enumerate(a):ax.text(100*float(r['handoff_rate'])+1,i,r['handoff_correct']+'/'+r['handoff_opportunities']+'; dup '+r['duplicates'],va='center',fontsize=9)
 ax.set(yticks=y,yticklabels=[r['variant'].replace('_',' ') for r in a],xlim=(0,70),xlabel='Conditional handoff recovery (%)',title=cohort.capitalize()+' temporal handoff');ax.invert_yaxis();save(fig,('08' if cohort=='development' else '09')+'_'+cohort+'_handoff')
# actual scene-level outcomes and representative overlays from saved predictions; no inference
split=js(R/'configs/v2/phase4p_frozen_split.json');A=V/'phase4p_online_test';C=V/'phase4p_test_cache';data=Path('/home/michael/datasets/nuscenes_trainval')
scene=[]
for x in split['test']:
 s=x['name'];q=js(A/s/'summary.json');r=q['single'];scene.append(dict(scene=s,gt=r['ds_track_a']['metrics']['gt'],baseline=float(np.mean(r['ds_track_a']['hota']['HOTA'])),small=float(np.mean(r['small_full']['hota']['HOTA'])),large=float(np.mean(r['large_full']['hota']['HOTA']))))
write(P/'10_scene_hota_source.csv',scene);a=sorted(scene,key=lambda r:r['small']-r['baseline']);fig,ax=plt.subplots(figsize=(10,4.3));d=np.array([r['small']-r['baseline'] for r in a])*100;ax.bar(np.arange(len(d)),d,color=[green if x>=0 else red for x in d]);ax.axhline(0,c='#333333',lw=.8);ax.set(xlabel='46 test scenes sorted by HOTA difference',ylabel='Small full MLP minus DS-Track-A (pp)',title='Scene-level variability on the independent test');save(fig,'10_paired_scene_hota')
a=sorted([r for r in scene if r['gt']>=25],key=lambda r:r['small']);sel=[('poor',a[0]),('typical',a[len(a)//2]),('better',a[-1])];records=[]
for label,r in sel:
 s=r['scene'];fr=[r for r in read(C/s/'frames.csv') if r['camera']=='CAM_FRONT'];tr=read(A/s/'tracks.csv');ref=read(C/s/'references.csv')
 for ix in [0,len(fr)//2,len(fr)-1]:
  f=fr[ix];im=cv2.imread(str(data/f['image']));assert im is not None;h,w=im.shape[:2];pan=[]
  for name in ['ds_track_a','small_full','large_full']:
   b=im.copy()
   for rr in ref:
    if rr['camera']!='CAM_FRONT' or rr['frame']!=f['frame'] or rr['status']!='eligible':continue
    x1,y1,x2,y2=[int(float(rr[k])) for k in ['x1','y1','x2','y2']];cv2.rectangle(b,(x1,y1),(x2,y2),(220,160,60),2)
   for rr in tr:
    if rr['variant']!=name or rr['frame']!=f['frame']:continue
    x1,y1,x2,y2=[int(float(rr[k])) for k in ['x1','y1','x2','y2']];cv2.rectangle(b,(x1,y1),(x2,y2),(70,230,120),2);cv2.putText(b,rr['track_id'],(x1,max(20,y1-3)),cv2.FONT_HERSHEY_SIMPLEX,.6,(70,230,120),2)
   b=cv2.resize(b,(960,int(960*h/w)));cv2.rectangle(b,(0,0),(960,32),(25,35,40),-1);cv2.putText(b,name.replace('_',' '),(15,23),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),2);pan.append(b)
  out=J/f'{label}_{s}_{ix:02d}.jpg';assert cv2.imwrite(str(out),np.hstack(pan),[cv2.IMWRITE_JPEG_QUALITY,92]);records.append(dict(category=label,scene=s,frame=ix,source_image=f['image'],source_sha256=f['sha256'],file=out.name,**{k:r[k] for k in ['gt','baseline','small','large']}))
write(P/'representative_selection.csv',records)
# Duplicate example on large overlap; draw exact stored local boxes and global IDs.
for s in [r['scene'] for r in scene]:
 p=A/s/'global_ids.csv'
 if not p.exists():continue
 groups=collections.defaultdict(list)
 for r in read(p):
  if r['variant']=='large_overlap':groups[r['frame'],r['camera'],r['global_id']].append(r)
 dup=next(((k,z) for k,z in groups.items() if len(z)>1),None)
 if dup:
  (frame,cam,gid),z=dup;ids={r['local_id'] for r in z};f=next(r for r in read(C/s/'frames.csv') if r['frame']==frame and r['camera']==cam);im=cv2.imread(str(data/f['image']));assert im is not None
  for r in read(V/'phase4p_test_pairs'/s/'local_tracks.csv'):
   if r['frame']!=frame or r['camera']!=cam:continue
   x1,y1,x2,y2=[int(float(r[k])) for k in ['x1','y1','x2','y2']];color=(50,80,250) if r['local_id'] in ids else (120,180,120)
   cv2.rectangle(im,(x1,y1),(x2,y2),color,3);cv2.putText(im,('global '+gid+' / ' if r['local_id'] in ids else '')+'local '+r['local_id'],(x1,max(25,y1-4)),cv2.FONT_HERSHEY_SIMPLEX,.65,color,2)
  out=J/'duplicate_identity_example.jpg';assert cv2.imwrite(str(out),im);write(P/'duplicate_example_source.csv',[dict(scene=s,frame=frame,camera=cam,global_id=gid,local_ids=';'.join(sorted(ids)),source_image=f['image'],source_sha256=f['sha256'])]);break
print('4P review graphics',len(list(F.glob('*.png'))),'plots',len(list(J.glob('*.jpg'))),'actual images',flush=True)
