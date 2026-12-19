from pathlib import Path
import json,csv,hashlib,shutil
R=Path('/home/michael/DriveScene-phase7');Q=R/'results/v2/phase7_pdf_qa';S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics');D=R/'docs/V2/artifacts/phase7/chat_review_20261216'
name='DriveScene_V2_Phase7_Technical_Study_Guide.pdf'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
summary=json.loads((Q/'guide_summary.json').read_text());assert summary['pages']==81 and summary['verified_items']==111 and summary['vector_latex_equations']==36
assert sha(Q/name)==summary['sha256']
summary.update(visual_qa='All 81 pages rendered; all-page contact sheets inspected; full-size sample pages reviewed for mathematical layouts and camera panels. Automated page-level asset and caption check passed.',math_rendering='All 36 equations compiled in isolated pdfLaTeX environment; vector outlines transferred via SHA-verified compressed data with 1/256-em glyph and 0.02-pt position quantization. No raster equation substitutes. Exact LaTeX source preserved.',video_renderings=17,unique_source_scenes=4,scope='Approved guide complete; no new inference, training, integration or Phase 8. All original and scaling results preserved.')
(Q/'guide_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
for root in [S,W]:
 dst=root/'09_technical_study_guide';dst.mkdir(exist_ok=True)
 for n in [name,'guide_summary.json','pdf_inclusion_checklist.csv','phase7_equations_vector.tex','phase7_equations_vector.pdf','phase7_equations_vector.clips.json']:
  shutil.copy2(Q/n,dst/n);assert sha(Q/n)==sha(dst/n)
 shutil.copy2(R/'docs/V2/phase7_study_guide_pages.txt',dst/'phase7_study_guide_pages.txt')
 shutil.copy2(R/'src/v2/export_phase7_approved_study_guide.py',dst/'export_phase7_approved_study_guide.py')
 shutil.copy2(R/'src/v2/reconstruct_phase7_latex_vectors.py',dst/'reconstruct_phase7_latex_vectors.py')
 shutil.copy2('/mnt/c/Users/Michael/Downloads/drivescene_p7_equation_vectors.b64',dst/'equation_outline_payload.b64')
 (dst/'README.md').write_text('Phase 7 approved 81-page guide. Main PDF includes 111 visual items: 36 LaTeX vector equations and 75 source graphics. F06 is archived but superseded by F26. All 17 videos remain separate in the review folders. Reproduction: use exact LaTeX source or reconstruct the verified vector outline payload; the page specification and generation script are retained. QA renders are in results/v2/phase7_pdf_qa. No off-device full raw-data backup verified.\n')
assert sha(W/'09_technical_study_guide'/name)==sha(S/'09_technical_study_guide'/name)
P=D/'approved_guide';P.mkdir(exist_ok=True)
for n in ['guide_summary.json','pdf_inclusion_checklist.csv','phase7_equations_vector.tex','phase7_equations_vector.clips.json']:
 shutil.copy2(Q/n,P/n)
shutil.copy2('/mnt/c/Users/Michael/Downloads/drivescene_p7_equation_vectors.b64',P/'equation_outline_payload.b64')
status={'status':'APPROVED_GUIDE_COMPLETE','pages':81,'visuals':111,'equations':36,'videos':17,'pdf_sha256':summary['sha256'],'windows_path':str(W/'09_technical_study_guide'/name),'wsl_path':str(S/'09_technical_study_guide'/name),'phase8_started':False,'scope':'Phase 7 research and documentation complete; retrospective media audit remains next before Phase 8.'}
(P/'closeout.json').write_text(json.dumps(status,indent=2)+'\n')
note='\n2026-12-16: User authorized final Phase 7 PDF. Completed 81-page standalone technical study guide with 111 current visual assets (36 properly typeset LaTeX vector equations, 75 source images/tables/plots, F06 archived as superseded by F26). All 658 pre-guide inventory entries verified across Windows/WSL; all 81 pages rendered and visually sampled. All 17 separate videos and raw evidence retained. Final PDF SHA256 '+summary['sha256']+'. Windows Downloads/DriveScene_Phase7_Review_Graphics/09_technical_study_guide/'+name+'. Source/page specification, exact LaTeX, outline reconstruction payload, inclusion checklist and QA summary saved. Original and expanded frozen experimental results unchanged; expanded CV-HGB preferred research candidate, LSTM not promoted. No new training or integration. Phase 7 complete, Phase 8 not started. Retrospective media audit (Phase1 trained segmentation, Phase2 geometry, A6 expanded velocity) deferred until next user-authorized review. No independent full off-device backup verified.\n'
for f in ['phase7_project_log.md','user_requirements_and_continuity.md','final_report_context_notes.md']:
 with (R/'docs/V2'/f).open('a') as o:o.write(note)
print(json.dumps(status,indent=2),flush=True)
print('PDF bytes',summary['bytes'],'total guide pages',404+81,flush=True)
