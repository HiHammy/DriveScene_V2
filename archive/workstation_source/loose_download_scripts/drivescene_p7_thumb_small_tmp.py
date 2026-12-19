from pathlib import Path
import base64,io,csv
from PIL import Image,ImageDraw
S=Path('/home/michael/DriveScene-phase7/results/v2/phase7_chat_review_20261216')
r=list(csv.DictReader((S/'plot_sources/camera_cases.csv').open()))
out=Image.new('RGB',(200,3*126),'white');draw=ImageDraw.Draw(out)
for i,z in enumerate(r):
 im=Image.open(S/z['overlay']).convert('RGB');im.thumbnail((200,112));y=i*126
 out.paste(im,((200-im.width)//2,y+13));draw.text((2,y),z['case']+' | '+z['scene'],fill='#17273a')
buf=io.BytesIO();out.save(buf,'JPEG',quality=12,optimize=True);print('SIZE',len(buf.getvalue()));print(base64.b64encode(buf.getvalue()).decode())
