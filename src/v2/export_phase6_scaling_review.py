"""Phase6 append-only scaling review graphics and raw sources. No PDF changes."""
from pathlib import Path
import csv,json,hashlib,shutil,collections
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[2];V=R/'results/v2';A=V/'phase67_scaling_models';O=V/'phase67_scaling_confirmation';D=V/'phase67_scaling_data_test';S=V/'phase6_scaling_review_graphics';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Scaling_Review')
assert not S.exists() and not W.exists()
for n in ['figures','tables','equations','plot_sources','camera_originals','camera_overlays']:(S/n).mkdir(parents=True,exist_ok=True)
navy='#17324c';teal='#16877c';gray='#8497ab';gold='#d3a34c';blue='#557eb2';red='#b95850'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':navy,'text.color':navy,'figure.facecolor':'white','savefig.facecolor':'white','axes.grid':True,'grid.alpha':.18})
assets=[]
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(fig,id,title,source,folder='figures'):
 p=S/folder/(id+'.png');fig.savefig(p,dpi=170,bbox_inches='tight');plt.close(fig);assets.append(dict(id=id,title=title,path=str(p.relative_to(S)),source=source))
def table(id,title,header,rows):
 p=S/'plot_sources'/(id+'.csv');write(p,[dict(zip(header,r)) for r in rows])
 f,ax=plt.subplots(figsize=(min(11,max(7,len(header)*1.8)),max(1.8,.43*len(rows)+1.1)));ax.axis('off');ax.set_title(title,loc='left',pad=12)
 tb=ax.table(cellText=rows,colLabels=header,cellLoc='center',loc='center');tb.auto_set_font_size(False);tb.set_fontsize(9);tb.scale(1,1.45)
 for (i,j),c in tb.get_celld().items():
  c.set_edgecolor('#d7e1e8');c.set_facecolor(navy if i==0 else '#edf5f6' if i%2==0 else 'white')
  if i==0:c.set_text_props(color='white',weight='bold')
 save(f,id,title,str(p.relative_to(S)),'tables')
def chart(id,title,x,series,ylab,source,kind='bar'):
 f,ax=plt.subplots(figsize=(8,4.3));n=len(x)
 if kind=='line':
  for label,y,color in series:ax.plot(x,y,'o-',lw=2.4,label=label,color=color)
 else:
  w=.8/len(series);xx=np.arange(n)
  for k,(label,y,color) in enumerate(series):ax.bar(xx+(k-(len(series)-1)/2)*w,y,w,label=label,color=color)
  ax.set_xticks(xx,x)
 ax.set_title(title,loc='left');ax.set_ylabel(ylab);ax.set_ylim(bottom=0)
 if len(series)>1:ax.legend(frameon=False,fontsize=9)
 save(f,id,title,source)
counts=read(A/'sample_counts.csv');lc=read(A/'learning_curve_velocity.csv');cm=read(O/'velocity_metrics.csv');ci=read(O/'paired_log_bootstrap.csv')
for p in [A/'sample_counts.csv',A/'learning_curve_velocity.csv',A/'original32_parity.json',O/'velocity_metrics.csv',O/'paired_log_bootstrap.csv',V/'phase67_scaling_audit/summary.json',R/'configs/v2/phase67_scaling_split.json',R/'configs/v2/phase67_scaling_model_protocol.json',A/'train_selection.json']:
 shutil.copy2(p,S/'plot_sources'/p.name)
summ={n:json.loads((V/f'phase67_scaling_data_{n}'/'summary.json').read_text()) for n in ['train','development','test']}
for n,v in summ.items():(S/'plot_sources'/f'{n}_summary.json').write_text(json.dumps(v,indent=2))
def get(rows,method,group='all',part=None,size=None):
 return next(r for r in rows if r['method']==method and r['group']==group and (part is None or r['partition']==part) and (size is None or int(r['size'])==size))
def vals(r):return [float(r['vector_mae_mps']),float(r['closing_mae_mps'])]
def fmt(v):return f'{v:.3f}'
chart('S6-01','Labeled velocity training samples',['Original 32','Expanded 194'],[('Samples',[3454,18846],teal)],'Samples','sample_counts.csv')
f,ax=plt.subplots(figsize=(8,2.5));start=0
for n,c in [('train',teal),('development',gold),('test',blue)]:
 a=summ[n];ax.barh(0,a['scenes'],left=start,color=c,height=.4,label=n.title());ax.text(start+a['scenes']/2,0,str(a['scenes']),ha='center',va='center',color='white',weight='bold');start+=a['scenes']
ax.set_title('Frozen recording-log-disjoint partition',loc='left');ax.set_yticks([]);ax.set_xlabel('Scenes');ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,-.3));save(f,'S6-02','Expanded experimental split','train/development/test_summary.json')
f,ax=plt.subplots(figsize=(7,5.8));ax.axis('off');labels=['194 cached scenes: frozen perception','Frozen DS-A tracking + TTL2 actor state','46 causal motion and geometry features','Nested training sizes: 32 / 64 / 128 / 194','Fixed HGB: separate fit at each size','Common development: 1,727 reference samples']
for j,l in enumerate(labels):
 y=.91-j*.164;ax.text(.5,y,l,ha='center',va='center',bbox=dict(boxstyle='round,pad=.55',fc='#edf5f6',ec=teal),transform=ax.transAxes)
 if j<5:ax.annotate('',(.5,y-.125),(.5,y-.04),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',color=gray,lw=1.6))
save(f,'S6-03','Controlled scaling pipeline','phase67_scaling_model_protocol.json')
sizes=[32,64,128,194];dev=[get(lc,'hgb',part='development',size=n) for n in sizes]
chart('S6-04','Measured development learning curves',sizes,[('Vector MAE',[vals(r)[0] for r in dev],teal),('Closing MAE',[vals(r)[1] for r in dev],blue)],'MAE (m/s)','learning_curve_velocity.csv','line')
f,ax=plt.subplots(figsize=(8,4));ax.imshow(np.eye(12),cmap=matplotlib.colors.ListedColormap([teal,gold]),aspect='auto');ax.set_xticks(range(12),range(1,13));ax.set_yticks(range(12),range(1,13));ax.set_xlabel('Recording log');ax.set_ylabel('Validation fold');ax.set_title('Leave-one-recording-log-out validation',loc='left');ax.grid(False)
from matplotlib.patches import Patch,Rectangle
ax.legend(handles=[Patch(color=teal,label='Fit'),Patch(color=gold,label='Held out')],loc='upper center',bbox_to_anchor=(.5,-.18),ncol=2,frameon=False);save(f,'S6-05','All 12 conceptual log folds (chat slider states)','phase67_scaling_split.json')
for fold in range(12):
 f,ax=plt.subplots(figsize=(8,1.4));ax.axis('off')
 for j in range(12):ax.add_patch(Rectangle((j/12,.25),.078,.4,transform=ax.transAxes,color=gold if j==fold else teal));ax.text((j+.46)/12,.45,str(j+1),ha='center',va='center',color='white',transform=ax.transAxes)
 ax.set_title(f'Fold {fold+1}: log {fold+1} held out',loc='left');save(f,f'S6-05-state-{fold+1:02d}','Conceptual slider state','phase67_scaling_split.json')
methods=['zero','cv_kf','old_hgb','hgb'];names=['Zero velocity','CV Kalman','Original HGB','Expanded HGB'];colors=[gray,blue,gold,teal]
chart('S6-06','Fresh confirmation: velocity and closing error',names,[('Vector MAE',[vals(get(cm,m))[0] for m in methods],teal),('Closing MAE',[vals(get(cm,m))[1] for m in methods],blue)],'MAE (m/s)','velocity_metrics.csv')
groups=['stationary','slow','moving'];chart('S6-07','Error by motion category',[g.title() for g in groups],[(n,[vals(get(cm,m,g))[0] for g in groups],c) for m,n,c in zip(methods,names,colors)],'Vector MAE (m/s)','velocity_metrics.csv')
idx=read(D/'velocity_index.csv');d=np.load(D/'velocity.npz');p=np.load(O/'predictions.npz');truth=np.einsum('nij,nj->ni',d['Q'],d['Y']);old=p['old_velocity'];new=p['new_velocity'];a=np.linalg.norm(old-truth,axis=1);b=np.linalg.norm(new-truth,axis=1);valid=np.isfinite(a);r=d['X'][:,5];speed=np.linalg.norm(truth,axis=1);logs=np.array([z['log'] for z in idx])
ranges=[]
for lo,hi in [(0,10),(10,20),(20,40),(40,60),(60,np.inf)]:
 m=valid&(r>=lo)&(r<hi);ranges.append(dict(range=f'{lo}-{hi:g}' if np.isfinite(hi) else '60+',n=int(m.sum()),old=float(a[m].mean()),new=float(b[m].mean())))
write(S/'plot_sources/range_metrics.csv',ranges);chart('S6-08','Vector error versus measured ego range',[z['range'] for z in ranges],[('Original HGB',[z['old'] for z in ranges],gray),('Expanded HGB',[z['new'] for z in ranges],teal)],'MAE (m/s)','range_metrics.csv','line')
quant=[dict(percentile=f'P{int(q*100)}',old=float(np.quantile(a[valid],q)),new=float(np.quantile(b[valid],q))) for q in [.5,.75,.9,.95,.99]]
write(S/'plot_sources/error_percentiles.csv',quant);chart('S6-09','Confirmation velocity error percentiles',[z['percentile'] for z in quant],[('Original HGB',[z['old'] for z in quant],gray),('Expanded HGB',[z['new'] for z in quant],teal)],'Vector error (m/s)','error_percentiles.csv')
logrows=[]
for k,l in enumerate(sorted(set(logs)),1):
 m=valid&(logs==l);logrows.append(dict(log=k,log_token=l,n=int(m.sum()),old=float(a[m].mean()),new=float(b[m].mean()),improvement_pct=float(100*(1-b[m].mean()/a[m].mean()))))
write(S/'plot_sources/log_metrics.csv',logrows);chart('S6-10','Paired improvement across all seven confirmation logs',[str(z['log']) for z in logrows],[('Improvement',[z['improvement_pct'] for z in logrows],teal)],'Relative reduction (%)','log_metrics.csv')
q=[z for z in ci if z['domain']=='velocity'];f,ax=plt.subplots(figsize=(8,2.9));v=np.array([float(z['relative_improvement'])*100 for z in q]);lo=np.array([float(z['ci_low'])*100 for z in q]);hi=np.array([float(z['ci_high'])*100 for z in q]);ax.errorbar(v,[1,0],xerr=[v-lo,hi-v],fmt='o',capsize=5,color=teal,lw=2);ax.axvline(0,color=gray);ax.axvline(5,color=gold,ls='--',label='5% threshold');ax.set_yticks([1,0],['Vector MAE','Closing MAE']);ax.set_xlabel('Relative reduction (%)');ax.set_title('Paired recording-log bootstrap: 95% intervals',loc='left');ax.legend(frameon=False);save(f,'S6-11','Confirmation uncertainty intervals','paired_log_bootstrap.csv')
raw={(z['scene'],z['frame'],z['id']):z for z in read(V/'phase67_scaling_motion_test/measurement_rows.csv')}
cases=[]
for name,j in [('Improved',4371),('Nearly unchanged',1418),('Regressed',4538)]:
 z=idx[j];sc,fr,tid=z['scene'],z['frame'],z['id'];rr=raw[sc,fr,tid];ar=next(x for x in read(V/'phase67_scaling_actor_test'/sc/'actors_gap0.csv') if x['frame']==fr and x['id']==tid)
 fm=next(x for x in read(V/'phase67_scaling_test_cache'/sc/'frames.csv') if x['frame']==fr and x['camera']=='CAM_FRONT')
 src=Path('/home/michael/datasets/nuscenes_trainval')/fm['image'];assert sha(src)==fm['sha256'];dest=S/'camera_originals'/f'{sc}_frame{fr}_original.jpg';shutil.copy2(src,dest);assert sha(dest)==sha(src)
 im=Image.open(src).convert('RGB');draw=ImageDraw.Draw(im);box=json.loads(ar['last_box']);draw.rectangle(box,outline=(0,220,230),width=6);draw.rectangle((0,0,im.width,65),fill=(20,38,53));draw.text((20,15),f'{name} | {sc} frame {fr}, track {tid} | original error {a[j]:.2f} m/s | expanded {b[j]:.2f} m/s',fill='white',font=__import__('PIL.ImageFont',fromlist=['truetype']).truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',23))
 overlay=S/'camera_overlays'/f'{sc}_frame{fr}_overlay.png';im.save(overlay)
 row=dict(case=name,scene=sc,frame=fr,id=tid,range_m=float(r[j]),old_error=float(a[j]),new_error=float(b[j]),history_count=int(rr['history_count']),prev_reference_same=int(rr['prev_reference_same']),original_path=str(dest.relative_to(S)),overlay_path=str(overlay.relative_to(S)),original_sha256=sha(dest))
 for label,vv in [('reference',truth),('old',old),('new',new)]:
  vv=d['Q'][j].T@vv[j];row[label+'_vx']=float(vv[0]);row[label+'_vy']=float(vv[1])
 cases.append(row)
 assets.extend([dict(id=f'S6-12-{len(cases)}-original',title=f'{name} source photo',path=row['original_path'],source=fm['image']),dict(id=f'S6-12-{len(cases)}-overlay',title=f'{name} camera box overlay',path=row['overlay_path'],source='camera original + actor CSV')])
write(S/'plot_sources/camera_cases.csv',cases)
f,axs=plt.subplots(3,2,figsize=(12,9))
for k,z in enumerate(cases):
 ax,bx=axs[k];ax.imshow(Image.open(S/z['overlay_path']));ax.axis('off');ax.set_title(f"{z['case']}: {z['scene']} / frame {z['frame']}",loc='left')
 bx.set_xlim(-14,14);bx.set_ylim(-5,5);bx.set_aspect('equal');bx.axhline(0,color=gray,lw=.7);bx.axvline(0,color=gray,lw=.7)
 for label,color in [('reference',gold),('old',gray),('new',teal)]:
  bx.quiver(0,0,z[label+'_vx'],z[label+'_vy'],angles='xy',scale_units='xy',scale=1,color=color,width=.012,label=label)
 bx.set_title(f"Vector error: {z['old_error']:.2f} -> {z['new_error']:.2f} m/s",loc='left');bx.set_xlabel('Forward velocity (m/s)');bx.set_ylabel('Left (m/s)');bx.legend(frameon=False,fontsize=8,loc='upper right')
f.tight_layout();save(f,'S6-12','Actual held-out camera cases and local velocity vectors','camera_cases.csv + original photos')
# Tables corresponding to every table in the chat addendum.
table('T01','Training data expansion',['Quantity','Original','Expanded','Increase'],[['Scenes','32','194','6.06x'],['Keyframes','1,281','7,818','6.10x'],['Logs','8','12','1.50x'],['History states','5,620','29,764','5.30x'],['Labels','3,454','18,846','5.46x']])
table('T02','Labeled partitions',['Partition','Samples'],[['Training','18,846'],['Development','1,727'],['Confirmation','4,089'],['Total','24,662']])
table('T03','Observation eligibility',['Eligibility','Train','Dev','Confirmation'],[[l,*[f"{v:,}" for v in row]] for l,row in [('Metric',[33866,3456,7835]),('No history',[4102,383,957]),('History',[29764,3073,6878]),('Labeled',[18846,1727,4089]),('Unlabeled',[10918,1346,2789])]])
table('T04','Fixed HGB hyperparameters',['Parameter','Value'],[['Iterations','100'],['Leaf nodes','15'],['Min leaf samples','30'],['L2','3.0'],['Loss','Absolute error'],['Seed','42']])
table('T05','Nested training subsets',['Scenes','Labels','Logs'],[[z['size'],z['velocity_labeled'],z['logs']] for z in counts])
table('T06','Development learning curves',['Scenes','Vector MAE','Closing MAE'],[[n,*map(fmt,vals(z))] for n,z in zip(sizes,dev)])
table('T07','Training out-of-fold metrics',['Method','Vector MAE','Closing MAE'],[[n,*map(fmt,vals(get(lc,m,part='train_oof',size=194)))] for m,n in [('zero','Zero velocity'),('cv_kf','CV Kalman'),('hgb','Expanded HGB')]])
table('T08','Fresh confirmation metrics',['Method','Vector MAE','Closing MAE'],[[n,*map(fmt,vals(get(cm,m)))] for m,n in zip(methods,names)])
table('T09','Motion categories',['Category','N','Original','Expanded'],[[g.title(),get(cm,'hgb',g)['n'],fmt(vals(get(cm,'old_hgb',g))[0]),fmt(vals(get(cm,'hgb',g))[0])] for g in groups])
table('T10','Measured range',['Range (m)','N','Original','Expanded'],[[z['range'],z['n'],fmt(z['old']),fmt(z['new'])] for z in ranges])
table('T11','Paired log results',['Log','N','Original','Expanded','Reduction (%)'],[[z['log'],z['n'],fmt(z['old']),fmt(z['new']),f"{z['improvement_pct']:.1f}"] for z in logrows])
table('T12','Acceptance gates',['Criterion','Required','Measured','Result'],[['Vector vs zero','<= 1.435','1.076','PASS'],['Closing vs zero','<= 1.313','0.974','PASS'],['Moving vector','<= 5.721','3.975','PASS'],['Stationary vector','<= 1.250','0.322','PASS'],['Vector vs old','>= 5%','21.30%','PASS'],['Closing vs old','>= 5%','22.01%','PASS']])
table('T13','Representative cases',['Case','Scene/frame','Old error','New error'],[[z['case'],z['scene']+'/'+z['frame'],f"{z['old_error']:.2f}",f"{z['new_error']:.2f}"] for z in cases])
eqs=[('E01',r'\hat{\mathbf{v}}_{\rm local}=(f_x(\phi),f_y(\phi))^T,\quad\phi\in\mathbb{R}^{46}'),('E02',r'\mathcal{L}=\frac{1}{N}\sum_{i=1}^{N}(|\hat v_{x,i}-v_{x,i}|+|\hat v_{y,i}-v_{y,i}|)'),('E03',r'I=1-\frac{\sum_{l\in B}\sum_{i\in l}e_{{\rm new},i}}{\sum_{l\in B}\sum_{i\in l}e_{{\rm old},i}}')]
(S/'equations/equations.tex').write_text('\n'.join('$'+e+'$' for _,e in eqs)+'\n')
for id,e in eqs:
 f,ax=plt.subplots(figsize=(9,1.1));ax.axis('off');ax.text(.5,.5,'$'+e+'$',fontsize=17,ha='center',va='center');save(f,id,'Equation','equations/equations.tex','equations')
# Full paired errors, no inference/tuning, CSV for independent plotting.
rows=[]
for j in np.where(valid)[0]:
 z=idx[j];rows.append(dict(scene=z['scene'],frame=z['frame'],id=z['id'],log=z['log'],range_m=float(r[j]),ref_speed_mps=float(speed[j]),old_error_mps=float(a[j]),new_error_mps=float(b[j])))
write(S/'plot_sources/paired_velocity_errors.csv',rows)
write(S/'review_asset_manifest.csv',assets)
inv=[dict(path=str(f.relative_to(S)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(S.rglob('*')) if f.is_file()]
write(S/'inventory.csv',inv)
shutil.copytree(S,W)
for z in inv:assert sha(W/z['path'])==z['sha256']
print('REVIEW ASSETS',len(assets),'FILES',len(inv)+1,'BYTES',sum(z['bytes'] for z in inv),'WINDOWS',str(W),flush=True)
