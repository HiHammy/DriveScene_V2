from pathlib import Path
import csv,json,hashlib,re,collections
from PIL import Image,ImageDraw
import numpy as np
root=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda name:list(csv.DictReader((root/name).open(encoding='utf-8-sig')))
receipt=json.loads((root/'build_receipt.json').read_text())
pdf=root/receipt['pdf']; data=pdf.read_bytes()
figs=read('pdf_figure_index.csv'); pages=read('page_index.csv')
assert data.startswith(b'%PDF-') and data.rstrip().endswith(b'%%EOF')
assert sha(pdf)==receipt['pdf_sha256']
assert len(re.findall(rb'/Type\s*/Page\b',data))==len(pages)==receipt['pages']
assert [int(p['page']) for p in pages]==list(range(1,len(pages)+1))
assert len(figs)==277 and len(set(f['sha256'] for f in figs))==277
ids=[x for p in pages for x in re.findall(r'F\d{3}',p['figure_ids'])]
assert collections.Counter(ids)==collections.Counter(f['figure_id'] for f in figs)
for f in figs:
    p=(root/f['image_file']).resolve()
    assert sha(p)==f['sha256'],p
    assert f['figure_id'] in pages[int(f['pdf_page'])-1]['figure_ids']
    with Image.open(p) as im: assert im.size==(int(f['width']),int(f['height']))
md=root/'DriveScene_V2_Phase10_Technical_Report.md'
assert sha(md)==receipt['markdown_sha256']
assert all(f['image_file'] in md.read_text(encoding='utf-8') for f in figs)
preview=sorted((root/'layout_preview').glob('page_*.png')); assert len(preview)==len(pages)
qa=root/'qa_internal'; qa.mkdir(exist_ok=True)
rows=[]
for idx,p in enumerate(preview,1):
    with Image.open(p) as im:
        im.load(); a=np.asarray(im.convert('L'))
        h,w=a.shape; core=a[int(h*.12):int(h*.94),int(w*.06):int(w*.94)]
        ink=float((core<220).mean()); rows.append((idx,round(ink,4),pages[idx-1]['section']))
with (qa/'page_ink_coverage.csv').open('w',newline='',encoding='utf-8') as out:
    cw=csv.writer(out); cw.writerow(['page','ink_fraction','section']); cw.writerows(rows)
for k,start in enumerate(range(0,len(preview),24),1):
    sheet=Image.new('RGB',(720,1080),'#e1e6ea'); d=ImageDraw.Draw(sheet)
    for i,p in enumerate(preview[start:start+24]):
        with Image.open(p) as im:
            im=im.convert('RGB'); im.thumbnail((171,156))
            x=(i%4)*180+(180-im.width)//2; y=(i//4)*180+15
            sheet.paste(im,(x,y)); d.text(((i%4)*180+6,(i//4)*180+1),str(start+i+1),fill='black')
    sheet.save(qa/f'sheet_{k:02d}.jpg',quality=78)
audit={'pdf_header_eof_valid':True,'pdf_page_objects':len(pages),'pdf_sha256_verified':True,'all_image_hashes_verified':True,'unique_image_count':len(figs),'all_figures_mapped_exactly_once':True,'markdown_hash_and_figure_links_verified':True,'all_layout_preview_images_decoded':True,'preview_count':len(preview),'sparse_pages':sorted(rows,key=lambda r:r[1])[:16],'actual_pdf_render_status':'Independent page render not yet complete; source-layout previews generated.'}
(root/'report_verification_receipt.json').write_text(json.dumps(audit,indent=2))
print(json.dumps(audit,indent=2))
