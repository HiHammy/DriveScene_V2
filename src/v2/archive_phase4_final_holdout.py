"""Phase4 final holdout evidence verification and archival. No inference or tuning."""
from pathlib import Path
import csv,json,hashlib,collections,shutil
import numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[2];O=R/'results/v2/phase4_final_holdout';D=Path('/home/michael/datasets/nuscenes_trainval');W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/06_phase4_final_holdout')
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
j=json.loads((O/'summary.json').read_text());cfg=json.loads((R/'configs/v2/phase4_split.json').read_text());names=[x['name'] for x in cfg['sealed_holdout_trainval']];variants=list(j['results']);assert len(names)==20 and len(variants)==4
nframes=ndets=nrefs=packets=0
for name in names:
 p=O/name;frames=read(p/'frames.csv');dets=read(p/'detections.csv');refs=read(p/'references.csv');keys={(r['frame'],r['detection_id']) for r in dets}
 nframes+=len(frames);ndets+=len(dets);nrefs+=len(refs)
 for f in frames:assert sha(D/f['image'])==f['sha256']
 for v in variants:
  tracks=read(p/(v+'_tracks.csv'));ev=read(p/(v+'_events.csv'));m=json.loads((p/(v+'_metrics.json')).read_text())['diagnostic']
  c=collections.Counter()
  for e in ev:
   if e.get('reference_id') and e.get('track_id'):c['tp']+=1
   elif e.get('reference_id'):c['fn']+=1
   elif e.get('ignored')=='1':c['ignored_predictions']+=1
   else:c['fp']+=1
   c['id_switches']+=int(e.get('id_switch',0) or 0);c['fragments']+=int(e.get('fragment',0) or 0)
  assert all(c[k]==m[k] for k in ['tp','fn','fp','ignored_predictions','id_switches','fragments'])
  assert len(tracks)==m['pred']+m['ignored_predictions'] and all((x['frame'],x['detection_id']) in keys for x in tracks)
  packets+=1
assert nframes==803 and packets==80
# Independent motmetrics aggregate with the same reference-ignore filtering.
ind=[]
for v,x in j['results'].items():
 keys=['num_objects','num_predictions','num_detections','num_misses','num_false_positives','num_switches','num_fragmentations','idtp','idfp','idfn'];s={k:sum(q[k] or 0 for q in x['motmetrics_scenes'].values()) for k in keys}
 ind.append(dict(variant=v,**s,idf1=2*s['idtp']/(2*s['idtp']+s['idfp']+s['idfn']),mota=1-(s['num_misses']+s['num_false_positives']+s['num_switches'])/s['num_objects']))
write(O/'motmetrics_aggregate.csv',ind)
dump(O/'metric_discrepancies.json',j['metric_differences'])
plots=O/'plots';plots.mkdir();a=j['results']['custom_2d_high040']['filtered'];b=j['results']['bytetrack_4_high040']['filtered']
rows=[dict(variant=v,**x['filtered']) for v,x in j['results'].items()];write(plots/'comparison_source.csv',rows)
fig,ax=plt.subplots(figsize=(9,4.8));x=np.arange(3);w=.35
for i,(lab,m,d,col) in enumerate([('ByteTrack 0.40',b,ind[1],'#547180'),('Custom 2D 0.40',a,ind[0],'#459282')]):
 vals=[m['HOTA']*100,m['idf1']*100,d['mota']*100];bars=ax.bar(x+(i-.5)*w,vals,w,label=lab,color=col);ax.bar_label(bars,fmt='%.2f%%',padding=3)
ax.set(xticks=x,xticklabels=['HOTA','IDF1','MOTA (motmetrics)'],ylabel='Score (%)',ylim=(0,45));ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);ax.set_title('Frozen Phase 4 holdout | 20 scenes, 803 frames',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(plots/('final_holdout_metrics.'+ext),dpi=200)
plt.close(fig)
sr=[dict(scene=s,custom_hota=j['results'][variants[0]]['scenes'][s]['HOTA'],byte_hota=j['results'][variants[1]]['scenes'][s]['HOTA'],delta=j['results'][variants[0]]['scenes'][s]['HOTA']-j['results'][variants[1]]['scenes'][s]['HOTA']) for s in names];write(plots/'paired_scene_source.csv',sr)
fig,ax=plt.subplots(figsize=(9,6));rr=sorted(sr,key=lambda r:r['delta']);ax.barh(range(len(rr)),[100*r['delta'] for r in rr],color='#459282');ax.set(yticks=range(len(rr)),yticklabels=[r['scene'] for r in rr],xlabel='HOTA difference (percentage points)');ax.axvline(0,c='#475569');ax.grid(axis='x',alpha=.2);ax.set_title('Paired final holdout: custom 2D minus ByteTrack',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(plots/('paired_holdout_hota.'+ext),dpi=200)
plt.close(fig)
# Post-hoc good/median/poor scenes with nonempty eligible reference support.
eligible=[r for r in sr if j['results'][variants[0]]['scenes'][r['scene']]['gt']>=25]
eligible.sort(key=lambda r:r['custom_hota']);chosen=[('better',eligible[-1]),('typical',eligible[len(eligible)//2]),('poor',eligible[0])]
vis=O/'representative_videos';vis.mkdir()
sel=[]
for typ,r in chosen:
 s=r['scene'];p=O/s;f=read(p/'frames.csv');g=collections.defaultdict(list)
 for z in read(p/'references.csv'):
  if z['status']=='eligible':g[z['frame']].append(z)
 tr={}
 for v in variants[:2]:
  tr[v]=collections.defaultdict(list)
  for z in read(p/(v+'_tracks.csv')):tr[v][z['frame']].append(z)
 writer=cv2.VideoWriter(str(vis/(typ+'_'+s+'.mp4')),cv2.VideoWriter_fourcc(*'mp4v'),2,(1600,490));assert writer.isOpened()
 for z in f:
  im=cv2.imread(str(D/z['image']));assert im is not None;panels=[]
  for v,t in [(variants[1],'ByteTrack'),(variants[0],'Custom 2D')]:
   q=im.copy()
   for b in g[z['frame']]:
    x1,y1,x2,y2=map(lambda k:int(float(b[k])),['x1','y1','x2','y2']);cv2.rectangle(q,(x1,y1),(x2,y2),(180,145,80),2)
   for b in tr[v][z['frame']]:
    x1,y1,x2,y2=map(lambda k:int(float(b[k])),['x1','y1','x2','y2']);cv2.rectangle(q,(x1,y1),(x2,y2),(75,210,110),3);cv2.putText(q,'ID '+b['track_id'],(x1,max(18,y1-4)),cv2.FONT_HERSHEY_SIMPLEX,.65,(75,210,110),2)
   q=cv2.resize(q,(800,450));canvas=np.zeros((490,800,3),np.uint8);canvas[40:]=q;cv2.putText(canvas,f"{t} | {s} frame {z['frame']}",(10,26),cv2.FONT_HERSHEY_SIMPLEX,.65,(240,240,240),1);panels.append(canvas)
  pic=np.concatenate(panels,axis=1);writer.write(pic)
  if int(z['frame']) in (0,len(f)//2,len(f)-1):assert cv2.imwrite(str(vis/(typ+'_'+s+'_'+z['frame']+'.jpg')),pic)
 writer.release();cap=cv2.VideoCapture(str(vis/(typ+'_'+s+'.mp4')));num=0
 while True:
  ok,_=cap.read()
  if not ok:break
  num+=1
 cap.release();assert num==len(f)
 sel.append(dict(category=typ,**r,frames=len(f),selection='post-hoc custom HOTA rank; >=25 eligible reference observations; no model changes'))
write(vis/'selection.csv',sel)
src=O/'source_scripts';src.mkdir()
for n in ['run_phase4_final_holdout.py','drivescene_tracker.py','phase4_diagnostic_metrics.py','archive_phase4_final_holdout.py','prepare_phase4_smoke_reference.py']:shutil.copy2(R/'src/v2'/n,src/n)
for n in ['phase4_final_selection.json','phase4_detector_smoke.json','phase4_split.json']:shutil.copy2(R/'configs/v2'/n,O/n)
dump(O/'verification.json',dict(frames=nframes,raw_detections=ndets,reference_rows=nrefs,scene_variant_packets=packets,source_image_hashes_verified=nframes,event_counts_reconciled=True,independent_metric_difference_packets=len(j['metric_differences']),representative_videos=sel,holdout_consumed=True))
(O/'README.txt').write_text('Frozen final holdout; 803 keyframes, 20 reserved log-disjoint scenes. Candidate custom 2D confidence .40, no parameter changes. HOTA from TrackEval and independent motmetrics results with shared diagnostic reference ignore filtering. Three scene/configuration packets differ in ID switch or fragmentation counts; preserved in metric_discrepancies.json. Original RGB data retained at dataset root, source hashes verified. Representative videos selected post hoc for documentation, 2fps export not runtime. No full 3D/official nuScenes tracking claims.\\n')
files=[p for p in O.rglob('*') if p.is_file() and p.name!='inventory.csv']
write(O/'inventory.csv',[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)])
assert not W.exists();shutil.copytree(O,W)
for p in O.rglob('*'):
 if p.is_file():assert sha(p)==sha(W/p.relative_to(O))
print('FINAL HOLDOUT ARCHIVE VERIFIED',len(files)+1,'files',sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),'bytes',flush=True)
