from pathlib import Path
import sys,hashlib,json,shutil,os,subprocess
sys.path.insert(0,'/tmp/drivescene_pdf_qa')
import pymupdf as fitz
import numpy as np
R=Path('/home/michael/DriveScene-phase3')
W=Path('/mnt/c/Users/Michael/Downloads')
D=R/'docs/V2';A=D/'artifacts/raw_evidence_20261215'
AUTHOR='Michael Arrant'
URL='https://github.com/MichaelArrant/DriveScene_V2'
DISPLAY='github.com/MichaelArrant/DriveScene_V2'
assert subprocess.check_output(['git','-C',str(R),'remote','get-url','origin'],text=True).strip()=='git@github.com:HiHammy/DriveScene_V2.git'
B=R/'results/v2/study_guide_attribution_originals';B.mkdir(exist_ok=True)
QA=R/'results/v2/study_guide_attribution_qa';QA.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
records={}
for n,sub,cnt in [(1,'05',31),(2,'06',45),(3,'09',29)]:
 p=R/f'results/v2/phase{n}_review_graphics/{sub}_technical_study_guide/DriveScene_V2_Phase{n}_Technical_Study_Guide.pdf'
 w=W/f'DriveScene_Phase{n}_Review_Graphics/{sub}_technical_study_guide'/p.name
 orig=B/p.name
 assert sha(p)==sha(w)
 if not orig.exists():shutil.copy2(p,orig)
 assert sha(orig)==sha(p)
 tmp=QA/p.name
 doc=fitz.open(orig);assert len(doc)==cnt
 for page in doc:
  # Use existing blank area between left footer and page number.
  assert not page.get_textbox(fitz.Rect(294,754,530,774)).strip()
  page.insert_text((298.8,768),AUTHOR+'  |',fontsize=8.3,fontname='helv',color=(.314,.373,.455))
  page.insert_text((370.8,768),DISPLAY,fontsize=8.3,fontname='helv',color=(.035,.49,.51))
  end=370.8+fitz.get_text_length(DISPLAY,fontname='helv',fontsize=8.3)
  assert end<530
  page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(370.5,758.6,end+.8,770),'uri':URL})
 meta=doc.metadata;meta['author']=AUTHOR;doc.set_metadata(meta)
 doc.save(tmp,garbage=0,deflate=True);doc.close()
 # Raster-compare every page. Only the attribution rectangle may change.
 a=fitz.open(orig);b=fitz.open(tmp);assert len(a)==len(b)==cnt and b.metadata['author']==AUTHOR
 changed=0
 for i,(x,y) in enumerate(zip(a,b)):
  assert AUTHOR in y.get_text() and DISPLAY in y.get_text()
  assert any(l.get('uri')==URL for l in y.get_links())
  assert x.get_text()==y.get_text().split(AUTHOR)[0] or x.get_text(clip=fitz.Rect(0,0,612,750))==y.get_text(clip=fitz.Rect(0,0,612,750))
  px=x.get_pixmap(alpha=False);py=y.get_pixmap(alpha=False)
  assert (px.width,px.height,px.n)==(py.width,py.height,py.n)
  aa=np.frombuffer(px.samples,dtype=np.uint8).reshape(px.height,px.width,px.n)
  bb=np.frombuffer(py.samples,dtype=np.uint8).reshape(py.height,py.width,py.n)
  diff=np.any(aa!=bb,axis=2);ys,xs=np.where(diff);assert len(xs)>0
  assert xs.min()>=294 and xs.max()<530 and ys.min()>=754 and ys.max()<774,(n,i,xs.min(),xs.max(),ys.min(),ys.max())
  changed+=1
  if i==0:
   y.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(QA/f'phase{n}_first_page.png')
   y.get_pixmap(matrix=fitz.Matrix(2.5,2.5),clip=fitz.Rect(40,745,573,785),alpha=False).save(QA/f'phase{n}_footer.png')
 a.close();b.close()
 # Write mirrors only after validation; keep original in recovery directory.
 tw=w.with_name(w.stem+'.attribution-tmp.pdf')
 shutil.copy2(tmp,tw)
 try:os.replace(tw,w)
 except OSError as exc:
  print('Windows replace blocked',str(exc),flush=True);raise
 shutil.copy2(tmp,p)
 assert sha(p)==sha(w)==sha(tmp)
 records[str(n)]={'pages':cnt,'bytes':p.stat().st_size,'sha256':sha(p),'prior_sha256':sha(orig),'author':AUTHOR,'repository_url':URL,'verified_pages':changed,'pixel_diff_scope':'attribution footer only, all other pixels identical at 72 dpi','clickable_link_on_every_page':True,'windows_path':str(w),'repository_relative_pdf':str(p.relative_to(R)),'mirror_match':True}
 print('VERIFIED AND UPDATED',n,records[str(n)],flush=True)
(QA/'attribution_verification.json').write_text(json.dumps(records,indent=2)+'\n')
print('ALL 105 PAGES verified',flush=True)
