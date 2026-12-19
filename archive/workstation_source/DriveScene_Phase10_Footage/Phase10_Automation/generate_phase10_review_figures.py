from pathlib import Path
import csv, json, math, textwrap, hashlib, shutil
from collections import Counter
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image, ImageOps, ImageDraw
r=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
e=r/'Phase10_Expanded_Evidence'
a=r/'Phase10_10B_E_Evidence'
f=r/'Phase10_10F_Evidence'
corr=e/'10L_aligned_downstream_v1'
n=e/'10N_aligned_synthesis_v1_iofix'
out=r.parent/'DriveScene_Phase10_Review_Graphics_20261218'
out.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#344054','text.color':'#152b3c','axes.edgecolor':'#adb9c5','xtick.color':'#344054','ytick.color':'#344054','figure.facecolor':'white','savefig.facecolor':'white'})
blue='#126598'; teal='#008D83'; orange='#D97721'; red='#B54A52'; slate='#697D90'
records=[]
def rd(p):
    with p.open(encoding='utf-8-sig',newline='') as h: return list(csv.DictReader(h))
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def num(v): return float(v) if v not in ('',None) else float('nan')
def nice(v): return str(v).replace('_',' ')
def rel(p): return str(p.relative_to(r)) if p.is_relative_to(r) else str(p)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def fig(num_,slug,title,caption,source,fig):
    p=out/f'Figure_{num_:02d}_{slug}.png'
    fig.suptitle(f'Figure {num_:02d}  |  {title}',x=.045,y=.985,ha='left',fontsize=17,fontweight='bold')
    fig.text(.045,.025,textwrap.fill(caption,140),ha='left',va='bottom',fontsize=9,color='#465b6b')
    fig.savefig(p,dpi=150,bbox_inches='tight',pad_inches=.15)
    plt.close(fig)
    records.append({'figure':num_,'filename':p.name,'title':title,'interpretation':caption,'sources':'; '.join(rel(x) for x in source),'sha256':sha(p)})
    print(p.name,flush=True)
def show(ax,p,title=''):
    ax.imshow(Image.open(p).convert('RGB')); ax.axis('off')
    if title: ax.set_title(title,fontsize=11,loc='left')
def clone(num_,slug,title,caption,p):
    im=Image.open(p)
    w,h=im.size
    F,ax=plt.subplots(figsize=(13,max(4.3,min(11,12*h/w+1.5))))
    F.subplots_adjust(top=.89,bottom=.13,left=.045,right=.97)
    show(ax,p); fig(num_,slug,title,caption,[p],F)
def plot_setup(figsize=(13,7)):
    F,ax=plt.subplots(figsize=figsize); F.subplots_adjust(top=.84,bottom=.19,left=.09,right=.97,wspace=.28); return F,ax
def grid(ax): ax.grid(axis='y',color='#dbe4eb',linewidth=.7); ax.set_axisbelow(True)
clips=rd(a/'combined_clip_summary_private.csv')
clipmap={x['clip_id']:x for x in clips}
diag=rd(a/'combined_frame_diagnostics.csv'); review={x['review_id']:x for x in diag if x['review_id']}
corrected={'P10_007','P10_019','P10_023','P10_S002'}
def run(c): return r/('Phase10_Research_Supplement_v1' if '_S' in c else 'Phase10_Research_Run_v1')
def overlay(c,j): return run(c)/'inference'/c/'review_overlays'/f'{c}_R{j}.png'
def choose_stage(stage,c):
    if c in corrected: return corr/stage/c
    return e/{'H':'10H_relative_temporal_v1','I':'10I_motion_v1_iofix','J':'10J_tracking_v1','K':'10K_causal_forecast_v1','L':'10L_robustness_v1'}[stage]/c
def depth_cache(c): return e/('10L_corrected_depth_cache_v1' if c in corrected else '10H_relative_depth_cache')/c
# 01: intake funnel
intake=js(r/'Phase10_Intake/inventory_summary.json'); initial=js(a/'summary.json')
F,ax=plot_setup((13,5.5)); ax.axis('off')
vals=[('420','camera files'),('105','front candidates'),('30','selected windows'),('1,500','2 Hz sampled frames'),('150','AI-reviewed frames')]
for k,(v,l) in enumerate(vals):
    x=.02+k*.2; ax.add_patch(Rectangle((x,.37),.18,.44,facecolor=['#e3f1fa','#e3f1fa','#e2f4f0','#e2f4f0','#fff2df'][k],edgecolor='none',transform=ax.transAxes)); ax.text(x+.09,.64,v,ha='center',fontsize=27,fontweight='bold',transform=ax.transAxes); ax.text(x+.09,.46,l,ha='center',fontsize=11,transform=ax.transAxes)
    if k<4: ax.annotate('',xy=(x+.2,.59),xytext=(x+.18,.59),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color=slate))
ax.text(.5,.16,'22 roadway windows   |   8 controls   |   3 provisional chronology groups   |   0 independently verified labels',ha='center',transform=ax.transAxes,fontsize=11,fontweight='bold')
fig(1,'intake_and_sample','From private footage to research windows','Four camera streams per timestamp were inventoried; only front-camera windows were selected here. Chronology groups are NOT verified independent drives. AI review is not human ground truth.',[r/'Phase10_Intake/inventory_summary.json',a/'summary.json'],F)
# 02 cohort coverage
F,ax=plot_setup(); cats=sorted(set(x['context_stratum'] for x in clips)); illum=sorted(set(x['illumination'] for x in clips)); xx=np.arange(len(cats)); bottom=np.zeros(len(cats))
for i,l in enumerate(illum):
    y=np.array([sum(x['context_stratum']==c and x['illumination']==l for x in clips) for c in cats]); ax.bar(xx,y,bottom=bottom,label=nice(l),color=[slate,orange,blue][i]); bottom+=y
for i,v in enumerate(bottom): ax.text(i,v+.25,f'{int(v)}',ha='center',fontweight='bold')
ax.set_xticks(xx,[nice(c) for c in cats]);ax.set_ylabel('selected windows');ax.legend(frameon=False);grid(ax)
fig(2,'condition_coverage','Condition coverage: selected windows','Coarse conditions were assigned from AI visual review of frozen raw thumbnails. These labels are provisional, not independently verified.',[a/'combined_blinded_conditions_ai.csv'],F)
# 03 actual footage sample
sel=['P10_001','P10_007','P10_020','P10_S003','P10_003','P10_019']
F,axs=plt.subplots(3,2,figsize=(16,12));F.subplots_adjust(top=.92,bottom=.10,left=.025,right=.975,hspace=.22,wspace=.035)
for ax,c in zip(axs.flat,sel): show(ax,overlay(c,3),f"{c} | {nice(clipmap[c]['coarse_scene'])} / {nice(clipmap[c]['illumination'])}")
fig(3,'scene_gallery','Six scene examples: actual camera and frozen V2 predictions','Each pair shows original frame at left and model overlay at right. Green = main drivable, orange = alternate, white = lane, yellow = tracked actor. Stage 10B–E outputs are preserved; later corrected experiments are separate.',[overlay(c,3) for c in sel],F)
# 04 per-window original GMC
F,ax=plot_setup((15,7));x=np.arange(len(clips)); y=[100*num(z['gmc_valid_rate']) for z in clips]; colors=[blue if z['context_stratum']=='roadway' else slate for z in clips]
ax.bar(x,y,color=colors);ax.set_ylim(0,108);ax.set_xticks(x,[z['clip_id'].replace('P10_','') for z in clips],rotation=60);ax.set_ylabel('accepted GMC transitions (%)');grid(ax);ax.legend(handles=[Rectangle((0,0),1,1,color=blue,label='roadway'),Rectangle((0,0),1,1,color=slate,label='control')],frameon=False)
fig(4,'original_gmc_by_clip','Original 2 Hz GMC acceptance by clip','Internal affine global-motion compensation (GMC) acceptance is not pose accuracy. High acceptance in stationary controls is not evidence of moving-road robustness.',[a/'combined_clip_summary_private.csv'],F)
clone(5,'roadway_gmc_cadence','10F | Roadway GMC cadence diagnostic','Gate acceptance comparison from the preserved matched roadway replay. Cadence is evaluated as an internal diagnostic, not metric localization accuracy.',f/'gmc_cadence_roadway.png')
for k,key,title in [(6,'high_consensus_accepted','High-consensus accepted correspondence'),(7,'low_consensus_rejected','Low-consensus rejected correspondence'),(8,'all_cadences_rejected','Failure case: all cadences rejected'),(9,'shorter_cadence_chain_recovery','Shorter-cadence chain recovery')]:
    clone(k,'gmc_'+key,'10F | '+title,'Actual driving-footage diagnostic case selected by the frozen 10F rules. Gate decisions are internal observability indicators, not ground-truth ego motion.',f/'case_plates'/f'{key}.png')
clone(10,'calibration_sensitivity','10G | Hypothetical camera/geometric sensitivity','Hypothetical ground-plane sensitivity under assumed camera parameters. No validated intrinsics, reference depth, or metric pose were available; do not use these hypotheses as calibrated distances.',e/'10G_calibration_feasibility_v1/hypothetical_ground_sensitivity.png')
# 11 exact actual raw + unscaled depth in matched frame
def exact_frames(c,inds):
    src=r/'Phase10_Intake'/clipmap[c]['relative_path']; cap=cv2.VideoCapture(str(src))
    requested=set(map(int,inds)); found={}; idx=0
    while requested and cap.isOpened():
        ok,frame=cap.read()
        if not ok: break
        if idx in requested:
            found[idx]=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB);requested.remove(idx)
        idx+=1
    cap.release()
    if requested: raise RuntimeError((c,requested))
    return found
F,axs=plt.subplots(3,2,figsize=(13,12));F.subplots_adjust(top=.92,bottom=.11,left=.05,right=.97,hspace=.23,wspace=.08)
srcs=[]
for row,c in enumerate(['P10_001','P10_007','P10_S005']):
    p=depth_cache(c)/'depth.npz'; srcs.append(p); z=np.load(p); ix=98; sf=int(z['source_frame'][ix]); raw=exact_frames(c,[sf])[sf]; d=z['depth_stride4'][ix]; valid=d[np.isfinite(d)]; vmin,vmax=np.percentile(valid,[5,95]);axs[row,0].imshow(raw);axs[row,0].set_title(f'{c}: source frame {sf}');axs[row,1].imshow(d,cmap='magma',vmin=vmin,vmax=vmax);axs[row,1].set_title('Relative model depth (per-frame 5–95% display scale)')
    for ax in axs[row]: ax.axis('off')
fig(11,'relative_depth_examples','10H | Raw frame paired with relative depth output','Exact sequentially decoded camera frames aligned to the cache. Colors show model-relative values, not meters; scales are per image, so colors cannot be compared metrically across clips.',srcs+[r/'Phase10_Intake'/clipmap[c]['relative_path'] for c in ['P10_001','P10_007','P10_S005']],F)
# 12 corrected depth correspondence evidence
sel=['P10_007','P10_S002']; F,axs=plt.subplots(2,1,figsize=(15,10));F.subplots_adjust(top=.92,bottom=.12,left=.03,right=.97,hspace=.15)
ps=[choose_stage('H',c)/'pair_096_100.png' for c in sel]
for ax,c,p in zip(axs,sel,ps): show(ax,p,c+' | corrected source-aligned correspondence')
fig(12,'corrected_depth_correspondences','10H | Relative temporal agreement: corrected examples','Sparse background/actor correspondences and relative-depth comparisons are visual diagnostic evidence. These examples use the corrected decoder-aligned runs for previously shifted clips.',ps,F)
clone(13,'relative_depth_cadence','10H | Relative temporal comparison at 2, 4 and 8 Hz','Corrected equal-clip medians. Temporal depth agreement/consistency is not metric depth accuracy; correspondence support and alignment eligibility matter.',corr/'H_summary/relative_temporal_cadence.png')
# 14 motion actual examples
sel=['P10_007','P10_S002']; F,axs=plt.subplots(2,1,figsize=(14,10));F.subplots_adjust(top=.92,bottom=.12,left=.03,right=.97,hspace=.15)
ps=[choose_stage('I',c)/'fixed_pair_012_016.png' for c in sel]
for ax,c,p in zip(axs,sel,ps): show(ax,p,c+' | corrected motion diagnostic')
fig(14,'motion_correspondence_examples','10I | Matched motion evidence on actual frames','Correspondences and internal model gates under unvalidated camera hypotheses. No metric translation, rotation accuracy, or synchronized ego-pose reference is claimed.',ps,F)
clone(15,'matched_motion_gates','10I | Affine and essential-matrix gate comparison','Corrected same-endpoint cadence comparisons. Gates and residuals evaluate observable consistency only; hypothetical fields of view cannot validate camera motion.',corr/'I_summary/matched_motion_gates.png')
# 16 actual trajectory visual for same clip: past centers, local IDs
c='P10_015'; p=choose_stage('J',c)/'tracks.csv'; rr=rd(p); variant='classical_D2_M0'; chosen=[z for z in rr if z['variant']==variant]; frames=sorted({int(z['source_frame']) for z in chosen}); sf=frames[len(frames)//2]; current=[z for z in chosen if int(z['source_frame'])==sf]; raw=exact_frames(c,[sf])[sf]
F,ax=plt.subplots(figsize=(13,8));F.subplots_adjust(top=.9,bottom=.13,left=.03,right=.97);ax.imshow(raw)
for k,z in enumerate(sorted(current,key=lambda z:-num(z['confidence']))[:12]):
    col=plt.cm.tab20(k%20); x1,y1,x2,y2=[num(z[q]) for q in ('x1','y1','x2','y2')];ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor=col,linewidth=2)); ax.text(x1,y1-7,'ID '+z['track_id'],color='white',fontsize=9,bbox=dict(facecolor=col,alpha=.9,pad=1,edgecolor='none'))
    hist=sorted((q for q in chosen if q['track_id']==z['track_id'] and 0<=num(z['elapsed_s'])-num(q['elapsed_s'])<=2.1),key=lambda q:num(q['elapsed_s'])); xy=np.array([[(num(q['x1'])+num(q['x2']))/2,(num(q['y1'])+num(q['y2']))/2] for q in hist])
    if len(xy)>1: ax.plot(xy[:,0],xy[:,1],'-o',color=col,linewidth=2,markersize=3)
ax.set_title(f'{c} | source frame {sf} | {variant} | {len(current)} emitted tracks',loc='left');ax.axis('off')
fig(16,'local_track_history','10J | Local track IDs and past image-space centers','Actual current-frame boxes and up to ~2 s of past detector center locations overlaid in pixel coordinates. Lines are not metric trajectories; IDs are local tracker outputs, not independently verified identities.',[p,r/'Phase10_Intake'/clipmap[c]['relative_path']],F)
clone(17,'tracker_common_endpoint_proxies','10J | Tracker common-endpoint comparison','Corrected tracking comparison based on emitted detections and detector-link ID-continuity proxies. No human identities or tracking ground truth were available.',corr/'J_summary/common_endpoint_proxies.png')
# 18 dynamic forecast examples from same exact anchor image; choose best/worst CV among moving matched anchors
p=choose_stage('K',c)/'forecasts.csv'; pz=choose_stage('K',c)/'forecast_paths.npz'; pred=rd(p); z=np.load(pz)
jdet=rd(e/'10J_perception_cache'/c/'detections.csv'); det={(int(q['sample_idx']),int(q['detection_id'])):q for q in jdet}
# K source code defines anchor_idx as the dense 8 Hz sample index (2 Hz anchors are index % 4 == 0).
dz=np.load(depth_cache(c)/'depth.npz'); full_idx=np.flatnonzero(dz['original_2hz']); source_frames=dz['source_frame']
eligible=[q for q in pred if q['variant']==variant and q['hops']=='4' and q['joint_eligible']=='1' and num(q['target_movement_px'])>=25 and math.isfinite(num(q['CV_abs_error_px'])) and int(q['anchor_idx']) in full_idx and (int(q['anchor_idx']),int(q['anchor_det'])) in det]
eligible.sort(key=lambda q:num(q['CV_abs_error_px']))
assert eligible, 'No eligible forecast examples'
cases=[eligible[len(eligible)//10],eligible[9*len(eligible)//10]]
F,axs=plt.subplots(1,2,figsize=(16,7));F.subplots_adjust(top=.85,bottom=.19,left=.025,right=.975,wspace=.08)
for ax,q,kind in zip(axs,cases,['lower residual example','higher residual example']):
    dense=int(q['anchor_idx']); sf=int(source_frames[dense]); assert sf==int(det[(dense,int(q['anchor_det']))]['source_frame']); raw=exact_frames(c,[sf])[sf]; ax.imshow(raw)
    row=int(q['array_row']); b=z['predicted_boxes'][row]; targ=z['target_boxes'][row]; methods=z['methods'].tolist(); colors=[teal,orange,red]
    d=det.get((dense,int(q['anchor_det'])))
    if d:
        x1,y1,x2,y2=[num(d[k]) for k in ('x1','y1','x2','y2')]; ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor='white',linewidth=2))
    center=lambda v: (v[...,:2]+v[...,2:])/2
    for m,col in zip(range(3),colors):
        xy=center(b[m]); ax.plot(xy[:,0],xy[:,1],'-o',color=col,linewidth=2,markersize=4,label=methods[m])
    xy=center(targ);ax.plot(xy[:,0],xy[:,1],'--x',color='#00E5FF',linewidth=2.5,markersize=6,label='future detector')
    ax.set_title(f"{kind}\n{c} | frame {sf} | horizon {num(q['actual_dt_s']):.2f} s\nCV residual {num(q['CV_abs_error_px']):.1f} px",fontsize=12);ax.axis('off');ax.legend(loc='lower left',fontsize=9,framealpha=.85)
fig(18,'forecast_actual_frame_examples','10K | Forecast agreement: lower vs higher residual','Predicted and subsequent detector-box center positions are drawn in common image coordinates on the anchor frame. Future observations are detector proxies, not ground truth; examples selected near the 10th and 90th percentile CV residual among eligible moving anchors in P10_015.',[p,pz,depth_cache(c)/'depth.npz',e/'10J_perception_cache'/c/'detections.csv'],F)
clone(19,'causal_forecast_agreement','10K | Forecast residuals versus horizon','Corrected forecast comparisons on jointly eligible anchors: constant position, constant velocity, and Kalman. Agreement with future detector boxes is a proxy rather than verified actor motion.',corr/'K_summary/forecast_agreement.png')
clone(20,'controlled_robustness','10L | Detector retention under perturbations','Corrected comparison relative to clean detector outputs; retention is not detection recall because no independent annotations exist.',corr/'L_summary/detector_retention.png')
# 21 corrected alignment counts
p=e/'10L_decoder_alignment_v1/clip_alignment_summary.csv'; rows=rd(p); F,ax=plot_setup((14,7)); x=np.arange(len(rows)); mis=np.array([int(q['mismatch']) for q in rows]); ax.bar(x,mis,color=[red if z else slate for z in mis]);ax.set_xticks(x,[q['clip_id'].replace('P10_','') for q in rows],rotation=60);ax.set_ylabel('original sampled frames with unequal pixels');grid(ax)
for i,m in enumerate(mis):
    if m: ax.text(i,m+3,str(m),ha='center',fontweight='bold',color=red)
fig(21,'decoder_alignment_audit','10L | Four clips required decoder alignment correction','Original decoder comparison identifies affected clips; the exact sequential cache and linked analyses were subsequently corrected. Earlier artifacts were preserved but are not used for corrected H–N statistics.',[p,corr/'clip_stage_provenance.csv'],F)
clone(22,'component_propagation','10N | Source-aligned component propagation','Matched corrected analysis of depth alignment, motion, tracking, and future-detector agreement. This is component-level evidence, not an end-to-end road-readiness or world-model benchmark.',n/'matched_component_propagation.png')
# 23 paired comparison table, exact provenance and eligibility
p=n/'cohort_forecast_propagation.csv'; rows=rd(p); F,axs=plt.subplots(1,2,figsize=(14,6));F.subplots_adjust(top=.85,bottom=.22,left=.075,right=.97,wspace=.32)
for ax,cohort in zip(axs,sorted(set(z['cohort'] for z in rows))):
    zz=[z for z in rows if z['cohort']==cohort and z['contrast']=='motion_on']; xx=np.arange(len(zz)); b=[int(z['base_joint']) for z in zz]; h=[int(z['comparison_joint']) for z in zz]
    ax.bar(xx-.18,b,.36,label='motion off',color=slate);ax.bar(xx+.18,h,.36,label='motion on',color=teal);ax.set_xticks(xx,[f"{int(z['hops'])*.5:g} s" for z in zz]);ax.set_title('Primary cohort' if 'Research_Run' in cohort else 'Supplement cohort');ax.set_ylabel('joint-eligible anchors (count)');grid(ax);ax.legend(frameon=False)
fig(23,'forecast_eligibility','10N | Motion-on vs motion-off forecast support','Counts compare joint-eligible anchors by horizon and cohort. More eligible anchors need not imply better accuracy; residual comparisons must use matched eligible pairs.',[p],F)
# 24 scientific boundary
F,ax=plot_setup((13,6));ax.axis('off');boxes=[(.04,.57,'What is measured','#e1f1f9',['30 private camera windows','Source-aligned detector comparisons','Sparse relative-depth agreement','Local tracking and forecast proxies']),(.52,.57,'What still needs evidence','#fff0dd',['Calibrated camera and metric reference','Synchronized ego ground truth','Independent human boxes / identities / masks','Unseen whole-drive evaluation'])]
for x,y,t,col,ls in boxes:
    ax.add_patch(Rectangle((x,.19),.44,.73,transform=ax.transAxes,facecolor=col,edgecolor='none'));ax.text(x+.025,.84,t,transform=ax.transAxes,fontsize=18,fontweight='bold')
    for j,l in enumerate(ls):ax.text(x+.035,.71-.12*j,'• '+l,transform=ax.transAxes,fontsize=13)
ax.text(.5,.06,'TECHNICALLY COMPLETE  •  NO SCIENTIFIC PROMOTION',transform=ax.transAxes,ha='center',fontweight='bold',color=red,fontsize=12)
fig(24,'scientific_boundary','Research conclusion and remaining validation gap','No claim of road readiness, true 3D localization, safety performance, or ground-truth forecasting accuracy. The blinded benchmark package is prepared but independent labels are unavailable.',[e/'status.json',e/'stage_status.json',n/'scientific_claim_boundaries.csv'],F)
# 25–54: one figure per selected window with three frozen review frames
for i,z in enumerate(clips,25):
    c=z['clip_id']; ps=[overlay(c,j) for j in (1,3,5)];F,axs=plt.subplots(3,1,figsize=(11.5,17));F.subplots_adjust(top=.90,bottom=.075,left=.04,right=.96,hspace=.18)
    F.text(.045,.945,f"{nice(z['coarse_scene'])} • {nice(z['illumination'])} • {nice(z['context_stratum'])} | mean detections {num(z['mean_detections']):.2f}/frame • original GMC acceptance {100*num(z['gmc_valid_rate']):.1f}%",fontsize=11)
    for ax,j,p in zip(axs,(1,3,5),ps):
        q=review[f'{c}_R{j}'];show(ax,p,f"{num(q['nominal_source_s']):.2f} s source time | {q['det_count']} detections | {q['DS_Track_A_count']} DS tracks | GMC: {nice(q['gmc_reason'])}")
    fig(i,f'clip_{c}',f'{c} | Three actual camera moments',f"Preserved Stage 10B–E frozen model predictions (not independent labels). AI-described challenge: {nice(z['visual_challenge'])}. Original metrics are confined to this initial run; corrected 10H–N analysis is reported separately. Private review; not automatically publication-redacted.",ps+[a/'combined_frame_diagnostics.csv',a/'combined_clip_summary_private.csv'],F)
# Provenance and index; no input changes
with (out/'figure_manifest.csv').open('w',newline='',encoding='utf-8') as h:
    w=csv.DictWriter(h,fieldnames=records[0]);w.writeheader();w.writerows(records)
(out/'README.md').write_text('# DriveScene V2 Phase 10 — Review figures\n\nPrivate engineering review, generated from frozen actual footage and verified corrected evidence. No independent truth or metric calibration. Figures 1–24 are core; 25–54 are a clip-by-clip atlas. Figure captions and exact source paths are in figure_manifest.csv. Do not publish without privacy review. No blind annotation package was opened or altered.\n\n'+'\n'.join(f"{z['figure']:02d}. **{z['title']}** — {z['filename']}  \n    {z['interpretation']}" for z in records)+'\n',encoding='utf-8')
# Contact sheets only for navigational discovery (full PNGs are the review images)
for group,subset in [('core',records[:24]),('clip_atlas',records[24:])]:
    tilew,tileh=470,330; cols=4; rows=(len(subset)+cols-1)//cols; mosaic=Image.new('RGB',(cols*tilew,rows*tileh),'#e9eef2');d=ImageDraw.Draw(mosaic)
    for k,z in enumerate(subset):
        im=Image.open(out/z['filename']).convert('RGB');im.thumbnail((tilew-16,tileh-28));x=(k%cols)*tilew;y=(k//cols)*tileh;mosaic.paste(im,(x+(tilew-im.width)//2,y+6));d.text((x+9,y+tileh-18),f"{z['figure']:02d} {z['filename'].split('_',2)[2][:-4][:48]}",fill='#152b3c')
    mosaic.save(out/f'INDEX_{group}.png')
shutil.copy2(Path(__file__),out/'generate_phase10_review_figures.py')
print(f'Finished {len(records)} numbered figures in {out}',flush=True)
