from pathlib import Path
import cv2, numpy as np, argparse, importlib.util, csv
p=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('baseline',p.parent.parent/'classical_lane_baseline.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
out=p/'geometry_sweep'
out.mkdir(exist_ok=True)
configs=[
 ('default','.43,.63,.57,.63,.91,.95,.09,.95',20,100,.08),
 ('wide_gradient','.43,.63,.57,.63,.91,.95,.09,.95',15,255,.08),
 ('camera_roi','.44,.64,.56,.64,.80,.94,.20,.94',20,100,.08),
 ('camera_roi_gradient','.44,.64,.56,.64,.80,.94,.20,.94',15,255,.08),
 ('camera_roi_wider_windows','.44,.64,.56,.64,.80,.94,.20,.94',20,100,.12)]
rows=[]
for name in ['challenge_video','harder_challenge_video','udacity_project_video']:
    cap=cv2.VideoCapture(str(p/(name+'.mp4')))
    assert cap.isOpened()
    n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # Fixed development and later evaluation partitions, same configurations.
    ids=np.r_[np.linspace(0,n//3-1,24,dtype=int),np.linspace(n//3,n-1,48,dtype=int)]
    scores=np.zeros((len(configs),2),int)
    gallery=[]
    for j,i in enumerate(ids):
        cap.set(cv2.CAP_PROP_POS_FRAMES,int(i))
        ok,f=cap.read()
        assert ok
        panel=[]
        for k,(lab,roi,lo,hi,margin) in enumerate(configs):
            args=argparse.Namespace(src=m.parse_quad(roi),grad_min=lo,grad_max=hi,sat_min=170,margin=margin,approx_meters=False)
            im,valid=m.lane_frame(f,args)
            scores[k,int(j>=24)]+=int(valid)
            if j in [0,8,16,23,24,32,40,48,56,64,71]:
                t=cv2.resize(im,(384,270),interpolation=cv2.INTER_AREA)
                cv2.rectangle(t,(0,245),(384,270),(0,0,0),-1)
                cv2.putText(t,f'{lab} | {i}',(4,263),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv2.LINE_AA)
                panel.append(t)
        if panel:gallery.append(np.hstack(panel))
    cap.release()
    for k,(lab,*_) in enumerate(configs):
        rows.append([name,lab,*scores[k],24,48])
        print(name,lab,f'dev={scores[k,0]}/24 later={scores[k,1]}/48',flush=True)
    assert cv2.imwrite(str(out/(name+'_grid.jpg')),np.vstack(gallery))
with (out/'acceptance.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['video','config','dev_accept','later_accept','dev_n','later_n']);w.writerows(rows)
print('Heuristic acceptance only; images from clips already used for exploratory testing.',flush=True)
