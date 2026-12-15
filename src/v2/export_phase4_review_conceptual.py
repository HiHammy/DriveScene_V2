from pathlib import Path
import csv,json,hashlib,shutil,ast
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle,Ellipse,Circle,Polygon,Wedge,FancyArrowPatch
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';S=R/'src/v2'
O=V/'phase4_comprehensive_review_assets'
O.mkdir(exist_ok=False)
for n in ['01_conceptual_diagrams','02_measured_plots','03_original_measured_images','04_plot_source_data','05_equations','06_file_reference','07_source_scripts','08_original_preserved_graphics']:(O/n).mkdir()
C=O/'01_conceptual_diagrams';P=O/'04_plot_source_data';E=O/'05_equations'
blue='#547180';green='#459282';amber='#b68349';red='#b96d56';grey='#64748b';ink='#26323d'
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans','mathtext.fontset':'stix','axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False})
manifest=[]
def write(p,rr):
 rr=list(rr)
 if not rr:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)),lineterminator='\n');w.writeheader();w.writerows(rr)
def save(fig,d,n,sec,caption,kind='conceptual',source='Static redraw of chat review'):
 for ext in ['png','svg']:
  p=d/(n+'.'+ext);fig.savefig(p,dpi=220,bbox_inches='tight',pad_inches=.15,facecolor='white')
  manifest.append(dict(file=str(p.relative_to(O)),section=sec,kind=kind,source=source,caption=caption))
 plt.close(fig)
def canvas(title,sub='',size=(9,5),lim=(0,10,0,6)):
 f,a=plt.subplots(figsize=size);a.set(xlim=lim[:2],ylim=lim[2:]);a.axis('off');a.set_aspect('equal');a.set_title(title,fontsize=16,pad=14)
 if sub:f.text(.5,.025,sub,ha='center',fontsize=10,color=grey)
 return f,a
def box(a,x,y,w,h,t,sub='',c=blue):
 a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.06,rounding_size=.12',fc=c+'20',ec=c,lw=1.5))
 a.text(x+w/2,y+h*(.62 if sub else .5),t,ha='center',va='center',fontsize=11,weight='bold',color=ink)
 if sub:a.text(x+w/2,y+h*.26,sub,ha='center',va='center',fontsize=9,color=grey)
def arrow(a,p,q,c=grey,ls='-',rad=0):
 a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=13,color=c,lw=1.4,linestyle=ls,connectionstyle=f'arc3,rad={rad}'))
def car(a,x,y,w=.7,h=1.1,c=green,l=''):
 a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.02,rounding_size=.12',fc=c,ec=ink,lw=.8))
 a.add_patch(Rectangle((x-w*.35,y+h*.12),w*.7,h*.25,fc='#c9e0e5',ec='none'))
 if l:a.text(x,y-h*.65,l,ha='center',va='top',fontsize=9,weight='bold')
def road(a,x,y,w,h):
 a.add_patch(Rectangle((x,y),w,h,fc='#e2e8ec',ec='#cbd5df'))
 a.add_patch(Polygon([(x+.12*w,y),(x+.88*w,y),(x+.64*w,y+h),(x+.36*w,y+h)],fc='#75818a',ec='none'))
 a.plot([x+w/2,x+w/2],[y,y+h],'--',color='white',lw=1.3)
def flow(n,sec,title,nodes,caption):
 h=len(nodes)*1.2+.3;f,a=canvas(title,'Conceptual illustration / not measured data',(8,max(4,h*.65)),(0,10,0,h))
 for i,(t,u) in enumerate(nodes):
  y=h-1.1-i*1.2;box(a,1.4,y,7.2,.88,t,u,green if i else blue)
  if i:arrow(a,(5,y+1.2),(5,y+.88))
 save(f,C,n,sec,caption)
f,a=canvas('DriveScene V2 roadmap','Phase 4 is highlighted; Phases 5-12 remain future work',(8,9),(0,10,0,12))
for i,t in enumerate(['Semantic segmentation','Metric depth and geometry','BEV occupancy','Temporal object tracking','Persistent actor state','Physical motion estimation','Trajectory prediction','Risk and uncertainty','Simulation integration','Personal driving data','Ablation studies','Final integration and defense']):box(a,.65,11-i*.94,8.7,.72,f'{i+1:02d}  {t}',c=green if i==3 else grey)
save(f,C,'01_roadmap','1','All twelve phases.')
f,a=canvas('Object detection versus tracking','Conceptual frames retain the same physical identities',(10,4),(0,12,0,4.3))
for i in range(3):
 x=.25+i*4;road(a,x,.5,3.5,3.3);car(a,x+1.25+i*.12,1.4+i*.42,l='ID 12');car(a,x+2.3-i*.1,2.7-i*.32,.55,.8,amber,'ID 27');a.text(x+1.75,.2,f'Frame {i+1}',ha='center',weight='bold')
save(f,C,'02_tracking_sequence','2','Three frames with persistent IDs.')
f,a=canvas('Initial hybrid association hypothesis','Conceptual architecture, later rejected for primary single-camera association')
box(a,3.2,4.9,3.6,.7,'Camera image');box(a,.5,3,4,1.1,'Image space','Pixels and IoU');box(a,5.5,3,4,1.1,'Metric space','Physical observations',green)
arrow(a,(5,4.9),(2.5,4.1));arrow(a,(5,4.9),(7.5,4.1));box(a,2,1.3,6,1,'Hybrid association','Image + metric costs',amber)
arrow(a,(2.5,3),(3.7,2.3));arrow(a,(7.5,3),(6.3,2.3));box(a,3.1,.1,3.8,.7,'Persistent identity',c=green);arrow(a,(5,1.3),(5,.8));save(f,C,'03_hybrid_hypothesis','3','Original architecture hypothesis.')
f,a=canvas('Six cameras in a shared ego frame','Illustrative sectors, not calibrated fields of view',(7,7),(-4.4,4.4,-4.4,4.4))
for i,(ang,n) in enumerate(zip([90,30,-30,-90,-150,150],['FRONT','FRONT RIGHT','BACK RIGHT','BACK','BACK LEFT','FRONT LEFT'])):
 c=green if i==0 else amber if i==1 else blue
 a.add_patch(Wedge((0,0),3.5,ang-27,ang+27,fc=c+'26',ec=c,lw=1.5));a.text(3.9*np.cos(np.deg2rad(ang)),3.9*np.sin(np.deg2rad(ang)),n,ha='center',va='center',fontsize=9,weight='bold')
car(a,0,0,.9,1.6,blue);save(f,C,'04_six_camera_layout','4','Front and front-right are tested views.')
f,a=canvas('3D cuboid to 2D projected reference','Projected rectangle can include invisible portions of an actor')
p=np.array([[.8,3.6],[2.1,4.2],[3.4,3.6],[2.1,3],[.8,1.6],[2.1,2.2],[3.4,1.6],[2.1,1]])
edges=[(0,1),(1,2),(2,3),(3,0),(0,4),(1,5),(2,6),(3,7),(4,5),(5,6),(6,7),(7,4)]
for i,j in edges:a.plot(*p[[i,j]].T,c=blue,lw=1.8)
a.text(2.1,.35,'3D annotation',ha='center',weight='bold');arrow(a,(3.7,2.7),(5,2.7),amber);a.add_patch(Rectangle((5.2,.8),4.4,4.1,fc='#e2e8f0',ec=grey))
p=p+np.array([5.5,0])
for i,j in edges:a.plot(*p[[i,j]].T,c=grey,lw=1.4)
a.add_patch(Rectangle((6.3,1),2.6,3.2,fill=False,ec=green,lw=2));a.text(7.5,.35,'Projected reference',ha='center',weight='bold');save(f,C,'05_projected_reference','4','Camera calibration and ego-pose transformation.')
f,a=canvas('Intersection over Union (IoU)','Conceptual numerical example',(8,4),(0,10,0,5))
a.add_patch(Rectangle((1,1.3),4,2.6,fc=blue+'30',ec=blue,lw=2));a.add_patch(Rectangle((2.2,1.3),4,2.6,fc=amber+'30',ec=amber,lw=2));a.add_patch(Rectangle((2.2,1.3),2.8,2.6,fc=green+'80',ec='none'));a.text(1,4.2,'Reference',color=blue,weight='bold');a.text(6.2,1,'Prediction',color=amber,ha='right',weight='bold');a.text(8,2.7,'IoU = 0.538',ha='center',weight='bold',fontsize=15)
save(f,C,'06_iou_overlap','5','100 x 65 boxes, shift 30 px.')
write(P/'conceptual_iou_slider.csv',[dict(shift_px=i,intersection=max(0,100-i)*65,union=13000-max(0,100-i)*65,iou=max(0,100-i)*65/(13000-max(0,100-i)*65)) for i in range(111)])
f,a=canvas('Identity switch','Same actors; IDs exchange',(9,3.8),(0,12,0,4))
for i in range(4):
 x=3*i;a.add_patch(Rectangle((x+.1,.4),2.7,3.1,fc='#eff3f5',ec='none'))
 for j,(c,y) in enumerate([(green,2.8-i*.45),(amber,1.1+i*.45)]):
  cx=x+.75+j*1.4;a.add_patch(Circle((cx,y),.35,fc=c));a.text(cx,y,str(j+1 if i<2 else 2-j),color='white',ha='center',va='center',weight='bold')
 a.text(x+1.5,.12,f'Frame {i+1}',ha='center')
a.axvline(6,color=red,ls='--');save(f,C,'07_identity_switch','5','Identity swap in frame three.')
flow('08_metric_relationship','5','Tracking evaluation dimensions',[('DetA','Detection accuracy'),('AssA','Association accuracy'),('HOTA','Geometric mean at each threshold; then average')],'LocA separately measures localization.')
flow('09_bytetrack_passes','6','ByteTrack association',[('Cached detections','Retain low-confidence candidates'),('High-confidence association','Match existing tracks'),('Low-confidence recovery','Match remaining tracks'),('Track lifecycle','Initialize, retain, recover or expire')],'Simplified ByteTrack principle.')
flow('10_custom_tracker_loop','7','DS-Track-C tracking loop',[('Object detections','Box, confidence and class'),('Predict existing tracks','Kalman state and covariance'),('Association costs','IoU, innovation and uncertainty'),('Linear assignment','Class and measurement gating'),('Measurement correction','Update state and covariance'),('Track lifecycle','Create, confirm, recover or expire')],'Retained state feeds the next frame.')
f,a=canvas('Eight-dimensional image state','Pixel-coordinate rates are not physical velocity')
a.add_patch(Rectangle((2.4,1.2),3,3.5,fill=False,ec=green,lw=2));car(a,3.9,2.9,1.4,2.5,blue);a.plot([3.9,7.7],[2.9,2.9],ls='--',c=grey);a.plot([3.9,3.9],[2.9,.5],ls='--',c=grey);arrow(a,(3.9,2.9),(6.3,4.7),amber);a.text(6.4,4.8,'Image velocity',color=amber);a.annotate('',(2.4,5),(5.4,5),arrowprops={'arrowstyle':'<->','color':grey});a.text(3.9,5.15,'Width',ha='center');a.annotate('',(2,1.2),(2,4.7),arrowprops={'arrowstyle':'<->','color':grey});a.text(1.7,3,'Height',rotation=90,ha='center');a.text(7.8,2.9,'(cx, cy)',va='center')
save(f,C,'11_image_state','7.1','Box center, dimensions and rates.')
f,a=plt.subplots(figsize=(8,4.5));x=np.linspace(0,10,401)
for mu,sig,c,lab in [(4,2,blue,'Prediction'),(7,2,amber,'Measurement'),(5.5,np.sqrt(2),green,'Updated estimate')]:
 a.plot(x,np.exp(-.5*((x-mu)/sig)**2)/(sig*np.sqrt(2*np.pi)),c=c,lw=2.5,label=lab);a.axvline(mu,c=c,ls=':')
a.set(xlabel='Illustrative position',ylabel='Probability density',title='Kalman prediction, measurement and update');a.legend(frameon=False);a.grid(alpha=.15);save(f,C,'12_kalman_update','7.3','Prior mean 4 variance 4, measurement 7 variance 4.')
write(P/'conceptual_kalman_slider.csv',[dict(measurement=round(z,1),measurement_std=round(r,1),gain=4/(4+r*r),updated=4+4/(4+r*r)*(z-4),posterior_variance=4*(1-4/(4+r*r))) for z in np.linspace(0,10,101) for r in np.linspace(.5,5,46)])
f,a=canvas('Covariance gating: same displacement, different uncertainty','Conceptual ellipses, not measured confidence regions',(10,5),(0,12,0,5))
for cx,w,h,c,n in [(3,2.1,1.5,blue,'Low uncertainty'),(9,4.6,2.9,green,'High uncertainty')]:
 a.add_patch(Ellipse((cx,2.5),w,h,fc=c+'23',ec=c,lw=2));a.scatter(cx,2.5,c=c,s=45);a.scatter(cx+1.45,2.95,c=amber,s=70);a.plot([cx,cx+1.45],[2.5,2.95],ls='--',c=amber);a.text(cx,4.5,n,ha='center',weight='bold');a.text(cx,.35,'Outside gate' if cx==3 else 'Inside gate',ha='center',color=red if cx==3 else green,weight='bold',fontsize=13)
save(f,C,'13_low_high_uncertainty_gating','7.4','Low/high uncertainty with outside/inside gate.')
cost=np.array([[.12,.85,.72],[.77,.18,.63],[.56,.62,.09]])
f,a=plt.subplots(figsize=(6.8,4.6));a.imshow(cost,cmap='YlGn_r',vmin=0,vmax=1)
for i in range(3):
 for j in range(3):
  a.text(j,i,f'{cost[i,j]:.2f}',ha='center',va='center',weight='bold')
  if i==j:a.add_patch(Rectangle((j-.48,i-.48),.96,.96,fill=False,ec=green,lw=3))
a.set(xticks=range(3),xticklabels=['Detection A','Detection B','Detection C'],yticks=range(3),yticklabels=['Track 1','Track 2','Track 3'],title='Illustrative assignment cost matrix')
save(f,C,'14_assignment_matrix','7.5','Synthetic association example.')
write(P/'conceptual_assignment_matrix.csv',[dict(track=i+1,detection='ABC'[j],cost=cost[i,j]) for i in range(3) for j in range(3)])
f,a=canvas('Track lifecycle','Two consecutive hits normally confirm; first-frame exception')
for x,t,u,c in [(.25,'Tentative','New detection',blue),(3.7,'Confirmed','Reliable track',green),(7.1,'Lost','No match',amber)]:box(a,x,3.8,2.65,1.15,t,u,c)
arrow(a,(2.9,4.4),(3.7,4.4));arrow(a,(6.35,4.4),(7.1,4.4));arrow(a,(8.4,3.8),(5,3.8),green,rad=-.35);a.text(6.7,2.95,'Reacquired',c=green,ha='center');box(a,3.1,.6,4,1.1,'Expired / deleted','Age or insufficient evidence',red);arrow(a,(8.4,3.8),(6,1.7),red);arrow(a,(1.5,3.8),(4.2,1.7),red);save(f,C,'15_track_lifecycle','7.6','Lifecycle including recovery.')
flow('16_metric_backprojection','8','Metric observation from RGB',[('Image detection + predicted depth','Select visible surface observation'),('Back-project camera intrinsics','Camera-coordinate point'),('Transform camera to ego','Calibrated extrinsics'),('Transform ego to global','Timestamp-specific pose')],'Point is not necessarily object centroid.')
f,a=canvas('Visible surface versus physical center','The observed surface can change with viewpoint')
for i in range(11):a.plot([i,i],[0,6],c='#e3e9ed',lw=.6)
for i in range(7):a.plot([0,10],[i,i],c='#e3e9ed',lw=.6)
car(a,5,3.5,2,3,blue);a.scatter([5,5],[3.5,2],c=[blue,red],s=65,zorder=4);a.plot([5,5],[2,3.5],ls='--',c=red);a.annotate('Physical center',(5,3.5),(6.8,3.7),arrowprops={'arrowstyle':'-','color':grey});a.annotate('Visible surface',(5,2),(6.8,1.9),arrowprops={'arrowstyle':'-','color':grey});arrow(a,(5,.3),(5,1.8),green);save(f,C,'17_surface_vs_center','8','Different measurement targets.')
f,a=canvas('Supervised identity pair generation','Positive pair: A to A; negative pair: A to B',(9,4.8),(0,10,0,5))
for i in range(2):
 x=.2+i*5.15;road(a,x,.55,4.4,4);car(a,x+1.4,1.8+i*.4,.8,1.1,green,'ID A');car(a,x+3,3.2-i*.35,.7,1,amber,'ID B');a.text(x+2.2,.2,f'Frame {i+1}',ha='center',weight='bold')
arrow(a,(1.6,1.8),(6.75,2.2),green,'--',.10);arrow(a,(1.6,1.8),(8.35,2.85),red,'--',-.1);save(f,C,'18_supervised_pairs','13','User-favored pair illustration.')
flow('19_appearance_embedding','15','Appearance feature extraction',[('RGB crop','128 x 128'),('Frozen ResNet18','Remove classifier'),('512-D embedding','L2 normalize'),('Cosine similarity','Compare appearance memory')],'Pretrained backbone remained frozen.')
def mlp(n,sec,title,labels,sub):
 f,a=canvas(title,sub,(11,6),(0,13,0,7));yy=np.linspace(6.3,.8,len(labels));h1=np.linspace(5.8,1.2,5);h2=np.linspace(5.4,1.6,4)
 for y,l in zip(yy,labels):
  box(a,.1,y-.27,4,.54,l,c=grey)
  for q in h1:a.plot([4.1,5.8],[y,q],lw=.7,c=grey,alpha=.36)
 for y in h1:
  for q in h2:a.plot([5.8,8.3],[y,q],lw=.7,c=green,alpha=.4)
  a.add_patch(Circle((5.8,y),.19,fc='#d1e6e1',ec=green,lw=1.5,zorder=5))
 for y in h2:
  a.plot([8.3,11],[y,3.5],lw=1,c=green,alpha=.55);a.add_patch(Circle((8.3,y),.19,fc='#d1e6e1',ec=green,lw=1.5,zorder=5))
 a.add_patch(Circle((11,3.5),.36,fc='#f5e5cf',ec=amber,lw=2,zorder=5));a.text(11,3.5,'p',ha='center',va='center',weight='bold',zorder=6);a.text(11,2.95,'Same object?',ha='center',weight='bold');a.text(2.1,.1,'Input features',ha='center',weight='bold');a.text(7,.1,'32 -> 16 hidden units',ha='center',weight='bold');a.text(11,.1,'Compatibility score',ha='center',weight='bold')
 save(f,C,n,sec,'Illustrative nodes; actual widths labeled.')
mlp('20_association_mlp','16','Learned detection-to-track association',['Bounding-box IoU','Metric displacement','Appearance similarity','Measurement uncertainty','Detection confidence','Motion residual','Time since last observation'],'Illustrative nodes; model variants have 9, 10 or 15 input features.')
f,a=plt.subplots(figsize=(8,4.5));t=np.arange(1,41);tr=.19+.19*np.exp(-t/10);dv=.23+.12*(1-np.exp(-np.maximum(t-2,0)/12));a.plot(t,tr,c=blue,lw=2.5,label='Training loss');a.plot(t,dv,c=green,lw=2.5,label='Development loss');a.axvline(2,c=amber,ls='--',label='Early checkpoint');a.set(title='Illustrative overfitting pattern',xlabel='Epoch',ylabel='Illustrative loss');a.legend(frameon=False);a.grid(alpha=.15);save(f,C,'21_overfitting_schematic','17','Synthetic schematic, not actual loss data.')
write(P/'conceptual_overfitting.csv',[dict(epoch=x,training=y,development=z) for x,y,z in zip(t,tr,dv)])
f,a=canvas('Within-track ranking','Illustrative correct candidate should outrank alternatives')
box(a,.2,2.35,2.8,1.2,'Track A','Existing identity')
for y,n,sub,c in [(4.4,'Detection A','Positive 0.85',green),(2.4,'Detection B','Negative 0.61',amber),(.4,'Detection C','Negative 0.30',amber)]:box(a,5.8,y,3.8,1.1,n,sub,c);arrow(a,(3,2.95),(5.8,y+.55),c)
save(f,C,'22_ranking_candidates','18','Synthetic ranking scores.')
f,a=canvas('2 Hz keyframes versus 12 Hz camera observations','Idealized timing; actual timestamps used',(10,3.8),(0,12,0,4))
for y,n in [(2.8,'2 Hz keyframes'),(1.2,'12 Hz stream')]:
 a.text(.2,y+.5,n,weight='bold');a.plot([.5,11.5],[y,y],c=grey)
 for i,x in enumerate(np.linspace(.5,11.5,13)):
  if y>2 and i%6:continue
  a.add_patch(Rectangle((x-.11,y-.18),.22,.36,fc=green if i%6==0 else '#a7b4bf'))
for x,z in zip([.5,6,11.5],['0 s','0.5 s','1 s']):a.text(x,.45,z,ha='center')
save(f,C,'23_camera_cadence','19','Same annotated keyframes plus intermediate images.')
f,a=canvas('Global camera-motion compensation','Ego camera motion can displace a stationary actor in the image',(10,4.6),(0,12,0,5))
for i in range(2):
 x=.2+i*6;road(a,x,.6,5.5,4)
 for j in range(6):a.add_patch(Rectangle((x+.3+j*.83-i*.22,3.7-(j%2)*.25),.44,.45,fc='#bcc7d0',ec='none'));a.scatter(x+.5+j*.83-i*.22,3.9-(j%2)*.25,s=12,c=amber)
 car(a,x+3.9-i*1.1,1.9,.9,1.2,green);a.text(x+2.75,.25,['Previous image','Current image'][i],ha='center',weight='bold')
arrow(a,(4.1,1.9),(9,1.9),amber,'--',.15);save(f,C,'24_camera_motion','20','Conceptual optical-flow feature motion.')
flow('25_gmc_pipeline','20','Camera motion estimation',[('Mask foreground detections','Select background points'),('Lucas-Kanade optical flow','Forward/backward check'),('RANSAC similarity transform','Quality and inlier gates'),('State and covariance warp','Identity fallback if unreliable')],'Image-space compensation, not full physical ego-motion.')
f,a=canvas('DS-Track-A: final architecture','Classical association; frozen visual embeddings',(10,7),(0,12,0,8))
box(a,4,7,4,.65,'RGB frames');box(a,.3,5.7,5.4,.8,'YOLOv8m','Detection observations');box(a,6.3,5.7,5.4,.8,'Background optical flow','Camera motion',green);arrow(a,(6,7),(3,6.5));arrow(a,(6,7),(9,6.5))
for x,t,u in [(.2,'ResNet18','512-D features'),(4.1,'Kalman filter','Motion prediction'),(8,'State warp','GMC correction')]:box(a,x,4.2,3.7,.9,t,u,green)
arrow(a,(3,5.7),(2.05,5.1));arrow(a,(3,5.7),(5.95,5.1));arrow(a,(9,5.7),(9.85,5.1));box(a,2,2.7,8,1,'Motion + appearance association','Gating and assignment',amber)
for x in [2.05,5.95,9.85]:arrow(a,(x,4.2),(6,3.7))
box(a,2.8,1.35,6.4,.85,'State update and lifecycle',c=green);arrow(a,(6,2.7),(6,2.2));box(a,3.6,.1,4.8,.7,'DS-Track-A output','Raw detector geometry',green);arrow(a,(6,1.35),(6,.8));save(f,C,'26_selected_architecture','21','Selected single-camera architecture.')
f,a=canvas('Front camera and front-right: shared actor','Illustrative overlap, not calibrated fields of view',(8,7),(-4.5,6,-2,6))
a.add_patch(Wedge((0,0),5.5,50,130,fc=blue+'24',ec=blue,lw=1.8));a.add_patch(Wedge((0,0),5.5,-15,65,fc=amber+'26',ec=amber,lw=1.8));a.add_patch(Wedge((0,0),5.5,50,65,fc=green+'55',ec=green,lw=1.8,ls='--'));car(a,0,0,.9,1.6,blue);car(a,2.2,3.5,.65,1.1,green);a.text(-2.5,3.2,'Front camera',ha='center',weight='bold');a.text(3.9,1.5,'Front-right',ha='center',weight='bold');a.annotate('Shared actor',(2.2,3.5),(3.5,4.6),arrowprops={'arrowstyle':'-','color':green},ha='center',color=green,weight='bold');save(f,C,'27_front_front_right_shared_actor','22','User-favored shared actor illustration.')
f,a=canvas('Local identities to global identity','Conceptual cross-camera identity unification',(10,5),(0,12,0,6))
for i in range(2):
 x=.3+i*6;road(a,x,2.3,5.3,3.2);car(a,x+(3.7 if i==0 else 1.4),3.65,.85,1.2,green,['Local ID 14','Local ID 7'][i]);a.text(x+2.65,2.03,['Front','Front-right'][i],ha='center',weight='bold')
box(a,3.4,.25,5.2,.9,'Shared global ID 23',c=green);arrow(a,(2.95,1.9),(5,1.15));arrow(a,(8.95,1.9),(7,1.15));save(f,C,'28_local_global_identity','22','Local IDs linked to shared global ID.')
mlp('29_cross_camera_mlp','23','DS-Track-X: learned overlap association',['Visual appearance','Metric geometry','Projection consistency','Detection confidence','Box shape and depth','Time alignment'],'Actual architecture: 13 -> 32 -> 16 -> 1; 993 trainable parameters.')
f,a=canvas('Temporal camera handoff','Identity must survive a non-overlapping observation gap',(9,4.2),(0,12,0,4.5))
for y,n,start,end,c in [(2.9,'Front camera',.4,5,blue),(1.5,'Front-right camera',6.7,11.6,green)]:
 a.text(.4,y+.45,n,weight='bold');a.add_patch(Rectangle((.4,y),11.2,.35,fc='#e2e8f0'));a.add_patch(Rectangle((start,y),end-start,.35,fc=c))
a.add_patch(Rectangle((5,1.35),1.7,2.1,fill=False,ec=amber,ls='--'));a.text(5.85,.95,'Observation gap',ha='center',c=amber,weight='bold');arrow(a,(4.9,3.05),(6.8,1.68),green,'--');a.text(.4,.25,'Earlier');a.text(11.6,.25,'Later',ha='right');save(f,C,'30_temporal_handoff','25','Dormant identity across a gap.')
f,a=canvas('Final research disposition','Separate validated modules, integration future work')
box(a,2.9,4.9,4.2,.75,'Camera observations');box(a,.25,3.2,4.5,1.1,'DS-Track-A','Single-camera motion + appearance',green);box(a,5.25,3.2,4.5,1.1,'DS-Track-X','Learned two-view overlap',amber);arrow(a,(5,4.9),(2.5,4.3));arrow(a,(5,4.9),(7.5,4.3));box(a,.25,1.7,4.5,.9,'Single-camera tracks',c=green);box(a,5.25,1.7,4.5,.9,'Cross-camera link cues',c=amber);arrow(a,(2.5,3.2),(2.5,2.6));arrow(a,(7.5,3.2),(7.5,2.6));box(a,2.4,.15,5.2,.9,'Future Phase 5','Persistent actor state',grey);arrow(a,(2.5,1.7),(4.2,1.05),grey,'--');arrow(a,(7.5,1.7),(5.8,1.05),grey,'--');save(f,C,'31_final_modules','32','Separate modules, not integrated surround system.')
f,a=canvas('Phase 5 integration objective','Planned, not implemented')
for x,y,n,t in [(.3,4.7,'Phase 1','Semantic understanding'),(5.2,4.7,'Phase 2','Metric geometry'),(.3,3.1,'Phase 3','Occupancy'),(5.2,3.1,'Phase 4','Temporal tracking')]:box(a,x,y,4.5,.95,n,t,green);arrow(a,(x+2.25,y),(5,1.4),grey,'--')
box(a,2.2,.35,5.6,1.05,'Phase 5','Persistent actor state',amber);save(f,C,'32_phase5_integration','37','Future integration.')
write(O/'06_file_reference'/'conceptual_manifest.csv',manifest)
print('DONE',len(list(C.glob('*.png'))),'conceptual redraws',flush=True)
