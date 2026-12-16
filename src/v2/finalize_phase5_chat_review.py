from pathlib import Path
import csv,json,hashlib,shutil,subprocess
from PIL import Image
R=Path('/home/michael/DriveScene-phase5');O=R/'results/v2/phase5_review_graphics/chat_review_collection';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase5_Review_Graphics/chat_review_collection');D=R/'docs/V2';A=D/'artifacts/phase5'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
m=json.loads((O/'review_asset_manifest.json').read_text());assert len(m)==len({r['id'] for r in m})==105
check=[]
for r in m:
 for k in ['png','svg','plot_csv','table_csv']:
  if r.get(k):assert sha(O/r[k])==sha(W/r[k]),(r['id'],k)
 with Image.open(O/r['png']) as im:im.verify()
 check.append(dict(id=r['id'],title=r['title'],kind=r['kind'],saved='yes',image_sha256=sha(O/r['png']),required_in_pdf='yes',pdf_page='',pdf_status='pending_not_generated'))
write(O/'pdf_inclusion_checklist.csv',check);shutil.copy2(O/'pdf_inclusion_checklist.csv',W/'pdf_inclusion_checklist.csv')
for name in ['export_phase5_chat_review.py','qa_phase5_chat_review.py']:
 for root in [O,W]:
  p=root/'source_scripts'/name;p.parent.mkdir(exist_ok=True);shutil.copy2(R/'src/v2'/name,p)
q=json.loads((O/'summary.json').read_text());q['qa']='105 unique IDs; source paths checked on both WSL and Windows; all images opened; corrected visual QA issues; PDF page checklist pending.';(O/'summary.json').write_text(json.dumps(q,indent=2)+'\n');shutil.copy2(O/'summary.json',W/'summary.json')
rows=[]
for p in sorted(O.rglob('*')):
 if p.is_file() and p.name!='inventory.csv':
  rel=p.relative_to(O);h=sha(p);assert h==sha(W/rel);rows.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
write(O/'inventory.csv',rows);shutil.copy2(O/'inventory.csv',W/'inventory.csv')
for name in ['review_asset_manifest.csv','pdf_inclusion_checklist.csv','summary.json','qa_corrections.md']:
 shutil.copy2(O/name,A/('chat_review_'+name))
shutil.copy2(O/'prior_guide_reference/prior_guides_manifest.json',A/'chat_review_prior_guides_manifest.json')
shutil.copy2(O/'prior_guide_reference/format_requirements.md',A/'chat_review_format_requirements.md')
note=f'\n\n2026-12-15: Chat review preservation complete; PDF NOT authorized. 105 required IDs: 29 numbered figures, 16 extra visuals including seven TTL settings, 13 tables, 26 equations, 10 actual camera assets, 11 original supplemental plots. Static content-matched redraws, not original chat pixels. Original 2399 evidence and 91 review files reverified; new collection {len(rows)} files, {sum(x["bytes"] for x in rows)} bytes, SHA verified on both WSL and Windows. Prior PDFs reopened (31,45,29,96 pages), full text extracted, sample pages inspected, format reference saved. PDF inclusion checklist must record every required ID and page before release. No Phase5 PDF or Phase6. Windows: {W}.\n'
for name in ['phase5_project_log.md','final_report_context_notes.md','user_requirements_and_continuity.md']:
 p=D/name;p.write_text(p.read_text().rstrip()+note)
assert not list(O.rglob('*.pdf')) and not list(W.rglob('*.pdf'))
print('FINAL CHECKLIST',len(check),'FILES',len(rows),'BYTES',sum(x['bytes'] for x in rows),'NO PDF',flush=True)
