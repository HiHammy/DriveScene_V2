from pathlib import Path
import csv,json,collections,hashlib,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=Path('/home/michael/DriveScene-V2-Organized');D=Path('/mnt/c/Users/Michael/Downloads');H=D.parent/'DriveScene_V2_Handoff';S=Path('/home/michael/datasets/nuscenes_trainval')
fontdir=Path('/usr/share/fonts/truetype/dejavu')
def font(size,bold=False):return ImageFont.truetype(str(fontdir/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
def rows(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
root=H/'gallery_reworked_assets';root.mkdir(exist_ok=True)
rec=[]
def save(im,out,source,description,crop=None):
 out.parent.mkdir(parents=True,exist_ok=True)
 if out.suffix=='.jpg':im.convert('RGB').save(out,quality=92,subsampling=0,optimize=True)
 else:im.save(out,optimize=True)
 entry={'file':str(out.relative_to(root)),'description':description,'output_sha256':sha(out),'source':[{'file':str(p.name),'sha256':sha(p)} for p in source]}
 if crop:entry['crop']=crop
 rec.append(entry)
def box(draw,xy,color,width=5,label=None):
 x1,y1,x2,y2=map(lambda x:round(float(x)),xy);draw.rectangle((x1,y1,x2,y2),outline=color,width=width)
 if label:
  f=font(24,True);l,b,r,t=draw.textbbox((0,0),label,font=f);ww=r-l+12;hh=t-b+10;xx=max(0,min(x1,1600-ww));yy=max(0,y1-hh-2)
  draw.rectangle((xx,yy,xx+ww,yy+hh),fill=(20,25,30));draw.text((xx+5,yy+2),label,font=f,fill=color)
# Phase 3: split exactly at original renderer panel boundaries.
src3=D/'DriveScene_Phase3_Review_Graphics/03_original_measured_examples'
for i,fn in enumerate(['scene-1073_020_typical_occupied_recall.jpg','scene-0274_020_near_false_free.jpg','scene-0927_020_low_occupied_recall.jpg'],1):
 src=src3/fn;im=Image.open(src).convert('RGB');assert im.size==(1600,890)
 dst=root/f'phase-03/case-{i}'
 names=[('01-camera-yolo.jpg',(12,130,652,350),'Camera and YOLO detections'),('02-segformer.jpg',(12,382,652,602),'Road and lane segmentation'),('03-depth.jpg',(12,634,652,854),'Metric depth, fixed 0-80m color scale'),('04-candidate.png',(675,100,973,780),'Candidate map'),('05-reference.png',(980,100,1278,780),'Sparse reference'),('06-misses.png',(1285,100,1583,780),'Occupied-reference misses')]
 # map labels drawn by original renderer at y100-130; retain original axes.
 for name,rect,label in names:save(im.crop(rect),dst/name,[src],label,rect)
 # Lay out just the three related maps; preserve exact original axes and pixels.
 maps=[im.crop((x,130,x+298,780)) for x in (675,980,1285)]
 titles=['1. Predicted map','2. Reference map','3. Missed occupied cells']
 plate=Image.new('RGB',(1000,726),(24,29,35));dr=ImageDraw.Draw(plate)
 for j,m in enumerate(maps):
  x=14+j*332
  dr.text((x,14),titles[j],font=font(20,True),fill='white');plate.paste(m,(x,56))
 save(plate,dst/'07-map-comparison.png',[src],'Three map crops grouped side by side, original data unchanged')
# Phase 4: render full-resolution annotation and tracking boxes from frozen rows.
V=Path('/home/michael/DriveScene-phase4/results/v2')
I=V/'phase4_iteration3_final_holdout_cache';T=V/'phase4_iteration3_final_holdout';B=V/'phase4_iteration3_final_baselines'
frs=rows(I/'frames.csv');refs=rows(I/'references.csv');evs=rows(T/'gmc_appearance_raw_events.csv')
def group(rs):
 dic=collections.defaultdict(list)
 for r in rs:dic[r['scene'],int(r['frame'])].append(r)
 return dic
refg=group(refs)
variants=[('ds-track-c',T/'classical_filtered_tracks.csv'),('bot-sort',B/'botsort_resnet_gmc_tracks.csv'),('ds-track-a',T/'gmc_appearance_raw_tracks.csv')]
trackg={name:group(rows(p)) for name,p in variants}
frameg={(f['scene'],int(f['frame'])):f for f in frs}
def rawframe(sc,fr):
 f=frameg[sc,fr];raw=S/f['image'];assert sha(raw)==f['sha256'];return raw,Image.open(raw).convert('RGB')
def trackframe(sc,fr,variant,out,focus=None):
 raw,im=rawframe(sc,fr);dr=ImageDraw.Draw(im)
 for obj in refg[sc,fr]:
  if obj['status']!='eligible':continue
  if focus and obj['instance_id']!=focus[1]:continue
  box(dr,[obj[k] for k in ('x1','y1','x2','y2')],(80,145,180),5)
 tracked=trackg[variant][sc,fr]
 for obj in tracked:
  if focus and obj['track_id']!=focus[0]:continue
  box(dr,[obj[k] for k in ('x1','y1','x2','y2')],(110,210,75),6 if focus else 4,'ID '+obj['track_id'])
 srcfile=dict(variants)[variant]
 save(im,out,[raw,I/'references.csv',srcfile],f'{sc} frame {fr}; {variant}; dataset reference blue, tracker green; focus={focus}')
for i,sc in enumerate(('scene-0806','scene-0008','scene-1054'),1):
 for variant,_ in variants:trackframe(sc,20,variant,root/f'phase-04/case-{i}'/(variant+'.jpg'))
# Find a reference-matched, persistent DS-Track-A ID across three consecutive frames.
sc='scene-0806';can=[]
for ref in set(r['reference_id'] for r in evs if r['scene']==sc and r['reference_id']):
 matched={int(r['frame']):r for r in evs if r['scene']==sc and r['reference_id']==ref and r['track_id']}
 for a in sorted(matched):
  seq=[matched.get(a+i) for i in range(3)]
  if not all(seq):continue
  if len({r['track_id'] for r in seq})!=1 or any(int(r['id_switch'] or 0) for r in seq):continue
  tid=seq[0]['track_id'];sizes=[]
  for fr in range(a,a+3):
   b=next((r for r in trackg['ds-track-a'][sc,fr] if r['track_id']==tid),None)
   if not b:break
   sizes.append((float(b['x2'])-float(b['x1']))*(float(b['y2'])-float(b['y1'])))
  if len(sizes)==3:can.append((min(sizes),a,tid,ref,[float(r['iou']) for r in seq]))
assert can
area,a,tid,ref,ious=max(can)
for j,fr in enumerate(range(a,a+3),1):trackframe(sc,fr,'ds-track-a',root/'phase-04/timeline'/f'{j:02d}-frame-{fr}.jpg',focus=(tid,ref))
# Cross-view crop is from the exact archived comparison; keep full width per camera.
cross=D/'DriveScene_Phase4_Review_Graphics/03_original_measured_images/phase4_iteration2_cross_view_review/representative_videos/verified_same_scene-0021_0.jpg'
im=Image.open(cross);assert im.size==(1600,490)
for j,(name,x) in enumerate((('front',0),('front-right',800)),1):save(im.crop((x,40,x+800,490)),root/'phase-04/cross-view'/f'{name}.jpg',[cross],'Verified same-actor pair, original global/local ID labels',(x,40,x+800,490))
links=rows(V/'phase4_iteration2_cross_view_learned/links.csv');link=next(l for l in links if l['variant']=='learned_070' and l['accepted']=='1' and l['label']=='1')
print('Phase4 timeline',a,tid,ref,ious,'crossview',link)
# Phase 5: reconstruct exact saved observed and hypothesis layers (no inference).
V5=Path('/home/michael/DriveScene-phase5/results/v2')
def p5(sc,fr,dst,focus=None):
 cache=V5/'phase5_test_cache'/sc/'frames.csv';afr=V5/'phase5_actor_test'/sc/'actors_gap0.csv';grid=V5/'phase5_bev_test'/sc/f'{fr:03d}.npz'
 fs=rows(cache);f=next(z for z in fs if int(z['frame'])==fr);raw=S/f['image'];assert sha(raw)==f['sha256'];im=Image.open(raw).convert('RGB');dr=ImageDraw.Draw(im)
 obs=[z for z in rows(afr) if z['variant']=='learned_selected' and int(z['frame'])==fr]
 for r in obs:
  if r['status']!='observed':continue
  if focus and r['id']!=focus:continue
  box(dr,json.loads(r['last_box']),(60,200,240),6,'ID '+r['id'])
 save(im,dst/'camera.jpg',[raw,afr],'Camera with current observed boxes only'+(f'; focus ID {focus}' if focus else ''))
 with np.load(grid) as z:
  st=z['state'];a=z['observed_actor_point_count'];h=z['hypothesis_point_count'];arr=np.full((*st.shape,3),40,np.uint8);arr[st==1]=(80,160,80);arr[st==2]=(240,160,0);arr[a>0]=(60,200,240);arr[h>0]=(220,80,230)
  pic=Image.fromarray(np.flipud(np.fliplr(arr))).resize((500,800),Image.Resampling.NEAREST)
  canvas=Image.new('RGB',(660,900),(25,30,37));canvas.paste(pic,(85,40));dd=ImageDraw.Draw(canvas)
  for tick in range(0,81,10):
   y=40+800-round(tick*10);dd.line((79,y,85,y), fill='white',width=2);dd.text((12,y-10),f'{tick} m',font=font(17),fill='white')
  for y in range(40,841,50):dd.line((85,y,585,y),fill=(68,68,68),width=1)
  for x in range(85,586,50):dd.line((x,40,x,840),fill=(68,68,68),width=1)
  dd.text((85,9),'View from above — forward distance',font=font(20,True),fill='white');dd.text((85,853),'Left',font=font(18),fill='white');dd.text((305,853),'Ego',font=font(18),fill='white');dd.text((530,853),'Right',font=font(18),fill='white')
  focusrow=next((r for r in obs if r['id']==focus),None)
  if focusrow:
   rr=int(float(focusrow['grid_row']));cc=int(float(focusrow['grid_col']));n,m=st.shape;assert 0<=rr<n and 0<=cc<m
   layer=a if focusrow['status']=='observed' else h
   assert layer[rr,cc]>0,(sc,fr,focus,focusrow['status'],rr,cc)
   x=85+(m-cc-.5)*500/m;y=40+(n-rr-.5)*800/n;col=(60,200,240) if focusrow['status']=='observed' else (220,80,230)
   dd.ellipse((x-17,y-17,x+17,y+17),outline='white',width=3)
   xx=min(500,x+20); yy=max(44,y-24)
   dd.rectangle((xx,yy,xx+72,yy+30),fill=(15,18,22));dd.text((xx+3,yy+3),'ID '+focus,font=font(18,True),fill=col)
  count={'observed_cells':int((a>0).sum()),'hypothesis_cells':int((h>0).sum()),'focus_status':focusrow['status'] if focusrow else None,'focus_age':focusrow['age_s'] if focusrow else None,'reference_status':focusrow['reference_status'] if focusrow else None}
 save(canvas,dst/'bev.png',[grid,afr],'Saved map with original layer colors, distance labels and optional focused ID')
 return count
# The selected natural-gap event has saved observed → hypothesis → observed statuses;
# focus on track 20, not a synthetic hypothetical example.
p5seq=[]
for j,fr in enumerate((28,29,30),1):p5seq.append(dict(frame=fr,**p5('scene-0132',fr,root/'phase-05/timeline'/f'{j:02d}-frame-{fr}',focus='20')))
p5cases=[]
for i,(sc,fr) in enumerate((('scene-1010',22),('scene-0132',36),('scene-0047',15)),1):
 p5cases.append(dict(scene=sc,frame=fr,**p5(sc,fr,root/'phase-05'/f'case-{i}')))
print('Phase5 natural-gap event',p5seq,'cohort frames',p5cases)
(root/'rework_manifest.json').write_text(json.dumps({'phase4_timeline':{'scene':sc if False else 'scene-0806','frames':list(range(a,a+3)),'track_id':tid,'reference_id':ref,'match_ious':ious},'phase4_crossview_link':link,'phase5_timeline':p5seq,'phase5_cases':p5cases,'derived_assets':rec},indent=2))
print('DONE',len(rec),'assets')
