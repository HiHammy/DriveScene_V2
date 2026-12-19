from pathlib import Path
import csv,json,hashlib,shutil,collections
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import cv2
from phase4_diagnostic_metrics import assign,valid
R=Path(__file__).resolve().parents[2];I=R/'results/v2/phase4a_smoke';O=R/'results/v2/phase4b_bytetrack_smoke'
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence/02_phase4b_bytetrack_smoke')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
j=json.loads((O/'summary.json').read_text());cfg=json.loads((O/'config.json').read_text())
assert all(sha(I/n)==v for n,v in cfg['source_hashes'].items())
assert all(not v['differences'] for v in j.values())
assert all(not v['differences'] for v in json.loads((O/'metric_crosscheck_synthetic.json').read_text()).values())
def obj(r,idk):return dict(id=r[idk],class_id=int(r['class_id']),box=[float(r[k]) for k in ['x1','y1','x2','y2']])
frames=read(I/'frames.csv');refs=collections.defaultdict(list);dets=collections.defaultdict(list)
for r in read(I/'references.csv'):refs[r['scene'],r['frame']].append(r)
for r in read(I/'detections.csv'):dets[r['scene'],r['frame']].append(r)
raw=[]
for threshold in [.10,.25]:
 c=collections.Counter()
 for f in frames:
  k=f['scene'],f['frame'];g=[obj(r,'instance_id') for r in refs[k] if r['status']=='eligible'];ig=[obj(r,'instance_id') for r in refs[k] if r['status']!='eligible'];p=[obj(r,'detection_id') for r in dets[k] if float(r['confidence'])>=threshold]
  m=assign(g,p);used={b for a,b in m};ign={i for i,x in enumerate(p) if i not in used and any(valid(z,x,.5) for z in ig)}
  c.update(dict(gt=len(g),pred=len(p),matched=len(m),missed=len(g)-len(m),unmatched=len(p)-len(m)-len(ign),ignored=len(ign)))
 raw.append(dict(threshold=threshold,**c,recall=c['matched']/c['gt']))
write(O/'detector_threshold_context.csv',raw)
print('Detector threshold comparison',raw,flush=True)
for name,v in j.items():
 rows=read(O/(name+'_tracks.csv'));events=read(O/(name+'_events.csv'));c=collections.Counter()
 assert len(rows)==v['output_rows']
 for e in events:
  if e['reference_id'] and e['track_id']:c['tp']+=1
  elif e['reference_id']:c['fn']+=1
  elif int(e['ignored']):c['ignored_predictions']+=1
  else:c['fp']+=1
  c['id_switches']+=int(e['id_switch']);c['fragments']+=int(e['fragment'])
 assert all(c[k]==v['diagnostic'][k] for k in c)
 print('Event count reconstruction passed',name,flush=True)
# Save plot data directly from summary. 
P=O/'plots';P.mkdir(exist_ok=True);names=list(j)
data=[dict(variant=n,**j[n]['diagnostic']) for n in names];write(P/'tracking_comparison_source.csv',data)
fig,ax=plt.subplots(figsize=(9,4.4));x=np.arange(2);w=.32
for i,k in enumerate(['idf1','mota']):
 vals=[100*j[n]['diagnostic'][k] for n in names]
 bars=ax.bar(x+(i-.5)*w,vals,w,label=k.upper(),color=['#547180','#459282'][i]);ax.bar_label(bars,fmt='%.2f%%',padding=3)
ax.set(xticks=x,xticklabels=['4-frame lost buffer','30-frame library default'],ylabel='Score (%)',ylim=(0,36));ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);ax.set_title('ByteTrack smoke-test baseline | 81 frames',fontweight='bold');fig.tight_layout()
for ext in ['png','svg']:fig.savefig(P/('baseline_metrics.'+ext),dpi=200)
plt.close(fig)
# Faithful static redraw of the previously requested single-panel Kalman illustration.
G=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Planning_Graphics/01_conceptual_diagrams');G.mkdir(parents=True,exist_ok=True)
fig,ax=plt.subplots(figsize=(8,5.5));ax.set(xlim=(0,10),ylim=(0,7),aspect='equal');ax.set_xticks(np.arange(0,11));ax.set_yticks(np.arange(0,8));ax.grid(alpha=.17);ax.tick_params(labelbottom=False,labelleft=False,length=0)
for spine in ax.spines.values():spine.set_visible(False)
pred=(5,3.7);meas=(6,4.7);post=(5.6,4.2)
for p,w,h,c,style in [(pred,3.8,2.8,'#547180','--'),(meas,2.1,1.75,'#b68349','--'),(post,1.3,1.1,'#459282','-')]:
 ax.add_patch(Ellipse(p,w,h,facecolor=c,edgecolor=c,alpha=.14));ax.add_patch(Ellipse(p,w,h,fill=False,edgecolor=c,linestyle=style,lw=1.8));ax.scatter(*p,c=c,s=60,zorder=5)
ax.plot([1.7,3.3,pred[0]],[1.3,2.5,pred[1]],'--',c='#547180',lw=2);ax.scatter([1.7,3.3],[1.3,2.5],c='#7a858b',s=50)
ax.text(2.3,4.4,'Prediction',c='#547180',fontsize=12)
ax.text(6.25,5.85,'New measurement',c='#96652e',fontsize=12,ha='center')
ax.annotate('Updated estimate\nReduced uncertainty',xy=post,xytext=(8,2.6),ha='center',fontsize=11,color='#36796e',arrowprops=dict(arrowstyle='->',color='#36796e'))
ax.set_title('Kalman filter: prediction and measurement update',fontsize=15,fontweight='bold',pad=14)
fig.text(.5,.035,'Conceptual illustration; uncertainty regions are not measured covariance.',ha='center',fontsize=10,color='#53636b');fig.tight_layout(rect=[0,.07,1,1])
for ext in ['png','svg']:
 dest=P/('kalman_prediction_measurement_update.'+ext);fig.savefig(dest,dpi=200);shutil.copy2(dest,G/('07_kalman_prediction_measurement_update.'+ext))
plt.close(fig)
# Source and configuration preservation
src=O/'source_scripts';src.mkdir(exist_ok=True)
for name in ['run_phase4b_bytetrack_smoke.py','phase4_diagnostic_metrics.py','archive_phase4b.py']:shutil.copy2(R/'src/v2'/name,src/name)
inputdir=O/'frozen_inputs';inputdir.mkdir(exist_ok=True)
for n in ['frames.csv','references.csv','detections.csv','frame_geometry.json','source_image_hashes.csv']:shutil.copy2(I/n,inputdir/n)
(O/'README.txt').write_text('Phase 4B smoke benchmark on frozen Phase 4A data. Both ByteTrack variants use original detections, no new neural inference. All metric values computed against projected cuboids; not official nuScenes scores. 4 frames is nominal 2 seconds at 2 Hz; 30 frames is library default. motmetrics uses same ignore filtering, independently computes matching and identity metrics. HOTA not implemented. Low-confidence output count zero; no inference that ByteTrack never uses them elsewhere. Original algorithm internal costs not logged; state means and covariance preserved. Kalman diagram is a static schematic redraw, not exact chat image.\\n')
for p in O.rglob('*.png'):
 with Image.open(p) as im:im.verify()
for p in O.rglob('*.jpg'):
 with Image.open(p) as im:im.verify()
files=[p for p in O.rglob('*') if p.is_file() and p.name!='inventory.csv']
write(O/'inventory.csv',[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)])
assert not W.exists();shutil.copytree(O,W)
for p in O.rglob('*'):
 if p.is_file():assert sha(p)==sha(W/p.relative_to(O))
print('Archived',len(files)+1,'files',sum(p.stat().st_size for p in O.rglob('*') if p.is_file()),'bytes',flush=True)
