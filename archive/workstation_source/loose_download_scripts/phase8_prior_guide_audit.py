from pathlib import Path
import fitz,json,sys,os
from PIL import Image,ImageDraw,ImageOps
D=Path('/mnt/c/Users/Michael/Downloads'); out=D/'DriveScene_Phase8_Evidence'/'pdf_qa';out.mkdir(exist_ok=True)
thumbs=[];meta=[]
for n in range(1,8):
 p=next((D/f'DriveScene_Phase{n}_Review_Graphics').glob('*/DriveScene_V2_Phase*_Technical_Study_Guide.pdf'));doc=fitz.open(p)
 page=doc[0];pix=page.get_pixmap(matrix=fitz.Matrix(.66,.66));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
 thumb=Image.new('RGB',(im.width,im.height+22),'white');thumb.paste(im,(0,22));ImageDraw.Draw(thumb).text((5,4),f'Phase {n} / {len(doc)} pages',fill='black');thumbs.append(thumb)
 meta.append(dict(phase=n,path=str(p),pages=len(doc),size=list(page.rect),header=page.get_text()[:550],fonts=[f[3] for f in page.get_fonts()]))
 if n==7:
  for j in (0,5,32,64):
   doc[j].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(out/f'prior_phase7_page_{j+1:03}.png')
im=Image.new('RGB',(thumbs[0].width*4,thumbs[0].height*2),'#e5e7eb')
for i,t in enumerate(thumbs):im.paste(t,((i%4)*t.width,(i//4)*t.height))
im.save(out/'previous_guides_contact.jpg',quality=86)
(out/'prior_guides_manifest.json').write_text(json.dumps(meta,indent=2))
print(json.dumps(meta,indent=2))
r=Path.home()/'DriveScene-phase8'/'docs/V2/user_requirements_and_continuity.md'
for i,l in enumerate(r.read_text().splitlines(),1):
 if any(x in l.lower() for x in ('skill','latex','study guide','pdf format','formula')):print(i,l[:400])
