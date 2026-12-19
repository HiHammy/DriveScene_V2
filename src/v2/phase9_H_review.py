"""9H evidence and visual review exports. No PDF or performance promotion."""
from phase9_D_transfer import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
O=BASE/'9H';O.mkdir(exist_ok=False);from phase9_review_qa import review;review(O)
# Source data, all summaries and hashes retained, no raw inference duplication.
cb=read(BASE/'9C-B/summary.json')['results']['validation'];cb2=read(BASE/'9C-B/attempt2/summary.json')['results']['validation']
names=list(cb);a=[cb[x]['free_recall'] for x in names];b=[cb[x]['occ_recall'] for x in names]
fig,ax=plt.subplots(figsize=(12,5));x=np.arange(len(names));ax.bar(x-.18,a,.36,label='Supported ground FREE recall');ax.bar(x+.18,b,.36,label='Visible actor surface OCCUPIED recall');ax.set_xticks(x,names,rotation=27,ha='right');ax.set_ylim(0,1);ax.legend();ax.set_ylabel('Recall');ax.set_title('9C-B: Development validation subset (20 episodes, not fresh holdout)');fig.tight_layout();fig.savefig(O/'geometry_attribution.png',dpi=180);plt.close(fig)
write(O/'geometry_plot_source.csv',[dict(variant=n,free_recall=a[i],occupied_recall=b[i]) for i,n in enumerate(names)])
D=read(BASE/'9D/holdout/evaluation/summary.json')['variants'];x=np.arange(len(D));fig,ax=plt.subplots(figsize=(10,5));ax.bar(x-.18,[D[n]['idf1'] for n in D],.36,label='IDF1');ax.bar(x+.18,[D[n]['mota'] for n in D],.36,label='MOTA');ax.set_xticks(x,list(D),rotation=20);ax.legend();ax.set_title('9D: Fixed tracker transfer; prior 9C holdout exposure');fig.tight_layout();fig.savefig(O/'tracking_comparison.png',dpi=180);plt.close(fig)
write(O/'tracking_plot_source.csv',[dict(variant=k,idf1=v['idf1'],mota=v['mota'],id_switches=v['id_switches']) for k,v in D.items()])
E=read(BASE/'9E/holdout/evaluation/summary.json')['methods'];names=list(E);x=np.arange(len(names));fig,ax=plt.subplots(figsize=(10,5));ax.bar(x-.18,[E[n]['ade'] or 0 for n in names],.36,label='ADE');ax.bar(x+.18,[E[n]['fde'] or 0 for n in names],.36,label='FDE');ax.set_xticks(x,names);ax.legend();ax.set_ylabel('Meters');ax.set_title('9E: Matched complete-future windows');fig.tight_layout();fig.savefig(O/'forecast_comparison.png',dpi=180);plt.close(fig)
write(O/'forecast_plot_source.csv',[dict(method=k,ade=v['ade'],fde=v['fde'],future_n=v['future_n']) for k,v in E.items()])
F=read(BASE/'9F/holdout/summary.json')['methods'];fig,ax=plt.subplots(figsize=(8,5))
for n,v in F.items():ax.scatter(v['area_m2'],v['joint_coverage'],label=n,s=80)
ax.axhline(.9,color='gray',ls='--',label='Nominal 90%');ax.set_xlabel('Mean region area (mÂ²)');ax.set_ylabel('Joint coverage');ax.legend(fontsize=8);ax.set_title('9F: Frozen uncertainty transfer');fig.tight_layout();fig.savefig(O/'uncertainty_transfer.png',dpi=180);plt.close(fig)
write(O/'uncertainty_plot_source.csv',[dict(method=k,area_m2=v['area_m2'],joint_coverage=v['joint_coverage']) for k,v in F.items()])
# Ten illustrative clips: best/worst depth-MAE episodes per scenario family.
summ=read(P/'holdout/evaluation/summary.json')['per_episode'];sel=[]
for family in ('lead_braking','pedestrian_crossing','occlusion_reappearance','merge_cut_in','weather'):
    candidates=sorted((k for k in summ if '_'+family+'_' in k),key=lambda n:summ[n]['depth_mae_m'])
    sel.extend([(family,'lower_depth_error',candidates[0]),(family,'higher_depth_error',candidates[-1])])
vid=O/'videos';vid.mkdir();catalog=[]
for family,kind,name in sel:
    ep=DATA/'holdout'/name;frames=[r for r in rows(ep/'input/sensor_frames.csv') if r['primary_2hz']=='1']
    by=collections.defaultdict(list)
    for r in rows(BASE/'9D/holdout/predictions'/name/'tracks.csv'):
        if r['variant']=='ds_track_a':by[r['frame']].append(r)
    raw=vid/(name+'_raw_2Hz.mp4');over=vid/(name+'_tracking_2Hz.mp4')
    vw=cv2.VideoWriter(str(raw),cv2.VideoWriter_fourcc(*'mp4v'),2.,(960,540));ow=cv2.VideoWriter(str(over),cv2.VideoWriter_fourcc(*'mp4v'),2.,(960,540));assert vw.isOpened() and ow.isOpened()
    for i,r in enumerate(frames):
        im=cv2.imread(str(ep/r['rgb_path']));assert im is not None
        im=cv2.resize(im,(960,540));vw.write(im);an=im.copy()
        for z in by[r['frame']]:
            x1,y1,x2,y2=[int(float(z[k])*.6) for k in ('x1','y1','x2','y2')]
            cv2.rectangle(an,(x1,y1),(x2,y2),(30,220,255),2);cv2.putText(an,'ID '+z['track_id']+' class '+z['class_id'],(x1,max(20,y1)),cv2.FONT_HERSHEY_SIMPLEX,.5,(30,220,255),1)
        cv2.putText(an,'DriveScene V2 | CARLA | DS-Track-A transfer | 2 Hz',(10,25),cv2.FONT_HERSHEY_SIMPLEX,.58,(255,255,255),2)
        ow.write(an)
        if i==20:assert cv2.imwrite(str(vid/(name+'_frame20.png')),an)
    vw.release();ow.release()
    for path in (raw,over):
        cap=cv2.VideoCapture(str(path));n=0
        while True:
            ok,img=cap.read()
            if not ok:break
            assert img.shape[:2]==(540,960);n+=1
        cap.release();assert n==40,(path,n)
    catalog.append(dict(episode=name,family=family,selection=kind,depth_mae=summ[name]['depth_mae_m'],frames=40,fps=2,raw=str(raw),overlay=str(over)))
    print('9H VIDEO',name,flush=True)
write(O/'video_catalog.csv',catalog)
files=[]
for p in sorted(O.rglob('*')):
    if p.is_file():files.append(dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)))
write(O/'manifest.csv',files)
dump(O/'summary.json',dict(status='PASS_EXECUTION',scope='Automated visual exports and media decode QA; human visual review pending, no PDF. Clips selected by depth-error extremes only for illustration; raw originals retained in 9B. No performance promotion.',videos=20,clips=10,figures=4,files_hashed=len(files)))
print('9H EXPORT COMPLETE',flush=True)

