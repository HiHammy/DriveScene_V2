from pathlib import Path
import csv,json,hashlib,shutil,subprocess,math
from PIL import Image,ImageDraw
R=Path('/home/michael/DriveScene-phase6');O=R/'results/v2/phase6_review_graphics';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Graphics');A=R/'docs/V2/artifacts/phase6'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rr):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]),lineterminator='\n');w.writeheader();w.writerows(rr)
m=read(O/'review_asset_manifest.csv');ck=read(O/'pdf_inclusion_checklist.csv');assert len(m)==len(ck)==130
by={r['id']:r for r in ck}
for r in m:assert sha(O/r['png'])==by[r['id']]['image_sha256']
# Preserve the precise content map for later PDF assembly.
(O/'review_section_map.md').write_text('''# Phase 6 approved for preservation — in-chat review content map
Preserve the standalone reading order and all manifest IDs. Do not generate PDF until explicit greenlight. Reuse prior Phase 1–5 technical study guide formatting and reopen them before PDF assembly.
1. Overview and roadmap: X01, F01, T01.
2. Apparent vs physical motion: F02, F03, X03_*; full 336-state slider CSV.
3. Mathematical foundations: F04–F07 including F06A/B; E01–E09. Distinguish surface and centroid; dataset ego pose, not independently solved localization.
4. Experimental design and reference: F08–F09, T02, E10. 32/19/25 scenes, 1281/768/1009 frames, 8/4/5 logs. Same exact test scenes not previously documented, prior recording-log exposure. Reference center derivative, asynchronous camera/sample (40.065 ms max test).
5. Classical estimators: E11–E23, F10–F14, T03. Pilot CVKF 2.516 vs zero 2.663; full training CVKF 3.189 vs zero 2.117. 2105 stationary,450 slow,899 moving. No stale hypotheses as new observations.
6. Adaptive gate: F15–F18, E24–E27, T04. 19 causal features, logistic AUC .7722 OOF, no gate passed train or dev moving requirement. Best gate .7.
7. Missing-observation propagation: F19–F21, E28–E30, T05. TTL2 pool diagnostic, not selected Phase5 MLP population, no learned-gap predictor. Test hold 7.2294, full CV 7.5006, scaled .25 CV 7.1838 m; natural scaled regresses slightly. No promotion.
8. Direct velocity regression: F22–F23, T06, E31–E37. 46 causal features, static reprojection residual, local yaw-aligned outputs and global conversion. No reference features.
9. Architecture: F24A–D, F25, T07, E38–E40. Ridge, ExtraTrees, HGB absolute loss, MLP convergence warning. HGB independent two-component regression.
10. Training and selection: F26–F29. Eight leave-one-log-out training predictions; HGB and ExtraTrees qualify; HGB chosen. Development previously examined, exploratory.
11. Sealed test: F30–F36, T08–T09, E41–E43. 1951 common labeled rows / 3851 observed / 3444 sufficient history. HGB 1.573781 vector MAE,1.351421 closing MAE; improvements 17.3389% and 16.2804%. All four point gates pass; intervals [0.9197,30.2809]%,[-1.9128,30.8777]% cross 5% requirement. Four of five logs improve both, one regresses.
12. Failure slices: F37–F39,T10. Near range worse than baseline; far worse than mid. Car dominated, bicycle n12, motorcycle n0. Prior reference group not a verified ID-switch count.
13. Actual camera examples: F40–F44, F41A/B F42A/B F43A/B, T11–T12, X13_1–3, X14, CAM_* (12 extra raw/overlay images). All nine pairs required. 3 videos separately retained. Arrows represent velocity scaled one second, not forecast. Lower scene0376 .5159344 n60; middle1045 1.2399629 n231; higher0377 5.8473075 n30. Crossing actor 5.91 m/s error; distant actor 8.25 m/s error.
14. Final architecture: F45,T13. HGB research integration only; no change to Phase5 persistence, identity or observed occupancy.
15. Audit: F46. 10332 predictions,3850 measurement rows,1009 timings,400 shard files,614 original evidence files, zero replay difference. Saved feature/model replay and reference derivative audit, not complete independent upstream inference.
16. Technical defense: noise amplification, CV KF derivation, image geometry, structured-data tree vs MLP, pooled vs subgroup performance and uncertainty. X15 review checkpoint.
All 130 manifest entries required. Each must get actual PDF page number and rendered verification. All raw numerical source values and the complete original evidence inventory are retained.
''')
# Correct labels to human-readable range/class names in existing charts would change pixel style,
# but the exact source code keys remain in CSV. Record key mappings for captions.
(O/'plot_sources/label_key.md').write_text('near = [0,10) m; mid = [10,30) m; far = >=30 m. class_0 pedestrian, class_1 bicycle, class_2 car, class_3 motorcycle, class_5 bus, class_7 truck. same_prior_ref = previous valid metric observation matched same reference; other_prior_ref includes unmatched or different. F30/F46 summary counts from test cache, final audit and evidence archive.\\n')
# Existing Phase5 continuity reference, not a new PDF.
p=Path('/home/michael/DriveScene-phase5/results/v2/phase5_review_graphics/chat_review_collection/prior_guide_reference/format_requirements.md')
if p.exists():shutil.copy2(p,O/'prior_guide_format_reference.md')
# Contact sheets for every visual, including camera and equations.
Q=O/'qa_contact_sheets';Q.mkdir(exist_ok=True)
for kind in ['figures','tables','equations','additional_visuals','camera']:
 rr=[r for r in m if r['png'].startswith(kind+'/')]
 for i in range(0,len(rr),15):
  a=rr[i:i+15];im=Image.new('RGB',(990,math.ceil(len(a)/3)*190),'#edf2f5');dr=ImageDraw.Draw(im)
  for j,r in enumerate(a):
   x=j%3*330;y=j//3*190
   with Image.open(O/r['png']) as src:
    src=src.convert('RGB');src.thumbnail((316,160));im.paste(src,(x+(330-src.width)//2,y+20))
   dr.text((x+7,y+3),r['id']+' '+r['title'][:38],fill='#17273a')
  im.save(Q/f'{kind}_{i//15+1}.jpg',quality=90)
print('QA sheets ready',len(list(Q.glob('*.jpg'))),flush=True)
# Targeted visual QA fixes without modifying any measured data.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,Patch,FancyArrowPatch
import numpy as np
INK='#17273a';TEAL='#087f83';GREEN='#55a68c';AMBER='#c69e52';LIGHT='#eaf3f5';GRAY='#8996a6'
plt.rcParams.update({'font.family':'DejaVu Sans','savefig.dpi':200,'mathtext.fontset':'dejavusans'})
def redraw(fig,id):
 r=next(x for x in m if x['id']==id)
 for k in ['png','svg']:fig.savefig(O/r[k],bbox_inches='tight',pad_inches=.16,facecolor='white')
 plt.close(fig)
 by[id]['image_sha256']=sha(O/r['png'])
f,a=plt.subplots(figsize=(8,7));a.set(xlim=(0,10),ylim=(0,8));a.axis('off');a.set_title('DriveScene progression',weight='bold',color=INK)
for i,l in enumerate(['Semantic segmentation','Metric depth and geometry','BEV occupancy','Temporal tracking','Persistent actor state','Metric motion estimation','Future trajectory forecasting']):
 y=7.2-i*1.0;c=TEAL if i==5 else LIGHT
 a.add_patch(FancyBboxPatch((1.2,y),7.6,.72,boxstyle='round,pad=.025,rounding_size=.08',fc=c if i!=6 else 'white',ec=GRAY,ls='--' if i==6 else '-'))
 a.text(1.5,y+.36,f'PHASE {i+1}',va='center',fontsize=10,color='white' if i==5 else INK,weight='bold');a.text(3.3,y+.36,l,va='center',fontsize=11,color='white' if i==5 else INK)
 if i<6:a.add_patch(FancyArrowPatch((5,y),(5,y-.25),arrowstyle='-|>',mutation_scale=13,color=GRAY))
redraw(f,'F01')
f,a=plt.subplots(figsize=(8,5.1))
for i in range(8):
 for j in range(8):a.add_patch(Rectangle((j,i),.88,.78,fc=AMBER if i==j else GREEN))
a.set(xlim=(0,8),ylim=(8,0),xticks=np.arange(8)+.44,xticklabels=[f'Log {i+1}' for i in range(8)],yticks=np.arange(8)+.39,yticklabels=[f'Fold {i+1}' for i in range(8)],title='Leave-one-recording-log-out cross-validation')
a.legend(handles=[Patch(fc=GREEN,label='Fit logs'),Patch(fc=AMBER,label='Held-out log')],loc='upper center',bbox_to_anchor=(.5,-.10),ncol=2,frameon=False);redraw(f,'F26')
# Larger, properly spaced matrix equations.
for id,label,mat,extra in [('E20',r'G_t',[[r'(\Delta t^2/2)I_2'],[r'\Delta t I_2']],r'Q_t=4G_tG_t^T'),('E36',r'R_\psi',[[r'\cos\psi',r'-\sin\psi'],[r'\sin\psi',r'\cos\psi']],None)]:
 f,a=plt.subplots(figsize=(7,1.65));a.set(xlim=(0,10),ylim=(0,3));a.axis('off');a.text(1.55,1.5,'$'+label+'=$',fontsize=20,ha='right',va='center')
 for j,row in enumerate(mat):
  for k,v in enumerate(row):a.text(3.2+2.1*k,2-j,'$'+v+'$',fontsize=19,ha='center',va='center')
 l=1.95;r=4.65+(len(mat[0])-1)*2.1;a.plot([l+.18,l,l,l+.18],[2.5,2.5,.5,.5],c=INK);a.plot([r-.18,r,r,r-.18],[2.5,2.5,.5,.5],c=INK)
 if extra:a.text(5.2,1.5,'$'+extra+'$',fontsize=20,va='center')
 redraw(f,id)
# Human-readable chart labels while retaining the full numerical CSV.
for id,labels,title in [('F37',{'near':'0–10 m','mid':'10–30 m','far':'30+ m'},'Range subgroups'),('F38',{'class_0':'Pedestrian','class_1':'Bicycle','class_2':'Car','class_5':'Bus','class_7':'Truck'},'Class subgroups'),('F39',{'same_prior_ref':'Same prior reference','other_prior_ref':'Different or unmatched prior'},'Prior reference continuity')]:
 rr=read(O/'plot_sources'/(id+'.csv'));f,a=plt.subplots(figsize=(9,4.6));x=np.arange(len(rr));width=.24
 for j,(k,l,c) in enumerate([('zero','Stationary','#548abf'),('cv_kf','CV Kalman',GREEN),('hgb_l1','HGB','#ad79c2')]):a.bar(x+(j-1)*width,[float(r[k]) for r in rr],width,color=c,label=l)
 a.set(xticks=x,xticklabels=[labels[r['group']] for r in rr],ylabel='Velocity vector MAE (m/s)',title=title);a.legend(frameon=False);a.grid(axis='y',alpha=.2);redraw(f,id)
f,a=plt.subplots(figsize=(9,4));a.set(xlim=(0,10),ylim=(0,5));a.axis('off');a.set_title('Review checkpoint',weight='bold',color=INK)
for i,(l,v) in enumerate([('In-chat technical\nwalkthrough','Complete'),('Real camera\nand videos','Complete'),('Raw data\nretained','Complete'),('Review approved\nfor saving','Yes'),('Visual export','Complete'),('PDF','Not authorized')]):
 x=.3+(i%3)*3.2;y=2.6-(i//3)*2
 a.add_patch(FancyBboxPatch((x,y),3,1.75,boxstyle='round,pad=.02,rounding_size=.08',fc=LIGHT,ec=GRAY));a.text(x+1.5,y+1.2,v,ha='center',weight='bold');a.text(x+1.5,y+.6,l,ha='center',va='center')
redraw(f,'X15')
write(O/'pdf_inclusion_checklist.csv',[by[r['id']] for r in m])
(O/'qa_corrections.md').write_text('All 11 contact sheets inspected. Corrected F01 phase highlight, F26 legend overlap, E20/E36 matrix spacing, F37–F39 human-readable subgroup labels, X15 text wrapping. No experimental value modified. Static redraws are not byte-identical chat screenshots. All equations also preserved in LaTeX.\\n'.replace('\\n','\n'))
# regenerate contact sheets after QA changes
for kind in ['figures','tables','equations','additional_visuals','camera']:
 rr=[r for r in m if r['png'].startswith(kind+'/')]
 for i in range(0,len(rr),15):
  a=rr[i:i+15];im=Image.new('RGB',(990,math.ceil(len(a)/3)*190),'#edf2f5');dr=ImageDraw.Draw(im)
  for j,r in enumerate(a):
   x=j%3*330;y=j//3*190
   with Image.open(O/r['png']) as src:
    src=src.convert('RGB');src.thumbnail((316,160));im.paste(src,(x+(330-src.width)//2,y+20))
   dr.text((x+7,y+3),r['id']+' '+r['title'][:38],fill=INK)
  im.save(Q/f'{kind}_{i//15+1}.jpg',quality=90)
# Save all plot input source provenance, including original experiment inventory.
E=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Evidence')
shutil.copy2(E/'inventory.csv',O/'plot_sources/original_evidence_inventory.csv')
shutil.copy2(R/'src/v2/phase6_finalize_review.py',O/'source_scripts/phase6_finalize_review.py')
q=json.loads((O/'summary.json').read_text());q['qa']='11 contact sheets inspected; targeted visual fixes recorded; every image opened and final hashes checked.';q['pdf_created']=False
(O/'summary.json').write_text(json.dumps(q,indent=2)+'\n')
assert not list(O.rglob('*.pdf')) and not W.exists()
shutil.copytree(O,W)
inv=[]
for p in sorted(O.rglob('*')):
 if p.is_file():
  rel=p.relative_to(O);h=sha(p);assert h==sha(W/rel);inv.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(O/'inventory.csv',inv);shutil.copy2(O/'inventory.csv',W/'inventory.csv')
for r in m:
 assert sha(O/r['png'])==by[r['id']]['image_sha256']==sha(W/r['png'])
for n in ['summary.json','review_asset_manifest.csv','pdf_inclusion_checklist.csv','review_section_map.md','qa_corrections.md']:
 shutil.copy2(O/n,A/('chat_review_'+n))
summary=dict(files=len(inv),bytes=sum(r['bytes'] for r in inv),inventory_sha256=sha(O/'inventory.csv'),windows_path=str(W),required_items=130,pdf_created=False)
(A/'chat_review_archive_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
note='\n\n2026-12-15: Phase6G chat review approved for preservation ONLY. 130 required visual IDs: 53 numbered assets (46 numbered groups), 13 tables, 43 equations, 12 additional camera assets, 9 extra visual blocks. 9 byte-identical raw photos + 9 overlays (6 within numbered figures, 12 supplemental), 3 measured videos. 336 possible slider combinations saved in CSV; default and 3 cases rendered. Original 614 E/F files hash reverified (91,557,275 bytes). New visual collection '+str(summary)+'; all WSL/Windows files SHA verified. Static redraws, not original chat pixels; full review section map, LaTeX, CSVs, source scripts, checklist and QA sheets retained. No PDF or Phase7. External backup pending.\n'
for n in ['phase6_project_log.md','final_report_context_notes.md','user_requirements_and_continuity.md']:
 p=R/'docs/V2'/n;p.write_text(p.read_text().rstrip()+note)
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','src/v2/phase6_review_camera_draft.py','src/v2/phase6_review_draft_qa.py','src/v2/export_phase6_chat_review.py','src/v2/phase6_finalize_review.py','docs/V2/phase6_project_log.md','docs/V2/final_report_context_notes.md','docs/V2/user_requirements_and_continuity.md']+[str(p.relative_to(R)) for p in A.glob('chat_review_*')],check=True)
subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Preserve-Phase-6-approved-chat-review-before-PDF'],check=True)
print('FINAL SAVED',json.dumps(summary),flush=True);print(subprocess.check_output(cmd+['status','--short','--branch'],text=True));print(subprocess.check_output(cmd+['rev-parse','--short','HEAD'],text=True))
