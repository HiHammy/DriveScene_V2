from pathlib import Path
import csv,re,json,hashlib,collections,sys
import pymupdf as fitz
from PIL import Image,ImageOps,ImageDraw
R=Path(__file__).resolve().parent; A=R.parent/'DriveScene_Phase11_Final_Atlas_20261218'
P=R/'DriveScene_V2_Phase11_Technical_Report.pdf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with (A/'figure_manifest.csv').open(encoding='utf-8-sig') as f:expected=list(csv.DictReader(f))
doc=fitz.open(P); index=collections.defaultdict(list); anomalous=[]; counts=[]; page_checks=[]; q=R/'pdf_render_check';q.mkdir(exist_ok=True)
for p in doc:
    num=p.number+1;t=p.get_text()
    for fid in re.findall(r'Figure\s+(F\d{3}):',t):index[fid].append(num)
    bbox=[]
    for b in p.get_text('dict')['blocks']:
        if b['type']!=0:continue
        for line in b['lines']:
            for span in line['spans']:
                x0,y0,x1,y1=span['bbox']
                if x0<0 or y0<0 or x1>p.rect.width+0.5 or y1>p.rect.height+0.5:bbox.append((span['text'],span['bbox']))
    if bbox:anomalous.append((num,'out_of_page_text',bbox))
    if len(t.strip())<120 and not p.get_images():anomalous.append((num,'very_sparse',len(t.strip())))
    pix=p.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False);pix.save(q/('page_%03d.png'%num))
    counts.append({'page':num,'text_chars':len(t),'figure_captions':len(re.findall(r'Figure\s+F\d{3}:',t)),'embedded_images':len(p.get_images()),'out_of_page_text':len(bbox)})
for r in expected:
    ids=index[r['figure_id']]
    if len(ids)!=1:anomalous.append((r['figure_id'],'caption_count',ids))
    elif counts[ids[0]-1]['embedded_images']<1:anomalous.append((r['figure_id'],'missing_image',ids))
with (R/'pdf_figure_page_index.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['figure_id','page','title','file','sha256','original_id']);w.writeheader()
    for r in expected:w.writerow(dict(figure_id=r['figure_id'],page=';'.join(map(str,index[r['figure_id']])),title=r['title'],file=r['file'],sha256=r['sha256'],original_id=r['original_id']))
with (q/'page_checks.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(counts[0]));w.writeheader();w.writerows(counts)
# whole-PDF review mosaics (QA only). The actual user atlas remains individual images.
for start in range(0,len(doc),12):
    sheet=Image.new('RGB',(1200,4*410),'#e2e8f0');d=ImageDraw.Draw(sheet)
    for i in range(start,min(start+12,len(doc))):
        p=Image.open(q/('page_%03d.png'%(i+1))).convert('RGB');p.thumbnail((388,380))
        x=((i-start)%3)*400+(400-p.width)//2;y=((i-start)//3)*410+18
        sheet.paste(p,(x,y));d.text((((i-start)%3)*400+10,((i-start)//3)*410+3),'Page '+str(i+1),fill='#000000')
    sheet.save(q/('review_%03d_%03d.jpg'%(start+1,min(start+12,len(doc)))),quality=80)
log=(R/'main.log').read_text(errors='replace')
warnings=[line for line in log.splitlines() if 'Overfull' in line or 'Missing character' in line or 'LaTeX Warning' in line]
receipt={'status':'PASS' if not anomalous else 'REVIEW','page_count':len(doc),'pdf_bytes':P.stat().st_size,'pdf_sha256':sha(P),'unique_figure_captions':len(index),'expected_figures':len(expected),'rendered_pages':len(counts),'anomalies':anomalous,'tex_warnings':warnings,'figure_page_index_sha256':sha(R/'pdf_figure_page_index.csv'),'source_files':{str(p.relative_to(R)):sha(p) for p in [R/'main.tex',R/'preamble.tex',*sorted((R/'sections').glob('*.tex'))]},'atlas_manifest_sha256':sha(A/'figure_manifest.csv')}
(R/'pdf_verification_receipt.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in receipt.items() if k!='source_files'},indent=2,ensure_ascii=False),flush=True)
