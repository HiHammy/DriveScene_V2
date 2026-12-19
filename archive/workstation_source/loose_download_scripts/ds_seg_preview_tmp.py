import cv2,base64
from pathlib import Path
a=cv2.imread('/mnt/c/Users/Michael/Downloads/DriveScene_Retrospective_Media_Index/qa/phase_overlay_video_samples_1.jpg')
b=cv2.resize(a[79:299,400:790],(360,203),interpolation=cv2.INTER_AREA)
ok,x=cv2.imencode('.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,15])
print(base64.b64encode(x).decode())