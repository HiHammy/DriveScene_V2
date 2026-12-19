from pathlib import Path
import csv,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
with (P/'motion_pair_metrics.csv').open() as f:r=list(csv.DictReader(f))
with (P/'summary.csv').open() as f:s=list(csv.DictReader(f))
out=[]
for gap in (1,2,4):
    by={}
    for q in r:
        if int(q['gap'])!=gap:continue
        key=(q['clip'],int(q['anchor_idx']))
        by.setdefault(key,{})[(q['method'],float(q['threshold_halfres_px']))]=q
    common={key:val for key,val in by.items() if len(val)==6 and all(q['accepted']=='1' and int(q['heldout_points'])>=15 for q in val.values())}
    for m in ('LK','ORB'):
        for th in (1.,2.,4.):
            rs=[q[m,th] for q in common.values()]
            out.append(dict(gap=gap,method=m,threshold_halfres_px=th,common_all_six_pairs=len(rs),clips=len({q['clip'] for q in rs}),mean_pair_median_px=float(np.mean([float(q['median_px']) for q in rs])) if rs else '',mean_pair_no_warp_median_px=float(np.mean([float(q['no_warp_median_px']) for q in rs])) if rs else ''))
with (P/'cross_threshold_common_support.csv').open('x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
fig,ax=plt.subplots(2,3,figsize=(14,7),sharex='col')
for col,gap in enumerate((1,2,4)):
    for method,color in [('LK','#278b9e'),('ORB','#cf8838')]:
        y=[q for q in s if int(q['gap'])==gap and q['method']==method]
        ax[0,col].plot([float(q['threshold_halfres_px']) for q in y],[int(q['accepted'])/int(q['pairs'])*100 for q in y],marker='o',label=method,color=color)
        z=[q for q in out if q['gap']==gap and q['method']==method]
        ax[1,col].plot([q['threshold_halfres_px'] for q in z],[q['mean_pair_median_px'] for q in z],marker='o',label=method,color=color)
    ax[0,col].set_title(f'{8/gap:g} Hz comparison',weight='bold');ax[0,col].set_ylim(0,100)
    ax[1,col].set_title(f"All-six-common: {next(q['common_all_six_pairs'] for q in out if q['gap']==gap)} pairs",fontsize=10)
    ax[1,col].set_xticks([1,2,4]);ax[1,col].set_xlabel('RANSAC threshold (half-res px)')
    for a in ax[:,col]:a.grid(alpha=.2)
ax[0,0].set_ylabel('Gate acceptance (%)');ax[1,0].set_ylabel('Mean paired median proxy residual (full-res px)')
ax[0,0].legend(loc='lower right')
fig.suptitle('DriveScene V2 Phase 10 | Feature matching and RANSAC sweep',fontsize=15,weight='bold')
fig.text(.5,.02,'584 selected pairs per cadence, 73 development clips. Lower row uses identical support for all six settings; held-out LK correspondences are proxies.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.055,1,.935));fig.savefig(P/'Figure_P10_motion_parameter_sweep.png',dpi=180)
print('COMMON SIX SUPPORT',[(q['gap'],q['common_all_six_pairs']) for q in out if q['method']=='LK' and q['threshold_halfres_px']==1.])
