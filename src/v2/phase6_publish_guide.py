from pathlib import Path
import csv,json,hashlib,shutil,subprocess
R=Path('/home/michael/DriveScene-phase6');V=R/'results/v2';G=V/'phase6_review_graphics';Q=V/'phase6_pdf_qa';D=R/'docs/V2';A=D/'artifacts/phase6';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Graphics');E=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Evidence')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def dump(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
q=json.loads((Q/'guide_summary.json').read_text());candidate=Q/'candidate.pdf';assert q['pages']==89 and q['verified_items']==130 and sha(candidate)==q['sha256']
before=read(G/'pdf_inclusion_checklist.csv');after=read(Q/'pdf_inclusion_checklist.csv');assert len(before)==len(after)==130
assert {r['id']:r['image_sha256'] for r in before}=={r['id']:r['image_sha256'] for r in after}
assert all(r['pdf_status']=='verified_rendered' and 1<=int(r['pdf_page'])<=89 for r in after)
for r in read(G/'inventory.csv'):assert sha(G/r['path'])==r['sha256']==sha(W/r['path']),r['path']
for r in read(E/'inventory.csv'):assert sha(E/r['path'])==r['sha256'],r['path']
P=G/'09_technical_study_guide';WP=W/P.name
assert not P.exists() and not WP.exists();P.mkdir()
name='DriveScene_V2_Phase6_Technical_Study_Guide.pdf'
shutil.copy2(candidate,P/name);shutil.copy2(Q/'pdf_inclusion_checklist.csv',P/'pdf_inclusion_checklist.csv');shutil.copy2(Q/'prior_guides.json',P/'prior_guides_manifest.json')
q.update(qa='All 89 actual PDF pages rasterized; eight contact sheets and enlarged samples of equation, feature table and real camera pages inspected; 130 caption/image-presence checks passed; all original 335 review files and 614 experimental files reverified. Not a new independent experimental or exhaustive human factual audit.',windows_pdf=str(WP/name),camera_pages=[62,63,64,66,67,68,70,71,72],index_pages=[82,89])
dump(P/'guide_summary.json',q);shutil.copytree(P,WP)
inv=[]
for p in sorted(P.iterdir()):
 assert sha(p)==sha(WP/p.name);inv.append(dict(path=str(p.relative_to(G)),bytes=p.stat().st_size,sha256=sha(p)))
dump(G/'approved_guide_addendum_inventory.json',inv);shutil.copy2(G/'approved_guide_addendum_inventory.json',W/'approved_guide_addendum_inventory.json')
for n in ['guide_summary.json','pdf_inclusion_checklist.csv','prior_guides_manifest.json']:shutil.copy2(P/n,A/('approved_guide_'+n))
note=f'\n\n2026-12-16: User greenlit Phase6 PDF. Reopened prior Phase1–5 PDFs (31,45,29,96,87 pages); text extracted and first-page layout inspected. Final Phase6 study guide {q["pages"]} pages, {q["verified_items"]}/130 verified visual assets (43 equations,13 tables,9 raw photographs,9 overlays), {q["bytes"]} bytes, SHA256 {q["sha256"]}. Same earlier renderer and layout, standalone technical narrative, all actual pages rasterized; eight contact sheets and enlarged representative pages inspected. Final checklist and page index saved. Original evidence and review assets hash-reverified unchanged. Windows: {q["windows_pdf"]}. No new experiments, no Phase7, no push, external SSD backup pending. No exhaustive new independent factual audit.\n'
for n in ['phase6_project_log.md','final_report_context_notes.md','user_requirements_and_continuity.md']:
 p=D/n;p.write_text(p.read_text().rstrip()+note)
out=E/'approved_guide_addendum';assert not out.exists();out.mkdir()
files=[R/'src/v2/export_phase6_approved_study_guide.py',R/'src/v2/phase6_review_prior_guides.py',R/'src/v2/phase6_publish_guide.py',D/'phase6_project_log.md',D/'final_report_context_notes.md',D/'user_requirements_and_continuity.md']+list(A.glob('approved_guide_*'))
ei=[]
for p in files:
 t=out/p.relative_to(R);t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,t);assert sha(p)==sha(t);ei.append(dict(path=str(t.relative_to(out)),bytes=p.stat().st_size,sha256=sha(p)))
dump(out/'inventory.json',ei)
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add']+[str(p.relative_to(R)) for p in files],check=True)
subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Complete-approved-Phase-6-technical-study-guide'],check=True)
print('FINAL',json.dumps(q),flush=True)
print('GIT',subprocess.check_output(cmd+['status','--short','--branch'],text=True),subprocess.check_output(cmd+['rev-parse','--short','HEAD'],text=True),flush=True)
print('TOTAL ARCHIVED BYTES',91557275+24012221+sum(r['bytes'] for r in inv)+sum(r['bytes'] for r in ei),flush=True)
