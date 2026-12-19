from pathlib import Path
import shutil,subprocess,json
from PIL import Image
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit')
R=Path('/home/michael/DriveScene-phase9');P=R/'docs/V2/phase11_early_phase_evidence';P.mkdir(exist_ok=True)
paths=[]
for f in (B/'11B_early_phases').iterdir():
 if f.suffix=='.png':
  with Image.open(f) as im:im.verify()
 if f.suffix in ('.csv','.json','.png'):
  q=P/f.name;shutil.copy2(f,q);paths.append(str(q.relative_to(R)))
p=R/'src/v2/phase11_D_early_phase_audit.py';shutil.copy2(B/p.name,p);paths.append(str(p.relative_to(R)))
q=P/'README.md';q.write_text("""# Early phase descriptive audit
Phase 1: recovered checkpoint development lane ledger (1,000 images). Pixel-count identities and aggregate IoU independently matched. 8 images with annotated lane pixels and no overlap, 23 with predicted lane pixels and absent annotation; neither category proves a physical road perception failure without visual review. Phase 2: two original frozen holdout scenes, 81 frames; reconstructed weighted and macro depth-bin MAE exactly. Internal validation calibration comparisons are separate from holdout. No IID LiDAR confidence claim, significance, new training, or independent holdout. Range-dependent regression retained (40–60 m MAE increased). Raw archive sources are hashed in CSV. These descriptive records extend, but do not supersede, the paired Phase 3–8 audit. Phase 9 and Phase 10 integration are outstanding.
""");paths.append(str(q.relative_to(R)))
subprocess.run(['git','-C',str(R),'add','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Phase 11 early lane and depth archival evidence review','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'status','--short'],check=True)
