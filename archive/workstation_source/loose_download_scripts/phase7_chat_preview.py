from pathlib import Path
import cv2,base64
p=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics/videos/scene_overview/scene-1108_all_actor_CV_HGB.mp4')
q=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics/videos/scene_overview/scene-1108_chat_preview.mp4')
c=cv2.VideoCapture(str(p));fps=c.get(cv2.CAP_PROP_FPS);n=int(c.get(cv2.CAP_PROP_FRAME_COUNT));w=720;h=round(c.get(cv2.CAP_PROP_FRAME_HEIGHT)*w/c.get(cv2.CAP_PROP_FRAME_WIDTH)/2)*2
o=cv2.VideoWriter(str(q),cv2.VideoWriter_fourcc(*'mp4v'),fps/2,(w,h))
assert o.isOpened()
for i in range(n):
 ok,a=c.read()
 if not ok:break
 if i%2==0:o.write(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA))
c.release();o.release()
b=base64.b64encode(q.read_bytes()).decode();p=q.with_suffix('.b64')
p.write_text('\n'.join(b[i:i+20000] for i in range(0,len(b),20000)))
print('SIZE',q.stat().st_size,'B64LINES',(len(b)+19999)//20000,'B64CHARS',len(b),flush=True)
