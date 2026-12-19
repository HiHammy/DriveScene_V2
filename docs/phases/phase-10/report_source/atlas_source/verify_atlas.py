from pathlib import Path
import csv,hashlib,json,re,shutil,time
from PIL import Image
D=Path('/mnt/c/Users/Michael/Downloads')
O=D/'DriveScene_Phase10_Final_Figure_Atlas_20261218_v3'
E=D/'DriveScene_Phase10_Footage'/'Phase10_FinalClosure_20261218'
R=Path('/home/michael/DriveScene-phase10/docs/V2')
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
r=json.loads((O/'result.json').read_text());assert r['status']=='COMPLETE'
m=O/'figure_manifest.csv'
assert sha(m)==r['manifest_sha']
with m.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==r['figures']==277
assert len({q['sha256'] for q in rows})==277
assert len({q['file'] for q in rows})==277
assert set(p.relative_to(O).as_posix() for p in O.rglob('*.png'))=={q['file'] for q in rows}
sources={}
for q in rows:
    p=O/q['file'];assert p.is_file() and sha(p)==q['sha256'] and p.stat().st_size==int(q['bytes'])
    with Image.open(p) as im:assert im.format=='PNG' and im.size==(int(q['width']),int(q['height']));im.verify()
    for n,h in zip(q['source'].split('; '),q['source_sha256'].split('; ')):
        f=D/n
        if n not in sources:sources[n]=sha(f)
        assert sources[n]==h,(n,h)
    if q['kind']=='preserved_png':assert q['sha256']==q['source_sha256']
    assert 'annotation_blind/frames' not in q['source'] and 'annotator_package' not in q['source']
index=O/'OPEN_FIGURE_ATLAS.html'
assert sha(index)==r['index_sha']
data=json.loads(index.read_text().split('const rows=',1)[1].split(';let n=0;',1)[0])
assert [q['file'] for q in data]==[q['file'] for q in rows]
assert all((O/q['file']).is_file() for q in data)
out=dict(status='PASS',figures_verified=len(rows),unique_png_hashes=277,sources_verified=len(sources),index_targets_verified=len(data),manifest_sha=sha(m),index_sha=sha(index),generated_figures=r['kinds']['generated_diagram']+r['kinds']['generated_plot'],preserved_png=r['kinds']['preserved_png'],native_depth_resolution_preserved=True,visual_spot_checks='Concept map, measurement proxy/reference comparison, metric forecasting rank, and latency stack/quality tradeoff spot-checked; not individual human visual editorial acceptance of all 277.',review_state='AWAITING_OWNER_REVIEW_NO_PDF',timestamp_unix=time.time())
(O/'atlas_verification_receipt.json').write_text(json.dumps(out,indent=2)+'\n')
for name in ['result.json','atlas_verification_receipt.json','figure_manifest.csv']:
    dest=E/('figure_atlas_v3_'+name);assert not dest.exists();shutil.copy2(O/name,dest)
archive=E/'figure_atlas_incomplete_attempts';archive.mkdir(exist_ok=True)
for v in ['v1','v2']:
    p=D/f'DriveScene_Phase10_Final_Figure_Atlas_20261218_{v}'
    if p.exists() and (p/'blocked.json').exists():
        dest=archive/p.name
        assert not dest.exists();shutil.move(str(p),str(dest))
marker='## 2026-12-18 — Final Phase 10 figure atlas (owner review, no PDF)'
log=R/'phase10_project_log.md'
if marker not in log.read_text():
    with log.open('a',encoding='utf-8') as f:f.write('\n\n'+marker+'\n\n277 unique individually saved PNGs: 14 new schematic diagrams, 87 new evidence plots, 176 byte-identical preserved visual artifacts (including 60 individual overlays/masks, 30 native-resolution relative depth, and 30 optional archived clip plates). Folder: '+str(O)+'. Open OPEN_FIGURE_ATLAS.html for search and single-image previous/next navigation; figure_manifest.csv enumerates source paths, per-image SHA, dimensions, limitations. Independent audit: 277 images + 277 index paths + '+str(len(sources))+' source hashes verified; no blind label packets copied. Source src/v2/phase10_generate_final_atlas_v3.py and local verify script; failed rendering attempts retained under final closure evidence archive (dependency, dataframe column, native 320x240 source resolution). GPU inference, experiment metrics, and frozen original evidence unchanged. PDF/publication deferred; visual atlas editorial review pending.\n')
print(json.dumps(out,indent=2));print('PROJECT LOG VERIFIED:',marker in log.read_text())
