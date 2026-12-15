"""Static high-resolution redraws of the three approved Phase4 planning cards.
Screenshot originals are saved separately in chat; no measured claims."""
from pathlib import Path
import shutil,hashlib,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Circle,Polygon,PathPatch
from matplotlib.path import Path as MPath
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4_iteration2_planning_graphics';O.mkdir(exist_ok=False)
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Planning_Graphics/01_conceptual_diagrams')
bg='#1c1c1c';fg='#f3f4f6';grey='#8fa0b5';teal='#459282';gold='#b68349';red='#dc6254'
def canvas(w,h):
 fig,ax=plt.subplots(figsize=(w/52,h/52),facecolor=bg);ax.set_facecolor(bg);ax.set(xlim=(0,w),ylim=(h,0),aspect='equal');ax.axis('off');fig.subplots_adjust(left=.015,right=.985,top=.985,bottom=.015);return fig,ax
def box(ax,x,y,w,h,c=grey,fill='#292c30',lw=1.2,rad=4):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle=f'round,pad=0,rounding_size={rad}',facecolor=fill,edgecolor=c,linewidth=lw))
def line(ax,xy,c=grey,ls='-',lw=1,alpha=1):
 ax.plot(*zip(*xy),color=c,linestyle=ls,linewidth=lw,alpha=alpha,zorder=1)
def text(ax,x,y,t,fs=10,bold=False,c=fg,ha='center'):
 ax.text(x,y,t,fontsize=fs,ha=ha,va='center',fontweight='bold' if bold else 'normal',color=c,zorder=5)
def save(fig,stem):
 for ext in ['png','svg']:
  p=O/(stem+'.'+ext);fig.savefig(p,dpi=220,facecolor=bg);shutil.copy2(p,W/p.name);assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((W/p.name).read_bytes()).digest()
 plt.close(fig)
fig,a=canvas(350,450)
box(a,105,5,140,34);text(a,175,22,'Camera images',12,True)
line(a,[(175,39),(175,51),(57,51),(57,64)]);line(a,[(175,51),(175,64)]);line(a,[(175,51),(293,51),(293,64)])
for x,t,sub in [(4,'YOLO','Object detection'),(122,'Depth model','Metric geometry'),(240,'Visual encoder','Object appearance')]:
 box(a,x,64,106,51);text(a,x+53,84,t,11,True);text(a,x+53,101,sub,9);line(a,[(x+53,115),(x+53,137)])
for x,t,sub in [(4,'Kalman filter','Motion prediction'),(122,'Reliability model','Depth uncertainty'),(240,'Re-ID features','Visual similarity')]:
 box(a,x,137,106,51,teal,'#20312e');text(a,x+53,158,t,10.5,True);text(a,x+53,173,sub,9)
line(a,[(57,188),(57,205),(175,221)]);line(a,[(175,188),(175,221)]);line(a,[(293,188),(293,205),(175,221)])
box(a,45,221,260,56,gold,'#342d24',1.8,6);text(a,175,243,'Our learned association network',13,True);text(a,175,260,'Predicts detection-to-track compatibility',10)
line(a,[(175,277),(175,294)]);box(a,65,294,220,40,teal,'#20312e');text(a,175,310,'Assignment and state update',11,True);text(a,175,324,'Lifecycle and identity management',9)
line(a,[(175,334),(175,351)]);box(a,65,351,220,39,teal,'#20312e');text(a,175,372,'Persistent object identities',12,True)
line(a,[(285,370),(342,370),(342,162),(230,162)],ls='--',alpha=.7)
for x,y,c,t in [(10,409,grey,'Existing models'),(133,409,teal,'Custom components'),(10,427,gold,'Proposed trained network')]:
 box(a,x,y-4,8,8,c,c,.5,1);text(a,x+13,y,t,9,False,grey,'left')
text(a,175,444,'Candidate architecture; not a validated final design.',8,c=grey)
save(fig,'08_proposed_learned_tracker_architecture')
fig,a=canvas(340,285)
features=['Bounding-box IoU','Metric displacement','Appearance similarity','Measurement uncertainty','Detection confidence','Motion residual','Time since last observation']
for i,t in enumerate(features):
 y=25+32*i;box(a,3,y-11,133,23,grey,'#292c30',.8,4);text(a,69,y,t,9)
 for q in [44,89,134,179,224]:line(a,[(136,y),(160,q)],grey,lw=.7,alpha=.4)
for y in [44,89,134,179,224]:
 for q in [65,112,159,206]:line(a,[(180,y),(218,q)],teal,lw=.8,alpha=.5)
 a.add_patch(Circle((170,y),10,facecolor='#26413a',edgecolor=teal,linewidth=1.2,zorder=3))
for q in [65,112,159,206]:
 a.add_patch(Circle((228,q),10,facecolor='#26413a',edgecolor=teal,linewidth=1.2,zorder=3));line(a,[(238,q),(274,135)],teal,lw=1,alpha=.75)
a.add_patch(Circle((290,135),16,facecolor='#4b3926',edgecolor=gold,linewidth=2,zorder=3));text(a,290,135,'p',13,True);text(a,290,166,'Same object?',9,True);text(a,290,181,'Probability',9)
text(a,69,254,'Input features',10,True);text(a,200,254,'Hidden layers',10,True);text(a,290,254,'Output',10,True);text(a,170,277,'Proposed association MLP; illustrative layer sizes.',8.5,c=grey)
save(fig,'09_learned_association_network')
fig,a=canvas(340,235)
for i in [0,1]:
 dx=i*175;box(a,4+dx,7,156,148,'#272c2e','#272c2e',.7,5)
 a.add_patch(Polygon([(50+dx,18),(110+dx,18),(155+dx,145),(9+dx,145)],facecolor='#64748b',edgecolor='none'))
 line(a,[(80+dx,18),(80+dx,145)],fg,'--',1)
 x=32+i*5+dx;y=67-i*9;box(a,x,y,38,58,teal,teal,.5,7);box(a,x+6,y+8,26,15,'#d4e4e8','#d4e4e8',.5,3);text(a,x+19,y+67,'ID A',8.5,True)
 x=94-i*6+dx;y=36+i*7;box(a,x,y,29,44,gold,gold,.5,5);box(a,x+5,y+6,19,14,'#d4e4e8','#d4e4e8',.5,3);text(a,x+14,y-7,'ID B',8.5,True)
 text(a,82+dx,174,f'Frame {i+1}',11,True)
for verts,c in [([(74,91),(120,85),(178,76),(210,81)],teal),([(74,96),(139,140),(206,32),(262,62)],red)]:
 a.add_patch(PathPatch(MPath(verts,[MPath.MOVETO,MPath.CURVE4,MPath.CURVE4,MPath.CURVE4]),fill=False,edgecolor=c,lw=2,ls='--',zorder=4))
text(a,8,198,'Positive pair: Object A -> Object A',10,c=teal,ha='left');text(a,8,216,'Negative pair: Object A -> Object B',10,c=red,ha='left');text(a,170,231,'Illustrative labels from persistent instance IDs.',8,c=grey)
save(fig,'10_supervised_association_pairs')
(O/'README.txt').write_text('Static high-resolution redraws of approved in-chat diagrams. Original screenshots cropped to PNG separately in chat. All conceptual; no experiment results. The p label in diagram is illustrative; weighted-BCE network outputs in pilot are uncalibrated compatibility scores.\\n')
shutil.copy2(__file__,O/Path(__file__).name)
print('Saved 3 PNG/SVG redraw pairs, Windows mirror verified.',flush=True)
