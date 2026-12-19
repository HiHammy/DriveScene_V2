import os,sys,csv,math,hashlib,json,statistics
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
import torch,numpy as np
from PIL import Image
W=Path('/home/michael/DriveScene-phase3'); R=Path('/home/michael/DriveScene-V2-Organized'); H=Path('/mnt/c/Users/Michael/DriveScene_V2_Handoff')
sys.path.insert(0,str(W/'src/v2'))
from evaluate_segformer_b2 import DriveSceneSegFormerB2,V2LaneSegmentationDataset,lane_iou_for_image,CLASS_COLORS
cp=Path('/home/michael/DriveScene/models/v2/segformer_b2_8k_recovered_20261214_best.pt')
mf=W/'data/manifests/v2/bdd100k_lane_split.csv'
metric=W/'results/v2/segformer_b2_8k_recovery_verified_dev/per_image_lane_iou.csv'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dev=[r for r in csv.DictReader(mf.open()) if r['split']=='dev']
rows=[]
for r in csv.DictReader(metric.open()):
 i=int(r['dataset_index']);assert dev[i]['sample_id']==r['sample_id']
 v=float(r['lane_iou'])
 if math.isfinite(v) and int(r['ground_truth_lane_pixels'])>=100:
  rows.append(dict(r,score=v,index=i,**{k:dev[i][k] for k in ('timeofday','scene','weather')}))
mid=statistics.median(r['score'] for r in rows)
night=[r for r in rows if r['timeofday']=='night'];day=[r for r in rows if r['timeofday']=='daytime']
groups=[('strong-night',sorted(night,key=lambda r:(-r['score'],r['sample_id']))[:5]),('mixed-day',sorted(day,key=lambda r:(abs(r['score']-mid),r['sample_id']))[:5]),('weak-night',sorted([r for r in night if int(r['predicted_lane_pixels'])>0],key=lambda r:(r['score'],-int(r['ground_truth_lane_pixels']),r['sample_id']))[:5])]
assert all(len(a)==5 for _,a in groups)
print('Median on labeled-support selection pool:',mid)
for g, rs in groups:
 print(g,[(r['sample_id'],round(r['score'],4),r['ground_truth_lane_pixels']) for r in rs])
print('Loading recovered checkpoint...',flush=True)
checkpoint=torch.load(cp,map_location='cpu',weights_only=False)
size=tuple(checkpoint.get('image_size',(288,512)))
ds=V2LaneSegmentationDataset(manifest_path=mf,split='dev',image_size=size,lane_width=6)
device='cuda' if torch.cuda.is_available() else 'cpu'
print('device',device,'model size',size,flush=True)
model=DriveSceneSegFormerB2();model.load_state_dict(checkpoint['model_state_dict'],strict=True);model.to(device).eval()
base=H/'phase1_reworked_assets';base.mkdir(exist_ok=True)
records=[]
def save_img(arr,path):
 if path.suffix=='.jpg':arr.save(path,quality=92,subsampling=0,optimize=True)
 else:arr.save(path,optimize=True)
with torch.inference_mode():
 for gi,(g,rs) in enumerate(groups,1):
  for j,r in enumerate(rs):
   cid=f'{gi}.{j}'; root=base/f'case-{gi}-{j}';root.mkdir(exist_ok=True)
   i=r['index']; item=ds[i]; assert item['sample_id']==r['sample_id']
   pred=torch.argmax(model(item['image'].unsqueeze(0).to(device)),dim=1)[0].cpu()
   gt=item['mask']; calc=lane_iou_for_image(gt,pred)
   raw_path=W/dev[i]['image_path'];label_path=W/dev[i]['label_path']
   raw=Image.open(raw_path).convert('RGB'); wh=raw.size
   a=np.asarray(Image.fromarray(gt.numpy().astype('uint8')).resize(wh,Image.Resampling.NEAREST))
   b=np.asarray(Image.fromarray(pred.numpy().astype('uint8')).resize(wh,Image.Resampling.NEAREST))
   rawarr=np.asarray(raw,dtype=np.float32)
   ov=rawarr.copy();fg=b!=0;ov[fg]=.55*ov[fg]+.45*CLASS_COLORS[b[fg]]
   comp=(rawarr*.45).astype('uint8'); al=a==3;bl=b==3
   comp[al&bl]=[255,255,0];comp[al&~bl]=[255,0,0];comp[~al&bl]=[0,255,255]
   panels={'01-original.jpg':raw,'02-ground-truth.png':Image.fromarray(CLASS_COLORS[a]),'03-prediction.png':Image.fromarray(CLASS_COLORS[b]),'04-prediction-overlay.jpg':Image.fromarray(ov.astype('uint8')),'05-lane-overlap.jpg':Image.fromarray(comp)}
   for k,img in panels.items():save_img(img,root/k)
   rec={'case':cid,'group':g,'sample_id':r['sample_id'],'dataset_index':i,'timeofday':r['timeofday'],'scene':r['scene'],'weather':r['weather'],'archived_lane_iou':r['score'],'replayed_lane_iou':calc['lane_iou'],'archived_ground_truth_lane_pixels':int(r['ground_truth_lane_pixels']),'archived_predicted_lane_pixels':int(r['predicted_lane_pixels']),'replayed_lane_intersection_pixels':calc['lane_intersection_pixels'],'replayed_lane_union_pixels':calc['lane_union_pixels'],'replayed_ground_truth_lane_pixels':calc['ground_truth_lane_pixels'],'replayed_predicted_lane_pixels':calc['predicted_lane_pixels'],'raw_width':wh[0],'raw_height':wh[1],'model_width':size[1],'model_height':size[0],'source_image_sha256':sha(raw_path),'label_sha256':sha(label_path),'checkpoint_sha256':sha(cp),'archive_per_image_sha256':sha(metric),'files':{k:sha(root/k) for k in panels}}
   records.append(rec); print(cid,r['sample_id'],r['score'],calc['lane_iou'],'delta',calc['lane_iou']-r['score'],flush=True)
(base/'candidate_manifest.json').write_text(json.dumps({'eligibility':'at least 100 archived labeled lane pixels; weak-night additionally has nonzero predicted lane pixels; strong-night top five night, mixed-day nearest overall eligible median daytime, weak-night lowest IoU night with labeled and predicted support; ties prefer larger target support in weak group','eligible_median_lane_iou':mid,'checkpoint_file':cp.name,'archive_metrics_file':metric.name,'device':device,'cases':records},indent=2))
print('DONE',len(records),'cases, max absolute delta',max(abs(r['replayed_lane_iou']-r['archived_lane_iou']) for r in records))
