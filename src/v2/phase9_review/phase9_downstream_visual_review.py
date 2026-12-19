from pathlib import Path
import csv,json,collections,math,numpy as np,cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse,Circle
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence');X=BASE/'9X'
OUT=BASE.parent/'DriveScene_Phase9_Report_Review'/'downstream_cases';OUT.mkdir(exist_ok=True)
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def key(r):return r['episode'],r['frame'],r['track_id'],r['reference_id']
def save(p,rr):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
unsupported=set(js(X/'collection/audit.json')['unsupported_episodes'])
roots={v:X/v for v in ('original','adapted')}
def epdir(e):return X/'collection/holdout'/e
def frames(e):return [r for r in read(epdir(e)/'input/sensor_frames.csv') if r['primary_2hz']=='1']
def image(e,r):return cv2.imread(str(epdir(e)/r['rgb_path']))
def draw(im,b,color,label):
    x1,y1,x2,y2=(round(float(b[k])) for k in ('x1','y1','x2','y2'))
    cv2.rectangle(im,(x1,y1),(x2,y2),color,3)
    cv2.putText(im,label,(max(0,x1),max(22,y1-6)),cv2.FONT_HERSHEY_SIMPLEX,.65,color,2,cv2.LINE_AA)
# Identity switch: exact archived event and adjacent recorded detections, not new tracking.
ev=[r for r in read(roots['original']/'9D/holdout/evaluation/events.csv') if r['variant']=='ds_track_a' and r['reference_id']]
sw=[r for r in ev if r['id_switch']=='1']
sw.sort(key=lambda r:(r['scene'] in unsupported,r['scene'],int(r['frame']),r['reference_id']))
r=sw[0];e=r['scene'];k=int(r['frame']);rid=r['reference_id'];fs=frames(e)
tracks=[q for q in read(roots['original']/f'9D/holdout/predictions/{e}/tracks.csv') if q['variant']=='ds_track_a']
mapping={(int(q['frame']),q['track_id']):q['reference_id'] for q in ev if q['scene']==e and q['track_id']}
fig,axs=plt.subplots(1,5,figsize=(15,4.3));first=max(0,min(k-2,len(fs)-5))
log=[]
for ax,i in zip(axs,range(first,first+5)):
    f=fs[i];im=image(e,f);assert im is not None
    matched=[]
    for t in tracks:
        if int(t['keyframe'])!=i:continue
        m=mapping.get((i,t['track_id']),'')
        if m==rid:matched.append(t['track_id'])
        draw(im,t,(0,180,255) if m==rid else (180,180,180),f'ID {t["track_id"]}'+(f' / ref {m}' if m else ''))
    ax.imshow(cv2.cvtColor(im,cv2.COLOR_BGR2RGB));ax.axis('off');ax.set_title(f'Keyframe {i} | ID '+(','.join(matched) if matched else 'not matched')+('  SWITCH' if i==k else ''),fontsize=10)
    log.append(dict(episode=e,keyframe=i,frame=f['frame'],reference_id=rid,matched_tracks=';'.join(matched),id_switch=int(i==k),scenario_supported=e not in unsupported))
fig.suptitle(f'DS-Track-A recorded ID switch | {e} | reference {rid}\n'+('Supported event pair' if e not in unsupported else 'Unsupported scenario-event pair; identity diagnosis only'))
fig.tight_layout();fig.savefig(OUT/'tracking_id_switch.png',dpi=180);plt.close(fig);save(OUT/'tracking_id_switch_frames.csv',log)
print('ID switch:',e,k,rid,'supported',e not in unsupported,flush=True)
# Large eligible detector miss. Use the exact 9C visible depth support to draw evaluator box.
import sys
sys.path.insert(0,'/home/michael/DriveScene-phase9/src/v2')
import ast
score_src=Path('/home/michael/DriveScene-phase9/src/v2/phase9_C_score.py')
parsed=ast.parse(score_src.read_text())
helpers=ast.Module(body=[x for x in parsed.body if isinstance(x,ast.FunctionDef) and x.name in ('decode','ray_box','box')],type_ignores=[])
assert len(helpers.body)==3
exec(compile(helpers,str(score_src),'exec'))
ar=read(roots['original']/'9C/holdout/evaluation/per_actor.csv')
miss=max([r for r in ar if r['role']=='target' and r['eligible']=='1' and r['matched']=='0' and r['episode'] not in unsupported],key=lambda r:int(r['visible_support_pixels']))
e=miss['episode'];f=next(r for r in frames(e) if r['frame']==miss['frame']);q=epdir(e)
actor=next(r for r in read(q/'reference/actor_states.csv') if r['frame']==f['frame'] and r['actor_id']==miss['actor_id'])
ref=next(r for r in read(q/'reference/reference_sensor_index.csv') if r['frame']==f['frame'])
depth=decode(q/ref['depth_path']);C=np.array(json.loads(f['camera_world_matrix']));B=np.array(json.loads(actor['bbox_matrix']));half=np.array(json.loads(actor['bbox_extent_xyz']))
K=np.array(js(q/'input/calibration.json')['K']);v,u=np.mgrid[2:900:4,2:1600:4]
ray=np.stack([np.ones_like(u),(u-K[0,2])/K[0,0],-(v-K[1,2])/K[1,1]],axis=-1)
lo,hi,hit=ray_box((C[:3,3]-B[:3,3])@B[:3,:3],ray@C[:3,:3].T@B[:3,:3],half)
support=(depth>=1)&(depth<80)&hit&(depth>=lo-.15)&(depth<=hi+.15)
assert int(support.sum())==int(miss['visible_support_pixels'])
refbox=box(support,u,v);im=image(e,f);actual=im.copy()
for b in js(roots['original']/f'9C/holdout/predictions/{e}/{f["frame"]}.json')['detections']:draw(im,b,(0,200,255),f'class {b["class_id"]} {b["confidence"]:.2f}')
draw(actual,dict(zip(('x1','y1','x2','y2'),refbox)),(80,220,80),'Reference visible support')
fig,axs=plt.subplots(1,2,figsize=(11,4.4))
for ax,a,t in zip(axs,(actual,im),('Reference proxy box','Frozen detector outputs')):
    ax.imshow(cv2.cvtColor(a,cv2.COLOR_BGR2RGB));ax.axis('off');ax.set_title(t)
fig.suptitle(f'Eligible target not matched | {e} | frame {f["frame"]} | {support.sum()} stride-4 depth-support pixels')
fig.tight_layout();fig.savefig(OUT/'detector_unmatched_target.png',dpi=180);plt.close(fig);save(OUT/'detector_unmatched_target.csv',[miss])
print('Miss:',e,f['frame'],support.sum(),flush=True)
# Exact shared-window trajectory data. Use identical actor and frame, never match by row order.
sc={v:{(key(r),r['method']):r for r in read(roots[v]/'9E/holdout/evaluation/scored.csv') if r['future_supported']=='1'} for v in roots}
pr={v:{(r['episode'],r['frame'],r['track_id'],r['method']):r for r in read(roots[v]/'9E/holdout/predictions/prediction_rows.csv')} for v in roots}
risk={v:{key(r):r for r in read(roots[v]/'9F/holdout/coverage_risk.csv') if r['uncertainty_method']=='conditioned_propagated_ellipse'} for v in roots}
ge={v:collections.defaultdict(list) for v in roots}
for var in roots:
    for r in read(roots[var]/'9F/holdout/future_geometry.csv'):
        if r['uncertainty_method']=='conditioned_propagated_ellipse':ge[var][key(r)].append(r)
def ordered(v,k):return sorted(ge[v][k],key=lambda r:float(r['horizon_s']))
def xy(rr,x,y):return np.array([[float(q[x]),float(q[y])] for q in rr])
def ref_center(k):
    e,f,_,rid=k;a=next(r for r in read(epdir(e)/'reference/actor_states.csv') if r['frame']==f and r['actor_id']==rid)
    b=np.array(json.loads(a['bbox_matrix']));return b[:2,3]*[1,-1]
cand=[]
for (k,m),hgb in sc['original'].items():
    if m!='hgb' or hgb['role']!='target' or k[0] in unsupported or (k,'cv_kf') not in sc['original'] or (k,'hgb') not in sc['adapted'] or (k,'cv_kf') not in sc['adapted']:continue
    cv=sc['original'][k,'cv_kf'];gain=float(cv['ade'])-float(hgb['ade']);disp=float(hgb['displacement_ade'])-float(cv['displacement_ade'])
    if gain>0 and disp>.5:cand.append((gain,k))
_,k=max(cand);origin=ref_center(k);rr=ordered('original',k);t=np.array([float(x['horizon_s']) for x in rr]);true=xy(rr,'reference_x','reference_y')-origin
fig,axs=plt.subplots(1,3,figsize=(14,5));tab=[]
for ax,var in zip(axs[:2],roots):
    ref=xy(ordered(var,k),'reference_x','reference_y')-origin;assert np.allclose(ref,true)
    ax.plot(*np.vstack(([0,0],true)).T,'o-',color='#16a34a',label='Reference center')
    for m,col in [('cv_kf','#2563eb'),('hgb','#ea580c')]:
        r=pr[var][k[0],k[1],k[2],m];a=np.array([float(r['px']),float(r['py'])])-origin;v=np.array([float(r['vx']),float(r['vy'])]);y=a[None,:]+t[:,None]*v
        metric=sc[var][k,m]
        assert np.isclose(np.linalg.norm(y-true,axis=1).mean(),float(metric['ade']))
        ax.plot(*np.vstack((a,y)).T,'o--',color=col,label=f'{m}: ADE {float(metric["ade"]):.2f} m')
        ax.scatter(*a,marker='x',s=60,color=col)
        tab.append(dict(variant=var,**metric))
    ax.set_aspect('equal',adjustable='datalim');ax.set_title(var.capitalize()+' absolute paths');ax.grid(alpha=.25);ax.legend(fontsize=8);ax.set_xlabel('World x relative to reference anchor (m)')
axs[0].set_ylabel('World y relative to reference anchor (m)')
labs=[r['variant']+'\n'+r['method'] for r in tab];i=np.arange(len(tab));axs[2].bar(i-.18,[float(r['ade']) for r in tab],.36,label='Absolute ADE');axs[2].bar(i+.18,[float(r['displacement_ade']) for r in tab],.36,label='Displacement ADE');axs[2].set_xticks(i,labs,fontsize=8);axs[2].set_ylabel('Mean error (m)');axs[2].set_title('Anchor and motion error');axs[2].legend(fontsize=8)
fig.suptitle(f'Error-cancellation diagnostic: {k[0]} | frame {k[1]} | actor {k[3]}\n0.5–3 s causal forecasts; common reference anchor; illustrative matched window');fig.tight_layout();fig.savefig(OUT/'trajectory_error_cancellation.png',dpi=180);plt.close(fig);save(OUT/'trajectory_error_cancellation_metrics.csv',tab)
print('Forecast cancellation:',k,flush=True)
# Region intersection: one recovered positive and one newly false-positive, frozen regions.
candidates=[k for k,r in risk['original'].items() if k in risk['adapted'] and r['role']=='target' and k[0] not in unsupported]
choices=[]
for name,truth,orig,adapt in [('recovered_positive','1','0','1'),('new_false_positive','0','0','1')]:
    pool=[k for k in candidates if risk['original'][k]['truth_actual_disk']==truth and risk['adapted'][k]['truth_actual_disk']==truth and risk['original'][k]['possible_exact']==orig and risk['adapted'][k]['possible_exact']==adapt]
    if not pool:
        pool=[k for k,r in risk['original'].items() if k in risk['adapted'] and r['truth_actual_disk']==truth and risk['adapted'][k]['truth_actual_disk']==truth and r['possible_exact']==orig and risk['adapted'][k]['possible_exact']==adapt]
    assert pool,name
    median=np.median([float(risk['adapted'][k]['mean_area_m2']) for k in pool]);k=min(pool,key=lambda k:abs(float(risk['adapted'][k]['mean_area_m2'])-median))
    origin=ref_center(k);fig,axs=plt.subplots(1,2,figsize=(12,5.5),sharex=True,sharey=True)
    for ax,var in zip(axs,roots):
        rr=ordered(var,k);pred=xy(rr,'pred_x','pred_y')-origin;ref=xy(rr,'reference_x','reference_y')-origin;ego=xy(rr,'ego_cv_x','ego_cv_y')-origin;act=xy(rr,'ego_actual_x','ego_actual_y')-origin
        ax.plot(*pred.T,'o-',label='HGB forecast',color='#ea580c');ax.plot(*ref.T,'o-',label='Reference target',color='#16a34a');ax.plot(*ego.T,'o--',label='Causal ego CV',color='#2563eb');ax.plot(*act.T,':',label='Actual ego reference',color='#64748b')
        for j,r in enumerate(rr):
            S=np.array([[float(r['Sxx']),float(r['Sxy'])],[float(r['Sxy']),float(r['Syy'])]]);eig,V=np.linalg.eigh(S)
            angle=np.degrees(math.atan2(V[1,1],V[0,1])+float(r['yaw']))
            ax.add_patch(Ellipse(pred[j],2*np.sqrt(eig[1]),2*np.sqrt(eig[0]),angle=angle,facecolor='#f59e0b',edgecolor='#d97706',alpha=.12))
            ax.add_patch(Circle(ego[j],2,fill=False,color='#2563eb',alpha=.35))
        ax.set_aspect('equal',adjustable='box');ax.autoscale();ax.grid(alpha=.25);ax.set_title(f'{var}: exact flag={risk[var][k]["possible_exact"]}, truth={truth}');ax.set_xlabel('World x from reference anchor (m)')
        choices.append(dict(case=name,variant=var,scenario_supported=k[0] not in unsupported,**risk[var][k]))
    axs[0].set_ylabel('World y from reference anchor (m)');axs[-1].legend(fontsize=8);fig.suptitle(f'{name.replace("_"," ").title()} | {k[0]} | frame {k[1]} | actor {k[3]}\nFrozen conditioned regions vs 2 m causal ego disks; geometric proxy, not probability');fig.tight_layout();fig.savefig(OUT/f'risk_{name}.png',dpi=180);plt.close(fig);print('Risk case',name,k,flush=True)
save(OUT/'risk_representative_cases.csv',choices)
print('Downstream visual cases complete; archived predictions unchanged',flush=True)
