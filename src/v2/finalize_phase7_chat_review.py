from pathlib import Path
import csv,json,hashlib,shutil,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];V=R/'results/v2';S=V/'phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');A=R/'docs/V2/artifacts/phase7';B=R/'docs/V2/artifacts/phase67_scaling'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assets=read(S/'review_asset_manifest.csv')
teal='#087f83';blue='#477caf';gray='#8492a2';gold='#d99837';dark='#17273a'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'mathtext.fontset':'stix','svg.fonttype':'path'})
def save(f,id,title,src,kind='conceptual',folder='figures'):
 f.savefig(S/folder/(id+'.png'),dpi=240,bbox_inches='tight',pad_inches=.16);f.savefig(S/folder/(id+'.svg'),bbox_inches='tight',pad_inches=.16);plt.close(f)
 assets.append(dict(id=id,title=title,kind=kind,path=f'{folder}/{id}.png',source=src))
def table(id,title,head,rr):
 rows=[dict(zip(head,r)) for r in rr];write(S/'plot_sources'/f'{id}.csv',rows)
 f,ax=plt.subplots(figsize=(10,max(2,.42*len(rr)+1.2)));ax.axis('off');tb=ax.table(cellText=rr,colLabels=head,loc='center',cellLoc='center');tb.auto_set_font_size(False);tb.set_fontsize(10);tb.scale(1,1.5)
 for (i,j),cell in tb.get_celld().items():
  cell.set_edgecolor('#dbe4ed');cell.set_facecolor(dark if i==0 else '#edf4f6' if i%2 else 'white');cell.set_text_props(color='white' if i==0 else dark)
 ax.set_title(title,loc='left',fontweight='bold');save(f,id,title,f'plot_sources/{id}.csv','table','tables')
def metrics(p,method,h=3,g='all'):
 return next(r for r in read(p) if r['method']==method and float(r['horizon_s'])==h and r['group']==g)
road=[('1','Road and lane perception'),('2','Calibration and metric geometry'),('3','Occupancy / free space'),('4','Custom temporal tracking'),('5','Persistent actor world state'),('6','Motion-state estimation'),('7','Trajectory prediction'),('8','Uncertainty and path conflict'),('9','CARLA validation'),('10','Personal generalization'),('11','Ablations / failure database'),('12','Report, demo and defense')]
f,ax=plt.subplots(figsize=(8,7));ax.axis('off');ax.set_xlim(0,1);ax.set_ylim(0,12)
for i,(n,t) in enumerate(road):
 y=11-i;ax.add_patch(FancyBboxPatch((.03,y+.05),.94,.8,boxstyle='round,pad=.01',fc='#e9f4f4' if n=='7' else '#f1f4f7',ec=teal if n=='7' else '#dbe4ed'));ax.text(.07,y+.45,n,va='center',fontweight='bold');ax.text(.15,y+.45,t,va='center',fontweight='bold' if n=='7' else 'normal')
save(f,'F24','Complete 12-phase roadmap','DriveScene_v2_Assignment.pdf')
write(S/'plot_sources/F24.csv',[dict(phase=n,title=t) for n,t in road])
f,ax=plt.subplots(figsize=(7,4));ax.axis('off');ax.set_xlim(-1.4,5.1);ax.set_ylim(-.9,6)
for j,l in enumerate(['Local dx','Local dy','Time','Sigma','Range']):ax.text(j+.5,5.3,l,ha='center',fontsize=10)
for i,l in enumerate(['t-3','t-2','t-1','t0','Padding']):
 y=4-i;ax.text(-.15,y+.5,l,ha='right',va='center')
 for j in range(5):
  ax.add_patch(Rectangle((j+.04,y+.04),.92,.92,fc='#dcece9' if i<4 else '#e6e9ed',ec='white'));ax.text(j+.5,y+.5,'0' if i==4 or (i==3 and j in [0,1,2]) else 'x',ha='center',va='center')
ax.text(2.5,-.4,'Validity mask = [1, 1, 1, 1, 0]',ha='center');save(f,'F25','Padded sequence and validity mask','Conceptual 5 x 5 sequence; feature_schema.json')
# Proper parallel static and recurrent branches, replacing sequential conceptual draft F06 only by additional precise diagram.
f,ax=plt.subplots(figsize=(8,6));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,6)
def block(x,y,w,h,txt,c=teal):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.05',fc='#f2f7f7',ec=c));ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=11)
def arrow(x,y,xx,yy):ax.annotate('',xy=(xx,yy),xytext=(x,y),arrowprops={'arrowstyle':'->','color':gray})
block(.45,4.8,3,.7,'46 static features',blue);block(4.55,4.8,3,.7,'5 × 5 sequence + mask');block(.45,3.55,3,.75,'Linear + ReLU\n46 → 48 → 32',blue);block(4.55,3.55,3,.75,'GRU / LSTM\n5 → 32')
arrow(1.95,4.8,1.95,4.3);arrow(6.05,4.8,6.05,4.3);block(2,2.25,4,.65,'Concatenate + query time: 65');arrow(1.95,3.55,3.2,2.9);arrow(6.05,3.55,4.8,2.9)
block(2,1.15,4,.65,'Shared decoder: 65 → 48 → 2',blue);arrow(4,2.25,4,1.8);block(2,.05,4,.65,'Average velocity × elapsed time');arrow(4,1.15,4,.7)
ax.set_title('Actual recurrent trajectory predictor',loc='left',fontweight='bold');save(f,'F26','Parallel static and recurrent branches','phase7_temporal_train.py; MLP-only skips sequence branch')
# LSTM information flow, no learned gates implied.
f,ax=plt.subplots(figsize=(8,4));ax.axis('off');ax.set_xlim(0,8);ax.set_ylim(0,4)
ax.add_patch(FancyBboxPatch((.8,.4),6.4,3.2,boxstyle='round,pad=.1',fc='#f3f8f7',ec=teal));ax.plot([.2,7.8],[3.1,3.1],color=gray,lw=2);ax.text(.2,3.35,'previous cell');ax.text(7.8,3.35,'new cell',ha='right')
for x,l in [(1.7,'Forget'),(3.1,'Input'),(4.5,'Candidate'),(6.0,'Output')]:block(x-.5,.9,1,.55,l,blue)
for x,y,l in [(1.7,3.1,'×'),(3.8,2.1,'×'),(4.4,3.1,'+'),(6.2,2.0,'×')]:
 ax.scatter([x],[y],s=450,c='white',edgecolor=teal,zorder=3);ax.text(x,y,l,ha='center',va='center',fontsize=15,zorder=4)
for x,y,xx,yy in [(1.7,1.45,1.7,2.8),(3.1,1.45,3.6,1.95),(4.5,1.45,4,1.95),(3.8,2.3,4.4,2.8),(6,1.45,6.15,1.8),(6.2,3.1,6.2,2.2),(6.45,2,7.8,2)]:arrow(x,y,xx,yy)
ax.text(7.8,1.7,'hidden state',ha='right');ax.text(4,.15,'Current input and previous hidden state feed all gates',ha='center');ax.set_title('LSTM memory-cell concept',loc='left');save(f,'F27','LSTM memory cell','conceptual LSTM update; not measured')
rows=[dict(model=m,parameters=n) for m,n in [('MLP',5554),('GRU',10834),('LSTM',12082)]];write(S/'plot_sources/F28.csv',rows);f,ax=plt.subplots(figsize=(7,3));ax.barh([r['model'] for r in rows],[r['parameters'] for r in rows],color=teal);ax.invert_yaxis();ax.set_xlabel('Trainable parameters');ax.set_title('Actual model sizes');save(f,'F28','Trainable parameter counts','temporal_train_summary.json','measured')
rows=[dict(partition=p,original=o,expanded=n) for p,o,n in [('Train',2733,15238),('Development',1398,1398),('Test',1642,3370)]];write(S/'plot_sources/F29.csv',rows)
f,ax=plt.subplots(figsize=(7,3.6));x=np.arange(3);ax.bar(x-.18,[r['original'] for r in rows],.36,label='Original',color=gray);ax.bar(x+.18,[r['expanded'] for r in rows],.36,label='Expanded',color=teal);ax.set_xticks(x,[r['partition'] for r in rows]);ax.set_ylabel('Supported windows');ax.legend(frameon=False);ax.set_title('Dataset scaling');save(f,'F29','Trajectory dataset scaling','data summaries','measured')
rows=[dict(stage=p,n=n) for p,n in [('Metric rows',6378),('History',5620),('Complete query window',4587),('Reference support',2733)]];write(S/'plot_sources/F30.csv',rows);f,ax=plt.subplots(figsize=(7.5,3));ax.barh([z['stage'] for z in rows],[z['n'] for z in rows],color=teal);ax.invert_yaxis();ax.set_xlabel('Original training rows');ax.set_title('Eligibility funnel');save(f,'F30','Original training eligibility','train_summary.json','measured')
for n,id in [(8,'F31'),(12,'F32')]:
 f,ax=plt.subplots(figsize=(7,4));a=np.ones((n,n));np.fill_diagonal(a,0);from matplotlib.colors import ListedColormap
 ax.imshow(a,cmap=ListedColormap([gold,teal]),aspect='auto');ax.set_xticks(range(n),[f'L{i+1}' for i in range(n)]);ax.set_yticks(range(n),[f'Fold {i+1}' for i in range(n)]);ax.set_title(f'{n} recording-log-held-out folds (illustrative)',loc='left');save(f,id,f'{n}-fold grouped validation','conceptual fold layout')
# Supplemental tables cover the in-chat structured displays.
table('T04','Partition design',['Partition','Original scenes','Expanded scenes'],[['Train',32,194],['Development',19,19],['Test',25,58],['Training logs',8,12],['Test logs',5,7]])
table('T05','46 static feature categories',['Category','Count'],[['Ego velocity and actor position',4],['Uncertainty / range / history',4],['Depth, geometry, detection',7],['Classical velocities',8],['Most recent changes',8],['Earliest changes',8],['Net over path',1],['Class indicators',6]])
table('T06','Neural training protocol',['Parameter','Value'],[['Optimizer','AdamW'],['Learning rate','0.002'],['Weight decay','0.001'],['Epochs',30],['Max batch',128],['Gradient clip',5],['Seed',42],['Smooth L1 beta',1],['Endpoint weight','0.5']])
table('T07','Frozen model promotion criteria',['Metric','Gate'],[['Motion ADE','≥ 5% lower than best hold / CV-HGB'],['Motion FDE','≥ 5% lower than best hold / CV-HGB'],['Absolute ADE','≤ 102% of CV-HGB'],['Absolute FDE','≤ 102% of CV-HGB'],['Moving FDE','≤ 105% of best CV-KF / CV-HGB']])
for id,title,file,ms in [('T08','Original neural OOF',A/'temporal_train_metrics.csv',['hold','cv_kf','cv_hgb','mlp','gru','lstm']),('T09','Original development',A/'refinement_development_metrics.csv',['cv_hgb','lstm','lstm_last2_stress','blend'])]:
 table(id,title,['Model','Abs ADE','Abs FDE','Motion ADE','Motion FDE'],[[m]+[f'{float(metrics(file,m)[k]):.3f}' for k in ['absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']] for m in ms])
table('T10','Expanded supported window counts',['Partition','Scenes','Frames','History','Complete','Supported'],[[x,*[q[k] for k in ['scenes','frames']],*[q['trajectory_counts'][k] for k in ['history_rows','complete_query_window','supported']]] for x in ['train','development','test'] for q in [json.loads((V/f'phase67_scaling_data_{x}/summary.json').read_text())]])
sel=json.loads((V/'phase67_scaling_models/train_selection.json').read_text())
table('T11','Nested scale subsets',['Scenes','Velocity labels','Trajectory labels','Logs'],[[z['size'],z['velocity_labeled'],z['trajectory_labeled'],z['logs']] for z in sel['counts']])
table('T12','Final expanded LSTM promotion gates',['Metric','Threshold','Actual','Result'],[['Motion ADE','≤ 1.547793','1.548777','FAIL'],['Motion FDE','≤ 2.707297','2.710761','FAIL'],['Absolute ADE','≤ 5.801037','5.656683','PASS'],['Absolute FDE','≤ 6.664220','6.473036','PASS'],['Moving FDE','≤ 10.995380','9.745528','PASS']])
cases=read(S/'plot_sources/camera_cases.csv')
table('T13','Measured trajectory examples',['Case','Scene / frame','CV-HGB ADE','LSTM ADE'],[[z['case'],z['scene']+' / '+z['frame'],f'{float(z["cv_ade"]):.3f}',f'{float(z["lstm_ade"]):.3f}'] for z in cases])
table('T14','Complete roadmap',['Phase','Subject'],road)
table('T15','Forecast horizons',['Nominal seconds','Future steps'],[[1,2],[2,4],[3,6]])
table('T16','Evaluation metrics',['Metric','Meaning'],[['Absolute ADE','Average position error'],['Absolute FDE','Final position error'],['Displacement ADE','Average motion-only error'],['Displacement FDE','Final motion-only error']])
# Correct full LaTeX syntax; preserve exact matrix row breaks and actual display structures.
p=S/'equations/equations.tex';t=p.read_text();eq=dict((tag,body) for body,tag in re.findall(r'\\begin\{equation\*\}\n(.*?)\\tag\{(.*?)\}\n\\end\{equation\*\}',t,re.S))
assert len(eq)==31
eq['7.3']=r'\mathbf{v}(t)=\frac{d\mathbf{p}(t)}{dt}=\begin{bmatrix}v_x(t)\\v_y(t)\end{bmatrix}'
eq['7.6']=r'\hat{\mathbf{T}}=\begin{bmatrix}\hat x_1&\hat y_1\\\hat x_2&\hat y_2\\\hat x_3&\hat y_3\\\hat x_4&\hat y_4\\\hat x_5&\hat y_5\\\hat x_6&\hat y_6\end{bmatrix}\in\mathbb{R}^{6\times2}'
eq['7.11']=r'\begin{aligned}\hat{\mathbf p}_k&=\tilde{\mathbf p}_0+\hat{\mathbf d}_k\\\mathbf p_k&=\mathbf p_0+\mathbf d_k\end{aligned}'
eq['7.12']=r'\mathbf e_k^{\mathrm{abs}}=\underbrace{\tilde{\mathbf p}_0-\mathbf p_0}_{\text{initial position error}}+\underbrace{\hat{\mathbf d}_k-\mathbf d_k}_{\text{motion prediction error}}'
eq['7.25']=r'\rho(e)=\begin{cases}\frac{1}{2}e^2,&|e|<1\\|e|-\frac{1}{2},&|e|\geq1\end{cases}'
eq['7.26']=r'\begin{aligned}\mathcal L={}&\operatorname{SmoothL1}(\hat{\mathbf D},\mathbf D)\\&+\frac{1}{2}\operatorname{SmoothL1}(\hat{\mathbf d}_T,\mathbf d_T)\end{aligned}'
extra={'7.S1':r'\begin{aligned}\mathbf p(t+\tau)-\mathbf p(t)&=\int_t^{t+\tau}\mathbf v_0\,ds\\&=\mathbf v_0\tau\end{aligned}','7.S2':r'\operatorname{ADE}_{\mathrm{abs}}=\frac{1}{T}\sum_{k=1}^{T}\sqrt{(\hat x_k-x_k)^2+(\hat y_k-y_k)^2}','7.S3':r'\mathbf s_j=\begin{bmatrix}\Delta x_j^{\mathrm{local}}\\\Delta y_j^{\mathrm{local}}\\\Delta t_j\\\sigma_j\\r_j\end{bmatrix}','7.S4':r'\mathbf x\in\mathbb R^{46}','7.S5':r'\frac{3.273385-3.187905}{3.273385}\times100\approx2.61\%'}
eq.update(extra)
p.write_text(r'\documentclass{article}'+'\n'+r'\usepackage{amsmath,amssymb,bm}'+'\n'+r'\begin{document}'+'\n'+''.join(r'\begin{equation*}'+'\n'+v+r'\tag{'+k+'}\n'+r'\end{equation*}'+'\n' for k,v in eq.items())+r'\end{document}'+'\n')
# Preview graphics for additional equations; full matrices/cases are stored in TeX for true typesetting.
for k,e in [('7.S1',r'\mathbf{p}(t+\tau)-\mathbf{p}(t)=\int_t^{t+\tau}\mathbf{v}_0\,ds=\mathbf{v}_0\tau'),('7.S2',extra['7.S2']),('7.S4',r'\mathbf{x}\in\mathbb{R}^{46}'),('7.S5',extra['7.S5'])]:
 f,ax=plt.subplots(figsize=(9,1.5));ax.axis('off');ax.text(.5,.5,'$'+e+'$',ha='center',va='center',fontsize=20);save(f,'E'+k.replace('.','_'),'Equation '+k,'equations/equations.tex','equation','equations')
f,ax=plt.subplots(figsize=(8,3));ax.axis('off');ax.set_xlim(0,1);ax.set_ylim(0,1);ax.text(.28,.5,r'$\mathbf{s}_j=$',ha='right',va='center',fontsize=23)
for y,l in zip(np.linspace(.82,.18,5),[r'\Delta x_j^{\mathrm{local}}',r'\Delta y_j^{\mathrm{local}}',r'\Delta t_j',r'\sigma_j',r'r_j']):ax.text(.5,y,'$'+l+'$',ha='center',va='center',fontsize=20)
ax.plot([.35,.32,.32,.35],[.94,.94,.06,.06],color=dark);ax.plot([.65,.68,.68,.65],[.94,.94,.06,.06],color=dark);save(f,'E7_S3','Equation 7.S3','equations/equations.tex','equation','equations')
# High-quality actual photo contact sheet alongside untouched originals.
im=Image.new('RGB',(1000,3*610),'white');dr=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
for j,z in enumerate(cases):
 ph=Image.open(S/z['overlay']).convert('RGB');ph.thumbnail((1000,560));y=j*610;im.paste(ph,((1000-ph.width)//2,y+42));dr.text((12,y+5),z['case']+' | '+z['scene']+' / '+z['frame'],font=font,fill=dark)
im.save(S/'figures/camera_contact_sheet.png');assets.append(dict(id='CAM_sheet',title='Actual camera cases contact sheet',kind='measured_overlay',path='figures/camera_contact_sheet.png',source='camera_cases.csv + overlays'))
# Small in-chat preview exactly derived from actual saved overlays.
out=Image.new('RGB',(200,3*126),'white');draw=ImageDraw.Draw(out)
for i,z in enumerate(cases):
 ph=Image.open(S/z['overlay']).convert('RGB');ph.thumbnail((200,112));y=i*126;out.paste(ph,((200-ph.width)//2,y+13));draw.text((2,y),z['case']+' | '+z['scene'],fill=dark)
out.save(S/'figures/camera_chat_preview.jpg',quality=12,optimize=True)
# Save source schema and summary records for source verification.
for n in ['temporal_train_feature_schema.json','temporal_train_summary.json','train_summary.json','final_audit_summary.json','final_archive_summary.json','temporal_train_audit.json','development_audit_summary.json']:
 shutil.copy2(A/n,S/'source_inputs'/n)
for n in ['phase7_frozen_split.json','phase67_scaling_split.json','phase7_frozen_test_selection.json']:
 p=R/'configs/v2'/n
 if p.exists():shutil.copy2(p,S/'source_inputs'/n)
shutil.copy2(Path(__file__),S/'finalize_phase7_chat_review.py')
write(S/'review_asset_manifest.csv',assets)
status={'status':'DRAFT_AWAITING_USER_REVIEW','no_phase7_pdf':True,'no_new_training_or_inference':True,'assets':len(assets),'math_standard':'Full AMS LaTeX display equations with numbered tags, fractions, aligned derivations, matrices and cases. PNG/SVG mathtext previews are approximations where indicated; compile true LaTeX for final guide, visually inspect actual page layout. No PDF authorized by chat review.','notes':'Conceptual static redraws not pixel-identical chat graphics. Actual measured plots from frozen sources; camera originals hash verified. Supplement retains all slider inputs in CSV; three representative render states. Full upstream/raw archives retained separately. External backup outstanding.'}
(S/'review_status.json').write_text(json.dumps(status,indent=2))
inv=[dict(path=str(f.relative_to(S)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(S.rglob('*')) if f.is_file() and f.name!='inventory.csv'];write(S/'inventory.csv',inv)
for f in S.rglob('*'):
 if f.is_file():
  dest=W/f.relative_to(S);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dest)
for z in inv:assert sha(W/z['path'])==sha(S/z['path'])==z['sha256']
print('FINAL DRAFT',len(assets),'assets',len(inv),'inventoried files',sum(z['bytes'] for z in inv),'bytes')
print('TEX',len(eq),'numbered formulas')
