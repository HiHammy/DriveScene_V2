"""Save the Phase 5 chat review as reproducible static redraws, no PDF.
All numbered figures, additional visual blocks, tables and equations are indexed.
Original interactive chat pixel rendering is unavailable; preserve content and source values.
"""
from pathlib import Path
import csv,json,hashlib,shutil,collections,math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,FancyArrowPatch,Circle
from PIL import Image
R=Path('/home/michael/DriveScene-phase5');V=R/'results/v2';G=V/'phase5_review_graphics';O=G/'chat_review_collection';O.mkdir(exist_ok=False)
for n in ['figures','additional_visuals','tables','equations','plot_sources','prior_guide_reference','actual_camera_evidence']: (O/n).mkdir()
D=V/'phase5_actor_development';M=V/'phase5_learned_models';T=V/'phase5_actor_test';A=V/'phase5_final_audit';E=V/'phase5_extent_and_recovery_dev';B=V/'phase5_bev_test'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'savefig.dpi':200})
INK='#17273a';TEAL='#087f83';BLUE='#377fbd';GREEN='#359d81';PURPLE='#ad79c2';AMBER='#c69e52';RED='#bd737a';GRAY='#8995a3';LIGHT='#eef5f6';DARK='#303842'
manifest=[]
def save(fig,ident,title,kind,source,rows=None,group='figures',note=''):
 if rows is not None:
  p=O/'plot_sources'/f'{ident}.csv';write(p,rows);table=str(p.relative_to(O))
 else:table=''
 paths=[]
 for ext in ['png','svg']:
  p=O/group/f'{ident}.{ext}';fig.savefig(p,bbox_inches='tight',pad_inches=.17,facecolor='white');paths.append(str(p.relative_to(O)))
 plt.close(fig);manifest.append(dict(id=ident,title=title,kind=kind,png=paths[0],svg=paths[1],source=source,plot_csv=table,note=note,pdf_required=True))
def canvas(title,w=9,h=4):
 fig,ax=plt.subplots(figsize=(w,h));ax.set_xlim(0,10);ax.set_ylim(0,5);ax.axis('off');ax.set_title(title,color=INK,weight='bold',pad=10,fontsize=15);return fig,ax
def box(ax,x,y,w,h,label,c=LIGHT,fs=10):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.025,rounding_size=.12',fc=c,ec='#b8cad2',lw=1));ax.text(x+w/2,y+h/2,label,ha='center',va='center',color='white' if c==TEAL else INK,fontsize=fs)
def arrow(ax,x,y,u,v):
 ax.add_patch(FancyArrowPatch((x,y),(u,v),arrowstyle='-|>',mutation_scale=14,color='#687e8c',lw=1.4))
def flow(id,title,labels,source='Chat review conceptual redraw',group='figures',note=''):
 f,a=canvas(title,10,3.5);w=8.9/len(labels)
 for i,l in enumerate(labels):
  x=.35+i*(9.3/len(labels));box(a,x,1.8,w-.23,1.5,l,TEAL if i==len(labels)-1 else LIGHT,10)
  if i<len(labels)-1:arrow(a,x+w-.22,2.55,.35+(i+1)*9.3/len(labels),2.55)
 save(f,id,title,'conceptual',source,group=group,note=note)
def road(ax,x,y,w,h,ego=True):
 ax.add_patch(Rectangle((x,y),w,h,fc=DARK,ec='none'));ax.plot([x+w/2]*2,[y+.05,y+h-.05],ls='--',color='#c8d0d6',lw=1.2)
 for xx in [x+.12*w,x+.88*w]:ax.plot([xx,xx],[y,y+h],color='#d4dbe2',lw=1)
 if ego:car(ax,x+w*.5,y+h*.14,w*.22,h*.16,BLUE)
def car(ax,x,y,w,h,c,ghost=False):
 ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.01,rounding_size=.08',fc=c,ec=c if ghost else '#d9e8ed',alpha=.5 if ghost else 1,ls='--' if ghost else '-'));ax.add_patch(Rectangle((x-w*.32,y+h*.09),w*.64,h*.18,fc='#d1dbe5',alpha=.6))
f,a=canvas('Object permanence across a temporary occlusion',9,4.5)
for i,x in enumerate([.35,3.65,6.95]):
 road(a,x,.7,2.7,3.65)
 if i==1:
  car(a,x+1.35,2.65,.95,1.2,GRAY);car(a,x+1.35,3.65,.58,.65,PURPLE,True)
 else:car(a,x+1.35,3.65,.58,.65,GREEN)
 a.text(x+1.35,4.55,['t = 0 s','t = 0.5 s','t = 1 s'][i],ha='center',weight='bold');a.text(x+1.35,.28,['Observed ID 12','Hypothesized ID 12?','Observed again'][i],ha='center')
save(f,'F01','Temporary occlusion and permanence','conceptual','Chat Figure 1',note='Illustrative, not measured recovery.')
for id,title,ghosts in [('X01','Memory too short',False),('X02','Memory too long',True)]:
 f,a=canvas(title,5,3.7);road(a,3.4,.3,3.2,4.2)
 if ghosts:
  for x,y in [(4.2,3.5),(5.6,3.1),(4.5,2.3),(5.5,2.0)]:car(a,x,y,.55,.52,PURPLE,True)
 else:
  car(a,5,3.3,.65,.7,GRAY,True);a.plot([4.65,5.35],[2.95,3.65],c=RED,lw=3);a.plot([4.65,5.35],[3.65,2.95],c=RED,lw=3)
 save(f,id,title,'conceptual','Unnumbered two-panel failure illustration',group='additional_visuals')
f,a=canvas('Phases 1–4 feed persistent state',9,5)
for x,y,l in [(.5,3.65,'Phase 1\nSegFormer\nRoad/lane semantics'),(5.35,3.65,'Phase 2\nDepth Anything V2\nMetric surface points'),(.5,2.05,'Phase 3\nOccupancy grid\nFree / occupied / unknown'),(5.35,2.05,'Phase 4\nDS-Track-A\nTemporal actor IDs')]:box(a,x,y,4.15,1.1,l)
for x in [2.575,7.425]:arrow(a,x,3.65,x,3.15);arrow(a,x,2.05,5,1.48)
box(a,1.8,.7,6.4,.78,'PHASE 5: actor memory + uncertainty + learned relevance gate',TEAL);arrow(a,5,.7,5,.35);a.text(5,.13,'Future: motion → prediction → risk',ha='center',color=INK)
save(f,'F02','Upstream integration','conceptual','Chat Figure 2',note='Dependencies, not end-to-end joint training.')
f,a=canvas('Illustrative actor state record',9,4.4);road(a,.3,.55,3.2,3.9);car(a,1.9,3.2,.8,1.1,GREEN)
box(a,4,.9,5.5,3.5,'ID 12 | Car\nGlobal point [24, −2, 0.8] m\nObservation age 0.5 s\nPrevious hits 6 | hypothesis\nLast box, covariance, metric age',LIGHT,12)
save(f,'F03','Actor record','conceptual','Chat Figure 3',note='Illustrative numbers, not measurements.')
f,a=canvas('Ego motion: fixed global point, changing relative range',8,4.6);road(a,3,.25,4,4.5,False);car(a,5,4.1,.7,.65,GREEN);car(a,5,.7,.7,.65,BLUE,True);car(a,5,1.6,.7,.65,BLUE)
for x,y,label,c in [(4.2,.7,'20 m',BLUE),(5.8,1.6,'15 m',GREEN)]:
 a.annotate('',(x,3.8),(x,y),arrowprops=dict(arrowstyle='<->',color=c));a.text(x+(-.2 if x<5 else .2),(3.8+y)/2,label,ha='right' if x<5 else 'left',color=c,weight='bold')
a.text(7.2,1.55,'Current ego',color=BLUE);a.text(7.2,.7,'Previous ego',color=BLUE);a.text(7.2,4.1,'Stationary object',color=GREEN)
save(f,'F04','Ego-motion geometry','conceptual','Chat Figure 4')
f,a=canvas('Uncertainty grows during a measurement gap',9,3.8)
for x,r,l in [(1.7,.4,'0 s'),(5,.75,'1 s'),(8.3,1.15,'2 s')]:
 a.add_patch(Circle((x,2.6),r,fc=PURPLE,alpha=.2,ec=PURPLE,ls='--'));car(a,x,2.6,.4,.65,PURPLE);a.text(x,.65,l,ha='center',weight='bold')
a.text(5,.18,'Illustrative covariance expansion (not an object footprint)',ha='center')
save(f,'F05','Uncertainty growth','conceptual','Chat Figure 5')
def chart(id,title,rows,xkey,series,source,kind='line',ylabel='',labels=None,ylim=None,group='figures'):
 f,a=plt.subplots(figsize=(8.6,4.7));x=np.arange(len(rows));cs=[BLUE,GREEN,PURPLE,AMBER,GRAY]
 for j,(key,label) in enumerate(series):
  y=[float(r[key]) for r in rows]
  if kind=='bar':w=.76/len(series);a.bar(x+(j-(len(series)-1)/2)*w,y,w,label=label,color=cs[j])
  else:a.plot(x,y,'o-',label=label,color=cs[j],lw=2,ms=4)
 a.set_xticks(x);a.set_xticklabels(labels or [r[xkey] for r in rows]);a.set_title(title,weight='bold',color=INK);a.set_ylabel(ylabel);a.grid(axis='y',alpha=.18)
 if len(series)>1:a.legend(frameon=False)
 if ylim:a.set_ylim(*ylim)
 f.tight_layout();save(f,id,title,'measured',source,rows,group)
rad=js(V/'phase5_actor_pilot/radial_proxy.json');ranges=['0–10','10–20','20–40','40–60','60+'];rr=[dict(depth_bin_m=l,sigma_m=rad['sigma_per_axis_m'][i],count=rad['counts'][str(i)]) for i,l in enumerate(ranges)]
chart('F06','Training-derived uncertainty proxy',rr,'depth_bin_m',[('sigma_m','Per-axis proxy')],'phase5_actor_pilot/radial_proxy.json','bar','Meters')
f,a=plt.subplots(figsize=(8,4));x=np.arange(6);a.plot(x,[0,2,4,6,8,10],'o--',label='Moving actor',c=GREEN);a.plot(x,[0,1.4,2.3,3.8,5,6.1],'o-',label='Stationary-model estimate',c=AMBER);a.set(xlabel='Time (illustrative)',ylabel='Position (illustrative)',title='Stationary smoothing can lag a moving actor');a.legend(frameon=False);a.grid(alpha=.15)
save(f,'F07','Smoothing lag','conceptual','Chat Figure 7')
dva=js(R/'docs/V2/artifacts/phase5/development_gate_audit.json')
rr=[dict(method='Raw metric point',error_m=dva['ttl2_mean_surface_to_centroid_m'],common_n=dva['common_matched_metric_points']),dict(method='Adaptive smoothing',error_m=dva['adaptive_smooth_mean_surface_to_centroid_m'],common_n=dva['common_matched_metric_points'])]
chart('F08','Observed surface-to-centroid error',rr,'method',[('error_m','Mean error')],'docs/V2/artifacts/phase5/development_gate_audit.json','bar','Meters')
f,a=plt.subplots(figsize=(9,3.5))
for i,g in enumerate([0,1,2,4,6]):
 for j in range(12):a.add_patch(Rectangle((j,i),.82,.65,fc=RED if g and 3<=j<3+g else GREEN))
a.set(xlim=(-.2,12),ylim=(5,-.3),yticks=np.arange(5)+.3,yticklabels=['Natural','0.5 s','1 s','2 s','3 s'],xticks=[],xlabel='Sequence of keyframes →',title='Controlled detector-output suppression');a.spines[['left','bottom']].set_visible(False)
save(f,'F09','Controlled outage scenarios','conceptual','Chat Figure 9',note='Actual mask starts 10,26; imagery remains available.')
gaps=[0,1,2,4,6];gl=['Natural','0.5 s','1 s','2 s','3 s']
def coverage(root,file,vs):
 a=read(root/file);return [dict(gap_frames=g,gap=gl[i],**{v:100*float(next(r['supported_coverage'] for r in a if r['variant']==v and r['gap_frames']==str(g))) for v in vs}) for i,g in enumerate(gaps)]
chart('F10','Development supported-gap coverage',coverage(D,'comparison.csv',['ttl_10','ttl_20','ttl_30','adaptive_smooth']),'gap',[('ttl_10','Fixed 1 s'),('ttl_20','Fixed 2 s'),('ttl_30','Fixed 3 s'),('adaptive_smooth','Adaptive smoothing')],'phase5_actor_development/comparison.csv',ylabel='Supported gap coverage (%)',ylim=(0,105))
f,a=canvas('Learned relevance gate',9,4.4)
for x,l in [(1.5,'ID 12'),(5,'ID 18'),(8.5,'ID 23')]:box(a,x-1.1,3.7,2.2,.8,l);arrow(a,x,3.7,5,3.05)
box(a,1.5,2.45,7,.6,'Fixed 2-second candidate memory');arrow(a,5,2.45,5,1.95);box(a,2.6,1.3,4.8,.65,'Learned relevance gate',TEAL)
for x,l in [(1.5,'0.92: retain'),(5,'0.08: suppress'),(8.5,'0.76: retain')]:arrow(a,5,1.3,x,.85);box(a,x-1.15,.15,2.3,.7,l)
save(f,'F11','Learned relevance gate','conceptual','Chat Figure 11',note='Illustrative scores, threshold 0.2.')
f,a=canvas('30 causal input features',10,3.7)
for i,(n,l,c) in enumerate([(6,'Reliability',BLUE),(4,'3D geometry',GREEN),(4,'2D geometry',AMBER),(6,'Class',PURPLE),(10,'History',RED)]):
 x=.3+i*1.9;box(a,x,3.2,1.7,1.25,f'{n}\n{l}');arrow(a,x+.85,3.2,5,2.1)
box(a,.65,1.15,8.7,.95,'30-dimensional standardized feature vector',TEAL);a.text(5,.55,'No future observations or reference-derived inputs',ha='center')
save(f,'F12','Feature vector','conceptual','Chat Figure 12; phase5_learned_models/feature_schema.json')
split=js(M/'split_summary.json');scores=read(T/'learned_scores.csv');cnt=collections.Counter(int(r['label']) for r in scores)
rr=[dict(cohort='Train + internal validation',positive=split['train_labels']['1'],negative=split['train_labels']['0'],unknown=split['train_labels']['-1']),dict(cohort='Development',positive=split['dev_labels']['1'],negative=split['dev_labels']['0'],unknown=split['dev_labels']['-1']),dict(cohort='Held-out test',positive=cnt[1],negative=cnt[0],unknown=cnt[-1])]
def stacked(id,title,rr,key,series,source,percent=False,group='figures'):
 f,a=plt.subplots(figsize=(9,4.1));left=np.zeros(len(rr))
 for k,l,c in series:
  vv=np.array([float(r[k]) for r in rr]);v=100*vv/np.array([sum(float(r[z]) for z,_,_ in series) for r in rr]) if percent else vv
  a.barh([r[key] for r in rr],v,left=left,label=l,color=c)
  for j,(x,w) in enumerate(zip(left,v)):
   if w>max(left+v)*.09:a.text(x+w/2,j,f'{vv[j]:,.0f}',ha='center',va='center',color='white',fontsize=9)
  left+=v
 a.invert_yaxis();a.set_title(title,color=INK,weight='bold');a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.15),ncol=2);a.set_xlabel('Percent of row' if percent else 'Count');f.tight_layout();save(f,id,title,'measured',source,rr,group)
stacked('F13','Candidate label distribution',rr,'cohort',[('positive','Positive',GREEN),('negative','Negative proxy',AMBER),('unknown','Unknown',GRAY)],'phase5_learned_models/split_summary.json + phase5_actor_test/learned_scores.csv',True)
f,a=canvas('MLP: 30 → 32 → 16 → 1',9,4)
layers=[(.8,7,BLUE),(3.5,8,BLUE),(6.2,5,PURPLE),(9,1,GREEN)]
ys=[np.linspace(.9,4.1,n) if n>1 else [2.5] for _,n,_ in layers]
for i in range(3):
 for y in ys[i]:
  for z in ys[i+1]:a.plot([layers[i][0],layers[i+1][0]],[y,z],c=GRAY,alpha=.15,lw=.6)
for (x,n,c),y in zip(layers,ys):a.scatter([x]*n,y,s=135,c=c,edgecolor='white',zorder=3)
for (x,_,_),l in zip(layers,['30 inputs','32 ReLU','16 ReLU','1 sigmoid']):a.text(x,.3,l,ha='center',weight='bold')
save(f,'F14','MLP architecture','conceptual','Chat Figure 14; phase5_train_learned_gate.py',note='Representative neurons; 1537 trainable parameters.')
f,a=canvas('GRU temporal history + static features',9,4.5)
for i,x in enumerate([.4,2.8,5.2,7.6]):
 box(a,x,3.8,1.8,.75,f't−{3-i}\n8 features');box(a,x,2.6,1.8,.75,'GRU 16');arrow(a,x+.9,3.8,x+.9,3.35)
 if i<3:arrow(a,x+1.8,2.98,x+2.4,2.98)
box(a,.8,1.15,3,.75,'30 static features');box(a,5.5,1.15,3.7,.75,'Concatenate 30 + 16',TEAL);arrow(a,3.8,1.52,5.5,1.52);arrow(a,8.5,2.6,7.35,1.9);box(a,5.5,.1,3.7,.6,'MLP → score');arrow(a,7.35,1.15,7.35,.7)
save(f,'F15','GRU architecture','conceptual','Chat Figure 15; phase5_train_learned_gate.py')
def histories():
 d={m:read(M/f'{m}_history.csv') for m in ['logistic','mlp','gru']};return [dict(epoch=i+1,**{m+'_'+k:float(d[m][i][k]) for m in d for k in ['train_bce','internal_validation_bce']}) for i in range(30)]
hist=histories()
chart('F16','MLP training and internal validation BCE',hist,'epoch',[('mlp_train_bce','Training BCE'),('mlp_internal_validation_bce','Internal validation BCE')],'phase5_learned_models/mlp_history.csv',ylabel='Weighted BCE',labels=[str(i) if i==1 or i%5==0 else '' for i in range(1,31)])
sel_epochs=[1,3,5,7,10,15,16,20,25,30]
# True x-axis spacing, as in chat; save selected rows and complete histories.
def learning17():
 rr=[hist[i-1] for i in sel_epochs];f,a=plt.subplots(figsize=(9,4.4))
 for m,c in [('logistic',GRAY),('mlp',GREEN),('gru',PURPLE)]:a.plot(sel_epochs,[r[m+'_internal_validation_bce'] for r in rr],'o-',label=m.upper(),color=c)
 a.set(xlabel='Epoch',ylabel='Internal validation BCE',title='Three learned models: internal validation');a.legend(frameon=False);a.grid(alpha=.2);save(f,'F17','Model validation curves','measured','phase5_learned_models/{logistic,mlp,gru}_history.csv',rr)
learning17()
r=read(M/'comparison.csv');f,a=plt.subplots(figsize=(8,4.8))
for m,c in [('logistic',GRAY),('mlp',GREEN),('gru',PURPLE)]:
 rr=[z for z in r if z['model']==m];a.plot([100*float(z['unsupported_reduction']) for z in rr],[100*float(z['retention']) for z in rr],'o-',label=m.upper(),c=c)
a.axhline(90,c=RED,ls='--');a.axvline(20,c=RED,ls='--');a.scatter([20.5664],[97.0653],s=130,facecolors='none',edgecolors=GREEN,lw=2);a.annotate('Selected MLP 0.2',(20.5664,97.0653),(33,92),arrowprops=dict(arrowstyle='->'));a.set(xlabel='Unsupported reduction (%)',ylabel='Supported retention (%)',title='All 27 development operating points',xlim=(0,70),ylim=(0,105));a.legend(frameon=False);a.grid(alpha=.2)
save(f,'F18','Threshold trade-off','measured','phase5_learned_models/comparison.csv',r)
chart('F19','Held-out supported-gap coverage',coverage(A,'verified_comparison.csv',['ttl_10','ttl_20','learned_selected']),'gap',[('ttl_10','Fixed 1 s'),('ttl_20','Fixed 2 s'),('learned_selected','Selected MLP')],'phase5_final_audit/verified_comparison.csv',ylabel='Coverage (%)',ylim=(0,105))
r=[r for r in read(A/'verified_comparison.csv') if r['gap_frames']=='all' and r['variant']!='observed_only']
stacked('F20','Test hypothesis composition',r,'variant',[('supported_emitted','Supported',GREEN),('out_of_projection_emitted','Outside projection',AMBER),('annotation_absent_emitted','Annotation absent',RED),('unanchored_hypotheses','Unanchored',GRAY)],'phase5_final_audit/verified_comparison.csv')
q=js(A/'summary.json');rr=[dict(metric='Supported retention',estimate=q['retention'],lo=q['retention_ci95'][0],hi=q['retention_ci95'][1],gate=.9),dict(metric='Unsupported reduction',estimate=q['unsupported_reduction'],lo=q['unsupported_reduction_ci95'][0],hi=q['unsupported_reduction_ci95'][1],gate=.2)]
f,axs=plt.subplots(2,1,figsize=(8.5,3.5))
for ax,r in zip(axs,rr):
 ax.axvspan(100*r['gate'],100,color=GREEN,alpha=.09);ax.axvline(100*r['gate'],ls='--',c=RED);ax.errorbar(100*r['estimate'],0,xerr=[[100*(r['estimate']-r['lo'])],[100*(r['hi']-r['estimate'])]],fmt='o',c=GREEN,capsize=6);ax.set(xlim=(0,100),yticks=[],title=f"{r['metric']}: {100*r['estimate']:.2f}% [{100*r['lo']:.2f}, {100*r['hi']:.2f}]");ax.spines[['left']].set_visible(False)
f.tight_layout();save(f,'F21','Point-estimate gates and 95% intervals','measured','phase5_final_audit/summary.json',rr)
f,a=canvas('Separate occupancy evidence and actor point memory',8,5)
for i,x in enumerate([1,6]):
 a.add_patch(Rectangle((x,.7),3,3.8,fc=DARK))
 for j in range(7):a.plot([x+j*.5]*2,[.7,4.5],c='#59646e',lw=.6)
 for j in range(9):a.plot([x,x+3],[.7+j*.475]*2,c='#59646e',lw=.6)
 car(a,x+1.5,.95,.35,.3,BLUE)
 if i==0:
  a.fill([x+.8,x+1.25,x+1.5,x+1.85,x+2.25],[1.2,2.8,3.9,2.8,1.2],c=GREEN,alpha=.8)
  for xx,yy in [(.4,2.2),(.7,3.4),(2.4,2.8),(2.6,3.6)]:a.add_patch(Rectangle((x+xx,yy),.25,.3,fc=AMBER))
 else:
  a.scatter([x+.6,x+2.2],[2.4,3.4],c='cyan',s=40)
  for xx,yy in [(1.2,2.2),(2.2,3.8),(.8,3.5)]:a.add_patch(Circle((x+xx,yy),.3,fc=PURPLE,alpha=.35,ec=PURPLE,ls='--'));a.scatter(x+xx,yy,c=PURPLE,s=35)
 a.text(x+1.5,.27,['Observed occupancy','Persistent actor layer'][i],ha='center',weight='bold')
save(f,'F22','Distinct BEV layers','conceptual','Chat Figure 22')
# F23: exact original array, display presence pooling identical to the chat.
npz=B/'scene-0132/034.npz';z=np.load(npz);f,a=plt.subplots(figsize=(5.8,8))
for mask,c in [(z['state']==1,'#599f67'),(z['state']==2,'#d9a244')]:
 mm=mask.reshape(80,2,50,2).any((1,3));ii,jj=np.where(mm);a.scatter(jj-24.5,ii+.5,marker='s',s=15,c=c,linewidths=0)
for key,c,s in [('observed_actor_point_count','#5bd8e5',32),('hypothesis_point_count','#df87e8',65)]:
 mm=(z[key]>0).reshape(80,2,50,2).any((1,3));ii,jj=np.where(mm);a.scatter(jj-24.5,ii+.5,s=s,c=c,edgecolors=DARK,linewidths=.4)
a.set(facecolor=DARK,xlim=(25,-25),ylim=(0,80),aspect='equal',xlabel='Lateral distance y (m), positive left',ylabel='Forward x (m)',title='scene-0132 / frame 34 — measured BEV');a.grid(alpha=.22);a.scatter(0,1,marker='^',s=90,c=BLUE)
fr=[r for r in read(T/'scene-0132/actors_gap0.csv') if r['frame']=='34' and r['variant']=='learned_selected' and r['status']=='hypothesis'];assert len(fr)==7
save(f,'F23','Measured scene-0132 frame 34','measured','phase5_bev_test/scene-0132/034.npz + phase5_actor_test/scene-0132/actors_gap0.csv',fr,note='1m presence pooling, actor markers enlarged; source NPZ retained.')
shutil.copy2(npz,O/'plot_sources/F23_original_0p5m_grid.npz')
rr=[dict(layer=k,**v) for k,v in q['grid_layers'].items()]
stacked('F24','BEV layer agreement with sparse reference',rr,'layer',[('reference_occupied','Reference occupied',GREEN),('reference_free','Reference free',RED),('reference_unknown','Reference unknown',GRAY)],'phase5_final_audit/summary.json',True)
rr=[dict(**r,recovered_pct=100*int(r['matched'])/int(r['n']),same_id_pct=100*int(r['same_id'])/int(r['n']),gap=f"{int(r['gap_frames'])/2:g} s") for r in read(A/'delayed_recovery.csv') if r['delay_frames']=='3']
chart('F25','Held-out delayed reacquisition',rr,'gap',[('recovered_pct','Actor recovered'),('same_id_pct','Original ID recovered')],'phase5_final_audit/delayed_recovery.csv','bar','Percent of eligible endpoints',ylim=(0,105))
flow('F26','Long-gap identity failure',['ID 12\nObserved','ID 12?\nMissing','Expired\nLong gap','ID 31\nReappears'],note='Same physical actor, different tracker ID; conceptual.')
f,a=canvas('Image-plane span is not physical extent',9,4)
a.scatter(.8,2.5,s=140,c=BLUE);a.plot([.8,7.2],[2.5,4.1],c=BLUE);a.plot([.8,7.2],[2.5,.9],c=BLUE);a.plot([2.7,2.7],[2,3],c=BLUE,lw=3);a.plot([7.2,7.2],[.9,4.1],c=AMBER,lw=3);a.add_patch(Rectangle((7.2,1.6),1.5,1.5,fc=LIGHT,ec=GRAY));a.plot([7.2,8,9.1,8.7,7.2],[3.1,3.8,3.8,3.1,3.1],c=GRAY);a.text(.8,1.95,'Camera',ha='center');a.text(2.7,3.3,'Image span',ha='center');a.text(7.1,4.4,'Projected span',ha='center');a.text(8.2,1.3,'3D object',ha='center');a.annotate('Predicted depth z',(7.2,.4),(.8,.4),arrowprops=dict(arrowstyle='<->'),ha='left')
save(f,'F27','Image-plane extent geometry','conceptual','Chat Figure 27')
cls={0:'Pedestrian',1:'Bicycle',2:'Car',3:'Motorcycle',5:'Bus',7:'Truck'}
rr=[dict(**r,cls=cls[int(r['class_id'])]) for r in read(E/'extent_class_summary.csv')]
chart('F28','Median image-plane span proxies',rr,'cls',[('median_width_proxy_m','Width proxy'),('median_height_proxy_m','Height proxy')],'phase5_extent_and_recovery_dev/extent_class_summary.csv','bar','Meters')
f,a=canvas('Selected Phase 5 research architecture',8,6)
for i,l in enumerate(['Frozen perception (Phases 1–4)\nDetection, depth, occupancy, track IDs','Persistent actor state\nGlobal point, timestamps, covariance proxy','Fixed 2-second memory\nMissing-actor candidates','Learned MLP: 30 → 32 → 16 → 1\nThreshold 0.2','Structured output\nObserved actors + retained hypotheses']):
 y=4.13-i*.87;box(a,1.4,y,7.2,.68,l,TEAL if i>=3 else LIGHT)
 if i<4:arrow(a,5,y,5,y-.19)
a.text(5,.19,'Current occupancy evidence remains separate',ha='center')
save(f,'F29','Final pipeline','conceptual','Chat Figure 29')
print('NUMBERED FIGURES',len([m for m in manifest if m['id'].startswith('F')]),flush=True)

# All unnumbered visual blocks: two failure panels already saved X01-X02.
for j,ttl in enumerate(np.arange(0,3.01,.5)):
 f,a=plt.subplots(figsize=(7,3));a.axvspan(0,ttl,color=PURPLE,alpha=.14);a.step([0,ttl,3],[1,0,0],where='post',c=PURPLE,lw=2.5);a.set(xlim=(0,3),ylim=(-.15,1.2),yticks=[0,1],yticklabels=['Drop','Keep'],xlabel='Seconds since last observation',title=f'Interactive TTL illustration — {ttl:.1f} s');a.grid(alpha=.2)
 save(f,f'X03_{j+1:02d}',f'TTL slider state {ttl:.1f}s','conceptual','Unnumbered interactive TTL; seven permitted slider values',group='additional_visuals')
s=js(R/'docs/V2/artifacts/phase5_split_summary.json');rr=[dict(partition=k,**s[k]) for k in ['train','development','test']]
f,a=plt.subplots(figsize=(8.5,2.8));left=0
for r,c in zip(rr,[GREEN,BLUE,AMBER]):
 a.barh([0],[r['scenes']],left=left,color=c);a.text(left+r['scenes']/2,0,f"{r['partition'].title()}\n{r['scenes']} scenes\n{r['keyframes']} frames\n{r['logs']} logs",ha='center',va='center',color='white',fontsize=10);left+=r['scenes']
a.set(xlim=(0,76),yticks=[],xticks=[],title='76 scenes | 3,049 keyframes | 17 recording logs')
save(f,'X04','Dataset allocation','measured','docs/V2/artifacts/phase5_split_summary.json',rr,group='additional_visuals')
flow('X05','Evaluation categories',['Supported\nProjected actor','Outside projection\nStill annotated','Annotation absent\nNo current label','Unanchored\nUnknown match'],group='additional_visuals',note='Categories are not verified existence truth.')
f,a=canvas('MLP checkpoint versus final epoch',8,3)
box(a,.5,1.3,4.3,2.6,'Selected: epoch 3\nValidation BCE 0.4747',TEAL,14);box(a,5.2,1.3,4.3,2.6,'Final: epoch 30\nValidation BCE 0.9226',LIGHT,14)
save(f,'X06','MLP checkpoint comparison','measured','phase5_learned_models/mlp_history.csv',[hist[2],hist[-1]],group='additional_visuals')
selected=read(G/'selected_scenes.csv')
for i,r in enumerate(selected,1):
 label=r['label'];scene=r['scene'];ret=float(r['retention']);f,a=plt.subplots(figsize=(8,2.7));a.barh([0],[100],color='#e5ebed');a.barh([0],[100*ret],color=GREEN if ret>.9 else AMBER);a.set(xlim=(0,100),ylim=(-.7,.7),yticks=[],xlabel='Supported retention (%)',title=f"{label.title()} retention | {scene} | {100*ret:.2f}%")
 a.text(50,0,f"{r['learned_supported']} / {r['base_supported']} supported retained",ha='center',va='center',color='white' if ret>.65 else INK,weight='bold')
 save(f,f'X07_{i:02d}',f'{label.title()} retention example card','measured','phase5_review_graphics/selected_scenes.csv',[r],group='additional_visuals')
 # actual three camera overlays mentioned in chat plus all 9 curated stills handled below
f,a=canvas('Saved-output audit: verified counts',9,4)
for i,(l,v) in enumerate([('Actor packets',500),('Gate decisions',5857),('Observed parity',9129),('BEV grids',1000),('Shard files',1500),('Duplicate IDs',0)]):
 x=.35+(i%3)*3.25;y=2.65-(i//3)*1.7;box(a,x,y,2.9,1.4,f'{v:,}\n{l}',LIGHT,13)
save(f,'X08','Audit verification cards','measured','phase5_final_audit/summary.json',[dict(metric=k,value=q[k]) for k in ['actor_packets','gate_scores','observed_exact_parity','frames','verified_shard_files','duplicates']],group='additional_visuals')
# Table data; CSV + PNG + SVG, every table from the chat separately.
def table(id,title,headers,rows,source,note=''):
 p=O/'tables'/f'{id}.csv';write(p,[dict(zip(headers,r)) for r in rows])
 import textwrap
 wraps=[]
 widths=[max(13,min(42,max(len(str(x)) for x in [headers[i]]+[r[i] for r in rows]))) for i in range(len(headers))]
 for r in rows:wraps.append(['\n'.join(textwrap.wrap(str(v),width=widths[i],break_long_words=False)) for i,v in enumerate(r)])
 fig,ax=plt.subplots(figsize=(max(8,min(12,sum(widths)*.12)),max(2.1,.55+sum(max(v.count('\n')+1 for v in row)*.35+.17 for row in wraps))));ax.axis('off');ax.set_title(title,weight='bold',color=INK,pad=14)
 tab=ax.table(cellText=wraps,colLabels=headers,cellLoc='left',colLoc='left',colWidths=np.array(widths)/sum(widths),loc='center')
 tab.auto_set_font_size(False);tab.set_fontsize(10)
 for (i,j),cell in tab.get_celld().items():
  cell.set_edgecolor('#dae4e8');cell.set_facecolor(TEAL if i==0 else '#f2f6f8' if i%2 else 'white');cell.set_text_props(color='white' if i==0 else INK,weight='bold' if i==0 else 'normal')
  cell.set_height((1 if i==0 else max(x.count('\n')+1 for x in wraps[i-1]))*.05+.055)
 save(fig,id,title,'table',source,group='tables',note=note);manifest[-1]['table_csv']=str(p.relative_to(O))
table('T01','Phases and questions',['Phase','Question answered'],[['1 — Segmentation','What type of surface am I looking at?'],['2 — Metric geometry','Where is the measured surface in 3D?'],['3 — Occupancy','What spatial evidence is available?'],['4 — Tracking','Which observations belong to the same actor?'],['5 — Persistence','Which previous actors should remain represented when observations are missing?'],['6 — Motion','How are those actors moving?'],['7 — Prediction','Where might they move next?']],'Chat Section 2')
table('T02','Actor state variables',['Variable','Meaning'],[['I_i','Scene-scoped track ID'],['c_i','Actor class'],['p_i^g','Retained global metric surface point'],['P_i','Position uncertainty proxy'],['b_i','Last observed 2D bounding box'],['h_i','Observed tracking hits'],['a_i','Time since last observation'],['a_i^m','Time since valid metric measurement'],['s_i','Heuristic persistence score']],'Chat Section 3.1; phase5_actor_pilot.py')
table('T03','Training depth-bin matched counts',['Depth bin','Matched observations'],[[r['depth_bin_m'],r['count']] for r in read(O/'plot_sources/F06.csv')]+[['Total',sum(rad['counts'].values())]],'phase5_actor_pilot/radial_proxy.json')
dd=collections.defaultdict(collections.Counter)
for r in read(D/'comparison.csv'):
 for k in ['supported_emitted','annotation_absent_emitted','unanchored_hypotheses']:dd[r['variant']][k]+=int(r[k])
table('T04','Classical development comparison',['Persistence method','Supported emissions','Unsupported emissions'],[[l,dd[k]['supported_emitted'],dd[k]['annotation_absent_emitted']+dd[k]['unanchored_hypotheses']] for k,l in [('observed_only','Observed only'),('ttl_05','Fixed 0.5 s'),('ttl_10','Fixed 1 s'),('ttl_20','Fixed 2 s'),('ttl_30','Fixed 3 s'),('adaptive_gate_only','Adaptive gate only'),('adaptive_smooth','Adaptive smoothing')]],'phase5_actor_development/comparison.csv')
table('T05','Neural network input families',['Feature category','Number','Information'],[['Age and reliability',6,'Observation age, metric age, validity, hit count, confidence, uncertainty'],['Metric geometry',4,'Ego-relative XYZ and grid validity'],['Image geometry',4,'Normalized box center, width and height'],['Class',6,'One-hot class encoding'],['History',10,'History count and three sets of XY displacements and elapsed times'],['Total',30,'Causal static features']],'phase5_learned_models/feature_schema.json')
table('T06','MLP parameter count',['Layer','Calculation','Parameters'],[['Input → hidden 1','30 × 32 + 32',992],['Hidden 1 → hidden 2','32 × 16 + 16',528],['Hidden 2 → output','16 × 1 + 1',17],['Total','',1537]],'phase5_train_learned_gate.py + classification_metrics.json')
table('T07','Training hyperparameters',['Hyperparameter','Value'],[['Optimizer','AdamW'],['Learning rate','0.002'],['Weight decay','0.001'],['Batch size','128'],['Epochs','30'],['Seed','42'],['Positive-class weight',f"{split['positive_weight']:.4f}"],['Checkpoint selection','Minimum internal-validation BCE']],'phase5_train_learned_gate.py; split_summary.json')
ml=js(M/'classification_metrics.json')
table('T08','Learned model comparison',['Model','Parameters','Best epoch','Dev AUC','Average precision'],[[r['model'],r['params'],r['best_epoch'],f"{r['development']['auc']:.4f}",f"{r['development']['ap']:.4f}"] for r in ml],'phase5_learned_models/classification_metrics.json')
table('T09','Qualified configurations',['Configuration','Supported retention','Unsupported reduction'],[[r['model']+' '+r['threshold'],f"{100*float(r['retention']):.2f}%",f"{100*float(r['unsupported_reduction']):.2f}%"] for r in read(M/'comparison.csv') if r['qualified']=='1'],'phase5_learned_models/comparison.csv')
a={r['variant']:r for r in read(A/'verified_comparison.csv') if r['gap_frames']=='all'};k0=a['ttl_20'];k1=a['learned_selected']
table('T10','Test hypothesis counts',['Metric','Fixed 2 s','MLP','Change'],[[l,int(k0[k]),int(k1[k]),int(k1[k])-int(k0[k])] for k,l in [('supported_emitted','Supported emissions'),('annotation_absent_emitted','Annotation absent'),('unanchored_hypotheses','Unanchored'),('out_of_projection_emitted','Outside projection'),('hypotheses','Total hypotheses'),('observed','Observed outputs')]],'phase5_final_audit/verified_comparison.csv')
table('T11','Seven actual missing-actor hypotheses',['Track','Class','Age (s)','Forward x (m)','Gate score'],[[r['id'],cls[int(r['cls'])],f"{float(r['age_s']):.1f}",f"{float(r['ego_x']):.2f}",f"{float(r['gate_score']):.3f}"] for r in fr],'phase5_actor_test/scene-0132/actors_gap0.csv frame 34')
table('T12','Delayed identity recovery',['Gap duration','Eligible endpoints','Actor recovered','Original ID retained'],[[r['gap'],r['n'],r['matched'],r['same_id']] for r in rr] if False else [[f"{int(r['gap_frames'])/2:g} s",r['n'],r['matched'],r['same_id']] for r in read(A/'delayed_recovery.csv') if r['delay_frames']=='3'],'phase5_final_audit/delayed_recovery.csv')
table('T13','Research disposition',['Research objective','Disposition'],[['Persistent actor representation','Implemented'],['Integration of phases 1–4','Verified'],['Classical persistence baselines','Evaluated'],['Stationary Kalman smoothing','Rejected'],['Learned persistence gate','Selected for research integration'],['Held-out point-estimate gates','Passed'],['Robust generalization','Not conclusively established'],['Long-gap reidentification','Unresolved'],['Physical actor footprints','Not validated'],['Calibrated existence probability','Not established'],['Generative predictive world model','Outside Phase 5 scope']],'Chat Section 14; phase5_research_disposition.json')
# All standalone displayed equations, plus piecewise notation faithfully represented via explicit cases.
eq=[
('Actor state',r'\mathcal{S}_i(t)=\{I_i,c_i,\mathbf{p}_i^g,P_i,b_i,h_i,a_i,a_i^m,s_i\}'),
('Backprojection',r'\mathbf{p}_c=z[(u-c_x)/f_x,\ (v-c_y)/f_y,\ 1]^T'),
('Camera to ego',r'\mathbf{p}_e=R_{ec}\mathbf{p}_c+\mathbf{t}_{ec}'),
('Ego to global',r'\mathbf{p}_g=R_{ge}\mathbf{p}_e+\mathbf{t}_{ge}'),
('Current ego frame',r'\mathbf{p}_e(t)=R_{ge}(t)^T[\mathbf{p}_g-\mathbf{t}_{ge}(t)]'),
('Actor age',r'a_i(t)=t-t_{i,\mathrm{last}}'),
('TTL emission',r'\mathrm{emit}_i(t)=1\ \mathrm{if}\ a_i(t)\leq\tau;\quad 0\ \mathrm{otherwise}'),
('Stationary prediction',r'\mathbf{p}_{t|t-1}=\mathbf{p}_{t-1}'),
('Covariance growth',r'P_{t|t-1}=P_{t-1}+q\Delta t I'),
('Kalman gain',r'K_t=P_{t|t-1}(P_{t|t-1}+R_t)^{-1}'),
('Corrected position',r'\hat{\mathbf{p}}_t=\hat{\mathbf{p}}_{t|t-1}+K_t(\mathbf{z}_t-\hat{\mathbf{p}}_{t|t-1})'),
('Joseph covariance',r'P_t=(I-K_t)P^-(I-K_t)^T+K_tR_tK_t^T'),
('Supervised labels',r'y_i=1\ (\mathrm{supported});\quad 0\ (\mathrm{outside/absent});\quad -1\ (\mathrm{unanchored})'),
('Logistic regression',r'\hat{y}=\sigma(\mathbf{w}^T\mathbf{x}+b)'),
('Sigmoid',r'\sigma(z)=\frac{1}{1+e^{-z}}'),
('MLP hidden 1',r'\mathbf{h}_1=\mathrm{ReLU}(W_1\mathbf{x}+b_1)'),
('MLP hidden 2',r'\mathbf{h}_2=\mathrm{ReLU}(W_2\mathbf{h}_1+b_2)'),
('MLP output',r'\hat{y}=\sigma(W_3\mathbf{h}_2+b_3)'),
('Weighted BCE',r'\mathcal{L}=-\frac{1}{N}\sum_{i=1}^{N}[w_+y_i\log(p_i)+(1-y_i)\log(1-p_i)]'),
('Supported retention',r'R=\frac{N_{\mathrm{supported,learned}}}{N_{\mathrm{supported,TTL2}}}'),
('Retention gate',r'R\geq0.90'),
('Unsupported reduction',r'D=1-\frac{N_{\mathrm{unsupported,learned}}}{N_{\mathrm{unsupported,TTL2}}}'),
('Reduction gate',r'D\geq0.20'),
('Width proxy',r'w_{\mathrm{proxy}}=\frac{(u_2-u_1)z}{f_x}'),
('Height proxy',r'h_{\mathrm{proxy}}=\frac{(v_2-v_1)z}{f_y}'),
('Future motion interface',r'\mathbf{v}_i(t)\approx\frac{\mathbf{p}_i(t)-\mathbf{p}_i(t-\Delta t)}{\Delta t}')]
er=[]
for i,(name,tex) in enumerate(eq,1):
 f=plt.figure(figsize=(10,1.2));f.text(.5,.48,'$'+tex+'$',ha='center',va='center',fontsize=20,color=INK);save(f,f'E{i:02d}',name,'equation','Chat displayed equation',group='equations');er.append(dict(id=f'E{i:02d}',title=name,latex=tex))
write(O/'equations/equation_index.csv',er);(O/'equations/equations.tex').write_text('\n'.join('% '+x['title']+'\n\\['+x['latex']+'\\]' for x in er)+'\n')
# All nine original measured curated examples, plus source camera for F23 and all existing original 75 test stills referenced for continuity.
for p in sorted((G/'measured_examples').glob('*.jpg')):
 t=O/'actual_camera_evidence'/p.name;shutil.copy2(p,t);assert sha(p)==sha(t);manifest.append(dict(id='CAM_'+p.stem,title=p.stem,kind='measured_camera',png=str(t.relative_to(O)),svg='',source=str(p.relative_to(R)),plot_csv='',note='Original measured corrected overlay. Include in PDF.',pdf_required=True))
source_row=next(r for r in read(V/'phase5_test_cache/scene-0132/frames.csv') if r['frame']=='34');p=Path('/home/michael/datasets/nuscenes_trainval')/source_row['image'];assert sha(p)==source_row['sha256'];t=O/'actual_camera_evidence/scene-0132_frame34_original.jpg';shutil.copy2(p,t)
manifest.append(dict(id='CAM_F23',title='Actual source camera for figure 23',kind='measured_camera',png=str(t.relative_to(O)),svg='',source=str(p),plot_csv='',note='Source image hash verified; not a synthetic camera image.',pdf_required=True))
# Exact data sources and original retained plot files, including pre-existing plots not reproduced in chat.
raw_sources=[V/'phase5_actor_pilot/radial_proxy.json',V/'phase5_actor_pilot/radial_proxy_residuals.csv',D/'comparison.csv',D/'scene_metrics.csv',M/'split_summary.json',M/'classification_metrics.json',M/'comparison.csv',M/'feature_schema.json',M/'logistic_history.csv',M/'mlp_history.csv',M/'gru_history.csv',M/'development_scores.csv',T/'learned_scores.csv',A/'summary.json',A/'verified_comparison.csv',A/'verified_actor_scene_metrics.csv',A/'verified_grid_agreement.csv',A/'sparse_grid_counts.csv',A/'delayed_recovery.csv',E/'extent_class_summary.csv',E/'image_plane_extent_proxy.csv',R/'docs/V2/artifacts/phase5/development_gate_audit.json',R/'docs/V2/artifacts/phase5_split_summary.json',G/'selected_scenes.csv',T/'scene-0132/actors_gap0.csv',B/'scene-0132/034.npz',R/'configs/v2/phase5_frozen_split.json',R/'configs/v2/phase5_frozen_test_selection.json']
srcinv=[]
for p in raw_sources:
 t=O/'plot_sources/original_inputs'/p.relative_to(R);t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,t);assert sha(p)==sha(t);srcinv.append(dict(source=str(p.relative_to(R)),copy=str(t.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)))
write(O/'plot_sources/original_input_manifest.csv',srcinv)
P=Path('/tmp/phase5_prior_pdf_review')
for p in P.glob('*'):
 if p.is_file():shutil.copy2(p,O/'prior_guide_reference'/p.name)
(O/'prior_guide_reference/format_requirements.md').write_text('''# Continuity requirements (reopened exact PDF sources)
Phase 1: 31 pages. Phase 2: 45. Phase 3: 29. Phase 4: 96. All US Letter portrait 612 x 792 pt, teal top rule and title band, "DRIVESCENE V2 / TECHNICAL STUDY GUIDE", section label at upper right, large navy page title, white background, teal table headers, alternating subtle rows, small gray captions, author/repository link and phase/page footer. Source hashes, per-page text, heading sequence and rendered samples preserved in this directory. Match renderer from Phases 1–4, not a new visual style.
Flow: standalone introduction, key results and reading map, complete roadmap, upstream context, definitions and foundations from first principles, experiment rationale and architecture, data/split governance, mathematical derivations, training and selection, measured results and genuine failures, camera examples and handoff, study checklist, reproducibility and source index. Explicitly distinguish conceptual vs measured. No assumed prior knowledge. Every approved visual and table from the manifest must have a PDF inclusion record with actual page number; check all IDs before release. Do not create PDF before explicit approval.
''')
# Preserve original 11 plots as separate supplemental images, even if some are redundant.
for p in sorted((G/'plots').glob('*.png')):
 manifest.append(dict(id='SUP_'+p.stem,title=p.stem,kind='supplemental_measured',png=str(Path('..')/'plots'/p.name),svg=str(Path('..')/'plots'/p.with_suffix('.svg').name),source=str(p.relative_to(R)),plot_csv=str(Path('..')/'plot_sources'/(p.stem+'.csv')),note='Original measured plot already preserved. Include if not identical to numbered figure; can reference same page only when content equivalent.',pdf_required=True))
dump(O/'review_asset_manifest.json',manifest)
write(O/'review_asset_manifest.csv',[{k:r.get(k,'') for k in ['id','title','kind','png','svg','source','plot_csv','table_csv','note','pdf_required']} for r in manifest])
assert len([m for m in manifest if m['id'].startswith('F')])==29
assert len([m for m in manifest if m['id'].startswith('T')])==13
assert len([m for m in manifest if m['id'].startswith('E')])==26
assert len([m for m in manifest if m['id'].startswith('X')])==16
assert len([m for m in manifest if m['id'].startswith('CAM')])==10
for r in manifest:
 p=Path(r['png']);p=p if p.is_absolute() else O/p;assert p.exists(),p
 with Image.open(p) as im:im.verify()
# Validate existing archive bytes against original SHA inventory (no raw artifacts overwritten).
W=Path('/mnt/c/Users/Michael/Downloads');archives=[]
for folder in ['DriveScene_Phase5_Evidence','DriveScene_Phase5_Review_Graphics']:
 p=W/folder;a=read(p/'inventory.csv');bad=[]
 for r in a:
  x=p/r['path']
  if not x.is_file() or sha(x)!=r['sha256']:bad.append(r['path'])
 assert not bad,(folder,bad)
 archives.append(dict(folder=folder,verified_files=len(a),bytes=sum(int(r['bytes']) for r in a),sha256_verified=True))
# Archive inventory and no missing items.
q=dict(numbered_figures=29,additional_visuals=16,tables=13,equations=26,actual_camera_assets=10,supplemental_measured_plots=11,required_manifest_items=len(manifest),original_archives=archives,prior_guides=[31,45,29,96],original_inputs_copied=len(srcinv),scope='Static content-matched redraws, not byte-identical screenshots of dynamic chat. All seven TTL states. All 29 numbered figures, all 13 tables, all 26 equations, and unnumbered cards. Measured data regenerated directly from source. Original raw artifacts verified and retained. No PDF generated.',pdf_created=False)
dump(O/'summary.json',q)
(O/'README.md').write_text('''# Phase 5 chat-review collection
Every numbered figure F01–F29, every extra visual X*, all 13 tables T*, all 26 equations E*, actual camera examples and original supplemental measured plots are listed individually in review_asset_manifest.csv. PNG and SVG for static redraws; CSV tables, formula TeX and full-precision plot CSVs. Figure 23 additionally preserves its original 0.5m NPZ and camera frame. Raw inference outputs, model checkpoints, features and evidence remain in the previously verified evidence archive; copies of exact graph inputs are here. Interactive slider saved in all seven states. Static redraws reproduce content, not the exact ChatGPT pixels. Format reference from exact previous PDFs, including extracted text and representative rendered pages. No Phase 5 PDF. Future PDF must track inclusion for every required manifest ID.
''')
# Verify copies, including new generated assets.
dst=W/'DriveScene_Phase5_Review_Graphics/chat_review_collection';assert not dst.exists();shutil.copytree(O,dst)
inv=[]
for p in sorted(O.rglob('*')):
 if p.is_file():
  t=dst/p.relative_to(O);h=sha(p);assert h==sha(t);inv.append(dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=h))
write(O/'inventory.csv',inv);shutil.copy2(O/'inventory.csv',dst/'inventory.csv');assert sha(O/'inventory.csv')==sha(dst/'inventory.csv')
print('ALL REVIEW ASSETS SAVED',json.dumps(q),'verified_mirror_files',len(inv),'bytes',sum(x['bytes'] for x in inv),flush=True)
