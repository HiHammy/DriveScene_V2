"""Matched historical 2s KF regression audit. No fitting, no future labels."""
from pathlib import Path
import csv,json,hashlib
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
P=B/'Phase10_Research_Kalman_v1'
F=B/'Phase10_Research_Forecast_v1';E=B/'Phase10_Campaign_20261218_1045'/'E_tesla_repair_v2'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def rd(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def write(p,rs):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
src=F/'matched_anchor_baselines.csv';assert sha(src)==json.loads((F/'result.json').read_text())['hashes'][src.name]
pairs=defaultdict(dict)
for r in rd(src):
    if float(r['horizon_s'])!=2.:continue
    key=(r['clip'],int(r['anchor_idx']),int(r['anchor_det']))
    pairs[key][r['variant']]=r
assert len(pairs)==21748 and all(set(v)=={'D8_M0','D8_M8'} for v in pairs.values())
rows=[];clipinfo={}
for (clip,i,k),v in pairs.items():
    a,b=v['D8_M0'],v['D8_M8'];a0=float(a['KF_FDE_px']);a8=float(b['KF_FDE_px'])
    if clip not in clipinfo:
        p=E/clip/'frames.csv';assert sha(p)==json.loads((E/clip/'complete.json').read_text())['hashes'][p.name]
        fr=rd(p);g=np.array([int(q['gmc_valid']) for q in fr])
        clipinfo[clip]=(float(np.mean(g[1:])),g)
    rate,g=clipinfo[clip]
    rows.append(dict(clip=clip,group=a['group'],cluster=a['cluster'],anchor_idx=i,anchor_det=k,kf0_px=a0,kf8_px=a8,delta_px=a8-a0,robust0_px=float(a['robust_FDE_px']),robust8_px=float(b['robust_FDE_px']),clip_gmc_acceptance=rate,past_1s_gmc_acceptance=float(np.mean(g[max(1,i-7):i+1])) if i>0 else 0.))
def agg(group,items):
    d=np.array([r['delta_px'] for r in items]);x=np.array([r['kf0_px'] for r in items]);y=np.array([r['kf8_px'] for r in items])
    return dict(group=group,anchors=len(items),clips=len({r['clip'] for r in items}),clusters=len({r['cluster'] for r in items}),M0_mean_FDE_px=float(x.mean()),M8_mean_FDE_px=float(y.mean()),mean_paired_delta_px=float(d.mean()),median_paired_delta_px=float(np.median(d)),M0_median_FDE_px=float(np.median(x)),M8_median_FDE_px=float(np.median(y)),p90_paired_delta_px=float(np.percentile(d,90)),p99_paired_delta_px=float(np.percentile(d,99)),fraction_worse=float(np.mean(d>1e-8)),fraction_worse_gt5px=float(np.mean(d>5)))
clip=defaultdict(list);groups=defaultdict(list)
for r in rows:clip[r['clip']].append(r);groups[r['group']].append(r)
cs=[dict(clip=k,clip_gmc_acceptance=v[0]['clip_gmc_acceptance'],**agg(v[0]['group'],v)) for k,v in sorted(clip.items())]
gs=[agg('ALL',rows)]+[agg(k,v) for k,v in sorted(groups.items())]
write(P/'baseline_matched_failure_audit.csv',rows);write(P/'baseline_regression_by_clip.csv',cs);write(P/'baseline_regression_by_group.csv',gs)
d=np.array([r['delta_px'] for r in rows]);ordered=sorted(cs,key=lambda q:q['mean_paired_delta_px'])
fig,ax=plt.subplots(1,2,figsize=(13,5.3))
# ECDF is intact, no trimming.
x=np.sort(d);ax[0].plot(x,np.arange(1,len(x)+1)/len(x),color='#327d9e')
ax[0].axvline(0,color='gray',ls='--');ax[0].set_xscale('symlog',linthresh=10);ax[0].set_xlabel('Paired M8 − M0 final residual (px; symlog)');ax[0].set_ylabel('Empirical cumulative fraction')
ax[0].set_title('All matched anchor differences')
vals=[q['mean_paired_delta_px'] for q in ordered]
ax[1].bar(np.arange(len(vals)),vals,color=['#278b9e' if z<=0 else '#ba6453' for z in vals]);ax[1].axhline(0,color='#333',lw=.7);ax[1].set_xlabel('66 clips, sorted by mean paired difference');ax[1].set_ylabel('Mean FDE difference (px)');ax[1].set_title('Clip-level heterogeneity')
fig.suptitle('Phase 10 | Kalman motion-compensation regression audit',weight='bold',fontsize=15)
fig.text(.5,.015,'21,748 common 2-second detector-proxy anchors; 3 provisional development chronology groups. Positive values mean larger residual with GMC.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.06,1,.94));fig.savefig(P/'Figure_P10_KF_baseline_regression_audit.png',dpi=180)
print(json.dumps(dict(overall=gs[0],group=gs[1:],clips_worse=sum(q['mean_paired_delta_px']>0 for q in cs),clips_total=len(cs),top_worse=sorted(cs,key=lambda q:q['mean_paired_delta_px'],reverse=True)[:3]),indent=2))
