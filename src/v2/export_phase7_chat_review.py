from pathlib import Path
import csv,json,hashlib,shutil,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2]; V=R/'results/v2'; A=R/'docs/V2/artifacts/phase7'; B=R/'docs/V2/artifacts/phase67_scaling'
S=V/'phase7_chat_review_20261216'; W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
assert not W.exists() and not S.exists()
for folder in ['figures','equations','plot_sources','camera_originals','camera_overlays','tables','source_inputs']:
 (S/folder).mkdir(parents=True,exist_ok=True)
teal='#087f83'; blue='#477caf'; gray='#8492a2'; gold='#d99837'; dark='#17273a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':dark,'axes.titlecolor':dark,'figure.facecolor':'white','savefig.facecolor':'white','mathtext.fontset':'stix','svg.fonttype':'path'})
assets=[]
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,r):
 assert r
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def save(f,id,title,src,kind='measured',folder='figures'):
 f.savefig(S/folder/(id+'.png'),dpi=240,bbox_inches='tight',pad_inches=.16)
 f.savefig(S/folder/(id+'.svg'),bbox_inches='tight',pad_inches=.16);plt.close(f)
 assets.append(dict(id=id,title=title,kind=kind,path=f'{folder}/{id}.png',source=src))
def source(p):shutil.copy2(p,S/'source_inputs'/p.name);return p.name
def val(r,key):return float(r[key])
def select(rows,methods,h=3,group='all'):
 return [next(r for r in rows if r['method']==m and float(r['horizon_s'])==h and r['group']==group) for m in methods]
def bar(id,title,rows,keys,labels=None):
 write(S/'plot_sources'/f'{id}.csv',rows)
 n=len(rows);f,ax=plt.subplots(figsize=(max(7,n*1.08),4.1));x=np.arange(n);w=.75/len(keys)
 for j,(k,l) in enumerate(keys):ax.bar(x+(j-(len(keys)-1)/2)*w,[val(r,k) for r in rows],w,label=l,color=[teal,blue,gold][j])
 ax.set_xticks(x,labels or [r['method'] for r in rows],rotation=23 if n>5 else 0,ha='right' if n>5 else 'center');ax.set_ylabel('Error (m)');ax.set_title(title,loc='left',fontweight='bold');ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True);ax.legend(frameon=False);f.tight_layout();save(f,id,title,f'plot_sources/{id}.csv')
def concept(id,title,labels):
 f,ax=plt.subplots(figsize=(10,2.1));ax.set_xlim(0,len(labels));ax.set_ylim(0,1);ax.axis('off')
 for j,l in enumerate(labels):
  ax.add_patch(FancyBboxPatch((j+.07,.24),.86,.52,boxstyle='round,pad=.03',fc='#e9f4f4' if j==len(labels)-1 else '#f0f3f7',ec=teal if j==len(labels)-1 else gray))
  ax.text(j+.5,.50,l,ha='center',va='center',fontsize=10,color=dark)
  if j<len(labels)-1:ax.annotate('',xy=(j+1.07,.5),xytext=(j+.93,.5),arrowprops={'arrowstyle':'->','color':gray})
 ax.set_title(title,loc='left',fontweight='bold');save(f,id,title,'Conceptual design; not measured','conceptual')
# Conceptual road and future points, as presented in chat.
f,ax=plt.subplots(figsize=(5,5));ax.set_xlim(-4,4);ax.set_ylim(-1,14);ax.set_aspect('equal');ax.axis('off');ax.add_patch(Rectangle((-3.8,-1),7.6,15,fc='#374151'))
for x in [-1.25,1.25]:ax.plot([x,x],[-1,14],'--',color='white',alpha=.6)
for j,y in enumerate([0,2,4,6,8,10,12]):
 c=blue if j==0 else gray if j<3 else teal
 ax.add_patch(Rectangle((-.65,y-.45),1.3,.9,fc=c,ec='white',alpha=1 if j in (0,3) else .52,ls='--' if j>3 else '-'))
 ax.text(.9,y,'Ego' if j==0 else 'Past' if j<3 else 'Current' if j==3 else f'+{j-3}s',color='white',va='center')
ax.set_title('Observed motion to future positions',loc='left');save(f,'F01','Observed motion to future positions','conceptual road diagram','conceptual')
points=[(65,180),(95,164),(125,142),(154,121),(183,103),(212,86),(241,73),(270,63),(299,57)]
pts=[dict(step=i-2,x_m=(x-125)/20,y_m=(142-y)/20) for i,(x,y) in enumerate(points)];write(S/'plot_sources/F02.csv',pts)
f,ax=plt.subplots(figsize=(7,4));x=[r['x_m'] for r in pts];y=[r['y_m'] for r in pts];ax.plot(x[:3],y[:3],'o--',color=gray,label='Past');ax.plot(x[2:],y[2:],'o-',color=teal,label='Forecast')
for i in range(3,9):ax.annotate(f'{(i-2)*.5:g}s',(x[i],y[i]),xytext=(0,8),textcoords='offset points',ha='center')
ax.set_xlabel('Global X (m)');ax.set_ylabel('Global Y (m)');ax.set_aspect('equal');ax.legend(frameon=False);ax.grid(alpha=.16);ax.set_title('Six-step trajectory (illustrative)',loc='left');save(f,'F02','Six-step trajectory','plot_sources/F02.csv','conceptual')
slider=[dict(velocity_mps=v/2,acceleration_mps2=a/2,time_s=t/2,cv_m=(v/2)*(t/2),actual_m=(v/2)*(t/2)+.5*(a/2)*(t/2)**2) for v in range(4,21) for a in range(-4,5) for t in range(7)]
write(S/'plot_sources/interactive_cv_all_states.csv',slider)
for id,v,a in [('F03a',5,-1),('F03b',5,0),('F03c',5,2)]:
 t=np.arange(7)*.5;f,ax=plt.subplots(figsize=(7,3.5));ax.plot(t,v*t,'o-',label='CV',color=teal);ax.plot(t,v*t+.5*a*t*t,'o--',label='Actual',color=gold);ax.set(xlabel='Time (s)',ylabel='Displacement (m)',title=f'Illustrative v={v} m/s, a={a} m/s²');ax.legend(frameon=False);save(f,id,'Constant velocity versus acceleration','plot_sources/interactive_cv_all_states.csv','conceptual')
rr=[dict(t_s=t/2,error_m=(t/2)**2) for t in range(7)];write(S/'plot_sources/F03.csv',rr);f,ax=plt.subplots(figsize=(7,3.5));ax.plot([r['t_s'] for r in rr],[r['error_m'] for r in rr],'o-',color=teal);ax.set(xlabel='Horizon (s)',ylabel='Position error (m)',title='Quadratic error from unmodeled acceleration');ax.grid(alpha=.2);save(f,'F03','Quadratic model error','plot_sources/F03.csv','conceptual')
concept('F04','Causal forecast pipeline',['Frozen\nperception','Current metric\nactor point','Causal history\nand features','Motion or\nlearned predictor','Six future\npositions'])
# Anchor bias illustration with explicit coordinates.
r=[dict(t_s=k*.5,ref_x=k,ref_y=0,est_x=k+3,est_y=1) for k in range(7)];write(S/'plot_sources/F05.csv',r)
f,ax=plt.subplots(figsize=(7,3.4));ax.plot([z['ref_x'] for z in r],[z['ref_y'] for z in r],'o-',color=gold,label='Reference centers');ax.plot([z['est_x'] for z in r],[z['est_y'] for z in r],'o-',color=teal,label='Measured anchor + correct displacement');ax.annotate('Anchor bias',xy=(3,1),xytext=(0,0),arrowprops={'arrowstyle':'->','color':gray});ax.set_aspect('equal');ax.set(xlabel='X (m)',ylabel='Y (m)');ax.legend(frameon=False);ax.set_title('Correct motion does not fix a biased anchor',loc='left');save(f,'F05','Anchor bias','plot_sources/F05.csv','conceptual')
concept('F06','Static MLP, GRU and LSTM architecture',['46 static\nfeatures','48 → 32\nstatic encoder','5 × 5 history\nRNN → 32','Concatenate\n+ query time','48 → 2\n× elapsed time'])
# Data-derived charts
files=['train_comparison.csv','temporal_train_metrics.csv','refinement_development_metrics.csv','refinement_train_metrics.csv','final_audit_verified_metrics.csv','final_audit_paired_log_bootstrap.csv','temporal_train_training_history.csv','final_audit_subgroups.csv','development_audit_subgroups.csv']
for n in files:source(A/n)
for n in ['learning_curve_trajectory.csv','confirmation_trajectory_metrics.csv','confirmation_paired_log_bootstrap.csv','data_train_summary.json','data_development_summary.json','data_test_summary.json','audit_summary.json']:source(B/n)
for n in ['phase7_temporal_protocol.json','phase7_development_protocol.json','phase7_baseline_protocol.json','phase7_research_disposition.json','phase67_scaling_model_protocol.json','phase67_scaling_disposition.json']:source(R/'configs/v2'/n)
source(V/'phase67_scaling_models/train_selection.json')
keys=[('displacement_ade_m','Displacement ADE'),('displacement_fde_m','Displacement FDE')]
abskeys=[('absolute_ade_m','Absolute ADE'),('absolute_fde_m','Absolute FDE')]
tr=read(A/'train_comparison.csv');nn=read(A/'temporal_train_metrics.csv');dev=read(A/'refinement_development_metrics.csv');old=read(A/'final_audit_verified_metrics.csv');new=read(B/'confirmation_trajectory_metrics.csv');lc=read(B/'learning_curve_trajectory.csv')
bar('F07','Original training: six kinematic baselines',select(tr,['hold','finite_difference','ema','wls','cv_kf','cv_hgb']),keys)
bar('F08','Original out-of-fold neural comparison',select(nn,['hold','cv_kf','cv_hgb','mlp','gru','lstm']),keys)
bar('F09','Original development: model and history stress',select(dev,['cv_hgb','lstm','lstm_last2_stress','blend']),keys)
bar('F10','Original sealed diagnostic test',select(old,['hold','finite_difference','ema','wls','cv_kf','cv_hgb','lstm','blend']),keys)
bar('F11','Original sealed test: absolute position error',select(old,['hold','cv_kf','cv_hgb','lstm','blend']),abskeys)
f,ax=plt.subplots(figsize=(7.6,4));curves=[r for r in lc if r['partition']=='development' and float(r['horizon_s'])==3 and r['group']=='all' and r['method'] in ['cv_hgb','lstm','gru','mlp','blend']];write(S/'plot_sources/F12.csv',curves)
for j,m in enumerate(['cv_hgb','lstm','gru','mlp','blend']):
 a=sorted([r for r in curves if r['method']==m],key=lambda r:int(r['size']));ax.plot([int(r['size']) for r in a],[val(r,'displacement_ade_m') for r in a],'o-',label=m)
ax.set(xlabel='Training scenes',ylabel='3 s displacement ADE (m)',title='Expanded training: common development cohort');ax.legend(frameon=False,ncol=2);ax.grid(alpha=.15);save(f,'F12','Development learning curves','plot_sources/F12.csv')
bar('F13','Fresh confirmation: motion prediction',select(new,['hold','cv_kf','old_cv_hgb','cv_hgb','mlp','gru','lstm','direct','residual','blend']),keys)
bar('F14','Fresh confirmation: absolute prediction',select(new,['hold','old_cv_hgb','cv_hgb','lstm','blend']),abskeys)
rr=[r for r in new if r['group']=='all' and r['method'] in ['hold','old_cv_hgb','cv_hgb','lstm']];write(S/'plot_sources/F15.csv',rr);f,ax=plt.subplots(figsize=(7.2,4))
for m,c in zip(['hold','old_cv_hgb','cv_hgb','lstm'],[gray,gold,teal,blue]):
 a=sorted([r for r in rr if r['method']==m],key=lambda r:float(r['horizon_s']));ax.plot([float(r['horizon_s']) for r in a],[val(r,'displacement_fde_m') for r in a],'o-',label=m,color=c)
ax.set(xlabel='Nominal horizon (s)',ylabel='Displacement FDE (m)',title='Fresh confirmation: endpoint error versus horizon');ax.set_xticks([1,2,3]);ax.legend(frameon=False);ax.grid(alpha=.2);save(f,'F15','Horizon dependence','plot_sources/F15.csv')
rr=[r for r in new if float(r['horizon_s'])==3 and r['group'] in ['stationary','slow','moving'] and r['method'] in ['hold','cv_kf','cv_hgb','lstm']];write(S/'plot_sources/F16.csv',rr);f,ax=plt.subplots(figsize=(8,4));x=np.arange(3)
for j,(m,c) in enumerate(zip(['hold','cv_kf','cv_hgb','lstm'],[gray,gold,teal,blue])):
 a=[next(r for r in rr if r['method']==m and r['group']==g) for g in ['stationary','slow','moving']];ax.bar(x+(j-1.5)*.19,[val(r,'displacement_fde_m') for r in a],.19,label=m,color=c)
ax.set_xticks(x,['Stationary (2349)','Slow (465)','Moving (556)']);ax.set_ylabel('3 s displacement FDE (m)');ax.set_title('Motion group dependence',loc='left');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);save(f,'F16','Motion group dependence','plot_sources/F16.csv')
for id,p in [('F17',A/'final_audit_paired_log_bootstrap.csv'),('F18',B/'confirmation_paired_log_bootstrap.csv')]:
 r=read(p);r=[z for z in r if z.get('domain','trajectory')=='trajectory' and ((id=='F18' and z['candidate'] in ['cv_hgb','lstm']) or (id=='F17' and z['candidate'] in ['cv_hgb','lstm','blend']))];write(S/'plot_sources'/f'{id}.csv',r)
 f,ax=plt.subplots(figsize=(9,max(3,len(r)*.35)));y=np.arange(len(r));mid=np.array([float(z['relative_improvement'])*100 for z in r]);lo=np.array([float(z['ci_low'])*100 for z in r]);hi=np.array([float(z['ci_high'])*100 for z in r]);ax.errorbar(mid,y,xerr=[mid-lo,hi-mid],fmt='o',color=teal,capsize=3);ax.axvline(0,color=gray);ax.axvline(5,color=gold,ls='--');ax.set_yticks(y,[z['baseline']+' → '+z['candidate']+' / '+z['metric'] for z in r],fontsize=8);ax.invert_yaxis();ax.set_xlabel('Relative improvement (%)');ax.set_title('Paired recording-log bootstrap (95% intervals)',loc='left');f.tight_layout();save(f,id,'Paired log uncertainty',f'plot_sources/{id}.csv')
# Source-derived original training loss: full fit, not validation.
h=read(A/'temporal_train_training_history.csv');folds=sorted(set(z['fold'] for z in h));print('history folds',folds,flush=True)
full=[z for z in h if z['fold']=='full'];full=full or [z for z in h if z['fold']==folds[0]]
write(S/'plot_sources/F19.csv',full);f,ax=plt.subplots(figsize=(7,4))
for m in ['mlp','gru','lstm']:
 a=[z for z in full if z['model']==m];ax.plot([int(z['epoch']) for z in a],[float(z['fit_loss']) for z in a],label=m)
ax.set(xlabel='Epoch',ylabel='Fit loss',title='Original neural model training loss (not validation)');ax.legend(frameon=False);ax.grid(alpha=.2);save(f,'F19','Original neural training loss','plot_sources/F19.csv')
# Real frozen predictions. Rank among moving supported rows, select strong improvement, median difference, regression; no model fits.
D=V/'phase67_scaling_data_test'; O=V/'phase67_scaling_confirmation'
idx=read(D/'trajectory_index.csv');d=np.load(D/'trajectory.npz');pred=np.load(O/'predictions.npz')
anchor=d['anchor'];ref=d['reference'];ra=d['reference_anchor'];rot=d['rotation'];target=ref-ra[:,None,:]
err={m:np.linalg.norm(pred[m]-anchor[:,None,:]-target,axis=2).mean(axis=1) for m in ['hold','old_cv_hgb','cv_hgb','lstm']}
valid=np.isfinite(err['lstm']);assert valid.sum()==3370
raw=[dict(scene=z['scene'],frame=z['frame'],id=z['id'],log=z['log'],group=z['motion_group'],range_m=z['range_m'],anchor_error_m=float(np.linalg.norm(anchor[i]-ra[i])),**{m+'_ade_m':float(e[i]) for m,e in err.items()}) for i,z in enumerate(idx) if valid[i]];write(S/'plot_sources/paired_trajectory_errors.csv',raw)
# Select cases with actual current boxes, moving support, between 5 and 50 m. Different scenes.
eligible=[i for i,z in enumerate(idx) if valid[i] and z['motion_group']=='moving' and 5<=float(z['range_m'])<=50]
diff=err['cv_hgb']-err['lstm'];order=sorted(eligible,key=lambda i:diff[i])
chosen=[];cases=[];points=[]
for j,(name,pool) in enumerate([('Improved',list(reversed(order))),('Near parity',sorted(order,key=lambda i:abs(diff[i]))),('Regressed',order)],1):
 for i in pool:
  z=idx[i];sc,fr,tid=z['scene'],z['frame'],z['id']
  if sc in chosen:continue
  ar=next((x for x in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv') if x['frame']==fr and x['id']==tid),None)
  fm=next((x for x in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if x['frame']==fr and x['camera']=='CAM_FRONT'),None)
  if ar and fm:break
 else:raise RuntimeError('no case')
 chosen.append(sc); src=Path('/home/michael/datasets/nuscenes_trainval')/fm['image'];assert sha(src)==fm['sha256']
 stem=f'{sc}_frame{fr}_track{tid}';jpg=S/'camera_originals'/f'{stem}.jpg';shutil.copy2(src,jpg);assert sha(jpg)==sha(src)
 im=Image.open(src).convert('RGB');dr=ImageDraw.Draw(im);dr.rectangle(json.loads(ar['last_box']),outline=(0,220,230),width=6);dr.rectangle((0,0,im.width,63),fill=(20,38,53));dr.text((15,12),f'{name} | {sc} frame {fr}, track {tid} | CV {err["cv_hgb"][i]:.2f} m / LSTM {err["lstm"][i]:.2f} m',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24),fill='white');png=S/'camera_overlays'/f'{stem}.png';im.save(png)
 for suffix,pth in [('original',jpg),('overlay',png)]:assets.append(dict(id=f'CAM{j:02d}_{suffix}',title=name+' '+suffix,kind='actual_camera' if suffix=='original' else 'measured_overlay',path=str(pth.relative_to(S)),source=fm['image']))
 # Align all displacements at origin for fair motion-only visual; no physical camera projection.
 f,ax=plt.subplots(figsize=(6,5));series={'Reference':target[i],'Original CV-HGB':pred['old_cv_hgb'][i]-anchor[i],'Expanded CV-HGB':pred['cv_hgb'][i]-anchor[i],'LSTM':pred['lstm'][i]-anchor[i]}
 for (label,arr),c in zip(series.items(),[gold,gray,teal,blue]):
  local=arr@rot[i];xy=np.vstack([np.zeros(2),local]);ax.plot(xy[:,0],xy[:,1],'o-',color=c,label=label)
  for k,v in enumerate(local):points.append(dict(case=name,scene=sc,frame=fr,id=tid,method=label,step=k+1,elapsed_s=float(d['query_times'][i,k]),local_dx_m=float(v[0]),local_dy_m=float(v[1])))
 ax.set_aspect('equal',adjustable='datalim');ax.set(xlabel='Local forward displacement (m)',ylabel='Local lateral displacement (m)',title=f'{name}: {sc} frame {fr} track {tid}');ax.legend(frameon=False,fontsize=9);ax.grid(alpha=.2);save(f,f'F{19+j:02d}',name+' measured trajectory','plot_sources/camera_case_trajectory_points.csv')
 cases.append(dict(case=name,scene=sc,frame=fr,id=tid,range_m=z['range_m'],history_count=z['history_count'],source_image=fm['image'],original_sha256=sha(jpg),photo=str(jpg.relative_to(S)),overlay=str(png.relative_to(S)),old_cv_ade=float(err['old_cv_hgb'][i]),cv_ade=float(err['cv_hgb'][i]),lstm_ade=float(err['lstm'][i]),anchor_error_m=float(np.linalg.norm(anchor[i]-ra[i]))))
write(S/'plot_sources/camera_cases.csv',cases);write(S/'plot_sources/camera_case_trajectory_points.csv',points)
f,ax=plt.subplots(figsize=(7,4));a=[float(z['anchor_error_m']) for z in raw];ax.hist(a,bins=45,color=teal);ax.set(xlabel='Current surface-to-center anchor error (m)',ylabel='Supported windows',title='Expanded confirmation: current anchor error distribution');save(f,'F23','Anchor error distribution','plot_sources/paired_trajectory_errors.csv')
# All displayed equations as full LaTeX source; mathtext cards use equivalent individual expressions, matrices use vector source plus components.
eqs=[
('7.1',r'\operatorname{ADE}=\frac{1}{T}\sum_{k=1}^{T}\|\hat{\mathbf{p}}_k-\mathbf{p}_k\|_2'),
('7.2',r'\mathbf{p}(t)=(x(t),y(t))^\mathsf{T}\in\mathbb{R}^2'),
('7.3',r'\mathbf{v}(t)=\frac{d\mathbf{p}(t)}{dt}'),
('7.4',r'\mathbf{a}(t)=\frac{d\mathbf{v}(t)}{dt}=\frac{d^2\mathbf{p}(t)}{dt^2}'),
('7.5',r'\hat{\mathcal{T}}_t=(\hat{\mathbf{p}}_{t+\tau_1},\ldots,\hat{\mathbf{p}}_{t+\tau_6})'),
('7.6',r'\hat{\mathbf{T}}\in\mathbb{R}^{6\times2}'),
('7.7',r'\hat{\mathbf{p}}(t+\tau)=\tilde{\mathbf{p}}(t)'),
('7.8',r'\hat{\mathbf{p}}(t+\tau)=\tilde{\mathbf{p}}(t)+\hat{\mathbf{v}}(t)\tau'),
('7.9',r'\mathbf{p}(t+\tau)=\mathbf{p}(t)+\mathbf{v}(t)\tau+\frac{1}{2}\mathbf{a}(t)\tau^2'),
('7.10',r'\|\mathbf{e}(\tau)\|_2=\frac{\tau^2}{2}\|\mathbf{a}\|_2'),
('7.11',r'\hat{\mathbf{p}}_k=\tilde{\mathbf{p}}_0+\hat{\mathbf{d}}_k,\quad \mathbf{p}_k=\mathbf{p}_0+\mathbf{d}_k'),
('7.12',r'\mathbf{e}_k^{\mathrm{abs}}=(\tilde{\mathbf{p}}_0-\mathbf{p}_0)+(\hat{\mathbf{d}}_k-\mathbf{d}_k)'),
('7.13',r'\operatorname{FDE}_{\mathrm{abs}}=\|\hat{\mathbf{p}}_T-\mathbf{p}_T\|_2'),
('7.14',r'\operatorname{ADE}_{\mathrm{disp}}=\frac{1}{T}\sum_{k=1}^T\|\hat{\mathbf{d}}_k-\mathbf{d}_k\|_2'),
('7.15',r'\operatorname{FDE}_{\mathrm{disp}}=\|\hat{\mathbf{d}}_T-\mathbf{d}_T\|_2'),
('7.16',r'\tau_k=t_k^{\mathrm{sample}}-t_0^{\mathrm{camera}}'),
('7.17',r'\mathbf{d}_k^{\mathrm{local}}=Q_0^\mathsf{T}(\mathbf{p}_k-\mathbf{p}_0)'),
('7.18',r'\mathbf{s}_j=(Q_0^\mathsf{T}(\tilde{\mathbf{p}}_j-\tilde{\mathbf{p}}_0),\,t_j-t_0,\,\sigma_j,\,r_j)'),
('7.19',r'\hat{\mathbf{d}}_k^{\mathrm{local}}=\tau_k f_\theta(\mathbf{h},\tau_k/3)'),
('7.20',r'\hat{\mathbf{p}}_k=\tilde{\mathbf{p}}_0+Q_0\hat{\mathbf{d}}_k^{\mathrm{local}}'),
('7.21',r'\mathbf{h}_{\mathrm{MLP}}=\mathrm{ReLU}(W_2\mathrm{ReLU}(W_1\mathbf{x}+b_1)+b_2)'),
('7.22',r'\mathbf{h}_j=(1-\mathbf{z}_j)\odot\mathbf{n}_j+\mathbf{z}_j\odot\mathbf{h}_{j-1}'),
('7.23',r'\mathbf{c}_j=\mathbf{f}_j\odot\mathbf{c}_{j-1}+\mathbf{i}_j\odot\mathbf{g}_j'),
('7.24',r'\mathbf{h}_j=\mathbf{o}_j\odot\tanh(\mathbf{c}_j)'),
('7.25',r'\rho(e)=\frac{1}{2}e^2\quad(|e|<1),\qquad \rho(e)=|e|-\frac{1}{2}\quad(|e|\geq1)'),
('7.26',r'\mathcal{L}=\mathrm{SmoothL1}(\hat{\mathbf{D}},\mathbf{D})+\frac{1}{2}\mathrm{SmoothL1}(\hat{\mathbf{d}}_T,\mathbf{d}_T)'),
('7.27',r'\hat{\mathbf{d}}^{\mathrm{direct}}_k=\tau_k\,g_\theta(\mathbf{x},\tau_k)'),
('7.28',r'\hat{\mathbf{d}}^{\mathrm{res}}_k=\tau_k(\hat{\mathbf{v}}_{\mathrm{KF}}^{\mathrm{local}}+r_\theta(\mathbf{x},\tau_k))'),
('7.29',r'\hat{\mathbf{d}}^{\mathrm{blend}}_k=\frac{1}{2}\hat{\mathbf{d}}^{\mathrm{direct}}_k+\frac{1}{2}\hat{\mathbf{d}}^{\mathrm{CVHGB}}_k'),
('7.30',r'I=100\left(1-\frac{E_{\mathrm{candidate}}}{E_{\mathrm{baseline}}}\right)\%'),
('7.31',r'I_B=1-\frac{\sum_{\ell\in B}\sum_{i\in\ell}e_{\mathrm{new},i}}{\sum_{\ell\in B}\sum_{i\in\ell}e_{\mathrm{old},i}}')]
tex=dict(eqs);tex['7.2']=r'\mathbf{p}(t)=\begin{bmatrix}x(t)\\y(t)\end{bmatrix}\in\mathbb{R}^2';tex['7.6']=r'\hat{\mathbf{T}}=\begin{bmatrix}\hat x_1&\hat y_1\hat x_2&\hat y_2\hat x_3&\hat y_3\hat x_4&\hat y_4\hat x_5&\hat y_5\hat x_6&\hat y_6\end{bmatrix}\in\mathbb{R}^{6\times2}'
(S/'equations/equations.tex').write_text('\\documentclass{article}\n\\usepackage{amsmath,amssymb,bm}\n\\begin{document}\n'+''.join('\\begin{equation*}\n'+e+'\\tag{'+k+'}\n\\end{equation*}\n' for k,e in tex.items())+'\\end{document}\n')
for k,e in eqs:
 f,ax=plt.subplots(figsize=(9,1.45));ax.axis('off')
 if k in ('7.2','7.6'):
  f.set_size_inches(9,2.2 if k=='7.2' else 3.6)
  ax.set_xlim(0,1);ax.set_ylim(0,1)
  ax.text(.26,.5,r'$\mathbf{p}(t)=$' if k=='7.2' else r'$\hat{\mathbf{T}}=$',ha='right',va='center',fontsize=22)
  n=2 if k=='7.2' else 6
  yy=np.linspace(.81,.19,n)
  for i,y in enumerate(yy):
   if n==2:ax.text(.5,y,r'$x(t)$' if i==0 else r'$y(t)$',ha='center',va='center',fontsize=20)
   else:
    ax.text(.43,y,rf'$\hat x_{{{i+1}}}$',ha='center',va='center',fontsize=20)
    ax.text(.57,y,rf'$\hat y_{{{i+1}}}$',ha='center',va='center',fontsize=20)
  ax.plot([.34,.31,.31,.34],[.92,.92,.08,.08],color=dark,lw=1.7);ax.plot([.66,.69,.69,.66],[.92,.92,.08,.08],color=dark,lw=1.7)
  ax.text(.73,.5,r'$\in\mathbb{R}^{2}$' if n==2 else r'$\in\mathbb{R}^{6\times2}$',va='center',fontsize=20)
 else:ax.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=18)
 save(f,'E'+k.replace('.','_'),'Equation '+k,'equations/equations.tex','equation','equations')
# For actual displayed tables: preserve full-precision source rows + readable image.
for id,caption,r in [('T01','Original training kinematic comparison',select(tr,['hold','finite_difference','ema','wls','cv_kf','cv_hgb'])),('T02','Original sealed test',select(old,['hold','finite_difference','ema','wls','cv_kf','cv_hgb','lstm','blend'])),('T03','Expanded confirmation',select(new,['hold','cv_kf','old_cv_hgb','cv_hgb','mlp','gru','lstm','direct','residual','blend']))]:
 write(S/'plot_sources'/f'{id}.csv',r);f,ax=plt.subplots(figsize=(9,.4*len(r)+1.4));ax.axis('off');tb=ax.table(cellText=[[z['method']]+[f'{float(z[k]):.3f}' for k in ['absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']] for z in r],colLabels=['Method','Abs ADE','Abs FDE','Disp ADE','Disp FDE'],loc='center',cellLoc='center');tb.auto_set_font_size(False);tb.set_fontsize(10);tb.scale(1,1.45)
 for (i,j),cell in tb.get_celld().items():
  cell.set_edgecolor('#dbe4ed');cell.set_facecolor(dark if i==0 else '#edf4f6' if i%2 else 'white');cell.set_text_props(color='white' if i==0 else dark)
 ax.set_title(caption,loc='left');save(f,id,caption,f'plot_sources/{id}.csv','table','tables')
# Save complete source file and inventory.
shutil.copy2(Path(__file__),S/'export_phase7_chat_review.py')
write(S/'review_asset_manifest.csv',assets)
inv=[dict(path=str(f.relative_to(S)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(S.rglob('*')) if f.is_file()];write(S/'inventory.csv',inv)
shutil.copytree(S,W)
for z in inv:assert sha(W/z['path'])==z['sha256']
print('ASSETS',len(assets),'FILES',len(inv),'BYTES',sum(z['bytes'] for z in inv),flush=True)
print('CASES',json.dumps(cases),flush=True)
print('ANCHOR MEAN',np.linalg.norm(anchor[valid]-ra[valid],axis=1).mean(),flush=True)
