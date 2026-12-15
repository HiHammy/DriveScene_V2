from pathlib import Path
import shutil,hashlib,csv,subprocess,json,collections,zipfile,os
HOME=Path('/home/michael')
ROOT=HOME/'DriveScene-phase3'
DEST=Path('/mnt/c/Users/Michael/Downloads/DriveScene_V2_Raw_Evidence')
DEST.mkdir(exist_ok=True)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
rows=[]
def add(source,rel,group):
 dest=DEST/rel
 dest.parent.mkdir(parents=True,exist_ok=True)
 sha=digest(source)
 if dest.exists():
  if digest(dest)!=sha:raise RuntimeError(f'Existing archival copy differs: {dest}')
 else:
  shutil.copy2(source,dest)
  assert digest(dest)==sha,source
 rows.append((group,str(rel),str(source),source.stat().st_size,sha))
def tree(source,rel,group,exclude=()):
 if not source.exists():return
 for p in sorted(source.rglob('*')):
  if p.is_file() and not any(k in p.relative_to(source).parts for k in exclude) and '__pycache__' not in p.parts:
   add(p,rel/p.relative_to(source),group)
for name in ('DriveScene','DriveScene-phase3','DriveScene-phase3-audit'):
 r=HOME/name
 for sub in ['results/v2','data/manifests','models/v2','docs/V2','src/v2','configs']:
  tree(r/sub,Path('01_original_project_files')/name/sub,name,('phase3_review_graphics','phase3_study_guide_qa'))
 # Also preserve explicitly available detector weights and other V1 models used downstream.
 for p in sorted((r/'models').glob('*')):
  if p.is_file() and p.suffix in ('.pt','.pth','.onnx'):add(p,Path('01_original_project_files')/name/'models'/p.name,name)
 print(name,'archived',len(rows),'files so far',flush=True)
classical=Path('/mnt/c/Users/Michael/Downloads/ClassicalLane_Test_20261214')
tree(classical,Path('02_classical_lane_exploration'),'classical')
# Preserve original nuScenes metadata needed for coordinate transforms and annotation reproduction.
for root,sub in [(HOME/'datasets/nuscenes','v1.0-mini'),(HOME/'datasets/nuscenes_trainval','v1.0-trainval')]:
 tree(root/sub,Path('03_source_dataset_metadata')/root.name/sub,'dataset_metadata')
print('metadata and classical archived',len(rows),flush=True)
with (DEST/'original_file_inventory.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['group','archive_path','original_path','bytes','sha256']);w.writerows(rows)
summary={}
for g in sorted({r[0] for r in rows}):
 a=[r for r in rows if r[0]==g];summary[g]={'files':len(a),'bytes':sum(r[3] for r in a),'extensions':dict(collections.Counter(Path(r[1]).suffix for r in a))}
dataset_roots=[HOME/'DriveScene/data/bdd100k_source',HOME/'datasets/nuscenes',HOME/'datasets/nuscenes_trainval']
datasets=[]
for p in dataset_roots:
 c=collections.Counter();n=0
 for x in p.rglob('*'):
  if x.is_file():c[x.suffix.lower()]+=1;n+=x.stat().st_size
 datasets.append({'path':str(p),'files':sum(c.values()),'bytes':n,'extensions':dict(c),'note':'Original source dataset retained in place; full sensor/image dataset not duplicated into this archive.'})
 print('dataset inventory',p,sum(c.values()),round(n/1e9,2),'GB',flush=True)
git={}
for name in ('DriveScene','DriveScene-phase3','DriveScene-phase3-audit'):
 r=HOME/name
 git[name]=subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip()
meta={'groups':summary,'total_files':len(rows),'total_bytes':sum(r[3] for r in rows),'dataset_roots':datasets,'source_git_heads':git,'limits':['Missing historical SegFormer checkpoint and original full training/evaluation files were not recovered by this archive.','Original full sensor and BDD image/label datasets remain at their existing paths; source metadata and split manifests are copied.','This is a local archive on the same computer, not an independent off-device backup.','Original source files have not been moved, deleted, reformatted or modified.','File copies checked by SHA256; no claim that all historical outputs ever produced survive.']}
(DEST/'archive_summary.json').write_text(json.dumps(meta,indent=2)+'\n')
print(json.dumps(meta,indent=2),flush=True)
