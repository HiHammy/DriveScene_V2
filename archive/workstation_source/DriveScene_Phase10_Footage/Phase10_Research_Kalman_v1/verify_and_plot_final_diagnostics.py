from pathlib import Path
import csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
K=B/'Phase10_Research_Kalman_v1';S=B/'Phase10_Research_SIFT_v1';F=B/'Phase10_Research_FullCoverage_v1';E=B/'Phase10_Campaign_20261218_1045'/'E_tesla_repair_v2'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_text())
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
kr=load(K/'result.json');sr=load(S/'result.json');fr=load(F/'receipt.json')
assert kr['summary_sha']==sha(K/'summary.csv') and kr['clips']==73 and kr['max_residual_diff']==0 and kr['max_fixed_state_diff']==0
assert sr['clips']==73 and all(sha(S/n)==h for n,h in sr['hashes'].items())
assert fr['completed_clips']==32 and fr['result_sha']==sha(F/'E_remaining/result.json') and fr['protocol_sha']==sha(F/'protocol.json')
for p in (K,S):
    marks=sorted(x for x in p.iterdir() if x.is_dir() and (x/'complete.json').is_file());assert len(marks)==73
    assert all(sha(m/n)==h for m in marks for n,h in load(m/'complete.json')['hashes'].items())
assert load(E/'receipt.json')['completed_clips']==73
a=read(K/'summary.csv')
fig,axes=plt.subplots(1,2,figsize=(12,5.3))
for ax,cohort,methods,labels,title in [(axes[0],'M8_anchor_restore_8',['M8_KF','M8_anchor_restore_8','M0_KF'],['Original GMC','Causal restoration','No GMC'],'Past 1s motion restoration'),(axes[1],'M8_Q4',['M8_KF','M8_Q4','M0_KF'],['Original GMC','4x process noise','No GMC'],'Process-noise sensitivity')]:
    q=[q for q in a if q['group']=='ALL' and q['cohort']==cohort and q['horizon_s']=='2.0']
    v=[float(next(y['mean_FDE_px'] for y in q if y['method']==m)) for m in methods]
    bars=ax.bar(labels,v,color=['#c45d51','#248f92','#7895aa']);ax.bar_label(bars,fmt='%.2f',padding=4);ax.set_ylim(0,max(v)*1.23);ax.set_title(title+'\n'+q[0]['anchors']+' matched anchors');ax.set_ylabel('Mean final detector residual (px)');ax.grid(axis='y',alpha=.2);ax.tick_params(axis='x',labelsize=8)
fig.suptitle('Phase 10 | Kalman coordinate correction vs covariance tuning',weight='bold');fig.text(.5,.02,'Different matched cohorts shown separately; raw future detector centers are proxy references, not metric trajectory truth.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.07,1,.92));fig.savefig(K/'Figure_P10_KF_final_diagnostic.png',dpi=180)
s=read(S/'summary.csv')
fig,ax=plt.subplots(2,3,figsize=(14,7))
for col,g in enumerate((1,2,4)):
    for m,c in [('LK','#21868f'),('ORB','#da8e42'),('SIFT','#7659a6')]:
        r=[q for q in s if int(q['gap'])==g and q['method']==m];th=[float(q['threshold_halfres_px']) for q in r]
        ax[0,col].plot(th,[int(q['accepted'])/584*100 for q in r],marker='o',label=m,color=c)
        ax[1,col].plot(th,[float(q['common_mean_pair_median_px']) for q in r],marker='o',label=m,color=c)
    ax[0,col].set_title(f'{8/g:g} Hz comparisons');ax[0,col].set_ylim(0,100)
    for x in ax[:,col]:x.set_xticks([1,2,4]);x.grid(alpha=.2)
    ax[1,col].set_xlabel('RANSAC threshold (half-res px)')
ax[0,0].legend();ax[0,0].set_ylabel('Accepted pairs (%)');ax[1,0].set_ylabel('Mean pair-median residual (px)')
fig.suptitle('Phase 10 | LK, ORB and SIFT matched motion comparison',weight='bold');fig.text(.5,.02,'584 pairs per cadence; lower row common three-method accepted support varies by threshold. Held-out LK-derived references may favor LK.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.065,1,.93));fig.savefig(S/'Figure_P10_SIFT_comparison.png',dpi=180)
print('Verified final result and per-clip artifacts for both diagnostics; full coverage receipt verified. Figures generated.')
