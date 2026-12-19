import cv2
from pathlib import Path
p=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence')
for src,out,w in [('figures/8H_actual_camera_contact_sheet.png','8H_actual_camera_preview.jpg',1000),('camera_stills/case_02_camera_overlay.png','8H_camera_overlay_preview.jpg',900)]:
 a=cv2.imread(str(p/'8H_review'/src)); h=round(a.shape[0]*w/a.shape[1]); cv2.imwrite(str(p/out),cv2.resize(a,(w,h)),[cv2.IMWRITE_JPEG_QUALITY,73])
