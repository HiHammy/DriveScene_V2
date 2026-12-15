from pathlib import Path
import sys,json,csv,shutil,hashlib
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/v2/phase4_planning_graphics'
WIN=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Planning_Graphics')
prefix=(ROOT/'src/v2/export_phase3_review_graphics.py').read_text().split('# 01 project progression')[0]
sys.argv=[__file__,str(OUT)]
prefix=prefix.replace('OUT.mkdir(parents=True,exist_ok=False)','OUT.mkdir(parents=True,exist_ok=True)').replace('(OUT/sub).mkdir()','(OUT/sub).mkdir(exist_ok=True)')
exec(compile(prefix,__file__,'exec'))
from matplotlib.patches import Wedge
from PIL import Image
T='#0d9488'; Y='#eab308'; P='#4338ca'
def camera(a):
 rect(a,.3,1,9.4,7.8,'#b6d7e8',rounding=.13)
 a.add_patch(Polygon([(.3,1),(4,6.6),(6,6.6),(9.7,1)],facecolor='#475569'))
 line(a,[5,5],[1,6.6],'white','--',1.8)
def mesh(a):
 rect(a,.4,1,9.2,7.8,L,.4)
 for q in np.linspace(.4,9.6,12):line(a,[q,q],[1,8.8],N,':',.6)
 for q in np.linspace(1,8.8,10):line(a,[.4,9.6],[q,q],N,':',.6)
f,aa=diagram('V1 image-space versus proposed geometry-aware tracking',size=(10,7.3));a=aa[0];a.set_aspect('auto')
for i in range(3):
 x=.25+i*3.25;rect(a,x,6.2,3.0,2.8,'#b6d7e8',rounding=.12)
 a.add_patch(Polygon([(x,6.2),(x+1.15,8.2),(x+1.85,8.2),(x+3,6.2)],facecolor='#475569'))
 line(a,[x+1.5,x+1.5],[6.2,8.2],'white','--',1)
 xx=x+.5+i*.35;yy=6.5+i*.18
 rect(a,xx,yy,.95,.8,S,rounding=.1);rect(a,xx-.07,yy-.06,1.09,.94,'none',edge=G,lw=2);rect(a,xx-.07,yy+.88,1.09,.38,G)
 txt(a,xx+.48,yy+1.07,'ID 17',9,'white',bold=True);txt(a,x+1.5,5.9,f'Frame {i+1}',10)
txt(a,5,5.35,'V1: 2D boxes and persistent image-space ID',13,bold=True)
rect(a,.25,.7,9.5,3.8,L,.55,rounding=.12)
for x in np.linspace(.3,9.7,13):line(a,[x,x],[.75,4.45],N,':',.7)
for y in np.linspace(.75,4.45,6):line(a,[.3,9.7],[y,y],N,':',.7)
line(a,[2,4.2,6.4,8.6],[1.7,2.4,3.1,3.8],T,'--',2)
for i,(x,y) in enumerate([(2,1.7),(4.2,2.4),(6.4,3.1)]):
 a.add_patch(Ellipse((x,y),1.2+i*.2,.8+i*.12,facecolor=T,edgecolor=T,alpha=.18))
 rect(a,x-.34,y-.25,.68,.5,T,rounding=.08)
ego(a,.8,1.6);txt(a,5,.2,'V2 proposal: metric position, motion and uncertainty',13,bold=True)
save(f,'01_v1_vs_v2_tracking','V1 versus proposed V2 tracking','conceptual','Planning schematic; no Phase 4 experiment or improvement claimed.')
f,aa=diagram('How Phases 1-3 could inform temporal tracking',size=(11,7));a=aa[0];a.set_aspect('auto')
for i,(x,t,sub,c) in enumerate([(0.3,'Phase 1','Semantics',G),(3.55,'Phase 2','Metric depth',B),(6.8,'Phase 3','Occupancy',T)]):
 rect(a,x,6.15,2.9,2.9,L,.7,edge=c,rounding=.12);txt(a,x+1.45,8.75,t,13,bold=True)
 if i<2:
  rect(a,x+.2,6.85,2.5,1.6,'#475569' if i==0 else P)
  if i==0:a.add_patch(Polygon([(x+.35,6.85),(x+1.15,8.25),(x+1.75,8.25),(x+2.55,6.85)],facecolor=G))
  else:
   for j,col in enumerate([P,B,T,'#84cc16',Y]):
    rect(a,x+.25+j*.15,8.05-j*.25,2.4-j*.3,.22,col)
  rect(a,x+1.75,7.2,.55,.4,S,rounding=.06)
 else:grid(a,x+.43,6.95,8,6,.25,free={(c,r) for c in range(2,6) for r in range(4)},occ={(5,4),(6,4)})
 txt(a,x+1.45,6.5,sub,11,bold=True);arrow(a,(x+1.45,6.1),(5,4.85),S)
for y,t,sub,c in [(3.35,'Phase 4: Custom temporal tracker','Prediction, association, uncertainty',T),(1.15,'Phase 5: Persistent world model','Future integration of actor state',S)]:
 rect(a,1.1,y,7.8,1.3,L,edge=c,lw=2,rounding=.12);txt(a,5,y+.86,t,14,bold=True);txt(a,5,y+.35,sub,11)
arrow(a,(5,3.35),(5,2.45),S)
txt(a,5,.45,'Proposed inputs; semantic and occupancy cues are optional ablations.',10)
save(f,'02_phase1_2_3_inputs','Phase 1-3 tracking inputs','conceptual','Optional context; Phase 2 metric observations primary. Not implemented.')
f,aa=diagram('Why physical geometry may help association',2,(11,5.4))
a,b=aa;camera(a)
rect(a,4.1,4.1,2.8,1.8,B,rounding=.14);rect(a,2.8,2.8,3.5,2.25,A,rounding=.14)
rect(a,3.96,3.96,3.08,2.08,'none',edge=B,lw=2);rect(a,2.66,2.66,3.78,2.53,'none',edge=A,lw=2)
for patch in a.patches[-4:]:patch.set_zorder(4)
txt(a,5,.45,'2D camera view: overlapping boxes',11,bold=True)
mesh(b);ego(b,5,1.45)
line(b,[5,6.5],[1.45,7.6],N,'--');line(b,[5,3.9],[1.45,3.55],N,'--')
vehicle(b,6.1,7.15,.8,1.1,B);vehicle(b,3.5,3.1,.8,1.1,A)
for patch in b.patches[-7:]:patch.set_zorder(4)
txt(b,7.4,7.7,'35 m',12,B,ha='left',bold=True);txt(b,4.6,3.65,'12 m',12,A,ha='left',bold=True);txt(b,5,.45,'Metric top-down view: separated actors',11,bold=True)
save(f,'03_2d_vs_metric_association','2D versus metric association','conceptual','Illustrative positions and distances; not measured outputs.')
f,aa=diagram('Proposed custom tracking loop',size=(9,9.5));a=aa[0];a.set_aspect('auto')
steps=[('Object detections','Bounding boxes, confidence, class and depth'),('Predict existing tracks','Kalman filter and motion model'),('Calculate association costs','2D overlap, metric distance, uncertainty'),('Assign detections to tracks','Hungarian algorithm and gating'),('Update track state','Measurement correction and covariance'),('Manage track lifecycle','Create, confirm, miss or delete tracks')]
for i,(t,sub) in enumerate(steps):
 y=8.65-i*1.53;c=T if i in [2,3] else S
 rect(a,.65,y,8.55,1.14,'#dceeea' if i in [2,3] else L,edge=c,lw=1.8,rounding=.13)
 txt(a,4.925,y+.77,t,14,bold=True);txt(a,4.925,y+.31,sub,11)
 if i<5:arrow(a,(4.925,y),(4.925,y-.39),S)
line(a,[9.2,9.64,9.64,9.25],[1.57,1.57,7.69,7.69],T,'--',1.7);arrow(a,(9.65,7.69),(9.2,7.69),T,'--')
txt(a,4.9,.3,'Conceptual loop; exact state and cost functions to be selected.',10)
save(f,'04_custom_tracking_loop','Proposed custom tracking loop','conceptual','Proposed design; no implementation authorized or completed.')
f,aa=diagram('Six-camera surround perception opportunity',size=(8,8));a=aa[0]
for i,(t,angle) in enumerate([('FRONT',90),('FRONT LEFT',150),('BACK LEFT',210),('BACK',270),('BACK RIGHT',330),('FRONT RIGHT',30)]):
 c=T if i==0 else B
 a.add_patch(Wedge((5,5),4.05,angle-27,angle+27,facecolor=c,edgecolor=c,alpha=.17,lw=2))
 th=np.deg2rad(angle);x=5+4.54*np.cos(th);y=5+4.54*np.sin(th);txt(a,x,y,t,10,bold=True)
vehicle(a,4.21,3.65,1.58,2.7,S);a.add_patch(Circle((5,5),.27,color=INK))
txt(a,5,2.5,'Shared ego coordinate frame',12,bold=True)
save(f,'05_six_camera_surround','Six-camera surround perception','conceptual','Schematic fields of view, not calibrated camera poses; front-only first.')
source=Path('/home/michael/DriveScene/results/v2/phase2_metric_depth_final_holdout/final_holdout_results.json')
j=json.loads(source.read_text());values=[r['mae_m'] for r in j['frozen_drivescene_model']['depth_bins']]
bins=['1-10 m','10-20 m','20-40 m','40-60 m','60-80 m']
barplot('06_phase2_depth_error_context','Phase 2 depth error limits metric tracking',bins,values,'Original Phase 2 holdout JSON, read directly; not Phase 4 metrics.',colors=[T,T,T,A,A],maxx=20,xlabel='Mean absolute error (m)')
d=OUT/'04_plot_source_data';d.mkdir(exist_ok=True);shutil.copy2(source,d/source.name)
with (d/'depth_error_plot_source.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['range','mae_m','source_key']);w.writerows((b,v,f'frozen_drivescene_model.depth_bins[{i}].mae_m') for i,(b,v) in enumerate(zip(bins,values)))
with (OUT/'manifest.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['stem','title','kind','provenance']);w.writerows(manifest)
(OUT/'README.txt').write_text('Six Phase 4 planning visuals: five conceptual static redraws and one measured Phase 2 context chart. PNG and SVG pairs. Redraws are not pixel-identical chat exports. No Phase 4 tracking experiments or implementation. Source JSON and exact plotted values included.\n')
shutil.copy2(__file__,OUT/Path(__file__).name)
for p in OUT.rglob('*.png'):
 with Image.open(p) as im:im.verify()
shutil.copytree(OUT,WIN,dirs_exist_ok=True)
for p in OUT.rglob('*'):
 if p.is_file():assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((WIN/p.relative_to(OUT)).read_bytes()).digest()
assert len(manifest)==6
print('VERIFIED: 6 PNG/SVG pairs; Windows mirror',WIN,flush=True)
