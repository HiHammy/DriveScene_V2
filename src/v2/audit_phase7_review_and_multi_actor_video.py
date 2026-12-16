from pathlib import Path
import csv,json,hashlib,shutil,collections
import cv2,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];V=R/'results/v2';S=V/'phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
D=V/'phase67_scaling_data_test';O=V/'phase67_scaling_confirmation';DS=Path('/home/michael/datasets/nuscenes_trainval');P=S/'real_scene_videos';A=R/'docs/V2/artifacts/phase7';B=R/'docs/V2/artifacts/phase67_scaling'
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,r):
 assert r
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
for z in read(S/'inventory.csv'):assert sha(S/z['path'])==sha(W/z['path'])==z['sha256']
a=np.load(D/'trajectory.npz');p=np.load(O/'predictions.npz');idx=read(D/'trajectory_index.csv')
ref=a['reference'];anchor=a['anchor'];delta=ref-a['reference_anchor'][:,None,:];ok=np.isfinite(ref).all((1,2));assert ok.sum()==3370
e={m:np.linalg.norm(p[m]-anchor[:,None,:]-delta,axis=2) for m in ['cv_hgb','lstm']}
# Verify all published confirmation trajectory metrics from frozen arrays.
checks=[];groups=np.array([z['motion_group'] for z in idx])
for z in read(B/'confirmation_trajectory_metrics.csv'):
 k=int(float(z['horizon_s'])*2);sel=ok if z['group']=='all' else ok&(groups==z['group']);assert int(sel.sum())==int(z['n'])
 pr=p[z['method']][sel];ab=np.linalg.norm(pr-ref[sel],axis=2);de=np.linalg.norm(pr-anchor[sel,None,:]-delta[sel],axis=2)
 for key,v in [('absolute_ade_m',ab[:,:k].mean()),('absolute_fde_m',ab[:,k-1].mean()),('displacement_ade_m',de[:,:k].mean()),('displacement_fde_m',de[:,k-1].mean())]:
  diff=abs(float(z[key])-v);assert diff<1e-6
  checks.append(dict(method=z['method'],horizon_s=z['horizon_s'],group=z['group'],metric=key,published=z[key],recomputed=float(v),abs_diff=float(diff)))
write(S/'plot_sources/confirmation_metric_reproduction.csv',checks)
# Verify original final per-window metric aggregation.
wr=read(V/'phase7_final_audit/window_metrics.csv');orig=[]
for z in read(A/'final_audit_verified_metrics.csv'):
 g=z['group']
 if g not in ['all','stationary','slow','moving']:continue
 rr=[q for q in wr if q['method']==z['method'] and float(q['horizon_s'])==float(z['horizon_s']) and q['reference_valid']=='1' and (g=='all' or q['motion_group']==g)]
 assert len(rr)==int(z['n'])
 for key in ['absolute_ade_m','absolute_fde_m','displacement_ade_m','displacement_fde_m']:
  v=float(np.mean([float(q[key]) for q in rr]));diff=abs(float(z[key])-v);assert diff<1e-6
  orig.append(dict(method=z['method'],horizon_s=z['horizon_s'],group=g,metric=key,published=z[key],recomputed=v,abs_diff=diff))
write(S/'plot_sources/original_metric_reproduction.csv',orig)
assets=read(S/'review_asset_manifest.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'path'})
def save(f,id,title,src):
 for ext in ['png','svg']:f.savefig(S/'figures'/f'{id}.{ext}',dpi=240,bbox_inches='tight',pad_inches=.14)
 plt.close(f);assets.append(dict(id=id,title=title,kind='measured',path=f'figures/{id}.png',source=src))
counts=[dict(partition=part,**json.loads((V/f'phase67_scaling_data_{part}/summary.json').read_text())['trajectory_counts']) for part in ['train','development','test']]
write(S/'plot_sources/F33.csv',counts)
f,axs=plt.subplots(1,3,figsize=(12,4))
for ax,z in zip(axs,counts):
 vals=[z[k] for k in ['metric_rows','history_rows','complete_query_window','supported']];ax.barh(['Metric','History','Query window','Reference supported'],vals,color=['#8492a2','#477caf','#087f83','#d99837']);ax.invert_yaxis();ax.set_title(z['partition'].title())
 for j,v in enumerate(vals):ax.text(v*.98,j,f'{v:,}',ha='right',va='center',color='white',fontsize=9,fontweight='bold')
f.suptitle('Expanded trajectory eligibility',fontweight='bold');f.tight_layout();save(f,'F33','Expanded reference support','plot_sources/F33.csv')
range_m=np.array([float(z['range_m']) for z in idx]);hist=np.array([int(z['history_count']) for z in idx]);logs=np.array([z['log'] for z in idx]);cls=np.array([z['cls'] for z in idx])
meas={(z['scene'],z['frame'],z['id']):z for z in read(V/'phase67_scaling_motion_test/measurement_rows.csv')};same=np.array([meas[(z['scene'],z['frame'],z['id'])]['prev_reference_same']=='1' for z in idx])
def subgroup(id,title,sets):
 rr=[]
 for lab,mask in sets:
  sel=mask&ok
  if not sel.any():continue
  rr.append(dict(group=lab,n=int(sel.sum()),cv_ade=float(e['cv_hgb'][sel].mean()),lstm_ade=float(e['lstm'][sel].mean()),cv_fde=float(e['cv_hgb'][sel,-1].mean()),lstm_fde=float(e['lstm'][sel,-1].mean())))
 write(S/'plot_sources'/f'{id}.csv',rr);f,ax=plt.subplots(figsize=(max(7,len(rr)*1.25),4));x=np.arange(len(rr))
 for j,(k,c,l) in enumerate([('cv_ade','#087f83','CV-HGB'),('lstm_ade','#477caf','LSTM')]):ax.bar(x+(j-.5)*.36,[r[k] for r in rr],.36,color=c,label=l)
 ax.set_xticks(x,[r['group']+'\n(n='+str(r['n'])+')' for r in rr],fontsize=9);ax.set_ylabel('3 s motion ADE (m)');ax.set_title(title,loc='left');ax.legend(frameon=False);ax.grid(axis='y',alpha=.15);f.tight_layout();save(f,id,title,f'plot_sources/{id}.csv');return rr
rg=subgroup('F34','Error by measured range',[(f'{lo}-{hi:g} m' if np.isfinite(hi) else '60+ m',(range_m>=lo)&(range_m<hi)) for lo,hi in [(0,10),(10,20),(20,40),(40,60),(60,np.inf)]])
hg=subgroup('F35','History and prior reference continuity',[('2 observations',hist==2),('3+ observations',hist>=3),('Same prior ref.',same),('Other prior ref.',~same)])
cg=subgroup('F36','Actor class and support',[(f'Class {c}',cls==c) for c in sorted(set(cls[ok]))])
lg=subgroup('F37','Per-recording-log error',[(f'Log {j}',logs==l) for j,l in enumerate(sorted(set(logs[ok])),1)])
q=[dict(percentile=pct,cv_ade=float(np.quantile(e['cv_hgb'][ok].mean(1),pct)),lstm_ade=float(np.quantile(e['lstm'][ok].mean(1),pct)),cv_fde=float(np.quantile(e['cv_hgb'][ok,-1],pct)),lstm_fde=float(np.quantile(e['lstm'][ok,-1],pct))) for pct in [.5,.75,.9,.95,.99]]
write(S/'plot_sources/F38.csv',q);f,ax=plt.subplots(figsize=(7,4));x=np.arange(len(q));ax.bar(x-.18,[z['cv_ade'] for z in q],.36,color='#087f83',label='CV-HGB');ax.bar(x+.18,[z['lstm_ade'] for z in q],.36,color='#477caf',label='LSTM');ax.set_xticks(x,[f'P{int(z["percentile"]*100)}' for z in q]);ax.set(ylabel='Window motion ADE (m)',title='Upper-tail errors');ax.legend(frameon=False);save(f,'F38','Upper-tail errors','plot_sources/F38.csv')
gain=e['cv_hgb'][ok].mean(1)-e['lstm'][ok].mean(1);g=[dict(category='Improved >1 cm',n=int((gain>.01).sum())),dict(category='Within 1 cm',n=int((abs(gain)<=.01).sum())),dict(category='Regressed >1 cm',n=int((gain<-.01).sum()))]
write(S/'plot_sources/F39.csv',g);f,ax=plt.subplots(figsize=(7,4));ax.hist(gain,bins=80,color='#087f83');ax.axvline(0,color='#17273a');ax.set(xlabel='CV-HGB minus LSTM window ADE (m)',ylabel='Supported windows',title='Per-window improvement or regression');save(f,'F39','Paired error difference','plot_sources/paired_trajectory_errors.csv')
print('METRIC CHECKS',len(orig),len(checks),'tail',q[-2:],'counts',g,flush=True)
# Select most forecast-rich unused scene by count of eligible windows (not model errors).
video=read(P/'video_manifest.csv');fm=read(P/'frame_manifest.csv');pts=read(P/'trajectory_points.csv');used={r['scene'] for r in video}
sc=collections.Counter(z['scene'] for z in idx if z['scene'] not in used).most_common(1)[0][0]
scene_rows=collections.defaultdict(list)
for i,z in enumerate(idx):
 if z['scene']==sc:scene_rows[z['frame']].append(i)
timing={z['frame']:z for z in read(V/'phase67_scaling_motion_test/frame_timing.csv') if z['scene']==sc}
frames=sorted([z for z in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if z['camera']=='CAM_FRONT'],key=lambda z:int(z['frame']))
actor=collections.defaultdict(list)
for z in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv'):
 if z['status']=='observed':actor[z['frame']].append(z)
F=P/f'04_{sc}_all_actors';F.mkdir();(F/'camera_frames').mkdir();(F/'annotated_frames').mkdir()
def text(im,t,x,y,c=(245,245,245),s=.55,th=1):cv2.putText(im,t,(x,y),cv2.FONT_HERSHEY_SIMPLEX,s,c,th,cv2.LINE_AA)
rawpath=F/'camera_only.mp4';outpath=F/'camera_and_forecasts.mp4'
raw=cv2.VideoWriter(str(rawpath),cv2.VideoWriter_fourcc(*'mp4v'),2,(1600,900));out=cv2.VideoWriter(str(outpath),cv2.VideoWriter_fourcc(*'mp4v'),2,(1280,720));assert raw.isOpened() and out.isOpened()
focus_frames=0;ref_frames=0;pointrows=[];records=[];best=(0,None)
for z in frames:
 fr=z['frame'];src=DS/z['image'];assert sha(src)==z['sha256'];jp=F/'camera_frames'/f'{int(fr):03d}.jpg';shutil.copy2(src,jp);im=cv2.imread(str(jp));raw.write(im);assert sha(jp)==z['sha256']
 inds=scene_rows.get(fr,[]);ids={idx[i]['id'] for i in inds};focus_frames+=bool(inds);ref_frames+=any(ok[i] for i in inds)
 for ar in actor[fr]:
  bb=np.round(json.loads(ar['last_box'])).astype(int);active=ar['id'] in ids;c=(230,220,0) if active else (150,150,150)
  cv2.rectangle(im,tuple(bb[:2]),tuple(bb[2:]),c,3 if active else 2)
  if active:text(im,ar['id'],int(bb[0]),max(20,int(bb[1])-5),c,.75,2)
 can=np.full((720,1280,3),245,np.uint8);can[:68]=[53,38,20];can[68:548,:854]=cv2.resize(im,(854,480))
 text(can,f'Actual multi-actor scene | {sc} | Frame {int(fr):02d} | {len(inds)} eligible actor forecasts',14,29,s=.75,th=2)
 text(can,'Real camera keyframes | nominal 2 FPS playback | not inference throughput',14,53,s=.53)
 text(can,'Ego-aligned bird’s-eye view (m)'.replace('’',"'"),870,94,(30,40,50),.54)
 # x forward up, y left to left. Fixed viewport; crop lines to plot.
 left,right,top,bottom=880,1258,114,619;scale=4.5;origin=(1069,569)
 cv2.rectangle(can,(left,top),(right,bottom),(180,190,200),1)
 for x in [0,20,40,60,80,100]:
  y=round(origin[1]-x*scale)
  if top<=y<=bottom:cv2.line(can,(left,y),(right,y),(220,225,228),1);text(can,str(x),left+3,y-3,(70,80,90),.4)
 for y in [-40,-20,0,20,40]:
  x=round(origin[0]-y*scale);cv2.line(can,(x,top),(x,bottom),(220,225,228),1);text(can,str(y),x-9,bottom+15,(70,80,90),.4)
 cv2.rectangle(can,(origin[0]-5,origin[1]-8),(origin[0]+5,origin[1]+8),(30,40,50),-1);text(can,'EGO',origin[0]+9,origin[1]+4,(30,40,50),.42)
 text(can,'Forward ↑   left + / right -'.replace('↑','^'),886,653,(30,40,50),.49)
 shown=0
 if inds:
  Q=a['rotation'][inds[0]];ego=np.array([float(timing[fr]['ego_x']),float(timing[fr]['ego_y'])])
  assert np.max(np.abs(a['rotation'][inds]-Q))<1e-6
  for i in inds:
   z0=idx[i];aa=(anchor[i]-ego)@Q
   def pix(x):return tuple(np.rint([origin[0]-x[1]*scale,origin[1]-x[0]*scale]).astype(int))
   pix0=pix(aa)
   if left<=pix0[0]<=right and top<=pix0[1]<=bottom:
    shown+=1;cv2.circle(can,pix0,3,(30,40,50),-1);text(can,z0['id'],pix0[0]+4,pix0[1]-3,(30,40,50),.38)
   for m,col in [('cv_hgb',(131,127,8)),('lstm',(175,124,71))]:
    tr=(p[m][i]-ego)@Q;seq=np.vstack([aa,tr]);pp=[pix(x) for x in seq]
    for x,y in zip(pp,pp[1:]):
     visible,pa,pb=cv2.clipLine((left,top,right-left,bottom-top),x,y)
     if visible:cv2.line(can,pa,pb,col,2,cv2.LINE_AA)
    for k,x in enumerate(tr):pointrows.append(dict(case=4,scene=sc,frame=fr,id=z0['id'],method=m,step=k+1,elapsed_s=float(a['query_times'][i,k]),ego_forward_m=float(x[0]),ego_left_m=float(x[1]),anchor_forward_m=float(aa[0]),anchor_left_m=float(aa[1])))
 text(can,f'{shown}/{len(inds)} anchors in displayed BEV; paths may extend beyond viewport.',14,579,(30,40,50),.62)
 text(can,'Cyan box: eligible observed track | Gray box: other current observation',14,609,(30,40,50),.53)
 text(can,'Teal: expanded CV-HGB | Blue: LSTM | Black dots: measured anchors',14,639,(30,40,50),.53)
 text(can,'Frozen predictions only. Not future camera projections or a safety-qualified scene model.',14,676,(30,40,50),.51)
 png=F/'annotated_frames'/f'{int(fr):03d}.png';assert cv2.imwrite(str(png),can);out.write(can)
 if shown>best[0]:best=(shown,png)
 records.append(dict(case=4,scene=sc,frame=fr,timestamp_us=z['timestamp_us'],track_id='ALL',focus_observed=int(bool(inds)),forecast_available=int(bool(inds)),reference_supported=int(any(ok[i] for i in inds)),source_image=z['image'],raw_path=str(jp.relative_to(S)),sha256=sha(jp),annotated_path=str(png.relative_to(S))))
raw.release();out.release()
for path,kind in [(rawpath,'raw_camera_keyframe_video'),(outpath,'annotated_multi_actor_video')]:
 cap=cv2.VideoCapture(str(path));n=0
 while cap.read()[0]:n+=1
 fps=cap.get(cv2.CAP_PROP_FPS);cap.release();assert n==len(frames) and abs(fps-2)<.001
 video.append(dict(case=4,case_label='Multi-actor coverage',scene=sc,track_id='ALL',kind=kind,path=str(path.relative_to(S)),frames=n,playback_fps=2,playback_duration_s=n/2,forecast_frames=focus_frames,reference_supported_frames=ref_frames,sha256=sha(path)))
assert best[1] is not None
dest=S/'figures'/'real_scene_multi_actor_panel.png';shutil.copy2(best[1],dest);assets.append(dict(id='REAL04',title='Actual multi-actor camera and BEV prediction panel',kind='measured_overlay',path=str(dest.relative_to(S)),source='real_scene_videos/multi_actor_trajectory_points.csv'))
write(P/'multi_actor_trajectory_points.csv',pointrows);write(P/'frame_manifest.csv',fm+records);write(P/'video_manifest.csv',video);write(S/'review_asset_manifest.csv',assets)
qa={'confirmation_metric_checks':len(checks),'confirmation_max_abs_diff_m':max(z['abs_diff'] for z in checks),'original_metric_checks':len(orig),'original_max_abs_diff_m':max(z['abs_diff'] for z in orig),'window_counts':g,'tail':q,'range':rg,'history':hg,'class':cg,'log':lg,'multi_actor_scene':sc,'multi_actor_windows':sum(map(len,scene_rows.values())),'multi_actor_frames':len(frames),'multi_actor_frames_with_forecast':focus_frames,'multi_actor_max_visible_anchors':best[0],'scope':'Saved-array recomputation and descriptive slices, not new training or independent upstream inference.'}
(S/'additional_review_audit.json').write_text(json.dumps(qa,indent=2)+'\n')
status=json.loads((S/'review_status.json').read_text());status.update(assets=len(assets),real_scene_videos=len(video),raw_camera_frames=len(fm)+len(records),additional_review_audit='additional_review_audit.json',video_scope='Four full CAM_FRONT keyframe sequences, each raw and annotated; three individual cases and one high-coverage all-actor scene. Local only. No new inference.');(S/'review_status.json').write_text(json.dumps(status,indent=2)+'\n')
with (P/'README.md').open('a') as f:f.write(f'Additional multi-actor pair: {sc}, selected by maximum count of eligible actor windows among unused scenes, not by model error. Uses ego-aligned current world anchors and saved forecasts for all eligible actors. Fixed viewport; paths may leave it. Reference curves omitted to reduce clutter.\\n')
with (S/'README.md').open('a') as f:f.write('\\nAdditional audit: all published confirmation motion and absolute metrics recalculated; original final test aggregated from saved window metrics. New support, range, history, class, log, tail and paired-difference plots. Eight camera/overlay videos across four real scenes, original keyframes and trajectory CSVs retained.\\n')
shutil.copy2(Path(__file__),S/'audit_phase7_review_and_multi_actor_video.py')
inv=[dict(path=str(f.relative_to(S)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(S.rglob('*')) if f.is_file() and f.name!='inventory.csv'];write(S/'inventory.csv',inv)
for z in inv:
 f=S/z['path'];dst=W/z['path'];dst.parent.mkdir(parents=True,exist_ok=True)
 if not dst.exists() or sha(dst)!=z['sha256']:shutil.copy2(f,dst)
 assert sha(dst)==z['sha256']
shutil.copy2(S/'inventory.csv',W/'inventory.csv')
print('FINAL',len(assets),'assets',len(inv),'files',sum(z['bytes'] for z in inv),'bytes',len(video),'videos',len(fm)+len(records),'raw frames',flush=True)
print('MULTI',sc,sum(map(len,scene_rows.values())),focus_frames,best[0],flush=True)
