"""Phase5 closeout figures, source tables, and measured camera/BEV examples.
All quantitative figures consume persisted raw tables. No model tuning.
"""
from pathlib import Path
import csv,json,collections,shutil,hashlib
import numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];V=R/'results/v2';T=V/'phase5_actor_test';A=V/'phase5_final_audit';M=V/'phase5_learned_models';D=V/'phase5_actor_development';E=V/'phase5_extent_and_recovery_dev';B=V/'phase5_bev_test';K=V/'phase5_test_cache'
O=V/'phase5_review_graphics';O.mkdir(exist_ok=False)
for n in ['plots','plot_sources','measured_examples','videos','equations','source_scripts']: (O/n).mkdir()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':150,'savefig.dpi':180})
blue='#247BA0';green='#2A9D8F';orange='#E9A03B';purple='#835D9E';red='#C9534F';gray='#777777'
catalog=[]
def save(fig,name,rows,description):
 write(O/'plot_sources'/f'{name}.csv',rows)
 fig.tight_layout();fig.savefig(O/'plots'/f'{name}.png',bbox_inches='tight');fig.savefig(O/'plots'/f'{name}.svg',bbox_inches='tight');plt.close(fig)
 catalog.append(dict(figure=name,source=f'plot_sources/{name}.csv',description=description))
labels=['Natural','0.5 s','1 s','2 s','3 s'];gaps=[0,1,2,4,6]
for root,dev in [(D,True),(A,False)]:
 rr=read(root/('comparison.csv' if dev else 'verified_comparison.csv'));rs=[]
 vv=['ttl_10','ttl_20','adaptive_smooth'] if dev else ['ttl_10','ttl_20','learned_selected']
 fig,ax=plt.subplots(figsize=(8,4))
 for v,c,l in zip(vv,[gray,blue,green],['Fixed 1 s','Fixed 2 s','Adaptive smoothing' if dev else 'Selected MLP']):
  a=[next(r for r in rr if r['gap_frames']==str(g) and r['variant']==v) for g in gaps]
  yy=[100*float(r['supported_coverage']) for r in a];ax.plot(labels,yy,'o-',label=l,color=c);rs+=a
 ax.set(ylim=(0,105),ylabel='Supported gap coverage (%)',xlabel='Nominal observation outage',title=('Development' if dev else 'Held-out test')+' — supported actor gaps');ax.legend(frameon=False);ax.grid(alpha=.2)
 save(fig,('01_dev' if dev else '02_test')+'_gap_coverage',rs,'Paired scenarios; supported projected references, not dense actor existence truth.')
r=read(M/'comparison.csv');fig,ax=plt.subplots(figsize=(7.5,4.5))
for model,c in [('logistic',gray),('mlp',green),('gru',purple)]:
 a=[x for x in r if x['model']==model];ax.plot([100*float(x['unsupported_reduction']) for x in a],[100*float(x['retention']) for x in a],'o-',color=c,label=model.upper())
ax.axhline(90,color=red,ls='--');ax.axvline(20,color=red,ls='--');ax.set(xlabel='Unsupported/unanchored reduction (%)',ylabel='Supported emission retention (%)',title='Development threshold trade-off');ax.legend(frameon=False);ax.grid(alpha=.2)
save(fig,'03_learning_gate_tradeoff',r,'Model and threshold chosen on development only; dashed lines are frozen gates.')
r=[];fig,axs=plt.subplots(1,3,figsize=(12,3.6),sharey=True)
for model,ax in zip(['logistic','mlp','gru'],axs):
 a=read(M/f'{model}_history.csv');r.extend([dict(model=model,**x) for x in a]);ax.plot([int(x['epoch']) for x in a],[float(x['train_bce']) for x in a],label='Fit',color=blue);ax.plot([int(x['epoch']) for x in a],[float(x['internal_validation_bce']) for x in a],label='Internal validation',color=orange);ax.set(title=model.upper(),xlabel='Epoch');ax.grid(alpha=.2)
axs[0].set_ylabel('Weighted BCE');axs[0].legend(frameon=False,fontsize=8)
save(fig,'04_learning_curves',r,'Log-disjoint fit/internal validation; checkpoint minimum validation BCE.')
q=json.loads((T/'summary.json').read_text());r=[]
for metric,k,ci,gate in [('Retention','test_retention','retention_ci95',.9),('Reduction','test_unsupported_reduction','unsupported_reduction_ci95',.2)]:
 r.append(dict(metric=metric,estimate=q[k],low=q[ci][0],high=q[ci][1],gate=gate))
fig,axs=plt.subplots(1,2,figsize=(8,3.7))
for x,ax in zip(r,axs):
 v=x['estimate'];ax.errorbar([0],[100*v],yerr=[[100*(v-x['low'])],[100*(x['high']-v)]],fmt='o',color=green,capsize=7,ms=8);ax.axhline(100*x['gate'],color=red,ls='--',label='Gate');ax.set(xticks=[],xlim=(-.8,.8),ylim=(0,105),title=x['metric'],ylabel='Percent');ax.legend(frameon=False)
save(fig,'05_test_gates_and_uncertainty',r,'Five-log paired bootstrap: both intervals cross the thresholds.')
r=read(A/'verified_comparison.csv');r=[x for x in r if x['gap_frames']=='all'];fig,ax=plt.subplots(figsize=(8,4.5));vv=['ttl_10','ttl_20','learned_selected'];x=np.arange(3);a=[next(z for z in r if z['variant']==v) for v in vv];bottom=np.zeros(3)
for k,l,c in [('supported_emitted','Supported',green),('out_of_projection_emitted','Outside projection',orange),('annotation_absent_emitted','Annotation absent',red),('unanchored_hypotheses','Unanchored',gray)]:
 y=np.array([int(z[k]) for z in a]);ax.bar(x,y,bottom=bottom,label=l,color=c);bottom+=y
ax.set(xticks=x,xticklabels=['Fixed 1 s','Fixed 2 s','MLP'],ylabel='Hypothesis emissions',title='Held-out test — retained hypothesis composition');ax.legend(frameon=False,fontsize=9)
save(fig,'06_test_hypothesis_composition',a,'Annotation absent/unanchored are unsupported, not verified false positives.')
for root,lab,file in [(E,'development','reacquisition_summary.csv'),(A,'test','delayed_recovery.csv')]:
 rr=read(root/file);r=[x for x in rr if x.get('resumed_delay_frames',x.get('delay_frames'))=='3'];fig,ax=plt.subplots(figsize=(8,4));x=np.arange(len(r));ax.bar(x-.18,[100*int(z['matched'])/max(int(z['n']),1) for z in r],width=.36,color=blue,label='Recovered detection');ax.bar(x+.18,[100*int(z['same_id'])/max(int(z['n']),1) for z in r],width=.36,color=green,label='Same original ID');ax.set(xticks=x,xticklabels=[f"{int(z['gap_frames'])/2:g} s" for z in r],ylim=(0,105),ylabel='Percent of eligible endpoints',xlabel='Nominal outage',title=lab.title()+' — four resumed frames');ax.legend(frameon=False)
 save(fig,('07_dev' if lab=='development' else '08_test')+'_delayed_recovery',r,'Full four-frame follow-up only; frozen DS-A, not an MLP reassociation gain.')
r=read(E/'extent_class_summary.csv');fig,ax=plt.subplots(figsize=(8,4));x=np.arange(len(r));ax.bar(x-.17,[float(z['median_width_proxy_m']) for z in r],.34,label='Image-plane width',color=blue);ax.bar(x+.17,[float(z['median_height_proxy_m']) for z in r],.34,label='Image-plane height',color=orange);cls={0:'Ped',1:'Bike',2:'Car',3:'Moto',5:'Bus',7:'Truck'};ax.set(xticks=x,xticklabels=[cls[int(z['class_id'])] for z in r],ylabel='Median proxy (m)',title='Development — image-plane span, not physical dimensions');ax.legend(frameon=False)
save(fig,'09_extent_proxy',r,'Width and height are projected spans at predicted surface depth, not true dimensions.')
q=json.loads((A/'summary.json').read_text());r=[dict(layer=k,**v) for k,v in q['grid_layers'].items()];fig,ax=plt.subplots(figsize=(7,4));bottom=np.zeros(2)
for key,l,c in [('reference_occupied','Ref occupied',green),('reference_free','Ref free',red),('reference_unknown','Ref unknown',gray)]:
 y=np.array([100*z[key]/z['cells'] for z in r]);ax.bar([0,1],y,bottom=bottom,label=l,color=c);bottom+=y
ax.set(xticks=[0,1],xticklabels=['Observed points','Memory hypotheses'],ylabel='Share of layer cells (%)',ylim=(0,105),title='Test BEV point layers vs sparse reference');ax.legend(frameon=False)
save(fig,'10_bev_layer_support',r,'No reference UNKNOWN treated as negative; hypotheses do not alter occupancy.')
r=read(A/'verified_actor_scene_metrics.csv');scene=[]
for s in sorted({z['scene'] for z in r}):
 a=[z for z in r if z['scene']==s and z['variant']=='ttl_20'];b=[z for z in r if z['scene']==s and z['variant']=='learned_selected'];s0=sum(int(z['supported_emitted']) for z in a);s1=sum(int(z['supported_emitted']) for z in b);u0=sum(int(z['annotation_absent_emitted'])+int(z['unanchored_hypotheses']) for z in a);u1=sum(int(z['annotation_absent_emitted'])+int(z['unanchored_hypotheses']) for z in b);scene.append(dict(scene=s,base_supported=s0,learned_supported=s1,base_unsupported=u0,learned_unsupported=u1,retention=s1/s0 if s0 else '',reduction=1-u1/u0 if u0 else ''))
fig,ax=plt.subplots(figsize=(9,4))
a=[z for z in scene if z['retention']!='' and z['reduction']!=''];ax.scatter([100*z['reduction'] for z in a],[100*z['retention'] for z in a],s=35,color=blue,alpha=.8);ax.axhline(90,color=red,ls='--');ax.axvline(20,color=red,ls='--');ax.set(xlabel='Unsupported reduction (%)',ylabel='Supported retention (%)',title='Held-out scene-level variation');ax.grid(alpha=.2)
save(fig,'11_scene_variation',scene,'Scene points descriptive; clustered confidence intervals use logs.')
# Curate scene examples by held-out retention, with sufficient support, not cherry-picked superiority.
eligible=sorted([z for z in scene if z['base_supported']>=15 and z['retention']!=''],key=lambda z:z['retention'])
picked=[('poor',eligible[0]),('typical',eligible[len(eligible)//2]),('better',eligible[-1])]
def text(im,s,xy,color=(255,255,255),scale=.53):cv2.putText(im,s,xy,cv2.FONT_HERSHEY_SIMPLEX,scale,color,1,cv2.LINE_AA)
manifest=[]
for label,z in picked:
 name=z['scene'];f=read(K/name/'frames.csv');rows=read(T/name/'actors_gap0.csv');by=collections.defaultdict(list)
 for row in rows:
  if row['variant']=='learned_selected':by[int(row['frame'])].append(row)
 size=(1440,690);out=O/'videos'/f'{label}_{name}.mp4';video=cv2.VideoWriter(str(out),cv2.VideoWriter_fourcc(*'mp4v'),2,size);assert video.isOpened()
 for i,fr in enumerate(f):
  im=cv2.imread(str(Path('/home/michael/datasets/nuscenes_trainval')/fr['image']));assert im is not None
  # Read original image, draw only observed current boxes; hypotheses shown in BEV.
  cam=cv2.resize(im,(1040,640));sx=1040/int(fr['width']);sy=640/int(fr['height'])
  for row in by[i]:
   if row['status']!='observed':continue
   bb=json.loads(row['last_box']);x1,y1,x2,y2=map(int,[bb[0]*sx,bb[1]*sy,bb[2]*sx,bb[3]*sy]);cv2.rectangle(cam,(x1,y1),(x2,y2),(240,200,60),2);text(cam,'ID '+row['id'],(x1,max(15,y1-4)),(240,200,60))
  with np.load(B/name/f'{i:03d}.npz') as zz:
   st=zz['state'];a=zz['observed_actor_point_count'];h=zz['hypothesis_point_count'];bev=np.full((*st.shape,3),40,np.uint8);bev[st==1]=(80,160,80);bev[st==2]=(0,160,240);bev[a>0]=(240,200,60);bev[h>0]=(230,80,220)
   # +x up, +y left: flip both axes.
   bev=cv2.resize(np.flipud(np.fliplr(bev)),(400,640),interpolation=cv2.INTER_NEAREST)
  for yy in range(0,640,40):cv2.line(bev,(0,yy),(399,yy),(75,75,75),1)
  for xx in range(0,400,40):cv2.line(bev,(xx,0),(xx,639),(75,75,75),1)
  canvas=np.zeros((690,1440,3),np.uint8)+24;canvas[50:,:1040]=cam;canvas[50:,1040:]=bev
  text(canvas,f'{name} | frame {i:02d} | natural observations | {label} retention cohort',(12,19),scale=.57);text(canvas,'Current box/point',(12,40),(240,200,60));text(canvas,'Memory hypothesis',(220,40),(230,80,220));text(canvas,'Free evidence',(445,40),(80,160,80));text(canvas,'Occupied evidence',(625,40),(0,160,240));text(canvas,'Unknown: gray',(850,40));text(canvas,'BEV 80 m forward, 50 m wide',(1045,40))
  video.write(canvas)
  if i in [0,len(f)//2,len(f)-1]:
   p=O/'measured_examples'/f'{label}_{name}_{i:03d}.jpg';cv2.imwrite(str(p),canvas);manifest.append(dict(file=str(p.relative_to(O)),scene=name,frame=i,source_image=fr['image'],source_image_sha=fr['sha256'],actor_rows=f'phase5_actor_test/{name}/actors_gap0.csv',grid=f'phase5_bev_test/{name}/{i:03d}.npz',selection='scene retention cohort across all paired scenarios; natural-gap display',sha256=sha(p)))
 video.release();cap=cv2.VideoCapture(str(out));count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));cap.release();assert count==len(f)
 manifest.append(dict(file=str(out.relative_to(O)),scene=name,frame='all',source_image='see frame manifest',source_image_sha='',actor_rows=f'phase5_actor_test/{name}/actors_gap0.csv',grid=f'phase5_bev_test/{name}/*.npz',selection=f'{label} retention; {count} frames; 2 fps playback, not throughput',sha256=sha(out)))
write(O/'measured_examples_index.csv',manifest);write(O/'plot_index.csv',catalog);write(O/'selected_scenes.csv',[dict(label=l,**z) for l,z in picked])
for p in sorted((R/'src/v2').glob('*phase5*.py')):shutil.copy2(p,O/'source_scripts'/p.name)
# Preserve original 75 measured stills as-is in evidence, not duplicate in review graphics.
dump=lambda p,x:p.write_text(json.dumps(x,indent=2)+'\n')
dump(O/'summary.json',dict(plots=len(catalog),measured_stills=sum(x['file'].endswith('.jpg') for x in manifest),videos=3,original_test_stills=len(list(B.glob('scene-*/*.jpg'))),scope='Saved raw source tables for every graph; actual image+BEV overlays, source hashes; 2 FPS playback only. Reviewed examples selected by support retention, not absolute quality. No new model tuning.'))
print('REVIEW COMPLETE', (O/'summary.json').read_text(),flush=True)
