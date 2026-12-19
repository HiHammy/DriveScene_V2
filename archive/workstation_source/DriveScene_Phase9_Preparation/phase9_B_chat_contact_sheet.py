from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(r"C:\Users\Michael\Downloads\DriveScene_Phase9_Evidence\9B\review")
scenes=[("Lead braking","pilot_00_lead_braking"),("Pedestrian crossing","pilot_01_pedestrian_crossing"),("Occlusion and reappearance","pilot_02_occlusion_reappearance"),("Same-direction cut-in","merge_00"),("Rain and low light","pilot_04_weather")]
W,H=640,360
canvas=Image.new("RGB",(W*3,64+(H+34)*len(scenes)),(19,22,29))
draw=ImageDraw.Draw(canvas)
font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",23)
titlefont=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",30)
draw.text((14,16),"DriveScene V2 | Phase 9B — actual CARLA camera captures with reference overlays",font=titlefont,fill=(255,255,255))
for i,(label,folder) in enumerate(scenes):
 files=sorted((root/folder).glob("frame_*_reference_overlay.png"))
 assert len(files)==3,(label,files)
 y=64+i*(H+34)
 draw.text((14,y+3),label,font=font,fill=(229,232,238))
 for col,f in enumerate(files):
  with Image.open(f) as im:canvas.paste(im.convert("RGB").resize((W,H),Image.Resampling.LANCZOS),(col*W,y+34))
p=root/"phase9_B_actual_CARLA_pilot_contact_sheet.jpg"
canvas.save(p,quality=90,subsampling=0)
print(p,p.stat().st_size)
