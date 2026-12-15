from pathlib import Path
import json,csv
R=Path('/home/michael/DriveScene-phase3');B=R/'results/v2';Q=Path('/home/michael/DriveScene/results/v2')
def load(s):
 p=B/s
 return json.loads((p if p.exists() else Q/s).read_text())
ind=load('phase3_independent_validation/summary.json');root=load('phase3_root_cause_dev/summary.json');audit=load('phase3_closeout/audit.json')['totals'];sem=load('phase3_semantic_gated_free_space/semantic_gate_ablation_summary.json')['variant_results'];cand=load('phase3_candidate_interface/summary.json')['variants']['surface_1'];sweep=load('phase3_depth_only_ground_sweep/ground_threshold_sweep_summary.json')['threshold_results'];mini=load('phase3_expanded_mini_diagnostic/summary.json')['cohorts']['all']['surface_1'];depth=load('phase2_metric_depth_final_holdout/final_holdout_results.json')['frozen_drivescene_model']['depth_bins']
rows=[]
def chk(fig,label,shown,actual,source,dec=2):
 rows.append([fig,label,shown,actual,round(actual,dec),source,abs(shown-round(actual,dec))<1e-9])
for i,(a,b) in enumerate(zip([85.55,90.48,91.67],[15.18,23.07,34.18])):
 for label,x,k in [('free recall',a,'free_recall_on_sparse_reference_mean'),('false free',b,'false_free_rate_on_reference_occupied_mean')]:chk(21,str(sweep[i]['ground_abs_z_max_m'])+' '+label,x,100*sweep[i]['overall'][k],'ground_threshold_sweep_summary.json')
for name,a,b in zip(['depth_only','strict_main_plus_lane','broad_all_drivable_plus_lane','integrated'],[85.55,47.74,61.58,61.02],[15.18,4.32,5.44,4.26]):
 if name=='integrated':
  chk(22,name+' recall',a,100*cand['free_recall'],'candidate_interface/summary.json');chk(22,name+' false free',b,100*cand['false_free'],'candidate_interface/summary.json')
 else:
  chk(22,name+' recall',a,100*sem[name]['free_recall_on_sparse_reference_mean'],'semantic_gate_ablation_summary.json');chk(22,name+' false free',b,100*sem[name]['false_free_rate_on_reference_occupied_mean'],'semantic_gate_ablation_summary.json')
for k,v in zip(['point','surface_3','surface_1'],[.53,12.62,22.35]):chk(23,k,v,100*ind['variants'][k]['occupied_recall']['mean'],'independent/summary.json')
for k,v in zip(['selected','baseline_any','det_no_semantic','det_no_height','gt_normal','gt_neither','gt_oracle_depth','lidar_surface'],[20.76,21.13,21.13,22.33,26.90,29.11,6.36,6.82]):chk(24,k,v,100*root['frame_union'][k]['macro'],'root_cause_dev/summary.json')
for name,x,y in [('surface_1',5.66,61.14),('aligned_carry',6.90,64.39),('unaligned_carry',7.18,65.39),('repeat_surface_1',2.82,51.61)]:
 for k,v in [('false_free',x),('free_recall',y)]:chk(25,name+' '+k,v,100*ind['variants'][name][k]['mean'],'independent/summary.json')
for k,v in zip(['reference_free','reference_occupied','reference_unknown'],[1464864,1849940,90397196]):chk(26,k,v,audit[k],'closeout/audit.json',0)
keys=['free_recall','free_known_precision','occupied_recall','occupied_known_precision','false_free','false_occupied']
for k,v in zip(keys,[61.14,91.56,22.35,94.74,5.66,.76]):chk(27,k,v,100*ind['variants']['surface_1'][k]['mean'],'independent/summary.json')
for fig,k,vs in [(28,'free_recall',[82.82,61.90,23.64,5.34,.22]),(29,'false_free',[19.47,15.38,5.38,2.01,.47]),(30,'occupied_recall',[15.86,32.55,27.03,14.31,6.73])]:
 for band,v in zip(['0-10','10-20','20-40','40-60','60-80'],vs):chk(fig,band,v,100*ind['per_range'][band][k]['mean'],'independent/summary.json')
for i,v in enumerate([.769,2.792,4.633,10.950,15.554]):chk(31,str(i),v,depth[i]['mae_m'],'phase2 final_holdout_results.json',3)
for k,(m,n) in zip(['vehicle.bus.bendy','vehicle.car','human.pedestrian.adult','vehicle.truck','vehicle.motorcycle','vehicle.trailer','movable_object.trafficcone'],[(22,31),(294,510),(15,50),(8,36),(0,9),(0,16),(0,101)]):
 chk(32,k+' matched',m,root['by_class'][k]['matched'],'root_cause_dev/summary.json',0);chk(32,k+' eligible',n,root['by_class'][k]['eligible'],'root_cause_dev/summary.json',0)
for k,v in [('occupied_miss_no_surface_evidence',1405515),('occupied_miss_conflict',17166)]:chk(33,k,v,audit[k],'closeout/audit.json',0)
chk(34,'matched',373,sum(a['matched'] for a in root['by_class'].values()),'root_cause_dev/summary.json',0);chk(34,'unmatched',429,sum(a['eligible']-a['matched'] for a in root['by_class'].values()),'root_cause_dev/summary.json',0)
for k,v in zip(['free_recall','free_known_precision','false_free','occupied_recall','occupied_known_precision','false_occupied'],[66.87,92.42,5.60,23.43,94.95,1.11]):chk(35,k,v,100*mini[k]['mean'],'expanded_mini/summary.json')
for k,v in zip(['free_recall','free_known_precision','false_free','occupied_recall','occupied_known_precision','false_occupied'],[61.14,91.56,5.66,22.35,94.74,.76]):chk(35,'independent '+k,v,100*ind['variants']['surface_1'][k]['mean'],'independent/summary.json')
p=B/'phase3_chart_value_verification.csv'
with p.open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['figure','metric','plotted_value','source_value_full_precision','source_rounded','source_file','matches']);w.writerows(rows)
print('CHECKED',len(rows),'MATCH',sum(r[-1] for r in rows),'MISMATCH',[r for r in rows if not r[-1]])
