"""Phase 11 final analysis checkpoint: cross-phase failure register, verification, local source archive."""
from pathlib import Path
import csv,json,hashlib,collections,shutil
import pandas as pd,numpy as np
from PIL import Image,ImageDraw
R=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
O=R/'Final_Synthesis_20261218_v4'
S=O/'editorial_evidence'
P=R.parent/'DriveScene_Phase10_Footage'
D=Path('/home/michael/DriveScene-phase10/docs/V2')
assert (S/'editorial_summary.json').exists()
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def rd(p):return pd.read_csv(p,keep_default_na=False)
def write(p,obj):p.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def csvout(p,data):pd.DataFrame(data).to_csv(p,index=False)
def row(phase,cohort,kind,key,value,unit,observation,ref,limit,source,visual=''):
    records.append(dict(phase=phase,cohort=cohort,record_kind=kind,record_key=key,metric_value=value,unit=unit,observation=observation,reference_type=ref,causal_or_selection_limit=limit,source=str(source),visual=visual))
records=[]
p=R/'11B_early_phases/phase1_lane_flagged_images.csv';d=rd(p)
for r in d.itertuples(index=False):
    row(1,'recovered 1000-image development','lane_annotation_disagreement',r.sample_id,r.pred if r.gt==0 else r.gt,'pixels',r.classification,'BDD lane annotation','Annotation support, not inferred physical lane failure; not new holdout.',p)
p=R/'11B_early_phases/phase2_holdout_depth_bin_comparison.csv';d=rd(p)
for r in d.itertuples(index=False):
    if r.mae_delta_m>0:
        row(2,'historical two-scene holdout','depth_range_regression',f'{r.min_depth_m:g}-{r.max_depth_m:g}m',r.mae_delta_m,'m MAE delta','Adapted minus raw error; range bin','Projected LiDAR support','Range aggregate, not independent points or individual failure event.',p)
p=O/'historical_failure_flags.csv';d=rd(p)
for i,r in enumerate(d.itertuples(index=False)):
    row(int(r.phase),'historical Phase3-8 flags',r.failure_type,f'{r.scene}/{r.frame}/{r.actor_id}/row{i}',r.value,r.unit,r.observation,'Archived phase-specific reference','Threshold flag, not unique incident; '+r.cause_status,p)
p9=D/'phase9_review_evidence'
for r in rd(p9/'case_inventory.csv').itertuples(index=False):
    row(9,'fresh CARLA visual review','geometry_review_case_'+r.case_type,f'{r.episode}/{r.frame}',r.false_count,'supported false-FREE cells','Adapted geometric case; original false FREE='+str(r.original_false_free),'Sparse simulator reference','Purpose-selected review, includes recovery and typical cases, not a random prevalence sample.',p9/'case_inventory.csv',str(R.parent/'DriveScene_Phase9_Report_Review/case_plates'/r.file))
for r in rd(p9/'risk_representative_cases.csv').itertuples(index=False):
    row(9,'fresh CARLA visual review','risk_region_case_'+r.case,f'{r.variant}/{r.episode}/{r.frame}/{r.track_id}',r.possible_exact,'binary exact-intersection flag',f'Actual-disk reference={r.truth_actual_disk}; outer={r.possible_outer}','Simulated future disk proxy','Risk geometry only; archived joint coverage omitted because superseded.',p9/'risk_representative_cases.csv')
for r in rd(p9/'tracking_id_switch_frames.csv').itertuples(index=False):
    row(9,'fresh CARLA targeted association review','identity_switch_review',f'{r.episode}/{r.frame}/{r.reference_id}',r.id_switch,'switch flag','Adjacent-frame review, matched tracks='+str(r.matched_tracks),'Simulator actor identity','Purpose-selected sequence; neighboring rows may not be switch incidents.',p9/'tracking_id_switch_frames.csv')
for r in rd(p9/'detector_unmatched_target.csv').itertuples(index=False):
    row(9,'fresh CARLA targeted detection review','unmatched_eligible_actor',f'{r.episode}/{r.frame}/{r.actor_id}',r.visible_support_pixels,'support pixels','Eligible target unmatched','Simulator projected reference','Does not isolate calibration/visibility/classification reason.',p9/'detector_unmatched_target.csv')
p=O/'phase10_reference_frame_diagnostics.csv';d=rd(p)
for r in d[(d.arm=='D2_age2')&(d.both_gt_miss>0)].itertuples(index=False):
    row(10,'historical nuScenes common odd frames','correlated_reference_miss',f'{r.scene}/{r.frame}',r.both_gt_miss,'projected reference boxes missed by both',f'{r.both_gt_miss}/{r.gt} reference boxes jointly missed','Official projected reference and dense detector proxy','Per-frame group; repeated actor across frames possible; not Tesla truth.',p)
p=O/'tesla_forecast_per_clip_reconciled.csv';d=rd(p)
for r in d[d.delta>0].itertuples(index=False):
    row(10,'Tesla development matched pixel endpoints','coordinate_candidate_regression',r.clip,r.delta,'px FDE delta','Coordinate forecast worse than same-history raw robust baseline','Future detector-proxy target','Clip summary, not independent drive or metric motion.',p)
p=O/'cadence_paired_clip_quality.csv';d=rd(p);d.loss_pp=pd.to_numeric(d.loss_pp,errors='coerce')
for r in d[(d.references>0)&(d.loss_pp>2)].itertuples(index=False):
    row(10,'Tesla cadence development','cadence_clip_loss_over_2pp',f'{r.clip}/{r.arm}',r.loss_pp,'percentage point loss',f'{r.references} detector references on clip','Dense detector proxy','Descriptive local threshold; frozen acceptance applies only to pooled eval cohort.',p)
csvout(O/'cross_phase_failure_evidence_register.csv',records)
by=collections.Counter((r['phase'],r['record_kind']) for r in records)
csvout(O/'cross_phase_failure_register_counts.csv',[{'phase':p,'record_kind':k,'records':v,'scope':'Different diagnostic units and selection rules. Do not sum into distinct failure events or compare prevalence.'} for (p,k),v in sorted(by.items())])
# Check consolidated values and manifests (separate from source-derived script).
A=json.loads((O/'analysis_summary.json').read_text());E=json.loads((S/'editorial_summary.json').read_text())
check=[]
for r in rd(O/'analysis_input_manifest.csv').itertuples(index=False):
    p=Path(r.path); assert p.is_file() and p.stat().st_size==int(r.bytes) and sha(p)==r.sha256,p
    check.append({'kind':'source_rehash','path':str(p),'sha256':r.sha256,'status':'PASS'})
m=rd(O/'master_ablation_matrix.csv')
assert len(m)==A['matrix_rows']
assert np.allclose(m.candidate_value-m.baseline_value,m.delta_candidate_minus_baseline,rtol=1e-9,atol=1e-10)
supp=rd(S/'phase10_historical_matched_contrasts.csv')
assert len(supp)==E['additional_historical_phase10_contrasts']
assert np.allclose(supp.candidate_value-supp.baseline_value,supp.delta,rtol=1e-9,atol=1e-10)
for r in rd(S/'phase10_historical_summary_index.csv').itertuples(index=False):
    p=Path(r.path);assert sha(p)==r.sha256 and len(rd(p))==r.rows
    check.append({'kind':'historical_phase10_summary','path':str(p),'sha256':r.sha256,'status':'PASS'})
# Verify actual pixels without re-exporting private originals. A modest internal audit sheet only.
fv=rd(S/'figure_manifest.csv');assert len(fv)==17
qa=S/'qa_internal';qa.mkdir(exist_ok=False)
for n,start in enumerate(range(0,len(fv),6),1):
    panel=Image.new('RGB',(960,780),'#e8edf0');d=ImageDraw.Draw(panel)
    for i,r in enumerate(fv.iloc[start:start+6].itertuples(index=False)):
        p=S/r.file;assert sha(p)==r.sha256
        with Image.open(p) as im:
            im.load();assert im.width>=1000 and im.height>=600
            check.append({'kind':'individual_figure','path':str(p),'sha256':r.sha256,'status':'PASS'})
            im=im.convert('RGB');im.thumbnail((466,236))
            x=(i%2)*480+(480-im.width)//2;y=(i//2)*260+18;panel.paste(im,(x,y));d.text(((i%2)*480+7,(i//2)*260+2),r.figure_id,fill='black')
    panel.save(qa/f'preview_{n}.jpg',quality=82)
# Check existing exact review PNGs as links, not copied datasets.
rv=rd(O/'targeted_case_review_register.csv')
nvisual=0
for r in rv.itertuples(index=False):
    if not r.visual:continue
    p=Path(r.visual);assert sha(p)==r.visual_sha256
    with Image.open(p) as im:im.verify()
    nvisual+=1
    check.append({'kind':'historic_exact_case_visual','path':str(p),'sha256':r.visual_sha256,'status':'PASS'})
assert nvisual==24
# Verify actual selected geometry plates; never use outdated coverage fields from risk examples.
g=rd(p9/'case_inventory.csv')
for r in g.itertuples(index=False):
    p=R.parent/'DriveScene_Phase9_Report_Review/case_plates'/r.file
    if not p.is_file():
        # Find exact named plate in existing review tree, no substitute.
        alt=list((R.parent/'DriveScene_Phase9_Report_Review/case_plates').rglob(r.file))
        assert len(alt)==1,r.file;p=alt[0]
    assert sha(p)==r.sha256,p
    check.append({'kind':'phase9_exact_case_visual','path':str(p),'sha256':r.sha256,'status':'PASS'})
csvout(O/'final_reconciliation_checks.csv',check)
# Compact key positive/negative results and unresolved limits.
logtruth=rd(O/'measurement_truth_leave_one_log_out.csv')
d2=logtruth[logtruth.arm=='D2_age2'];b=rd(O/'measurement_truth_log_bootstrap.csv');b=b[(b.arm=='D2_age2')&(b.metric=='proxy_minus_reference_pp')].iloc[0]
l=rd(O/'metric_forecast_leave_one_log_out.csv');l=l[(l.comparator=='prior_lstm')&(l.metric=='disp_FDE')&(l.excluded_log!='ALL')]
t=rd(O/'tesla_forecast_weight_sensitivity.csv');to=t[t.group.str.startswith('exclude ')]
cad=rd(O/'cadence_quality_weight_sensitivity.csv');cad=cad[(cad.arm=='A4to8')&(cad.group=='ALL')].iloc[0]
new={'D2_proxy_minus_reference_loo_min_pp':float(d2.proxy_minus_reference_pp.min()),'D2_proxy_minus_reference_loo_max_pp':float(d2.proxy_minus_reference_pp.max()),'D2_gap_exploratory_7_log_bootstrap_interval_pp':[float(b.p025),float(b.p975)],'metric_robust_gate_minus_lstm_loo_min_m':float(l.delta.min()),'metric_robust_gate_minus_lstm_loo_max_m':float(l.delta.max()),'Tesla_coordinate_minus_raw_loo_min_px':float(to.pooled_delta_px.min()),'Tesla_coordinate_minus_raw_loo_max_px':float(to.pooled_delta_px.max()),'Tesla_candidate_worse_clip_count':54,'adaptive_pooled_loss_pp':float(cad.pooled_loss_pp),'adaptive_equal_eligible_clip_loss_pp':float(cad.equal_clip_loss_pp),'cadence_zero_reference_clips':int(cad.clips_without_reference),'adaptive_clip_loss_over_2pp':int(cad.clips_loss_over_2pp),'scope':'Retrospective leave-one-log/clip diagnostics, not independent generalization or promotion. One zero-reference clip processed, excluded from equal-clip rates.'}
write(O/'key_synthesis_findings.json',new)
receipt={'status':'ANALYTIC_CHECKPOINT_VERIFIED_OWNER_REVIEW_PENDING','numerical_summary':A,'editorial_summary':E,'cross_phase_failure_register':{'rows':len(records),'records_by_phase':dict(collections.Counter(str(z['phase']) for z in records)),'scope':'Multiple types, cohorts, duplicated reference support and purposes; not a total of distinct failures.'},'additional_reconciliation_checks':len(check),'verified_historical_visual_cases':nvisual,'verified_phase9_case_plates':len(g),'key_synthesis_findings':new,'pdf_generated':False,'new_model_training_or_inference':False,'scientific_disposition':'Retain bounded historical research choices; no new promotion. New data acquisition and exact-media/human review remain explicit gaps.'}
write(O/'phase11_checkpoint_receipt.json',receipt)
# Keep output inventory and generator sources locally, no upload.
for name in ['phase11_final_synthesis_v4.py','phase11_editorial_evidence.py','phase11_finalize_checkpoint.py']:
    shutil.copy2(R/name,O/name)
for name in ['phase11_final_synthesis_run1.log','phase11_final_synthesis_run2.log','phase11_final_synthesis_run3.log','phase11_final_synthesis_run4.log','phase11_editorial_run1.log']:
    shutil.copy2(R/name,O/name)
manifest=[]
for p in sorted(O.rglob('*')):
    if p.is_file() and p.name!='output_manifest.csv':
        manifest.append({'relative_path':str(p.relative_to(O)),'bytes':p.stat().st_size,'sha256':sha(p)})
csvout(O/'output_manifest.csv',manifest)
print(json.dumps({'receipt':str(O/'phase11_checkpoint_receipt.json'),'cross_phase_records':len(records),'by_phase':receipt['cross_phase_failure_register']['records_by_phase'],'verified_checks':len(check),'output_files':len(manifest),'key':new},indent=2),flush=True)
