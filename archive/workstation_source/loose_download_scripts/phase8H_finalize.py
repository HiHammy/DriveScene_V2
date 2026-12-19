from pathlib import Path
import pandas as pd,hashlib,shutil,subprocess,json
R=Path.home()/'DriveScene-phase8';O=R/'results/v2/phase8_H_review';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase8_Evidence/8H_review')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for r in pd.read_csv(O/'inventory.csv').itertuples():assert sha(O/r.path)==r.sha256==sha(W/r.path),r.path
doc=R/'docs/V2/phase8_H_review_draft.md';shutil.copy2('/mnt/c/Users/Michael/Downloads/phase8_H_review_draft.md',doc)
shutil.copy2(doc,O/doc.name);shutil.copy2(doc,W/doc.name)
inv=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name!='inventory.csv']
pd.DataFrame(inv).to_csv(O/'inventory.csv',index=False);shutil.copy2(O/'inventory.csv',W/'inventory.csv')
for r in inv:assert sha(W/r['path'])==r['sha256']
compact=R/'docs/V2/phase8_H_evidence';compact.mkdir(exist_ok=True)
for p in [O/'case_selection.csv',O/'inventory.csv',O/'real_scene_videos/video_manifest.csv',O/'real_scene_videos/frame_manifest.csv',O/'real_scene_videos/forecast_row_index.csv',O/'README.md']:shutil.copy2(p,compact/p.name)
with (R/'docs/V2/phase8_project_log.md').open('a') as f:f.write('\n2026-12-16: Phase8H in-chat technical review draft and measured/illustrative assets assembled. Four selected transfer scenes, eight videos (paired camera-only and annotated), 159 byte-identical original camera keyframes, 23 figure PNGs and 12 equation PNGs. Full hashes and Windows mirror verified. See phase8_H_review_draft.md. PDF NOT created; awaiting user review/approval. No Phase9 work.\n')
with (R/'docs/V2/phase8_architecture_plan.md').open('a') as f:f.write('\n8H review draft/assets assembled; PDF and closure await user approval.\n')
subprocess.run(['git','-C',str(R),'add','src/v2/phase8H_review_assets.py','docs/V2/phase8_H_review_draft.md','docs/V2/phase8_H_evidence','docs/V2/phase8_project_log.md','docs/V2/phase8_architecture_plan.md'],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Assemble-Phase8H-review-equations-and-real-scene-video-evidence'],check=True)
subprocess.run(['git','-C',str(R),'push','origin','phase8-work'],check=True)
print('VERIFIED',len(inv),'files',sum(x['bytes'] for x in inv),'bytes; PDF pending')
