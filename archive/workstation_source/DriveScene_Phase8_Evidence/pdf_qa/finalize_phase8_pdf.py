from pathlib import Path
import json,hashlib,shutil,subprocess
R=Path.home()/'DriveScene-phase8'
D=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence')
O=R/'results/v2/phase8_technical_study_guide'
T=D/'09_technical_study_guide'
A=R/'docs/V2/phase8_H_evidence/approved_guide'
T.mkdir(exist_ok=True);A.mkdir(exist_ok=True)
p=O/'DriveScene_V2_Phase8_Technical_Study_Guide.pdf'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
s=json.loads((O/'guide_summary.json').read_text())
assert s['pages']==68 and s['equations_vector']==64 and sha(p)==s['sha256']
assert len(list((D/'pdf_qa/render').glob('page_*.png')))==68
s['qa']='All 68 pages rendered and inspected in six contact sheets after correcting asset placement. Full-page samples 12, 21 and 57 visually checked. Automated asset inclusion, page boundaries, footer/link, vector math and image count checks passed. All 557 pre-existing 8H evidence files hash verified in WSL and Windows mirror.'
(O/'guide_summary.json').write_text(json.dumps(s,indent=2)+'\n')
readme=f"""# Phase 8 technical study guide — approved 2026-12-16

The final 68-page PDF is in the WSL results directory and the Windows evidence folder:
`results/v2/phase8_technical_study_guide/DriveScene_V2_Phase8_Technical_Study_Guide.pdf`
`C:\\Users\\Michael\\Downloads\\DriveScene_Phase8_Evidence\\09_technical_study_guide\\DriveScene_V2_Phase8_Technical_Study_Guide.pdf`

SHA-256: `{s['sha256']}`. Bytes: {s['bytes']:,}.

64 numbered equations are actual pdfLaTeX vector content, not raster images or slash-style text. The original 64 PNG/SVG formula sets and 12 older equation panels remain in the 8H evidence archive. All 32 figures, eight paired camera stills, 19 table placements, case descriptions and 8A–8H are included. Original and annotated MP4s (four pairs) remain in `results/v2/phase8_H_review/real_scene_videos` and the Windows `8H_review` mirror. The 159 original camera keyframes and metadata remain archived.

The PDF uses US Letter, teal series header, DejaVu Sans, author/GitHub footer and page numbering as in the previous guides; true vector math follows Phase 7. The report and sources are kept locally rather than adding a 30 MB PDF to Git. Independent off-device backup is not established by this closeout.

## Rebuild
Original source archive and Windows mirror must be present. In Windows `pdf_qa` the compiled vector math PDF, page JSON, prior guide manifest, visual QA renders and build script are retained. The standalone LaTeX source and compiled math PDF are also copied with the final guide. For the existing WSL environment:
```sh
PYTHONPATH=/tmp/drivescene_pdf_qa ~/DriveScene/.venv-clrernet/bin/python -u /mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/pdf_qa/export_phase8_study_guide.py
```
The renderer requires PyMuPDF, numpy, pandas, Pillow and DejaVu fonts. The QA files and source are reproducible local artifacts; large evidence and PDF files are not tracked in Git. The study guide's scientific scope remains descriptive transfer, not independent validation or a physical collision detector. No Phase 9 run started.
"""
(O/'README.md').write_text(readme)
for f in O.iterdir():
 if f.is_file():
  shutil.copy2(f,T/f.name)
  assert sha(f)==sha(T/f.name),f.name
for n in ['README.md','guide_summary.json','guide_tables.json','pdf_inclusion_checklist.csv','phase8_equations_vector.tex','phase8_study_guide_pages.json','prior_guides_manifest.json']:
 shutil.copy2(O/n,A/n)
shutil.copy2(O/'export_phase8_study_guide.py',R/'src/v2/export_phase8_study_guide.py')
def append(n,t):
 p=R/'docs/V2'/n
 if t.strip() not in p.read_text(): 
  with p.open('a') as f:f.write('\n'+t+'\n')
append('phase8_project_log.md',f'2026-12-16: User approved final Phase 8 technical study guide. 8H reporting closeout complete: 68 pages, 64 actual vector LaTeX equations, all 32 figures, eight real camera stills (four original/overlay pairs), 19 native table placements. All 557 existing evidence files hash-verified on WSL and Windows. Eight original/annotated videos and 159 original keyframes retained. PDF verified visually and programmatically, Windows mirror SHA-256 {s["sha256"]}. See phase8_H_evidence/approved_guide. Strict fresh-log independence and collision proxy promotion remain blocked; research milestone closed, not a safety validation. No Phase 9 run.')
append('phase8_architecture_plan.md','2026-12-16: 8H final study guide approved and archived; Phase 8 research milestone/documentation closed. Scientific restrictions from 8G remain unchanged; strict independent validation and affirmative physical-conflict use are not approved. Phase 9 not started.')
append('user_requirements_and_continuity.md','2026-12-16: Phase 8 approved PDF completed. Continue using proper vector LaTeX notation (stacked fractions, matrices, Greek symbols, numbered equations) and established guide style. Preserve original camera footage and phase-specific overlays, exact source/metadata and regeneration scripts. Deferred future media-review task: curate approximately 10 actual annotated clips per phase as useful for study/YouTube; do not confuse recovered-media replay with original evaluation or schematic BEV figures. Existing Phase 8 four raw/annotated pairs retained; Phase 9 not started.')
print('Verified Windows PDF:',T/p.name,'SHA-256:',sha(T/p.name),flush=True)
print('Saved compact source and manifest:',A,flush=True)
