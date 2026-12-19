from pathlib import Path
import csv
from PIL import Image
R=Path(__file__).resolve().parent
A=R.parent/'DriveScene_Phase11_Final_Atlas_20261218'
with (A/'figure_manifest.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['figure_id'] in ('F082','F084'):
            im=Image.open(A/r['file']).convert('RGB')
            print(r['figure_id'],im.getextrema(),r['scope'],r['caption'])
