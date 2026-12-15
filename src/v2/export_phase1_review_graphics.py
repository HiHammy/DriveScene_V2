from pathlib import Path
import sys,csv,shutil,hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/v2/phase1_review_graphics'
WIN=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase1_Review_Graphics')
# Share the verified Phase 3 drawing helpers, but use separate output.
prefix=(ROOT/'src/v2/export_phase3_review_graphics.py').read_text().split('# 01 project progression')[0]
sys.argv=[__file__,str(OUT)]
prefix=prefix.replace('OUT.mkdir(parents=True,exist_ok=False)','OUT.mkdir(parents=True,exist_ok=True)').replace('(OUT/sub).mkdir()','(OUT/sub).mkdir(exist_ok=True)')
exec(compile(prefix,__file__,'exec'))
from matplotlib.patches import PathPatch, Patch
from matplotlib.path import Path as MPath
T='#0d9488';Y='#eab308';CY='#06b6d4';PU='#a855f7'
DATA=[]
def fig(n,title,fn,labels=None,ncols=1,size=None,detail='Illustrative conceptual redraw of the chat review; not model output.'):
 f,axes=diagram(title,ncols,size or (max(7,3.6*ncols),5.0))
 for i,a in enumerate(axes):
  fn(a,i)
  if labels:txt(a,5,.3,labels[i],11,bold=True)
 save(f,f'{n:02d}_'+title.lower().replace(' ','_').replace('/','-').replace(':','').replace('','-').replace('','-').replace('(','').replace(')',''),title,'conceptual',detail)
def poly(a,points,color,alpha=1):
 a.add_patch(Polygon(points,closed=True,facecolor=color,alpha=alpha,edgecolor='none'))
def scene(a,mode='rgb',night=False):
 rect(a,.25,1,9.5,7.7,'#182635' if night else '#b5d9eb',rounding=.15)
 if mode!='mask':poly(a,[(.25,1),(.25,5),(2,7),(4,5),(6,7.5),(9.75,5),(9.75,1)],'#3f504d' if night else '#789c77')
 else:rect(a,.25,1,9.5,7.7,S)
 poly(a,[(.5,1),(4,5.9),(6,5.9),(9.5,1)],'#475569' if mode!='mask' else G)
 if mode in ['mask','overlay']:
  poly(a,[(.5,1),(4,5.9),(5,5.9),(5,1)],G,.75)
  poly(a,[(5,1),(5,5.9),(6,5.9),(9.5,1)],B,.75)
 for j,(x1,x2) in enumerate([(4,.5),(5,5),(6,9.5)]):
  line(a,[x1,x2],[5.9,1],([G,A,PU][j] if mode=='instance' else Y if mode in ['mask','overlay'] else 'white'),'--' if j==1 else '-',2.6)
 rect(a,5.8,3.2,1.15,.85,S if mode=='mask' else '#b4533f',rounding=.13)
 if mode=='detection':rect(a,5.6,3,1.55,1.25,'none',edge=A,lw=2);txt(a,6.4,4.55,'CAR',10,A,bold=True)
 if mode=='instance':
  for j,(x,c) in enumerate([(1.3,G),(5,A),(8.8,PU)]):txt(a,x,1.5,'L'+str(j+1),10,c,bold=True)
def panel(a,x,y,w,h,heading,sub='',color=T):
 rect(a,x,y,w,h,L,edge=color,rounding=.15)
 txt(a,x+w/2,y+h*.65,heading,12,color,bold=True)
 if sub:txt(a,x+w/2,y+h*.26,sub,9)
def data(n,source,metric,category,value,unit='percent',notes=''):
 DATA.append([n,source,metric,category,value,unit,notes])
def bar(n,title,labels,vals,source,detail,colors=None,maxx=None,unit='%'):
 for l,v in zip(labels,vals):data(n,source,title,l,v,unit,detail)
 barplot(f'{n:02d}_'+title.lower().replace(' ','_').replace('/','-'),title,labels,vals,detail,colors,maxx,'Percent (%)' if unit=='%' else unit)
def multi(n,title,labels,a,b,source,la,lb,detail,unit='percent'):
 for l,x,y in zip(labels,a,b):
  data(n,source,la,l,x,unit,detail);data(n,source,lb,l,y,unit,detail)
 f,ax=plt.subplots(figsize=(9,4.8));yy=np.arange(len(labels));ax.barh(yy-.18,a,.32,color=B,label=la);ax.barh(yy+.18,b,.32,color=T,label=lb);ax.invert_yaxis();ax.set_yticks(yy,labels);ax.set_xlabel('Percent (%)' if unit=='percent' else unit);ax.set_xlim(0,max(max(a),max(b))*1.28);ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2);ax.grid(axis='x',alpha=.18)
 for y,x,z in zip(yy,a,b):
  ax.text(x+.3,y-.18,f'{x:.2f}',va='center',fontsize=10);ax.text(z+.3,y+.18,f'{z:.2f}',va='center',fontsize=10)
 ax.set_title(title,loc='left',fontweight='bold');f.tight_layout();save(f,f'{n:02d}_'+title.lower().replace(' ','_'),title,'measured',detail)
P1='docs/V2/final_report/main.tex, Phase 1 semantic progression table'
REC='results/v2/segformer_b2_8k_recovery_verified_dev/summary.csv'
HIST='results/v2/segformer_b2_8k_recovery_20261214_history.csv'
CLASS='docs/V2/artifacts/classical_lane_exploration.md; original ClassicalLane_Test_20261214 CSV files'
fig(1,'Understanding the road',lambda a,i:scene(a,'overlay'),['RGB plus semantic road and lane evidence'],size=(8,5))
# roadmap
f,aa=diagram('DriveScene V2 - 12-phase roadmap',size=(11,8));a=aa[0];a.set_aspect('auto')
names=['Road and lane perception','Metric depth and geometry','Occupancy and free space','Custom temporal tracking','Persistent world model','Motion-state estimation','Trajectory prediction','Uncertainty and path conflict','CARLA validation','Personal footage','Ablations and failure propagation','Integration and technical defense']
for i,name in enumerate(names):
 x=.15+(i%2)*5;y=8.8-(i//2)*1.45
 rect(a,x,y,4.7,1.17,T if i==0 else L,edge=T if i==0 else N,rounding=.15)
 txt(a,x+.2,y+.83,f'PHASE {i+1}'+('  FOCUS' if i==0 else ''),10,'white' if i==0 else S,ha='left',bold=True)
 txt(a,x+.2,y+.35,name,10.5,'white' if i==0 else INK,ha='left',bold=True)
save(f,'02_project_roadmap','Project roadmap','conceptual','Phase 0 baseline freeze is preparatory, outside numbered phases.')
fig(3,'Three perception representations',lambda a,i:scene(a,['detection','mask','instance'][i]),['Object detection','Semantic segmentation','Structured lane instances'],3,(13,5))
fig(4,'RGB to four-class mask',lambda a,i:scene(a,['rgb','mask'][i]),['Camera image','Background / road / alternative / lane'],2,(10,5))
def prob(a,i):
 if i==0:
  for r in range(6):
   for c in range(6):rect(a,2+c,2+r,.94,.94,S if r>3 else Y if c==2 else G if c<2 else B,.8)
  rect(a,4,4,.94,.94,'none',edge=INK,lw=2)
 else:
  for j,(l,v,col) in enumerate(zip(['Background','Main road','Alternative','Lane'],[4,12,6,78],[S,G,B,Y])):
   txt(a,.4,8.5-j*2,l,10,ha='left');rect(a,.4,7.7-j*2,8,.42,L);rect(a,.4,7.7-j*2,8*v/100,.42,col);txt(a,9.5,7.9-j*2,f'{v}%',10,ha='right')
fig(5,'What happens at one pixel',prob,['Semantic image','Hypothetical class probabilities'],2,(10,5))
# split
f,ax=plt.subplots(figsize=(9,3.3));start=0
for v,c,l in [(8000,B,'Training'),(1000,T,'Development'),(1000,S,'Holdout')]:
 ax.barh([0],[v],left=start,color=c,height=.5,label=l);ax.text(start+v/2,0,f'{v:,}',ha='center',va='center',color='white',fontweight='bold');start+=v;data(6,'data/manifests/v2/bdd100k_lane_split.csv','split',l,v,'images')
ax.set(xlim=(0,10000),yticks=[],xlabel='Images');ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.36));ax.set_title('BDD100K Phase 1 data allocation',fontweight='bold');f.tight_layout();save(f,'06_data_split','Data split','measured','Designated holdout is not the reported development score.')
def iou(a,i):
 gt={(2,r) for r in range(1,6)};pred={(2,r) for r in range(1,5)}|{(3,r) for r in range(3,6)}
 for r in range(7):
  for c in range(7):
   k=(c,r);col=L
   if i==0 and k in gt:col=B
   if i==1 and k in pred:col=A
   if i==2:col=G if k in gt&pred else R if k in gt-pred else CY if k in pred-gt else L
   rect(a,1+c*1.05,1.7+r*1.05,1,.99,col)
fig(7,'Intersection over Union',iou,['Ground truth: 5','Prediction: 7','4 / (4+1+3) = 50%'],3,(12,5))
def imbalance(a,i):
 for r in range(10):
  for c in range(10):rect(a,.8+c*.84,1.3+r*.84,.79,.79,Y if i==0 and r<5 and c==4 else S,.8)
fig(8,'Why accuracy can be misleading',imbalance,['95 background + 5 lane','95% accuracy, 0% lane IoU'],2,(10,5))
def flow(a,i):
 a.set_aspect('auto')
 for j,(h,sub) in enumerate([('RGB','288 x 512'),('CNN backbone','Extract features'),('ASPP','Multi-scale dilations'),('Classifier','Four scores per pixel')]):
  x=.25+j*2.45;panel(a,x,4.3,2.18,2.1,h,sub,B if j<2 else T)
  if j<3:arrow(a,(x+2.2,5.35),(x+2.45,5.35))
 for j,rate in enumerate([1,2,3]):
  x=2.1+j*2.9
  for rr in [-1,0,1]:
   for cc in [-1,0,1]:rect(a,x+cc*rate*.17,1.9+rr*rate*.22,.16,.16,T)
  txt(a,x,1,'Dilation '+str(rate),10)
fig(9,'DeepLabV3 simplified architecture',flow,size=(12,4.8))
def transfer(a,i):
 for j,(lab,col) in enumerate([('Backbone',S if i==0 else B),('New classifier',T)]):
  x=1+j*4.6;rect(a,x,3.5,4,3,col,rounding=.25);txt(a,x+2,5.4,lab,13,'white',bold=True);txt(a,x+2,4.4,'Frozen' if i==0 and j==0 else 'Trainable',11,'white')
 arrow(a,(5,5),(5.6,5))
fig(10,'Two-stage transfer learning',transfer,['Head only','Full fine-tuning'],2,(11,5))
multi(11,'V1 versus 8k DeepLab',['V1 baseline','8k DeepLabV3'],[13.87,21.20],[32.98,49.04],P1,'Lane IoU','Foreground mIoU','Common 1000-image development split.')
# 11 convolution vs attention
def attention(a,i):
 for r in range(7):
  for c in range(7):rect(a,1+c*1.1,1.4+r*1.1,1.02,1.02,B if i==0 and 2<=r<=4 and 2<=c<=4 else L,.65)
 x,y=4.81,5.21;rect(a,x-.5,y-.5,1,1,B if i==0 else T)
 if i==1:
  for c,r in [(0,0),(6,1),(1,5),(6,6),(4,0),(0,3),(4,5)]:
   q=(1.51+c*1.1,1.91+r*1.1);line(a,[x,q[0]],[y,q[1]],T,lw=1.6);a.scatter(*q,c=T,s=28,zorder=5)
fig(11,'Convolution versus attention',attention,['Local kernel operation','Content-dependent feature interactions'],2,(11,5))
def segformer(a,i):
 a.set_aspect('auto')
 panel(a,3.7,8.2,2.6,1,'RGB','288 x 512',B)
 arrow(a,(5,8.2),(5,7.6))
 for j in range(4):
  x=.2+j*2.43;panel(a,x,5.4,2.2,1.7,f'Encoder {j+1}','Hierarchical features',B);arrow(a,(x+1.1,5.4),(5,4.4),T)
 panel(a,2.7,2.7,4.6,1.7,'MLP decoder','Project, resize and fuse')
 arrow(a,(5,2.7),(5,1.9))
 panel(a,2.7,.55,4.6,1.35,'Four-class mask','Semantic prediction')
fig(12,'SegFormer simplified architecture',segformer,size=(10,6))
multi(13,'Semantic perception progression',['V1 DeepLabV3','8k DeepLabV3','8k SegFormer-B2'],[13.87,21.20,35.24],[32.98,49.04,59.95],P1,'Lane IoU','Foreground mIoU','Historical best lane and best foreground came from different epochs.')
hist=list(csv.DictReader((ROOT/HIST).open()))
def history(n,title,metrics,scale,unit):
 f,ax=plt.subplots(figsize=(9,4.8))
 for j,(key,label) in enumerate(metrics):
  x=[int(r['global_epoch']) for r in hist];y=[float(r[key])*scale for r in hist];ax.plot(x,y,'o-',label=label,color=[B,T][j],lw=2)
  for ep,v in zip(x,y):data(n,HIST,label,str(ep),v,unit,'Full precision from CSV, not chart-rounded values.')
 ax.axvspan(.5,4.5,color=N,alpha=.13);ax.axvline(4.5,color=S,ls='--');ax.set(xlabel='Epoch (head only 1-4; full fine-tuning 5-12)',ylabel=unit,xticks=x);ax.grid(alpha=.2);ax.legend(frameon=False);ax.set_title(title,fontweight='bold',loc='left');f.tight_layout();save(f,f'{n:02d}_'+title.lower().replace(' ','_'),title,'measured','Original recovered training-history CSV.')
history(14,'Recovered SegFormer training history',[('foreground_mean_iou','Foreground mIoU'),('lane_iou','Lane IoU')],100,'percent')
history(15,'Training and validation loss',[('train_loss','Training loss'),('validation_loss','Validation loss')],1,'loss')
rr=next(csv.DictReader((ROOT/REC).open()))
bar(16,'Recovered class IoU',['Background','Main drivable road','Alternative road','Lane markings'],[100*float(rr[k]) for k in ['background_iou','drivable_iou','alternative_iou','lane_iou']],REC,'1000-image recovered checkpoint development evaluation.',[S,G,B,Y],105)
for k in ['pixel_accuracy','mean_iou','foreground_mean_iou']:data(16,REC,k,'Recovered checkpoint',100*float(rr[k]),'percent')
# 17 original measured montage, no synthetic replacement
from PIL import Image,ImageDraw
vdir=ROOT/'results/v2/segformer_b2_8k_recovery_verified_dev/visualizations'
samples=list(csv.DictReader((vdir.parent/'per_image_lane_iou.csv').open()))
f,axes=plt.subplots(3,1,figsize=(14,8));f.suptitle('Measured SegFormer examples - recovered checkpoint',fontsize=17,fontweight='bold')
for i,(a,p) in enumerate(zip(axes,[next(vdir.glob(k+'_01*')) for k in ['best','middle','worst']])):
 r=next(x for x in samples if x['sample_id'] in p.name);a.imshow(Image.open(p));a.axis('off');a.set_title(['Better','Typical','Poor'][i]+f" | {r['sample_id']} | Lane IoU {100*float(r['lane_iou']):.2f}%",fontsize=11,loc='left')
 for key in ['lane_iou','lane_intersection_pixels','lane_union_pixels','ground_truth_lane_pixels','predicted_lane_pixels']:data(17,str((vdir.parent/'per_image_lane_iou.csv').relative_to(ROOT)),key,r['sample_id'],r[key],'ratio' if key=='lane_iou' else 'pixels')
f.tight_layout(rect=[0,0,1,.94]);save(f,'17_measured_examples_montage','Actual measured examples','measured','Original unmodified panels assembled vertically, with measured IoU; not synthetic artwork.')
fig(18,'Semantic lanes versus lane identities',lambda a,i:scene(a,['mask','instance'][i]),['Single lane class','Individual lane boundary IDs'],2,(10,5))
def anchors(a,i):
 scene(a,'rgb')
 for y in [1.7,2.5,3.3,4.1,4.9,5.7]:
  line(a,[.45,9.55],[y,y],L,'--',.8)
  for x,col in [(4-(5.9-y)*3.5/4.9,CY),(6+(5.9-y)*3.5/4.9,Y)]:a.scatter(x,y,c=col,s=30,zorder=5)
fig(19,'Row-anchor lane representation',anchors,['One x-coordinate at each supported row'],size=(8,5))
def slots(a,i):
 rect(a,.4,3,9.2,6.1,S)
 for j in range(7):line(a,[3.2+j*.6,.6+j*1.45],[8.6,3.1],G if j<4 else R,'--',2)
 for j in range(4):panel(a,.6+j*2.2,.7,2,1.25,f'Slot {j+1}',color=G)
fig(20,'Four lane slots versus a complex road',slots,size=(9,5))
bar(21,'Lane-count audit',['More than 4 raw candidates','More than 4 after grouping'],[100*5178/9000,100*3790/9000],P1,'9000-image train/development audit; grouping exploratory.',[A,A],100)
for label,count in [('raw',5178),('grouped',3790),('total',9000),('maximum grouped count',25)]:data(21,P1,'lane count audit',label,count,'count')
def priors(a,i):
 scene(a,'rgb')
 for j in range(5 if i==0 else 2):
  x=3.1+j*.8 if i==0 else 4+j*2;y=1.3+j*1.5 if i==0 else .8+j*8
  line(a,[x,y],[5.9,1.1],A if i<2 else G,'--' if i<2 else '-',2.5)
fig(22,'Lane prior refinement',priors,['Initial priors','Refine candidates','Desired geometry (not achieved)'],3,(12,5))
def bez(a,i):
 p=np.array([[1,2],[2,8.7],[7.8,8.7],[9,2]])
 a.plot(*p.T,'--',c=N,lw=1.3)
 t=np.linspace(0,1,100)[:,None];z=(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t**2*p[2]+t**3*p[3]
 a.plot(*(p.T if i==0 else z.T),c=R if i==0 else G,lw=3)
 for j,q in enumerate(p):a.scatter(*q,c=B if j in [0,3] else A,s=55,zorder=5);txt(a,q[0]+.2,q[1]-.55,'P'+str(j),11,bold=True)
fig(23,'Same points different geometry',bez,['Incorrect polyline interpretation','Correct cubic Bezier interpretation'],2,(10,5))
def bezstatic(a,i):
 bez(a,1);p=np.array([[1,2],[2,8.7],[7.8,8.7],[9,2]]);q=np.array([.125,.375,.375,.125])@p;a.scatter(*q,c=R,s=90,zorder=6);txt(a,q[0],q[1]-.6,'B(0.5)',12,R,bold=True)
fig(24,'Cubic Bezier curve at t 0.5',bezstatic,['Weights: 12.5%, 37.5%, 37.5%, 12.5%'],size=(8,5),detail='Static default position of interactive chat slider; illustrative coordinates.')
def ext(a,i):
 scene(a,'rgb')
 for y in np.linspace(1.2,6.2,8):line(a,[.5,9.5],[y,y],L,'--',.7)
 line(a,[4,3.2,2.65],[5.9,4.8,3.9],G,lw=3)
 if i==0:line(a,[2.65,1.9,.8],[3.9,2.6,1.1],R,'--',3)
fig(25,'Extrapolating beyond visible annotations',ext,['Invented continuation','Segment-aware supported rows only'],2,(10,5))
def correction(a,i):
 a.set_aspect('auto')
 for j,(title,sub) in enumerate([('Preserve C/L annotation semantics','Decode original path'),('Reconstruct visible segment','No invented continuation'),('Sample on 72 fixed rows','Keep original row indices'),('Round-trip audit','36,361 markings; 501 images; zero failures')]):
  y=7.7-j*2.15;panel(a,1.2,y,7.6,1.65,title,sub)
  if j<3:arrow(a,(5,y),(5,y-.5))
fig(26,'Corrected target validation',correction,size=(9,7),detail='Actual audit counts in the conceptual flowchart; source Phase 1 report.')
for l,v in [('markings',36361),('roundtrip images',501),('decode failures',0),('roundtrip failures',0)]:data(26,P1,'adapter validation',l,v,'count')
def mem(a,i):
 scene(a,'rgb',True)
 if i==0:line(a,[4,.5],[5.9,1],G,lw=3);line(a,[6,9.5],[5.9,1],G,lw=3)
 else:
  for x,y in [([1,3,2,5],[1,4,6,8]),([8,6,7,5],[1,3,5,8]),([2,5,8],[3,2,4])]:line(a,x,y,R,lw=2.7)
fig(27,'Tiny set memorization failure',mem,['Desired learned fit','Observed failure pattern (schematic)'],2,(10,5))
def status(a,i):
 a.set_aspect('auto')
 for j,name in enumerate(['CUDA execution','Pretrained backbone','BDD path decoding','Visible path reconstruction','Fixed row target packing','501-image target round trip','8-image learned geometry']):
  y=9-j*1.2;ok=j<6;rect(a,.8,y-.55,8.4,.9,L,rounding=.15);txt(a,1.1,y-.1,name,12,ha='left');txt(a,8.8,y-.1,'PASS' if ok else 'FAIL',12,G if ok else R,ha='right',bold=True)
fig(28,'CLRerNet diagnostic status',status,size=(10,6.5),detail='Actual diagnostic disposition from original Phase 1 log.')
def classical(a,i):
 scene(a,'rgb')
 if i==1:
  rect(a,.25,1,9.5,7.7,'#17273a')
  line(a,[4,.5],[5.9,1],'white',lw=2);line(a,[6,9.5],[5.9,1],'white',lw=2)
  line(a,[.8,2.3],[7,6.5],S,lw=1);line(a,[7,9],[6,7],S,lw=1)
 elif i==2:
  poly(a,[(1,1),(4,5.9),(6,5.9),(9,1)],T,.28)
  for x,y in [(3,4.5),(2,3.3),(7,4.5),(8,3.3)]:a.scatter(x,y,c=A,s=30,zorder=5)
 elif i==3:
  poly(a,[(1,1),(4,5.9),(6,5.9),(9,1)],G,.5)
  line(a,[4,1],[5.9,1],G,lw=3);line(a,[6,9],[5.9,1],G,lw=3)
fig(29,'Classical lane detection pipeline',classical,['RGB input','Color and edge cues','Geometric region','Fitted boundaries'],4,(15,5))
def conditions(a,i):
 scene(a,'rgb',i==1)
 if i==0:line(a,[4,.5],[5.9,1],G,lw=3);line(a,[6,9.5],[5.9,1],G,lw=3)
 elif i==1:line(a,[8,3],[6,1],R,'--',3);line(a,[6.8,5],[7.5,1],R,'--',3)
 else:
  a.add_patch(PathPatch(MPath([(4,5.9),(6,4.4),(2,1)],[MPath.MOVETO,MPath.CURVE3,MPath.CURVE3]),fill=False,color='white',lw=3))
  line(a,[4,.8],[5.9,1],R,'--',2)
fig(30,'Classical methods under different conditions',conditions,['Clean highway','Poor visibility','Curved geometry'],3,(12,5))
bar(31,'Lane marking IoU comparison',['Classical paint filtering','Classical fitted ego boundaries','Improved line segment detector','8k DeepLabV3','Historical SegFormer-B2'],[2.3699,.4370,9.4347,21.20,35.24],CLASS+'; '+P1,'Different evaluation subsets; not a matched head-to-head. Classical line segment method selected on 200 and evaluated on 800 development images.',[S,S,A,B,T],42)
def robust(a,i):
 x=np.array([1.3,2,3,4,5,6,7,8]);y=x+.3
 a.scatter(x,y,c=B,s=35);a.scatter([1.2,8.6,6.8],[7.6,2.3,1.2],c=R,s=35,alpha=.45 if i else 1)
 line(a,[.8,9],[3.5,5.8] if i==0 else [1.1,9.3],A if i==0 else G,lw=3)
fig(32,'Least squares versus robust fitting',robust,['Outliers influence least squares','Consensus rejects outliers'],2,(10,5))
multi(33,'Synthetic outlier fitting experiment',['20% outliers','40% outliers'],[10.851,15.687],[.943,3.692],CLASS,'Least squares','RANSAC','Synthetic contamination with privileged association; not end-to-end camera accuracy.','pixels')
def integrate(a,i):
 if i==0:scene(a,'mask')
 elif i==1:road(a,'depth')
 else:grid(a,1.5,1.5,10,10,.7,free={(c,r) for r in range(5) for c in range(3,7)},occ={(7,6),(8,6),(7,7)});ego(a,5,.9)
fig(34,'From semantics to spatial evidence',integrate,['Phase 1: semantic evidence','Phase 2: metric depth','Phase 3: BEV evidence'],3,(12,5))
multi(35,'Downstream semantic fusion benefit',['Depth only','Broad semantic gate','Integrated candidate'],[85.55,61.58,61.02],[15.18,5.44,4.26],'Phase 3 development 81-frame CSV and phase3_project_log.md','FREE recall','False-FREE','Integrated candidate includes additional actor vetoes.')
# Preserve unmodified measured images and the complete raw data backing the selected examples.
for p in sorted(vdir.glob('*.png'))+sorted((ROOT/'docs/V2/final_report/figures').glob('0[12]_clrernet*')):
 dest=OUT/'03_original_measured_examples'/p.name
 shutil.copy2(p,dest)
 assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
 manifest.append(('03_original_measured_examples/'+p.name,p.stem,'original measured',str(p)))
# Preserve all original classical experiment media in existing archive, no duplicate bulk footage here.
# Additional exact source counts from the original per-image CSV.
gt=[x for x in samples if int(x['ground_truth_lane_pixels'])>0]
for metric,count in [('development images',len(samples)),('annotated lane present',len(gt)),('annotated lane present with zero intersection',sum(int(x['lane_intersection_pixels'])==0 for x in gt)),('annotated lane absent',len(samples)-len(gt)),('annotated lane absent with nonzero prediction',sum(int(x['ground_truth_lane_pixels'])==0 and int(x['predicted_lane_pixels'])>0 for x in samples)),('pooled intersection pixels',sum(int(x['lane_intersection_pixels']) for x in samples)),('pooled union pixels',sum(int(x['lane_union_pixels']) for x in samples))]:
 data(17,str((vdir.parent/'per_image_lane_iou.csv').relative_to(ROOT)),metric,'1000-image recovered evaluation',count,'count')
# Replace downstream figure data with original full-precision ratios converted to percent.
sem_file='results/v2/phase3_semantic_gated_free_space/semantic_gate_ablation_summary.json'
cand_file='results/v2/phase3_candidate_interface/summary.json'
ss=json.loads((ROOT/sem_file).read_text())['variant_results']
cc=json.loads((ROOT/cand_file).read_text())['variants']['surface_1']
DATA[:]=[d for d in DATA if d[0]!=35]
for label,src,vals in [('Depth only',sem_file,ss['depth_only']),('Broad semantic gate',sem_file,ss['broad_all_drivable_plus_lane']),('Integrated candidate',cand_file,cc)]:
 for metric,key1,key2 in [('FREE recall','free_recall_on_sparse_reference_mean','free_recall'),('False-FREE','false_free_rate_on_reference_occupied_mean','false_free')]:
  data(35,src,metric,label,100*vals[key1 if key1 in vals else key2],'percent','Full precision converted from ratio; plotted values rounded.')
# Directly preserve the data used in the review with exact precision where the raw source is available.
for m in ['lane_iou','foreground_mean_iou','pixel_accuracy','mean_iou']:
 if m in rr:data(16,REC,m,'Recovered checkpoint raw ratio',rr[m],'ratio')
calc=[('V1 to 8k DeepLab lane relative improvement',.1387,.2120,'(new-old)/old*100'),('8k DeepLab to SegFormer lane relative improvement',.2120,.3524,'(new-old)/old*100'),('V1 to SegFormer lane ratio',.1387,.3524,'new/old'),('V1 to 8k DeepLab foreground gain',.3298,.4904,'(new-old)*100')]
(OUT/'04_plot_source_data').mkdir(exist_ok=True)
with (OUT/'04_plot_source_data'/'review_plot_data.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['figure','source','metric','category','value','unit','limitations']);w.writerows(DATA)
with (OUT/'04_plot_source_data'/'derived_calculations.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['calculation','baseline_ratio','new_ratio','formula','result','source'])
 for name,x,y,formula in calc:
  result={'(new-old)/old*100':(y-x)/x*100,'new/old':y/x,'(new-old)*100':(y-x)*100}[formula];w.writerow([name,x,y,formula,result,P1])
 for k in ['lane_iou','foreground_mean_iou']:
  w.writerow(['Recovered '+k,'',rr[k],'ratio*100',float(rr[k])*100,REC])
for p in [ROOT/HIST,ROOT/REC,vdir.parent/'per_image_lane_iou.csv',ROOT/'results/v2/deeplabv3_data_scale_history.csv']:
 shutil.copy2(p,OUT/'04_plot_source_data'/p.name)
with (OUT/'manifest.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['path_or_stem','title','type','provenance_and_limits']);w.writerows(manifest)
# Extra comparison plot was unnumbered in chat; preserve as 10b.
for p in (OUT/'02_measured_plots').glob('11_v1_versus_8k_deeplab.*'):
 p.rename(p.with_name(p.name.replace('11_','10b_',1)))
m=OUT/'manifest.csv';m.write_text(m.read_text().replace('02_measured_plots/11_v1_versus_8k_deeplab','02_measured_plots/10b_v1_versus_8k_deeplab'))
p=OUT/'04_plot_source_data/review_plot_data.csv'
rows=list(csv.DictReader(p.open()))
for row in rows:
 if row['figure']=='11' and row['metric'] in ['Lane IoU','Foreground mIoU']:row['figure']='10b'
with p.open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
(OUT/'README.txt').write_text('Phase 1 review graphics: all 35 numbered figures plus the unnumbered DeepLab comparison (10b). PNG and SVG. Conceptual figures are faithful redraws, not exact exported chat images. Figure 24 is a static version of the interactive curve. Figure 17 uses original measured screenshots rather than the conceptual recreations. 12 original recovered-model panels and 2 original CLRerNet figures also copied without changes. Review data CSV contains values and source references; derived calculations CSV records exact arithmetic. Historical source metrics have limited original precision; do not invent missing raw records. The full original evidence archive is DriveScene_V2_Raw_Evidence in Windows Downloads. No PDF or new training/inference.\n')
for p in OUT.rglob('*.png'):
 with Image.open(p) as im:im.verify()
for folder in ['01_conceptual_diagrams','02_measured_plots','03_original_measured_examples']:
 ps=sorted(p for p in (OUT/folder).iterdir() if p.suffix in ['.png','.jpg'])
 tw,th=390,260;cols=3;im=Image.new('RGB',(tw*cols,th*((len(ps)+cols-1)//cols)),'#e8edf3');draw=ImageDraw.Draw(im)
 for i,p in enumerate(ps):
  v=Image.open(p).convert('RGB');v.thumbnail((tw-10,th-30));x=i%cols*tw;y=i//cols*th
  im.paste(v,(x+(tw-v.width)//2,y+4));draw.text((x+8,y+th-20),p.stem[:55],fill=INK)
 im.save(OUT/('preview_'+folder+'.jpg'),quality=90)
shutil.copy2(Path(__file__),OUT/Path(__file__).name)
shutil.copytree(OUT,WIN,dirs_exist_ok=True)
for p in OUT.rglob('*'):
 if p.is_file():assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((WIN/p.relative_to(OUT)).read_bytes()).digest()
print('FIGURES',len(list((OUT/'01_conceptual_diagrams').glob('*.png'))),len(list((OUT/'02_measured_plots').glob('*.png'))),len(list((OUT/'03_original_measured_examples').glob('*'))),'PNG and SVG redrawn; original measured images preserved; copies verified.',flush=True)
