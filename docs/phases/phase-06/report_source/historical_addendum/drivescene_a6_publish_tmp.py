from pathlib import Path
import csv,json,hashlib,shutil,os
R=Path('/home/michael/DriveScene-phase7')
Q=R/'results/v2/phase6_scaling_pdf_qa'
W=Path('/mnt/c/Users/Michael/Downloads')
G=R/'results/v2/phase6_scaling_review_graphics'
WG=W/'DriveScene_Phase6_Scaling_Review'
D=R/'docs/V2'; A=D/'artifacts/phase67_scaling'
P=W/'DriveScene_Phase6_Review_Graphics/09_technical_study_guide'
L=Path('/home/michael/DriveScene-phase6/results/v2/phase6_review_graphics/09_technical_study_guide')
name='DriveScene_V2_Phase6_Technical_Study_Guide.pdf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
q=json.loads((Q/'A6_pdf_verification.json').read_text())
assert q['total_pages']==116 and q['visuals_verified']==46 and q['original_pages_pixel_identical_at_72dpi']==89
assert sha(Q/name)==q['updated_sha256'] and sha(Q/'A6_appendix.pdf')==q['appendix_sha256']
assert sha(P/name)==sha(L/name)==q['original_sha256']
assert not (WG/'A6_preappend_original').exists() and not (Q/'preappend_original').exists()
shutil.copytree(P,WG/'A6_preappend_original')
shutil.copytree(L,Q/'preappend_original')
assert sha(WG/'A6_preappend_original'/name)==sha(Q/'preappend_original'/name)==q['original_sha256']
# Retain old 130-item inclusion checklist and prior guide summary as historical records.
for dst in [P,L]:
    tmp=dst/(name+'.tmp')
    shutil.copy2(Q/name,tmp)
    assert sha(tmp)==q['updated_sha256']
    os.replace(tmp,dst/name)
    for f in ['A6_pdf_inclusion_checklist.csv','A6_pdf_verification.json']:
        shutil.copy2(Q/f,dst/f)
    orig=json.loads((dst/'guide_summary.json').read_text())
    assert orig['pages']==89 and orig['verified_items']==130
    orig.update(pages=116,verified_items=176,distinct_visuals=176,bytes=(dst/name).stat().st_size,sha256=q['updated_sha256'],original_guide_summary='A6_preappend_original/guide_summary.json in scaling review archive',a6_appendix_pages=27,a6_verified_items=46,a6_verification='A6_pdf_verification.json',scope='Original 89 pages raster/text identical; 27 A6 pages appended, 46 registered A6 visual assets included; original checklist remains historical and A6 checklist is separate.')
    dump(dst/'guide_summary.json',orig)
    (dst/'A6_README.md').write_text('Current PDF: 116 pages. Original 89 pages are unchanged; A6 pages 90-116. Original 130-item checklist remains valid for pages 1-89. A6 checklist covers 46 additional assets. Original complete guide bundle preserved in scaling archive. No Phase 7 PDF or integration change.\n')
assert sha(P/name)==sha(L/name)==q['updated_sha256']
for f in ['A6_appendix.pdf','A6_pdf_inclusion_checklist.csv','A6_pdf_verification.json']:
    shutil.copy2(Q/f,WG/f)
for f in ['A6_pdf_inclusion_checklist.csv','A6_pdf_verification.json']:
    shutil.copy2(Q/f,A/f)
for f in ['A6_appendix.pdf','A6_pdf_inclusion_checklist.csv','A6_pdf_verification.json']:
    assert sha(Q/f)==sha(WG/f)
note='\n\n2026-12-16: User explicitly authorized finishing append-only A6 after previous chat timed out. Existing Phase6 89-page guide preserved byte-for-byte in the preappend backup; updated canonical guide is 116 pages (27 appended), with all 89 original pages text-identical and raster-identical at 72 dpi. All 46 registered A6 visual assets and 78 original review inventory hashes verified. 176 total visual items across original and A6 checklists; new pages rendered, representative plots/tables/camera pages inspected. Original Phase6 and Phase7 experiments unchanged; no model promotion/integration, new training, or Phase7 PDF. A6 PDF, standalone appendix, QA checklist, original backup, and plot sources locally retained. Current PDF SHA256 '+q['updated_sha256']+'. Original PDF SHA256 '+q['original_sha256']+'. Phase7 must be presented in THIS chat as a complete standalone technical review with figures, equations, measured examples, original and expanded results, saved locally with exact inputs before separate explicit PDF approval. User will greenlight the Phase7 chat review; do not start it prematurely. External independent backup remains outstanding.\n'
for f in ['phase6_project_log.md','phase7_project_log.md','user_requirements_and_continuity.md','final_report_context_notes.md','phase6_scaling_addendum.md']:
    p=D/f
    with p.open('a') as out:out.write(note)
# Keep reproduction script usable after canonical PDF publication.
script=R/'src/v2/append_phase6_scaling_guide.py'
s=script.read_text()
s=s.replace("assert sha(P)==sha(LP)==original_sha","if sha(P)!=original_sha:\n    P=WG/'A6_preappend_original'/P.name\n    LP=Q/'preappend_original'/LP.name\nassert sha(P)==sha(LP)==original_sha")
script.write_text(s)
print(json.dumps(dict(published=str(P/name),wsl=str(L/name),bytes=(P/name).stat().st_size,**q),indent=2))
