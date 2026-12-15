from pathlib import Path
import sys,hashlib,csv,json,math
sys.path.insert(0,'/tmp/drivescene_pdf_qa')
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
R=Path('/home/michael/DriveScene-phase3');S=Path('/home/michael/DriveScene/results/v2');W=Path('/mnt/c/Users/Michael/Downloads')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
reports={}
for phase,sub,expected in [(1,'05_technical_study_guide',31),(2,'06_technical_study_guide',45),(3,'09_technical_study_guide',29)]:
 p=R/f'results/v2/phase{phase}_review_graphics'/sub/f'DriveScene_V2_Phase{phase}_Technical_Study_Guide.pdf'
 w=W/f'DriveScene_Phase{phase}_Review_Graphics'/sub/p.name
 assert sha(p)==sha(w)
 q=R/f'results/v2/phase{phase}_study_guide_qa';q.mkdir(exist_ok=True)
 doc=pdfium.PdfDocument(p);assert len(doc)==expected
 sheet=Image.new('RGB',(4*260,math.ceil(len(doc)/4)*350),'#dbe4ed');d=ImageDraw.Draw(sheet)
 for i in range(len(doc)):
  page=doc[i];tp=page.get_textpage();txt=tp.get_text_range();assert len(txt)>150 and 'DRIVESCENE' in txt,(phase,i,len(txt))
  im=page.render(scale=1.45).to_pil().convert('RGB')
  if phase==2 or (phase==1 and i==7):im.save(q/f'pdf_final_page_{i+1:02d}.png')
  im.thumbnail((250,325));x=i%4*260;y=i//4*350;sheet.paste(im,(x+(260-im.width)//2,y+2));d.text((x+8,y+332),f'{i+1:02d}',fill='#17273a')
  tp.close();page.close()
 doc.close();sheet.save(q/'final_pdf_contact_sheet.jpg',quality=92)
 reports[str(phase)]={'pages':expected,'bytes':p.stat().st_size,'sha256':sha(p),'windows_path':str(w),'all_pages_rendered_searchable':True,'mirror_match':True}
 print('PDF',phase,reports[str(phase)],flush=True)
# verify Phase 2 original surviving numerical files against both phase-specific copies.
A=R/'results/v2/phase2_review_graphics/04_plot_source_data/original_results'
B=W/'DriveScene_Phase2_Review_Graphics/04_plot_source_data/original_results'
originals=[p for d in S.glob('phase2*') for p in d.rglob('*') if p.is_file() and p.suffix.lower() in ['.csv','.json','.npy','.npz','.log','.txt']]
for p in originals:
 rel=p.relative_to(S);assert sha(p)==sha(A/rel)==sha(B/rel),rel
print('Phase 2 original numerical files verified',len(originals),'CSV',sum(p.suffix=='.csv' for p in originals),flush=True)
archive=W/'DriveScene_V2_Raw_Evidence'
rows=list(csv.DictReader((archive/'original_file_inventory.csv').open()))
csvrows=[x for x in rows if x['archive_path'].lower().endswith('.csv')]
for a in csvrows:
 p=archive/a['archive_path'];assert p.stat().st_size==int(a['bytes']) and sha(p)==a['sha256'],p
print('Original archive CSV files hash verified',len(csvrows),flush=True)
out={'pdfs':reports,'phase2_original_numerical_files_verified':len(originals),'phase2_original_csv_files':sum(p.suffix=='.csv' for p in originals),'archived_original_csv_files_hash_verified':len(csvrows),'scope':'Existing surviving results and recorded inventory; historical missing data remain missing. No inference rerun.'}
(R/'results/v2/phase1_2_3_document_closeout_qa.json').write_text(json.dumps(out,indent=2)+'\n')
