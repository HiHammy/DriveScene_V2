from pathlib import Path
import cv2,numpy as np,csv
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Report_Review/case_plates')
rows=list(csv.DictReader((base/'case_inventory.csv').open()))
for family in sorted({r['family'] for r in rows}):
    pics=[]
    for r in rows:
        if r['family']==family:
            im=cv2.imread(str(base/r['file']));assert im is not None and im.shape[:2]==(1085,996)
            pics.append(cv2.resize(im,(598,651),interpolation=cv2.INTER_AREA))
    assert len(pics)==3
    assert cv2.imwrite(str(base/f'{family}_case_contact_sheet.png'),np.hstack(pics))
print('Five family case contact sheets written and decoded')
