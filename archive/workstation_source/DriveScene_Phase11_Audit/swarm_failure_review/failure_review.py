"""Targeted, read-only review of the frozen Phase11 shortlist; no model inference."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import csv,json,hashlib,collections,math,time
from pathlib import Path
import numpy as np
H=Path('/home/michael'); A=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A')
O=A.parent/'swarm_failure_review';O.mkdir(exist_ok=True)
sources={};case=[]
def root(n):return H/f'DriveScene-phase{n}'/'results/v2'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def reg(p):
 p=Path(p)
 if str(p) not in sources:sources[str(p)]={'sha256':sha(p),'bytes':p.stat().st_size}
 return p
def rows(p):return list(csv.DictReader(reg(p).open(newline='')))
def read(p):return json.loads(reg(p).read_text())
def write(n,rr):
 assert rr,n
 with (O/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)));w.writeheader();w.writerows(rr)
def dump(n,a):(O/n).write_text(json.dumps(a,indent=2,allow_nan=False)+'\n')
def array(p):
 with np.load(reg(p),allow_pickle=False) as z:return {k:z[k] for k in z.files}
def close(a,b,tol=1e-6):assert math.isclose(float(a),float(b),rel_tol=tol,abs_tol=tol),(a,b)
def key(r):return (r['scene'],r['frame'],r['id'])
def richkey(r):return (r['scene'],r['frame'],r['id'],r['reference_id'],r['sample_token'])
def skey(r):return (r['scene'],r['frame'],r['actor_id'])
def f(x):return float(x) if x!='' else float('nan')
def num(x):return float(x) if np.isfinite(x) else ''
def vec(r,k):return np.array([f(r[x]) for x in k])
def norm(x):return np.linalg.norm(x,axis=-1)
def base(r):
 return {k:r[k] for k in ('phase','failure_type','scene','frame','actor_id','reference_key','value','severity','review_priority')}
def caseout(r,status,evidence,limit):
 case.append(dict(review_id=r['review_id'],**base(r),assessment=status,verified_evidence=evidence,remaining_limit=limit))
rr=rows(A/'failure_review_shortlist.csv')
for i,r in enumerate(rr):r['review_id']=f"R{i+1:03d}_P{r['phase']}_{r['scene']}"
assert len(rr)==38
v=rows(A/'failure_visual_review/visual_provenance.csv')
assert {r['review_id'] for r in v}=={r['review_id'] for r in rr}
verified_visuals=0;verified_raw=0
for r in v:
 for field in ['visual','camera_private','source','metadata_source','trajectory_npz','reference_npz']:
  p=r.get(field,'');h=r.get(field+'_sha256','')
  if field=='camera_private':h=r['camera_sha256']
  if p and h:
   assert sha(reg(p))==h,(field,p)
   if field=='visual':verified_visuals+=1
   elif field=='camera_private':verified_raw+=1
assert (verified_visuals,verified_raw)==(24,18)
# P3 same-frame evidence masks. Repeat changes FREE criterion only, same occupied evidence.
p=root(3)/'phase3_independent_validation'; p3=[]; detail3=[]
for r in rr:
 if r['phase']!='3':continue
 sc=r['scene'];tok=r['reference_key'];paths=list((p/'frames').glob('*'+tok+'.npz'));assert len(paths)==1
 z=array(paths[0]);st=z['state'];ro=z['reference_occupied'];rf=z['reference_free'];fr=z['free_evidence'];rep=z['repeated_free_evidence'];occ=z['occupied_surface_evidence'];ff=(st==1)&ro
 assert not np.any(ff&occ) and np.all(fr[ff]) and not np.any(rep&~fr)
 close(ff.sum()/ro.sum(),r['value'])
 m=(rep&~occ)&ro;false_repeat=int(m.sum())
 a=[q for q in rows(p/'scenes'/f'{sc}.csv') if q['token']==tok and q['range']=='all'];by={q['variant']:q for q in a};assert len(by)==6
 close(by['repeat_surface_1']['false_free_cells'],false_repeat)
 close(by['repeat_surface_1']['free_tp'],((rep&~occ)&rf).sum())
 close(by['surface_1']['false_free_cells'],ff.sum())
 close(by['surface_1']['free_tp'],((st==1)&rf).sum())
 row=dict(review_id=r['review_id'],scene=sc,token=tok,reference_occupied=int(ro.sum()),baseline_false_free=int(ff.sum()),false_free_with_repeat=false_repeat,unsafe_free_with_repeated_support=int((ff&rep).sum()),false_free_removed=int(ff.sum())-false_repeat,baseline_reference_free=int(rf.sum()),baseline_free_tp=int(by['surface_1']['free_tp']),repeat_free_tp=int(by['repeat_surface_1']['free_tp']),false_free_no_occ_surface_support=int((ff&~occ).sum()),false_free_first_time_only=int((ff&~rep).sum()))
 p3.append(row)
 for method,q in by.items():detail3.append(dict(review_id=r['review_id'],variant=method,**{k:q[k] for k in ('reference_free','reference_occupied','free_tp','false_free_cells','occupied_tp','false_occupied_cells')}))
 caseout(r,'MECHANISM_AT_GRID_OUTPUT_CONFIRMED',f"{row['baseline_false_free']} supported occupied cells were classified FREE with no occupied surface evidence; repeated-FREE variant leaves {false_repeat}, while supported free TP changes {row['baseline_free_tp']} to {row['repeat_free_tp']}.",'This is an exact saved mask intervention, not proof of upstream reason for missing actor-surface evidence; sparse reference not dense truth.')
write('phase3_grid_causal_diagnostic.csv',p3);write('phase3_same_frame_variant_counts.csv',detail3)
# P4 direct output identity collision vs distinct known references, and selected tracker switch sequences.
p=root(4)/'phase4p_online_test';ad=root(4)/'phase4p_audit';aud=rows(ad/'duplicate_events.csv')
metrics=rows(ad/'scene_metrics.csv');p4=[];detail4=[];p4s=[];detail4s=[]
for r in rr:
 if r['phase']!='4':continue
 sc=r['scene'];x=p/sc
 if r['failure_type']=='cross_view_duplicate_global_id':
  m=[q for q in aud if q['scene']==sc and q['frame']==r['frame'] and q['global_id']==r['actor_id'] and q['reference_ids']==r['reference_key'] and q['variant']==r['observation'].rsplit('(',1)[1][:-1]];assert len(m)==1,(r,m)
  q=m[0];var=q['variant'];gg=[k for k in rows(x/'global_ids.csv') if k['variant']==var and k['frame']==q['frame'] and k['camera']==q['camera'] and k['global_id']==q['global_id']]
  close(len(gg),r['value'])
  assert set(y['local_id'] for y in gg)==set(q['local_ids'].split(';'))
  assert sorted(y['reference_id'] for y in gg)==sorted(q['reference_ids'].split(';'))
  known={y['reference_id'] for y in gg if y['reference_id']}
  ls=[s for s in rows(x/'links.csv') if s['variant']==var and s['frame']==q['frame'] and s['accepted']=='1' and ((s['target_camera']==q['camera'] and s['target_id'] in q['local_ids'].split(';')) or (s['source_camera']==q['camera'] and s['source_id'] in q['local_ids'].split(';')))]
  for k in ls:detail4.append(dict(review_id=r['review_id'],**k))
  p4.append(dict(review_id=r['review_id'],scene=sc,variant=var,frame=q['frame'],camera=q['camera'],global_id=q['global_id'],local_ids=q['local_ids'],reference_ids=q['reference_ids'],distinct_known_reference_ids=len(known),unknown_reference_count=sum(not z['reference_id'] for z in gg),accepted_links_touching_records=len(ls),reference_conflict_proven=len(known)>1))
  status='DISTINCT_SUPPORTED_IDS_MERGED' if len(known)>1 else 'OUTPUT_ID_COLLISION_CONFIRMED_REFERENCE_INCOMPLETE'
  caseout(r,status,f"Variant {var} assigned {len(gg)} local IDs the same global ID {q['global_id']} in one camera/frame; {len(known)} distinct known reference IDs; {len(ls)} accepted links touch these nodes.",'Same-frame uniqueness violated; link records at one frame do not establish historical union path or selected single-camera model failure.')
 else:
  er=[z for z in rows(x/'events.csv') if z['variant']=='ds_track_a']
  switches=[z for z in er if z['id_switch']=='1']
  q=next(z for z in metrics if z['scene']==sc and z['variant']=='ds_track_a');close(q['id_switches'],r['value'])
  hist=collections.defaultdict(list)
  for z in sorted(er,key=lambda a:int(a['frame'])):
   if z['reference_id'] and z['track_id']:hist[z['reference_id']].append(z)
  recovered=0
  for z in switches:
   prev=[u for u in hist[z['reference_id']] if int(u['frame'])<int(z['frame']) and u['track_id']]
   prior=prev[-1] if prev else None
   diff=bool(prior and prior['track_id']!=z['track_id']);recovered+=diff
   detail4s.append(dict(review_id=r['review_id'],**z,prior_matched_frame=prior['frame'] if prior else '',prior_track_id=prior['track_id'] if prior else '',match_gap_frames=int(z['frame'])-int(prior['frame']) if prior else '',confirmed_changed_track=diff))
  p4s.append(dict(review_id=r['review_id'],scene=sc,independent_audit_switches=int(float(q['id_switches'])),archived_event_flags=len(switches),event_flags_with_prior_changed_track=recovered,known_difference=int(float(q['id_switches']))-len(switches)))
  caseout(r,'ARCHIVED_SWITCH_EVENT_HISTORY_RESOLVED',f"Independent audit counts {int(float(q['id_switches']))}; original events contain {len(switches)} marked switches, {recovered} show a changed track ID for the same reference after an earlier match.",'Audit and original event definitions may differ (recorded separately); event history does not show whether detection loss or association scoring caused the switch.')
write('phase4_duplicate_identity_cases.csv',p4)
if detail4:write('phase4_same_frame_accepted_links.csv',detail4)
write('phase4_scene_switch_reconciliation.csv',p4s)
if detail4s:write('phase4_switch_history.csv',detail4s)
# P5 natural-gap selected emissions; exact event gate contribution with paired variants.
p=root(5)/'phase5_actor_test';p5=[];detail5=[]
for r in rr:
 if r['phase']!='5':continue
 x=p/r['scene'];e=rows(x/'events_gap0.csv');a=rows(x/'actors_gap0.csv')
 sel=[z for z in e if z['variant']=='learned_selected' and z['status']=='annotation_absent' and z['emitted']=='1']
 close(len(sel),r['value']); same=[]
 for z in sel:
  q=[u for u in a if u['variant']=='learned_selected' and u['frame']==z['frame'] and u['id']==z['actor_id']];assert len(q)==1
  prior=[u for u in a if u['variant']=='learned_selected' and u['id']==z['actor_id'] and int(u['frame'])<int(z['frame']) and u['status']=='observed'];last=max(prior,key=lambda u:int(u['frame'])) if prior else None
  variants=[u for u in e if u['frame']==z['frame'] and u['actor_id']==z['actor_id'] and u['reference_id']==z['reference_id']]
  p5.append(dict(review_id=r['review_id'],scene=r['scene'],frame=z['frame'],actor_id=z['actor_id'],reference_id=z['reference_id'],age_s=z['age_s'],metric_age_s=q[0]['metric_age_s'],gate_score=q[0]['gate_score'],last_observed_frame=last['frame'] if last else '',last_observed_reference_id=last['reference_id'] if last else '',same_reference_as_last_observation=bool(last and last['reference_id']==z['reference_id']),variant_emissions=';'.join(f"{u['variant']}:{u['emitted']}" for u in variants)))
  for u in variants:detail5.append(dict(review_id=r['review_id'],**u))
 caseout(r,'ANNOTATION_ABSENT_EMISSION_EVENTS_RESOLVED',f"{len(sel)} exact learned-selected natural-gap events with absent reference annotation; paired TTL/observed-only records and prior observations retained.",'Absent annotation is not a confirmed false actor; cannot infer physical visibility/presence or ghost status without reviewing the exact frames.')
write('phase5_annotation_absent_event_cases.csv',p5);write('phase5_matched_persistence_variants.csv',detail5)
# P6 same-window model comparisons and raw measured/reference trajectory history.
p=root(6);pred=rows(p/'phase6_geometry_test/predictions.csv');mi=rows(p/'phase6_motion_test/measurement_rows.csv');fi=rows(p/'phase6_geometry_test/feature_index.csv')
assert len(set(key(a) for a in mi))==len(mi)
idx={key(k):i for i,k in enumerate(fi)};feat=array(p/'phase6_geometry_test/features.npz')['X'];names=read(p/'phase6_geometry_test/feature_schema.json')
mi_idx={key(u):u for u in mi};pridx={(u['method'],*key(u)):u for u in pred}
p6=[];detail6=[]
for r in rr:
 if r['phase']!='6':continue
 k=skey(r);m=mi_idx[k];i=idx[k];q=pridx[('hgb_l1',)+k]
 close(max(f(q['vector_error_mps']),f(q['closing_error_mps'])),r['value'])
 z=vec(m,['ref_vx','ref_vy']);w=vec(q,['vx','vy']);close(norm(w-z),q['vector_error_mps'])
 center=vec(m,['reference_center_x','reference_center_y']);raw=vec(m,['raw_x','raw_y'])
 hist=sorted([u for u in mi if u['scene']==k[0] and u['id']==k[2] and int(u['frame'])<=int(k[1])],key=lambda u:int(u['frame']))
 prev=hist[-2] if len(hist)>=2 else None
 gap=f(m['ts'])-f(prev['ts']) if prev else float('nan')
 same=bool(prev and prev['reference_id']==m['reference_id'] and m['reference_id'])
 prior_raw=vec(prev,['raw_x','raw_y']) if prev else np.array([np.nan,np.nan]);prior_ref=vec(prev,['reference_center_x','reference_center_y']) if prev else np.array([np.nan,np.nan])
 # Difference of finite-difference raw surface and matched reference center movement; only compare if references match.
 delta_v=norm((raw-prior_raw-center+prior_ref)/gap) if same and gap>0 else float('nan')
 zrow=dict(review_id=r['review_id'],scene=k[0],frame=k[1],actor_id=k[2],reference_id=m['reference_id'],reference_speed_mps=float(norm(z)),predicted_speed_mps=float(norm(w)),hgb_vector_error=f(q['vector_error_mps']),hgb_closing_error=f(q['closing_error_mps']),kf_vector_error=f(pridx[('cv_kf',)+k]['vector_error_mps']),zero_vector_error=f(pridx[('zero',)+k]['vector_error_mps']),range_m=f(m['ego_range_m']),history_count=m['history_count'],raw_surface_to_reference_center_offset_m=float(norm(raw-center)),previous_reference_same=same,prior_gap_s=num(gap),raw_vs_reference_displacement_rate_error_mps=num(delta_v),raw_motion_rate_mps=num(norm((raw-prior_raw)/gap)) if same else '',reference_center_motion_rate_mps=num(norm((center-prior_ref)/gap)) if same else '')
 for n in ['last_depth_rate','last_dx','last_dy','net_over_path','sigma','span']:
  zrow['feature_'+n]=float(feat[i,names.index(n)])
 p6.append(zrow)
 for u in hist[-5:]:
  detail6.append(dict(review_id=r['review_id'],**u))
 caseout(r,'EXACT_VELOCITY_OUTLIER_DIAGNOSTIC',f"Reference speed {norm(z):.3f}m/s, HGB speed {norm(w):.3f}m/s; vector error {f(q['vector_error_mps']):.3f}m/s. Raw surface-to-reference-center offset {norm(raw-center):.3f}m. Previous supported reference {'unchanged' if same else 'changed/unknown'}; paired baseline and history included.",'Raw surface-to-center discrepancy is not pure depth error; may include physical surface offset, association, pose/timestamp, detection or depth estimation error. This is diagnostic not a controlled raw-depth intervention.')
write('phase6_velocity_outlier_cases.csv',p6);write('phase6_observation_histories.csv',detail6)
# P7 exact anchor translation counterfactual: no motion retraining, no feedback into estimator.
p=root(7);d=p/'phase67_scaling_data_test';g=p/'phase67_scaling_confirmation';ti=rows(d/'trajectory_index.csv');idx={key(a):i for i,a in enumerate(ti)};t=array(d/'trajectory.npz');pred=array(g/'predictions.npz');p7=[];points7=[]
for r in rr:
 if r['phase']!='7':continue
 i=idx[skey(r)];assert ti[i]['reference_id']+'/'+ti[i]['sample_token']==r['reference_key'].split('/')[1]+'/'+r['reference_key'].split('/')[0]
 assert ti[i]['reference_valid']=='1'
 anc=t['anchor'][i]-t['reference_anchor'][i]
 for method in ['cv_kf','cv_hgb','lstm']:
  e=pred[method][i]-t['reference'][i];m=e-anc;corrected=pred[method][i]-anc
  ade=float(norm(e).mean());disp=float(norm(m).mean());close(norm(corrected-t['reference'][i]).mean(),disp)
  if method=='cv_hgb':close(ade,r['value'])
  # Identity: average squared absolute error = anchor squared + motion squared + 2 mean dot.
  a2=float(anc@anc);m2=float(np.mean(norm(m)**2));cross=float(2*np.mean(m@anc));close(np.mean(norm(e)**2),a2+m2+cross)
  p7.append(dict(review_id=r['review_id'],scene=r['scene'],frame=r['frame'],actor_id=r['actor_id'],row=i,method=method,absolute_ade_m=ade,oracle_anchor_ade_m=disp,anchor_error_m=float(norm(anc)),forecast_motion_ade_m=disp,absolute_minus_oracle_ade_m=ade-disp,anchor_sq_m2=a2,mean_motion_sq_m2=m2,mean_twice_dot_m2=cross,absolute_mean_sq_m2=float(np.mean(norm(e)**2))))
  for j in range(6):points7.append(dict(review_id=r['review_id'],method=method,horizon=float(t['query_times'][i,j]),absolute_error_m=float(norm(e[j])),oracle_anchor_error_m=float(norm(m[j])),anchor_error_m=float(norm(anc))))
 q=next(z for z in p7 if z['review_id']==r['review_id'] and z['method']=='cv_hgb')
 caseout(r,'ORACLE_ANCHOR_TRANSLATION_DIAGNOSTIC',f"CV-HGB 3s absolute ADE {q['absolute_ade_m']:.3f}m falls to {q['oracle_anchor_ade_m']:.3f}m when translated to the reference anchor; original anchor error {q['anchor_error_m']:.3f}m.",'Oracle translation is a numerical component intervention on saved forecasts; not a deployable model, no claim the upstream anchor error is solely depth.')
write('phase7_oracle_anchor_cases.csv',p7);write('phase7_oracle_anchor_per_horizon.csv',points7)
# P8 exact covariance-score geometry using saved local rotation and frozen 90% shape matrices.
p=root(8);g=p/'phase8_G';d=p/'phase8G_transfer_data_test';ti=rows(d/'trajectory_index.csv');idx={richkey(z):i for i,z in enumerate(ti)};t=array(d/'trajectory.npz')
methods=['fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse'];geom={m:array(g/(m+'_geometry.npz')) for m in methods};recs={m:rows(g/(m+'_rows.csv')) for m in methods}
p8=[];detail8=[]
for r in rr:
 if r['phase']!='8':continue
 sample,refid=r['reference_key'].split('/');i=idx[r['scene'],r['frame'],r['actor_id'],refid,sample];assert ti[i]['reference_valid']=='1'
 for m in methods:
  z=geom[m];q=recs[m][i];assert richkey(q)==richkey(ti[i]);assert np.array_equal(z['prediction'][i],geom[methods[0]]['prediction'][i])
  e=z['reference'][i]-z['prediction'][i];loc=e@t['rotation'][i];S=z['ellipse_shape'][i]
  vals,U=np.linalg.eigh(S);assert (vals>0).all()
  rnorm=np.sqrt(np.einsum('ni,nij,nj->n',loc,np.linalg.inv(S),loc));inside=rnorm<=1
  close(inside.all(),float(q['covered']))
  area=np.pi*np.sqrt(np.linalg.det(S));close(area.mean(),q['mean_area_m2'])
  if m==methods[-1]:close(area.mean(),r['value'])
  p8.append(dict(review_id=r['review_id'],scene=r['scene'],frame=r['frame'],actor_id=r['actor_id'],method=m,coverage=int(inside.all()),mean_area_m2=float(area.mean()),mean_prediction_error_m=float(norm(e).mean()),failed_horizons=int((~inside).sum()),max_normalized_radius=float(rnorm.max()),first_failed_horizon_s=float(t['query_times'][i,np.flatnonzero(~inside)[0]]) if not inside.all() else '',mean_major_axis_m=float(np.sqrt(vals[:,1]).mean()),mean_minor_axis_m=float(np.sqrt(vals[:,0]).mean())))
  for j in range(6):
   scaled=loc[j]@U[j]/np.sqrt(vals[j]);detail8.append(dict(review_id=r['review_id'],method=m,horizon_s=float(t['query_times'][i,j]),error_m=float(norm(e[j])),normalized_radius=float(rnorm[j]),inside=bool(inside[j]),minor_axis_m=float(np.sqrt(vals[j,0])),major_axis_m=float(np.sqrt(vals[j,1])),minor_axis_normalized_abs=float(abs(scaled[0])),major_axis_normalized_abs=float(abs(scaled[1]))))
 q=[u for u in p8 if u['review_id']==r['review_id']]
 caseout(r,'EXACT_REGION_GEOMETRY_COUNTERFACTUAL',f"Same forecast center; circle joint covered={q[0]['coverage']}, fixed propagated ellipse covered={q[1]['coverage']}, conditioned propagated ellipse covered={q[2]['coverage']}; conditioned normalized residual peaks at {q[2]['max_normalized_radius']:.3f} (>1 misses).",'Frozen geometry comparison isolates region shape/calibration as compared bundles, not individual covariance terms; no label tuning or causal safety/risk claim.')
write('phase8_region_miss_cases.csv',p8);write('phase8_miss_per_horizon.csv',detail8)
assert len(case)==38 and len({r['review_id'] for r in case})==38
write('case_assessments.csv',case)
s3={k:sum(z[k] for z in p3) for k in ['reference_occupied','baseline_false_free','false_free_with_repeat','false_free_removed','baseline_reference_free','baseline_free_tp','repeat_free_tp','false_free_no_occ_surface_support']}
q7=[r for r in p7 if r['method']=='cv_hgb'];q8=[r for r in p8 if r['method']==methods[-1]]
summary=dict(status='PASS_TARGETED_NUMERICAL_REVIEW_NOT_CAUSAL_PIPELINE_CERTIFICATION',shortlist_cases=len(case),verified_visual_hashes=verified_visuals,verified_camera_hashes=verified_raw,source_files=len(sources),phase3=s3,phase4=dict(duplicates=len(p4),distinct_known_reference_merges=sum(z['reference_conflict_proven'] for z in p4),unknown_reference_count=sum(z['unknown_reference_count'] for z in p4),scene_switch_audit_total=sum(z['independent_audit_switches'] for z in p4s),archived_event_flags=sum(z['archived_event_flags'] for z in p4s),flags_with_prior_changed_track=sum(z['event_flags_with_prior_changed_track'] for z in p4s)),phase5=dict(absent_events=len(p5),age_s=sorted(float(z['age_s']) for z in p5)),phase6=dict(cases=len(p6),same_reference_prev=sum(z['previous_reference_same'] for z in p6),raw_offset_m=[z['raw_surface_to_reference_center_offset_m'] for z in p6],hgb_error=[z['hgb_vector_error'] for z in p6],zero_error=[z['zero_vector_error'] for z in p6]),phase7=dict(cases=len(q7),mean_absolute_ade=float(np.mean([u['absolute_ade_m'] for u in q7])),mean_oracle_ade=float(np.mean([u['oracle_anchor_ade_m'] for u in q7])),anchor_error_m=[u['anchor_error_m'] for u in q7]),phase8=dict(cases=len(q8),covered_by_fixed_circle=sum(z['coverage'] for z in p8 if z['method']==methods[0]),covered_by_fixed_propagated=sum(z['coverage'] for z in p8 if z['method']==methods[1]),covered_by_conditioned=sum(z['coverage'] for z in q8)),scope='Retrospective frozen shortlist; worst-case selection is not frequency estimation, no new inference or training, no raw images exported, no complete physical causal attribution. Hash validation is provenance, not human pixel review. All references and predictions remain on the authorized workstation.')
write('input_provenance.csv',[dict(path=k,**v) for k,v in sources.items()]);dump('summary.json',summary)
print(json.dumps(summary,indent=2),flush=True)
