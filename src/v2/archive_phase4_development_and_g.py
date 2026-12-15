"""Verify and mirror complete development and exploratory surround evidence."""
from pathlib import Path
import csv,json,hashlib,collections,shutil,time
import numpy as np,cv2
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];V=R/'results/v2';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence')
cache=V/'phase4_development_cache';comp=V/'phase4_development_comparison'
G=V/'phase4g_feasibility';P=V/'phase4g_front_right_pilot';A=V/'phase4_development_archive'
A.mkdir(exist_ok=False)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows,fields=None):
 if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def dump(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
summary=json.loads((comp/'summary.json').read_text());cfg=json.loads((R/'configs/v2/phase4_split.json').read_text());names=[x['name'] for x in cfg['development_trainval']]
frames=read(cache/'frames.csv');ds=read(cache/'detections.csv');refs=read(cache/'references.csv');ms=read(cache/'measurements.csv')
assert len(frames)==806 and len(ds)==len(ms)
assert set(x['scene'] for x in frames)==set(names)
keys={(x['scene'],x['frame'],x['detection_id']) for x in ds};assert keys=={(x['scene'],x['frame'],x['detection_id']) for x in ms} and len(keys)==len(ds)
assert len({(x['scene'],x['frame']) for x in frames})==806
assert len(list(cache.glob('*/grids/*.npz')))==806
npz_count=0
for p in sorted(cache.glob('*/grids/*.npz')):
 with np.load(p,allow_pickle=False) as z:
  assert z['depth'].shape==(900,1600) and z['semantic'].shape==(900,1600) and z['occupied_surface'].shape==(160,100)
  assert np.isfinite(z['depth']).all() and set(np.unique(z['semantic']))<=set(range(4))
 npz_count+=1
 if npz_count%200==0:print('Development NPZ audit',npz_count,'/806',flush=True)
# Reconstruct event counts and reconcile source track output/detection links for all 260 scene runs.
packets=0
for scene in names:
 for label in summary:
  p=comp/scene
  metrics=json.loads((p/(label+'_metrics.json')).read_text())['filtered'];events=read(p/(label+'_events.csv'));tr=read(p/(label+'_tracks.csv'));counts=collections.Counter()
  for e in events:
   if e.get('reference_id') and e.get('track_id'):counts['tp']+=1
   elif e.get('reference_id'):counts['fn']+=1
   elif e.get('ignored')=='1':counts['ignored_predictions']+=1
   else:counts['fp']+=1
   counts['id_switches']+=int(e.get('id_switch',0) or 0);counts['fragments']+=int(e.get('fragment',0) or 0)
  assert all(counts[k]==metrics[k] for k in ['tp','fn','fp','ignored_predictions','id_switches','fragments'])
  assert len(tr)==metrics['pred']+metrics['ignored_predictions']
  assert all((r['scene'],str(r['frame']),str(r['detection_id'])) in keys for r in tr)
  packets+=1
print('All development packets verified',packets,flush=True)
# Save measured source-driven figures and scene-level comparisons.
plots=A/'plots';plots.mkdir()
rows=read(comp/'comparison.csv');write(plots/'comparison_source.csv',rows)
order=sorted(summary,key=lambda k:summary[k]['filtered']['HOTA'])
fig,ax=plt.subplots(figsize=(10,7));y=np.arange(len(order));w=.34
for i,k in enumerate(['HOTA','idf1']):
 v=[100*summary[n]['filtered'][k] for n in order];bars=ax.barh(y+(i-.5)*w,v,w,color=['#547180','#459282'][i],label=k.upper());ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
ax.set(yticks=y,yticklabels=order,xlabel='Score (%)',xlim=(0,53));ax.legend(frameon=False);ax.grid(axis='x',alpha=.2);ax.set_title('Development association benchmark | 20 scenes, 806 frames',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(plots/('development_identity_comparison.'+ext),dpi=200)
plt.close(fig)
fig,ax=plt.subplots(figsize=(10,7));v=[100*summary[n]['filtered']['mota'] for n in order];bars=ax.barh(y,v,color=['#459282' if z>=0 else '#b96d56' for z in v]);ax.bar_label(bars,fmt='%.1f',padding=4);ax.axvline(0,c='#475569');ax.set(yticks=y,yticklabels=order,xlabel='MOTA (%)',xlim=(-38,24));ax.grid(axis='x',alpha=.2);ax.set_title('Development error trade-off',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(plots/('development_mota.'+ext),dpi=200)
plt.close(fig)
scene_rows=[dict(scene=s,custom_hota=summary['custom_2d_high040']['scenes'][s]['HOTA'],bytetrack_hota=summary['bytetrack_4_high040']['scenes'][s]['HOTA'],delta=summary['custom_2d_high040']['scenes'][s]['HOTA']-summary['bytetrack_4_high040']['scenes'][s]['HOTA']) for s in names]
write(plots/'paired_scene_source.csv',scene_rows)
fig,ax=plt.subplots(figsize=(10,6));srows=sorted(scene_rows,key=lambda r:r['delta']);vals=[100*r['delta'] for r in srows];ax.barh(range(len(vals)),vals,color='#459282');ax.set(yticks=range(len(vals)),yticklabels=[r['scene'] for r in srows],xlabel='HOTA difference (percentage points)');ax.axvline(0,c='#475569');ax.grid(axis='x',alpha=.2);ax.set_title('Custom 2D minus matched-threshold ByteTrack by development scene',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(plots/('paired_development_hota.'+ext),dpi=200)
plt.close(fig)
# Actual cross-camera pair visual evidence.
gplots=P/'plots';gplots.mkdir();pairs=read(G/'camera_pair_overlap.csv');write(gplots/'overlap_source.csv',pairs)
labels=[r['camera_a'].replace('CAM_','')+' / '+r['camera_b'].replace('CAM_','') for r in pairs];vals=[int(r['overlapping_actor_observations']) for r in pairs]
fig,ax=plt.subplots(figsize=(10,7));ax.barh(range(len(vals)),vals,color='#547180');ax.set(yticks=range(len(vals)),yticklabels=labels,xlabel='Projected same-actor observations');ax.grid(axis='x',alpha=.2);ax.set_title('Six-camera geometric overlap | smoke scenes',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(gplots/('camera_overlap.'+ext),dpi=200)
plt.close(fig)
camrows={(r['scene'],r['frame'],r['camera']):r for r in read(P/'camera_frames.csv')}
tracks=collections.defaultdict(list)
for r in read(P/'local_tracks.csv'):tracks[r['scene'],r['frame'],r['camera']].append(r)
gids={(r['scene'],r['frame'],r['camera'],r['local_id']):r['global_id'] for r in read(P/'global_id_observations.csv') if r['variant']=='metric_only'}
pairs=read(P/'paired_links.csv');selected=[]
for typ in ['same','different','unverified']:
 rr=[r for r in pairs if r['variant']=='metric_only' and r['link_accepted']=='1' and r['evaluation']==typ]
 if rr:selected.append(rr[0])
vis=P/'visualizations';vis.mkdir();write(vis/'selection.csv',selected)
def draw(s,fr,focus=None):
 views=[]
 for cam,field in [('CAM_FRONT','front_local_id'),('CAM_FRONT_RIGHT','right_local_id')]:
  f=camrows[s,fr,cam];im=cv2.imread(str(Path('/home/michael/datasets/nuscenes')/f['path']));assert im is not None
  for r in tracks[s,fr,cam]:
   x1,y1,x2,y2=map(lambda k:int(float(r[k])),['x1','y1','x2','y2']);color=(90,190,110) if focus is None or r['local_id']==focus[field] else (160,160,160)
   cv2.rectangle(im,(x1,y1),(x2,y2),color,3);cv2.putText(im,'G'+gids[s,fr,cam,r['local_id']]+' / L'+r['local_id'],(x1,max(18,y1-3)),cv2.FONT_HERSHEY_SIMPLEX,.6,color,2)
  im=cv2.resize(im,(800,450));q=np.zeros((490,800,3),np.uint8);q[40:]=im;cv2.putText(q,cam+' | '+s+' frame '+fr,(10,26),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1);views.append(q)
 return np.concatenate(views,axis=1)
for r in selected:assert cv2.imwrite(str(vis/(r['evaluation']+'_'+r['scene']+'_'+r['frame']+'.jpg')),draw(r['scene'],r['frame'],r))
writer=cv2.VideoWriter(str(vis/'two_camera_metric_link_pilot.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),2,(1600,490));assert writer.isOpened()
for f in read(V/'phase4a_smoke/frames.csv'):writer.write(draw(f['scene'],f['frame']))
writer.release();cap=cv2.VideoCapture(str(vis/'two_camera_metric_link_pilot.mp4'));n=0
while True:
 ok,_=cap.read()
 if not ok:break
 n+=1
cap.release();assert n==81
# Copy exact source packets to Windows, hash originals and mirrors.
src=A/'source_scripts';src.mkdir()
for n in ['cache_phase4_development.py','run_phase4_development_comparison.py','drivescene_tracker.py','phase4_diagnostic_metrics.py','select_phase4_final_candidate.py','archive_phase4_development_and_g.py','audit_phase4g_multicamera.py','run_phase4g_front_right_pilot.py']:shutil.copy2(R/'src/v2'/n,src/n)
for n in ['phase4_split.json','phase4_detector_smoke.json','phase4_development_experiment.json','phase4_final_selection.json']:shutil.copy2(R/'configs/v2'/n,A/n)
shutil.copy2(V/'phase4cdef_smoke/measurement_uncertainty.json',A/'measurement_uncertainty.json')
shutil.copy2('/home/michael/DriveScene/results/v2/phase2_object_metric_xyz/object_metric_xyz_samples.csv',A/'uncertainty_source.csv')
dump(A/'verification.json',dict(development_frames=len(frames),detections=len(ds),reference_rows=len(refs),measurements=len(ms),npz_decoded=npz_count,scene_variant_packets=packets,events_reconciled=True,scope='Existing numerical outputs and matching events verified; not independent off-device backup. HOTA source arrays preserved. Source RGBs retained at original dataset root. Empty reference scene retained.'))
(A/'README.txt').write_text('Development only. 20 frozen scenes and 13 variants; all raw detector rows, geometry, NPZ dense depth/semantic/surface arrays, states, candidate costs, matching events and HOTA arrays retained. No parameter selection based on final holdout. See 04_phase4_development/cache, comparison, documentation.\\n')
def mirror(groups,dest):
 assert not dest.exists();dest.mkdir()
 inv=[]
 for key,root in groups:
  target=dest/key;shutil.copytree(root,target)
  for p in sorted(root.rglob('*')):
   if p.is_file():
    rel=p.relative_to(root);h=sha(p);assert h==sha(target/rel);inv.append(dict(path=str(Path(key)/rel),source=str(p),bytes=p.stat().st_size,sha256=h))
  print('Mirror verified',key,len(inv),'files',flush=True)
 write(dest/'inventory.csv',inv)
 return inv
i=mirror([('cache',cache),('comparison',comp),('documentation',A)],W/'04_phase4_development')
write(A/'archive_inventory.csv',i)
j=mirror([('feasibility',G),('pilot',P)],W/'05_phase4g_multicamera')
write(P/'archive_inventory.csv',j)
dump(A/'archive_summary.json',dict(development_files=len(i),development_bytes=sum(x['bytes'] for x in i),multicamera_files=len(j),multicamera_bytes=sum(x['bytes'] for x in j),mirror_verified=True))
print('DEVELOPMENT AND G ARCHIVE COMPLETE',len(i),sum(x['bytes'] for x in i),len(j),sum(x['bytes'] for x in j),flush=True)
