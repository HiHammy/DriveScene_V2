"""Frozen Phase 8H visuals and actual camera clips, no new inference."""
from pathlib import Path
import json,hashlib,shutil
import cv2,numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Ellipse,FancyBboxPatch
R=Path.home()/'DriveScene-phase8';V=R/'results/v2';G=V/'phase8_G';D=V/'phase8G_transfer_data_test';M=V/'phase8G_transfer_motion_test';DS=R.parent/'datasets/nuscenes_trainval'
O=V/'phase8_H_review';O.mkdir(exist_ok=False);F=O/'figures';F.mkdir();P=O/'real_scene_videos';P.mkdir();E=O/'equations';E.mkdir()
def js(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,r):pd.DataFrame(r).to_csv(p,index=False)
def log(x):print(x,flush=True)
for base in [V/'phase8_AE',V/'phase8_F',G]:
 for n,h in js(base/'output_hashes.json').items():assert sha(base/n)==h,n
 for p in sorted(base.glob('*.png')):shutil.copy2(p,F/p.name)
 for p in sorted(base.glob('*.csv')):
  if p.stat().st_size<1500000:
   folder=O/'plot_sources'/base.name;folder.mkdir(parents=True,exist_ok=True);shutil.copy2(p,folder/p.name)
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def finish(name):plt.tight_layout();plt.savefig(F/name,dpi=180,bbox_inches='tight');plt.close()
fig,ax=plt.subplots(figsize=(14,4));ax.set_xlim(0,14);ax.set_ylim(0,4);ax.axis('off')
for x,label in [(0.2,'Phase 2–5\nCamera + tracks + 3D proxy'),(3,'Phase 6–7\nFrozen HGB / CV forecast'),(5.8,'8B/C\nCurrent & future uncertainty'),(8.6,'8D/E\nTTC & corridor proxy'),(11.4,'8F/G\nAblate & transfer test')]:
 ax.add_patch(FancyBboxPatch((x,2.3),2.3,1,boxstyle='round,pad=.08',facecolor='#e7eef6',edgecolor='#345a7b'));ax.text(x+1.15,2.8,label,ha='center',va='center',fontsize=10)
for x in [2.5,5.3,8.1,10.9]:ax.annotate('',(x+.45,2.8),(x,2.8),arrowprops=dict(arrowstyle='->',lw=1.6,color='#345a7b'))
ax.add_patch(FancyBboxPatch((5.8,.45),5.1,.85,boxstyle='round,pad=.08',facecolor='#fff0dc',edgecolor='#c17a22'));ax.text(8.35,.875,'Annotation references: scoring only (not causal inference)',ha='center',va='center')
ax.annotate('',(9.7,2.26),(9.7,1.36),arrowprops=dict(arrowstyle='->',linestyle='--',color='#c17a22'));ax.text(7,3.75,'Phase 8 relationship to DriveScene V2',ha='center',fontweight='bold',fontsize=15);finish('8H_architecture.png')
fig,ax=plt.subplots(1,2,figsize=(10,4))
for k,a in enumerate(ax):
 a.set_aspect('equal');a.set_xlim(-6,12);a.set_ylim(-5,7);a.grid(alpha=.2);a.set_xlabel('Relative longitudinal position (m)');a.set_ylabel('Relative lateral position (m)');a.add_patch(Circle((0,0),2,fill=False,lw=2,color='#333333'));a.text(-1.7,-3,'Assumed disk')
 p=(9,0 if k==0 else 3);a.scatter(*p,color='#e67e22');a.arrow(*p,-7,0,width=.06,head_width=.38,length_includes_head=True,color='#e67e22');a.plot([p[0],0],[p[1],0],'--',color='#67849b');a.set_title('Closing and disk entry' if k==0 else 'Radial closing but lateral miss')
finish('8H_TTC_geometry.png')
fig,ax=plt.subplots(1,2,figsize=(10,4))
for a,xy in zip(ax,[(0,4.5),(5.5,1.7)]):
 a.set_aspect('equal');a.set_xlim(-9,9);a.set_ylim(-7,7);a.grid(alpha=.2);a.scatter(0,0,color='#2277aa');a.add_patch(Ellipse((0,0),12,3,fill=False,color='#2277aa',lw=2));a.add_patch(Circle((0,0),6,fill=False,ls='--',color='#bf7828'));a.add_patch(Circle(xy,2,color='#555555',fill=False,lw=2));a.scatter(*xy,color='#333333')
ax[0].set_title('Outer circle intersects; ellipse does not');ax[1].set_title('Exact ellipse intersects assumed disk');finish('8H_ellipse_geometry.png')
fig,ax=plt.subplots(1,2,figsize=(11,4))
time=np.arange(1,7)*.5;res=np.array([.1,.5,-1.5,.6,.1,.8])
for k,a in enumerate(ax):
 b=[1,1.8][k];a.set_xlim(0,3.4);a.set_ylim(-2.6,2.6);a.set_xlabel('Horizon (s)');a.set_ylabel('Illustrative residual');a.grid(alpha=.2);a.fill_between(time,-b,b,alpha=.2,color='#2277aa');a.plot(time,res,'o-',color='#e17b27');a.set_title('Pointwise band: five of six inside' if k==0 else 'Simultaneous band: all six inside')
finish('8H_pointwise_vs_joint.png')
eqs={
'01_position_velocity_error':[r'\mathbf{e}_p=Q^\top(\mathbf{p}_{\mathrm{ref}}-\hat{\mathbf{p}})',r'\mathbf{e}_v=Q^\top(\mathbf{v}_{\mathrm{ref}}-\hat{\mathbf{v}})'],
'02_fixed_conditioned_quantile':[r's_i=\frac{\|\mathbf{e}_i\|_2}{a(\mathbf{x}_i)}',r'r_\alpha(\mathbf{x})=a(\mathbf{x})\,q_\alpha'],
'03_cv_future':[r'\hat{\mathbf{p}}(t)=\hat{\mathbf{p}}_0+t\hat{\mathbf{v}}',r'A(t)=[\,I_2\quad tI_2\,]'],
'04_state_second_moment':[r'M=\frac{1}{N}\sum_{i=1}^{N}\mathbf{z}_i\mathbf{z}_i^\top+\epsilon I_4',r'M_t=A(t)MA(t)^\top'],
'05_cross_terms':[r'M_t=M_{pp}+t(M_{pv}+M_{vp})+t^2M_{vv}'],
'06_conditioned_shrinkage':[r'M_g=\frac{\sum_{i\in g}\mathbf{z}_i\mathbf{z}_i^\top+100M}{N_g+100}'],
'07_joint_score':[r's_{ik}=\sqrt{\mathbf{e}_{ik}^\top M_{t_k}^{-1}\mathbf{e}_{ik}}',r'J_i=\max_{1\leq k\leq6}\frac{s_{ik}}{a_k}'],
'08_ellipse_area':[r'S_k=(a_kq_\alpha)^2 M_{t_k}',r'\mathcal{E}_k=\{\mathbf{e}:\ \mathbf{e}^\top S_k^{-1}\mathbf{e}\leq1\}',r'\mathrm{Area}(\mathcal{E}_k)=\pi\sqrt{\det S_k}'],
'09_radial_ttc':[r'c=-\frac{\mathbf{r}^\top\mathbf{u}}{\|\mathbf{r}\|_2}',r'\mathrm{TTC}_{\mathrm{radial}}=\frac{\|\mathbf{r}\|_2-R}{c}'],
'10_disk_ttc':[r'a=\mathbf{u}^\top\mathbf{u},\quad b=\mathbf{r}^\top\mathbf{u},\quad d=\mathbf{r}^\top\mathbf{r}-R^2',r't_{\mathrm{entry}}=\frac{d}{-b+\sqrt{b^2-ad}}'],
'11_exact_ellipse_distance':[r'd_{\mathcal{E}}(\mathbf{z})=\min_{\mathbf{x}\in\mathcal{E}}\|\mathbf{z}-\mathbf{x}\|_2',r'd_{\mathcal{E}}(\mathbf{z})\leq R'],
'12_coverage_area':[r'\widehat{C}_{\mathrm{joint}}=\frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\{J_i\leq q_\alpha\}',r'\mathrm{Reduction}=1-\frac{\overline{A}_{\mathrm{conditioned}}}{\overline{A}_{\mathrm{fixed}}}']}
for name,lines in eqs.items():
 fig=plt.figure(figsize=(10,.75+len(lines)*.8))
 for i,line in enumerate(lines):fig.text(.5,1-(i+1)/(len(lines)+1),'$'+line+'$',ha='center',va='center',fontsize=21)
 fig.savefig(E/(name+'.png'),dpi=220,bbox_inches='tight',pad_inches=.25);plt.close(fig)
rows=pd.read_csv(G/'conditioned_propagated_ellipse_rows.csv')
t=dict(np.load(D/'trajectory.npz'));a=dict(np.load(G/'conditioned_propagated_ellipse_geometry.npz'));assert len(rows)==len(t['anchor'])==len(a['prediction'])
known=rows.ref_proxy.notna();cases=[];used=set()
selectors=[('nominal_true_positive',known&(rows.ref_proxy==1)&rows.nominal_hit),('nominal_miss_region_positive',known&(rows.ref_proxy==1)&~rows.nominal_hit&rows.potential_region),('potential_only_false_flag',known&(rows.ref_proxy==0)&~rows.nominal_hit&rows.potential_region),('clear_within_envelope_reference_negative',known&(rows.ref_proxy==0)&~rows.potential_region)]
for name,mask in selectors:
 ids=np.flatnonzero(mask&~rows.scene.isin(used));assert len(ids)>0,name
 order=ids[np.argsort(rows.min_nominal_distance_m.iloc[ids].values,kind='stable')];ix=int(order[len(order)//2]);r=rows.iloc[ix];used.add(r.scene)
 cases.append(dict(case=name,scene=str(r.scene),frame=int(r.frame),id=int(r.id),row_index=ix,reference_proxy=int(r.ref_proxy),nominal=bool(r.nominal_hit),potential=bool(r.potential_region),covered=int(r.covered),min_nominal_distance_m=float(r.min_nominal_distance_m),min_region_distance_m=float(r.min_region_distance_m),area_m2=float(r.mean_area_m2)))
save(O/'case_selection.csv',cases)
tim=pd.read_csv(M/'frame_timing.csv').set_index(['scene','frame']);keys={(str(r.scene),int(r.frame),int(r.id)):i for i,r in rows.iterrows()}
def coords(i):
 r=rows.iloc[i];org=tim.loc[(r.scene,r.frame),['ego_x','ego_y']].values.astype(float);Q=t['rotation'][i]
 tr=(a['prediction'][i]-org)@Q;ref=(a['reference'][i]-org)@Q;eg=(a['ego_projection'][i]-org)@Q;anc=(t['anchor'][i]-org)@Q
 ell=[]
 for j in [1,3,5]:
  eig,U=np.linalg.eigh(a['ellipse_shape'][i,j]);theta=np.linspace(0,2*np.pi,100);ell.append(tr[j]+(np.c_[np.cos(theta),np.sin(theta)]*np.sqrt(eig))@U.T)
 return tr,ref,eg,anc,ell
def txt(im,s,x,y,c=(30,40,50),scale=.58,th=1):cv2.putText(im,s,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,c,th,cv2.LINE_AA)
def writer(p,size):
 v=cv2.VideoWriter(str(p),cv2.VideoWriter_fourcc(*'mp4v'),2,size);assert v.isOpened(),p;return v
def verify(p,n):
 v=cv2.VideoCapture(str(p));fps=v.get(cv2.CAP_PROP_FPS);count=0
 while True:
  ok,im=v.read()
  if not ok:break
  count+=1
 v.release();assert count==n and abs(fps-2)<1e-6,(p,count,fps)
 return count
vid=[];fm=[];points=[]
for k,case in enumerate(cases,1):
 sc=case['scene'];tid=case['id'];center=case['frame'];folder=P/f'{k:02d}_{sc}_track{tid}';folder.mkdir();(folder/'camera_frames').mkdir();(folder/'annotated_frames').mkdir()
 fr=pd.read_csv(V/'phase8G_transfer_test_cache'/sc/'frames.csv').sort_values('frame');ar=pd.read_csv(V/'phase8G_transfer_actor_test'/sc/'actors_gap0.csv')
 sel=[keys[(sc,int(r.frame),tid)] for r in fr.itertuples() if (sc,int(r.frame),tid) in keys];extent=15.
 for i in sel:
  tr,ref,eg,anc,ell=coords(i);allp=np.vstack([tr,ref,eg,anc[None,:],*ell]);extent=max(extent,float(np.nanmax(abs(allp)))+3)
 extent=float(np.ceil(extent/5)*5);scale=265/extent;origin=(1244,391)
 rawpath=folder/'camera_only.mp4';overpath=folder/'camera_and_uncertainty.mp4';rawv=writer(rawpath,(1600,900));ov=writer(overpath,(1600,900));nforecast=nref=0
 def pix(x):
  x=np.asarray(x);return np.round(np.stack([origin[0]-x[...,1]*scale,origin[1]-x[...,0]*scale],-1)).astype(np.int32)
 for r in fr.itertuples():
  fi=int(r.frame);source=DS/r.image;assert sha(source)==r.sha256
  rawfile=folder/'camera_frames'/f'{fi:03d}.jpg';shutil.copy2(source,rawfile);im=cv2.imread(str(rawfile));assert im.shape==(900,1600,3);rawv.write(im)
  active=ar[(ar.frame==fi)&(ar.status=='observed')];focus=False
  for b in active.itertuples():
   box=np.round(json.loads(b.last_box)).astype(int);isfocus=int(b.id)==tid;col=(245,225,20) if isfocus else (160,160,160);cv2.rectangle(im,tuple(box[:2]),tuple(box[2:]),col,6 if isfocus else 2)
   if isfocus:focus=True;txt(im,'Track '+str(tid),int(box[0]),max(28,int(box[1])-8),col,1,2)
  canvas=np.full((900,1600,3),248,np.uint8);canvas[:77]=[59,44,29];canvas[77:583,:900]=cv2.resize(im,(900,506))
  txt(canvas,case['case'].replace('_',' ').upper()+f' | {sc} | frame {fi:02d} | actor {tid}',20,30,(255,255,255),.85,2)
  txt(canvas,'Real nuScenes CAM_FRONT keyframes | 2 FPS nominal playback | transfer diagnostic, not a collision label',20,58,(245,245,245),.56)
  txt(canvas,'BEV: synchronized future positions (meters)',940,107,scale=.68,th=2);cv2.rectangle(canvas,(979,126),(1509,656),(205,209,212),1)
  for frac in [-1,-.5,0,.5,1]:
   x0=int(origin[0]+265*frac);y0=int(origin[1]+265*frac);cv2.line(canvas,(x0,126),(x0,656),(218,223,226),1);cv2.line(canvas,(979,y0),(1509,y0),(218,223,226),1);txt(canvas,f'{-extent*frac:g}',x0-12,679,scale=.42);txt(canvas,f'{-extent*frac:g}',945,y0+5,scale=.43)
  txt(canvas,'left / right lateral (m)',1120,707,scale=.53);txt(canvas,'Forward up (m)',940,731,scale=.53)
  i=keys.get((sc,fi,tid));nforecast+=int(i is not None);nref+=int(i is not None and bool(known.iloc[i]))
  if i is not None:
   assert focus,(sc,fi,tid)
   tr,ref,eg,anc,ell=coords(i);points.append(dict(case=k,scene=sc,frame=fi,id=tid,row_index=i,mean_area_m2=float(rows.mean_area_m2.iloc[i])))
   cols={'pred':(197,105,28),'ref':(25,121,240),'ego':(55,55,55),'ell':(195,160,88)}
   for e,j in zip(ell,[1,3,5]):
    cv2.polylines(canvas,[pix(e)],True,cols['ell'],2,cv2.LINE_AA);cv2.circle(canvas,tuple(pix(eg[j])),max(2,int(2*scale)),cols['ego'],1,cv2.LINE_AA)
   for path,c in [(np.vstack([anc,tr]),cols['pred']),(np.vstack([np.zeros(2),eg]),cols['ego'])]:
    pp=pix(path);cv2.polylines(canvas,[pp],False,c,3,cv2.LINE_AA)
    for z in pp:cv2.circle(canvas,tuple(z),4,c,-1,cv2.LINE_AA)
   if bool(known.iloc[i]):
    pp=pix(ref);cv2.polylines(canvas,[pp],False,cols['ref'],3,cv2.LINE_AA)
    for z in pp:cv2.drawMarker(canvas,tuple(z),cols['ref'],cv2.MARKER_CROSS,10,2)
   rr=rows.iloc[i];state=str(rr.decision_status).replace('_',' ')
   txt(canvas,'Decision: '+state,25,625,scale=.78,th=2);txt(canvas,f'Min. nominal separation {rr.min_nominal_distance_m:.2f} m | distance to region {rr.min_region_distance_m:.2f} m',25,665,scale=.58)
   txt(canvas,f'Mean joint region area {rr.mean_area_m2:.1f} m^2 | reference '+('available (evaluation only)' if known.iloc[i] else 'unavailable: not scored'),25,699,scale=.58)
   txt(canvas,'Matched future proxy: '+('positive' if rr.ref_proxy==1 else 'negative' if rr.ref_proxy==0 else 'unknown'),25,736,scale=.68,th=2)
  else:
   txt(canvas,'No eligible fresh forecast for target ID',25,625,scale=.78,th=2);txt(canvas,'Unknown - not a clear decision',1005,390,scale=.65)
  for j,(label,col) in enumerate([('Predicted actor',(197,105,28)),('Reference actor (score only)',(25,121,240)),('Projected ego + 2 m disk',(55,55,55)),('90% joint ellipse (steps 2,4,6)',(195,160,88))]):
   y=760+j*27;cv2.line(canvas,(940,y),(975,y),col,4);txt(canvas,label,988,y+5,scale=.52)
  txt(canvas,'Cyan: observed focus box. Gray: other current detections.',25,792,scale=.57);txt(canvas,'Circle/ellipse intersection is ambiguity, not collision probability.',25,823,scale=.55);txt(canvas,'No future labels in prediction; reference shown only where supported.',25,853,scale=.55)
  of=folder/'annotated_frames'/f'{fi:03d}.png';assert cv2.imwrite(str(of),canvas);ov.write(canvas)
  fm.append(dict(case=k,scene=sc,frame=fi,id=tid,timestamp_us=r.timestamp_us,focus_observed=int(focus),forecast_available=int(i is not None),reference_supported=int(i is not None and bool(known.iloc[i])),source_image=r.image,source_sha256=r.sha256,raw_path=str(rawfile.relative_to(O)),annotated_path=str(of.relative_to(O))))
  if fi==center:shutil.copy2(of,F/f'8H_case_{k:02d}.png')
 rawv.release();ov.release()
 for p,kind in [(rawpath,'original camera keyframes'),(overpath,'annotated comparison')]:
  n=verify(p,len(fr));vid.append(dict(case=k,label=case['case'],scene=sc,track_id=tid,kind=kind,file=str(p.relative_to(O)),frames=n,playback_fps=2,forecast_frames=nforecast,reference_supported_frames=nref,sha256=sha(p)))
 log(f'CASE {k} {sc} track {tid} {len(fr)} frames forecast {nforecast} reference {nref}')
save(P/'video_manifest.csv',vid);save(P/'frame_manifest.csv',fm);save(P/'forecast_row_index.csv',points)
(O/'README.md').write_text('Phase8H review visuals: frozen plots, conceptual diagrams, equations, four descriptive real-data examples and eight paired videos. Real source keyframes retain original bytes; videos re-encoded at 2 FPS, not native continuous video. Prior Phase3 exposure, no actual collision claim. No PDF.\n')
shutil.copy2(Path(__file__),O/Path(__file__).name)
inv=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='inventory.csv'];save(O/'inventory.csv',inv)
dest=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8H_review');dest.mkdir(parents=True,exist_ok=True)
for r in inv:
 p=O/r['path'];q=dest/r['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q);assert sha(q)==r['sha256'],q
shutil.copy2(O/'inventory.csv',dest/'inventory.csv')
log(json.dumps(dict(cases=cases,figures=len(list(F.glob('*.png'))),equation_pngs=len(list(E.glob('*.png'))),videos=len(vid),camera_frames=len(fm),files=len(inv),bytes=sum(r['bytes'] for r in inv))))
