"""DriveScene Phase 10 document-ready individual PNG atlas. No inference or raw-data modification."""
import os
os.environ.update(OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
from pathlib import Path
import csv, hashlib, json, html, shutil, re, time, traceback
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch
from PIL import Image
D=Path('/mnt/c/Users/Michael/Downloads')
B=D/'DriveScene_Phase10_Footage'
OLD=D/'DriveScene_Phase10_Review_Graphics_20261218'
O=D/'DriveScene_Phase10_Final_Figure_Atlas_20261218_v3'
assert O.is_dir() and not (O/'figure_manifest.csv').exists()
T0=time.monotonic()
BLUE='#2563a6'; ORANGE='#c65f23'; GREEN='#278475'; GRAY='#718096'; DARK='#18314d'; RED='#ac3d45'
COL=[BLUE,GREEN,ORANGE,GRAY,'#7557a8',RED,'#537e9d','#8c7555']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.titlesize':15,'axes.labelsize':12,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'white','axes.facecolor':'white','axes.labelcolor':DARK,'xtick.color':DARK,'ytick.color':DARK,'text.color':DARK,'legend.frameon':False,'savefig.facecolor':'white'})
rows=[]; issues=[]; seen={}; groups={}
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def rel(p):
    try:return str(p.relative_to(D))
    except ValueError:return str(p)
def srcs(paths):return '; '.join(rel(p) for p in paths)
def src_hash(paths):return '; '.join(sha(p) for p in paths)
_hashes={}
def cachedhash(p):
    if p not in _hashes:_hashes[p]=sha(p)
    return _hashes[p]
def slug(s):return re.sub(r'[^a-z0-9]+','_',s.lower()).strip('_')[:100]
def progress(stage):
    data=dict(status='RUNNING',stage=stage,figures=len(rows),groups=groups,elapsed_s=round(time.monotonic()-T0,1))
    (O/'progress.json').write_text(json.dumps(data,indent=2)+'\n')
    print(stage,len(rows),flush=True)
def nextpath(cat,name):
    folder=O/cat;folder.mkdir(exist_ok=True)
    return folder/f'{len(rows)+1:03d}_{slug(name)}.png'
def register(p,cat,title,kind,paths,lim):
    with Image.open(p) as im:
        im.verify()
    with Image.open(p) as im:w,h=im.size
    hsh=sha(p)
    assert (w>=160 and h>=120) if kind=='preserved_png' else (w>=1000 and h>=600),(p,w,h)
    if hsh in seen:raise AssertionError(f'duplicate image {p}, {seen[hsh]}')
    seen[hsh]=str(p.relative_to(O))
    rows.append(dict(id=len(rows)+1,section=cat,title=title,file=str(p.relative_to(O)),kind=kind,width=w,height=h,bytes=p.stat().st_size,sha256=hsh,source=srcs(paths),source_sha256='; '.join(cachedhash(x) for x in paths),interpretation=lim))
    groups[cat]=groups.get(cat,0)+1
def save(fig,cat,title,paths,lim,kind='generated_plot',top=.85):
    path=nextpath(cat,title)
    fig.suptitle(title,fontsize=17,fontweight='bold',x=.08,ha='left',y=.98)
    fig.text(.08,.025,lim,fontsize=9.2,color='#526475',ha='left',wrap=True)
    fig.subplots_adjust(left=.12,right=.95,top=top,bottom=.21)
    fig.savefig(path,dpi=165)
    plt.close(fig)
    register(path,cat,title,kind,paths,lim)
def copy(cat,title,p,lim='Archived visualization; original interpretation and scope retained.'):
    if cachedhash(p) in seen:return
    dest=nextpath(cat,title);shutil.copyfile(p,dest)
    register(dest,cat,title,'preserved_png',[p],lim)
def csvread(*parts):
    p=B.joinpath(*parts);return p,pd.read_csv(p)
def bars(cat,title,labels,values,unit,p,lim,color=BLUE,zero=True,ref=None):
    f,a=plt.subplots(figsize=(10.4,max(4.3,.34*len(labels)+2.7)))
    y=np.arange(len(labels));v=np.array(values,dtype=float)
    a.barh(y,v,color=color if isinstance(color,str) else color,alpha=.93,height=.62);a.set_yticks(y,labels);a.invert_yaxis();a.set_xlabel(unit);a.grid(axis='x',alpha=.18);a.set_axisbelow(True)
    if zero and np.nanmin(v)>=0:a.set_xlim(left=0)
    if ref is not None:a.axvline(ref,color=RED,ls='--',lw=1.6,label='Frozen criterion');a.legend(loc='lower right')
    a.margins(x=.15)
    for i,x in enumerate(v):
        a.annotate(f'{x:,.2f}' if abs(x)<100 else f'{x:,.1f}',(x,i),xytext=(5 if x>=0 else -5,0),textcoords='offset points',va='center',ha='left' if x>=0 else 'right',fontsize=10)
    f.subplots_adjust(left=.29)
    path=nextpath(cat,title);f.suptitle(title,x=.06,y=.97,ha='left',fontsize=16,fontweight='bold')
    f.text(.06,.025,lim,fontsize=9.2,color='#526475',wrap=True)
    f.subplots_adjust(left=.28,right=.91,top=.85,bottom=.18)
    f.savefig(path,dpi=165);plt.close(f);register(path,cat,title,'generated_plot',[p],lim)
def grouped(cat,title,labels,series,unit,p,lim):
    f,a=plt.subplots(figsize=(11.7,5.4));x=np.arange(len(labels));w=.78/len(series)
    for i,(n,v) in enumerate(series.items()):
        a.bar(x+(i-(len(series)-1)/2)*w,v,w,label=n,color=COL[i%len(COL)])
    a.set_xticks(x,labels,rotation=22 if len(labels)>5 else 0,ha='right' if len(labels)>5 else 'center');a.set_ylabel(unit);a.grid(axis='y',alpha=.18);a.set_axisbelow(True);a.legend(ncol=min(3,len(series)),loc='lower center',bbox_to_anchor=(.5,1.025),fontsize=9)
    save(f,cat,title,[p],lim,top=.72)
def line(cat,title,df,x,y,series,p,lim,xlab,ylab,logx=False):
    f,a=plt.subplots(figsize=(10.8,5.4))
    for i,(n,s) in enumerate(df.groupby(series,sort=False)):
        s=s.sort_values(x);a.plot(s[x],s[y],marker='o',label=str(n),color=COL[i%len(COL)],lw=2)
    if logx:
        a.set_xscale('log',base=2);xx=sorted(df[x].unique());a.set_xticks(xx,[str(z).rstrip('0').rstrip('.') if '.' in str(z) else str(z) for z in xx])
    a.set_xlabel(xlab);a.set_ylabel(ylab);a.grid(alpha=.2);a.legend(ncol=min(4,df[series].nunique()),loc='lower center',bbox_to_anchor=(.5,1.02),fontsize=9)
    save(f,cat,title,[p],lim,top=.72)
def ecdf(cat,title,df,cols,unit,p,lim):
    f,a=plt.subplots(figsize=(10.4,5.4))
    for i,(name,col) in enumerate(cols.items()):
        v=np.sort(pd.to_numeric(df[col],errors='coerce').dropna().to_numpy());assert len(v)>0
        a.plot(v,np.arange(1,len(v)+1)/len(v),label=name,color=COL[i%len(COL)],lw=2)
    a.set_xscale('symlog',linthresh=1);a.set_xlabel(unit+' (symlog axis)');a.set_ylabel('Cumulative fraction');a.grid(alpha=.2);a.legend(loc='lower right')
    save(f,cat,title,[p],lim)
def hist(cat,title,vals,unit,p,lim):
    f,a=plt.subplots(figsize=(10,5.2));v=pd.to_numeric(pd.Series(vals),errors='coerce').dropna()
    a.hist(v,bins=28,color=BLUE,edgecolor='white');a.set_xlabel(unit);a.set_ylabel('Count');a.grid(axis='y',alpha=.2)
    save(f,cat,title,[p],lim)
def diagram(title,steps,sub,lim):
    cat='01_Concepts_and_Roadmap';f,a=plt.subplots(figsize=(11,5.3));a.set_xlim(0,1);a.set_ylim(0,1);a.axis('off')
    N=len(steps);xs=np.linspace(.13,.87,N);w=min(.18,.82/N)
    for i,(h,b) in enumerate(steps):
        x=xs[i];a.add_patch(FancyBboxPatch((x-w/2,.36),w,.29,boxstyle='round,pad=.02,rounding_size=.015',fc='#e8f0f8' if i%2==0 else '#e8f4f1',ec=BLUE,lw=1.5))
        a.text(x,.56,h,ha='center',va='center',fontweight='bold',fontsize=10.3,wrap=True)
        a.text(x,.435,b,ha='center',va='center',fontsize=9,wrap=True)
        if i<N-1:a.annotate('',(xs[i+1]-w/2-.02,.50),(x+w/2+.02,.50),arrowprops={'arrowstyle':'->','lw':1.8,'color':GRAY})
    a.text(.5,.15,sub,ha='center',va='center',fontsize=11,wrap=True)
    save(f,cat,title,[B/'Phase10_FinalClosure_20261218'/'phase10_final_closure_plan.md'],lim,'generated_diagram')
def concepts():
    diagram('Phase 10 roadmap — original to final closure',[('10A–F','Pilot +\nreview'),('10G–N','Geometry +\ntemporal study'),('Scale-up','73 dev\nclips'),('Closure A–C','Truth, forecast,\ncost')],'Original historical letters and final workstreams are distinct.','Conceptual roadmap; no claim of independent Tesla validation.')
    diagram('Perception to forecasting pipeline',[('Frames','Decoded PTS'),('Perception','Boxes, masks,\nrelative depth'),('Association','Track state\nand identity'),('Forecast','Past-only\nfuture path')],'Every downstream estimate inherits upstream measurement uncertainty.','Conceptual signal-flow diagram; not a measured accuracy result.')
    diagram('Independent reference vs detector proxy',[('Image','Same frame'),('Detector','Pseudo-reference\nboxes'),('Tracker','Predicted boxes'),('Independent','Projected\nannotation')],'Tracker–detector agreement can remain high when both miss the same actor.','Conceptual comparison. Independent Tesla labels remain unavailable.')
    diagram('Causal coordinate restoration',[('History','Prior centers'),('Warp','Map to anchor\nimage'),('Estimate','Robust median\nslope'),('Restore','Past camera\nvelocity')],'Only transforms available at or before the anchor are permitted.','Conceptual algorithm schematic; not motion ground truth.')
    diagram('Frozen model selection protocol',[('Train','Fit models'),('Development','Select once'),('Freeze','Hash config'),('Confirmation','Evaluate once')],'Previously inspected historical confirmation is not a new untouched test set.','Conceptual study design; no tune-on-confirmation.')
    diagram('Validation and promotion gate',[('Evidence','Frozen inputs'),('Replay','Exact checks'),('Criterion','Predetermined\nthreshold'),('Decision','Promote or\nno promotion')],'Negative results remain valid evidence; blocked labels are not silently replaced.','Conceptual workflow. All closure candidates retain NO_PROMOTION.')
    cat='01_Concepts_and_Roadmap';p=B/'Phase10_FinalClosure_20261218'/'phase10_final_closure_plan.md'
    f,a=plt.subplots(figsize=(10,5.5));a.set_xlim(-.1,10.3);a.set_ylim(-.4,5);a.axis('off')
    for y,rate,mark in [(3.7,8,np.arange(0,9)),(2.7,6,[0,1,2,4,5,6,8]),(1.7,4,[0,2,4,6,8]),(.7,'adaptive',[0,2,3,4,6,7,8])]:
        a.text(-.02,y,str(rate)+' Hz' if isinstance(rate,int) else rate,ha='left',va='center',fontweight='bold')
        a.scatter(np.arange(9)+1.25,[y]*9,facecolors='white',edgecolors=GRAY,s=75)
        a.scatter(np.array(mark)+1.25,[y]*len(mark),color=BLUE,s=75)
    a.text(5.25,4.5,'8 Hz state timeline — filled dot = detector update',ha='center',fontweight='bold')
    a.text(5.25,-.1,'Hollow dots still predict track state; adaptive schedule is illustrative.',ha='center')
    save(f,cat,'Detection cadence is not prediction cadence',[p],'Illustrative schedule; actual detector counts are measured separately.','generated_diagram')
    f,a=plt.subplots(figsize=(10,5.5));a.set_xlim(0,10);a.set_ylim(0,6);a.set_aspect('equal');a.axis('off')
    a.add_patch(Rectangle((2,1.5),3.5,3,fill=False,ec=BLUE,lw=2.5));a.add_patch(Rectangle((3.8,2.5),3.5,2.5,fill=False,ec=ORANGE,lw=2.5));a.add_patch(Rectangle((3.8,2.5),1.7,2,fc='#b3d8cc',alpha=.65,ec='none'))
    a.text(2.05,1.2,'Reference box',color=BLUE);a.text(5.1,5.2,'Prediction box',color=ORANGE);a.text(4.65,3.5,'Overlap',ha='center');a.text(5,.25,'IoU = intersection area / union area',ha='center',fontsize=14,fontweight='bold')
    save(f,cat,'Bounding-box intersection over union',[p],'Illustrative rectangles; true references and detector proxies are distinct.','generated_diagram')
    f,a=plt.subplots(figsize=(10,5.5));gt=np.array([[0,0],[1,0.4],[2,1.1],[3,1.8],[4,2.5]]);pred=np.array([[0,0],[1,.1],[2,.35],[3,.7],[4,1.0]])
    a.plot(gt[:,0],gt[:,1],'-o',color=GREEN,label='Future reference');a.plot(pred[:,0],pred[:,1],'-o',color=BLUE,label='Forecast')
    for j in range(1,len(gt)):a.plot([gt[j,0],pred[j,0]],[gt[j,1],pred[j,1]],'--',color=GRAY,lw=1.5)
    a.annotate('FDE = last error',xy=(4,1.75),xytext=(2.5,2.8),arrowprops={'arrowstyle':'->'},fontsize=11);a.set_xlabel('Future step (illustrative)');a.set_ylabel('Position (arbitrary units)');a.legend();a.grid(alpha=.2)
    save(f,cat,'ADE versus FDE',[p],'Illustrative trajectories: ADE averages pointwise distances; FDE is the final distance.','generated_diagram')
    f,a=plt.subplots(figsize=(10,5.5));a.set_xlim(-3,8);a.set_ylim(-3,4);a.set_aspect('equal');a.axhline(0,color=GRAY,alpha=.5);a.axvline(0,color=GRAY,alpha=.5)
    a.add_patch(Circle((2,0),2.1,fc='#dbe9f6',ec=BLUE,alpha=.6));a.scatter([2],[0],color=BLUE,label='Predicted center');a.scatter([3],[1],color=GREEN,label='Accepted measurement');a.scatter([6],[2],color=RED,label='Rejected measurement');a.annotate('',(3,1),(2,0),arrowprops={'arrowstyle':'->','color':GREEN,'lw':2});a.legend(loc='upper left');a.set_xlabel('Image x / metric x (illustrative)');a.set_ylabel('Image y / metric y')
    save(f,cat,'Kalman association and uncertainty gate',[p],'Illustrative circular gate; the real tracker uses its configured association rules.','generated_diagram')
    f,a=plt.subplots(figsize=(10,5.5));a.set_xlim(0,10);a.set_ylim(0,6);a.axis('off')
    for x,y,lab in [(2,3,'Camera A'),(8,3,'Camera B')]:
        a.add_patch(Rectangle((x-.5,y-.3),1,.6,fc='#e8f0f8',ec=BLUE));a.text(x,y-.65,lab,ha='center')
    for x,y in [(4,5),(6,5),(5,1)]:
        a.add_patch(Circle((x,y),.23,fc=GREEN));a.plot([2,x],[3,y],color=GRAY,alpha=.55);a.plot([8,x],[3,y],color=GRAY,alpha=.55)
    a.text(5,.15,'Image observation alone does not determine metric depth / camera pose.',ha='center',fontweight='bold')
    save(f,cat,'Projection ambiguity and calibration',[p],'Illustrative geometry, not Tesla calibration or stereo reconstruction.','generated_diagram')
    f,a=plt.subplots(figsize=(11,5.8));a.set_xlim(0,11);a.set_ylim(0,6);a.axis('off')
    a.add_patch(Rectangle((.45,1),4.2,3.8,fill=False,ec=GRAY,lw=2));a.add_patch(Rectangle((6.35,1),4.2,3.8,fill=False,ec=GRAY,lw=2))
    xy=np.array([[1,1.6],[1.5,3.8],[2.3,2.8],[3.4,4.2],[3.5,1.7],[4,3]])
    delta=np.array([5.9,.35]);new=xy+delta;new[-1]=[7.2,4.4]
    for j,(u,v) in enumerate(zip(xy,new)):
        c=RED if j==len(xy)-1 else GREEN;a.plot([u[0],v[0]],[u[1],v[1]],ls='--',lw=1.7,color=c,alpha=.85);a.scatter([u[0],v[0]],[u[1],v[1]],s=65,color=c,zorder=3)
    a.text(2.5,5.1,'Previous image',ha='center',fontweight='bold');a.text(8.4,5.1,'Current image',ha='center',fontweight='bold');a.text(5.5,.5,'Green: consistent correspondences  •  Red: outlier',ha='center')
    save(f,cat,'Feature correspondence and RANSAC outliers',[p],'Illustrative point matches; RANSAC rejects inconsistent hypotheses, not independent camera pose truth.','generated_diagram')
    f,a=plt.subplots(figsize=(11,5.5));x=np.arange(7);y=np.array([0,1,2,3,4,8,6]);a.scatter(x,y,color=BLUE,s=70,label='Observed centers')
    slope=np.polyfit(x,y,1);a.plot(x,np.polyval(slope,x),color=ORANGE,label='Least-squares slope',lw=2)
    slopes=[(y[j]-y[i])/(j-i) for i in range(len(x)) for j in range(i+1,len(x))];v=np.median(slopes);a.plot(x,y[-1]+v*(x-x[-1]),color=GREEN,label='Median pairwise slope, anchored',lw=2)
    a.set_xlabel('Historical sample index');a.set_ylabel('Image center (arbitrary units)');a.grid(alpha=.2);a.legend()
    save(f,cat,'Robust motion estimation versus least squares',[p],'Illustrative history with an outlier; schematic estimator comparison, not measured Phase 10 errors.','generated_diagram')
    diagram('Lucas–Kanade, ORB and SIFT comparison',[('LK','Track local\nimage patch'),('ORB','Binary feature\nmatching'),('SIFT','Scale-space\nfeatures'),('RANSAC','Common transform\nacceptance')],'Compare coverage and held-out residual on the same endpoint pairs.','Conceptual algorithm overview; held-out LK support can favor LK.')
    copy('01_Concepts_and_Roadmap','World space versus image space prediction',OLD/'world_space_vs_image_space_prediction.png','Existing explanatory geometry diagram; schematic, not a metric Tesla calibration.')
    progress('concepts')
def base():
    cat='02_Intake_and_Original_Pilot';p,d=csvread('Phase10_Intake','all_camera_inventory_private.csv')
    z=d.groupby('camera').size();bars(cat,'Archive inventory by camera',z.index,z.values,'Video files',p,'All-camera archive inventory; not all cameras run through every model.')
    z=d.groupby('camera').bytes.sum()/1e9;bars(cat,'Archived bytes by camera',z.index,z.values,'Decimal GB',p,'Bytes from archived manifest; data quantity is not independent sample count.')
    z=d.groupby('provisional_drive_group').candidate_id.nunique();bars(cat,'Chronology groups and candidate clips',z.index,z.values,'Unique candidate IDs',p,'Provisional drive groups, not independently verified drives.')
    p,d=csvread('Phase10_10B_E_Evidence','condition_coverage.csv');z=d.groupby('illumination').clips.sum();bars(cat,'Pilot clips by illumination',z.index,z.values,'Clips',p,'Coarse AI-reviewed conditions, not independently annotated categories.')
    z=d.groupby('stratum').sampled_frames.sum();bars(cat,'Pilot sample frames by context',z.index,z.values,'Sampled frames',p,'Pilot windows only; repeated and correlated frames.')
    p,d=csvread('Phase10_10B_E_Evidence','combined_clip_summary_private.csv')
    for title,col,unit,scale in [('Pilot detector counts','mean_detections','Average detections per frame',1),('Pilot GMC accepted fraction','gmc_valid_rate','Accepted transitions (%)',100),('Pilot predicted lane occupancy','class2_mean_fraction','Predicted fraction (%)',100),('Pilot lane warp agreement','class2_mean_warp_iou','Warp IoU',1)]:
        q=d[['clip_id',col]].dropna();bars(cat,title,q.clip_id,q[col]*scale,unit,p,'Per-clip pilot proxy; model output, not independently verified truth.')
    p,d=csvread('Phase10_10F_Evidence','cadence_summary.csv');q=d[d.group=='all'];grouped(cat,'Pilot motion step versus complete-chain acceptance',q.nominal_hz.astype(str),{'Individual step':100*q.step_acceptance,'Full interval chain':100*q.interval_chain_acceptance},'Acceptance (%)',p,'Matched pilot intervals; eligibility/acceptance is not motion accuracy.')
    for p in sorted(OLD.glob('Figure_*.png')):
        if int(p.name.split('_')[1])<=24:copy('03_Original_Core_Figures',p.stem.replace('_',' '),p,'Existing original review figure; archived scope. May contain multiple related panels.')
    for p in sorted((OLD/'Mobile_Demos').glob('*.png')):copy('04_Individual_Original_Demos',p.stem.replace('_',' '),p,'Original local footage demonstration; model outputs are not ground truth.')
    progress('original_core')
def expanded():
    cat='03B_Expanded_10G_to_10N'
    p,d=csvread('Phase10_Expanded_Evidence','10G_calibration_feasibility_v1','timebase_by_cohort.csv')
    bars(cat,'10G camera timebase deviation',d.cohort.str.replace('Phase10_Research_','',regex=False),d.max_abs_elapsed_deviation_s,'Maximum absolute elapsed deviation (s)',p,'Retained container-time audit; frame index alone can misrepresent actual elapsed time.')
    p,d=csvread('Phase10_Expanded_Evidence','10G_calibration_feasibility_v1','hypothetical_ground_summary.csv')
    f,a=plt.subplots(figsize=(10,5.3))
    a.plot(d.image_row_fraction,d.median_distance_over_H,marker='o',color=BLUE,label='Median hypothetical distance / camera height')
    a.fill_between(d.image_row_fraction.to_numpy(dtype=float),d.min_distance_over_H.to_numpy(dtype=float),d.max_distance_over_H.to_numpy(dtype=float),color=BLUE,alpha=.18,label='Min–max valid scenarios')
    a.set_yscale('log');a.set_xlabel('Normalized image row');a.set_ylabel('Distance / assumed camera height (log)');a.legend();a.grid(alpha=.2)
    save(f,cat,'10G ground-plane sensitivity to hypothetical geometry',[p],'Hypothetical camera model only; no verified Tesla metric calibration.')
    p,d=csvread('Phase10_Expanded_Evidence','10H_relative_temporal_v1','cohort_equal_clip_summary.csv')
    for group in ['background','actor']:
        for mode in ['raw','aligned']:
            line(cat,f'10H {group} relative-depth {mode} temporal error',d,'rate',f'{group}_{mode}_mae_equal_clip_median','cohort',p,'Equal-clip median relative-depth consistency; normalized values, not metric depth error.','Nominal rate (Hz)','Relative-depth temporal MAE')
    p,d=csvread('Phase10_Expanded_Evidence','10I_motion_v1_iofix','cohort_motion_summary.csv')
    q=d[d.cohort=='Phase10_Research_Run_v1'].copy();q['gate_pct']=100*q.essential_gate/q.matched_correspondence_steps
    line(cat,'10I essential motion sensitivity to hypothetical FOV',q,'rate','gate_pct','hfov_hypothesis',p,'Original pilot cohort; fraction passing essential gate assumes hypothetical field of view.','Nominal rate (Hz)','Accepted correspondence steps (%)')
    p,d=csvread('Phase10_Expanded_Evidence','10J_tracking_v1','cohort_variant_summary.csv')
    q=d[(d.cohort=='Phase10_Research_Run_v1')&(d.scope=='common')];bars(cat,'10J common endpoint track consistency',q.variant,100*q.same_among_all_median,'Same-identity proxy (%)',p,'Equal-clip median; matched detector association proxy, not ground truth identities.')
    bars(cat,'10J common endpoint coverage',q.variant,100*q.both_proxy_coverage_median,'Both endpoint coverage (%)',p,'Common endpoint detector proxy; report coverage with consistency.')
    p,d=csvread('Phase10_Expanded_Evidence','10K_causal_forecast_v1','cohort_forecast_summary.csv')
    q=d[d.cohort=='Phase10_Research_Run_v1'].copy();q['eligible_pct']=100*q.joint_eligible/q.anchors
    line(cat,'10K causal forecasting eligibility',q,'hops','eligible_pct','variant',p,'Joint eligibility requires causal history and surviving future detector chain.','Future detector hops','Eligible anchors (%)')
    p,d=csvread('Phase10_Expanded_Evidence','10L_decoder_alignment_v1','clip_alignment_summary.csv');q=d[d.mismatch>0]
    bars(cat,'10L frame-index pixel mismatch audit',q.clip_id,q.mismatch,'Mismatched frames',p,'Original archive versus canonical decoder; affected clips require aligned replay.')
    p,d=csvread('Phase10_Expanded_Evidence','10N_detector_propagation_v1','cohort_summary.csv')
    q=d[d.cohort=='Phase10_Research_Run_v1'].copy();q['eligible_pct']=100*q.joint_eligible_fraction_equal_clip_median
    line(cat,'10N perturbation propagation to forecast eligibility',q,'hops','eligible_pct','arm',p,'Equal-clip median joint eligibility, not physical safety or calibrated error.','Future detector hops','Joint eligibility (%)')
    for n in ['10G_calibration_feasibility_v1','10H_relative_temporal_v1','10I_motion_v1_iofix','10J_tracking_v1','10K_causal_forecast_v1','10L_robustness_v1','10N_aligned_synthesis_v1_iofix','10N_detector_propagation_v1']:
        for p in sorted((B/'Phase10_Expanded_Evidence'/n).glob('*.png')):copy(cat,p.stem.replace('_',' '),p,'Original experiment-specific visual, not a new measurement.')
    progress('expanded')

def motion():
    cat='05_Post_Pilot_Motion_and_Cadence'
    p,d=csvread('Phase10_Research_LowCadence_v1','summary.csv')
    for threshold in sorted(d.threshold_halfres_px.unique()):
        q=d[d.threshold_halfres_px==threshold]
        line(cat,f'Motion matching acceptance — {threshold:g} px RANSAC threshold',q,'nominal_hz','accepted_pct','method',p,'511 matched endpoints per rate; threshold in half-resolution pixels. Proxy acceptance, not ground truth.','Nominal cadence (Hz)','Accepted pairs (%)',True)
        line(cat,f'All-rate common-support residual — {threshold:g} px threshold',q,'nominal_hz','all_rates_common_mean_median_px','method',p,'Same surviving common support across rates; residual from held-out LK points, survivor bias.','Nominal cadence (Hz)','Mean pair-median residual (full-res px)',True)
    q=d[d.threshold_halfres_px==2]
    line(cat,'Low-rate usable holdout coverage',q,'nominal_hz','accepted_with_holdout_pct','method',p,'Coverage requires accepted transform and held-out point support.', 'Nominal cadence (Hz)','Pairs accepted with holdout (%)',True)
    line(cat,'Low-rate common surviving support',q,'nominal_hz','all_rates_common','method',p,'Counts of common matched endpoints; do not interpret lower residual without coverage.', 'Nominal cadence (Hz)','Common endpoint count',True)
    p,d=csvread('Phase10_Research_MixedCadence_v1','summary.csv')
    for scope in d.cohort.unique():
        q=d[d.cohort==scope]
        bars(cat,'Tracking proxy agreement — '+scope.replace('_',' '),q.arm,q.agreement_pct,'Agreement (%)',p,'Dense cached detector reference; M8 uses dense masks; not independent tracking accuracy.')
        bars(cat,'Matched center residual — '+scope.replace('_',' '),q.arm,q.common_mean_px,'Common-support center error (px)',p,'Identical surviving references across compared arms; not physical position error.')
    for n in ['Phase10_Research_Motion_v1','Phase10_Research_SIFT_v1','Phase10_Research_LowCadence_v1','Phase10_Research_MixedCadence_v1']:
        for p in sorted((B/n).glob('*.png')):copy(cat,p.stem.replace('_',' '),p,'Archived diagnostic with original support and proxy limitations.')
    progress('motion_and_cadence')
def forecast():
    cat='06_Post_Pilot_Forecasting_and_Campaign'
    p,d=csvread('Phase10_Research_Forecast_v1','summary.csv')
    for variant in ['D8_M0','D8_M8']:
        q=d[(d.cohort=='common_baseline')&(d.group=='ALL')&(d.variant==variant)]
        line(cat,'Forecast FDE by horizon — '+variant,q,'horizon_s','mean_FDE_px','method',p,'Common baseline anchors; future detector chain is a proxy, not physical trajectory truth.','Horizon (s)','Mean final error (px)')
        line(cat,'Forecast ADE by horizon — '+variant,q,'horizon_s','mean_ADE_px','method',p,'Common baseline anchors; average pixel displacement proxy.','Horizon (s)','Mean average error (px)')
    p,d=csvread('Phase10_Research_Kalman_v1','summary.csv')
    q=d[(d.group=='ALL')&(d.horizon_s==2)&(d.cohort==d.method)&(d.anchors==21748)]
    bars(cat,'Kalman sensitivity — identical 2-second anchors',q.method,q.mean_FDE_px,'FDE proxy (px)',p,'Only configurations on the same 21,748 anchors; no claim of true motion accuracy.')
    q=d[(d.group=='ALL')&(d.horizon_s==2)&(d.cohort=='M8_anchor_restore_8')]
    bars(cat,'Causal restoration — 1-second transform history',q.method,q.mean_FDE_px,'FDE proxy (px)',p,'Matched 15,952 anchors only; causal restore compared with matched M0/M8 KF.')
    p,d=csvread('Phase10_Campaign_20261218_1045','C_nuscenes_repair_v2','comparison.csv')
    q=d[(d.partition=='historical_confirmation')&(d.group=='all')]
    line(cat,'Expanded nuScenes metric forecast comparison',q,'horizon_s','displacement_FDE_m','method',p,'Historical confirmation cohort, not an untouched test; labeled metric displacement.','Horizon (s)','Mean displacement FDE (m)')
    p,d=csvread('Phase10_Campaign_20261218_1045','D_carla','paired_challenge_effects.csv')
    for metric in d.metric.unique():
        q=d[d.metric==metric]
        if not len(q):continue
        f,a=plt.subplots(figsize=(10.7,5.1));x=np.arange(len(q));y=q.adaptation_challenge_minus_control_delta.to_numpy();lo=q.bootstrap_p025.to_numpy();hi=q.bootstrap_p975.to_numpy()
        a.errorbar(x,y,yerr=np.vstack([np.maximum(0,y-lo),np.maximum(0,hi-y)]),fmt='o',color=BLUE,capsize=5);a.axhline(0,color=GRAY,ls='--');a.set_xticks(x,q.family,rotation=20,ha='right');a.set_ylabel('Challenge minus control delta');a.grid(axis='y',alpha=.2)
        save(f,cat,'CARLA paired challenge effects — '+metric,[p],'Supported simulation episode pairs; not a Tesla or real-road benchmark.')
    p,d=csvread('Phase10_Campaign_20261218_1045','E_tesla_repair_v2','forecast_comparison.csv')
    for variant in d.variant.unique():
        q=d[d.variant==variant]
        line(cat,'Expanded Tesla forecast horizon — '+variant,q,'horizon_s','mean_FDE_px','method',p,'Development footage; detector chain endpoint agreement, not ground truth.','Horizon (s)','Mean FDE proxy (px)')
    for n in ['Phase10_Research_Forecast_v1','Phase10_Research_Kalman_v1']:
        for p in sorted((B/n).glob('*.png')):copy(cat,p.stem.replace('_',' '),p,'Archived forecast diagnostic; detector agreement proxy.')
    progress('forecast_campaign')
def reference():
    cat='07_Closure_A_Measurement_Truth'
    p,d=csvread('Phase10_Closure_ReferenceValidation_v1','summary.csv')
    q=d[(d.cohort=='common_unobserved_odd')&(d.group_type=='aggregate')]
    labels=q.arm
    grouped(cat,'Detector proxy versus annotation-backed recall',labels,{'Detector proxy agreement':q.proxy_agreement_pct,'Projected annotation recall':q.gt_recall_pct},'Percent (%)',p,'Common 1,152 odd frames; 4,901 projected nuScenes reference boxes; not Tesla labels.')
    grouped(cat,'Detector proxy versus annotation precision',labels,{'Proxy precision':q.proxy_precision_pct,'Reference precision':q.gt_precision_pct},'Precision (%)',p,'Historical common support; projected official 3D annotations, not manual 2D Tesla labels.')
    bars(cat,'Shared misses against independent projected reference',labels,q.dual_miss_gt_pct,'Shared miss fraction (%)',p,'Both dense detector and sparse tracker miss the same eligible objects.')
    for label,cols in [('Ground truth hit categories',['both_gt_hit','both_gt_miss','only_dense_gt_hit','only_track_gt_hit']),('Prediction agreement categories',['pred_both_hit','pred_only_proxy_hit','pred_only_gt_hit','pred_neither_hit'])]:
        grouped(cat,label,labels,{c.replace('_',' '):q[c] for c in cols},'Matched counts',p,'Counts on common unobserved odd frames. Prediction categories omit ignored predictions.')
    q=d[(d.cohort=='common_unobserved_odd')&(d.group_type=='scene')&(d.arm=='D2_age2')]
    f,a=plt.subplots(figsize=(10,5.6));a.scatter(q.proxy_agreement_pct,q.gt_recall_pct,s=22+q['gt']/6,alpha=.7,color=BLUE);a.plot([0,100],[0,100],ls='--',color=GRAY);a.set(xlim=(0,105),ylim=(0,105),xlabel='Detector proxy agreement (%)',ylabel='Projected-reference recall (%)');a.grid(alpha=.2)
    save(f,cat,'Scene-level proxy optimism',[p],'Each dot is one historical scene; marker size reflects reference support. Not independent Tesla truth.')
    p,d=csvread('Phase10_Closure_ReferenceValidation_v1','all_frame_tracking_identity.csv')
    bars(cat,'Projected-reference identity consistency',d.arm,d.idf1_pct,'IDF1 diagnostic (%)',p,'Projected camera-reference diagnostic on all frames, not official nuScenes tracking metric.')
    bars(cat,'Identity switches and fragments',d.arm,d.id_switches,'Identity switches (count)',p,'Historical projected-reference matching; not true Tesla identity evaluation.')
    ap=B/'Phase10_Closure_ReferenceValidation_v1'/'annotation_readiness_audit.json';a=json.loads(ap.read_text())
    primary=a['benchmark']['annotation_templates']['primary'];second=a['benchmark']['annotation_templates']['secondary']
    bars(cat,'Tesla independent label readiness',['Primary box frames pending','Primary mask slots pending','Secondary box frames pending','Secondary mask slots pending','Additional unlabeled stills'],[primary['box_status']['PENDING'],primary['mask_status']['PENDING'],second['box_status']['PENDING'],second['mask_status']['PENDING'],a['still_images']['rows']],'Pending slots / still count',ap,'Overlapping secondary reviews are not extra independent frames. No model-inferred labels treated as truth.')
    copy(cat,'Reference diagnostic archived comparison',B/'Phase10_Closure_ReferenceValidation_v1'/'proxy_vs_reference.png','Original final reference comparison; historical projected annotations only.')
    progress('reference')
def closure_forecast():
    cat='08_Closure_B_Motion_Forecast'
    p,d=csvread('Phase10_Closure_Forecast_v2','historical_confirmation_metrics.csv')
    q=d[(d.group=='all')&(d.horizon_s==3)].sort_values('disp_FDE_m')
    bars(cat,'Metric forecasting ranking — 3-second displacement',q.method,q.disp_FDE_m,'Displacement FDE (m)',p,'3,370 eligible anchors; historical confirmation, no untouched test. Lower is better.')
    bars(cat,'Metric forecasting — 3-second average error',q.method,q.disp_ADE_m,'Displacement ADE (m)',p,'Same historical confirmation anchors; lower is better.')
    grouped(cat,'Displacement versus absolute position error',q.method,{'Displacement FDE':q.disp_FDE_m,'Absolute FDE':q.absolute_FDE_m},'3-second error (m)',p,'Absolute position error additionally reflects anchor localization; distinct estimands.')
    for group in ['stationary','slow','moving']:
        q=d[(d.group==group)&(d.horizon_s==3)].sort_values('disp_FDE_m')
        bars(cat,'Motion-regime forecast error — '+group,q.method,q.disp_FDE_m,'3-second displacement FDE (m)',p,'Historical confirmation; support differs across regimes; compare methods within regime.')
    q=d[(d.group=='all')];line(cat,'Metric displacement FDE versus horizon',q,'horizon_s','disp_FDE_m','method',p,'Historical confirmation, identical eligible support per horizon as archived.','Horizon (s)','Mean displacement FDE (m)')
    p,d=csvread('Phase10_Closure_Forecast_v2','historical_confirmation_anchor_metrics.csv')
    ecdf(cat,'Metric forecasting tail errors',d,{'Hold':'hold_3s_disp_FDE_m','Standard KF':'kf_3s_disp_FDE_m','Robust gate':'robust_gate_3s_disp_FDE_m','CV-HGB':'prior_cv_hgb_3s_disp_FDE_m','LSTM':'prior_lstm_3s_disp_FDE_m'},'3-second displacement FDE (m)',p,'Empirical distribution, correlated historical anchors; not independent confidence intervals.')
    hist(cat,'Paired robust gate versus old gate',d.robust_gate_3s_disp_FDE_m-d.old_gated_kf_3s_disp_FDE_m,'New minus old FDE (m)',p,'Same anchors; negative is improvement. Correlated samples.')
    p,d=csvread('Phase10_Closure_Forecast_v2','paired_log_bootstrap.csv')
    q=d[(d.partition=='historical_confirmation')&(d.metric=='disp_FDE')];f,a=plt.subplots(figsize=(11,5.6));y=np.arange(len(q));v=q.mean_delta_m.to_numpy();a.errorbar(v,y,xerr=np.vstack([np.maximum(0,v-q.p025_delta_m),np.maximum(0,q.p975_delta_m-v)]),fmt='o',color=BLUE,capsize=4);a.set_yticks(y,q.baseline);a.axvline(0,color=RED,ls='--');a.set_xlabel('Candidate minus baseline FDE (m)');a.grid(axis='x',alpha=.2)
    save(f,cat,'Paired historical cluster-log bootstrap',[p],'Seven historical logs; conditional bootstrap interval, not independent Tesla generalization.')
    p,d=csvread('Phase10_Closure_Forecast_TeslaCoordinate_v2','summary.csv');q=d[d.group=='ALL'].sort_values('mean_FDE_px')
    bars(cat,'Tesla causal coordinate forecast — final error',q.method,q.mean_FDE_px,'2-second FDE proxy (px)',p,'15,941 matched anchors across 63 contributing clips; detector proxy, not metric truth.')
    bars(cat,'Tesla coordinate forecast — equal clip weight',q.method,q.equal_clip_mean_FDE_px,'Equal-clip mean FDE proxy (px)',p,'Same anchors; each contributing clip weighted equally, not each anchor.')
    bars(cat,'Tesla coordinate forecast — tail error',q.method,q.p90_FDE_px,'90th percentile FDE proxy (px)',p,'Same 15,941 anchors; future detector endpoints, not independent labels.')
    p,d=csvread('Phase10_Closure_Forecast_TeslaCoordinate_v2','matched_anchor_metrics.csv')
    ecdf(cat,'Tesla coordinate forecast error distribution',d,{'M0 robust 2 s':'M0_robust_2s_FDE_px','M8 KF':'M8_KF_FDE_px','M8 raw robust 1 s':'M8_raw_robust_1s_FDE_px','Coordinate robust 1 s':'M8_coordinate_robust_1s_FDE_px'},'2-second FDE proxy (px)',p,'Matched development detector anchors; descriptive, not independent trajectory accuracy.')
    hist(cat,'Coordinate restoration versus simple robust control',d.M8_coordinate_robust_1s_FDE_px-d.M8_raw_robust_1s_FDE_px,'Candidate minus raw robust FDE (px)',p,'Positive indicates worse candidate; matched detector proxy only.')
    p,d=csvread('Phase10_Closure_Forecast_TeslaCoordinate_v2','coverage.csv')
    vals=[d.common_2s_anchors.sum(),d.valid_1s_chain.sum(),d.matched_candidate.sum()]
    bars(cat,'Tesla causal forecast eligibility funnel',['Common 2 s anchors','Valid past chain','Matched candidate'],vals,'Anchor count',p,'No future transform; excluded missing transform chain and insufficient past history.')
    for n in ['Phase10_Closure_Forecast_v2','Phase10_Closure_Forecast_TeslaCoordinate_v2']:
        for p in sorted((B/n).glob('*.png')):copy(cat,p.stem.replace('_',' '),p,'Original closure figure; archived interpretation and support.')
    progress('closure_forecast')
def compute():
    cat='09_Closure_C_Computational_Cost'
    p,d=csvread('Phase10_Closure_AdaptiveCadence_v1','proxy_summary.csv');q=d[d.scope=='evaluation']
    for title,col,unit in [('Adaptive cadence detector measurement reduction','measurement_reduction_pct','Measurement reduction (%)'),('Adaptive cadence dense agreement','agreement_pct','Agreement (%)'),('Adaptive cadence quality loss versus D8','loss_vs_D8_pp','Loss (percentage points)'),('Adaptive cadence matched center error','all_arm_common_mean_px','Common-support mean center error (px)'),('Adaptive cadence unmatched predictions','unmatched_predictions','Unmatched predictions (count)')]:
        bars(cat,title,q.arm,q[col],unit,p,'65 evaluation development clips; 31,104 frames, 147,612 dense detector references.',ref=2 if col=='loss_vs_D8_pp' else None)
    p,d=csvread('Phase10_Closure_AdaptiveCadence_v1','timing_summary.csv')
    for title,col,unit in [('Measured mean perception latency','mean_latency_ms','Mean latency (ms)'),('Measured tail latency','p95_latency_ms','P95 latency (ms)'),('Measured scoped compute savings','measured_mean_saving_pct','Savings (%)'),('Measured scoped sample throughput','throughput_sample_fps','Samples per second')]:
        bars(cat,title,d.arm,d[col],unit,p,'RTX 2080 SUPER; 4 clips x 2 repeats, 48 measured samples/arm/run. Scoped compute, not deployment pipeline.')
    f,a=plt.subplots(figsize=(10.7,5.4));bottom=np.zeros(len(d));x=np.arange(len(d))
    for i,col in enumerate(['mean_decode_ms','mean_cue_ms','mean_detector_ms','mean_appearance_ms','mean_segmentation_ms','mean_depth_ms','mean_tracker_ms']):
        v=d[col].to_numpy();a.bar(x,v,bottom=bottom,color=COL[i],label=col.replace('mean_','').replace('_ms',''));bottom+=v
    a.set_xticks(x,d.arm);a.set_ylabel('Mean per-sample latency (ms)');a.legend(ncol=4,loc='lower center',bbox_to_anchor=(.5,1.025),fontsize=10);a.grid(axis='y',alpha=.18)
    save(f,cat,'Measured stage-by-stage latency profile',[p],'Scoped synchronized compute; segmentation and depth remain active at every state update.',top=.72)
    p1,q1=csvread('Phase10_Closure_AdaptiveCadence_v1','proxy_summary.csv');q1=q1[q1.scope=='evaluation'];m=d.merge(q1,on='arm')
    f,a=plt.subplots(figsize=(10,5.7));a.scatter(m.measured_mean_saving_pct,m.loss_vs_D8_pp,s=120,color=[GRAY,BLUE,ORANGE,GREEN]);a.axhline(2,ls='--',c=RED,label='Frozen maximum loss (2 pp)');a.axhspan(0,2,color='#dcefe9',alpha=.6)
    for _,r in m.iterrows():a.annotate(r.arm,(r.measured_mean_saving_pct,r.loss_vs_D8_pp),xytext=(7,6),textcoords='offset points')
    a.set_xlabel('Measured scoped savings (%)');a.set_ylabel('Agreement loss (percentage points)');a.legend();a.grid(alpha=.2)
    save(f,cat,'Quality versus measured savings — no candidate passes',[p,p1],'Evaluation detector proxy versus separate scoped timing benchmark; no independent Tesla accuracy.')
    p,d=csvread('Phase10_Closure_AdaptiveCadence_v1','timing_frames.csv');d=d[d.warmup==0]
    ecdf(cat,'Measured latency distribution',d.assign(**{a:d.compute_ms.where(d.arm==a) for a in d.arm.unique()}),{a:a for a in d.arm.unique()},'Scoped compute latency (ms)',p,'1,536 timed samples across 32 runs; warmup excluded; correlated repeated measurements.')
    p,d=csvread('Phase10_Closure_AdaptiveCadence_v1','proxy_per_clip.csv')
    q=d.pivot(index='clip',columns='arm',values='reference_agreement_pct').dropna()
    f,a=plt.subplots(figsize=(10.7,5.5));v=[(q.D8-q[c]).values for c in ['D6','D4','A4to8']];a.boxplot(v,showfliers=True);a.set_xticks([1,2,3],['D6','D4','Adaptive']);a.axhline(2,color=RED,ls='--');a.set_ylabel('Clip-level agreement loss (pp)');a.grid(axis='y',alpha=.2)
    save(f,cat,'Clip-level agreement-loss distribution',[p],'All 73 clips; includes calibration clips. The frozen gate uses only the 65 evaluation clips.')
    copy(cat,'Archived adaptive cadence comparison',B/'Phase10_Closure_AdaptiveCadence_v1'/'adaptive_cadence.png','Original measured scoped timing versus proxy agreement.')
    progress('compute')
def media():
    cat='10_Individual_Annotated_Frame_Examples'
    for run in ['Phase10_Research_Run_v1','Phase10_Research_Supplement_v1']:
        for clip in sorted((B/run/'inference').glob('P10_*')):
            if not clip.is_dir():continue
            for sub,label in [('review_overlays','Perception + tracks'),('review_masks','Segmentation mask')]:
                p=sorted((clip/sub).glob('*.png'))
                if p:copy(cat,f'{clip.name} {label} representative frame',p[len(p)//2],'Deterministic middle archived review frame; private footage, model output not ground truth.')
    cat='11_Individual_Relative_Depth_Examples'
    for clip in sorted((B/'Phase10_Expanded_Evidence'/'10H_relative_depth_cache').glob('P10_*')):
        p=sorted(clip.glob('depth_*.png'))
        if p:copy(cat,f'{clip.name} relative depth representative frame',p[len(p)//2],'Native-resolution archived relative-depth visualization (320 × 240 where applicable); not calibrated metric depth.')
    cat='12_Optional_Original_Clip_Review_Plates'
    for p in sorted(OLD.glob('Figure_*.png')):
        if int(p.name.split('_')[1])>=25:copy(cat,p.stem.replace('_',' '),p,'Supplementary original per-clip plate; separately browsable, not a single atlas contact sheet.')
    progress('individual_media')
def finish():
    assert len(rows)>=100
    with (O/'figure_manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    # Native local index: one image at a time, with working previous/next and folder navigation.
    data=json.dumps(rows,ensure_ascii=False).replace('</','<\\/')
    page='''<!doctype html><meta charset="utf-8"><title>DriveScene V2 | Phase 10 figure atlas</title><style>body{font-family:Segoe UI,Arial,sans-serif;background:#eef3f8;color:#18314d;margin:0}header{padding:18px 24px;background:#18314d;color:white}h1{margin:0;font-size:23px}main{display:grid;grid-template-columns:320px 1fr;gap:20px;padding:18px;max-width:1800px;margin:auto}aside{height:81vh;overflow:auto;background:white;border:1px solid #d5e0ea;padding:12px;border-radius:8px}button,select{padding:9px;border:1px solid #b8c7d5;border-radius:5px;background:white;color:#18314d;cursor:pointer}button:focus{outline:2px solid #2563a6}.item{display:block;width:100%;text-align:left;border:0;padding:8px;font-size:13px}.active{background:#dcebf8;font-weight:600}.sect{font-weight:700;font-size:13px;margin-top:15px}.view{background:white;border:1px solid #d5e0ea;border-radius:8px;padding:14px;min-width:0}img{max-width:100%;max-height:68vh;object-fit:contain;display:block;margin:auto}.sub{font-size:12px;color:#526475;overflow-wrap:anywhere}.tools{display:flex;gap:9px;align-items:center;flex-wrap:wrap}a{color:#2563a6}h2{font-size:18px}input{width:95%;padding:8px;border:1px solid #b8c7d5}</style><header><h1>DriveScene V2 — Phase 10 final figure atlas</h1><div id=count></div></header><main><aside><input id=q placeholder="Search figure title or section"><div id=list></div></aside><section class=view><div class=tools><button id=prev>← Previous</button><button id=next>Next →</button><span id=pos></span><a id=open target="_blank">Open individual PNG</a><a href="figure_manifest.csv">Manifest CSV</a></div><h2 id=title></h2><div id=kind class=sub></div><img id=img alt=""><p id=lim></p><div id=source class=sub></div></section></main><script>const rows=DATA;let n=0;const $=id=>document.getElementById(id);function render(){let r=rows[n];$('pos').textContent=(n+1)+' / '+rows.length;$('title').textContent=r.title;$('img').src=r.file;$('img').alt=r.title;$('open').href=r.file;$('lim').textContent=r.interpretation;$('kind').textContent=r.section.replaceAll('_',' ')+' | '+r.kind.replaceAll('_',' ');$('source').textContent='Source: '+r.source;document.querySelectorAll('.item').forEach(b=>b.classList.toggle('active',+b.dataset.i===n))}function listing(){let q=$('q').value.toLowerCase(),g='';$('list').textContent='';rows.forEach((r,i)=>{if(!(r.title+' '+r.section).toLowerCase().includes(q))return;if(g!==r.section){g=r.section;let h=document.createElement('div');h.className='sect';h.textContent=g.replaceAll('_',' ');$('list').append(h)}let b=document.createElement('button');b.className='item';b.dataset.i=i;b.textContent=String(r.id).padStart(3,'0')+' '+r.title;b.onclick=()=>{n=i;render()};$('list').append(b)});render()}$('q').oninput=listing;$('prev').onclick=()=>{n=Math.max(0,n-1);render()};$('next').onclick=()=>{n=Math.min(rows.length-1,n+1);render()};document.addEventListener('keydown',e=>{if(e.target.tagName==='INPUT')return;if(e.key==='ArrowRight')$('next').click();if(e.key==='ArrowLeft')$('prev').click()});$('count').textContent=rows.length+' individually saved PNGs — use arrow keys or select a title';listing();</script>'''.replace('DATA',data)
    (O/'OPEN_FIGURE_ATLAS.html').write_text(page,encoding='utf-8')
    counts={k:sum(r['kind']==k for r in rows) for k in sorted({r['kind'] for r in rows})}
    readme=['# DriveScene V2 Phase 10 — local figure atlas','',f'{len(rows)} individual PNG files, {counts}.','Open OPEN_FIGURE_ATLAS.html locally to browse one figure at a time, or open the section folders in Explorer.','No PDF created. Review draft only; original source evidence remains unchanged.','No annotation packet or blind-label files copied. Real images remain local/private.','Generated diagrams are explanatory schematics, not measurements. Preserved plates are supplementary; no contact-sheet index is required.','','## Section counts']+[f'- {k}: {v}' for k,v in groups.items()]+['','## Provenance','figure_manifest.csv lists every PNG, original source file(s), SHA-256, dimensions, and interpretation. Existing figures copied unchanged; new plots created from archived CSV data.','No re-training, new raw footage inference, or new model performance claim.','PDF and public release deferred.']
    (O/'README.md').write_text('\n'.join(readme)+'\n',encoding='utf-8')
    for r in rows:
        p=O/r['file'];assert sha(p)==r['sha256']; assert p.stat().st_size==r['bytes']
    receipt=dict(status='COMPLETE',figures=len(rows),unique_png_hashes=len(seen),sections=groups,kinds=counts,bytes=sum(r['bytes'] for r in rows),manifest_sha=sha(O/'figure_manifest.csv'),index_sha=sha(O/'OPEN_FIGURE_ATLAS.html'),source_hashes_checked=len(_hashes),elapsed_s=round(time.monotonic()-T0,1),limits='Visual atlas draft from frozen evidence; images kept locally, no PDF. Technical hash verification does not replace human visual review.')
    (O/'result.json').write_text(json.dumps(receipt,indent=2)+'\n');(O/'progress.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2),flush=True)
if __name__=='__main__':
    try:
        concepts();base();expanded();motion();forecast();reference();closure_forecast();compute();media();finish()
    except Exception:
        (O/'blocked.json').write_text(json.dumps({'status':'BLOCKED','figures':len(rows),'error':traceback.format_exc()},indent=2))
        raise
