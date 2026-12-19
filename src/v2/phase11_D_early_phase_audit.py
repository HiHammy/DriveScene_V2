"""Descriptive archival P1/P2 audit. No inference or model changes."""
import csv,json,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11B_early_phases')
B.mkdir(exist_ok=True);R=Path('/home/michael/DriveScene/results/v2');P=Path('/home/michael/DriveScene-phase3/results/v2/segformer_b2_8k_recovery_verified_dev')
def read(p):return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def write(name,rr):
 with (B/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
sources=[P/'summary.csv',P/'per_image_lane_iou.csv']
base=list(csv.DictReader(sources[1].open()));summary=list(csv.DictReader(sources[0].open()))[0]
assert len(base)==int(summary['development_samples'])==1000 and len({r['sample_id'] for r in base})==1000
arr=[]
for r in base:
 i,u,g,p=(int(r[k]) for k in ['lane_intersection_pixels','lane_union_pixels','ground_truth_lane_pixels','predicted_lane_pixels'])
 assert 0<=i<=min(g,p) and u==g+p-i
 if u:assert abs(i/u-float(r['lane_iou']))<1e-9
 arr.append(dict(sample_id=r['sample_id'],intersection=i,union=u,gt=g,pred=p,classification='miss_all_gt_lane_pixels' if g>0 and i==0 else 'false_positive_on_absent_gt' if g==0 and p>0 else 'no_gt_no_prediction' if g==p==0 else 'partial_or_complete_overlap'))
def aggregate(rr):
 I=sum(r['intersection'] for r in rr);U=sum(r['union'] for r in rr);G=sum(r['gt'] for r in rr);P=sum(r['pred'] for r in rr)
 return dict(images=len(rr),gt_pixels=G,pred_pixels=P,pixel_iou=I/U if U else None,pixel_recall=I/G if G else None,pixel_precision=I/P if P else None,mean_nonempty_image_iou=float(np.mean([r['intersection']/r['union'] for r in rr if r['union']])) if U else None,zero_intersection_gt_positive=sum(r['gt']>0 and r['intersection']==0 for r in rr),pred_on_gt_absent=sum(r['gt']==0 and r['pred']>0 for r in rr))
g=aggregate(arr);assert abs(g['pixel_iou']-float(summary['lane_iou']))<1e-9
# Descriptive fixed pixel-area buckets (not retraining, not statistical independence).
strata=[('absent',lambda t:t==0),('1-999',lambda t:0<t<1000),('1000-2999',lambda t:1000<=t<3000),('3000+',lambda t:t>=3000)]
a=[dict(gt_lane_pixels=k,**aggregate([r for r in arr if fn(r['gt'])])) for k,fn in strata]
write('phase1_lane_support_strata.csv',a)
write('phase1_lane_flagged_images.csv',[r for r in arr if r['classification'] in ('miss_all_gt_lane_pixels','false_positive_on_absent_gt')])
dump(B/'phase1_summary.json',dict(scope='Recovered checkpoint, 1000 development images; not final independent holdout or original checkpoint parity. Per-image sufficient statistics recomputed; ground truth lane pixels describe annotation support, not necessarily physical road visibility.',recomputed=g,archived_iou=float(summary['lane_iou']),strata=a))
f=R/'phase2_metric_depth_final_holdout/final_holdout_results.json';c=R/'phase2_metric_depth_calibration/metric_calibration_results.json';m=R/'phase2_metric_depth_monotonic/monotonic_calibration_results.json';sources += [f,c,m]
h=read(f);raw=h['raw_vkitti'];adapt=h['frozen_drivescene_model'];assert h['model_selection_frozen_before_evaluation'] and h['holdout_frame_count']==81
bb=[]
for x,y in zip(raw['depth_bins'],adapt['depth_bins']):
 assert (x['min_depth_m'],x['max_depth_m'],x['count'])==(y['min_depth_m'],y['max_depth_m'],y['count'])
 bb.append(dict(min_depth_m=x['min_depth_m'],max_depth_m=x['max_depth_m'],count=x['count'],raw_mae_m=x['mae_m'],adapted_mae_m=y['mae_m'],mae_delta_m=y['mae_m']-x['mae_m'],raw_delta1=x['delta1'],adapted_delta1=y['delta1']))
write('phase2_holdout_depth_bin_comparison.csv',bb)
parity=[]
for tag,z in [('raw',raw),('adapted',adapt)]:
 n=sum(t['count'] for t in z['depth_bins']);w=sum(t['count']*t['mae_m'] for t in z['depth_bins'])/n
 macro=np.mean([t['mae_m'] for t in z['depth_bins']]);assert n==z['overall']['count']
 assert abs(w-z['overall']['mae_m'])<1e-5,(tag,w,z['overall']['mae_m'])
 assert abs(macro-z['macro_bin_mae_m'])<1e-9
 parity.append(dict(method=tag,point_weighted_mae_m=w,archived_mae_m=z['overall']['mae_m'],equal_bin_mae_m=float(macro),archived_equal_bin_mae_m=z['macro_bin_mae_m']))
write('phase2_aggregation_parity.csv',parity)
cc=read(c);mm=read(m);assert cc['final_holdout_scenes_touched']==mm['final_holdout_scenes_touched']==0
assert cc['internal_validation']['raw']==mm['internal_validation']['raw']
v=[dict(method=k,count=q['count'],mae_m=q['mae_m'],rmse_m=q['rmse_m'],delta1=q['delta1']) for k,q in cc['internal_validation'].items()]
q=mm['internal_validation']['monotonic_calibration'];v.append(dict(method='monotonic',count=q['count'],mae_m=q['mae_m'],rmse_m=q['rmse_m'],delta1=q['delta1']))
assert len({r['count'] for r in v})==1
write('phase2_development_calibration_comparison.csv',v)
dump(B/'phase2_summary.json',dict(scope='Original frozen final holdout consisted of 81 frames across two nuScenes mini scenes. 212778 projected LiDAR points are not independent samples; no CI or significance asserted. Archive contains aggregates, not matched raw error arrays in these files. Internal validation distinct from holdout; not pooled. Improvements can reverse by range.',holdout_scenes=h['holdout_scenes'],holdout_frames=h['holdout_frame_count'],raw_mae=raw['overall']['mae_m'],adapted_mae=adapt['overall']['mae_m'],raw_delta1=raw['overall']['delta1'],adapted_delta1=adapt['overall']['delta1'],bin_results=bb,development=v,parity=parity))
fig,ax=plt.subplots(figsize=(8,4.5));x=np.arange(len(a));ax.bar(x-.18,[r['pixel_iou'] or 0 for r in a],.36,label='Pixel IoU');ax.bar(x+.18,[r['pixel_recall'] or 0 for r in a],.36,label='Pixel recall');ax.set_xticks(x,[r['gt_lane_pixels']+'\n(n='+str(r['images'])+')' for r in a]);ax.set_ylim(0,1);ax.set_xlabel('Annotated lane pixel support (development images)');ax.set_title('Phase 1: recovered lane evidence by annotation area');ax.text(0,.08,'Recall undefined\nif no GT',ha='center',fontsize=8);ax.legend();fig.tight_layout();fig.savefig(B/'phase1_lane_support.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(figsize=(8,4.5));x=np.arange(len(bb));ax.bar(x-.18,[r['raw_mae_m'] for r in bb],.36,label='Original VKITTI model');ax.bar(x+.18,[r['adapted_mae_m'] for r in bb],.36,label='Frozen adapted depth head');ax.set_xticks(x,[f"{r['min_depth_m']:g}–{r['max_depth_m']:g}" for r in bb]);ax.set_ylabel('Mean absolute error (m)');ax.set_xlabel('Reference depth bin (m), 2 holdout scenes');ax.set_title('Phase 2: depth error by range');ax.legend();fig.tight_layout();fig.savefig(B/'phase2_holdout_bins.png',dpi=170);plt.close(fig)
write('input_provenance.csv',[dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sources])
print(json.dumps(dict(phase1=g,phase2_raw_mae=raw['overall']['mae_m'],phase2_adapted_mae=adapt['overall']['mae_m'],depth_bin_deltas=[r['mae_delta_m'] for r in bb],calibration=v,parity=parity),indent=2))
