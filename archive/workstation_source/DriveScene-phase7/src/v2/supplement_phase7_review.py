from pathlib import Path
import csv,json,hashlib,shutil,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image
R=Path('/home/michael/DriveScene-phase7');S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=read(S/'inventory.csv')
for z in old:assert sha(S/z['path'])==sha(W/z['path'])==z['sha256'],z['path']
a=read(S/'review_asset_manifest.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'mathtext.fontset':'stix','svg.fonttype':'path','figure.facecolor':'white'})
dark='#17273a';teal='#087f83';blue='#477caf';gray='#8492a2';gold='#d99837'
def save(f,id,title,src,kind='conceptual',folder='figures',replace=False):
 for ext in ['png','svg']:f.savefig(S/folder/(id+'.'+ext),dpi=240,bbox_inches='tight',pad_inches=.14)
 plt.close(f)
 z=dict(id=id,title=title,kind=kind,path=f'{folder}/{id}.png',source=src)
 if replace:a[:]=[x for x in a if x['id']!=id]
 a.append(z)
def box(ax,x,y,w,h,t,c=teal):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03',fc='#eef4f6',ec=c,lw=1.5));ax.text(x+w/2,y+h/2,t,ha='center',va='center',color=dark,fontsize=10)
def arrow(ax,x,y,xx,yy):ax.annotate('',(xx,yy),(x,y),arrowprops=dict(arrowstyle='->',color=gray,lw=1.5))
f,ax=plt.subplots(figsize=(8,5));ax.set(xlim=(0,8),ylim=(0,5));ax.axis('off')
box(ax,.4,4,3,.65,'Static vector: 46 values',blue);box(ax,4.6,4,3,.65,'History: 5 × 5 + mask')
box(ax,.4,2.9,3,.65,'MLP: 46 → 48 → 32',blue);box(ax,4.6,2.9,3,.65,'GRU or LSTM: 5 → 32')
arrow(ax,1.9,4,1.9,3.55);arrow(ax,6.1,4,6.1,3.55);arrow(ax,1.9,2.9,3.6,2.25);arrow(ax,6.1,2.9,4.4,2.25)
box(ax,2.05,1.65,3.9,.6,'Concatenate + query time / 3: 65 values')
arrow(ax,4,1.65,4,1.3);box(ax,2.3,.65,3.4,.65,'Decoder: 65 → 48 → 2',blue);arrow(ax,4,.65,4,.3);ax.text(4,.08,'Average local velocity × elapsed time = displacement',ha='center')
ax.set_title('Actual recurrent architecture (MLP omits history branch)',loc='left',fontweight='bold');save(f,'F06','Recurrent forecast architecture','phase7_temporal_protocol.json',replace=True)
f,ax=plt.subplots(figsize=(7,4));ax.axis('off');x=[['dx','dy','dt','sigma','range']]+[['x','x','x','x','x'] for _ in range(3)]+[['0','0','0','x','x'],['0','0','0','0','0']];t=ax.table(cellText=x,rowLabels=['Features','t-3','t-2','t-1','t0','Padding'],loc='center',cellLoc='center');t.scale(1,1.55)
for (i,j),c in t.get_celld().items():c.set_facecolor('#dceeed' if 0<i<5 else '#edf0f4');c.set_edgecolor('white')
ax.set_title('Sequence example: mask [1, 1, 1, 1, 0]',loc='left');save(f,'F24','Padded temporal history and mask','conceptual example, not measured')
f,ax=plt.subplots(figsize=(8,4));ax.set(xlim=(0,8),ylim=(0,4));ax.axis('off')
box(ax,.2,2.85,1.4,.6,'Previous cell');box(ax,2.0,2.85,1.4,.6,'Forget ×');box(ax,4.0,2.85,1.4,.6,'Add +');box(ax,6.1,2.85,1.5,.6,'New cell')
arrow(ax,1.6,3.15,2,3.15);arrow(ax,3.4,3.15,4,3.15);arrow(ax,5.4,3.15,6.1,3.15)
box(ax,2.9,1.5,1.8,.6,'Input × candidate');arrow(ax,3.8,2.1,4.7,2.85)
box(ax,5.8,1.5,1.9,.6,'tanh × output gate');arrow(ax,6.85,2.85,6.85,2.1)
box(ax,5.8,.35,1.9,.6,'Hidden output');arrow(ax,6.75,1.5,6.75,.95);ax.text(.2,.6,'Gates depend on the current input\nand previous hidden state.',color=dark)
ax.set_title('LSTM cell: information flow',loc='left');save(f,'F25','LSTM memory cell','conceptual standard LSTM')
road=[('1','Road/lane perception'),('2','Calibration and metric geometry'),('3','Occupancy and free space'),('4','Temporal tracking'),('5','Persistent actor world state'),('6','Motion-state estimation'),('7','Trajectory prediction'),('8','Uncertainty and path conflict'),('9','CARLA validation'),('10','Personal generalization'),('11','Ablations and failure database'),('12','Report, demo, and defense')]
write(S/'plot_sources/roadmap.csv',[dict(phase=n,topic=t) for n,t in road])
f,ax=plt.subplots(figsize=(7,7));ax.set(xlim=(0,1),ylim=(0,12));ax.axis('off')
for i,(n,t) in enumerate(road):y=11.65-i;box(ax,.08,y-.42,.84,.63,n+'  '+t,teal if n=='7' else gray)
ax.set_title('DriveScene V2 research roadmap',loc='left');save(f,'F26','Twelve-phase roadmap','DriveScene_v2_Assignment.pdf')
# fix matrix row breaks in full LaTeX source; preserve exact display math.
p=S/'equations/equations.tex';s=p.read_text();matrix=r'\hat{\mathbf{T}}=\begin{bmatrix}' + r'\\'.join(r'\hat{x}_{'+str(i)+r'}&\hat{y}_{'+str(i)+'}' for i in range(1,7)) +r'\end{bmatrix}\in\mathbb{R}^{6\times2}'
s=re.sub(r'\\begin\{equation\*\}\n[^\n]*\\tag\{7\.6\}\n\\end\{equation\*\}',lambda m:'\\begin{equation*}\n'+matrix+'\\tag{7.6}\n\\end{equation*}',s);p.write_text(s)
# Additional tables using saved full precision.
A=R/'docs/V2/artifacts/phase7';B=R/'docs/V2/artifacts/phase67_scaling'
def table(id,title,header,rr,src):
 f,ax=plt.subplots(figsize=(9,.48*len(rr)+1.3));ax.axis('off');tb=ax.table(cellText=rr,colLabels=header,loc='center',cellLoc='center');tb.auto_set_font_size(False);tb.set_fontsize(10);tb.scale(1,1.45)
 for (i,j),c in tb.get_celld().items():c.set_facecolor(dark if i==0 else '#e9f4f4' if i%2 else 'white');c.set_text_props(color='white' if i==0 else dark);c.set_edgecolor('#dbe4ed')
 ax.set_title(title,loc='left',fontweight='bold');save(f,id,title,src,'table','tables')
d=[dict(partition='train',original_scenes=32,expanded_scenes=194,original_windows=2733,expanded_windows=15238),dict(partition='development',original_scenes=19,expanded_scenes=19,original_windows=1398,expanded_windows=1398),dict(partition='held-out distinct cohorts',original_scenes=25,expanded_scenes=58,original_windows=1642,expanded_windows=3370)]
write(S/'plot_sources/T04.csv',d);table('T04','Original versus expanded dataset',['Partition','Old scenes','New scenes','Old windows','New windows'],[list(z.values()) for z in d],'plot_sources/T04.csv')
r=read(B/'confirmation_trajectory_metrics.csv');q=[z for z in r if float(z['horizon_s'])==3 and z['group']=='all'];cv=next(z for z in q if z['method']=='cv_hgb');ls=next(z for z in q if z['method']=='lstm')
keys=['displacement_ade_m','displacement_fde_m','absolute_ade_m','absolute_fde_m']
g=[]
for k in keys:
 b=float(cv[k]);c=float(ls[k]);th=b*(.95 if k.startswith('displacement') else 1.02);g.append(dict(metric=k,baseline=b,candidate=c,threshold=th,passed=c<=th))
m=[z for z in r if float(z['horizon_s'])==3 and z['group']=='moving'];b=min(float(z['displacement_fde_m']) for z in m if z['method'] in ['cv_hgb','cv_kf']);c=float(next(z for z in m if z['method']=='lstm')['displacement_fde_m']);g.append(dict(metric='moving_displacement_fde_m',baseline=b,candidate=c,threshold=b*1.05,passed=c<=b*1.05))
write(S/'plot_sources/T05.csv',g);table('T05','Expanded LSTM frozen confirmation gates',['Metric','Required max (m)','Measured (m)','Outcome'],[[z['metric'].replace('_m','').replace('_',' '),f"{z['threshold']:.5f}",f"{z['candidate']:.5f}",'PASS' if z['passed'] else 'FAIL'] for z in g],'plot_sources/T05.csv')
# Save source of additions, provenance note, and fully reverify all files.
shutil.copy2(Path(__file__),S/'supplement_phase7_review.py')
(S/'review_status.md').write_text('Review-first only. All plots use saved original or expanded metrics and selected raw prediction arrays, not a new experiment. Static diagrams are redraws of chat content; the original photographs and measured overlays are local. Original and expanded test cohorts distinct. No Phase 7 PDF, no promotion, no Phase 8. LaTeX source and PNG/SVG equation previews saved; full LaTeX compiler not found on WSL PATH, so actual PDF typesetting must be verified before release.\\n')
write(S/'review_asset_manifest.csv',a)
inv=[dict(path=str(p.relative_to(S)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(S.rglob('*')) if p.is_file() and p.name!='inventory.csv'];write(S/'inventory.csv',inv)
for z in inv:
 p=S/z['path'];dest=W/z['path'];dest.parent.mkdir(parents=True,exist_ok=True)
 if not dest.exists() or sha(dest)!=z['sha256']:shutil.copy2(p,dest)
 assert sha(dest)==sha(p)==z['sha256']
shutil.copy2(S/'inventory.csv',W/'inventory.csv')
for z in a:
 p=S/z['path']
 with Image.open(p) as im:im.verify()
print('ASSETS',len(a),'FILES',len(inv),'BYTES',sum(z['bytes'] for z in inv))
print('GATES',json.dumps(g)); print('MATRIX',matrix)
