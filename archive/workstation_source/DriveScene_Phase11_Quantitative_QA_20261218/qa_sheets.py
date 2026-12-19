from PIL import Image,ImageOps,ImageDraw
from pathlib import Path
p=Path(__file__).resolve().parent
qa=p/'_qa';qa.mkdir(exist_ok=True)
files=sorted(p.glob('Q*.png'))
for i in range(0,len(files),6):
 ones=files[i:i+6];canvas=Image.new('RGB',(1620,1650),'#e2e9f0');d=ImageDraw.Draw(canvas)
 for j,f in enumerate(ones):
  xx=(j%2)*810;yy=(j//2)*550
  pic=Image.open(f).convert('RGB');pic.thumbnail((800,512))
  canvas.paste(pic,(xx+(810-pic.width)//2,yy+30+(512-pic.height)//2));d.text((xx+12,yy+7),f.name,fill='#0b1820')
 canvas.save(qa/f'qa_{i//6+1}.jpg',quality=87)
print(len(files))
