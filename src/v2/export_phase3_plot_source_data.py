from pathlib import Path
import json,csv,shutil
R=Path('/home/michael/DriveScene-phase3')
O=R/'results/v2/phase3_review_graphics/10_plot_source_data'
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase3_Review_Graphics/10_plot_source_data')
O.mkdir(exist_ok=True)
# Exact source values, not values retyped from rounded charts. Store JSON path so every plotted value is auditable.
rows=[]
def load(path):
 p=R/path
 if not p.exists():p=Path('/home/michael/DriveScene')/path
 assert p.exists(),p
 return json.loads(p.read_text())
def emit(fig,src,path,metric,category,value,unit='ratio'):
 rows.append([fig,src,path,metric,category,value,unit])
base='results/v2/'
sweep=base+'phase3_depth_only_ground_sweep/ground_threshold_sweep_summary.json'
for i,a in enumerate(load(sweep)['threshold_results']):
 for k in ['free_recall_on_sparse_reference_mean','false_free_rate_on_reference_occupied_mean']:
  emit(21,sweep,f'threshold_results[{i}].overall.{k}',k,str(a['ground_abs_z_max_m']),a['overall'][k])
sem=base+'phase3_semantic_gated_free_space/semantic_gate_ablation_summary.json'
for name,a in load(sem)['variant_results'].items():
 for k in ['free_recall_on_sparse_reference_mean','false_free_rate_on_reference_occupied_mean']:
  emit(22,sem,f'variant_results.{name}.{k}',k,name,a[k])
# Integrated 81-frame current candidate is separately reported by the actor-surface experiment.
surface=base+'phase3_actor_surface_evidence/summary.json'
candidate=base+'phase3_candidate_interface/summary.json'
for k in ['free_recall','false_free']:
 emit(22,candidate,'variants.surface_1.'+k,k,'integrated current candidate',load(candidate)['variants']['surface_1'][k])
# Save full numerical summaries, and explicit figure cross-references.
ind=base+'phase3_independent_validation/summary.json';j=load(ind)
metrics=['free_recall','false_free','free_known_precision','occupied_recall','false_occupied','occupied_known_precision']
for name,a in j['variants'].items():
 for k in metrics:
  for fig in ([23,25,27] if k=='occupied_recall' else [25,27]):
   emit(fig,ind,f'variants.{name}.{k}.mean',k,name,a[k]['mean'])
for band,a in j['per_range'].items():
 for fig,k in [(28,'free_recall'),(29,'false_free'),(30,'occupied_recall')]:
  emit(fig,ind,f'per_range.{band}.{k}.mean',k,band,a[k]['mean'])
root=base+'phase3_root_cause_dev/summary.json';j2=load(root)
for name,a in j2['frame_union'].items():
 for k in ['macro','micro','hits','reference']:emit(24,root,f'frame_union.{name}.{k}',k,name,a[k],'cells' if k in ['hits','reference'] else 'ratio')
for name,a in j2['by_class'].items():
 for k in ['matched','eligible']:emit(32,root,f'by_class.{name}.{k}',k,name,a[k],'actor observations')
 if a['eligible']:emit(32,root,f'by_class.{name}.matched / eligible','match ratio',name,a['matched']/a['eligible'])
for k in ['matched_actors','eligible_actors']:emit(34,root,k,k,'all eligible',j2[k],'actor observations')
audit=base+'phase3_closeout/audit.json'
for k,v in load(audit)['totals'].items():
 emit(26 if k.startswith('reference_') and k in ['reference_free','reference_occupied','reference_unknown'] else 33,audit,f'totals.{k}',k,'all independent cells',v,'cells')
depth=base+'phase2_metric_depth_final_holdout/final_holdout_results.json'
j3=load(depth)
print('frozen depth keys',list(j3['frozen_drivescene_model']))
for i,a in enumerate(j3['frozen_drivescene_model']['depth_bins']):
 emit(31,depth,f'frozen_drivescene_model.depth_bins[{i}].mae_m','depth MAE',f"{a['min_depth_m']}-{a['max_depth_m']}",a['mae_m'],'m')
 emit(31,depth,f'frozen_drivescene_model.depth_bins[{i}].mae_m / 0.5','cell widths',f"{a['min_depth_m']}-{a['max_depth_m']}",a['mae_m']/.5,'cell widths')
mini=base+'phase3_expanded_mini_diagnostic/summary.json'
print('mini policies',list(load(mini)['cohorts']['all']))
for cohort,src,policies in [('expanded development',mini,load(mini)['cohorts']['all']),('independent',ind,j['variants'])]:
 for name,a in policies.items():
  for k in metrics:emit(35,src,(f'cohorts.all.{name}.{k}.mean' if src==mini else f'variants.{name}.{k}.mean'),k,cohort+' / '+name,a[k]['mean'])
with (O/'exact_source_values.csv').open('w',newline='') as h:
 w=csv.writer(h,lineterminator='\n');w.writerow(['figure','original_source','json_key_or_formula','metric','category','exact_value','unit']);w.writerows(rows)
for rel in [sweep,sem,surface,candidate,ind,root,audit,depth,mini,base+'phase3_integrated_evidence_v2/summary.json']:
 p=R/rel
 if not p.exists():p=Path('/home/michael/DriveScene')/rel
 dest=O/'original_summaries'/Path(rel).parent.name/p.name
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
(O/'README.txt').write_text('Exact source-value CSV is an expanded audit table (includes comparison arms and metrics beyond those drawn); original summary JSONs are unmodified copies. Plot numbers are rounded for display; figure generator contains displayed values and source descriptions. Full original frame CSVs, NPZ grids, model weights and logs remain in DriveScene_V2_Raw_Evidence. Figure 22 integrated candidate source is the original candidate-interface summary; Figure 36 classical and Phase 1 source values are in Phase 1 review_plot_data.csv. No experiment rerun.\n')
shutil.copytree(O,W,dirs_exist_ok=True)
print('Exact source values',len(rows),flush=True)
