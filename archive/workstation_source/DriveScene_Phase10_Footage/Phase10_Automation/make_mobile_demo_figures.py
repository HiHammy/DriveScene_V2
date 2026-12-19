#!/usr/bin/env python3
"""Private, screenshot-sized illustrations of existing Phase 10 results; no learning or evaluation reruns."""
from pathlib import Path
import csv, math, hashlib
import numpy as np
import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from PIL import Image
r=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
e=r/'Phase10_Expanded_Evidence'
out=r.parent/'DriveScene_Phase10_Review_Graphics_20261218'/'Mobile_Demos'
out.mkdir(exist_ok=True)
a=r/'Phase10_10B_E_Evidence'
with (a/'combined_clip_summary_private.csv').open(encoding='utf-8-sig') as f: clips={x['clip_id']:x for x in csv.DictReader(f)}
corrected={'P10_007','P10_019','P10_023','P10_S002'}
corr=e/'10L_aligned_downstream_v1'
def run(c): return r/('Phase10_Research_Supplement_v1' if '_S' in c else 'Phase10_Research_Run_v1')
def cache(c,typ):
    name={'depth':'10H_relative_depth_cache','perception':'10J_perception_cache'}[typ]
    if c in corrected: name={'depth':'10L_corrected_depth_cache_v1','perception':'10L_corrected_perception_cache_v1'}[typ]
    return e/name/c
def kpath(c): return (corr/'K' if c in corrected else e/'10K_causal_forecast_v1')/c
def rd(p):
    with p.open(encoding='utf-8-sig',newline='') as h: return list(csv.DictReader(h))
def exact(c,frame_idx):
    p=r/'Phase10_Intake'/clips[c]['relative_path']
    cap=cv2.VideoCapture(str(p))
    try:
        for i in range(frame_idx+1):
            ok,frame=cap.read()
            if not ok: raise RuntimeError((c,i,frame_idx))
        return cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
    finally:cap.release()
def nice(s): return s.replace('_',' ')
plt.rcParams.update({'font.family':'DejaVu Sans','figure.facecolor':'#101b28','text.color':'white','axes.titlecolor':'white','savefig.facecolor':'#101b28','axes.labelcolor':'white'})
manifest=[]
def finish(F,n,slug,category,clip,title,subtitle,srcs,notes):
    p=out/f'Demo_{n:02d}_{slug}.png'
    F.text(.035,.958,title,fontsize=17,fontweight='bold',va='top')
    F.text(.035,.887,subtitle,fontsize=10,color='#c0d2e4',va='top')
    F.text(.035,.045,notes,fontsize=9,color='#dbe5ee',va='bottom')
    F.savefig(p,dpi=120);plt.close(F)
    manifest.append(dict(filename=p.name,category=category,clip=clip,source_paths='; '.join(str(x.relative_to(r)) for x in srcs),scope=notes,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    print(p.name,flush=True)
def base(nrows=1,ncols=1):
    F,ax=plt.subplots(nrows,ncols,figsize=(10.6,6.0),squeeze=False)
    F.subplots_adjust(top=.81,bottom=.115,left=.025,right=.975,wspace=.025,hspace=.12)
    for A in ax.flat:A.axis('off')
    return F,ax
# Preserved actual raw | RGB prediction plates.
for n,c in enumerate(['P10_006','P10_014','P10_018','P10_S005'],1):
    p=run(c)/'inference'/c/'review_overlays'/f'{c}_R3.png'
    im=Image.open(p).convert('RGB'); F,ax=base()
    ax[0,0].imshow(im)
    finish(F,n,f'lanes_{c}','frozen RGB perception',c,'Lane & drivable-area perception',f'{c}  |  {nice(clips[c]["coarse_scene"])}  |  {nice(clips[c]["illumination"])}',[p],'Green: main drivable area • Orange: alternate area • White: lane • Yellow: tracked actor\nFrozen model predictions; not verified ground truth.')
# Cached relative depth at exact sequential source frames.
for n,c in enumerate(['P10_007','P10_015','P10_018','P10_S005'],5):
    p=cache(c,'depth')/'depth.npz'
    with np.load(p) as z:
        i=98; sf=int(z['source_frame'][i]); d=z['depth_stride4'][i].copy()
    raw=exact(c,sf); valid=d[np.isfinite(d)]; lo,hi=np.percentile(valid,[5,95])
    F,axs=base(1,2)
    axs[0,0].imshow(raw);axs[0,0].set_title('Actual camera frame',fontsize=12,color='white')
    axs[0,1].imshow(d,cmap='magma',vmin=lo,vmax=hi);axs[0,1].set_title('Relative depth model output',fontsize=12,color='white')
    finish(F,n,f'depth_{c}','relative monocular depth',c,'Relative depth perception',f'{c}  |  {nice(clips[c]["coarse_scene"])}  |  exact source frame {sf}',[p,r/'Phase10_Intake'/clips[c]['relative_path']],'Per-frame relative depth signal (display scaled to 5th–95th percentiles). Not calibrated distances in meters.')
# Existing forecast paths: actual future detector proxy, never use lane-change labels.
cvcol='#ffc04d';tarcol='#21e4f2'
def xy(b):return (b[...,:2]+b[...,2:])/2
candidates=['P10_007','P10_014','P10_018','P10_S005','P10_002','P10_020','P10_015','P10_S001']
made=0
for c in candidates:
    if made==4: break
    k=kpath(c); detp=cache(c,'perception')/'detections.csv'; path=k/'forecasts.csv';zp=k/'forecast_paths.npz'
    detections={(int(q['sample_idx']),int(q['detection_id'])):q for q in rd(detp)}
    rows=[q for q in rd(path) if q['variant']=='classical_D2_M0' and q['hops']=='4' and q['joint_eligible']=='1' and q['target_movement_px'] and float(q['target_movement_px'])>=35 and q['CV_abs_error_px'] and (int(q['anchor_idx']),int(q['anchor_det'])) in detections]
    if not rows:continue
    with np.load(zp) as z:
        # Select a moving anchor near relative error rank quantiles, including one deliberate difficult example.
        rows.sort(key=lambda q:float(q['CV_abs_error_px']))
        quant=[.20,.40,.60,.90][made]
        q=rows[min(len(rows)-1,int(quant*len(rows)))]
        idx=int(q['array_row']);m=z['methods'].tolist().index('CV');cv=xy(z['predicted_boxes'][idx,m]).copy();targ=xy(z['target_boxes'][idx]).copy()
    j=int(q['anchor_idx']);d=detections[(j,int(q['anchor_det']))];sf=int(d['source_frame'])
    with np.load(cache(c,'depth')/'depth.npz') as z: assert sf==int(z['source_frame'][j])
    raw=exact(c,sf);h,w=raw.shape[:2];box=np.array([float(d[k]) for k in ('x1','y1','x2','y2')]);center=xy(box)
    F,axs=base(1,2)
    for ax in axs[0]:
        ax.imshow(raw)
        ax.add_patch(Rectangle(box[:2],box[2]-box[0],box[3]-box[1],fill=False,edgecolor='white',linewidth=2.2))
        for arr,col,style in [(cv,cvcol,'-'),(targ,tarcol,'--')]:
            points=np.vstack([center,arr]);ax.plot(points[:,0],points[:,1],style,color=col,linewidth=2.4,marker='o',markersize=4)
        ax.scatter([center[0]],[center[1]],color='white',s=18,zorder=5)
    axs[0,0].set_title('Anchor camera frame',fontsize=12); axs[0,1].set_title('Zoom: 0.5, 1.0, 1.5 & 2.0 s',fontsize=12)
    pts=np.vstack([cv,targ,box[:2],box[2:]])
    xx=pts[:,0];yy=pts[:,1]; cx=(np.nanmin(xx)+np.nanmax(xx))/2;cy=(np.nanmin(yy)+np.nanmax(yy))/2
    span=max(np.ptp(xx),np.ptp(yy)*1.18,110)*1.65
    span=min(span,max(w,h));x0=max(0,min(w-span,cx-span/2));x1=min(w,x0+span)
    vh=min(h,span/1.18);y0=max(0,min(h-vh,cy-vh/2));y1=min(h,y0+vh)
    axs[0,1].set_xlim(x0,x1);axs[0,1].set_ylim(y1,y0)
    n=9+made
    F.text(.675,.115,'● predicted center',color=cvcol,fontsize=10,fontweight='bold',ha='right')
    F.text(.69,.115,'● later detector center',color=tarcol,fontsize=10,fontweight='bold')
    finish(F,n,f'forecast_{c}','causal image-space forecast',c,'2-second vehicle position forecast',f'{c}  |  frame {sf}  |  constant velocity residual: {float(q["CV_abs_error_px"]):.1f} px  |  actual dt: {float(q["actual_dt_s"]):.2f} s',[path,zp,detp,cache(c,'depth')/'depth.npz',r/'Phase10_Intake'/clips[c]['relative_path']],'White box: observed anchor. Orange: predicted image-space path. Cyan: subsequent detector proxy.\nNot a verified lane-change prediction or world-coordinate trajectory.')
    made+=1
assert made==4,(made,'forecast examples unavailable')
with (out/'demo_manifest.csv').open('w',newline='',encoding='utf-8') as h:
    w=csv.DictWriter(h,fieldnames=manifest[0]);w.writeheader();w.writerows(manifest)
(out/'README.txt').write_text('Private illustrative demos for review. All examples use saved predictions and approved local footage; no retraining. Raw footage and overlay plates may contain identifying details. Review for privacy before sharing publicly. Forecasts are image-space detector agreement, not verified lane changes. Exact sources and hashes: demo_manifest.csv.\\n',encoding='utf-8')
print('Completed',len(manifest),'demos',out,flush=True)
