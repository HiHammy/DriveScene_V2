from pathlib import Path
import shutil,hashlib,subprocess,csv
R=Path('/home/michael/DriveScene-phase6');P=R/'src/v2/phase6_review_camera_draft.py';t=P.read_text()
t=t.replace("O=V/'phase6_review_draft'","O=V/'phase6_review_draft_v2'")
t=t.replace("cv2.arrowedLine(im,tuple(map(int,a)),tuple(map(int,b)),c,2,cv2.LINE_AA,tipLength=.25)","ok,p1,p2=cv2.clipLine((997,105,406,636),tuple(map(int,a)),tuple(map(int,b)));\n if ok:cv2.arrowedLine(im,p1,p2,c,2,cv2.LINE_AA,tipLength=.25)")
t=t.replace("x0,y0=1200,740;sc=8.1","x0,y0=1200,740;sc=7.9")
t=t.replace("f'ID {p[\"id\"]}: {np.linalg.norm(v):.1f} m/s'","f'#{p[\"id\"]}'")
t=t.replace("q=rot.T@(np.array([float(a['raw_surface_x']),float(a['raw_surface_y']),float(a['raw_surface_z'])])-ep)","q=Q.T@(np.array([float(a['raw_surface_x']),float(a['raw_surface_y'])])-ep[:2])")
t=t.replace("txt(panel,'World velocity in ego-aligned axes',980,70,.54);txt(panel,'Cyan = HGB; amber = reference',980,91,.46)","txt(panel,'World velocity in yaw-aligned axes',980,69,.54);txt(panel,'Cyan = HGB; amber = reference',980,87,.46)")
t=t.replace("Largest labeled errors in this frame (m/s):","Largest labeled errors in this frame (world XY, m/s):")
P.write_text(t)
subprocess.run(['/home/michael/DriveScene/.venv-phase2/bin/python','-u',str(P)],check=True)
O=R/'results/v2/phase6_review_draft_v2';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase6_Review_Draft');assert not W.exists()
shutil.copytree(O,W)
rows=[]
for p in sorted(O.rglob('*')):
 if p.is_file():
  h=hashlib.sha256(p.read_bytes()).hexdigest();rel=p.relative_to(O);assert h==hashlib.sha256((W/rel).read_bytes()).hexdigest();rows.append(dict(path=str(rel),bytes=p.stat().st_size,sha256=h))
with (W/'draft_inventory.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
shutil.copy2(W/'draft_inventory.csv',O/'draft_inventory.csv')
print('DRAFT MIRROR',len(rows),'files',sum(r['bytes'] for r in rows),'bytes. No PDF.')
