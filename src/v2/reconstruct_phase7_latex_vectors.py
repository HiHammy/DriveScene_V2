from pathlib import Path
import base64,lzma,struct,hashlib,json,sys
import fitz
source=Path(sys.argv[1]);out=Path(sys.argv[2]);b=base64.b64decode(''.join(source.read_text().split()));assert hashlib.sha256(b).hexdigest()=='1bc8b693d402b8170adede309144e1fe3667dc230fde83bea1058de60f0745a6';data=lzma.decompress(b)
class Reader:
 def __init__(self,b):self.b=b;self.i=0
 def byte(self):v=self.b[self.i];self.i+=1;return v
 def u16(self):return self.byte()*256+self.byte()
 def take(self,n):v=self.b[self.i:self.i+n];self.i+=n;assert len(v)==n;return v
 def var(self):
  n=0;s=0
  while True:
   v=self.byte();n|=(v&127)<<s
   if v<128:return (n>>1)^-(n&1)
   s+=7
 def done(self):return self.i==len(self.b)
r=Reader(data);glyphs=[]
for i in range(r.u16()):
 q=Reader(r.take(r.u16()));x=y=0;d=[]
 while not q.done():
  c=q.byte();d.append('MLCZQ'[c]);n=[1,1,3,0,2][c]
  for j in range(n):x+=q.var();y+=q.var();d.append(f'{x/256:.6f} {y/256:.6f}')
 glyphs.append(' '.join(d))
assert len(glyphs)==156
pdf=fitz.open();clips=[]
while not r.done():
 q=Reader(r.take(r.u16()));x=y=0;svg=['<svg xmlns="http://www.w3.org/2000/svg" width="532.8pt" height="230.4pt" viewBox="0 0 532.8 230.4">']
 while not q.done():
  g=q.byte()
  if g==255:w=q.var()/50;h=q.var()/50
  else:scale=[11.9552,7.9701,5.9776][q.byte()]
  x+=q.var();y+=q.var();xx=x/50;yy=y/50
  if g==255:
   if h:svg.append(f'<rect x="{xx}" y="{yy-h}" width="{w}" height="{h}" fill="black"/>')
   else:svg.append(f'<path d="M{xx} {yy}h{w}" stroke="black" stroke-width=".478" fill="none"/>')
  else:svg.append(f'<path transform="translate({xx},{yy}) scale({scale},{-scale})" d="{glyphs[g]}" fill="black"/>')
 svg.append('</svg>');doc=fitz.open(stream=''.join(svg).encode(),filetype='svg');pdf.insert_pdf(fitz.open(stream=doc.convert_to_pdf(),filetype='pdf'))
 pg=pdf[-1];ds=pg.get_drawings();assert ds
 rect=fitz.Rect(ds[0]['rect'])
 for d in ds[1:]:rect|=fitz.Rect(d['rect'])
 rect=fitz.Rect(rect.x0-8,rect.y0-8,rect.x1+8,rect.y1+8)&pg.rect;clips.append(list(rect))
assert len(pdf)==36;pdf.save(out,garbage=4,deflate=True);out.with_suffix('.clips.json').write_text(json.dumps(clips));print('36 vector LaTeX pages reconstructed from hash-verified outline data',out)
