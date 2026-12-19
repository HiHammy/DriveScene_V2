from pathlib import Path
import csv,json,hashlib,math,shutil
import numpy as np
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2'; S=V/'phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');A=R/'docs/V2/artifacts/phase7';B=R/'docs/V2/artifacts/phase67_scaling'
def read(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
raw=read(S/'plot_sources/paired_trajectory_errors.csv');a=np.array([float(z['cv_hgb_ade_m']) for z in raw]);b=np.array([float(z['lstm_ade_m']) for z in raw]);e=np.array([float(z['anchor_error_m']) for z in raw])
print('paired',len(a),np.mean(a),np.mean(b),'LSTM lower',int((b<a).sum()),'higher',int((b>a).sum()),'equal',int((b==a).sum()),'anchor percentiles',np.quantile(e,[.5,.9,.95,.99]))
rr=read(A/'final_audit_subgroups.csv')
for g in ['history_2','history_3plus','range_0_10','range_10_30','range_30plus','same_prior_reference','other_prior_reference']:
 print(g,[(x['method'],x['n'],round(float(x['displacement_ade_m']),3)) for x in rr if x['group']==g and float(x['horizon_s'])==3 and x['method'] in ['cv_hgb','lstm']])
pts=read(S/'plot_sources/camera_case_trajectory_points.csv');out=[]
for z in pts:
 if z['method']=='Reference':continue
 r=next(x for x in pts if x['case']==z['case'] and x['method']=='Reference' and x['step']==z['step'])
 err=math.hypot(float(z['local_dx_m'])-float(r['local_dx_m']),float(z['local_dy_m'])-float(r['local_dy_m']))
 out.append(dict(case=z['case'],method=z['method'],step=z['step'],elapsed_s=z['elapsed_s'],pred_x_m=z['local_dx_m'],pred_y_m=z['local_dy_m'],ref_x_m=r['local_dx_m'],ref_y_m=r['local_dy_m'],point_error_m=err))
write(S/'plot_sources/camera_case_recomputed_errors.csv',out)
for case in ['Improved','Near parity','Regressed']:
 q=[x for x in out if x['case']==case and x['method']=='LSTM'];print(case,'LSTM errors',[round(x['point_error_m'],4) for x in q],'ADE',sum(x['point_error_m'] for x in q)/6)
assert sha(S/'equations/equations.tex')=='88375c0b2e5dbe193de262dc82ef426ce1c7428a655348dfe6152dc596b1be12'
assert sha(W/'equations/equations.tex')==sha(S/'equations/equations.tex')
q=json.loads((S/'review_status.json').read_text());q.update(latex_qa='Exact source SHA256 88375c0b2e5dbe193de262dc82ef426ce1c7428a655348dfe6152dc596b1be12 compiled successfully with pdfLaTeX in isolated QA environment, 36 tagged formulas; no overfull warnings in compiler output. This is equation-only QA, not a Phase 7 guide PDF.',superseded_asset='F06 sequential sketch is superseded by F26 accurate parallel architecture; retain original for history, exclude F06 from final guide.',photo_preview='Reduced-resolution actual camera contact sheet shown in chat; untouched full-resolution originals and overlays retained locally.',case_selection='Three moving supported windows at 5–50 m: extreme improvement, near parity, extreme regression, distinct scenes. Descriptive post-freeze selection, not representative prevalence.')
(S/'review_status.json').write_text(json.dumps(q,indent=2)+'\n')
note="""# Phase 7 in-chat technical review — draft, awaiting user approval

- Source experiments are frozen; no new training, inference, integration, or Phase 8.
- Original and expanded cohorts kept separate; fresh confirmation comparison pairs old and new models.
- Expanded HGB improves CV forecasts; LSTM misses frozen 5% gates (4.94% ADE, 4.88% FDE); bootstrap intervals include zero.
- 36 numbered AMS LaTeX formulas compiled in isolated QA. Final guide must use true math typesetting, visually inspect all equation pages; no final guide PDF authorized yet.
- Preserve original camera photos, overlays, full precision plot CSVs, static conceptual redraws, source scripts, split and model protocols, raw experimental archives. F06 is an earlier sketch, superseded by F26.
- Full original Phase 7 evidence and joint scaling evidence remain in their separate Windows/WSL archives. No independent off-device backup has been verified.
- User must review narrative and visuals in this chat before authorizing PDF. Video export not completed in this draft; no claim it exists.
"""
(S/'README.md').write_text(note)
for name in ['plot_sources/camera_case_recomputed_errors.csv','review_status.json','README.md']:
 shutil.copy2(S/name,W/name)
inv=[dict(path=str(p.relative_to(S)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(S.rglob('*')) if p.is_file() and p.name!='inventory.csv'];write(S/'inventory.csv',inv);shutil.copy2(S/'inventory.csv',W/'inventory.csv')
for z in inv:assert sha(W/z['path'])==sha(S/z['path'])==z['sha256'],z
assets=read(S/'review_asset_manifest.csv');assert len(assets)==94
for x in assets:assert (S/x['path']).is_file()
p=A/'chat_review_20261216';p.mkdir(exist_ok=True)
for n in ['review_asset_manifest.csv','inventory.csv','review_status.json','README.md','equations/equations.tex','plot_sources/camera_cases.csv','plot_sources/camera_case_trajectory_points.csv','plot_sources/camera_case_recomputed_errors.csv']:
 dst=p/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(S/n,dst)
print('verified draft',len(assets),'asset IDs',len(inv),'files',sum(z['bytes'] for z in inv),'bytes')
with (R/'docs/V2/phase7_project_log.md').open('a') as f:f.write('\n\n2026-12-16 — User greenlit Phase 7 in-chat review, with explicit feedback that PDF formulas must be properly typeset (stacked fractions, matrices, summations, subscripts, numbered display equations). Original and expanded results reviewed together. Draft exported to results/v2/phase7_chat_review_20261216 and Windows Downloads/DriveScene_Phase7_Review_Graphics. '+str(len(assets))+' registered draft assets, '+str(len(inv))+' hash-verified inventory entries; F06 superseded by F26. Exact 36-formula LaTeX source compiled successfully in isolated QA. Actual camera cases and measured trajectory points preserved; no final Phase 7 PDF or new model training/integration. Video export outstanding. User approval gate remains. See docs/V2/artifacts/phase7/chat_review_20261216.\n')
