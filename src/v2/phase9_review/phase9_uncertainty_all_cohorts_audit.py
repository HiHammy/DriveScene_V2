from pathlib import Path
import csv,json,collections,math,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
X=BASE/'9X';OUT=BASE.parent/'DriveScene_Phase9_Report_Review'
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def key(r):return (r['episode'],r['frame'],r['track_id'],r['reference_id'],r['uncertainty_method'])
def write(p,rr):
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
cohorts=[('9F_development',BASE/'9F/development'),('9F_holdout',BASE/'9F/holdout')]
for v in ('original','adapted'):
    cohorts.append((f'9X_{v}',X/v/'9F/holdout'))
    for c in ('iid20','burst2s','depth_bias20'):cohorts.append((f'9X_{v}_{c}',X/'stress'/v/c/'9F/holdout'))
out=[];summ=[]
for label,p in cohorts:
    archive={key(r):r for r in rows(p/'coverage_risk.csv')}
    g=collections.defaultdict(list)
    for r in rows(p/'future_geometry.csv'):g[key(r)].append(r)
    assert set(g)==set(archive)
    keys=list(g);flat=[]
    for k in keys:
        rr=sorted(g[k],key=lambda r:float(r['horizon_s']));assert len(rr)==6
        flat.extend(rr)
    def col(n):return np.array([float(r[n]) for r in flat])
    yaw=col('yaw');c=np.cos(yaw);s=np.sin(yaw)
    pred=np.c_[col('pred_x'),col('pred_y')];truth=np.c_[col('reference_x'),col('reference_y')]
    ego=np.c_[col('ego_cv_x'),col('ego_cv_y')];actual=np.c_[col('ego_actual_x'),col('ego_actual_y')]
    def local(q):return np.c_[c*q[:,0]+s*q[:,1],-s*q[:,0]+c*q[:,1]]
    err=local(truth-pred);rel=local(ego-pred)
    S=np.empty((len(flat),2,2));S[:,0,0]=col('Sxx');S[:,0,1]=S[:,1,0]=col('Sxy');S[:,1,1]=col('Syy')
    eig,V=np.linalg.eigh(S);assert (eig>0).all()
    score=np.sqrt(np.maximum(0,np.einsum('ni,nij,nj->n',err,np.linalg.inv(S),err)))
    cov=(score<=1+1e-10).reshape(-1,6)
    zz=np.abs(np.einsum('nji,nj->ni',V,rel));axes=np.sqrt(eig)
    inside=np.sum((zz/axes)**2,axis=1)<=1
    lo=np.zeros(len(flat));hi=np.linalg.norm(axes*zz,axis=1)+1e-9
    for i in range(44):
        mid=(lo+hi)/2;fun=np.sum(eig*zz**2/(eig+mid[:,None])**2,axis=1)
        lo=np.where(fun>1,mid,lo);hi=np.where(fun>1,hi,mid)
    dist=np.where(inside,0,np.linalg.norm(zz-eig*zz/(eig+hi[:,None]),axis=1))
    any6=lambda q:q.reshape(-1,6).any(axis=1)
    computed={'nominal':any6(np.linalg.norm(rel,axis=1)<=2),'possible_exact':any6(dist<=2),'possible_outer':any6(np.linalg.norm(rel,axis=1)-axes.max(axis=1)<=2),'truth_actual_disk':any6(np.linalg.norm(truth-actual,axis=1)<=2),'truth_cv_ego_disk':any6(np.linalg.norm(truth-ego,axis=1)<=2)}
    area=(np.pi*np.sqrt(np.linalg.det(S))).reshape(-1,6).mean(axis=1)
    start=len(out)
    for i,k in enumerate(keys):
        a=archive[k];bad=sum(int(q[i])!=int(a[n]) for n,q in computed.items())
        if not np.isclose(area[i],float(a['mean_area_m2']),rtol=1e-9,atol=1e-8):bad+=1
        out.append(dict(cohort=label,episode=k[0],frame=k[1],track_id=k[2],reference_id=k[3],method=k[4],archive_joint=int(a['joint_covered']),unit_ellipse_joint=int(cov[i].all()),unit_ellipse_point=float(cov[i].mean()),max_score=float(score.reshape(-1,6)[i].max()),mean_area_m2=area[i],independent_risk_or_area_mismatches=bad))
    for m in sorted({k[-1] for k in keys}):
        rr=[r for r in out[start:] if r['method']==m]
        summ.append(dict(cohort=label,method=m,windows=len(rr),archived_joint=np.mean([r['archive_joint'] for r in rr]),ellipse_joint=np.mean([r['unit_ellipse_joint'] for r in rr]),ellipse_point=np.mean([r['unit_ellipse_point'] for r in rr]),coverage_disagreements=sum(r['archive_joint']!=r['unit_ellipse_joint'] for r in rr),risk_area_mismatches=sum(r['independent_risk_or_area_mismatches'] for r in rr)))
    print(label,len(keys),'method/windows; risk/area mismatches',sum(r['independent_risk_or_area_mismatches'] for r in out[start:]),flush=True)
write(OUT/'uncertainty_coverage_all_cohorts_per_window.csv',out);write(OUT/'uncertainty_coverage_all_cohorts_summary.csv',summ)
sub=[r for r in summ if r['cohort'] in ('9F_holdout','9X_original','9X_adapted')]
methods=['fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse']
labs=['Fixed circle','Fixed ellipse','Conditioned ellipse']
fig,axs=plt.subplots(1,3,figsize=(12,4.8),sharey=True)
for ax,c in zip(axs,('9F_holdout','9X_original','9X_adapted')):
    a={r['method']:r for r in sub if r['cohort']==c};i=np.arange(3)
    ax.bar(i-.18,[a[m]['archived_joint']*100 for m in methods],.36,color='#94a3b8',label='Archived evaluator')
    y=[a[m]['ellipse_joint']*100 for m in methods]
    ax.bar(i+.18,y,.36,color='#2563eb',label='Actual saved ellipse')
    for j,v in enumerate(y):ax.text(j+.18,v+1,f'{v:.1f}%',ha='center',fontsize=8)
    ax.axhline(90,color='#dc2626',linestyle='--',linewidth=1,label='90% target')
    ax.set_xticks(i,labs,rotation=25,ha='right');ax.set_title(c.replace('_',' ')+'\n'+str(a[methods[0]]['windows'])+' windows');ax.set_ylim(0,112)
axs[0].set_ylabel('Joint coverage (%)');axs[-1].legend(loc='lower right',fontsize=8)
fig.suptitle('Uncertainty coverage: consistent membership in the saved region vs archived double-scaled threshold')
fig.tight_layout();fig.savefig(OUT/'uncertainty_coverage_correction.png',dpi=180);plt.close(fig)
print('Coverage audit figure and raw ledgers written; archived data untouched',flush=True)
