from pathlib import Path
from PIL import Image,ImageDraw
q=Path(__file__).resolve().parent/'pdf_render_check'
for start,end in [(37,84),(85,132)]:
    im=Image.new('RGB',(1440,6*244),'#dce4ee');d=ImageDraw.Draw(im)
    for j,n in enumerate(range(start,end+1)):
        p=Image.open(q/('page_%03d.png'%n)).convert('RGB');p.thumbnail((175,222))
        x=(j%8)*180+(180-p.width)//2;y=(j//8)*244+17
        im.paste(p,(x,y));d.text(((j%8)*180+5,(j//8)*244+2),str(n),fill='#000000')
    im.save(q/('compact_%03d_%03d.jpg'%(start,end)),quality=84)
