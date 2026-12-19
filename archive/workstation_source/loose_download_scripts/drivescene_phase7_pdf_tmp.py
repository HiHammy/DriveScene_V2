from pathlib import Path
import csv,json,re,hashlib,shutil,subprocess,os
import fitz
R=Path(__file__).resolve().parents[2];S=R/'results/v2/phase7_chat_review_20261216'; W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
Q=R/'results/v2/phase7_pdf_qa';Q.mkdir(exist_ok=True);P=Q/'DriveScene_V2_Phase7_Technical_Study_Guide.pdf'
def read(p):
 with p.open(newline='') as f:return list(csv.DictReader(f))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def write(p,r):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
inv=read(S/'inventory.csv')
for r in inv:assert sha(S/r['path'])==sha(W/r['path'])==r['sha256'],r['path']
manifest={r['id']:r for r in read(S/'review_asset_manifest.csv')};assert len(manifest)==112
eqsrc=(S/'equations/equations.tex').read_text()
eqs=dict((tag,body) for body,tag in re.findall(r'\\begin\{equation\*\}\n(.*?)\\tag\{(.*?)\}\n\\end\{equation\*\}',eqsrc,re.S));assert len(eqs)==36
eqtex=r'\documentclass[12pt]{article}'+'\n'+r'\usepackage[paperwidth=7.4in,paperheight=3.2in,margin=.3in]{geometry}'+'\n'+r'\usepackage{amsmath,amssymb,bm}\pagestyle{empty}\begin{document}'+'\n'
for i,(tag,e) in enumerate(eqs.items()):
 eqtex+=r'\begin{equation*}'+e+r'\tag{'+tag+r'}\end{equation*}'+'\n'
 if i<len(eqs)-1:eqtex+=r'\newpage'+'\n'
eqtex+=r'\end{document}'+'\n';(Q/'phase7_equations_vector.tex').write_text(eqtex)
pages=[]
for l in (R/'docs/V2/phase7_study_guide_pages.txt').read_text(encoding='utf-8-sig').splitlines():
 if not l.strip():continue
 section,title,ids,body=l.split('|',3);pages.append((section,title,ids.split(),body))
ids=[i for _,_,xs,_ in pages for i in xs];expected=set(manifest)-{'F06'}
assert len(ids)==len(set(ids)),[i for i in ids if ids.count(i)>1]
assert set(ids)==expected,(expected-set(ids),set(ids)-expected)
print('inventory verified',len(inv),'pages planned',len(pages),'assets',len(ids),flush=True)
tex=Path('/home/michael/.cache/drivescene-tex/tectonic')
if not (Q/'phase7_equations_vector.pdf').exists():
 if tex.exists():subprocess.run([str(tex),'--keep-logs','--outdir',str(Q),str(Q/'phase7_equations_vector.tex')],check=True,timeout=180)
 elif shutil.which('pdflatex'):subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(Q),str(Q/'phase7_equations_vector.tex')],check=True,timeout=180)
 else:raise RuntimeError('True LaTeX compiler unavailable: vector equation PDF required')
eqdoc=fitz.open(Q/'phase7_equations_vector.pdf');assert len(eqdoc)==36,len(eqdoc)
eqlookup={f'E{tag.replace(".","_")}':i for i,tag in enumerate(eqs)}
clips={}
for k,i in eqlookup.items():
 pg=eqdoc[i];rects=[fitz.Rect(b[:4]) for b in pg.get_text('blocks') if b[4].strip()];assert rects,(k,pg.get_text())
 rr=rects[0]
 for v in rects[1:]:rr|=v
 rr=fitz.Rect(max(0,rr.x0-8),max(0,rr.y0-8),min(pg.rect.width,rr.x1+8),min(pg.rect.height,rr.y1+8));clips[k]=rr
fontdir=Path('/usr/share/fonts/truetype/dejavu');INK=(.09,.15,.23);MUT=(.31,.38,.45);TEAL=(.03,.50,.51);LINE=(.86,.89,.93)
out=fitz.open();index=[];toc=[];last=None
def txt(pg,rect,s,size=10.2,bold=False,color=INK):
 v=pg.insert_textbox(fitz.Rect(rect),s,fontname='DVbold' if bold else 'DV',fontsize=size,color=color,lineheight=1.24)
 assert v>=-.01,(pg.number+1,s[:90],rect,v)
def line(pg,y):pg.draw_line((40,y),(572,y),color=LINE,width=.8)
N=len(pages);fnt=fitz.Font(fontfile=str(fontdir/'DejaVuSans.ttf'))
for j,(section,title,assets,body) in enumerate(pages,1):
 pg=out.new_page(width=612,height=792);pg.insert_font(fontname='DV',fontfile=str(fontdir/'DejaVuSans.ttf'));pg.insert_font(fontname='DVbold',fontfile=str(fontdir/'DejaVuSans-Bold.ttf'))
 txt(pg,(40,26,572,45),'DRIVESCENE V2     /     TECHNICAL STUDY GUIDE',10,True,MUT);txt(pg,(40,48,572,65),section,10,True,TEAL);txt(pg,(40,73,572,120),title,19 if len(title)<57 else 17,True);line(pg,120)
 if section!=last:toc.append([1,section,j]);last=section
 toc.append([2,title,j])
 y=131;sz=10.5 if assets else 12
 lines=[];buf=''
 for w in body.split():
  test=buf+' '+w if buf else w
  if fnt.text_length(test,fontsize=sz)>520 and buf:lines.append(buf);buf=w
  else:buf=test
 if buf:lines.append(buf)
 h=(len(lines)+1)*sz*1.32
 txt(pg,(40,y,572,y+h),'\n'.join(lines),sz);y+=h+10
 if assets:
  available=728-y;assert available>70,(j,y,assets)
  weights=[]
  for k in assets:
   if k in eqlookup:
    rr=clips[k];weights.append(min(200,max(66,rr.height*1.22+30)))
   else:
    pix=fitz.Pixmap(str(S/manifest[k]['path']));weights.append(min(520,520*pix.height/pix.width+26))
  sumw=sum(weights);scale=min(1,available/sumw)
  if len(assets)==1:scale=available/sumw
  for k,w in zip(assets,weights):
   slot=w*scale;r=manifest[k];maxh=slot-24;assert maxh>20,(j,k,slot)
   if k in eqlookup:
    rr=clips[k];sc=min(520/rr.width,maxh/rr.height,1.3);ww=rr.width*sc;hh=rr.height*sc
    pg.show_pdf_page(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),eqdoc,eqlookup[k],clip=rr);kind='vector_latex'
   else:
    img=S/r['path'];pix=fitz.Pixmap(str(img));sc=min(520/pix.width,maxh/pix.height);ww=pix.width*sc;hh=pix.height*sc;assert hh>20
    pg.insert_image(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),filename=str(img));kind='source_image'
   txt(pg,(40,y+hh+2,572,y+hh+22),k+' | '+r['title'],8,False,MUT)
   index.append(dict(id=k,title=r['title'],source=r['source'],archive_path=r['path'],archive_sha256=sha(S/r['path']),pdf_page=j,render=kind))
   y+=slot
 line(pg,744);txt(pg,(40,751,572,765),'Phase 7 of 12  |  Research milestone  |  December 2026',8,False,MUT)
 txt(pg,(40,767,480,782),'Michael Arrant  |  github.com/HiHammy/DriveScene_V2',8,False,MUT);pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(110,766,350,781),'uri':'https://github.com/HiHammy/DriveScene_V2'});txt(pg,(480,767,580,782),f'{j:02d} / {N:02d}',8,False,MUT)
out.set_toc(toc);out.set_metadata({'title':'DriveScene V2 - Phase 7 Technical Study Guide','author':'Michael Arrant','subject':'Trajectory prediction and future actor-state estimation'});out.save(P,garbage=4,deflate=True);out.close()
with fitz.open(P) as pdf:
 assert len(pdf)==N
 for j,(_,_,assets,_) in enumerate(pages):
  pg=pdf[j];t=pg.get_text()
  for k in assets:assert k+' |' in t,(j,k)
  assert len(pg.get_images())==sum(k not in eqlookup for k in assets),(j,assets)
  assert len(pg.get_xobjects())>=sum(k in eqlookup for k in assets),(j,assets)
  pg.get_pixmap(matrix=fitz.Matrix(1,1)).save(Q/f'page_{j+1:03d}.png')
write(Q/'pdf_inclusion_checklist.csv',index)
summary={'pages':N,'verified_items':len(index),'archived_assets':112,'excluded_superseded':['F06'],'vector_latex_equations':len(eqlookup),'source_images':len(index)-len(eqlookup),'review_inventory_verified':len(inv),'sha256':sha(P),'bytes':P.stat().st_size,'scope':'No new training/inference, no integration, no Phase8. Original and scaling results preserved. All pages rendered; visual sampling pending.'}
(Q/'guide_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
