from pathlib import Path
from PIL import Image,ImageDraw
import csv,fitz
R=Path('/home/michael/DriveScene-phase7');Q=R/'results/v2/phase7_pdf_qa';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics/09_technical_study_guide_qa');W.mkdir(exist_ok=True)
files=sorted(Q.glob('page_*.png'));assert len(files)==81
for k in range(3):
 grid=Image.new('RGB',(9*152,3*211),'#e9edf2');draw=ImageDraw.Draw(grid)
 for j,p in enumerate(files[k*27:k*27+27]):
  im=Image.open(p).convert('RGB');im.thumbnail((146,189));x=(j%9)*152+3;y=(j//9)*211+3;grid.paste(im,(x,y));draw.text((x+5,y+191),p.stem,fill='#17273a')
 grid.save(W/f'contact_sheet_{k+1}.png')
for n in [1,6,7,14,16,21,26,28,39,51,65,69,73]:
 import shutil
 shutil.copy2(Q/f'page_{n:03d}.png',W/f'page_{n:03d}.png')
print(W)
