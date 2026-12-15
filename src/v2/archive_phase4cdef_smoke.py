"""Archive and diagnose Phase4C-F smoke; measured figures/video and exact inputs."""
from pathlib import Path
import csv,json,hashlib,collections,shutil
import numpy as np,cv2
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4a_smoke';G=R/'results/v2/phase4_geometry_smoke';O=R/'results/v2/phase4cdef_smoke'
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/03_phase4cdef_smoke')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
summary=json.loads((O/'summary.json').read_text());variants=[k for k in summary if not k.startswith('bytetrack')]
frames=read(I/'frames.csv');ref=collections.defaultdict(list)
for r in read(I/'references.csv'):ref[r['scene'],r['frame']].append(r)
rawdet={ (r['scene'],r['frame'],r['detection_id']):r['status'] for r in read(I/'detection_match_events.csv') if r['detection_id']!=''}
diag=[];allrows=[]
for name in variants:
 tracks=read(O/(name+'_tracks.csv'));events=read(O/(name+'_events.csv'))
 e={(r['scene'],r['frame'],r['track_id']):('ignored' if r.get('ignored')=='1' else 'matched' if r['reference_id'] else 'unmatched') for r in events if r['track_id']}
 er={(r['scene'],r['frame'],r['track_id']):('ignored' if r.get('ignored')=='1' else 'matched' if r['reference_id'] else 'unmatched') for r in read(O/(name+'_raw_box_events.csv')) if r['track_id']}
 c=collections.Counter()
 for r in tracks:
  k=r['scene'],r['frame'],r['track_id'];ds=rawdet[k[:2]+(r['detection_id'],)];status=e[k];rs=er[k];confidence='low' if float(r['confidence'])<.25 else 'high';c[confidence,ds,status,rs]+=1
  allrows.append(dict(variant=name,scene=k[0],frame=k[1],track_id=k[2],detection_id=r['detection_id'],confidence=r['confidence'],raw_detector_status=ds,filtered_track_status=status,raw_box_track_status=rs))
 for (conf,ds,fs,rs),count in sorted(c.items()):diag.append(dict(variant=name,confidence_group=conf,detector_status=ds,filtered_status=fs,raw_box_status=rs,count=count))
 assert sum(c.values())==len(tracks)
 assert sum(n for (conf,ds,fs,rs),n in c.items() if fs=='matched')==summary[name]['filtered']['tp']
 print(name,'low confidence unmatched',sum(n for (conf,ds,fs,rs),n in c.items() if conf=='low' and fs=='unmatched'),'unmatched originating unmatched detector',sum(n for (conf,ds,fs,rs),n in c.items() if ds=='unmatched' and fs=='unmatched'),'raw matched -> filtered unmatched',sum(n for (conf,ds,fs,rs),n in c.items() if rs=='matched' and fs=='unmatched'),flush=True)
write(O/'output_failure_events.csv',allrows);write(O/'output_failure_summary.csv',diag)
P=O/'plots';P.mkdir(exist_ok=True)
order=['bytetrack_cadence_aware_4_frames','custom_2d','metric_only','hybrid','hybrid_semantic','hybrid_surface','hybrid_both'];labels=['ByteTrack','Custom 2D','Metric only','Hybrid','+ semantics','+ surface','+ both']
fig,ax=plt.subplots(figsize=(10,5));x=np.arange(len(order));w=.35
for i,key in enumerate(['idf1','HOTA']):
 vals=[100*summary[k]['filtered'][key] for k in order];bars=ax.bar(x+(i-.5)*w,vals,w,label=key.upper(),color=['#547180','#459282'][i]);ax.bar_label(bars,fmt='%.1f',fontsize=9,padding=2)
ax.set(xticks=x,xticklabels=labels,ylabel='Score (%)',ylim=(0,53));ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);ax.set_title('Phase 4 smoke-test association comparison (81 frames)',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(P/('identity_comparison.'+ext),dpi=200)
plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.5));v=[100*summary[k]['filtered']['mota'] for k in order];bars=ax.bar(x,v,color=['#459282' if y>=0 else '#b96d56' for y in v]);ax.bar_label(bars,fmt='%.1f',padding=3);ax.axhline(0,c='#475569',lw=1);ax.set(xticks=x,xticklabels=labels,ylabel='MOTA (%)',ylim=(-55,22));ax.grid(axis='y',alpha=.2);ax.set_title('False-positive and missed-observation trade-off',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(P/('mota_comparison.'+ext),dpi=200)
plt.close(fig)
shutil.copy2(O/'comparison.csv',P/'chart_source.csv')
# Measured side-by-side 81-frame video, same images and timestamps; 2fps export not runtime.
B=R/'results/v2/phase4b_bytetrack_smoke'
def trackby(p):
 g=collections.defaultdict(list)
 for r in read(p):g[r['scene'],r['frame']].append(r)
 return g
bs=trackby(B/'cadence_aware_4_frames_tracks.csv');cs=trackby(O/'custom_2d_tracks.csv');hs=trackby(O/'hybrid_tracks.csv')
V=O/'visualizations';V.mkdir(exist_ok=True)
writer=cv2.VideoWriter(str(V/'smoke_bytetrack_custom2d_hybrid.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),2,(1920,400));assert writer.isOpened()
for f in frames:
 k=f['scene'],f['frame'];im=cv2.imread(str(Path('/home/michael/datasets/nuscenes')/f['image']));assert im is not None
 views=[]
 for title,group in [('ByteTrack',bs),('Custom 2D',cs),('Hybrid',hs)]:
  q=im.copy()
  for r in ref[k]:
   if r['status']!='eligible':continue
   x1,y1,x2,y2=map(lambda x:int(float(r[x])),['x1','y1','x2','y2']);cv2.rectangle(q,(x1,y1),(x2,y2),(180,145,80),2)
  for r in group[k]:
   x1,y1,x2,y2=map(lambda x:int(float(r[x])),['x1','y1','x2','y2']);cv2.rectangle(q,(x1,y1),(x2,y2),(75,210,110),3);cv2.putText(q,'ID '+r['track_id'],(x1,max(18,y1-3)),cv2.FONT_HERSHEY_SIMPLEX,.65,(75,210,110),2)
  q=cv2.resize(q,(640,360));canvas=np.zeros((400,640,3),np.uint8);canvas[40:]=q;cv2.putText(canvas,f"{title} | {k[0]} frame {k[1]}",(8,26),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1,cv2.LINE_AA);views.append(canvas)
 view=np.concatenate(views,axis=1);writer.write(view)
 if int(f['frame']) in (0,20,39):assert cv2.imwrite(str(V/(k[0]+'_'+k[1]+'.jpg')),view)
writer.release();cap=cv2.VideoCapture(str(V/'smoke_bytetrack_custom2d_hybrid.mp4'));count=0
while True:
 ok,_=cap.read()
 if not ok:break
 count+=1
cap.release();assert count==81
# Geometry array archive: exact complete original NPZ per frame, not reduced heatmaps.
dest=O/'geometry_cache';assert not dest.exists();shutil.copytree(G,dest)
for p in G.rglob('*'):
 if p.is_file():assert sha(p)==sha(dest/p.relative_to(G))
for p in (dest/'grids').glob('*.npz'):
 with np.load(p,allow_pickle=False) as z:
  assert z['depth'].shape==(900,1600) and z['semantic'].shape==(900,1600) and z['occupied_surface'].shape==(160,100)
src=O/'source_scripts';src.mkdir(exist_ok=True)
for n in ['drivescene_tracker.py','cache_phase4_geometry_smoke.py','run_phase4cdef_smoke.py','archive_phase4cdef_smoke.py','phase4_diagnostic_metrics.py']:shutil.copy2(R/'src/v2'/n,src/n)
shutil.copy2('/home/michael/DriveScene/results/v2/phase2_object_metric_xyz/object_metric_xyz_samples.csv',O/'uncertainty_source.csv')
frozen=O/'frozen_inputs';frozen.mkdir(exist_ok=True)
for n in ['frames.csv','references.csv','detections.csv','frame_geometry.json','source_image_hashes.csv','detection_match_events.csv']:shutil.copy2(I/n,frozen/n)
(O/'README.txt').write_text('Smoke-only exploratory comparison, not final model selection. All architectures use same detections, same projected reference, same class-aware evaluation. HOTA uses TrackEval 1.0.0 with shared ignore preprocessing; this is not official nuScenes. Raw-box output is diagnostic. Candidate costs and state snapshots, raw numerical depth/semantics/surface arrays, uncertainty source CSV and original frame hash pointers retained. Video playback at 2fps, not runtime. Context is soft attenuation of metric evidence using Phase1 road fraction or Phase3 occupied-surface neighbor support; not full spatial fusion. No neural training.\\n')
files=[p for p in O.rglob('*') if p.is_file() and p.name!='inventory.csv']
write(O/'inventory.csv',[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)])
assert not W.exists();shutil.copytree(O,W)
for p in O.rglob('*'):
 if p.is_file():assert sha(p)==sha(W/p.relative_to(O))
print('SMOKE ARCHIVE VERIFIED',len(files)+1,'files',sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),'bytes',flush=True)
