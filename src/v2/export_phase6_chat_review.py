"""Phase6 approved chat review preservation. No PDF, no experimental changes."""
from pathlib import Path
import csv,json,hashlib,shutil,math,collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle,FancyArrowPatch,Circle
from PIL import Image,ImageDraw
R=Path('/home/michael/DriveScene-phase6');V=R/'results/v2';D=V/'phase6_review_draft_v2';O=V/'phase6_review_graphics';O.mkdir(exist_ok=False)
for n in ['figures','tables','equations','plot_sources','camera','videos','additional_visuals','source_scripts']:(O/n).mkdir()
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
def dump(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':200,'mathtext.fontset':'dejavusans'})
INK='#17273a';TEAL='#087f83';BLUE='#548abf';GREEN='#55a68c';PURPLE='#ad79c2';AMBER='#c69e52';RED='#bd737a';GRAY='#8996a6';LIGHT='#eaf3f5';DARK='#373e47'
M=[]
def save(f,id,title,kind,source,rows=None,group='figures',note=''):
 paths=[]
 for ext in ['png','svg']:
  p=O/group/(id+'.'+ext);f.savefig(p,bbox_inches='tight',pad_inches=.15,facecolor='white');paths.append(str(p.relative_to(O)))
 plt.close(f)
 cp=''
 if rows is not None:
  p=O/'plot_sources'/(id+'.csv');write(p,rows);cp=str(p.relative_to(O))
 M.append(dict(id=id,title=title,kind=kind,png=paths[0],svg=paths[1],source=source,plot_csv=cp,table_csv='',note=note,pdf_required=True))
def canvas(t,w=9,h=4):
 f,a=plt.subplots(figsize=(w,h));a.set(xlim=(0,10),ylim=(0,5));a.axis('off');a.set_title(t,weight='bold',color=INK,fontsize=15,pad=12);return f,a
def box(a,x,y,w,h,t,c=LIGHT,fs=10):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03,rounding_size=.1',fc=c,ec='#bacbd2'));a.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=fs,color='white' if c==TEAL else INK)
def arr(a,x,y,u,v,c=GRAY):
 a.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',mutation_scale=13,lw=1.6,color=c))
def flow(id,t,labels,vertical=False):
 f,a=canvas(t,9,6 if vertical else 3.6)
 if vertical:
  h=4.45/len(labels)
  for i,l in enumerate(labels):
   y=4.65-(i+1)*h;box(a,1.5,y,7,h-.13,l,TEAL if i==len(labels)-1 else LIGHT,10)
   if i<len(labels)-1:arr(a,5,y,5,y-.13)
 else:
  w=9.4/len(labels)
  for i,l in enumerate(labels):
   x=.3+i*w;box(a,x,1.65,w-.18,1.7,l,TEAL if i==len(labels)-1 else LIGHT,10)
   if i<len(labels)-1:arr(a,x+w-.18,2.5,x+w,2.5)
 save(f,id,t,'conceptual','Chat '+id)
def chart(id,t,rows,key,series,source,kind='bar',ylabel='',group='figures'):
 f,a=plt.subplots(figsize=(9,4.7));x=np.arange(len(rows));cols=[BLUE,GREEN,PURPLE,AMBER,GRAY]
 for i,(k,l) in enumerate(series):
  y=[float(r[k]) for r in rows]
  if kind=='line':a.plot(x,y,'o-',label=l,c=cols[i])
  else:
   w=.8/len(series);a.bar(x+(i-(len(series)-1)/2)*w,y,w,label=l,color=cols[i])
 a.set_xticks(x);a.set_xticklabels([r[key] for r in rows],rotation=18 if len(rows)>5 or max(map(lambda r:len(str(r[key])),rows))>18 else 0,ha='right' if len(rows)>5 or max(map(lambda r:len(str(r[key])),rows))>18 else 'center');a.set_title(t,weight='bold',color=INK);a.set_ylabel(ylabel);a.grid(axis='y',alpha=.18);a.axhline(0,c=GRAY,lw=.6)
 if len(series)>1:a.legend(frameon=False)
 f.tight_layout();save(f,id,t,'measured' if not source.startswith('Illustrative') else 'conceptual',source,rows,group)
def car(a,x,y,w=.7,h=1,c=GREEN,alpha=1):
 a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.01,rounding_size=.09',fc=c,ec='#d7e5eb',alpha=alpha));a.add_patch(Rectangle((x-w*.32,y+h*.08),w*.64,h*.18,fc='#c9d8e1',alpha=alpha))
def road(a,x,y,w,h):
 a.add_patch(Rectangle((x,y),w,h,fc=DARK));a.plot([x+w/2]*2,[y,y+h],ls='--',color='#c8d0d6');a.plot([x+.12*w]*2,[y,y+h],c='#e3e8ea');a.plot([x+.88*w]*2,[y,y+h],c='#e3e8ea')
def cards(id,title,rows,group='additional_visuals'):
 f,a=canvas(title,9,4);n=len(rows);cols=2 if n<=4 else 3;nr=math.ceil(n/cols)
 for i,(l,v) in enumerate(rows):
  x=.35+(i%cols)*9.5/cols;y=4.65-(i//cols+1)*4.3/nr;box(a,x,y,9.1/cols,4.1/nr,v+'\n'+l,LIGHT,12)
 save(f,id,title,'summary','Chat '+id,group=group)
flow('F01','DriveScene progression',['1 Semantic segmentation','2 Metric depth and geometry','3 BEV occupancy','4 Temporal tracking','5 Persistent actor state','6 Metric motion estimation','7 Future trajectory forecasting'],True)
f,a=canvas('Apparent motion caused by ego motion')
for i,x in enumerate([.5,5.2]):
 road(a,x,.4,4.3,4.1);car(a,x+2.15,3.7,1,1.0);car(a,x+2.15,1.0+i*.75,1,.9,BLUE);a.annotate('',(x+3.2,3.1),(x+3.2,1.45+i*.75),arrowprops=dict(arrowstyle='<->',color=AMBER));a.text(x+3.3,2.35+i*.25,['20 m','15 m'][i],color='white');a.text(x+2.15,.13,['t=0 s','t=1 s; ego moved 5 m'][i],ha='center')
save(f,'F02','Ego motion and stationary actor','conceptual','Chat F02')
def motioncase(id,e,v,group='figures'):
 f,a=canvas(f'Ego {e} m/s | actor {v} m/s',8,3.3);road(a,.4,1.5,9.2,2);car(a,2,2.5,1.2,.7,BLUE);car(a,7,2.5,1.2,.7,GREEN);arr(a,2,3.8,2+e*.12,3.8,BLUE);arr(a,7,3.8,7+v*.12,3.8,GREEN);a.text(5,.7,f'Relative velocity = {v-e} m/s     |     Closing rate = {e-v} m/s',ha='center',weight='bold')
 save(f,id,'Interactive motion illustration','conceptual','Chat F03; same-lane example',group=group,note=f'ego={e}, actor={v}')
motioncase('F03',10,4);motioncase('X03_equal',10,10,'additional_visuals');motioncase('X03_away',4,10,'additional_visuals');motioncase('X03_stopped',10,0,'additional_visuals')
write(O/'plot_sources/F03_all_slider_states.csv',[dict(ego_mps=e,actor_mps=v,relative_mps=v-e,closing_mps=e-v) for e in range(21) for v in range(16)])
f,a=canvas('Camera backprojection');a.scatter(.8,2.5,s=120,c=BLUE);a.plot([.8,8.6],[2.5,4.1],c=BLUE,ls='--');a.plot([.8,8.6],[2.5,.9],c=BLUE,ls='--');a.add_patch(Rectangle((3.6,1.4),.4,2.2,fc=BLUE,alpha=.25));a.add_patch(Rectangle((7.4,1.9),1.4,1.5,fc=GREEN,alpha=.7));a.plot([.8,7.4],[2.5,3.05],c=AMBER,lw=2);a.scatter([3.8,7.4],[2.75,3.05],c=AMBER);a.text(.8,1.95,'Camera',ha='center');a.text(3.8,3.85,'Image plane (u,v)',ha='center');a.text(8.1,3.7,'Actor',ha='center');a.text(7.4,1.55,'Visible surface point',ha='center');a.annotate('Optical-axis depth z',(7.4,.65),(.8,.65),arrowprops=dict(arrowstyle='<->'),ha='left');save(f,'F04','Backprojection','conceptual','Chat F04')
f,a=canvas('Rigid coordinate transformations')
for i,(x,l) in enumerate([(1.6,'Camera'),(5,'Ego'),(8.4,'Global')]):
 box(a,x-1.25,.85,2.5,3.3,'');a.text(x,3.7,l,ha='center',weight='bold');arr(a,x,2.0,x+.85,2.0,RED);arr(a,x,2,x,3,GREEN);arr(a,x,2,x-.65,1.4,BLUE)
 if i<2:arr(a,x+1.3,2.5,x+2.1,2.5)
save(f,'F05','Coordinate frames','conceptual','Chat F05')
chart('F06A','Illustrative noisy position',[dict(t=i*.5,truth=30,measured=v) for i,v in enumerate([30,28,32,29,31,28])],'t',[('truth','True position'),('measured','Noisy position')],'Illustrative values from chat',kind='line',ylabel='m')
chart('F06B','Illustrative finite-difference velocity',[dict(t=(i+1)*.5,v=v) for i,v in enumerate([-4,8,-6,4,-6])],'t',[('v','Estimated velocity')],'Illustrative values from chat',ylabel='m/s')
f,a=canvas('Relative velocity and radial closing');a.scatter([2,7],[1,3.9],s=210,c=[BLUE,GREEN]);a.plot([2,7],[1,3.9],ls='--',c=AMBER);arr(a,2,1,2,2.7,BLUE);arr(a,7,3.9,8.6,3.9,GREEN);arr(a,7,3.9,8.6,2.2,PURPLE);a.text(2,.6,'Ego');a.text(7,4.3,'Actor');a.text(3.5,2.55,'Line of sight',color=AMBER);a.text(2.1,2.5,'Ego v',color=BLUE);a.text(8.2,4.2,'Actor v',color=GREEN);a.text(8.2,1.8,'Relative v',color=PURPLE);save(f,'F07','Relative vector geometry','conceptual','Chat F07')
f,a=plt.subplots(figsize=(9,2.5));left=0
for label,n,c in [('Training',32,GREEN),('Development',19,BLUE),('Test',25,AMBER)]:
 a.barh([0],[n],left=left,color=c);a.text(left+n/2,0,f'{label}\n{n} scenes',ha='center',va='center',color='white',weight='bold');left+=n
a.set(xlim=(0,76),xticks=[],yticks=[],title='76 scenes | 3,058 keyframes | 17 logs');save(f,'F08','Data allocation','measured','configs/v2/phase6_frozen_split.json',[dict(partition=k,scenes=len(v),frames=sum(s['nbr_samples'] for s in v),logs=len({s['log_token'] for s in v})) for k,v in js(R/'configs/v2/phase6_frozen_split.json').items() if k in ['train','development','test']])
f,a=canvas('Centered annotation reference');a.plot([1,9],[1,1],c=GRAY)
for i,x in enumerate([1.5,5,8.5]):
 y=2+i*.6;a.scatter(x,y,s=150,c=GREEN if i!=1 else BLUE);a.plot([x,x],[1,y],ls='--',c=GRAY);a.text(x,.55,['Previous','Current','Next'][i],ha='center')
a.annotate('Centered reference interval',(8.5,4.4),(1.5,4.4),arrowprops=dict(arrowstyle='<->'),ha='left');a.plot([1.5,8.5],[2,3.2],ls='--',c=GREEN);save(f,'F09','Reference construction','conceptual','Chat F09')
f,a=plt.subplots(figsize=(8,4));t=np.arange(6);a.scatter(t,[1.4,1.3,3.3,3.0,5.1,4.7],c=BLUE);a.plot(t,1.1+.76*t,c=GREEN);a.set(xlabel='Time (illustrative)',ylabel='Global position (illustrative)',title='Weighted position-history regression');save(f,'F10','Weighted regression concept','conceptual','Chat F10')
flow('F11','Constant-velocity Kalman pipeline',['Previous state: position + velocity + covariance','Prediction: F and Q','Measurement update: metric point and K','Corrected state and covariance'],True)
def src(folder,name='comparison.csv'):return V/folder/name
def mrows(folder,methods,groups=['all'],name='metrics.csv'):
 a=read(src(folder,name));return [dict(method=m,**{g+'_v':next(r['vector_mae_mps'] for r in a if r['method']==m and r.get('group','all')==g) for g in groups},**{g+'_c':next(r['closing_mae_mps'] for r in a if r['method']==m and r.get('group','all')==g) for g in groups}) for m in methods]
base=['zero','fd','ema','wls','cv_kf'];names={'zero':'Stationary','fd':'Finite difference','ema':'EMA','wls':'WLS','cv_kf':'CV Kalman','hgb_l1':'HGB','extra_trees':'Extra Trees','ridge':'Ridge','mlp':'MLP','previous_gate':'Previous gate','fixed_scale_0.25':'Fixed 0.25','learned_gate_0.7':'Learned hard 0.7','learned_soft':'Learned soft','shrink_2.0':'Noise shrinkage 2'}
def pretty(a):
 return [dict(**r,label=names.get(r['method'],r['method'])) for r in a]
for id,folder,title in [('F12','phase6_motion_pilot','80-frame pilot'),('F13','phase6_motion_train','Full training classical comparison')]:
 chart(id,title,pretty(mrows(folder,base,name='comparison.csv')),'label',[('all_v','Velocity MAE')],str(src(folder).relative_to(R)),ylabel='m/s')
def groupchart(id,title,folder,groups,methods,name='metrics.csv',ylabel='m/s'):
 a=read(src(folder,name));rows=[dict(group=g,**{m:next(r['vector_mae_mps'] for r in a if r['method']==m and r['group']==g) for m in methods}) for g in groups];chart(id,title,rows,'group',[(m,names.get(m,m)) for m in methods],str(src(folder,name).relative_to(R)),ylabel=ylabel)
groupchart('F14','Training speed subgroups','phase6_geometry_train',['stationary','slow','moving'],['zero','cv_kf'])
flow('F15','Adaptive motion gating',['Kalman velocity +\n19 causal features','Logistic classifier\nmotion score','Multiply velocity\nby gate weight'],False)
f,a=plt.subplots(figsize=(8,4));x=np.linspace(0,4,101);a.plot(x,(x>=1.5).astype(float),c=PURPLE,label='Hard gate');a.plot(x,np.clip(x-1.5,0,1),c=GREEN,label='Soft shrinkage');a.axhline(.25,c=BLUE,ls='--',label='Fixed 0.25');a.set(xlabel='Motion evidence (illustrative)',ylabel='Weight',ylim=(-.05,1.1),title='Adaptive scaling policies');a.legend(frameon=False);save(f,'F16','Adaptive scaling','conceptual','Chat F16')
chart('F17','Representative adaptive training points',pretty(mrows('phase6_adaptive_train',['zero','shrink_2.0','fixed_scale_0.25','learned_soft','learned_gate_0.7'])),'label',[('all_v','Velocity MAE')],'phase6_adaptive_train/metrics.csv',ylabel='m/s')
chart('F18','Adaptive development results',pretty(mrows('phase6_adaptive_development',['zero','cv_kf','fixed_scale_0.25','learned_gate_0.7'])),'label',[('all_v','Velocity MAE'),('all_c','Closing MAE')],'phase6_adaptive_development/metrics.csv',ylabel='m/s')
f,a=canvas('Missing-observation propagation');road(a,3.5,.3,3,4.4);car(a,5,.85,.7,.6,BLUE)
for y,c,l,al in [(2,GREEN,'Last observation',1),(2.55,AMBER,'Scaled CV',.5),(4,PURPLE,'Full CV',.45)]:
 car(a,5,y,.8,.65,c,al);a.text(6.7,y,l,va='center')
arr(a,5,2.3,5,3.6,PURPLE);save(f,'F19','Missing actor propagation','conceptual','Chat F19')
gapd=read(src('phase6_gap_development'));gapt=read(src('phase6_final_audit','verified_gap_comparison.csv'));gm=['hold','cv_raw_anchor','cv_scaled_025'];gn=['Stationary','Full CV','Scaled CV']
rr=[dict(method=l,dev=next(r['mean_error_m'] for r in gapd if r['method']==m and r['scenario']=='all' and r['age_bin']=='all'),test=next(r['mean_error_m'] for r in gapt if r['method']==m and r['scenario']=='all')) for m,l in zip(gm,gn)]
chart('F20','Gap propagation error',rr,'method',[('dev','Development'),('test','Held-out')],'phase6_gap_development/comparison.csv + phase6_final_audit/verified_gap_comparison.csv',ylabel='m')
rr=[dict(method=l,**{s:next(r['mean_error_m'] for r in gapt if r['method']==m and r['scenario']==s) for s in ['natural','masked']}) for m,l in zip(gm,gn)]
chart('F21','Natural vs artificial gaps',rr,'method',[('natural','Natural'),('masked','Masked')],'phase6_final_audit/verified_gap_comparison.csv',ylabel='m')
f,a=canvas('Image geometry and stationary projection')
for i,x in enumerate([.35,5.2]):
 a.add_patch(Rectangle((x,.75),4.45,3.6,fc=DARK));a.plot([x,x+1.8],[.75,2.9],c=GRAY);a.plot([x+4.45,x+2.7],[.75,2.9],c=GRAY);w=1.1+i*.75;h=.8+i*.7;a.add_patch(Rectangle((x+2.2-w/2,2-h/2),w,h,fc=GREEN,ec='#b2e4ce'));a.text(x+2.2,.3,['Previous frame','Current frame'][i],ha='center')
 if i:a.add_patch(Rectangle((x+1.55,1.6),1.3,.8,fill=False,ec=AMBER,ls='--'))
save(f,'F22','Image geometry evidence','conceptual','Chat F22')
f,a=canvas('46 causal numerical features',9,3.8);x=.4
for n,l,c in [(15,'Current geometry and reliability',BLUE),(8,'Classical estimates',GREEN),(16,'History residuals',PURPLE),(1,'Path',AMBER),(6,'Class',GRAY)]:
 for j in range(n):a.add_patch(Rectangle((x,3.2),.18,.65,fc=c));x+=.2
for i,(n,l,c) in enumerate([(15,'Current geometry / reliability',BLUE),(8,'Classical components',GREEN),(16,'History residuals',PURPLE),(1,'Path consistency',AMBER),(6,'Class encoding',GRAY)]):
 a.add_patch(Rectangle((.8,2.6-i*.45),.25,.25,fc=c));a.text(1.2,2.72-i*.45,f'{n}: {l}',va='center')
save(f,'F23','Feature allocation','conceptual','phase6_geometry_train/feature_schema.json')
f,a=plt.subplots(figsize=(6,3.5));a.scatter(range(6),[1,1.5,2,2.7,2.5,4],c=BLUE);a.plot([0,5],[.9,3.7],c=GREEN);a.set(title='Ridge regression (conceptual)',xlabel='Feature',ylabel='Target');save(f,'F24A','Ridge','conceptual','Chat F24A')
for id,title,boost in [('F24B','Extra Trees',False),('F24C','Gradient boosting',True)]:
 f,a=canvas(title,8,3.8)
 for i,x in enumerate([1.7,5,8.3]):
  for dx in [-.65,.65]:arr(a,x,3.8,x+dx,2.7);arr(a,x+dx,2.6,x+dx-.3,1.8);arr(a,x+dx,2.6,x+dx+.3,1.8)
  a.scatter([x],[3.9],s=120,c=BLUE);a.scatter([x-.65,x+.65],[2.7,2.7],s=75,c=GREEN);a.text(x,1.2,f'Tree {i+1}',ha='center')
  if boost and i<2:arr(a,x+.8,4.4,x+2.5,4.4,PURPLE)
 a.text(5,.4,'Sequential additive corrections' if boost else 'Average randomized tree predictions',ha='center');save(f,id,title,'conceptual','Chat '+id)
f,a=canvas('MLP: 46 → 32 → 16 → 2',8,4);xs=[1,3.5,6,9];ys=[np.linspace(.7,4.3,k) for k in [6,8,5,2]]
for i in range(3):
 for y in ys[i]:
  for z in ys[i+1]:a.plot([xs[i],xs[i+1]],[y,z],c=GRAY,alpha=.16)
for x,y,c in zip(xs,ys,[BLUE,PURPLE,PURPLE,GREEN]):a.scatter([x]*len(y),y,s=85,c=c,zorder=3)
for x,l in zip(xs,['46 inputs','32 hidden','16 hidden','2 outputs']):a.text(x,.18,l,ha='center')
save(f,'F24D','MLP architecture','conceptual','Chat F24D')
f,a=canvas('Two-component histogram gradient boosting',9,4.8);box(a,3.1,3.95,3.8,.7,'46 causal features');box(a,.6,1.95,4,1.25,'Forward velocity\nabsolute-error tree ensemble');box(a,5.4,1.95,4,1.25,'Lateral velocity\nabsolute-error tree ensemble');arr(a,5,3.95,2.6,3.2);arr(a,5,3.95,7.4,3.2);box(a,3,.4,4,.75,'Local velocity (vx, vy)',TEAL);arr(a,2.6,1.95,4.6,1.15);arr(a,7.4,1.95,5.4,1.15);save(f,'F25','HGB two-component architecture','conceptual','Chat F25')
f,a=plt.subplots(figsize=(8,4.6))
for i in range(8):
 for j in range(8):a.add_patch(Rectangle((j,i),.88,.78,fc=AMBER if i==j else GREEN))
a.set(xlim=(0,8),ylim=(8,0),xticks=np.arange(8)+.44,xticklabels=[f'Log {i+1}' for i in range(8)],yticks=np.arange(8)+.39,yticklabels=[f'Fold {i+1}' for i in range(8)],title='Leave-one-recording-log-out');a.text(4,8.55,'Green = fit; amber = held-out log',ha='center');save(f,'F26','Grouped cross-validation','conceptual','Chat F26')
models=['zero','cv_kf','ridge','extra_trees','hgb_l1','mlp']
chart('F27','Direct regression training OOF',pretty(mrows('phase6_geometry_train',models)),'label',[('all_v','Velocity MAE'),('all_c','Closing MAE')],'phase6_geometry_train/metrics.csv',ylabel='m/s')
rr=pretty(mrows('phase6_geometry_train',models,['stationary','moving']));chart('F28','Training motion subgroup trade-offs',rr,'label',[('stationary_v','Stationary'),('moving_v','Moving')],'phase6_geometry_train/metrics.csv',ylabel='m/s')
chart('F29','Direct regression development',pretty(mrows('phase6_geometry_development',['zero','cv_kf','previous_gate','hgb_l1'])),'label',[('all_v','Velocity MAE'),('all_c','Closing MAE')],'phase6_geometry_development/metrics.csv',ylabel='m/s')
cards('F30','Held-out cache inventory',[('Scenes','25'),('Keyframes','1,009'),('Detections','9,920'),('Valid metric points','9,898')],'figures')
q=js(src('phase6_final_audit','summary.json'));obs=js(src('phase6_motion_test','summary.json'))['counts']
f,a=plt.subplots(figsize=(8,3.9));ll=['Observed tracks','Valid metric','Sufficient history','Common labeled'];nn=[obs['observed'],q['metric_observed_rows'],q['all_history_rows'],q['common_labeled']];a.barh(ll,nn,c=TEAL) if False else a.barh(ll,nn,color=TEAL);a.invert_yaxis();a.set(xlim=(0,4400),title='Evaluation population')
for i,n in enumerate(nn):a.text(n+30,i,str(n),va='center')
save(f,'F31','Evaluation population','measured','phase6_motion_test/summary.json + phase6_final_audit/summary.json',[dict(stage=l,n=n) for l,n in zip(ll,nn)])
test=read(src('phase6_final_audit','verified_comparison.csv'));rr=pretty(mrows('phase6_motion_test',base,name='comparison.csv')+mrows('phase6_final_audit',['hgb_l1'],name='verified_comparison.csv'))
chart('F32','Final held-out comparison',rr,'label',[('all_v','Velocity MAE'),('all_c','Closing MAE')],'phase6_motion_test/comparison.csv + phase6_final_audit/verified_comparison.csv',ylabel='m/s')
rr=[dict(group=g,n=int(next(r['n'] for r in test if r['method']=='zero' and r['group']==g))) for g in ['stationary','slow','moving']];f,a=plt.subplots(figsize=(6,4));a.pie([r['n'] for r in rr],labels=[r['group'] for r in rr],autopct='%1.1f%%',colors=[BLUE,AMBER,GREEN]);a.set_title('Held-out motion composition',weight='bold');save(f,'F33','Motion composition','measured','phase6_final_audit/verified_comparison.csv',rr)
groupchart('F34','Held-out motion subgroups','phase6_final_audit',['stationary','slow','moving'],['zero','cv_kf','hgb_l1'],'verified_comparison.csv')
rr=[dict(metric=k,estimate=q[k+'_improvement']*100,lo=q[k+'_improvement_ci95'][0]*100,hi=q[k+'_improvement_ci95'][1]*100,gate=5) for k in ['vector','closing']];f,aa=plt.subplots(2,1,figsize=(8.7,3.7))
for a,r in zip(aa,rr):
 a.axvline(0,c=GRAY);a.axvline(5,c=RED,ls='--');a.axvspan(5,35,color=GREEN,alpha=.08);a.errorbar(r['estimate'],0,xerr=[[r['estimate']-r['lo']],[r['hi']-r['estimate']]],fmt='o',c=GREEN,capsize=5);a.set(xlim=(-5,35),yticks=[],title=f"{r['metric']} improvement {r['estimate']:.2f}% [{r['lo']:.2f}, {r['hi']:.2f}]")
f.tight_layout();save(f,'F35','Paired cluster bootstrap','measured','phase6_final_audit/summary.json',rr)
rr=[dict(log=f'Log {i+1}',token=r['log'],vector=100*(1-float(r['candidate_error_sum'])/float(r['zero_error_sum'])),closing=100*(1-float(r['candidate_closing_sum'])/float(r['zero_closing_sum']))) for i,r in enumerate(read(src('phase6_final_audit','log_paired_counts.csv')))]
chart('F36','Per-log improvement',rr,'log',[('vector','Velocity'),('closing','Closing rate')],'phase6_final_audit/log_paired_counts.csv',ylabel='%')
for id,title,g in [('F37','Range subgroups',['near','mid','far']),('F38','Class subgroups',['class_0','class_1','class_2','class_5','class_7']),('F39','Prior reference continuity',['same_prior_ref','other_prior_ref'])]:
 groupchart(id,title,'phase6_final_audit',g,['zero','cv_kf','hgb_l1'],'verified_comparison.csv')
sel=read(D/'plot_sources/selected_scenes.csv');chart('F40','Representative scene error',sel,'scene',[('vector_mae_mps','Scene MAE')],'phase6_review_draft_v2/plot_sources/selected_scenes.csv',ylabel='m/s')
cm=read(D/'camera_manifest.csv');primary={('scene-0376','21'):'41',('scene-1045','21'):'42',('scene-0377','23'):'43'}
for r in cm:
 for k,suffix,h in [('raw','A',r['source_sha256']),('overlay','B',r['overlay_sha256'])]:
  p=D/r[k];assert sha(p)==h
  if k=='raw':assert sha(Path(r['source']))==h
  t=O/'camera'/p.parent.name/p.name;t.parent.mkdir(exist_ok=True);shutil.copy2(p,t);assert sha(t)==h
  id='F'+primary[r['scene'],r['frame']]+suffix if (r['scene'],r['frame']) in primary else 'CAM_'+r['scene']+'_'+r['frame']+'_'+suffix
  M.append(dict(id=id,title=r['scene']+' frame '+r['frame']+' '+k,kind='actual_camera' if k=='raw' else 'measured_overlay',png=str(t.relative_to(O)),svg='',source=r['source'] if k=='raw' else str(p.relative_to(R)),plot_csv='',table_csv='',note='Unmodified source photo' if k=='raw' else 'Measured velocity arrows; not forecast',pdf_required=True))
for p in (D/'videos').glob('*.mp4'):shutil.copy2(p,O/'videos'/p.name)
pred=read(src('phase6_geometry_test','predictions.csv'));raw=read(src('phase6_motion_test','measurement_rows.csv'))
def case(scene,frame,id):
 p=next(r for r in pred if r['method']=='hgb_l1' and (r['scene'],r['frame'],r['id'])==(scene,str(frame),str(id)));r=next(r for r in raw if (r['scene'],r['frame'],r['id'])==(scene,str(frame),str(id)));return dict(scene=scene,frame=frame,id=id,vx=float(p['vx']),vy=float(p['vy']),ref_vx=float(r['ref_vx']),ref_vy=float(r['ref_vy']),error=float(p['vector_error_mps']))
c=case('scene-0377',23,2);f,a=plt.subplots(figsize=(7,4.5));a.quiver([0,0],[0,0],[c['vx'],c['ref_vx']],[c['vy'],c['ref_vy']],angles='xy',scale_units='xy',scale=1,color=[BLUE,AMBER]);a.plot([c['vx'],c['ref_vx']],[c['vy'],c['ref_vy']],ls='--',c=RED);a.set(xlim=(-1,11),ylim=(-6,1),aspect='equal',xlabel='Global X (m/s)',ylabel='Global Y (m/s)',title=f"Track 2: vector error {c['error']:.2f} m/s");a.grid(alpha=.2);a.text(c['vx'],c['vy']+.3,'Estimate',c=BLUE);a.text(c['ref_vx']-2,c['ref_vy']-.6,'Reference',c=AMBER);save(f,'F44','Measured vector failure','measured','phase6_geometry_test/predictions.csv + phase6_motion_test/measurement_rows.csv',[c])
flow('F45','Final selected Phase 6 architecture',['Frozen perception','Current metric observations','Causal measurement history','46-dimensional feature extraction','Histogram gradient boosting','Local to global transform','Structured motion state'],True)
cards('F46','Saved-output audit',[('Predictions','10,332'),('Measurements','3,850'),('Frame timings','1,009'),('Shard hashes','400'),('Evidence files','614'),('Replay difference','0.0')],'figures')
print('FIGURES READY',len(M),flush=True)

# Tables 1–13: separate CSV and PNG/SVG, with source-derived values.
def table(id,title,headers,rows,source):
 import textwrap
 rows=[[str(x) for x in r] for r in rows];p=O/'tables'/(id+'.csv');write(p,[dict(zip(headers,r)) for r in rows])
 widths=[max(10,min(50,max(len(str(x)) for x in [headers[i]]+[r[i] for r in rows]))) for i in range(len(headers))]
 rr=[['\n'.join(textwrap.wrap(v,width=widths[i],break_long_words=False)) for i,v in enumerate(r)] for r in rows]
 hh=[max(v.count('\n')+1 for v in r) for r in rr];f,a=plt.subplots(figsize=(max(7.8,min(12,sum(widths)*.13)),max(2.4,.9+sum(.29*n+.12 for n in hh))));a.axis('off');a.set_title(title,color=INK,weight='bold',pad=12)
 t=a.table(cellText=rr,colLabels=headers,cellLoc='left',colLoc='left',colWidths=np.array(widths)/sum(widths),bbox=[0,0,1,.94]);t.auto_set_font_size(False);t.set_fontsize(10)
 for (i,j),c in t.get_celld().items():
  c.set_edgecolor('#dbe4ed');c.set_facecolor(TEAL if i==0 else '#f1f5f7' if i%2 else 'white');c.set_text_props(color='white' if i==0 else INK,weight='bold' if i==0 else 'normal');c.set_height((1 if i==0 else hh[i-1])/(1+sum(hh)))
 save(f,id,title,'table',source,group='tables');M[-1]['table_csv']=str(p.relative_to(O))
table('T01','DriveScene V2 roadmap',['Phase','Function'],[[i+1,l] for i,l in enumerate(['Semantic and lane segmentation','Metric depth and 3D geometry','Occupancy and free-space estimation','Multi-object tracking','Persistent actor representation','Metric velocity and relative motion','Trajectory forecasting','Uncertainty and collision-risk estimation','CARLA simulation evaluation','Personal driving footage','Ablations and system-level evaluation','Final technical report'])],'Chat Table 1')
sp=js(R/'configs/v2/phase6_frozen_split.json');rr=[[k,len(sp[k]),sum(s['nbr_samples'] for s in sp[k]),len({s['log_token'] for s in sp[k]})] for k in ['train','development','test']]
table('T02','Experimental allocation',['Partition','Scenes','Keyframes','Logs'],rr+[['Total',sum(r[1] for r in rr),sum(r[2] for r in rr),sum(r[3] for r in rr)]],'configs/v2/phase6_frozen_split.json')
tr=read(src('phase6_geometry_train','metrics.csv'));table('T03','Training motion composition',['Reference speed category','Comparisons'],[[g,next(r['n'] for r in tr if r['method']=='zero' and r['group']==k)] for k,g in [('stationary','Stationary: below 0.5 m/s'),('slow','Slow: 0.5 to below 2 m/s'),('moving','Moving: at least 2 m/s')]]+[['Total',3454]],'phase6_geometry_train/metrics.csv')
table('T04','All adaptive training configurations',['Estimator','Vector MAE (m/s)'],[[names.get(r['method'],r['method']),f"{float(r['vector_mae_mps']):.3f}"] for r in read(src('phase6_adaptive_train','metrics.csv')) if r['group']=='all'],'phase6_adaptive_train/metrics.csv')
table('T05','Missing-observation test',['Scenario','Stationary (m)','Full CV (m)','Scaled CV (m)'],[[s+' ('+next(r['n'] for r in gapt if r['scenario']==s)+')']+[f"{float(next(r['mean_error_m'] for r in gapt if r['scenario']==s and r['method']==m)):.3f}" for m in gm] for s in ['natural','masked','all']],'phase6_final_audit/verified_gap_comparison.csv')
table('T06','Final input feature structure',['Family','Contents','Count'],[['Ego motion','Ego velocity components',2],['Local geometry','Actor position, range, depth',4],['Reliability and history','Uncertainty, history count/span, hits, confidence proxy',5],['Image geometry','Log width/height and normalized bearing',4],['Classical estimates','FD, EMA, WLS and KF XY',8],['Latest history','Position, bearing, scale, depth residuals',8],['Earliest history','Same residuals over longer interval',8],['Directional consistency','Net displacement / path length',1],['Actor class','Six one-hot categories',6],['Total','',46]],'phase6_geometry_train/feature_schema.json')
table('T07','Evaluated models',['Architecture','Configuration'],[['Ridge','L2 regularization 30'],['Extra Trees','80 trees; minimum leaf 12; max_features .8'],['Histogram gradient boosting','Absolute loss; max 100 iterations; 15 leaves; min leaf 30; L2 3'],['MLP','32,16 hidden; learning rate .002; batch 128; max 100 iterations; alpha .1']],'src/v2/phase6_geometry_motion.py')
met=[('vector_mae_mps','Vector MAE'),('vector_rmse_mps','Vector RMSE'),('speed_mae_mps','Speed MAE'),('closing_mae_mps','Radial closing MAE'),('yaw_longitudinal_mae_mps','Yaw-longitudinal MAE')]
table('T08','Final held-out metrics (m/s)',['Metric','Stationary','CV Kalman','HGB'],[[l]+[f"{float(next(r[k] for r in test if r['method']==m and r['group']=='all')):.3f}" for m in ['zero','cv_kf','hgb_l1']] for k,l in met],'phase6_final_audit/verified_comparison.csv')
get=lambda m,g,k:float(next(r[k] for r in test if r['method']==m and r['group']==g))
table('T09','Frozen promotion gates',['Requirement','Required','Achieved','Result'],[['Pooled velocity improvement','>=5%',f"{100*q['vector_improvement']:.2f}%",'Pass'],['Closing improvement','>=5%',f"{100*q['closing_improvement']:.2f}%",'Pass'],['Moving actor vector MAE',f"<= {q['moving_required_max_mps']:.3f} m/s",f"{get('hgb_l1','moving','vector_mae_mps'):.3f} m/s",'Pass'],['Stationary actor vector MAE','<=1.25 m/s',f"{get('hgb_l1','stationary','vector_mae_mps'):.3f} m/s",'Pass']],'phase6_final_audit/summary.json')
table('T10','Held-out class support',['Class','Comparisons'],[[l,next((r['n'] for r in test if r['method']=='zero' and r['group']=='class_'+str(k)),0)] for k,l in [(2,'Car'),(7,'Truck'),(0,'Pedestrian'),(5,'Bus'),(1,'Bicycle'),(3,'Motorcycle')]],'phase6_final_audit/verified_comparison.csv')
for id,sc,fr,tid in [('T11','scene-1045',21,17),('T12','scene-0377',23,2)]:
 c=case(sc,fr,tid);table(id,f'{sc} frame {fr}, track {tid}',['Metric','World velocity (m/s)'],[[l,f'{c[k]:+.2f}'] for k,l in [('vx','Estimated X'),('vy','Estimated Y'),('ref_vx','Reference X'),('ref_vy','Reference Y'),('error','Vector error')]],'phase6_geometry_test/predictions.csv + phase6_motion_test/measurement_rows.csv')
table('T13','Final engineering disposition',['Objective','Disposition'],[['Causal metric velocity','Implemented'],['Ego-motion compensation','Dataset poses'],['Relative and radial motion','Evaluated'],['Classical baseline comparisons','Completed'],['Adaptive gate','Rejected'],['Direct learned estimator','Selected for research integration'],['Held-out point-estimate gates','Passed'],['Robust cross-environment improvement','Not established'],['Missing-actor propagation','Not promoted'],['Calibrated velocity uncertainty','Not established'],['Future trajectories','Phase 7'],['Collision prediction and control','Outside Phase 6']],'configs/v2/phase6_research_disposition.json')
# The 43 displayed equations, in exact review order. Matplotlib-friendly rendering
# for matrix/cases expressions is paired with complete LaTeX source.
eq=[
('Backprojection',r'\mathbf p_c=[(u-c_x)z/f_x,\ (v-c_y)z/f_y,\ z]^T'),
('Camera to ego',r'\mathbf p_e=R_{ec}\mathbf p_c+\mathbf t_{ec}'),
('Ego to global',r'\mathbf p_g=R_{ge}\mathbf p_e+\mathbf t_{ge}'),
('Finite difference',r'\hat{\mathbf v}_t=(\mathbf p_t-\mathbf p_{t-1})/(t_t-t_{t-1})'),
('Noise example',r'\hat v=(32-28)/0.5=8\ \mathrm{m/s}'),
('Independent noise amplification',r'\sigma_v^2=2\sigma_p^2/\Delta t^2'),
('Relative velocity',r'\mathbf v_{\rm rel}=\mathbf v_{\rm actor}-\mathbf v_{\rm ego}'),
('Line-of-sight unit vector',r'\hat{\mathbf r}=(\mathbf p_{\rm actor}-\mathbf p_{\rm ego})/\|\mathbf p_{\rm actor}-\mathbf p_{\rm ego}\|'),
('Radial closing rate',r'v_{\rm closing}=-\mathbf v_{\rm rel}\cdot\hat{\mathbf r}'),
('Centered reference',r'\mathbf v_t^{\rm ref}=(\mathbf c_{t+1}-\mathbf c_{t-1})/(t_{t+1}-t_{t-1})'),
('Stationary baseline',r'\hat{\mathbf v}=[0,\ 0]^T'),
('Exponential smoothing',r'\bar{\mathbf v}_t=\alpha\hat{\mathbf v}_t+(1-\alpha)\bar{\mathbf v}_{t-1}'),
('Weighted least squares',r'\min_{\mathbf b,\mathbf v}\sum_jw_j\|\mathbf p_j-(\mathbf b+\mathbf v t_j)\|^2'),
('Weights',r'w_j=1/\max(\sigma_j^2,1)'),
('Kalman state',r'\mathbf x_t=[p_x,\ p_y,\ v_x,\ v_y]^T'),
('State transition',r'F_t=\begin{bmatrix}1&0&\Delta t&0\\0&1&0&\Delta t\\0&0&1&0\\0&0&0&1\end{bmatrix}'),
('Observation matrix',r'H=\begin{bmatrix}1&0&0&0\\0&1&0&0\end{bmatrix}'),
('State prediction',r'\mathbf x_t^-=F_t\mathbf x_{t-1}'),
('Covariance prediction',r'P_t^-=F_tP_{t-1}F_t^T+Q_t'),
('Process noise',r'G_t=\begin{bmatrix}(\Delta t^2/2)I_2\\\Delta t I_2\end{bmatrix},\quad Q_t=4G_tG_t^T'),
('Kalman gain',r'K_t=P_t^-H^T(HP_t^-H^T+R_t)^{-1}'),
('State correction',r'\hat{\mathbf x}_t=\mathbf x_t^-+K_t(\mathbf z_t-H\mathbf x_t^-)'),
('Joseph covariance',r'P_t=(I-K_tH)P_t^-(I-K_tH)^T+K_tR_tK_t^T'),
('Adaptive scaling',r'\hat{\mathbf v}_{\rm adaptive}=w\hat{\mathbf v}_{\rm KF}'),
('Logistic score',r's=1/(1+\exp[-(\mathbf w^T\mathbf f+b)])'),
('Soft gate',r'\hat{\mathbf v}_{\rm soft}=s\hat{\mathbf v}_{\rm KF}'),
('Hard gate',r'\hat{\mathbf v}_{\rm hard}=\begin{cases}\hat{\mathbf v}_{\rm KF}&s\geq\tau\\0&s<\tau\end{cases}'),
('Stationary gap',r'\hat{\mathbf p}(t)=\mathbf p(t_0)'),
('Full CV gap',r'\hat{\mathbf p}(t)=\mathbf p(t_0)+\hat{\mathbf v}(t-t_0)'),
('Scaled gap',r'\hat{\mathbf p}(t)=\mathbf p(t_0)+0.25\hat{\mathbf v}(t-t_0)'),
('Pinhole height',r'h_{\rm px}\approx f_yH/z'),
('Logarithmic height',r'\log h_{\rm px}\approx\log(f_yH)-\log z'),
('Log scale rate',r'\dot h_{\log}\approx(\log h_t-\log h_{t-1})/\Delta t'),
('Bearing residual',r'\mathbf r_b=(\mathbf b_t-\mathbf b_t^{\rm static})/(t-t_{\rm previous})'),
('Local velocity',r'\mathbf v_{\rm local}=R_\psi^T\mathbf v_{\rm global}'),
('Yaw rotation',r'R_\psi=\begin{bmatrix}\cos\psi&-\sin\psi\\\sin\psi&\cos\psi\end{bmatrix}'),
('Global velocity',r'\hat{\mathbf v}_{\rm global}=R_\psi\hat{\mathbf v}_{\rm local}'),
('Ridge objective',r'\mathcal L=\sum_i\|\mathbf y_i-W\mathbf f_i\|^2+\lambda\|W\|_F^2'),
('Boosting additive model',r'f_M(\mathbf x)=f_0(\mathbf x)+\eta\sum_{m=1}^M h_m(\mathbf x)'),
('Componentwise absolute loss',r'\mathcal L=\sum_i(|v_{x,i}-\hat v_{x,i}|+|v_{y,i}-\hat v_{y,i}|)'),
('Velocity vector MAE',r'\mathrm{MAE}_v=\frac1N\sum_i\|\hat{\mathbf v}_i-\mathbf v_i^{\rm ref}\|_2'),
('Speed MAE',r'\mathrm{MAE}_{\rm speed}=\frac1N\sum_i|\|\hat{\mathbf v}_i\|_2-\|\mathbf v_i^{\rm ref}\|_2|'),
('Moving actor gate',r'E_{\rm moving}\leq E_{\rm zero}-0.5(E_{\rm zero}-E_{\rm KF})')]
# Use mathtext for normal expressions, explicit matrix layouts for the five special cases.
special={16:('F_t',[['1','0',r'\Delta t','0'],['0','1','0',r'\Delta t'],['0','0','1','0'],['0','0','0','1']]),17:('H',[['1','0','0','0'],['0','1','0','0']]),20:('G_t',[[r'\Delta t^2 I_2/2'],[r'\Delta t I_2']]),36:(r'R_\psi',[[r'\cos\psi',r'-\sin\psi'],[r'\sin\psi',r'\cos\psi']])}
er=[]
for i,(title,tex) in enumerate(eq,1):
 id=f'E{i:02d}'
 if i in special:
  label,mat=special[i];nr=len(mat);nc=len(mat[0]);f,a=plt.subplots(figsize=(9,1.1+.45*nr));a.set(xlim=(0,10),ylim=(0,nr+1));a.axis('off');a.text(1.7,(nr+1)/2,'$'+label+'=$',fontsize=19,ha='right',va='center')
  for j,row in enumerate(mat):
   for k,v in enumerate(row):a.text(2.6+k*1.2,nr-j,'$'+v+'$',ha='center',va='center',fontsize=18)
  l=2.05;r=3.15+(nc-1)*1.2;a.plot([l+.15,l,l,l+.15],[nr+.42,nr+.42,.58,.58],c=INK,lw=1.3);a.plot([r-.15,r,r,r-.15],[nr+.42,nr+.42,.58,.58],c=INK,lw=1.3)
  if i==20:a.text(5.1,(nr+1)/2,r'$Q_t=4G_tG_t^T$',fontsize=19,va='center')
 elif i==27:
  f=plt.figure(figsize=(9,1.65));f.text(.5,.68,r'$\hat{\mathbf{v}}_{\rm hard}=\hat{\mathbf{v}}_{\rm KF}\quad\mathrm{if}\ s\geq\tau$',ha='center',fontsize=20);f.text(.5,.26,r'$\hat{\mathbf{v}}_{\rm hard}=0\quad\mathrm{otherwise}$',ha='center',fontsize=20)
 else:
  # Mathtext requires explicit braced bold arguments and fraction arguments.
  import re
  t=re.sub(r'\\mathbf ([a-zA-Z])',r'\\mathbf{\1}',tex);t=t.replace(r'\frac1N',r'\frac{1}{N}').replace(r'\mathcal L',r'\mathcal{L}')
  f=plt.figure(figsize=(10,1.15));f.text(.5,.48,'$'+t+'$',ha='center',va='center',fontsize=19,color=INK)
 save(f,id,title,'equation','Chat equation '+str(i),group='equations');er.append(dict(id=id,title=title,latex=tex))
write(O/'equations/equation_index.csv',er);(O/'equations/equations.tex').write_text('\n'.join('% '+r['title']+'\n\\['+r['latex']+'\\]' for r in er)+'\n')
# Unnumbered summary cards and checkpoint UI retained too.
cards('X01','Phase 6 headline results',[('Velocity MAE','1.574 m/s'),('Closing-rate MAE','1.351 m/s'),('Velocity reduction','17.34%'),('Closing reduction','16.28%')])
for i,r in enumerate(sel,1):
 fs=[x['frame'] for x in cm if x['scene']==r['scene']];cards(f'X13_{i}','Representative '+r['cohort'].replace('_',' ')+' scene',[(r['scene'],f"{float(r['vector_mae_mps']):.3f} m/s"),('Labeled comparisons',r['n']),('Saved frames',', '.join(fs))])
cards('X14','Actual camera evidence',[('Raw photographs','9'),('Measured overlays','9'),('Videos','3')])
cards('X15','Review checkpoint',[('In-chat technical walkthrough','Complete'),('Real camera and videos','Complete'),('Raw data retained','Complete'),('Review approved for saving','Yes'),('Visual export','Complete'),('PDF','Not authorized')])
# Copy all original plot inputs; preserve exact source filenames and source hashes.
shutil.copytree(D/'plot_sources',O/'plot_sources/original_inputs')
shutil.copy2(D/'camera_manifest.csv',O/'camera/source_photo_manifest.csv')
for p in [R/'src/v2/export_phase6_chat_review.py',R/'src/v2/phase6_review_camera_draft.py',R/'src/v2/phase6_review_draft_qa.py']:shutil.copy2(p,O/'source_scripts'/p.name)
for p in [V/'phase6_geometry_test/predictions.csv',V/'phase6_motion_test/measurement_rows.csv',V/'phase6_geometry_train/feature_schema.json',R/'configs/v2/phase6_frozen_split.json',R/'configs/v2/phase6_research_disposition.json',V/'phase6_motion_test/summary.json',V/'phase6_test_cache/test_summary.json',V/'phase6_reference_audit/summary.json',V/'phase6_geometry_development/summary.json',V/'phase6_adaptive_train/summary.json',V/'phase6_adaptive_development/summary.json']:
 shutil.copy2(p,O/'plot_sources/original_inputs'/(p.parent.name+'_'+p.name))
# Exact expected content inventory; numbered figure suffixes are separate assets.
expected={f'F{i:02d}' for i in range(1,47) if i not in [6,24,41,42,43]}|{'F06A','F06B','F24A','F24B','F24C','F24D','F41A','F41B','F42A','F42B','F43A','F43B'}|{f'T{i:02d}' for i in range(1,14)}|{f'E{i:02d}' for i in range(1,44)}
assert expected<={r['id'] for r in M}
assert len(M)==len({r['id'] for r in M})
for r in M:
 with Image.open(O/r['png']) as im:im.verify()
 if r['svg']:assert (O/r['svg']).is_file()
 if r['plot_csv']:assert (O/r['plot_csv']).is_file()
 if r['table_csv']:assert (O/r['table_csv']).is_file()
M=sorted(M,key=lambda r:r['id'])
write(O/'review_asset_manifest.csv',M);dump(O/'review_asset_manifest.json',M)
write(O/'pdf_inclusion_checklist.csv',[dict(id=r['id'],title=r['title'],kind=r['kind'],saved='yes',image_sha256=sha(O/r['png']),required_in_pdf='yes',pdf_page='',pdf_status='pending_not_generated') for r in M])
# Verify the E/F archive without changing it.
W=Path('/mnt/c/Users/Michael/Downloads');E=W/'DriveScene_Phase6_Evidence';old=read(E/'inventory.csv')
for r in old:assert sha(E/r['path'])==r['sha256'],r['path']
q2=dict(numbered_figure_groups=46,numbered_figure_assets=sum(r['id'].startswith('F') for r in M),tables=13,equations=43,additional_camera_assets=sum(r['id'].startswith('CAM') for r in M),additional_visuals=sum(r['id'].startswith('X') for r in M),required_items=len(M),raw_photos=9,measured_overlays=9,videos=3,slider_states=336,raw_evidence_verified=len(old),raw_evidence_bytes=sum(int(r['bytes']) for r in old),pdf_created=False,limitations='Static content redraws, not chat screenshots. Slider default plus three explanatory states rendered; all 336 input/output combinations saved in CSV. Tables and measured plots use source values. No experimental modifications.')
dump(O/'summary.json',q2)
(O/'README.md').write_text('Phase 6 in-chat review collection. Every numbered figure, table and equation plus additional cards and all nine raw/overlay pairs is listed in the mandatory inclusion checklist. The slider is represented by four static examples and the complete 336-state numerical CSV. PNG/SVG redraws preserve content, not exact interactive pixels. Every real image is a dataset photo or measured overlay. All measured charts retain exact plot input CSVs and original source files. Three videos are standalone; PDF should include stills and references to videos. No PDF generated.\\n')
print('COLLECTION',json.dumps(q2),flush=True)
