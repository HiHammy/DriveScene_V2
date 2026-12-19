from pathlib import Path
import csv,json,hashlib,shutil,os
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFont
R=Path.home()/'DriveScene-phase9'
P=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Preparation')
W=P.parent/'DriveScene_Phase9_Evidence'/'9A'
W.mkdir(parents=True,exist_ok=True)
O=R/'results/v2/phase9_A';O.mkdir(parents=True,exist_ok=True)
D=R/'docs/V2/phase9_A_evidence';D.mkdir(exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def js(p):return json.loads(p.read_text())
offline=js(P/'phase9_A_offline_transform_summary.json')
assert offline['all_pass'] and sha(P/'phase9_A_offline_transform_audit.csv')==offline['sha256_csv']
for n in ['phase9_A_rgb_audit','phase9_A_dual_audit']:
    src=P/n;summary=js(src/'summary.json');assert summary['status']=='PASS'
    for rel,h in summary['sha256'].items():assert sha(src/rel)==h,(n,rel)
    shutil.copytree(src,O/n,dirs_exist_ok=True)
    shutil.copytree(src,W/n,dirs_exist_ok=True)
    for rel,h in summary['sha256'].items():assert sha(W/n/rel)==sha(O/n/rel)==h
rgb=js(O/'phase9_A_rgb_audit/summary.json');dual=js(O/'phase9_A_dual_audit/summary.json')
for n in ['phase9_A_offline_transform_audit.csv','phase9_A_offline_transform_summary.json','carla_install_manifest.json','carla_install_smoke_report_attempt1.json','carla_install_smoke_report_attempt2.json','phase9_A_live_attempt1_crash.xml','DefaultEngine.original.ini','phase9_proposal.md','phase9_carla_geometry.py','phase9_A_offline_transform_audit.py','phase9_A_live_audit.py','phase9_A_rgb_audit.py','phase9_A_dual_audit.py','carla_client_probe.py','carla_rpc_probe_valid.py']:
    src=P/n
    if src.exists():
        shutil.copy2(src,O/n);shutil.copy2(src,W/n);assert sha(src)==sha(O/n)==sha(W/n)
for n in ['phase9_carla_geometry.py','phase9_A_offline_transform_audit.py','phase9_A_live_audit.py','phase9_A_rgb_audit.py','phase9_A_dual_audit.py']:
    shutil.copy2(P/n,R/'src/v2'/n)
# Create a visual derived directly from the original paired camera feeds. PNGs remain unchanged.
src=O/'phase9_A_dual_audit';files=sorted((src/'rgb').glob('*.png'))
assert len(files)==20 and len(list((src/'depth').glob('*.png')))==20
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold_path='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font=ImageFont.truetype(font_path,23);small=ImageFont.truetype(font_path,17);bold=ImageFont.truetype(bold_path,27)
colors=np.array([[68,1,84],[59,82,139],[33,145,140],[94,201,98],[253,231,37]],float)
def visual(f):
    rgb=Image.open(f).convert('RGB')
    a=np.array(Image.open(src/'depth'/f.name).convert('RGB')).astype(np.uint32)
    z=1000.*(a[:,:,0]+256*a[:,:,1]+65536*a[:,:,2])/(256**3-1)
    t=np.clip(np.log1p(z)/np.log1p(1000),0,1)
    color=np.stack([np.interp(t,np.linspace(0,1,len(colors)),colors[:,i]) for i in range(3)],-1).astype(np.uint8)
    depth=Image.fromarray(color)
    canvas=Image.new('RGB',(1640,570),(19,25,34));d=ImageDraw.Draw(canvas)
    d.text((20,14),f'CARLA 0.9.16 | Phase 9A synchronized sensors | frame {f.stem}',font=bold,fill='white')
    d.text((20,52),'Actual simulator RGB',font=font,fill='white')
    d.text((840,52),'Simulator reference depth (not model prediction)',font=font,fill='white')
    canvas.paste(rgb.resize((800,450)),(20,84));canvas.paste(depth.resize((800,450)),(840,84))
    # Draw an explicit principal point on the RGB panel, not a detection.
    x,y=20+400,84+225;d.line((x-13,y,x+13,y),fill='#00ffff',width=3);d.line((x,y-13,x,y+13),fill='#00ffff',width=3)
    d.text((22,540),'Cyan cross: camera principal point (800, 450 px)',font=small,fill='white')
    d.text((840,540),'Log depth color scale: purple = near, yellow = far (0–1000 m)',font=small,fill='white')
    return canvas
vis=O/'phase9_A_actual_rgb_reference_depth.png';visual(files[len(files)//2]).save(vis)
def make_video(path,size,iterate):
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),10.,size)
    assert writer.isOpened(),path
    for x in iterate:writer.write(x)
    writer.release()
    cap=cv2.VideoCapture(str(path));assert cap.isOpened()
    count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));fps=cap.get(cv2.CAP_PROP_FPS)
    ok,frame=cap.read();cap.release();assert count==20 and ok and abs(fps-10)<1e-3,(path,count,fps)
make_video(O/'phase9_A_actual_rgb.mp4',(1600,900),(cv2.imread(str(f)) for f in files))
make_video(O/'phase9_A_rgb_reference_depth_comparison.mp4',(1640,570),(cv2.cvtColor(np.asarray(visual(f)),cv2.COLOR_RGB2BGR) for f in files))
for f in [vis,O/'phase9_A_actual_rgb.mp4',O/'phase9_A_rgb_reference_depth_comparison.mp4']:
    shutil.copy2(f,W/f.name);assert sha(f)==sha(W/f.name)
report={'phase':'9A','status':'PASS for simulator startup + offline coordinate math + stationary live RGB/reference-depth readiness; 9B not started','offline_gates':offline['gates'],'rgb_gates':rgb['gates'],'dual_gates':dual['gates'],'offline_transform_cases':offline['transform_cases'],'offline_points':offline['points'],'offline_max_world_error_m':offline['metrics']['world_error_m']['max'],'offline_max_projection_error_px':offline['metrics']['pixel_error_px']['max'],'rgb_pairs':rgb['pair_count'],'rgb_depth_pairs':dual['pair_count'],'resolution':dual['image_size'],'rgb_depth_max_timestamp_difference_s':dual['max_timestamp_error_s'],'rgb_depth_max_pose_difference':dual['max_rgb_depth_pose_error'],'max_camera_mount_matrix_error':dual['max_camera_mount_error'],'camera_period_s':dual['camera_period_s'],'physics_step_s':dual['simulation_step_s'],'map':dual['map'],'server_client_version':'0.9.16','native_install':r'C:\Users\Michael\CARLA_0.9.16','python_client':r'C:\Users\Michael\CARLA-client-bundled-3.12\python.exe','archive':'Windows and WSL locally hash-verified; not an independent off-device backup.','config_change':'CARLA local DefaultEngine.ini GameDefaultMap and ServerDefaultMap changed to Town01_Opt; original preserved. Low graphics, native windowed, fresh bundled Python 3.12 connection following ready RPC.','limitations':'Stationary development smoke, no DriveScene inference or detector accuracy claims; Town10HD offscreen dual capture crashed with access violation, causation not isolated; not validated for high-density traffic/weather or other maps. RGB/Depth output 1600x900 not proof of throughput; tick-only timing excludes file I/O and startup. No physical-driving safety claim.','camera_assets':'60 original raw PNGs (20 low-resolution RGB + 20 full-resolution RGB + 20 matching encoded depth), sensor poses and timestamps, two 2-second 10-fps review MP4s and paired calibration still.'}
for path in [O/'phase9_A_checkpoint.json',W/'phase9_A_checkpoint.json',D/'phase9_A_checkpoint.json']:
    path.write_text(json.dumps(report,indent=2)+'\n')
for n in ['phase9_A_offline_transform_summary.json']:
    shutil.copy2(O/n,D/n)
for n in ['phase9_A_rgb_audit','phase9_A_dual_audit']:
    shutil.copy2(O/n/'summary.json',D/(n+'_summary.json'))
# Record current success in original install manifest without erasing failures.
manifest=js(P/'carla_install_manifest.json');manifest['smoke_test_status']='PASS';manifest['live_audit_report_file']='phase9_A_dual_audit/summary.json';manifest['readiness']='Fresh bundled 3.12.10 client and server match, 1600x900 RGB+depth synchronized; start Town01_Opt from modified local default config.'
for path in [P/'carla_install_manifest.json',O/'carla_install_manifest.json',W/'carla_install_manifest.json']:
    path.write_text(json.dumps(manifest,indent=2)+'\n')
# Full path-indexed evidence inventory, excluding self.
files=sorted(f for f in W.rglob('*') if f.is_file() and f.name!='inventory.csv')
rows=[]
for f in files:
    rel=f.relative_to(W);other=O/rel
    assert other.exists() and sha(other)==sha(f),rel
    rows.append({'path':rel.as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)})
for path in [O/'inventory.csv',W/'inventory.csv',D/'inventory.csv']:
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['path','bytes','sha256']);writer.writeheader();writer.writerows(rows)
log=R/'docs/V2/phase9_project_log.md'
log.write_text("""# Phase 9 project log — 9A readiness
2026-12-16 (America/Chicago): User authorized Phase 9A. Created separate phase9-work worktree at Phase8 closure f690a0c. Official CARLA 0.9.16 Windows package installed, zip CRC validated and local SHA recorded; 3.11 client installed isolated, exact packaged cp312 client extracted into separate portable 3.12.10 Python, no earlier environment altered. Initial startup clients timed out; raw valid version RPC and fresh bundled client verified 0.9.16 handshake. Default large Town10HD_Opt offscreen RGB/depth attempt crashed (EXCEPTION_ACCESS_VIOLATION); no categorical cause claim. Original config preserved, changed only CARLA local default GameDefaultMap and ServerDefaultMap to Town01_Opt. Reopened native low-quality windowed server with fresh clients after readiness. Both stationary live audits passed, full-resolution RGB and evaluator-only depth 20 exact timestamp-matched pairs. Offline coordinate transform cross-check 15,360 points all five gates passed. No Phase 9B, dataset generation, learned inference, training, holdout or PDF started. Phase8 worktree unchanged. See phase9_A_evidence; all files mirrored locally under Windows Downloads/DriveScene_Phase9_Evidence/9A and WSL results/v2/phase9_A; independent off-device backup not established. Phase9 draft remains proposed for user review; preserve source footage and logs.
""")
print('ARCHIVE VERIFIED',len(rows),'files',sum(x['bytes'] for x in rows),'bytes',flush=True)
print(json.dumps(report,indent=2),flush=True)
