from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,json,hashlib
R=Path('/home/michael/DriveScene-V2-Organized'); V=Path('/home/michael/DriveScene-phase4/results/v2'); S=Path('/home/michael/datasets/nuscenes_trainval')
p=R/'docs/phases/phase-04/visuals/walkthroughs'; dest=p/'identity-switch';dest.mkdir(exist_ok=True)
I=V/'phase4_iteration3_final_holdout_cache';T=V/'phase4_iteration3_final_holdout'
rows=lambda f:list(csv.DictReader(f.open()))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
frs=rows(I/'frames.csv');refs=rows(I/'references.csv');evs=rows(T/'gmc_appearance_raw_events.csv');tracks=rows(T/'gmc_appearance_raw_tracks.csv')
sc='scene-0806';ref='6ffa8851de09401f97a475f9d687ec36'
def draw_box(d,r,color,label=None):
 xy=tuple(round(float(r[k])) for k in ('x1','y1','x2','y2'));d.rectangle(xy,outline=color,width=6)
 if label:
  f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26);x,y=xy[:2];y=max(0,y-36);d.rectangle((x,y,x+96,y+34),fill=(20,25,30));d.text((x+4,y+1),label,font=f,fill=color)
records=[]; assets=[]
for j,fr in enumerate((9,10,11),1):
 row=next(r for r in evs if r['scene']==sc and int(r['frame'])==fr and r['reference_id']==ref)
 assert int(row['id_switch'])==1
 tid=row['track_id']
 frame=next(r for r in frs if r['scene']==sc and int(r['frame'])==fr);raw=S/frame['image'];assert sha(raw)==frame['sha256']
 target=next(r for r in refs if r['scene']==sc and int(r['frame'])==fr and r['instance_id']==ref)
 tr=next(r for r in tracks if r['scene']==sc and int(r['frame'])==fr and r['track_id']==tid)
 im=Image.open(raw).convert('RGB');d=ImageDraw.Draw(im);draw_box(d,target,(80,145,180));draw_box(d,tr,(110,210,75),'ID '+tid)
 out=dest/f'{j:02d}-frame-{fr}.jpg';im.save(out,quality=92,subsampling=0,optimize=True)
 records.append(dict(frame=fr,track_id=tid,iou=float(row['iou']),id_switch=int(row['id_switch']),reference_id=ref))
 assets.append({'file':str(out.relative_to(p)),'output_sha256':sha(out),'sources':[{'filename':x.name,'sha256':sha(x)} for x in [raw,I/'references.csv',T/'gmc_appearance_raw_tracks.csv',T/'gmc_appearance_raw_events.csv']]})
manifest=json.loads((p/'manifest.json').read_text());manifest['identity_switch']={'scene':sc,'events':records,'assets':assets};(p/'manifest.json').write_text(json.dumps(manifest,indent=2))
md=R/'docs/phases/phase-04/gallery/identity-switch.md'
t='# Phase 4 — What an identity switch looks like\n\n[Back to gallery](../Visuals.md)\n\nThese are three consecutive frames of the same reference actor in scene 0806. The projected reference box is blue, the DS-Track-A output is green. The output keeps detecting the vehicle, but reassigns its ID. The archived matching records mark these events as identity switches. Detection and association are separate problems.\n\n'
for j,r in enumerate(records,1):
 fn=f'../visuals/walkthroughs/identity-switch/{j:02d}-frame-{r["frame"]}.jpg'
 t+=f'### Frame {r["frame"]} — ID {r["track_id"]}\n\nSame annotated vehicle; box overlap is {r["iou"]:.1%}.\n\n[![Track ID {r["track_id"]}]({fn})]({fn})\n\n'
md.write_text(t)
p=R/'docs/phases/phase-04/Visuals.md';t=p.read_text();t=t.replace('## 2. Compare three trackers on the same camera frame','## What an identity failure looks like\n\nEven in this higher-scoring scene, a different annotated vehicle was assigned IDs **5 → 3 → 1** in frames 9–11. The bounding boxes remain close to the car, but its identity changes. This is exactly why looking at a single detection image cannot tell us whether tracking succeeded.\n\n[See the three full-size frames of the verified identity switch](gallery/identity-switch.md).\n\n## 2. Compare three trackers on the same camera frame',1);p.write_text(t)
print(records)
# Update landing previews and inventory.
p=R/'VISUALS.md';t=p.read_text().replace('Representative **archived research outputs**, not new experiments or evidence of road readiness. Better and worse cases are retained.','Representative **archived research outputs and verified viewing copies**, not new benchmark experiments or evidence of road readiness. The featured walkthroughs explain how to read individual images; the existing archived collections remain accessible. Phase 1 now includes 15 selectable examples with separately replayed model outputs. Better and worse cases are retained.').replace('Figures in collections','Archived collection figures').replace('docs/phases/phase-01/visuals/01-higher-performing-measured-segmentation.jpg','docs/phases/phase-01/visuals/selection/case-1-0/04-prediction-overlay.jpg').replace('docs/phases/phase-04/visuals/01-better-tracking.jpg','docs/phases/phase-04/visuals/walkthroughs/timeline/01-frame-6.jpg')
p.write_text(t)
p=R/'ARTIFACT_INVENTORY.md';t=p.read_text();t+='\n## Gallery readability update\n\nThe original archived image collection counts above are unchanged. Additional display copies include 15 Phase 1 candidates (75 individual panels) regenerated from the recovered frozen checkpoint, 50 Phase 3–5 walkthrough assets separated or reconstructed from saved image/measurement evidence, and three Phase 8 region graph crops. All 15 archived lane IoUs were reproduced exactly; these are viewing copies and selected numerical replays, not a new benchmark. See the phase galleries for per-source manifests. No raw datasets, model checkpoints or full local archives were added.\n';p.write_text(t)
shutil=None
