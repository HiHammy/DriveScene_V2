# Phase 8 technical study guide — approved 2026-12-16

The final 68-page PDF is in the WSL results directory and the Windows evidence folder:
`results/v2/phase8_technical_study_guide/DriveScene_V2_Phase8_Technical_Study_Guide.pdf`
`C:\Users\Michael\Downloads\DriveScene_Phase8_Evidence\09_technical_study_guide\DriveScene_V2_Phase8_Technical_Study_Guide.pdf`

SHA-256: `36a2ba5e950a2cbac26d28d37525adc74ffbb67805fb4c09ffbc20082f0f5dc7`. Bytes: 30,913,125.

64 numbered equations are actual pdfLaTeX vector content, not raster images or slash-style text. The original 64 PNG/SVG formula sets and 12 older equation panels remain in the 8H evidence archive. All 32 figures, eight paired camera stills, 19 table placements, case descriptions and 8A–8H are included. Original and annotated MP4s (four pairs) remain in `results/v2/phase8_H_review/real_scene_videos` and the Windows `8H_review` mirror. The 159 original camera keyframes and metadata remain archived.

The PDF uses US Letter, teal series header, DejaVu Sans, author/GitHub footer and page numbering as in the previous guides; true vector math follows Phase 7. The report and sources are kept locally rather than adding a 30 MB PDF to Git. Independent off-device backup is not established by this closeout.

## Rebuild
Original source archive and Windows mirror must be present. In Windows `pdf_qa` the compiled vector math PDF, page JSON, prior guide manifest, visual QA renders and build script are retained. The standalone LaTeX source and compiled math PDF are also copied with the final guide. For the existing WSL environment:
```sh
PYTHONPATH=/tmp/drivescene_pdf_qa ~/DriveScene/.venv-clrernet/bin/python -u /mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/pdf_qa/export_phase8_study_guide.py
```
The renderer requires PyMuPDF, numpy, pandas, Pillow and DejaVu fonts. The QA files and source are reproducible local artifacts; large evidence and PDF files are not tracked in Git. The study guide's scientific scope remains descriptive transfer, not independent validation or a physical collision detector. No Phase 9 run started.
