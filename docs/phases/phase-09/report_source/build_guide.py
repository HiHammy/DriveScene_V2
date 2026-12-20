from pathlib import Path
import csv, json, math, subprocess, re, hashlib, os
from collections import Counter
import fitz
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parent
F=ROOT.parent/'Figures'
if not F.exists(): F=ROOT.parent/'figures'
Q=ROOT/'pdf_qa'; Q.mkdir(exist_ok=True)
OUT=ROOT/'DriveScene_V2_Phase9_Technical_Study_Guide.pdf'
PAGES=json.loads((ROOT/'guide_pages.json').read_text())
manifest=json.loads((ROOT.parent/'phase9_manifest.json' if (ROOT.parent/'phase9_manifest.json').exists() else ROOT.parent/'figure_manifest.json').read_text())
M={r['figure'][2:]:r for r in manifest}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
for r in manifest:
 p=F/r['name']; assert p.exists() and sha(p)==r['sha256'],p
print('Verified PNG inputs',len(M),flush=True)
# Every math block is physically typeset by pdfLaTeX. Each occupies its own
# source page, with the visible vector content cropped into the final guide.
eqs=[]
for p in PAGES:
 for a in p['assets']:
  if a['kind']=='eq':
   a['id']=f'E{len(eqs)+1:02d}'; eqs.append(a)
tex=r'''\documentclass[12pt]{article}
\usepackage[paperwidth=7.3in,paperheight=3.2in,margin=0.22in]{geometry}
\usepackage{amsmath,amssymb,bm}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\pdfmapfile{=cm.map}\pdfmapfile{+cmextra.map}\pdfmapfile{+symbols.map}
\begin{document}
'''
for i,a in enumerate(eqs):
 tex+=('% '+a['id']+' '+a['caption']+'\n'+r'\begin{align*}'+'\n'+a['latex']+'\n'+r'\end{align*}'+'\n')
 if i+1<len(eqs):tex+=r'\newpage'+'\n'
tex+=r'\end{document}'+'\n'
texpath=Q/'phase9_equations_vector.tex'
if not (texpath.exists() and texpath.read_text()==tex and (Q/'phase9_equations_vector.pdf').exists()):
 texpath.write_text(tex)
 subprocess.run(['pdflatex','-halt-on-error','-interaction=nonstopmode','phase9_equations_vector.tex'],cwd=Q,check=True,env={**os.environ,'TEXMF':'/usr/share/texlive/texmf-dist','TEXFORMATS':str(Q)+':'+os.environ.get('TEXFORMATS','')},stdout=(Q/'latex_build.log').open('w'))
E=fitz.open(Q/'phase9_equations_vector.pdf'); assert len(E)==len(eqs)
clips={}
for i,page in enumerate(E):
 pix=page.get_pixmap(matrix=fitz.Matrix(2,2),colorspace=fitz.csGRAY,alpha=False)
 a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width); yy,xx=np.where(a<155);assert len(xx)>20
 assert xx.min()>4 and xx.max()<pix.width-4,(i,'math clipping')
 clips[eqs[i]['id']]=fitz.Rect(max(0,xx.min()/2-7),max(0,yy.min()/2-7),min(page.rect.width,xx.max()/2+7),min(page.rect.height,yy.max()/2+7))
print('True vector math blocks',len(E),flush=True)
fontdir=Path('/usr/share/fonts/truetype/dejavu'); reg=fontdir/'DejaVuSans.ttf'; bold=fontdir/'DejaVuSans-Bold.ttf'
fnt=fitz.Font(fontfile=str(reg));bfnt=fitz.Font(fontfile=str(bold))
INK=(.09,.15,.23); MUT=(.31,.38,.45); TEAL=(.03,.50,.51); LINE=(.86,.89,.93); WHITE=(1,1,1); PALE=(.92,.96,.96)
W=532
def wrap(s,width,sz,b=False):
 f=bfnt if b else fnt; lines=[];buf=''
 for word in str(s).split():
  t=(buf+' '+word).strip()
  if buf and f.text_length(t,fontsize=sz)>width:lines.append(buf);buf=word
  else:buf=t
 if buf:lines.append(buf)
 return lines or ['']
def put(pg,rect,s,sz,b=False,col=INK,align=0):
 v=pg.insert_textbox(fitz.Rect(rect),s,fontname='DVbold' if b else 'DV',fontsize=sz,color=col,lineheight=1.2,align=align)
 assert v>=-.05,(pg.number+1,rect,s[:150],v)
def text_height(s,sz,w=W):
 pars=[wrap(p,w,sz) for p in s.split('\n\n')]
 return sum((len(q)+.35)*sz*1.30+5 for q in pars)
def drawbody(pg,y,s,sz):
 for p in s.split('\n\n'):
  lines=wrap(p,W,sz);h=(len(lines)+.35)*sz*1.30
  put(pg,(40,y,572,y+h),'\n'.join(lines),sz);y+=h+5
 return y
def tableplan(a):
 widths=[W*v for v in a.get('widths',[1/len(a['headers'])]*len(a['headers']))]
 assert abs(sum(widths)-W)<1
 rows=[a['headers']]+a['rows'];plans=[]
 for i,r in enumerate(rows):
  assert len(r)==len(widths)
  cells=[wrap(s,w-12,8.8,i==0) for s,w in zip(r,widths)]
  h=max(len(x) for x in cells)*8.8*1.32+11
  plans.append((cells,h))
 return widths,plans,sum(h for _,h in plans)
def caption_height(a):
 return len(wrap(a['label'],W,8.0))*10.5+10
def caption(pg,y,a):
 l=wrap(a['label'],W,8.0);h=len(l)*10.5+5
 put(pg,(40,y+3,572,y+h+3),'\n'.join(l),8,False,MUT)
 return y+h+8
out=fitz.open();toc=[];index=[];last=None
for j,p in enumerate(PAGES,1):
 pg=out.new_page(width=612,height=792)
 pg.insert_font(fontname='DV',fontfile=str(reg));pg.insert_font(fontname='DVbold',fontfile=str(bold))
 pg.draw_rect(fitz.Rect(0,0,612,15),color=None,fill=TEAL)
 put(pg,(40,25,370,44),'DRIVESCENE V2     /     TECHNICAL STUDY GUIDE',9.2,True,TEAL)
 put(pg,(357,25,572,48),p['section'],8.4,True,MUT,2)
 title=wrap(p['title'],532,18,True);th=len(title)*24
 put(pg,(40,52,572,52+th+7),'\n'.join(title),18,True)
 y=52+th+9;pg.draw_line((40,y),(572,y),color=LINE,width=.8);y+=13
 if p['section']!=last:toc.append([1,p['section'],j]);last=p['section']
 toc.append([2,p['title'],j])
 assets=p['assets']; sz=10.5 if assets else 11.5
 # Reserve caption + exact vector and table space and scale pictures uniformly.
 plan=[]
 for a in assets:
  k=a['kind']
  if k=='fig':
   r=M[a['id']];a['label']=f"Figure 9.{a['id']} | "+a['caption']
   src=F/r['name']; claimed=r['height']/r['width']; hh=min(520*claimed,510)
   plan.append((a,hh,caption_height(a)))
  elif k=='eq':
   a['label']=f"Equation 9.{a['id'][1:]} | "+a['caption']; rr=clips[a['id']]
   sc=min(1.13,520/rr.width); hh=rr.height*sc
   plan.append((a,hh,caption_height(a)))
  else:
   a['label']='Table | '+a['caption'];hh=tableplan(a)[-1];plan.append((a,hh,caption_height(a)))
 # Only use smaller body sizes if required for tightly-packed but still legible pages.
 fixed=sum(h+c for a,h,c in plan if a['kind']!='fig')+sum(c for a,h,c in plan if a['kind']=='fig')
 total_fig=sum(h for a,h,c in plan if a['kind']=='fig')
 while text_height(p['body'],sz)+fixed+min(total_fig,140 if total_fig else 0)>730-y and sz>9.8:sz-=.25
 y=drawbody(pg,y,p['body'],sz)+3
 free=730-y-fixed
 assert free>=-0.01,(j,p['title'],'fixed overflow',y,fixed,free)
 scale=min(1,free/total_fig) if total_fig else 1
 for a,h,c in plan:
  k=a['kind']
  if k=='fig':
   r=M[a['id']];h=h*scale;assert h>=65,(j,p['title'],a['id'],h)
   sc=min(520/r['width'],h/r['height']);ww=r['width']*sc;hh=r['height']*sc
   pg.insert_image(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),filename=str(F/r['name']))
   y=caption(pg,y+hh,a)
   index.append(dict(kind=k,id='9.'+a['id'],caption=a['caption'],page=j,file='figures/'+r['name'],sha256=r['sha256']))
  elif k=='eq':
   rr=clips[a['id']];sc=min(1.13,520/rr.width);ww=rr.width*sc;hh=rr.height*sc
   pg.show_pdf_page(fitz.Rect((612-ww)/2,y,(612+ww)/2,y+hh),E,int(a['id'][1:])-1,clip=rr)
   y=caption(pg,y+hh,a)
   index.append(dict(kind=k,id=a['id'],caption=a['caption'],page=j,file='phase9_equations_vector.tex',sha256=sha(Q/'phase9_equations_vector.tex')))
  else:
   widths,plans,hh=tableplan(a)
   for i,(cells,rowh) in enumerate(plans):
    color=TEAL if i==0 else PALE if i%2 else (.97,.98,.98)
    pg.draw_rect(fitz.Rect(40,y,572,y+rowh),color=None,fill=color)
    x=40
    for text,cw in zip(cells,widths):
     put(pg,(x+6,y+4,x+cw-5,y+rowh),'\n'.join(text),8.8,i==0,WHITE if i==0 else INK);x+=cw
    y+=rowh
   y=caption(pg,y,a)
   index.append(dict(kind=k,id=a['caption'],caption=a['caption'],page=j,file='guide_pages.json',sha256=''))
 assert y<=736,(j,p['title'],y)
 pg.draw_line((40,744),(572,744),color=LINE,width=.8)
 put(pg,(40,751,572,765),'Phase 9 of 12  |  Research milestone  |  December 2026',8,False,MUT)
 put(pg,(40,766,480,782),'Michael Arrant  |  github.com/MichaelArrant/DriveScene_V2',8,False,MUT)
 pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(105,765,355,782),'uri':'https://github.com/MichaelArrant/DriveScene_V2'})
 put(pg,(480,766,572,782),f'{j:02d} / {len(PAGES):02d}',8,False,MUT,2)
 if j%10==0: print('Assembled',j,flush=True)
assert set(M)=={i['id'][2:] for i in index if i['kind']=='fig'}, sorted(set(M)-{i['id'][2:] for i in index if i['kind']=='fig'})
out.set_toc(toc);out.set_metadata({'title':'DriveScene V2 - Phase 9 Technical Study Guide','author':'Michael Arrant','subject':'Controlled simulation, perception transfer, metric geometry and failure analysis','keywords':'DriveScene, Phase 9, CARLA, perception, depth, occupancy, tracking, forecasting, uncertainty'})
out.save(OUT,garbage=4,deflate=True);out.close()
with (ROOT/'pdf_inclusion_checklist.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(index[0]));w.writeheader();w.writerows(index)
render=Q/'render';render.mkdir(exist_ok=True);tiles=[]
with fitz.open(OUT) as pdf:
 assert len(pdf)==len(PAGES)
 for j,p in enumerate(PAGES):
  pg=pdf[j];t=pg.get_text()
  assert 'Michael Arrant' in t and 'Phase 9 of 12' in t and len(pg.get_links())==1
  for a in p['assets']:
   assert a['label'].split(' | ')[0] in t,(j,a['label'])
  assert len(pg.get_image_info())==sum(a['kind']=='fig' for a in p['assets']),(j,len(pg.get_image_info()))
  assert len(pg.get_xobjects())>=sum(a['kind']=='eq' for a in p['assets'])
  for b in pg.get_text('dict')['blocks']:
   x0,y0,x1,y1=b['bbox'];assert x0>=-1 and y0>=-1 and x1<=613 and y1<=793,(j,b['bbox'])
  pic=pg.get_pixmap(matrix=fitz.Matrix(1.15,1.15),alpha=False);path=render/f'page_{j+1:03}.png';pic.save(path)
  im=Image.open(path).convert('RGB'); im.thumbnail((306,396)); tile=Image.new('RGB',(315,421),'white');tile.paste(im,((315-im.width)//2,20));ImageDraw.Draw(tile).text((8,4),f'{j+1:02d} | {p["section"][:25]}',fill='black');tiles.append(tile)
for start in range(0,len(tiles),12):
 im=Image.new('RGB',(1260,1263),'#e5e7eb')
 for i,tile in enumerate(tiles[start:start+12]): im.paste(tile,((i%4)*315,(i//4)*421))
 im.save(Q/f'contact_{start//12+1:02d}.jpg',quality=88)
result=dict(pages=len(PAGES),unique_pngs=len(M),figures_placements=sum(i['kind']=='fig' for i in index),equation_blocks=len(eqs),native_tables=sum(i['kind']=='table' for i in index),sha256=sha(OUT),bytes=OUT.stat().st_size,qa='All pages rendered, asset inclusion, vector math, link, footer and page boundaries verified. Visual inspection pending.')
(ROOT/'guide_summary.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
