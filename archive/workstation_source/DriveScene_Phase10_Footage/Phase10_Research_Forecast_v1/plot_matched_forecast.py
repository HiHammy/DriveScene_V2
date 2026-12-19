"""Generate Phase10 matched-cache forecast ablation figure from written summary."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
P=Path(__file__).resolve().parent
with (P/'summary.csv').open() as f:rows=list(csv.DictReader(f))
fig,axes=plt.subplots(1,2,figsize=(13,5.7),sharey=True)
methods=['CP','CV','KF','robust','CA','CA_blend25']
labels=['Constant\nposition','Constant\nvelocity','Kalman\nfilter','Robust\nvelocity','Constant\nacceleration','25% CA\nblend']
for ax,v,title in zip(axes,['D8_M0','D8_M8'],['No motion compensation','Motion compensated']):
    r={q['method']:q for q in rows if q['cohort']=='common_CA' and q['group']=='ALL' and q['horizon_s']=='2.0' and q['variant']==v}
    y=[float(r[m]['mean_FDE_px']) for m in methods]
    bars=ax.bar(np.arange(len(y)),y,color=['#a0aec0','#4a90b5','#7d8ea3','#23978b','#c35d52','#e5a75c'])
    ax.bar_label(bars,fmt='%.1f',padding=3,fontsize=9)
    ax.set_title(title,weight='bold');ax.set_xticks(range(6),labels,fontsize=8)
    ax.set_ylim(0,56);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
axes[0].set_ylabel('Mean final detector-center residual (px)')
fig.suptitle('DriveScene V2 Phase 10 | Matched two-second image-space forecasts',fontsize=15,weight='bold')
fig.text(.5,.025,'21,428 common anchors in 66 clips; 3 provisional chronology groups. Future detector links are proxies, not ground truth.',ha='center',fontsize=9)
fig.tight_layout(rect=(0,.07,1,.93));fig.savefig(P/'Figure_P10_matched_forecast_ablation.png',dpi=180,bbox_inches='tight')
