from pathlib import Path
import hashlib,json,shutil,subprocess,sys
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
R=Path.home()/'DriveScene-phase8'; O=R/'results/v2/phase8_AE'
p=O/'8E_development_empirical_circle_rows.csv'
d=pd.read_csv(p); a=dict(np.load(O/'8CDE_development_arrays.npz'))
known=d.reference_time_matched.notna()
selectors=[('Reference proxy conflict',known & (d.reference_time_matched==1)),('Potential-only false alert',known&(d.reference_time_matched==0)&d.potential_conflict&~d.nominal_conflict),('Clear within envelope',known & ~d.potential_conflict)]
examples=[]
fig,axes=plt.subplots(1,3,figsize=(16,5))
for ax,(title,mask) in zip(axes,selectors):
 ids=np.flatnonzero(mask); assert len(ids)
 idx=ids[np.argsort(d.min_nominal_distance_m.iloc[ids].values)[len(ids)//2]]
 row=d.iloc[idx]; origin=a['ego_projection'][idx,0]; ego=a['ego_projection'][idx]-origin; pred=a['prediction'][idx]-origin; ref=a['reference'][idx]-origin
 ax.plot(ego[:,0],ego[:,1],'-o',color='#333333',label='Projected ego')
 ax.plot(pred[:,0],pred[:,1],'-o',color='#2277aa',label='CV-HGB')
 ax.plot(ref[:,0],ref[:,1],'-x',color='#e77d22',label='Reference actor')
 for j in [1,3,5]:
  ax.add_patch(Circle(pred[j],a['simultaneous_circle90'][idx,j],fill=False,alpha=.45,color='#2277aa',ls='--'))
  ax.add_patch(Circle(ego[j],2,fill=False,color='#333333',alpha=.55))
 ax.autoscale();ax.set_aspect('equal');ax.grid(alpha=.2);ax.set(xlabel='World x relative to origin (m)',ylabel='World y relative to origin (m)',title=title+'\n'+str(row.scene)+' frame '+str(row.frame)+' actor '+str(row.id))
 examples.append(dict(example=title,scene=str(row.scene),frame=int(row.frame),id=int(row.id),row_index=int(idx)))
axes[0].legend(fontsize=8,loc='best');fig.suptitle('Measured nuScenes windows — projected ego, prediction and matched annotation; assumed disks and empirical envelopes',fontsize=12);fig.tight_layout();fig.savefig(O/'8E_real_data_BEV_examples.png',dpi=180,bbox_inches='tight');plt.close(fig)
pd.DataFrame(examples).to_csv(O/'8E_real_data_BEV_examples.csv',index=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sources=json.loads((O/'input_hashes.json').read_text())
for name,h in sources.items(): assert sha(Path(name))==h,name
assert len(pd.read_csv(O/'8BD_development_rows.csv'))==3073
assert len(pd.read_csv(O/'8BD_train_rows.csv'))==29764
assert len(d)==2568
assert all((t['tp']+t['fp']+t['fn']+t['tn'])==t['n'] for t in pd.read_csv(O/'8E_proxy_metrics.csv').to_dict('records'))
assert all((t['tp']+t['fp']+t['fn']+t['tn'])==t['n'] for t in pd.read_csv(O/'8D_proxy_metrics.csv').to_dict('records'))
assert np.all(np.isfinite(a['prediction']))
log="""# Phase 8A–8E execution checkpoint (2026-12-16)

Completed exploratory A–E on the frozen Phase 6/7 training OOF and reused development data. The Phase 7 confirmation/test archives were not read for numerical evaluation. No 8F acceptance selection or 8G confirmation, no PDF or phase 9. Reproduction: ~/DriveScene/.venv-clrernet/bin/python -u src/v2/phase8_AE_run.py followed by src/v2/phase8_AE_finalize.py. Both run within the separate phase8-work worktree. Existing datasets, archives and models remain unchanged. Input hash list in results/v2/phase8_AE/input_hashes.json.

- 8A: verified all 19 frozen inputs; row-key joins, rotations, timestamp and feature-history checks, CV propagation reconstruction; train 29,764 velocity histories, 24,812 complete query windows, 15,238 complete label chains; dev 3,073 velocity histories, 2,568 complete query windows, 1,398 complete label chains. 8 fit logs, 4 calibration logs, 4 previously used development logs. OOF dependencies and repeated track windows preclude independent conformal or independent sample claims. Archived offsets are measured future evaluation timestamps, not inference features; max timing jitter ~0.216 s. Metadata all-mention conservative exclusion leaves 0 certified fresh logs. Allocation-only filter leaves 14 logs/113 scenes for further audit, not selected or certified; excluded inventories may contain protected prior validation or historical exposure.
- 8B: fixed position 90% radius 15.219 m, dev coverage 94.17%; range/history conditioned mean radius 12.501 m, coverage 93.48%. Fixed velocity 90% radius 4.635 m/s, dev coverage 89.92%; conditioned mean radius 4.377 m/s, 88.42%. Raw proxy 67.84% within radius on labeled dev, not a calibrated 90% interval. Surface-to-center bias fit local [-0.746,0.118] m; no bias correction. TTL20 exclusively; dev 1,327 emitted hypothesis rows excluded from fresh observed-metric inference. Same-track paired covariance trace median increase 4,8,12,16 m² across half-second age bins. This audits emitted proxy covariance, not true occluded state error or a calibrated age law. Synthetic age-growth plot explicitly illustrative.
- 8C: 90% simultaneous six-step coverage 93.56% empirical circle, 94.21% propagated ellipse (uncentered state second moment includes bias and position-velocity cross terms; no independent process-noise model). At nominal 3 s pointwise coverage 91.20% circle, 90.99% ellipse; pointwise fitting alone gives all-six coverage 88.91%/89.34%. Simultaneous circle radius at 3 s 25.77 m and mean ellipse area 1057.52 m², outer radius 34.08 m. Broad intervals are a negative engineering result. Quantiles, fit/calb counts, support and coverage CSV preserved; no method promoted.
- 8D: circle disk analytic tests passed; radius 2 m combined assumed geometry, 3 s horizon, constant relative motion, unknown distinct from non-entry. 1,727 dev reference-supported rows, 3 reference disk-entry proxy positives, 7 predictions: TP3 FP4 FN0. Both-positive near-term MAE 0.375 s over only 3 rows. Radial-vs-disk TP3 FP418 FN0; near-zero closing makes unrestricted radial MAE unstable; robust median and capped horizon error saved, not silently truncating raw TTC. Not actual collision TTC.
- 8E: causal constant-velocity ego; spatial swept path overlaps distinct from six time-matched disk proximity. Dev 1/1,398 proxy positives, nominal 3 predictions TP1 FP2; potential uncertainty circle 917 predictions TP1 FP916, ellipse outer-circle 1,057 predictions TP1 FP1056. No contained conflicts. Calibration circle potential TP14 FP5159 vs nominal TP11 FP25 FN3. Sparse and repeated proxy events mean no reliable sensitivity or precision generalization; no collision probability or safety assertion. Reference future only scores predictions, not actual future ego trajectory. 1,170 complete dev windows lack reference, plus 505 no-complete-query histories and 383 without velocity history. No missing truth is treated as negative. No new metric state made for stale/hypothesis rows.
- Seven PNGs including real-data BEV examples (not camera videos), CSV/NPZ, parameters, hashes, and per-row evidence retained. Camera overlays and clips are planned for 8H. No report PDF until explicit approval. 8F should stress test geometry, range-conditioned forecast error, width/coverage, event support and grouped diagnostics, and address metadata reservation before confirmation.

"""
(R/'docs/V2/phase8_AE_checkpoint.md').write_text(log)
with (R/'docs/V2/phase8_project_log.md').open('a') as out:out.write('\n2026-12-16: 8A–8E exploratory experiments executed and verified; see phase8_AE_checkpoint.md. Negative result: broad envelopes generate excessive potential conflicts; no fresh confirmation cohort certified. Raw CSV/NPZ, seven figures, parameters and exact source hashes saved. 8F–8H not executed. No PDF.\n')
with (R/'docs/V2/phase8_architecture_plan.md').open('a') as out:out.write('\n2026-12-16 A–E execution checkpoint complete; evidence and limitations in phase8_AE_checkpoint.md. No final acceptance or confirmation. Metadata-only candidate inventory needs further exposure audit.\n')
# Compact git evidence; raw remains untracked, mirrored on Windows.
compact=R/'docs/V2/phase8_AE_evidence';compact.mkdir(exist_ok=True)
for name in ['8A_contract.json','8B_parameters.json','8B_coverage.csv','8B_actor_status_summary.csv','8B_paired_age_growth.csv','8B_proxy_scale.csv','8C_coverage.csv','8C_parameters.json','8D_analytic_tests.csv','8D_proxy_metrics.csv','8E_proxy_metrics.csv','8DE_geometry_contract.json','8E_real_data_BEV_examples.csv','summary.json','input_hashes.json']:
 shutil.copy2(O/name,compact/name)
outputs={q.name:sha(q) for q in O.iterdir() if q.is_file() and q.name!='output_hashes.json'}
(O/'output_hashes.json').write_text(json.dumps(outputs,indent=2)+'\n');shutil.copy2(O/'output_hashes.json',compact/'output_hashes.json')
dst=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8A-8E')
dst.mkdir(parents=True,exist_ok=True)
for q in O.iterdir():
 if q.is_file():shutil.copy2(q,dst/q.name)
for q in [R/'src/v2/phase8_AE_run.py',R/'src/v2/phase8_AE_finalize.py',R/'docs/V2/phase8_AE_checkpoint.md']:
 shutil.copy2(q,dst/q.name)
for name,h in outputs.items():assert sha(dst/name)==h,name
print('VERIFIED',len(sources),'source hashes',len(outputs),'output hashes, Windows mirror:',dst,flush=True)
print('Bytes',sum(q.stat().st_size for q in O.iterdir() if q.is_file()),flush=True)
