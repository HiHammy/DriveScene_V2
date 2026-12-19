from pathlib import Path
import json,shutil,hashlib
r=Path(__file__).resolve().parent
repo=Path('/home/michael/DriveScene-phase10')
a=json.loads((r/'build_receipt.json').read_text())
v=json.loads((r/'report_verification_receipt.json').read_text())
assert a['pages']==v['pdf_page_objects'] and a['figures']==v['unique_image_count']==277
assert v['pdf_sha256_verified'] and v['all_image_hashes_verified'] and v['all_figures_mapped_exactly_once']
log=repo/'docs/V2/phase10_project_log.md'
dest=repo/'docs/V2/phase10_final_report_source'
dest.mkdir(exist_ok=True)
for n in ('phase10_report_content.json','build_phase10_report_v2.py','verify_report.py','build_receipt.json','report_verification_receipt.json','pdf_figure_index.csv','page_index.csv'):
    shutil.copy2(r/n,dest/n)
# Preserve text-first source with original sibling PNG links on the local workstation;
# the tracked copy has absolute local links rather than incorrectly resolving into docs/V2.
md=(r/'DriveScene_V2_Phase10_Technical_Report.md').read_text()
md=md.replace('../DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/','/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Final_Figure_Atlas_20261218_v3/')
(dest/'DriveScene_V2_Phase10_Technical_Report.md').write_text(md)
entry=f"""
## 2026-12-18 — Phase 10 standalone technical report generated (owner-authorized)

Michael explicitly authorized the private PDF after the individual figure atlas. The report was assembled from frozen project logs, receipts and the verified 277-PNG atlas; no new model inference or parameter tuning occurred. The revised layout contains {a['pages']} pages ({a['front_pages']} front matter, {a['main_pages']} narrative, {a['appendix_pages']} appendix), {a['narrative_sections']} technical sections, {a['embedded_main_figures']} narrative figures plus {a['figures']-a['embedded_main_figures']} appendix figures; all 277 figure IDs appear exactly once and point to their original PNGs and data sources. The earlier 234-page working layout is retained as internal QA. Standalone introduction, twelve-phase one-sentence roadmap, original 10A–10N, post-pilot expansion, frequency/coordinate research, final workstreams A/B/C, integrity audit and limitations included. Text-first Markdown, figure/page index and generator retained.

PDF: {r/a['pdf']}
SHA-256: {a['pdf_sha256']}; bytes: {a['pdf_bytes']}
Verification: page-object count, EOF/header, PDF hash, all 277 source-image hashes/dimensions, exact figure-page mapping, Markdown hash/links and all layout previews decoded. Independent PDF parser recognized the document; full independent page rasterization was not available on the workstation. Owner visual/editorial review pending. Final receipt: {r/'report_verification_receipt.json'}.
Documentation source copied to docs/V2/phase10_final_report_source. No private footage or figures uploaded or published; no deployment or safety claims. Bounded Phase 10 research remains closed with NO_PROMOTION; independent Tesla reference and sealed holdout remain unsolved. No git commit made.
"""
assert '## 2026-12-18 — Phase 10 standalone technical report generated (owner-authorized)' not in log.read_text()
with log.open('a',encoding='utf-8') as f:f.write(entry)
shutil.copy2(log,r/'phase10_project_log_snapshot.md')
print('LOCAL REPORT LOG UPDATED;',len(list(dest.iterdir())),'source/index/receipt files copied.')
