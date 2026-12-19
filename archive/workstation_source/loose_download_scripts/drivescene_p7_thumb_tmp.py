from pathlib import Path
import base64,io,csv
from PIL import Image,ImageOps,ImageDraw
S=Path('/home/michael/DriveScene-phase7/results/v2/phase7_chat_review_20261216')
r=list(csv.DictReader((S/'plot_sources/camera_cases.csv').open()))
out=Image.new('RGB',(280,3*178),'white');draw=ImageDraw.Draw(out)
for i,z in enumerate(r):
 im=Image.open(S/z['overlay']).convert('RGB')
 im.thumbnail((280,157));y=i*178
 out.paste(im,((280-im.width)//2,y+20));draw.text((4,y+3),z['case']+' | '+z['scene']+' / '+z['frame'],fill='#17273a')
buf=io.BytesIO();out.save(buf,'JPEG',quality=24,optimize=True);print(base64.b64encode(buf.getvalue()).decode())
