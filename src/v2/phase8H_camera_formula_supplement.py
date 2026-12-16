"""Append standalone actual camera captures and complete formula/figure ledger; no report PDF."""
from pathlib import Path
import cv2,numpy as np,pandas as pd,json,hashlib,shutil,subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Ellipse,FancyBboxPatch,Rectangle
R=Path.home()/'DriveScene-phase8';V=R/'results/v2';O=V/'phase8_H_review';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8H_review');S=O/'camera_stills';S.mkdir(exist_ok=False);F=O/'figures';E=O/'equation_ledger';E.mkdir()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
def log(s):print(s,flush=True)
prior=pd.read_csv(O/'inventory.csv')
for r in prior.itertuples():assert sha(O/r.path)==r.sha256==sha(W/r.path),r.path
# Full camera images sampled from the actual existing paired videos (same scene/frame).
cases=pd.read_csv(O/'case_selection.csv');frames=pd.read_csv(O/'real_scene_videos/frame_manifest.csv');man=[]
for n,c in enumerate(cases.itertuples(),1):
 f=frames[(frames.case==n)&(frames.frame==c.frame)].iloc[0];p=O/f.raw_path;assert sha(p)==f.source_sha256
 raw=S/f'case_{n:02d}_{c.scene}_frame{c.frame:02d}_original.jpg';shutil.copy2(p,raw);assert sha(raw)==sha(p)
 im=cv2.imread(str(raw));assert im.shape==(900,1600,3)
 png=S/f'case_{n:02d}_original.png';assert cv2.imwrite(str(png),im);assert np.array_equal(cv2.imread(str(png)),im)
 ar=pd.read_csv(V/'phase8G_transfer_actor_test'/c.scene/'actors_gap0.csv')
 obs=ar[(ar.frame==c.frame)&(ar.status=='observed')];focus=False;over=im.copy()
 for z in obs.itertuples():
  b=np.round(json.loads(z.last_box)).astype(int);b[::2]=np.clip(b[::2],0,1599);b[1::2]=np.clip(b[1::2],0,899)
  match=int(z.id)==c.id;col=(255,235,0) if match else (190,190,190);cv2.rectangle(over,tuple(b[:2]),tuple(b[2:]),col,5 if match else 2)
  if match:
   focus=True;cv2.putText(over,f'Track {c.id}',(b[0],max(b[1]-9,35)),cv2.FONT_HERSHEY_SIMPLEX,.95,col,2,cv2.LINE_AA)
 assert focus
 # Image-only annotation; no speculative 3D ellipses projected into camera.
 label=f'{c.scene} | frame {c.frame} | actor {c.id} | '+c.case.replace('_',' ')
 cv2.rectangle(over,(0,0),(1599,46),(28,39,53),-1)
 cv2.putText(over,label,(12,29),cv2.FONT_HERSHEY_SIMPLEX,.78,(255,255,255),2,cv2.LINE_AA)
 ap=S/f'case_{n:02d}_camera_overlay.png';assert cv2.imwrite(str(ap),over)
 for typ,q in [('source_jpeg',raw),('decoded_original_png',png),('camera_only_current_boxes',ap)]:
  man.append(dict(case=n,label=c.case,scene=c.scene,frame=int(c.frame),actor_id=int(c.id),kind=typ,path=str(q.relative_to(O)),source_sha256=f.source_sha256,sha256=sha(q),source_image=f.source_image,timestamp_us=int(f.timestamp_us)))
pd.DataFrame(man).to_csv(S/'camera_stills_manifest.csv',index=False)
# Contact sheet for direct camera feed preview, with labels outside all original images.
canvas=np.full((2*475,2*800,3),247,np.uint8)
for idx,c in enumerate(cases.itertuples()):
 i=idx+1;img=cv2.imread(str(S/f'case_{i:02d}_original.png'));x=(idx%2)*800;y=(idx//2)*475
 canvas[y:y+450,x:x+800]=cv2.resize(img,(800,450))
 cv2.putText(canvas,f'{c.scene} | frame {c.frame} | actual CAM_FRONT keyframe',(x+12,y+469),cv2.FONT_HERSHEY_SIMPLEX,.55,(35,45,55),1,cv2.LINE_AA)
cv2.imwrite(str(F/'8H_actual_camera_contact_sheet.png'),canvas)
# Each equation as high-resolution PNG and vector SVG; LaTeX source ledger, no PDF.
eqs=[
('01_position_state',r'\hat{\mathbf{p}}=[\hat{x},\hat{y}]^\top'),
('02_world_position_error',r'\mathbf{e}_p=\mathbf{p}_{\mathrm{ref}}-\hat{\mathbf{p}}'),
('03_world_velocity_error',r'\mathbf{e}_v=\mathbf{v}_{\mathrm{ref}}-\hat{\mathbf{v}}'),
('04_local_position_error',r'\mathbf{e}_p=Q^\top(\mathbf{p}_{\mathrm{ref}}-\hat{\mathbf{p}})'),
('05_local_velocity_error',r'\mathbf{e}_v=Q^\top(\mathbf{v}_{\mathrm{ref}}-\hat{\mathbf{v}})'),
('06_euclidean_error',r'\|\mathbf{e}_i\|_2=\sqrt{e_{x,i}^2+e_{y,i}^2}'),
('07_fixed_uncertainty_quantile',r'r_\alpha=\mathrm{Quantile}_\alpha(\|\mathbf{e}_1\|_2,\ldots,\|\mathbf{e}_N\|_2)'),
('08_coverage_target',r'\alpha=0.90'),
('09_observed_coverage',r'\widehat{C}_\alpha=\frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\{\|\mathbf{e}_i\|_2\leq r_\alpha\}'),
('10_group_scale_shrinkage',r'a_g=\frac{N_g\,\mathrm{Median}_{i\in g}(\|\mathbf{e}_i\|_2)+100a_{\mathrm{global}}}{N_g+100}'),
('11_normalized_error',r's_i=\frac{\|\mathbf{e}_i\|_2}{a_{g(i)}}'),
('12_calibration_quantile',r'q_\alpha=\mathrm{Quantile}_\alpha(s_1,\ldots,s_N)'),
('13_conditioned_radius',r'r_{\alpha,g}=a_gq_\alpha'),
('14_covariance_trace',r'\mathrm{tr}(\Sigma)=\sigma_x^2+\sigma_y^2'),
('15_constant_velocity',r'\hat{\mathbf{p}}(t)=\hat{\mathbf{p}}_0+t\hat{\mathbf{v}}'),
('16_state_residual',r'\mathbf{z}=[e_{p,x},e_{p,y},e_{v,x},e_{v,y}]^\top'),
('17_second_moment',r'M=\frac{1}{N}\sum_{i=1}^{N}\mathbf{z}_i\mathbf{z}_i^\top+\epsilon I_4'),
('18_bias_covariance',r'\mathbb{E}[\mathbf{z}\mathbf{z}^\top]=\mathrm{Cov}(\mathbf{z})+\boldsymbol{\mu}_z\boldsymbol{\mu}_z^\top'),
('19_future_error',r'\mathbf{e}_p(t)=\mathbf{e}_p(0)+t\mathbf{e}_v(0)'),
('20_state_mapping',r'A(t)=[\,I_2\quad tI_2\,]'),
('21_covariance_propagation',r'M_t=A(t)MA(t)^\top'),
('22_block_propagation',r'M_t=M_{pp}+t(M_{pv}+M_{vp})+t^2M_{vv}'),
('23_elliptical_error',r's_{ik}=\sqrt{\mathbf{e}_{ik}^\top M_{t_k}^{-1}\mathbf{e}_{ik}}'),
('24_joint_calibration_score',r'J_i=\max_{1\leq k\leq6}\frac{s_{ik}}{a_k}'),
('25_joint_quantile',r'q_\alpha=\mathrm{Quantile}_\alpha(J_1,\ldots,J_N)'),
('26_ellipse_shape_matrix',r'S_k=(a_kq_\alpha)^2M_{t_k}'),
('27_ellipse_region',r'\mathcal{E}_k=\{\mathbf{e}:\mathbf{e}^\top S_k^{-1}\mathbf{e}\leq1\}'),
('28_ellipse_area',r'\mathrm{Area}(\mathcal{E}_k)=\pi\sqrt{\det S_k}'),
('29_relative_position',r'\mathbf{r}=\mathbf{p}_{\mathrm{actor}}-\mathbf{p}_{\mathrm{ego}}'),
('30_relative_velocity',r'\mathbf{u}=\mathbf{v}_{\mathrm{actor}}-\mathbf{v}_{\mathrm{ego}}'),
('31_relative_motion',r'\mathbf{r}(t)=\mathbf{r}+t\mathbf{u}'),
('32_radial_closing',r'c=-\frac{\mathbf{r}^\top\mathbf{u}}{\|\mathbf{r}\|_2}'),
('33_radial_ttc',r'\mathrm{TTC}_{\mathrm{radial}}=\frac{\|\mathbf{r}\|_2-R}{c}'),
('34_disk_intersection',r'\|\mathbf{r}+t\mathbf{u}\|_2^2=R^2'),
('35_disk_expansion',r'\mathbf{r}^\top\mathbf{r}+2t\mathbf{r}^\top\mathbf{u}+t^2\mathbf{u}^\top\mathbf{u}=R^2'),
('36_quadratic_coefficients',r'a=\mathbf{u}^\top\mathbf{u},\quad b=\mathbf{r}^\top\mathbf{u},\quad d=\mathbf{r}^\top\mathbf{r}-R^2'),
('37_quadratic_equation',r'at^2+2bt+d=0'),
('38_entry_root',r't_{\mathrm{entry}}=\frac{-b-\sqrt{b^2-ad}}{a}'),
('39_stable_entry_root',r't_{\mathrm{entry}}=\frac{d}{-b+\sqrt{b^2-ad}}'),
('40_ego_projection',r'\hat{\mathbf{p}}_{\mathrm{ego}}(t)=\mathbf{p}_{\mathrm{ego},0}+t\hat{\mathbf{v}}_{\mathrm{ego}}'),
('41_time_matched_distance',r'd_k=\|\hat{\mathbf{p}}_{\mathrm{actor}}(t_k)-\hat{\mathbf{p}}_{\mathrm{ego}}(t_k)\|_2'),
('42_nominal_conflict_condition',r'\min_{1\leq k\leq6}d_k\leq R'),
('43_circle_potential',r'd_k\leq R+r_k'),
('44_max_semiaxis',r'a_{\max}=\sqrt{\lambda_{\max}(S)}'),
('45_outer_circle_potential',r'd_k\leq R+a_{\max}'),
('46_exact_ellipse_distance',r'd_{\mathcal{E}}(\mathbf{z})=\min_{\mathbf{x}\in\mathcal{E}}\|\mathbf{z}-\mathbf{x}\|_2'),
('47_exact_ellipse_potential',r'd_{\mathcal{E}}(\mathbf{z})\leq R'),
('48_closest_ellipse_point',r'x_j=\frac{a_j^2z_j}{a_j^2+\lambda}'),
('49_bisection_condition',r'\sum_{j=1}^{2}\frac{a_j^2z_j^2}{(a_j^2+\lambda)^2}=1'),
('50_group_second_moment',r'M_g=\frac{\sum_{i\in g}\mathbf{z}_i\mathbf{z}_i^\top+100M}{N_g+100}'),
('51_conditioned_propagation',r'M_{g,t}=A(t)M_gA(t)^\top'),
('52_area_reduction',r'1-\frac{\overline{A}_{\mathrm{conditioned}}}{\overline{A}_{\mathrm{fixed}}}'),
('53_development_area_reduction',r'1-\frac{603.68}{743.12}=18.76\%'),
('54_transfer_area_reduction',r'1-\frac{607.25}{743.30}=18.30\%'),
('55_precision',r'\mathrm{Precision}=\frac{TP}{TP+FP}'),
('56_recall',r'\mathrm{Recall}=\frac{TP}{TP+FN}'),
('57_false_positive_reduction',r'1-\frac{4413}{5844}=24.49\%'),
('58_joint_coverage',r'\widehat C_{\mathrm{joint}}=\frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\{J_i\leq q_\alpha\}'),
('59_ttc_conditional_mae',r'\mathrm{MAE}_{\mathrm{TTC}}=\frac{1}{N}\sum_{i=1}^N|\widehat t_i-t_i|'),
('60_assumed_radius',r'R=2\,\mathrm{m}'),
('61_state_mapping_explicit',r'A(t)=\begin{bmatrix}1&0&t&0\\0&1&0&t\end{bmatrix}'),
('62_block_matrix',r'M=\begin{bmatrix}M_{pp}&M_{pv}\\ M_{vp}&M_{vv}\end{bmatrix}'),
('63_ttc_example',r'\mathrm{TTC}_{\mathrm{radial}}=\frac{20-2}{5}=3.6\,\mathrm{s}'),
('64_containment_condition',r'd_k+a_{\max}\leq R')]
# Mathtext cannot render bmatrix; render those two into correctly positioned bracketed arrays as a vector figure, preserve exact LaTeX.
plt.rcParams.update({'svg.fonttype':'path','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
for name,latex in eqs:
 fig=plt.figure(figsize=(10,1.4));fig.patch.set_facecolor('white')
 if name in ['61_state_mapping_explicit','62_block_matrix']:
  ax=fig.add_axes([.1,.12,.8,.76]);ax.axis('off')
  text='A(t) =' if name.startswith('61') else 'M =';ax.text(.20,.5,text,fontsize=24,ha='right',va='center')
  data=[['1','0','t','0'],['0','1','0','t']] if name.startswith('61') else [['M_{pp}','M_{pv}'],['M_{vp}','M_{vv}']]
  left=.32;right=.68
  for r,row in enumerate(data):
   for c,v in enumerate(row):ax.text(left+(right-left)*c/(len(row)-1),.72-.44*r,'$'+v+'$',ha='center',va='center',fontsize=22)
  ax.plot([.28,.26,.26,.28],[.95,.95,.05,.05],color='black');ax.plot([.72,.74,.74,.72],[.95,.95,.05,.05],color='black');ax.set_xlim(0,1);ax.set_ylim(0,1)
 else:fig.text(.5,.5,'$'+latex+'$',ha='center',va='center',fontsize=21)
 for ext in ['png','svg']:fig.savefig(E/(name+'.'+ext),dpi=260,bbox_inches='tight',pad_inches=.2)
 plt.close(fig)
(E/'phase8_equations.tex').write_text('% Phase 8 equation ledger, source only; insert into report after approval.\n'+'\n\n'.join('% '+n+'\n\\begin{equation}\n'+l+'\n\\end{equation}' for n,l in eqs)+'\n')
pd.DataFrame([dict(id=n,latex=l,png=n+'.png',svg=n+'.svg') for n,l in eqs]).to_csv(E/'equation_manifest.csv',index=False)
# Save static counterparts of the previous in-chat diagrams and charts, with correct allocation counts.
def finish(name):plt.tight_layout();plt.savefig(F/name,dpi=180,bbox_inches='tight');plt.close()
fig,ax=plt.subplots(figsize=(9,2.4));ax.axis('off');ax.set_xlim(0,30);ax.set_ylim(0,2)
groups=[('Fit',8,'#2563eb'),('Calibration',4,'#0d9488'),('Development',4,'#d7a410'),('Transfer*',14,'#64748b')];pos=0
for name,n,col in groups:
 for i in range(n):ax.add_patch(Rectangle((pos+i+.07,.8),.86,.5,color=col))
 ax.text(pos+n/2,.6,f'{name}: {n} logs',ha='center',va='top',fontsize=10);pos+=n
ax.text(15,1.8,'Thirty recording logs across four allocations',ha='center',fontsize=14,fontweight='bold');ax.text(15,.08,'* Earlier Phase 3 exposure; no independent end-to-end confirmation',ha='center',fontsize=9);finish('8H_recording_log_allocation.png')
fig,ax=plt.subplots(figsize=(6,5));ax.axis('off');ax.set_xlim(0,1);ax.set_ylim(0,1)
for i,(n,t) in enumerate([(17224,'Current metric rows'),(15307,'Velocity histories'),(12937,'Complete trajectory windows'),(7892,'Reference-supported windows')]):
 y=.85-i*.23;ax.add_patch(FancyBboxPatch((.15,y-.09),.7,.15,boxstyle='round,pad=.02',facecolor='#dbeafe',edgecolor='#345a7b'));ax.text(.5,y+.025,f'{n:,}',fontsize=17,fontweight='bold',ha='center');ax.text(.5,y-.045,t,ha='center')
 if i<3:ax.annotate('',(.5,y-.15),(.5,y-.09),arrowprops=dict(arrowstyle='->'))
finish('8H_transfer_eligibility.png')
fig,ax=plt.subplots(figsize=(5,5));ax.set_aspect('equal');ax.set_xlim(-4,4);ax.set_ylim(0,10);ax.axis('off')
ax.add_patch(Rectangle((-3,0),6,10,color='#858e98'));ax.plot([0,0],[0,10],color='white',ls='--')
for xy,rad in [((-1.5,4.5),(1.5,2.1)),((1.5,8),(2.6,3.2))]:
 ax.add_patch(Ellipse(xy,*rad,fill=True,facecolor='#60a5fa',alpha=.45,edgecolor='#2563eb'));ax.add_patch(Rectangle((xy[0]-.35,xy[1]-.45),.7,.9,facecolor='white',edgecolor='#333333'))
ax.add_patch(Rectangle((-1.85,1),.7,.9,facecolor='#2563eb'));ax.text(-1.5,1.45,'Ego',color='white',ha='center');ax.text(0,9.8,'Conceptual state uncertainty',ha='center',color='white');finish('8H_actor_state_uncertainty.png')
fig,ax=plt.subplots(figsize=(8,4));ax.set_aspect('equal');ax.grid(alpha=.2)
for i in range(7):
 x=i*2;y=i*.7;ax.add_patch(Ellipse((x,y),.5+i*.55,.4+i*.25,facecolor='#93c5fd',edgecolor='#2563eb',alpha=.3));ax.scatter(x,y,c='#2563eb')
ax.plot(np.arange(7)*2,np.arange(7)*.7,c='#2563eb');ax.set_title('Conceptual uncertainty increasing with forecast horizon');ax.set_xlabel('Longitudinal position (illustrative)');ax.set_ylabel('Lateral position');finish('8H_forecast_uncertainty_concept.png')
fig,ax=plt.subplots(figsize=(6,5));ax.set_aspect('equal');ax.set_xlim(-6,6);ax.set_ylim(-2,11);ax.grid(alpha=.2)
ax.plot([0,0],[0,10],c='#2563eb',lw=25,alpha=.2);ax.plot([0,0],[0,10],c='#2563eb',lw=2)
ax.plot([-5,5],[5,5],c='#d97706',lw=2);ax.add_patch(Ellipse((0,5),4,2,facecolor='#fbbf24',edgecolor='#d97706',alpha=.25));ax.scatter(0,0,c='#2563eb');ax.scatter(-5,5,c='#d97706');ax.set_title('Spatial path crossing is not necessarily time-matched');ax.set_xlabel('Lateral position (illustrative)');ax.set_ylabel('Forward position (illustrative)');finish('8H_ego_corridor_concept.png')
fig,ax=plt.subplots(figsize=(8,3));ax.axis('off');ax.set_xlim(0,23);ax.set_ylim(0,4)
ax.plot([0,23],[2,2],c='#8a949e',lw=22,alpha=.5);ax.add_patch(Rectangle((.5,1.4),1.5,1.2,facecolor='#2563eb'));ax.add_patch(Rectangle((20.5,1.4),1.5,1.2,facecolor='#f59e0b'));ax.annotate('',(21,3),(1,3),arrowprops=dict(arrowstyle='<->'));ax.text(11,3.15,'20 m separation',ha='center');ax.text(11,.5,'Closing speed 5 m/s, assumed clearance 2 m: radial TTC = 3.6 s',ha='center');finish('8H_radial_ttc_example.png')
fig,ax=plt.subplots(figsize=(7,4));ax.bar(['0–0.5','0.5–1','1–1.5','1.5–2'],[4,8,12,16],color='#4784b7');ax.set_xlabel('Nominal age bin (seconds)');ax.set_ylabel('Median trace increase (m²)');ax.set_title('Observed actor-memory covariance proxy: paired trace increase');finish('8H_paired_covariance_trace.png')
fig,ax=plt.subplots(figsize=(6,4));ax.bar(['Fixed','Conditioned'],[15.2194687733,12.5005357532],color=['#64748b','#0d9488']);ax.set_ylabel('Mean position uncertainty radius (m)');ax.set_title('8B development: 90% nominal coverage');finish('8H_current_position_radius.png')
# New inventory all assets, mirrored; preserve existing raw video frames untouched.
shutil.copy2(Path(__file__),O/Path(__file__).name)
inv=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='inventory.csv']
pd.DataFrame(inv).to_csv(O/'inventory.csv',index=False)
for r in inv:
 p=O/r['path'];q=W/r['path'];q.parent.mkdir(parents=True,exist_ok=True)
 if not q.exists() or sha(q)!=r['sha256']:shutil.copy2(p,q)
 assert sha(p)==sha(q)==r['sha256'],q
shutil.copy2(O/'inventory.csv',W/'inventory.csv')
comp=R/'docs/V2/phase8_H_evidence'
for p in [O/'inventory.csv',S/'camera_stills_manifest.csv',E/'equation_manifest.csv',E/'phase8_equations.tex']:shutil.copy2(p,comp/p.name)
with (R/'docs/V2/phase8_H_review_draft.md').open('a') as f:f.write('\n### Supplement: actual source camera feeds and formula ledger\nFour exact original JPG captures, four decoded original PNGs, four new full-camera-only annotated images, and a raw camera contact sheet. Original and paired annotated MP4s and 159 camera frames remain preserved. Supplement includes 64 individual equations as PNG and vector SVG plus LaTeX source, and static counterparts of in-chat conceptual illustrations, correct 30-log allocation, current radius and age proxy charts. Include representative real camera stills and BEV overlays in report; video files remain separate local evidence. No PDF generated.\n')
shutil.copy2(R/'docs/V2/phase8_H_review_draft.md',O/'phase8_H_review_draft.md');shutil.copy2(O/'phase8_H_review_draft.md',W/'phase8_H_review_draft.md')
inv=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='inventory.csv'];pd.DataFrame(inv).to_csv(O/'inventory.csv',index=False);shutil.copy2(O/'inventory.csv',W/'inventory.csv');shutil.copy2(O/'inventory.csv',comp/'inventory.csv')
with (R/'docs/V2/phase8_project_log.md').open('a') as f:f.write('\nPhase8H supplemental camera-only stills and full formula ledger archived and mirrored. 64 equations PNG+SVG+LaTeX (in addition to original 12 equation panels); original camera JPEG hashes verified. Existing 8 videos and 159 source frames retained. No report PDF.\n')
subprocess.run(['git','-C',str(R),'add','src/v2/phase8H_camera_formula_supplement.py','docs/V2/phase8_H_evidence','docs/V2/phase8_H_review_draft.md','docs/V2/phase8_project_log.md'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Archive-complete-Phase8H-equations-and-original-camera-feed-stills'],check=True)
subprocess.run(['git','-C',str(R),'push','origin','phase8-work'],check=True)
log(json.dumps(dict(verified_files=len(inv),bytes=sum(r['bytes'] for r in inv),figures=len(list(F.glob('*.png'))),formula_pngs=len(list(E.glob('*.png'))),formula_svgs=len(list(E.glob('*.svg'))),new_stills=len(man),camera_keyframes_preserved=len(frames),video_count=len(pd.read_csv(O/'real_scene_videos/video_manifest.csv')))))
