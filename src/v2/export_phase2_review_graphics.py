from matplotlib.patches import Patch
from pathlib import Path
import sys,csv,json,hashlib,shutil,itertools,collections,math
ROOT=Path(__file__).resolve().parents[2]
SRC=Path('/home/michael/DriveScene/results/v2')
OUT=ROOT/'results/v2/phase2_review_graphics'
WIN=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase2_Review_Graphics')
# Reuse the exact Phase 3 plot style and export helpers.
prefix=(ROOT/'src/v2/export_phase3_review_graphics.py').read_text().split('# 01 project progression')[0]
sys.argv=[__file__,str(OUT)]
prefix=prefix.replace('OUT.mkdir(parents=True,exist_ok=False)','OUT.mkdir(parents=True,exist_ok=True)').replace('(OUT/sub).mkdir()','(OUT/sub).mkdir(exist_ok=True)')
exec(compile(prefix,__file__,'exec'))
from PIL import Image,ImageDraw
T='#0d9488';Y='#eab308';P='#4338ca';CY='#0891b2'
DATA=[];USED=set();FIG={}
def load(rel):
 USED.add(rel);return json.loads((SRC/rel).read_text())
def read(rel):
 USED.add(rel)
 with (SRC/rel).open() as f:return list(csv.DictReader(f))
def datum(n,src,key,label,value,unit='m'):
 DATA.append([n,src,key,label,value,unit])
def slug(t):return ''.join(c.lower() if c.isalnum() else '_' for c in t).strip('_').replace('__','_')
def finish(f,n,title,kind,detail):
 assert n not in FIG,n
 FIG[n]=(title,kind)
 save(f,f'{n:02d}_{slug(title)}',title,kind,detail)
def draw(n,title,fn,labels=None,size=None,detail='Conceptual redraw of approved chat illustration; not a model output.',kind='conceptual'):
 k=len(labels) if labels else 1
 f,aa=diagram(title,k,size or (max(7,4*k),5))
 for i,a in enumerate(aa):
  fn(a,i)
  if labels:txt(a,5,.2,labels[i],11,bold=True)
 finish(f,n,title,kind,detail)
def panel(a,x,y,w,h,title,sub='',c=T):
 rect(a,x,y,w,h,L,edge=c,rounding=.12)
 txt(a,x+w/2,y+h*.65,title,12,c,bold=True)
 if sub:txt(a,x+w/2,y+h*.25,sub,9)
def flow(n,title,items,detail='Conceptual processing flow; actual stages named.',size=(8,6)):
 def fn(a,i):
  a.set_aspect('auto')
  for j,(h,sub) in enumerate(items):
   dy=9.5/len(items);y=9.8-(j+1)*dy
   panel(a,.8,y,8.4,dy*.74,h,sub,T if j==len(items)-1 else B)
   if j<len(items)-1:arrow(a,(5,y),(5,y-dy*.26),T)
 draw(n,title,fn,size=size,detail=detail)
def bar(n,title,labels,vals,src,key,unit='m',colors=None,detail='Measured values from original source; lower error is better.'):
 for l,v in zip(labels,vals):datum(n,src,key,l,v,unit)
 f,a=plt.subplots(figsize=(9,max(3.4,.56*len(labels)+1.5)))
 y=np.arange(len(labels));a.barh(y,vals,color=colors or [T]*len(labels),height=.58);a.set_yticks(y,labels);a.invert_yaxis();a.grid(axis='x',alpha=.2)
 a.set_xlim(0,max(vals)*1.25);a.set_xlabel(unit)
 for yy,v in zip(y,vals):a.text(v+max(vals)*.018,yy,f'{v:.3f}' if unit=='m' else f'{v:.2f}',va='center',fontsize=11)
 a.set_title(title,loc='left',fontweight='bold',pad=15);f.tight_layout();finish(f,n,title,'measured',detail)
def group(n,title,labels,series,src,unit='m',detail='Measured original experimental results.'):
 f,a=plt.subplots(figsize=(9,5));y=np.arange(len(labels));k=len(series);h=.72/k
 for j,(name,vals) in enumerate(series):
  for l,v in zip(labels,vals):datum(n,src,name,l,v,unit)
  yy=y+(j-(k-1)/2)*h;a.barh(yy,vals,h*.88,label=name,color=[B,T,A,R][j])
  for t,v in zip(yy,vals):
   a.text(v+(max(abs(x) for _,vls in series for x in vls))*.015*(1 if v>=0 else -1),t,f'{v:.2f}',ha='left' if v>=0 else 'right',va='center',fontsize=9)
 vals=[x for _,v in series for x in v];lim=max(abs(x) for x in vals);a.set_xlim(min(0,min(vals)-lim*.18),max(0,max(vals)+lim*.23));a.axvline(0,color=S,lw=.7);a.set_yticks(y,labels);a.invert_yaxis();a.set_xlabel(unit);a.grid(axis='x',alpha=.2);a.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.14),ncol=k);a.set_title(title,loc='left',fontweight='bold');f.tight_layout();finish(f,n,title,'measured',detail)
def road2(a,mode='rgb'):
 rect(a,.3,1.1,9.4,7.7,'#b7d9e8' if mode=='rgb' else P,rounding=.15)
 if mode=='rgb':
  a.add_patch(Polygon([(.3,3),(.3,5),(2.1,7.4),(4.1,5.6),(6.8,7.9),(9.7,5.5),(9.7,3)],facecolor='#809b78'))
  a.add_patch(Polygon([(.4,1.1),(4.1,6.2),(5.9,6.2),(9.6,1.1)],facecolor='#475569'))
 else:
  for j,c in enumerate([P,B,CY,T,'#84cc16',Y]):
   y=6.1-j*.83;w=.8+j*.75
   a.add_patch(Polygon([(5-w,y),(5+w,y),(5+w+.72,y-.84),(5-w-.72,y-.84)],facecolor=c))
 line(a,[5,5],[1.2,6.15],'white','--',1.5)
 rect(a,6,3.2,1.5,1.05,'#b4533f' if mode=='rgb' else T,rounding=.15);rect(a,6.15,3.8,1.2,.3,'#bfd9e4' if mode=='rgb' else CY,rounding=.08)
def points(a):
 rect(a,.3,1.1,9.4,7.7,'#17273a',rounding=.15)
 for i in range(150):
  x=.55+(i*37%91)/10;y=1.35+(i*29%63)/10
  a.scatter(x,y,c=Y if y<3 else '#34d399' if y<5 else '#60a5fa',s=8)
draw(1,'From pixels to meters',lambda a,i:road2(a,['rgb','depth'][i]),['RGB camera image','Metric depth estimate'],(10,5))
names=['Road and lane perception','Metric depth and geometry','Occupancy and free space','Custom temporal tracking','Persistent world model','Motion-state estimation','Trajectory prediction','Uncertainty and path conflict','CARLA validation','Personal footage','Ablations and failure propagation','Integration and technical defense']
def roadmap(a,i):
 a.set_aspect('auto')
 for j,name in enumerate(names):
  x=.15+(j%2)*5;y=8.7-j//2*1.46
  rect(a,x,y,4.7,1.18,T if j==1 else L,rounding=.12);txt(a,x+.18,y+.78,f'PHASE {j+1}'+('  FOCUS' if j==1 else ''),10,'white' if j==1 else S,ha='left',bold=True);txt(a,x+.18,y+.32,name,10,'white' if j==1 else INK,ha='left')
draw(2,'DriveScene V2 twelve phase roadmap',roadmap,size=(11,7))
def ambiguity(a,i):
 road2(a)
 rect(a,1.8,2.3,2,1.3,A,rounding=.18);rect(a,1.97,3.1,1.66,.35,'#d9e8ed');rect(a,6.9,5.1,.85,.55,B,rounding=.09)
 if i:txt(a,2.8,2,'12 m?',12,bold=True);txt(a,7.3,4.8,'28 m?',12,bold=True)
draw(3,'Monocular depth ambiguity',ambiguity,['What the camera sees','What we need to infer'],(10,5))
def axes(a,i):
 if i:vehicle(a,4.1,2.4,1.8,3.8,S,.4);o=(5,4.4);vs=[((5,8.7),R,'+X forward'),((1,4.4),G,'+Y left'),((7.5,6.6),B,'+Z up')]
 else:rect(a,3.4,4,2.8,1.5,S,rounding=.2);o=(4.8,4.75);vs=[((9,4.75),R,'+X right'),((4.8,1.2),G,'+Y down'),((1.3,8.2),B,'+Z forward')]
 for q,c,t in vs:arrow(a,o,q,c);txt(a,q[0],q[1]+.4,t,10,c)
draw(4,'Camera and ego coordinate conventions',axes,['Optical camera frame','Ego vehicle frame'],(10,5))
def pinhole(a,i):
 a.set_aspect('auto');o=(1,2);p=(9,7.4);line(a,[1,9.5],[2,2],N,'--');line(a,[1,9],[2,7.4],T,lw=2)
 a.add_patch(Polygon([(3.4,1),(3.4,7),(4.6,8),(4.6,2)],facecolor=B,edgecolor=B,alpha=.15))
 a.scatter([1,4,9],[2,4.025,7.4],c=[B,Y,T],s=65,zorder=5);txt(a,1,1.3,'Camera origin');txt(a,4,8.4,'Virtual image plane');txt(a,8.9,8.2,'P = (X,Y,Z)');txt(a,4.6,3.8,'(u,v)',10);txt(a,5,.6,'Optical-axis depth Z, not ray length',12,bold=True)
draw(5,'Pinhole camera projection',pinhole,size=(9,4.7))
fx=1266.417203046554;cx=816.2670197447984;cy=491.50706579294757
def principal(a,i):
 road2(a);x=.3+9.4*cx/1600;y=8.8-7.7*cy/900
 line(a,[5,5],[1.1,8.8],B,'--');line(a,[.3,9.7],[4.95,4.95],B,'--');line(a,[x,x],[1.1,8.8],R,':');line(a,[.3,9.7],[y,y],R,':');a.scatter([5,x],[4.95,y],c=[B,R],s=45,zorder=5)
 txt(a,5,.65,'Center (800,450)    Principal (816.27,491.51)',10,bold=True)
draw(6,'Calibrated principal point',principal,detail='Actual camera intrinsics on illustrative road; not original photograph.')
for k,v in [('fx',fx),('cx',cx),('cy',cy),('offset_u',cx-800),('offset_v',cy-450)]:datum(6,'docs/V2/phase2_project_log.md','first camera calibration',k,v,'px')
def ray(a,i):
 line(a,[1,9],[1.4,8.4],B,'--');line(a,[1,9],[1.4,1.4],N,'--')
 for j in range(1,4):
  x=1+j*2;y=1.4+j*1.75;a.scatter(x,y,c=T,s=65,zorder=5);txt(a,x,y+.55,str(j*10)+' m',12,bold=True)
 txt(a,5,.5,'One pixel defines a viewing ray; depth selects a point.')
draw(7,'One pixel many possible depths',ray)
def back(a,i):
 a.set_aspect('auto')
 for z in range(0,81,10):line(a,[1,9],[1+z/10,1+z/10],N,':',.7);txt(a,.8,1+z/10,f'{z} m',9,ha='right')
 x=(1200-cx)*20/fx;px=5+x/5;py=3
 arrow(a,(5,1),(px,py),T);a.scatter(px,py,s=90,c=Y);ego(a,5,1)
 txt(a,5,9.5,'u=1200 px; Z=20 m',13,bold=True);txt(a,7,4.2,f'X={x:.2f} m',13,T,bold=True);txt(a,5,.35,'Static default of interactive example')
draw(8,'Backprojection example',back,size=(8,5))
flow(9,'Global to image transform',[('Global frame','World position and orientation'),('Ego vehicle','Inverse world pose'),('Camera frame','Inverse sensor extrinsics'),('Image pixel','Intrinsic projection')])
def numeric(a,i):
 a.set_aspect('auto')
 line(a,[.7,9.3],[4.5,4.5],S)
 for k in range(-15,-8):
  x=.7+(k+15)/6*8.6;line(a,[x,x],[4.3,4.7],S);txt(a,x,3.9,'$10^{%d}$'%k,10)
 x=.7+(math.log10(2.85e-13)+15)/6*8.6;a.scatter([x,9.3],[4.5,4.5],c=[T,A],s=90);txt(a,x,5.3,'Max disagreement',10);txt(a,9.3,5.3,'Tolerance',10)
 txt(a,5,7.7,'404 frames  |  5,364 box centers',16,bold=True);txt(a,5,6.7,'Mean disagreement: 2.7 x 10^-14 m',12);txt(a,5,2.5,'Numerical agreement, not physical localization accuracy',11)
draw(10,'Transform validation against devkit',numeric,size=(9,4),kind='measured',detail='Original report/log values; logarithmic scale.')
for k,v in [('frames',404),('centers',5364),('mean disagreement',2.7e-14),('max disagreement',2.85e-13),('tolerance',1e-9)]:datum(10,'docs/V2/final_report/main.tex','transform validation',k,v,'count' if k in ['frames','centers'] else 'm')
def relmetric(a,i):
 road2(a)
 for j,(x,y,w,h,c) in enumerate([(5.6,6,.7,.5,P),(3,4.3,1.3,.85,T),(5.8,1.7,2.2,1.5,Y)]):
  rect(a,x,y,w,h,c,rounding=.08);txt(a,x-.2,y+h/2,(['0.8','2.1','4.6'] if i==0 else ['60 m','25 m','10 m'])[j],10,'white',ha='right',bold=True)
draw(11,'Relative versus metric depth',relmetric,['Relative score: ordering','Metric depth: meters'],(10,5))
rp='phase2_relative_depth_dev/development_vehicle_depth_samples.csv';rr=read(rp);by=collections.defaultdict(list)
for r in rr:by[r['sample_token']].append(r)
rates=[]
for t in [2,5,10]:
 pairs=[(float(a['true_forward_depth_m'])-float(b['true_forward_depth_m']),float(a['relative_depth_score'])-float(b['relative_depth_score'])) for v in by.values() for a,b in itertools.combinations(v,2)]
 n=sum(abs(z)>=t for z,d in pairs);c=sum(abs(z)>=t and z*d<0 for z,d in pairs);rates.append(c/n*100);datum(12,rp,'eligible pairs',str(t),n,'count');datum(12,rp,'correct pairs',str(t),c,'count')
bar(12,'Relative depth ordering accuracy',['At least 2 m','At least 5 m','At least 10 m'],rates,rp,'within-frame pair ordering','percent',detail='Recomputed from 1,303 original vehicle observations.')
flow(13,'Depth Anything V2 architecture',[('RGB input','Front camera image'),('DINOv2 ViT-S encoder','Multi-layer pretrained features'),('DPT depth head','Fuse spatial features'),('Dense depth map','Metric checkpoint output in meters')])
bar(14,'Early metric depth diagnostics',['Original box center','Focal ratio scaling','Ray to cuboid surface'],[13.164,32.510,14.849],'docs/V2/phase2_project_log.md','initial single-frame diagnostics',colors=[S,R,A],detail='Recorded log values; seven vehicles in baseline. Surface target differs.')
draw(15,'Camera and lidar measurements',lambda a,i:road2(a) if i==0 else points(a),['RGB camera image','LiDAR point cloud (schematic)'],(10,5))
flow(16,'Time aware lidar projection',[('LiDAR sensor','Raw 3D returns'),('Ego at LiDAR time','LiDAR extrinsics'),('Global','Ego pose at LiDAR time'),('Ego at camera time','Inverse camera-time ego pose'),('Camera optical frame','Inverse camera extrinsics'),('Image pixel and metric Z','Intrinsics; retain valid projections')],size=(9,8))
lp='phase2_metric_depth_lidar/single_frame_lidar_metric_depth.csv';lr=read(lp);sample=lr[::150]
for j,r in enumerate(sample):
 for k in ['u','v','true_lidar_z_m','predicted_z_m','absolute_error_m']:datum(17,lp,k,str(j*150),float(r[k]),'px' if k in ['u','v'] else 'm')
f,aa=plt.subplots(1,3,figsize=(13,4.4))
for a,k,t in zip(aa,['true_lidar_z_m','predicted_z_m','absolute_error_m'],['LiDAR truth','Prediction','Absolute error']):
 m=a.scatter([float(r['u']) for r in sample],[float(r['v']) for r in sample],c=[float(r[k]) for r in sample],cmap='viridis' if k!='absolute_error_m' else 'magma',s=30,vmin=0,vmax=80 if k!='absolute_error_m' else 30);a.set(xlim=(0,1600),ylim=(900,0),title=t,xlabel='u (px)');a.set_facecolor('#17273a');f.colorbar(m,ax=a,shrink=.72,label='m')
f.suptitle('Real projected depth measurements',fontweight='bold');f.tight_layout();finish(f,17,'Real projected depth measurements','measured','21 actual samples, every 150th row; all three static states saved in one figure.')
f,a=plt.subplots(figsize=(7,5));x=np.array([float(r['true_lidar_z_m']) for r in sample]);y=np.array([float(r['predicted_z_m']) for r in sample]);a.scatter(x,y,c=np.where(abs(x-y)>10,R,T),s=48);a.plot([0,80],[0,80],'--',c=S);a.set(xlim=(0,80),ylim=(0,80),xlabel='True LiDAR depth (m)',ylabel='Predicted depth (m)');a.set_aspect('equal');a.grid(alpha=.2);a.set_title('Predicted depth versus LiDAR truth',fontweight='bold');f.tight_layout();finish(f,18,'Predicted depth versus lidar truth','measured','21 original sampled rows, same as figure 17; no synthetic points.')
for j,r in enumerate(sample):
 for k in ['true_lidar_z_m','predicted_z_m']:datum(18,lp,k,str(j*150),float(r[k]))
def err(a,i):
 a.set_aspect('auto')
 for j,(z,p) in enumerate([(10,13),(20,18),(30,37)]):
  y=7.8-j*2.4;line(a,[1.5,9.5],[y,y],N,':');x1=1.5+z*.2;x2=1.5+p*.2;line(a,[x1,x2],[y,y],R,lw=3);a.scatter([x1,x2],[y,y],c=[B,Y],s=65,zorder=5);txt(a,(x1+x2)/2,y+.55,f'{abs(z-p)} m error',11);txt(a,.6,y,f'Point {j+1}',10)
 txt(a,5,.5,'Blue: true depth   Yellow: predicted depth',11)
draw(19,'Absolute depth errors',err)
dp='phase2_metric_depth_dev_lidar/development_summary.json';dev=load(dp);bins=['1-10','10-20','20-40','40-60','60-80']
bar(20,'Zero shot depth error by range',bins,[x['mae_m'] for x in dev['depth_bins']],dp,'depth_bins.mae_m')
calp='phase2_metric_depth_calibration/metric_calibration_results.json';cal=load(calp)
splitp='phase2_splits/nuscenes_metric_calibration_split.json';split=load(splitp)
def splitdiagram(a,i):
 a.set_aspect('auto')
 y=5;start=.25
 for j,(k,n,c) in enumerate([('calibration_scenes',242,B),('internal_validation_scenes',81,T),('final_evaluation_holdout',81,S)]):
  num=len(split[k]);w=num*.95;rect(a,start,y,w,2,c);txt(a,start+w/2,y+1.25,f'{num} scenes',12,'white',bold=True);txt(a,start+w/2,y+.55,f'{n} frames',10,'white');start+=w+.04;datum(21,splitp,k,'scenes',num,'count');datum(21,calp+'; final holdout JSON',k,'frames',n,'count')
 for j,(c,t) in enumerate([(B,'Training / calibration'),(T,'Internal validation'),(S,'Final holdout')]):rect(a,.5,3.6-j*.8,.3,.3,c);txt(a,.95,3.75-j*.8,t,11,ha='left')
draw(21,'Scene level dataset split',splitdiagram,size=(9,4),kind='measured',detail='Actual scene manifest; frame counts from recorded calibration and holdout files.')
p=cal['fitted_parameters'];x=np.linspace(0,80,321)
f,a=plt.subplots(figsize=(7,5));a.plot(x,x,'--',c=S,label='Identity');a.plot(x,x*p['scale_only_a'],c=B,label='Scale');a.plot(x,x*p['affine_a']+p['affine_b_m'],c=T,label='Affine');a.set(xlabel='Raw predicted depth (m)',ylabel='Corrected depth (m)',xlim=(0,80),ylim=(0,86));a.grid(alpha=.2);a.legend(frameon=False);a.set_title('Fitted depth calibration functions',fontweight='bold');f.tight_layout();finish(f,22,'Fitted depth calibration functions','measured','Actual fitted coefficients; plotted functions, not measured scatter.')
for k,v in p.items():datum(22,calp,'fitted_parameters',k,v,'m' if k.endswith('_m') else 'ratio')
bar(23,'Global calibration results',['Raw model','Scale only','Scale + offset'],[cal['internal_validation'][k]['mae_m'] for k in ['raw','scale_only','scale_plus_offset']],calp,'internal_validation.mae_m',colors=[S,B,R])
resp='phase2_metric_depth_residual_diagnostic/signed_residual_diagnostic.json';res=load(resp)
group(24,'Signed depth bias by range',bins,[(n,[x['mean_signed_error_m'] for x in res[k]['depth_bins']]) for n,k in [('Calibration','calibration'),('Internal validation','internal_validation')]],resp,detail='Positive means overestimated depth; negative means underestimated.')
kp='phase2_metric_depth_monotonic/monotonic_calibration_knots.csv';kn=read(kp);kx=np.array([float(r['predicted_depth_knot_m']) for r in kn]);ky=np.array([float(r['monotonic_true_depth_m']) for r in kn])
f,a=plt.subplots(figsize=(7,5));a.plot([0,80],[0,80],'--',c=S,label='Identity');a.plot(kx,ky,'o-',c=T,ms=3,label='Original fitted knots');a.plot([kx[-1],80],[ky[-1],ky[-1]],'--',c=R,lw=2.5,label='Clamped tail');a.plot([kx[-1],80],[ky[-1],ky[-1]+80-kx[-1]],c=B,lw=2.5,label='Slope-one tail');a.set(xlabel='Raw predicted depth (m)',ylabel='Corrected depth (m)',xlim=(0,80),ylim=(0,80));a.grid(alpha=.2);a.legend(frameon=False);a.set_title('Monotonic mapping and extrapolation',fontweight='bold');f.tight_layout();finish(f,25,'Monotonic mapping and extrapolation','measured','Improved faithful redraw: actual 32 original knots replace illustrative interior curve.')
for j,(x,y) in enumerate(zip(kx,ky)):datum(25,kp,'predicted_depth_knot_m',str(j),x);datum(25,kp,'monotonic_true_depth_m',str(j),y)
mp='phase2_metric_depth_monotonic/monotonic_calibration_results.json';mon=load(mp)
tp='phase2_metric_depth_monotonic/monotonic_tail_safe_results.json';tail=load(tp)
group(26,'Monotonic calibration tradeoff',['Raw','Clamped monotonic','Tail-safe monotonic'],[('Overall MAE',[tail[k]['mae_m'] for k in ['raw','clamped_monotonic','tail_safe_monotonic']]),('60-80 m MAE',[mon['raw_depth_bins'][-1]['mae_m'],mon['corrected_depth_bins'][-1]['mae_m'],tail['tail_safe_bin_mae_m'][-1]])],tp+'; '+mp)
draw(27,'Dense prediction sparse supervision',lambda a,i:road2(a,'depth') if i==0 else points(a),['Dense depth prediction','Sparse projected LiDAR labels'],(10,5),detail='Illustrative point density; loss only at supported reference pixels.')
sp='phase2_sparse_supervision_audit/training_frame_supervision.csv';sr=read(sp);counts=[sum(int(r[k]) for r in sr) for k in ['1_10m','10_20m','20_40m','40_60m','60_80m']];total=sum(counts)
assert total==761165
for l,c in zip(bins,counts):datum(28,sp,'sum per-bin label count',l,c,'count')
bar(28,'Training supervision by true depth',bins,[c/total*100 for c in counts],sp,'bin count / total','percent',detail='Computed from all 242 original per-frame records.')
def train(a,i):
 a.set_aspect('auto')
 panel(a,3.4,8,6.2,1.4,'DINOv2 encoder','22,056,576 frozen parameters',S);arrow(a,(6.5,8),(6.5,6.9));panel(a,3.4,5.3,6.2,1.5,'DPT metric head','2,728,513 trainable parameters',T)
 panel(a,.1,5.3,2.8,1.5,'LiDAR','Labels only',B);arrow(a,(2.9,6),(3.4,6),T);arrow(a,(6.5,5.3),(6.5,4.1));panel(a,3.4,2.6,6.2,1.5,'Depth estimate','RGB-only inference')
 fz=22056576/(22056576+2728513);rect(a,.3,1,9.4*fz,.6,S);rect(a,.3+9.4*fz,1,9.4*(1-fz),.6,T);txt(a,.3,.45,f'{fz*100:.2f}% frozen',11,ha='left');txt(a,9.7,.45,f'{(1-fz)*100:.2f}% trainable',11,ha='right')
draw(29,'Head only depth adaptation',train,size=(9,5))
for k,v in [('frozen',22056576),('trainable',2728513)]:datum(29,'docs/V2/final_report/main.tex','training configuration',k,v,'parameters')
def logerr(a,i):
 a.set_aspect('auto')
 for j,(z,p) in enumerate([(5,10),(50,55)]):
  y=8.5-j*4.2;txt(a,.3,y,f'{"Near" if j==0 else "Far"} object',12,ha='left',bold=True)
  for k,(name,val,col) in enumerate([('True',z,B),('Predicted',p,Y)]):
   yy=y-1-k*.85;txt(a,.3,yy+.25,name,10,ha='left');rect(a,2,yy,val/55*7,.5,col);txt(a,2+val/55*7+.15,yy+.25,f'{val} m',10,ha='left')
  txt(a,2,y-3,f'Absolute error: 5 m   Relative error: {(p-z)/z*100:.0f}%',11,ha='left')
draw(30,'Why logarithmic depth errors are useful',logerr,size=(10,5))
f,a=plt.subplots(figsize=(10,3.6));colors=[T,B,S,A,'#9333ea']
for j,vals in enumerate([[c/total*100 for c in counts],[20]*5]):
 start=0
 for k,v in enumerate(vals):
  a.barh(j,v,left=start,color=colors[k],height=.48)
  if v>=9:a.text(start+v/2,j,f'{v:.1f}%',color='white',ha='center',va='center',fontweight='bold')
  datum(31,sp if j==0 else 'docs/V2/final_report/main.tex','label fraction' if j==0 else 'illustrative equal weights',bins[k],v,'percent');start+=v
a.set(yticks=[0,1],yticklabels=['Global label proportions','Equal-depth-bin objective'],xlim=(0,100),xlabel='Share (%)');a.invert_yaxis();a.legend([Patch(facecolor=c) for c in colors],[b+' m' for b in bins],ncol=5,loc='upper center',bbox_to_anchor=(.5,-.24),frameon=False);a.set_title('Point weighting versus equal-bin weighting',fontweight='bold');f.tight_layout();finish(f,31,'Point weighting versus equal bin weighting','measured','Top actual label proportions; bottom conceptual equal-bin case when all five eligible per-frame bins participate.')
h1p='phase2_metric_depth_head_finetune/training_history.json';h2p='phase2_metric_depth_head_finetune_run2/training_history.json';h1=load(h1p);h2=load(h2p)
for n,h,src in [(32,h1,h1p),(33,h2,h2p)]:
 f,a=plt.subplots(figsize=(8,4.6));v=[h['baseline']]+[x['validation'] for x in h['epochs']]
 for k,vs,c in [('Overall MAE',[x['overall']['mae_m'] for x in v],T),('60-80 m MAE',[x['depth_bins'][-1]['mae_m'] for x in v],R)]:
  a.plot(range(4),vs,'o-',c=c,label=k,lw=2)
  for j,z in enumerate(vs):datum(n,src,k,str(j),z)
 a.set(xticks=range(4),xticklabels=['Raw','1','2','3'],xlabel='Epoch',ylabel='MAE (m)',ylim=(0,24));a.grid(alpha=.2);a.legend(frameon=False);title=f'Run {n-31} validation history';a.set_title(title,fontweight='bold');f.tight_layout();finish(f,n,title,'measured','Original full-precision training history.')
ep='phase2_metric_depth_head_finetune_run2/epoch1_range_balanced_results.json';repro=load(ep)
rawbins=[x['mae_m'] for x in h2['baseline']['depth_bins']]
group(34,'Reproduced one epoch candidate',bins,[('Raw VKITTI',rawbins),('Adapted',[x['mae_m'] for x in repro['depth_bins']])],h2p+'; '+ep)
cands=[('Raw',rawbins[-1],h2['baseline']['overall']['mae_m'],S),('Calibration',tail['tail_safe_bin_mae_m'][-1],tail['tail_safe_monotonic']['mae_m'],A),('Run 1 E2',h1['epochs'][1]['validation']['depth_bins'][-1]['mae_m'],h1['epochs'][1]['validation']['overall']['mae_m'],R),('Run 2 E1',repro['depth_bins'][-1]['mae_m'],repro['overall']['mae_m'],T)]
f,a=plt.subplots(figsize=(8,5))
for j,(t,x,y,c) in enumerate(cands):
 a.scatter(x,y,c=c,s=95);a.annotate(t,(x,y),xytext=(-7,10 if j<2 else -17),textcoords='offset points',ha='right',fontsize=10);datum(35,[h2p,tp,h1p,ep][j],'60-80 m MAE',t,x);datum(35,[h2p,tp,h1p,ep][j],'overall MAE',t,y)
a.set(xlim=(0,22),ylim=(0,8),xlabel='60-80 m MAE (m)',ylabel='Overall MAE (m)');a.grid(alpha=.2);a.annotate('Prefer lower-left',(2,1),xytext=(7,2.4),arrowprops={'arrowstyle':'->','color':T},color=T);a.set_title('Model selection tradeoff',fontweight='bold');f.tight_layout();finish(f,35,'Model selection tradeoff','measured','Original validation candidates, not final holdout.')
hp='phase2_metric_depth_final_holdout/final_holdout_results.json';hold=load(hp);raw=hold['raw_vkitti'];adapt=hold['frozen_drivescene_model'];r=raw['overall'];d=adapt['overall'];gain=(r['mae_m']-d['mae_m'])/r['mae_m']*100
def result(a,i):
 a.set_aspect('auto');panel(a,.2,5.1,4.4,2.6,'Raw VKITTI',f"{r['mae_m']:.3f} m",S);panel(a,5.4,5.1,4.4,2.6,'DriveScene',f"{d['mae_m']:.3f} m",T);arrow(a,(4.6,6.4),(5.4,6.4));txt(a,5,3.2,f'{gain:.2f}% reduction in MAE',20,T,bold=True);txt(a,5,1.6,'81 frames  |  212,778 physical comparisons',11)
draw(36,'Final holdout mean absolute error',result,size=(9,4),kind='measured',detail='Original final holdout summary; relative reduction computed directly.')
for label,v in [('raw MAE',r['mae_m']),('adapted MAE',d['mae_m']),('relative reduction percent',gain)]:datum(36,hp,'overall MAE / derived reduction',label,v,'percent' if 'percent' in label else 'm')
group(37,'Final holdout relative accuracy',['Mean relative error (lower)','Delta-1 (higher)'],[(n,[100*v['mean_relative_error'],100*v['delta1']]) for n,v in [('Raw VKITTI',r),('DriveScene',d)]],hp,'percent')
hr=[x['mae_m'] for x in raw['depth_bins']];ha=[x['mae_m'] for x in adapt['depth_bins']]
group(38,'Final holdout depth error by range',bins,[('Raw VKITTI',hr),('DriveScene',ha)],hp)
chg=[(b-a)/a*100 for a,b in zip(hr,ha)]
f,a=plt.subplots(figsize=(8,4.5));yy=np.arange(5);a.barh(yy,chg,color=[G if v<0 else R for v in chg]);a.axvline(0,c=S,lw=1);a.set(yticks=yy,yticklabels=bins,xlabel='Relative change in MAE (%)',xlim=(-95,25));a.invert_yaxis();a.grid(axis='x',alpha=.2)
for y,v,t in zip(yy,chg,bins):a.text(v+(-1.5 if v<0 else 1.5),y,f'{v:+.2f}%',ha='right' if v<0 else 'left',va='center');datum(39,hp,'100*(adapted-raw)/raw',t,v,'percent')
a.set_title('Relative change in MAE by range',fontweight='bold');f.tight_layout();finish(f,39,'Relative change in MAE by range','measured','Source-derived relative changes; negative means improved.')
def patch(a,i):
 road2(a);rect(a,5.85,3.05,1.8,1.35,'none',edge=B,lw=2);rect(a,6.5,3.53,.48,.48,Y,.65,edge=Y);a.scatter(6.74,3.77,c=R,s=20);arrow(a,(7,4),(8.4,6),T);panel(a,7.1,6,2.5,1.1,'Median Z','Central patch');txt(a,5,.55,'Anchor (u,v) + median depth -> camera XYZ',11,bold=True)
draw(40,'Object depth measurement',patch)
xp='phase2_object_metric_xyz/object_metric_xyz_samples.csv';xr=read(xp);first=xr[0]
f,a=plt.subplots(figsize=(7,5));tx,tz,px,pz=[float(first[k]) for k in ['true_x_m','true_z_m','pred_x_m','pred_z_m']]
a.plot([0,px],[0,pz],'--',c=S);a.plot([tx,px],[tz,pz],c=R,lw=2);a.scatter([tx,px],[tz,pz],c=[B,Y],s=90,zorder=5);a.annotate('True center',(tx,tz),xytext=(-12,-15),textcoords='offset points',ha='right');a.annotate('Prediction',(px,pz),xytext=(8,8),textcoords='offset points');a.scatter(0,0,marker='^',c=S,s=90);a.set(xlim=(-15,15),ylim=(0,40),xlabel='Camera X (m)',ylabel='Camera Z (m)');a.grid(alpha=.2);a.set_title('Actual object XYZ measurement',fontweight='bold');f.tight_layout();finish(f,41,'Actual object XYZ measurement','measured','First row of object XYZ CSV, top-down camera frame.')
for k in ['true_x_m','true_y_m','true_z_m','pred_x_m','pred_y_m','pred_z_m']:datum(41,xp,k,'first row',float(first[k]))
maes=[np.mean([float(r[k]) for r in xr]) for k in ['abs_error_x_m','abs_error_y_m','abs_error_z_m']]
bar(42,'Object level XYZ error',['X lateral','Y vertical','Z forward'],maes,xp,'mean absolute coordinate errors',detail='Computed from 336 original observations.')
def oracle(a,i):
 o=(2,1.4);p=(5.9,6.3);q=(7.2,6.3) if i==0 else (7.07,7.77)
 line(a,[o[0],8.5],[o[1],9.5666667],B,'--');line(a,[o[0],9.2],[o[1],1.4+(9.2-2)*4.9/5.2],A,'--')
 if i==0:line(a,[1,9],[6.3,6.3],N,':')
 line(a,[p[0],q[0]],[p[1],q[1]],R,lw=3);a.scatter([o[0],p[0],q[0]],[o[1],p[1],q[1]],c=[S,B,Y],s=65,zorder=5);txt(a,5,.8,'Blue: true center; yellow: diagnostic estimate',9)
draw(43,'Angular versus depth oracle experiments',oracle,['True depth, estimated ray','True center ray, estimated depth'],(11,5))
op='phase2_object_metric_xyz/object_xyz_error_decomposition_summary.json';oracledata=load(op)
bar(44,'Object XYZ error decomposition',['Perfect depth','Perfect center ray','Original method'],[oracledata[k]['mean_xyz_error_m'] for k in ['angular_only_with_true_z','depth_only_with_true_center_ray','current_combined_method']],op,'mean_xyz_error_m',colors=[T,A,S])
def sampler(a,i):
 rect(a,.8,1.4,8.4,7,S,rounding=.15);rect(a,2.2,2.2,5.6,5.3,'#b4533f',rounding=.4);rect(a,2.7,5.2,4.6,1.5,'#b5d7e7',rounding=.2);rect(a,1.9,1.9,6.2,5.9,'none',edge=B,lw=2)
 if i==0:a.scatter(5,4.85,c=Y,s=75)
 else:
  x,y,w,h=[(4.3,4.15,1.4,1.4),(3.1,3.15,3.8,3.4),(4.3,2.5,1.4,1.4)][i-1];rect(a,x,y,w,h,Y,.55,edge=Y,lw=2)
draw(45,'Object depth sampling regions',sampler,['Center pixel','Central patch','Inner-box median','Lower-center patch'],(15,4.7))
sap='phase2_object_metric_xyz/object_depth_sampling_comparison.json';sa=load(sap)['results'];ks=['center_pixel','central_median','central_p25','central_p75','inner_box_median','lower_center_median']
bar(46,'Depth sampling ablation',['Center pixel','Central median (baseline)','25th percentile','75th percentile','Inner-box median','Lower-center median'],[sa[k]['mae_m'] for k in ks],sap,'results.mae_m',colors=[S]*5+[T])
def surf(a,i):
 a.set_aspect('auto');rect(a,4.3,3,4.8,3.8,B,.12,edge=B,ls='--',lw=2);rect(a,4.45,3.2,4.5,3.4,S,.6,rounding=.4);rect(a,5.5,3.65,1.3,2.5,'#b5d7e7',rounding=.2)
 line(a,[1,4.3],[4.9,3],T);line(a,[1,4.3],[4.9,6.8],T);line(a,[4.3,4.3],[3,6.8],T,lw=4);a.scatter([1,6.7],[4.9,4.9],c=[B,Y],s=85,zorder=5);txt(a,1,4.1,'Camera');txt(a,4.3,7.6,'Visible surface',12,T,bold=True);txt(a,6.7,2.2,'Physical cuboid center',12,bold=True);txt(a,5,.8,'Surface measurement is not the latent actor center',12,bold=True)
draw(47,'Visible surface versus physical center',surf,size=(9,4.7))
sup='phase2_object_metric_xyz/object_surface_anchor_samples.csv';su=read(sup)
bar(48,'Surface versus centroid comparison',['Cuboid center','Median lidar surface','Nearest projected surface'],[np.mean([abs(float(r[k])) for r in su]) for k in ['pred_minus_center_m','pred_minus_median_surface_m','pred_minus_local_surface_m']],sup,'mean absolute error',detail='Recomputed from 275 original object-associated observations.')
vp='phase2_visual_validation/visual_validation_selection.json';vis=load(vp)['examples']
bar(49,'Six measured visual validation cases',[f"{x['example']:02d} | {x['median_true_z_m']:.1f} m median depth" for x in vis],[x['mean_abs_z_error_m'] for x in vis],vp,'examples.mean_abs_z_error_m',colors=[T]*5+[R],detail='Frame mean object Z error; internal validation, not holdout.')
def overlay(a,i):
 if i==0:
  road2(a);a.scatter([6.7,6.9],[3.75,3.8],c=[B,Y],s=70,zorder=5)
 else:
  for z in range(1,9):line(a,[1,9],[z,z],N,':',.6)
  ego(a,5,1);line(a,[5,8],[1,8],S,'--');a.scatter([6.5,8],[4.5,8],c=[B,Y],s=85,zorder=5);line(a,[6.5,8],[4.5,8],R,lw=2.5)
draw(50,'Camera overlay can conceal metric error',overlay,['Similar image projections','Large top-down displacement'],(10,5))
def integration(a,i):
 if i==0:road2(a);a.add_patch(Polygon([(1,1.2),(4.2,6.1),(5.8,6.1),(9,1.2)],facecolor=G,alpha=.4))
 elif i==1:road2(a,'depth')
 else:grid(a,1.25,1.2,10,10,.75,free={(c,r) for c in range(3,7) for r in range(6)},occ={(6,6),(7,6)});ego(a,5,.9)
draw(51,'Semantics geometry and spatial evidence',integration,['Phase 1: semantic classes','Phase 2: metric geometry','Phase 3: spatial evidence'],(12,5),detail='Conceptual handoff to future persistent actor state and uncertainty.')
bar(52,'Depth error in half meter grid cell widths',bins,[v/.5 for v in ha],hp,'adapted bin MAE / 0.5 m','cell widths',colors=[A]*5,detail='Scale comparison only; not measured BEV displacement.')
assert sorted(FIG)==list(range(1,53))
# Equation cards: preserve all mathematical displays in the review, plus computed numerical examples.
EQ=OUT/'05_equations';EQ.mkdir(exist_ok=True)
equations=[
 ('camera_intrinsics',r'$K=[(f_x,0,c_x);(0,f_y,c_y);(0,0,1)]$',r'$f_x=f_y=1266.4172,\quad c_x=816.2670,\quad c_y=491.5071$'),
 ('pinhole_projection',r'$u=f_x X/Z+c_x,\qquad v=f_y Y/Z+c_y$',''),
 ('backprojection',r'$X=(u-c_x)Z/f_x,\qquad Y=(v-c_y)Z/f_y$',r'$\mathbf{p}_c=ZK^{-1}[u,v,1]^T$'),
 ('backprojection_example',r'$X=(1200-816.267)\times20/1266.417$',r'$X\approx6.06\ \mathrm{m}$'),
 ('rigid_transform',r'$\mathbf{p}_g=R_{ge}\mathbf{p}_e+\mathbf{t}_{ge}$',r'$\mathbf{p}_e=R_{ge}^T(\mathbf{p}_g-\mathbf{t}_{ge})$'),
 ('transform_validation',r'$\mathrm{mean}=2.7\times10^{-14}\ \mathrm{m}$',r'$\mathrm{max}=2.85\times10^{-13}\ \mathrm{m}$'),
 ('raw_lidar_error',r'$|20.6322650909-20.2214588501|$',r'$\approx0.4108062409\ \mathrm{m}$'),
 ('mae',r'$\mathrm{MAE}=\frac{1}{N}\sum_{i=1}^{N}|\hat{z}_i-z_i|$',''),
 ('rmse',r'$\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_{i=1}^{N}(\hat{z}_i-z_i)^2}$',''),
 ('absrel',r'$\mathrm{AbsRel}=\frac{1}{N}\sum_{i=1}^{N}\frac{|\hat{z}_i-z_i|}{z_i}$',''),
 ('delta1',r'$\max(\hat{z}_i/z_i,\ z_i/\hat{z}_i)<1.25$','Fraction of predictions satisfying this inequality'),
 ('scale_calibration',r'$z_{\mathrm{cal}}=a\hat{z}$',r'$a=1.032303$'),
 ('affine_calibration',r'$z_{\mathrm{cal}}=a\hat{z}+b$',r'$a=0.863676,\quad b=3.968377\ \mathrm{m}$'),
 ('signed_residual',r'$e=\hat{z}-z$','Positive: overestimate. Negative: underestimate.'),
 ('silog_loss',r'$d_i=\log(z_i)-\log(\hat{z}_i)$',r'$L_{\mathrm{SiLog}}=\sqrt{\mathbb{E}[d^2]-\lambda\mathbb{E}[d]^2},\quad\lambda=0.5$'),
 ('run1_objective',r'$L_{\mathrm{Run1}}=0.5L_{\mathrm{global}}+0.5L_{\mathrm{equal-bin}}$',''),
 ('run2_objective',r'$L_{\mathrm{Run2}}=L_{\mathrm{equal-bin}}$',''),
 ('holdout_improvement',r'$\frac{4.714140337-2.856089273}{4.714140337}\times100$',r'$\approx39.41\%$'),
 ('bounding_rectangle_anchor',r'$u=(x_1+x_2)/2,\qquad v=(y_1+y_2)/2$','')]
for j,(name,eq,sub) in enumerate(equations,1):
 f=plt.figure(figsize=(9,2.7 if j==1 else 2.1))
 title={'mae':'MAE','rmse':'RMSE','absrel':'AbsRel','delta1':'Delta-1','silog_loss':'SiLog loss','raw_lidar_error':'Raw LiDAR error'}.get(name,name.replace('_',' ').title())
 f.text(.5,.88,title,ha='center',fontsize=15,fontweight='bold')
 if j==1:
  ax=f.add_axes([.12,.25,.76,.49]);ax.set_xlim(0,10);ax.set_ylim(0,4);ax.axis('off')
  for start,lab,rows in [(1.15,'K =',[[r'$f_x$','0',r'$c_x$'],['0',r'$f_y$',r'$c_y$'],['0','0','1']]),(5.75,'K =',[['1266.4172','0','816.2670'],['0','1266.4172','491.5071'],['0','0','1']])]:
   ax.text(start-.3,2,lab,ha='right',va='center',fontsize=13)
   w=3.8 if start>5 else 2.8
   for row_idx,row in enumerate(rows):
    for cc,v in enumerate(row):ax.text(start+w*(cc+.5)/3,3.15-row_idx*1.15,v,ha='center',va='center',fontsize=11 if start>5 else 15)
   ax.plot([start+.12,start,start,start+.12],[3.7,3.7,.25,.25],c=INK,lw=1.5);ax.plot([start+w-.12,start+w,start+w,start+w-.12],[3.7,3.7,.25,.25],c=INK,lw=1.5)
  f.text(.5,.10,'Symbolic intrinsics and recorded first CAM_FRONT calibration (pixels)',ha='center',fontsize=11)
 else:
  f.text(.5,.54,eq,ha='center',fontsize=19);f.text(.5,.15,sub,ha='center',fontsize=14)
 p=EQ/f'{j:02d}_{name}'
 for ext in ['png','svg']:f.savefig(p.with_suffix('.'+ext),dpi=200,bbox_inches='tight',pad_inches=.2)
 plt.close(f);manifest.append(('05_equations/'+p.name,name,'equation','Mathematical expression from Phase 2 chat review; rendered static.'))
# Preserve all original measured images from Phase 2, keeping source folder names to avoid collisions.
for d in sorted(SRC.glob('phase2*')):
 for p in sorted(d.rglob('*')):
  if p.is_file() and p.suffix.lower() in ['.png','.jpg','.jpeg','.mp4']:
   rel=Path('03_original_measured_examples')/p.relative_to(SRC);dest=OUT/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest();manifest.append((str(rel),p.stem,'original measured',str(p)))
D=OUT/'04_plot_source_data';D.mkdir(exist_ok=True)
# Copy every surviving Phase 2 numerical artifact, not just chart inputs.
for d in sorted(SRC.glob('phase2*')):
 for p in sorted(d.rglob('*')):
  if p.is_file() and p.suffix.lower() in ['.csv','.json','.npy','.npz','.log','.txt']:
   dest=D/'original_results'/p.relative_to(SRC);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256(dest.read_bytes()).digest()
with (D/'review_plot_data.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['figure','source','field_or_formula','label','value','unit']);w.writerows(DATA)
with (D/'derived_calculations.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['calculation','source','formula','value'])
 w.writerow(['holdout relative MAE reduction',hp,'100*(raw-adapted)/raw',gain])
 for b,x,y in zip(bins,hr,ha):w.writerow(['range '+b+' relative MAE change',hp,'100*(adapted-raw)/raw',(y-x)/x*100]);w.writerow(['range '+b+' error in grid cell widths',hp,'adapted MAE/0.5',y/.5])
# Recompute several headline results independently from original records.
fp='phase2_metric_depth_dev_lidar/development_frame_summary.csv';fr=read(fp)
num=sum(int(x['comparisons']) for x in fr)
devmae=sum(int(x['comparisons'])*float(x['mae_m']) for x in fr)/num
assert num==dev['overall']['count'] and abs(devmae-dev['overall']['mae_m'])<1e-10
assert len(lr)==3051 and len(rr)==1303 and len(xr)==336 and len(su)==275 and len(sr)==242
assert np.allclose(rates,[2312/2502*100,2105/2242*100,1738/1817*100])
assert abs(gain+hold['comparison']['overall_mae_percent_change'])<1e-10
audit={'figures':len(FIG),'plot_source_rows':len(DATA),'directly_recomputed':{'relative_ordering_percent':rates,'single_frame_mae_m':float(np.mean([float(x['absolute_error_m']) for x in lr])),'development_comparisons':num,'development_mae_m':devmae,'object_xyz_mae_m':list(maes),'surface_local_mae_m':float(np.mean([abs(float(x['pred_minus_local_surface_m'])) for x in su])),'training_range_counts':counts,'holdout_relative_mae_reduction_percent':gain},'limitations':['Historical full holdout pixel-level residuals not established as saved; no replay performed.','Figures 6,10,14,29 use recorded log/report calibration/count values; other measured plots load machine-readable source files or calculate from those.','Chat figures redrawn rather than exact UI exports; figure 8 static default, figure 17 all three static states, figure 25 actual original knots.']}
(D/'verification.json').write_text(json.dumps(audit,indent=2)+'\n')
with (OUT/'manifest.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['path_or_stem','title','type','provenance']);w.writerows(manifest)
for folder in ['01_conceptual_diagrams','02_measured_plots','03_original_measured_examples','05_equations']:
 ps=sorted(p for p in (OUT/folder).rglob('*') if p.suffix in ['.png','.jpg','.jpeg'])
 tw,th=390,280
 for start in range(0,len(ps),24):
  batch=ps[start:start+24];sheet=Image.new('RGB',(tw*3,th*((len(batch)+2)//3)),'#e8edf3');d=ImageDraw.Draw(sheet)
  for j,p in enumerate(batch):
   im=Image.open(p).convert('RGB');im.thumbnail((tw-14,th-30));x=j%3*tw;y=j//3*th;sheet.paste(im,(x+(tw-im.width)//2,y+4));d.text((x+7,y+th-20),p.stem[:54],fill=INK)
  sheet.save(OUT/f'preview_{folder}_{start//24+1}.jpg',quality=91)
for p in OUT.rglob('*.png'):
 with Image.open(p) as im:im.verify()
(OUT/'README.txt').write_text('All 52 numbered Phase 2 chat review figures as PNG and SVG, 19 separate equation cards, and original measured imagery copied byte-for-byte. Conceptual graphics are faithful static redraws, not pixel-identical chat exports. All three modes of figure 17 included. Figure 25 uses real calibration knots instead of a schematic. Plot source data and surviving raw numerical files copied, with verification report and derived formulas. No new training, inference or PDF. Full historical per-pixel holdout data remain an open gap.\n')
shutil.copy2(__file__,OUT/Path(__file__).name)
shutil.copytree(OUT,WIN,dirs_exist_ok=True)
for p in OUT.rglob('*'):
 if p.is_file():assert hashlib.sha256(p.read_bytes()).digest()==hashlib.sha256((WIN/p.relative_to(OUT)).read_bytes()).digest()
print('VERIFIED',json.dumps({'numbered':len(FIG),'conceptual':sum(v[1]=='conceptual' for v in FIG.values()),'measured':sum(v[1]=='measured' for v in FIG.values()),'equations':len(equations),'original_media':sum(x[2]=='original measured' for x in manifest),'data_rows':len(DATA),'files':sum(p.is_file() for p in OUT.rglob('*')),'bytes':sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file())}),flush=True)
