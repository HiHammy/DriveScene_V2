from pathlib import Path
import json,csv,hashlib,shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,FancyArrowPatch,Patch
from PIL import Image
R=Path('/home/michael/DriveScene-phase5');G=R/'results/v2/phase5_review_graphics';O=G/'chat_review_collection';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase5_Review_Graphics/chat_review_collection')
# Reuse renderer helpers but no top-level generation.
p=R/'src/v2/export_phase5_chat_review.py';src=p.read_text()
prefix=src[src.index("plt.rcParams.update"):src.index("f,a=canvas('Object permanence")]
manifest=[]
def save(fig,ident,title,kind,source,rows=None,group='figures',note=''):
 for ext in ['png','svg']:fig.savefig(O/group/f'{ident}.{ext}',bbox_inches='tight',pad_inches=.17,facecolor='white')
 plt.close(fig)
# Use the actual shared plotting functions, excluding save which updates a fresh manifest.
exec(prefix[:prefix.index('def save(')]+prefix[prefix.index('def canvas('):])
# Correct the independent evaluation categories: no directional arrows between them.
f,a=canvas('Evaluation categories: four distinct reference outcomes',10,3.9)
for i,(title,subtitle,c) in enumerate([('Supported','Previously matched actor\nstill projects in front view',GREEN),('Outside projection','Annotated actor outside\nfront-camera projection',AMBER),('Annotation absent','Prior reference has\nno current annotation',RED),('Unanchored','Prior reliable reference\nmatch not established',GRAY)]):
 x=.25+i*2.45;box(a,x,1.05,2.25,2.8,title+'\n\n'+subtitle,LIGHT,10);a.add_patch(Rectangle((x,3.58),2.25,.27,fc=c,ec='none'))
a.text(5,.3,'Separate outcomes, not sequential states. Unsupported does not establish nonexistence.',ha='center',fontsize=10)
save(f,'X05','Evaluation categories','conceptual','Chat Section 6.3',group='additional_visuals')
# Restore the state record's conceptual timeline.
f,a=canvas('Illustrative actor state record and observation history',9,4.8);road(a,.3,1.42,3.2,3.05);car(a,1.9,3.45,.75,.72,GREEN)
box(a,4,1.42,5.5,3.05,'ID 12 | Car\nPosition [24, −2, 0.8] m\nObservation age 0.5 s | previous hits 6\nStatus: hypothesis\nLast box, covariance, metric age',LIGHT,11)
a.plot([.6,9.4],[.65,.65],color=GRAY)
for x,l,c in zip(np.linspace(.6,9.4,5),['−1.5 s','−1 s','−0.5 s','0 s','Now'],[GREEN,GREEN,GREEN,PURPLE,PURPLE]):
 a.scatter(x,.65,c=c,s=35,zorder=3);a.text(x,.2,l,ha='center',fontsize=9)
save(f,'F03','Actor record','conceptual','Chat Figure 3')
# Explicit legend for F09 and mark conceptual outage.
f,a=plt.subplots(figsize=(9,3.8))
for i,g in enumerate([0,1,2,4,6]):
 for j in range(12):a.add_patch(Rectangle((j,i),.82,.65,fc=RED if g and 3<=j<3+g else GREEN))
a.set(xlim=(-.2,12),ylim=(5,-.3),yticks=np.arange(5)+.3,yticklabels=['Natural','0.5 s','1 s','2 s','3 s'],xticks=[],xlabel='Sequence of keyframes →',title='Controlled detector-output suppression')
a.spines[['left','bottom']].set_visible(False);a.legend(handles=[Patch(fc=GREEN,label='Detections available'),Patch(fc=RED,label='Artificially suppressed')],loc='upper center',bbox_to_anchor=(.5,-.08),ncol=2,frameon=False)
save(f,'F09','Controlled outage scenarios','conceptual','Chat Figure 9')
# Fix F12 to explicitly include 30 colored vector segments as in the chat.
f,a=canvas('30 causal input features',10,4)
families=[(6,'Reliability',BLUE),(4,'3D geometry',GREEN),(4,'2D geometry',AMBER),(6,'Class',PURPLE),(10,'History',RED)]
for i,(n,l,c) in enumerate(families):
 x=.3+i*1.9;box(a,x,3.2,1.7,1.15,f'{n}\n{l}');arrow(a,x+.85,3.2,5,2.1)
x=.5
for n,l,c in families:
 for _ in range(n):a.add_patch(Rectangle((x,1.35),.27,.54,fc=c));x+=.30
arrow(a,5,1.32,5,.98);box(a,2.2,.25,5.6,.7,'Standardized feature vector',TEAL)
save(f,'F12','Feature vector','conceptual','Chat Figure 12')
# Restore all legends to measured BEV.
z=np.load(O/'plot_sources/F23_original_0p5m_grid.npz');f,a=plt.subplots(figsize=(6.8,9))
for mask,c in [(z['state']==1,'#599f67'),(z['state']==2,'#d9a244')]:
 mm=mask.reshape(80,2,50,2).any((1,3));ii,jj=np.where(mm);a.scatter(jj-24.5,ii+.5,marker='s',s=15,c=c,linewidths=0)
for key,c,ss in [('observed_actor_point_count','#5bd8e5',32),('hypothesis_point_count','#df87e8',65)]:
 mm=(z[key]>0).reshape(80,2,50,2).any((1,3));ii,jj=np.where(mm);a.scatter(jj-24.5,ii+.5,s=ss,c=c,edgecolors=DARK,linewidths=.4)
a.set(facecolor=DARK,xlim=(25,-25),ylim=(0,80),aspect='equal',xlabel='Lateral distance y (m), positive left',ylabel='Forward x (m)',title='scene-0132 / frame 34 — measured BEV');a.grid(alpha=.22);a.scatter(0,1,marker='^',s=90,c=BLUE)
a.legend(handles=[Patch(fc=c,label=l) for l,c in [('Observed free','#599f67'),('Occupied surface','#d9a244'),('Observed actor points','#5bd8e5'),('Retained hypotheses','#df87e8'),('Unknown',DARK)]],loc='upper center',bbox_to_anchor=(.5,-.09),ncol=2,frameon=False,fontsize=9)
save(f,'F23','Measured scene-0132 frame 34','measured','saved raw NPZ')
# Fix table title overlap by explicit table bbox and allocated title area, using original CSV.
import textwrap
with (O/'tables/T13.csv').open() as fp:
 rr=list(csv.DictReader(fp));headers=list(rr[0])
fig,ax=plt.subplots(figsize=(9.5,5.6));ax.axis('off');ax.set_title('Research disposition',weight='bold',color=INK,pad=8)
t=ax.table(cellText=[[r[k] for k in headers] for r in rr],colLabels=headers,cellLoc='left',colLoc='left',colWidths=[.52,.48],bbox=[0,0,1,.93]);t.auto_set_font_size(False);t.set_fontsize(11)
for (i,j),c in t.get_celld().items():c.set_edgecolor('#dae4e8');c.set_facecolor(TEAL if i==0 else '#f2f6f8' if i%2 else 'white');c.set_text_props(color='white' if i==0 else INK,weight='bold' if i==0 else 'normal')
save(fig,'T13','Research disposition','table','saved table CSV',group='tables')
# Supplement exact chart-source references and mirror these targeted changes.
changed=['additional_visuals/X05','figures/F03','figures/F09','figures/F12','figures/F23','tables/T13']
for base in changed:
 for ext in ['png','svg']:shutil.copy2(O/(base+'.'+ext),W/(base+'.'+ext))
# Record corrections and rebuild new collection inventory; old archives remain untouched.
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(O/'qa_corrections.md').write_text('Visual QA corrected independent-category diagram X05 (removed arrows), restored actor-history timeline F03, detection-outage legend F09, feature-vector segments F12, measured BEV legend F23, and T13 title/table spacing. No measured values or raw data changed. Static redraws, not exact chat screenshots.\n')
shutil.copy2(O/'qa_corrections.md',W/'qa_corrections.md')
# Preserve QA sheets, and verify all current output bytes including new corrections.
for root in [O,W]:
 assert not list(root.rglob('*.pdf'))
rows=[]
for p in sorted(O.rglob('*')):
 if p.is_file() and p.name!='inventory.csv':
  r=p.relative_to(O);h=sha(p);assert h==sha(W/r);rows.append(dict(path=str(r),bytes=p.stat().st_size,sha256=h))
with (O/'inventory.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['path','bytes','sha256'],lineterminator='\n');w.writeheader();w.writerows(rows)
shutil.copy2(O/'inventory.csv',W/'inventory.csv')
print('QA CORRECTIONS VERIFIED',len(rows),'files',sum(r['bytes'] for r in rows),flush=True)
