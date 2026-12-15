from pathlib import Path
import csv,json,hashlib,shutil,ast
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';S=R/'src/v2';O=V/'phase4_comprehensive_review_assets'
E=O/'05_equations';M=O/'02_measured_plots';P=O/'04_plot_source_data';F=O/'06_file_reference'
plt.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'stix','axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False})
blue='#547180';green='#459282';amber='#b68349';grey='#64748b';ink='#26323d'
rows=[]
def write(p,a):
 a=list(a)
 if not a:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in a for k in r)),lineterminator='\n');w.writeheader();w.writerows(a)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def save(fig,d,n,sec,kind,src,caption):
 for ext in ['png','svg']:
  p=d/(n+'.'+ext);fig.savefig(p,dpi=220,bbox_inches='tight',pad_inches=.15,facecolor='white');rows.append(dict(file=str(p.relative_to(O)),section=sec,kind=kind,source=src,caption=caption))
 plt.close(fig)
eq=[
('projection_transform','4',r'\mathbf{p}_c=T_{c\leftarrow e}T_{e\leftarrow g}\mathbf{p}_g','Global point to camera coordinate'),
('pinhole_projection','4',r'u=f_x X_c/Z_c+c_x,\quad v=f_yY_c/Z_c+c_y','Pinhole image coordinates'),
('iou','5',r'\mathrm{IoU}(A,B)=\frac{|A\cap B|}{|A\cup B|}','Intersection over Union'),
('idf1','5',r'\mathrm{IDF1}=\frac{2\,\mathrm{IDTP}}{2\,\mathrm{IDTP}+\mathrm{IDFP}+\mathrm{IDFN}}','Identity F1'),
('mota','5',r'\mathrm{MOTA}=1-\frac{\mathrm{FN}+\mathrm{FP}+\mathrm{IDSW}}{\mathrm{GT}}','Multiple Object Tracking Accuracy'),
('hota','5',r'\mathrm{HOTA}_{\alpha}=\sqrt{\mathrm{DetA}_{\alpha}\mathrm{AssA}_{\alpha}}','HOTA at localization threshold'),
('state','7.1',r'\mathbf{x}=[c_x,c_y,\log w,\log h,\dot{c}_x,\dot{c}_y,\dot{\log w},\dot{\log h}]^{T}','Eight-dimensional box state'),
('positive_width','7.1',r'w=e^{s_w},\quad s_w=\log w','Positive dimension reconstruction'),
('prediction','7.2',r'\hat{\mathbf{x}}_{k|k-1}=F(\Delta t)\hat{\mathbf{x}}_{k-1|k-1}','State prediction'),
('cov_prediction','7.2',r'P_{k|k-1}=FP_{k-1|k-1}F^T+Q','Covariance prediction'),
('process_noise','7.2',r'Q=G\Sigma_aG^T','Acceleration-driven process covariance'),
('innovation','7.3',r'\mathbf{r}=\mathbf{z}-H\hat{\mathbf{x}}^{-}','Innovation residual'),
('innovation_cov','7.3',r'S=HP^{-}H^T+R','Innovation covariance'),
('gain','7.3',r'K=P^{-}H^TS^{-1}','Kalman gain'),
('measurement_update','7.3',r'\hat{\mathbf{x}}^{+}=\hat{\mathbf{x}}^{-}+K\mathbf{r}','State correction'),
('joseph','7.3',r'P^{+}=(I-KH)P^{-}(I-KH)^T+KRK^T','Joseph covariance update'),
('mahalanobis','7.4',r'd_M^2=(\mathbf{z}-H\hat{\mathbf{x}})^TS^{-1}(\mathbf{z}-H\hat{\mathbf{x}})','Squared Mahalanobis innovation distance'),
('image_cost','7.4',r'C_{2D}=0.7(1-\mathrm{IoU})+0.3\min(1,d_M^2/13.2767)','Normalized image cost'),
('backprojection','8',r'\mathbf{p}_c=ZK_{\mathrm{cam}}^{-1}[u,v,1]^T','Metric backprojection'),
('camera_ego','8',r'\mathbf{p}_e=R_{ec}\mathbf{p}_c+\mathbf{t}_{ec}','Camera-to-ego transform'),
('hybrid_cost','9',r'C_{\mathrm{hybrid}}=\alpha C_{2D}+(1-\alpha)C_{\mathrm{metric}}','Initial hybrid hypothesis'),
('embedding_normalization','15',r'\hat{\mathbf{e}}=\mathbf{e}/\|\mathbf{e}\|_2','Unit length embedding'),
('cosine','15',r's_{\mathrm{appearance}}=\frac{\mathbf{e}_i^T\mathbf{e}_j}{\|\mathbf{e}_i\|_2\|\mathbf{e}_j\|_2}','Cosine similarity'),
('hidden_1','16',r'\mathbf{h}_1=\mathrm{ReLU}(W_1\mathbf{x}+\mathbf{b}_1)','First hidden layer'),
('hidden_2','16',r'\mathbf{h}_2=\mathrm{ReLU}(W_2\mathbf{h}_1+\mathbf{b}_2)','Second hidden layer'),
('logit','16',r'z=W_3\mathbf{h}_2+b_3','Output logit'),
('sigmoid','16',r'p=\sigma(z)=\frac{1}{1+e^{-z}}','Compatibility score'),
('weighted_bce','16',r'\mathcal{L}_{\mathrm{BCE}}=-\frac{1}{N}\sum_{i=1}^N[w_+y_i\log p_i+(1-y_i)\log(1-p_i)]','Weighted binary cross-entropy'),
('parameter_count','16',r'(10\cdot32+32)+(32\cdot16+16)+(16\cdot1+1)=897','Appearance MLP trainable parameters'),
('ranking_combined','18',r'\mathcal{L}=\mathcal{L}_{\mathrm{BCE}}+0.5\mathcal{L}_{\mathrm{rank}}','Combined loss'),
('ranking_softplus','18',r'\mathcal{L}_{\mathrm{rank}}=\mathrm{softplus}(z_{\mathrm{negative}}-z_{\mathrm{positive}})','Within-track ranking loss'),
('affine_transform','20',r'\mathbf{p}^{\prime}=A\mathbf{p}+\mathbf{t}','Image-space similarity transform'),
('warp_covariance','20',r'P^{\prime}=JPJ^T+Q_{\mathrm{warp}}','Warp covariance'),
('appearance_cost','21',r'C_{\mathrm{appearance}}=0.65C_{2D}+0.35(1-s_{\mathrm{appearance}})','Appearance association cost')]
for n,sec,tex,title in eq:
 fig=plt.figure(figsize=(10,1.25));fig.text(.5,.72,title,ha='center',fontsize=11,color=grey);fig.text(.5,.30,'$'+tex+'$',ha='center',va='center',fontsize=20 if len(tex)<100 else 17,color=ink);save(fig,E,n,sec,'equation','Mathematical notation',title)
for n,sec,arr,pre,tex,title in [
 ('state_transition','7.2',[[r'I_4',r'\Delta t I_4'],['0',r'I_4']],r'F(\Delta t)=',r'F(\Delta t)=\begin{bmatrix}I_4&\Delta t I_4\\0&I_4\end{bmatrix}','Constant velocity transition'),
 ('acceleration_matrix','7.2',[[r'\frac{1}{2}\Delta t^2 I'],[r'\Delta t I']],r'G=',r'G=\begin{bmatrix}\frac12\Delta t^2 I\\\Delta t I\end{bmatrix}','Acceleration input'),
 ('similarity_matrix','20',[[r'\cos\theta',r'-\sin\theta'],[r'\sin\theta',r'\cos\theta']],r'A=s',r'A=s\begin{bmatrix}\cos\theta&-\sin\theta\\\sin\theta&\cos\theta\end{bmatrix}','Similarity transform')]:
 fig,ax=plt.subplots(figsize=(8,2));ax.axis('off');ax.set(xlim=(0,10),ylim=(0,3));ax.text(2,1.5,'$'+pre+'$',ha='right',va='center',fontsize=24)
 x0=2.5;x1=7.5;ax.plot([x0+.2,x0,x0,x0+.2],[2.6,2.6,.4,.4],c=ink,lw=1.5);ax.plot([x1-.2,x1,x1,x1-.2],[2.6,2.6,.4,.4],c=ink,lw=1.5)
 for i,row in enumerate(arr):
  for j,val in enumerate(row):ax.text(x0+(x1-x0)*(j+.5)/len(row),2.6-2.2*(i+.5)/len(arr),'$'+val+'$',ha='center',va='center',fontsize=22)
 save(fig,E,n,sec,'equation','TeX fragment',title);eq.append((n,sec,tex,title))
fig=plt.figure(figsize=(8,1.6));fig.text(.25,.5,r'$y_{ij}=$',fontsize=24,ha='right');fig.text(.31,.5,'{',fontsize=53,va='center');fig.text(.37,.66,'1,  same physical actor',fontsize=18);fig.text(.37,.28,'0,  different physical actors',fontsize=18)
save(fig,E,'pair_label','13','equation','TeX fragment','Binary supervised label');eq.append(('pair_label','13',r'y_{ij}=\begin{cases}1,&\text{same physical actor}\\0,&\text{different physical actors}\end{cases}','Binary supervised label'))
(E/'equations.tex').write_text('% Standalone LaTeX fragments for future guide; no PDF compiled.\n'+''.join('% '+n+' | section '+sec+' | '+title+'\n\\[\n'+tex+'\n\\]\n\n' for n,sec,tex,title in eq))
write(E/'equation_index.csv',[dict(name=n,section=sec,latex=tex,meaning=title) for n,sec,tex,title in eq])
print('EQUATIONS',len(eq),flush=True)
def copy(p,n):
 shutil.copy2(p,P/(n+'_source'+p.suffix));return str(p.relative_to(R))
def metricbars(n,sec,title,p,keys=('HOTA','idf1','mota'),filterfn=None,override=None):
 src=copy(p,n);a=read(p)
 if filterfn:a=[r for r in a if filterfn(r)]
 if override:a=override(a)
 write(P/(n+'_plotted.csv'),a)
 fig,ax=plt.subplots(figsize=(10,max(3.5,.44*len(a)+1.8)));y=np.arange(len(a));w=.8/len(keys)
 for i,k in enumerate(keys):
  vals=[100*float(r[k]) for r in a];bars=ax.barh(y+(i-(len(keys)-1)/2)*w,vals,w,label=k.upper(),color=[blue,green,amber][i%3]);ax.bar_label(bars,fmt='%.1f',padding=2,fontsize=8)
 ax.set(yticks=y,yticklabels=[r['variant'].replace('_',' ') for r in a],xlabel='Score (%)',title=title);ax.invert_yaxis();ax.axvline(0,color=grey,lw=.7);ax.grid(axis='x',alpha=.15);ax.legend(frameon=False);fig.tight_layout();save(fig,M,n,sec,'measured',src,title)
metricbars('01_smoke_hota_idf1','9','Initial 81-frame smoke comparison',V/'phase4cdef_smoke/comparison.csv',('HOTA','idf1'),lambda r:'default_30' not in r['variant'])
metricbars('02_smoke_mota','9','Initial smoke test: MOTA',V/'phase4cdef_smoke/comparison.csv',('mota',),lambda r:'default_30' not in r['variant'])
metricbars('03_classical_development','10','806-frame development: 13 configurations',V/'phase4_development_comparison/comparison.csv')
def override(a):
 p=V/'phase4_final_holdout/motmetrics_aggregate.csv';copy(p,'04_first_holdout_motmetrics');b={r['variant']:r for r in read(p)}
 for r in a:r['mota']=b[r['variant']]['mota']
 return a
metricbars('04_first_holdout','11','First independent holdout: 803 frames',V/'phase4_final_holdout/comparison.csv',filterfn=lambda r:r['variant'] in ['custom_2d_high040','bytetrack_4_high040'],override=override)
p=V/'phase4_iteration2_review/plots/range_failure_source.csv';src=copy(p,'05_failure_status');a=read(p);n=sum(int(r['n']) for r in a);m=sum(int(r['track_matches']) for r in a);l=sum(int(r['missed_despite_raw_match']) for r in a);vals=[m,l,n-m-l];assert vals==[1697,686,1385]
write(P/'05_failure_status_plotted.csv',[dict(status=k,count=v) for k,v in zip(['Matched track','Missed despite raw match','Missed without raw match'],vals)])
fig,ax=plt.subplots(figsize=(9,2.9));left=0
for v,k,c in zip(vals,['Matched track','Missed despite raw match','Missed without raw match'],[green,amber,'#b96d56']):
 ax.barh([0],[v],left=left,color=c,label=k);ax.text(left+v/2,0,str(v),ha='center',va='center',color='white',weight='bold');left+=v
ax.set(yticks=[],xlabel='Reference observations',title='Where missed observations originated');ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.35),ncol=2);save(fig,M,'05_failure_status','12','measured',src,'Observed matching statuses, not causal ground truth.')
p=V/'phase4_iteration2_expanded/metric_reliability_coverage.csv';a=read(p)
for n,k,title,scale in [('06_range_median_error','median_error_m','Metric error by predicted range',1),('07_reliability_coverage','coverage','Coverage of training-derived 90th percentile bounds',100)]:
 src=copy(p,n);fig,ax=plt.subplots(figsize=(9,4.8))
 for c,col in [('train',blue),('development',amber),('fresh_development',green)]:
  r=[x for x in a if x['cohort']==c];ax.plot(range(len(r)),[float(x[k])*scale for x in r],'-o',color=col,label=c.replace('_',' '))
 ax.set(xticks=range(5),xticklabels=['0-10','10-20','20-40','40-60','60+'],xlabel='Predicted depth (m)',ylabel='Error (m)' if scale==1 else 'Coverage (%)',title=title)
 if scale==100:ax.axhline(90,c=grey,ls='--',label='Nominal 90%')
 ax.legend(frameon=False);ax.grid(alpha=.15);save(fig,M,n,'14','measured',src,title)
p=V/'phase4_iteration2_expanded/pair_metrics.json';src=copy(p,'08_pair_metrics');a=[dict(variant=k,accuracy=v['development']['accuracy'],auc=v['development']['auc'],parameters=v['parameter_count'],best_epoch=v['best_epoch']) for k,v in js(p).items()]
write(P/'08_pair_metrics_plotted.csv',a);fig,ax=plt.subplots(figsize=(8,4.5));x=np.arange(len(a))
for i,k in enumerate(['accuracy','auc']):
 bars=ax.bar(x+(i-.5)*.34,[r[k]*100 for r in a],.34,label=k.upper(),color=[blue,green][i]);ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
ax.set(xticks=x,xticklabels=[r['variant'].replace('_',' ') for r in a],ylim=(0,106),ylabel='Percent',title='Association pair validation (525 pairs)');ax.legend(frameon=False);save(fig,M,'08_pair_metrics','17','measured',src,'Pair metrics, not online tracking.')
metricbars('09_learned_confirmation','17','Fresh development: learned candidate failed confirmation',V/'phase4_iteration2_expanded/fresh_development_confirmation/comparison.csv',('HOTA','idf1'))
metricbars('10_ranking_comparison','18','Ranking loss: pooled known development',V/'phase4_ranking_development/comparison.csv')
metricbars('11_cadence','19','Camera cadence and missing-observation tests',V/'phase4_iteration2_review/plots/all_mini_cadence_source.csv')
metricbars('12_gmc_development','21','Camera motion and appearance ablation',V/'phase4_gmc_development/comparison.csv')
metricbars('13_gmc_confirmation','21','Independent eight-scene confirmation',V/'phase4_gmc_confirmation/comparison.csv')
p=V/'phase4_iteration3_verification/verified_comparison.csv';metricbars('14_final_metrics','26','Final frozen 803-frame benchmark',p);metricbars('15_hota_decomposition','26','Final detection and association components',p,('DetA','AssA'))
src=copy(p,'16_switches');a=read(p);b={r['variant']:r for r in a};fig,ax=plt.subplots(figsize=(7,3.4));n=['classical_filtered','gmc_appearance_raw'];bars=ax.barh(['DS-Track-C','DS-Track-A'],[float(b[k]['id_switches']) for k in n],color=[blue,green]);ax.bar_label(bars,fmt='%.0f',padding=4);ax.set(xlim=(0,250),xlabel='Identity switches',title='Final holdout: switches within our architecture');save(fig,M,'16_switches','27','measured',src,'225 to 132.')
p=V/'phase4_iteration3_verification/summary.json';src=copy(p,'17_bootstrap');j=js(p)['paired_log_bootstrap']['botsort_resnet_gmc'];v=100*j['log_macro_mean'];lo,hi=np.array(j['ci95'])*100
fig,ax=plt.subplots(figsize=(8,2.5));ax.errorbar(v,0,xerr=[[v-lo],[hi-v]],fmt='o',c=green,capsize=6,lw=2);ax.axvline(0,c=grey,ls='--');ax.set(xlim=(-.5,8.5),yticks=[],xlabel='HOTA difference (percentage points)',title='DS-Track-A minus BoT-SORT: log-cluster bootstrap');ax.text(v,.09,f'{v:.2f} pp [{lo:.2f}, {hi:.2f}]',ha='center',weight='bold');ax.set_ylim(-.3,.3);save(fig,M,'17_bootstrap','28','measured',src,'13 recording logs; 95% percentile interval.')
p=V/'phase4_iteration3_review/representative_videos/selection.csv';src=copy(p,'18_scenes');a=read(p);fig,ax=plt.subplots(figsize=(8,4.5));x=np.arange(len(a))
for i,k in enumerate(['classical_hota','botsort_hota','candidate_hota']):
 bars=ax.bar(x+(i-1)*.24,[float(r[k])*100 for r in a],.24,label=k.replace('_hota',''),color=[blue,amber,green][i]);ax.bar_label(bars,fmt='%.1f',padding=2,fontsize=9)
ax.set(xticks=x,xticklabels=[r['category']+'\n'+r['scene'] for r in a],ylabel='HOTA (%)',ylim=(0,60),title='Representative measured sequences');ax.legend(frameon=False);save(fig,M,'18_representative_scenes','29','measured',src,'Post-hoc good, typical and poor scene ranks.')
p=V/'phase4_iteration3_review/class_failure_breakdown.csv';src=copy(p,'19_class_recall');a=[r for r in read(p) if r['variant']=='gmc_appearance_raw'];classes={0:'Pedestrian',1:'Bicycle',2:'Car',3:'Motorcycle',5:'Bus',7:'Truck'};a.sort(key=lambda r:float(r['recall']),reverse=True);fig,ax=plt.subplots(figsize=(8,4.5));bars=ax.barh([classes[int(r['class_id'])] for r in a],[100*float(r['recall']) for r in a],color=green);ax.bar_label(bars,fmt='%.1f%%',padding=3);ax.set(xlim=(0,65),xlabel='Reference recall (%)',title='DS-Track-A recall by class');ax.invert_yaxis();save(fig,M,'19_class_recall','30','measured',src,'Approximate projected reference.')
p=V/'phase4_iteration3_runtime/summary.json';src=copy(p,'20_runtime');a=[dict(stage=k,**v) for k,v in js(p)['metrics'].items() if k!='total_ms'];write(P/'20_runtime_plotted.csv',a);fig,ax=plt.subplots(figsize=(8,3.8));bars=ax.barh([r['stage'].replace('_ms','').replace('_',' ') for r in a],[r['mean'] for r in a],color=blue);ax.bar_label(bars,fmt='%.2f ms',padding=4);ax.set(xlim=(0,35),xlabel='Mean stage latency (ms)',title='RTX 2080 SUPER runtime breakdown');save(fig,M,'20_runtime','31','measured',src,'366 synchronized measurements.')
for d,n,sec in [('phase4_iteration2_cross_view_learned','21_crossview_development','23'),('phase4_crossview_confirmation','22_crossview_confirmation','24')]:
 p=V/d/'summary.json';src=copy(p,n);a=[dict(variant=k,**v) for k,v in js(p)['variants'].items()];write(P/(n+'_plotted.csv'),a);fig,ax=plt.subplots(figsize=(9,4.5));bars=ax.barh([r['variant'].replace('_',' ') for r in a],[100*r['shared']/r['opportunities'] for r in a],color=green);ax.bar_label(bars,fmt='%.1f%%',padding=4);ax.set(xlim=(0,110),xlabel='Conditional shared identity rate (%)',title='Two-camera overlap: '+('independent confirmation' if sec=='24' else 'development'));save(fig,M,n,sec,'measured',src,'Conditional on actor matched in both views.')
p=V/'phase4_iteration3_review/plots/handoff_source.csv';src=copy(p,'23_handoff');a=[r for r in read(p) if r['cohort']=='confirmation'];fig,ax=plt.subplots(figsize=(8.5,4));bars=ax.barh([r['variant'].replace('_',' ') for r in a],[int(r['handoff_correct']) for r in a],color=blue);ax.bar_label(bars,padding=4);ax.set(xlim=(0,8.8),xlabel='Successful handoffs out of 8',title='Exploratory handoff, not independent');save(fig,M,'23_handoff','25','measured',src,'Small previously inspected cohort.')
write(F/'measured_equation_manifest.csv',rows)
print('MEASURED PLOTS',len(list(M.glob('*.png'))),flush=True)
