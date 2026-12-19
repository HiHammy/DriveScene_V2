DRIVESCENE V2 PHASE 11 — FINAL LOCAL REPORT

Open DriveScene_V2_Phase11_Technical_Report.pdf (142 pages). The neighboring folder DriveScene_Phase11_Final_Atlas_20261218 contains OPEN_FIGURE_ATLAS.html for individual figure navigation; the report has all 127 figures. The exact physical page mapping is pdf_figure_page_index.csv.

Editable source: main.tex, preamble.tex, sections/*.tex. Edit only the relevant section and run bash compile_report.sh in WSL from this folder. Requires Tectonic and the neighboring figure atlas. Do not rerun build_phase11_report.py over manually edited .tex files; it regenerates the initial source. The initial Markdown companion is not automatically synchronized after LaTeX edits. For a clean regeneration, run the build script, then reflow_tex.py and fix_page_number.py, then compile_report.sh.

Scientific evidence: DriveScene_Phase11_Audit/Final_Synthesis_20261218_v4; original experimental logs and raw/derived inputs remain in their archived locations. No public upload, model training, inference or changes to original results. Use pdf_verification_receipt.json, phase11_final_delivery_receipt.json and atlas_verification.json to verify outputs.
