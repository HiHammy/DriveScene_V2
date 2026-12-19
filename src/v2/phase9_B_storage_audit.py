from PIL import Image
from pathlib import Path
import io,json
r=Path(r"C:\Users\Michael\Downloads\DriveScene_Phase9_Evidence\9B")
dirs=[r/'pilot'/'pilot_00_lead_braking',r/'pilot'/'pilot_01_pedestrian_crossing',r/'pilot_retry2'/'pilot_02_occlusion_reappearance',r/'pilot_retry2'/'pilot_04_weather',r/'merge_pilot'/'merge_00']
rows=[]
for d in dirs:
 if not (d/'summary.json').is_file():continue
 s=json.loads((d/'summary.json').read_text())
 jpg=list((d/'input'/'rgb_highrate_jpeg').glob('*.jpg'))
 jbytes=sum(p.stat().st_size for p in jpg)
 samples=sorted(jpg)[::4];est=[]
 for q in (82,75,70):
  totals=[]
  for p in samples:
   with Image.open(p) as im:
    buf=io.BytesIO();im.save(buf,format='JPEG',quality=q,subsampling=2)
   totals.append(buf.tell())
  est.append(dict(quality=q,estimated_episode_bytes=round(s['bytes']-jbytes+sum(totals)*len(jpg)/len(samples))))
 rows.append(dict(episode=d.name,bytes=s['bytes'],highrate_jpeg_bytes=jbytes,estimated=est))
out=dict(episodes=rows,projected={str(q):sum(v['estimated'][i]['estimated_episode_bytes'] for v in rows)*48 for i,q in enumerate((82,75,70))},warning='Estimates from subsampled decoded JPEGs; not source pixels or final scenes, no guarantee. Lossless 2Hz RGB and depth retained.')
(r/'storage_audit.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
