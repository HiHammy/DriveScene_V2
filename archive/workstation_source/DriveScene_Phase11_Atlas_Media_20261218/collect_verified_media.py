"""Phase11 preserved individual media collection. Local only; no inference or image fabrication."""
from pathlib import Path
import hashlib, csv, json, re, shutil, sys
from collections import Counter
from PIL import Image
R=Path('/mnt/c/Users/Michael/Downloads')
AUD=R/'DriveScene_Phase11_Audit'
CHECK=AUD/'Final_Synthesis_20261218_v4'
OUT=R/'DriveScene_Phase11_Atlas_Media_20261218'
REPO=Path('/home/michael/DriveScene-phase10/docs/V2')
assert not OUT.exists(), OUT
data=[]
cache={}
def sha(p):
    p=Path(p)
    if p not in cache:
        assert p.is_file(),p
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1<<20),b''): h.update(b)
        cache[p]=h.hexdigest()
    return cache[p]
def read(p):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def valid(p,expected=None):
    p=Path(p); h=sha(p)
    if expected: assert h==expected,(str(p),h,expected)
    return p,h
def clean(s):return re.sub('[^a-zA-Z0-9]+','_',s).strip('_').lower()
def add(phase,section,title,image,expected,sources,scope,regs,privacy='local research media',kind='preserved_png'):
    image,h=valid(image,expected)
    vals=[]
    for p,e in sources:
        vp,vh=valid(p,e); vals.append((vp,vh))
    # All original PNG and JPG paths are included even where the original archive contains separate source data.
    if image not in [p for p,_ in vals]:vals.insert(0,(image,h))
    rg=[valid(p) for p in regs]
    with Image.open(image) as im:
        im.load()
        w,hh=im.size
        format=im.format
    assert w>32 and hh>32,(image,w,hh)
    assert format in ('PNG','JPEG'),(image,format)
    if format=='JPEG':kind='preserved_jpeg_decoded_to_png'
    data.append(dict(phase=str(phase),section=section,title=title,kind=kind,archived_image=str(image),archived_sha256=h,width=w,height=hh,source='; '.join(str(p) for p,_ in vals),source_sha256='; '.join(x for _,x in vals),interpretation=scope,source_register='; '.join(str(p) for p,_ in rg),source_register_sha256='; '.join(x for _,x in rg),privacy=privacy,transformation='byte-identical PNG copy' if format=='PNG' else 'lossless PNG encoding of decoded archived JPEG pixels, no crop/resampling/alteration'))

# 17 exact existing Phase11 checkpoint figures, original source inputs rehashed.
ed=CHECK/'editorial_evidence'
fm=ed/'figure_manifest.csv'
template_phase={'F01':1,'F02':2,'F03':2,'F04':3,'F05':4,'F06':5,'F07':6,'F08':7,'F09':7,'F10':8,'F11':9,'F12':9,'F13':10,'F14':10,'F15':10,'F16':10,'F17':10}
receipt_index=CHECK/'analysis_input_manifest.csv'
known={r['path']:r['sha256'] for r in read(receipt_index)}
for r in read(fm):
    sources=[(Path(s.strip()),known.get(s.strip())) for s in r['sources'].split(';') if s.strip()]
    add(template_phase[r['figure_id'][:3]],'01_checkpoint_quantitative',r['title'],ed/r['file'],r['sha256'],sources,r['scope'],[fm,receipt_index],kind='preserved_checkpoint_plot')

# Original measured P1 examples. Rank strata labels are original gallery metadata, not physical truths.
p1=R/'DriveScene_Phase1_Review_Graphics'
p1reg=p1/'manifest.csv'
selection=[f'{rank}_{i:02d}_' for rank in ('best','middle','worst') for i in (1,2)]
p1count=0
for r in read(p1reg):
    if r['type']!='original measured':continue
    stem=Path(r['path_or_stem']).stem
    if not any(stem.startswith(t) for t in selection):continue
    image=p1/r['path_or_stem'];original=Path(r['provenance_and_limits'])
    expected=sha(original)
    rank=stem.split('_')[0]
    add(1,'02_phase1_original_measured',f'Phase 1 — archived {rank}-stratum lane segmentation, {stem}',image,expected,[(original,expected)],'Original Phase1 recovered development checkpoint gallery. Archive-selected best/middle/worst stratum; illustrative case only, not random sample, independent lane truth, or prevalence estimate.',[p1reg])
    p1count+=1
assert p1count==6

# Original Phase2 evidence. All bytes match the underlying original source.
p2=R/'DriveScene_Phase2_Review_Graphics';p2reg=p2/'manifest.csv'
p2select={
 'phase2_camera_calibration/cam_front_official_3d_boxes.png':('Official 3D-box projection context','Historical calibrated camera projection illustration, not a new validation. Projected box support differs from dense physical occupancy.'),
 'phase2_metric_depth_lidar/single_frame_lidar_projected_overlay.jpg':('Sparse LiDAR projected over camera context','Original measured example; projected LiDAR support is sparse and correlated, not dense image truth.'),
 'phase2_metric_depth_single/n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460.png':('Metric-depth output example','Historical single-frame metric-depth visualization; paired relative-depth rendering is a different representation of the same archived frame. Single case not aggregate accuracy.'),
 'phase2_relative_depth/n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460.png':('Relative-depth output example','Historical relative-depth representation of the same archived camera frame; relative appearance does not indicate absolute metric calibration.'),
 'phase2_visual_validation/example_01.jpg':('Near-range internal-validation depth example','Deterministic near-range internal-validation example; not frozen final holdout or independent object-ground-truth.'),
 'phase2_visual_validation/example_06.jpg':('Highest-error internal-validation depth example','Deterministically selected highest-error internal-validation frame; illustrates failure, not frequency or population prevalence.')
}
p2count=0
for r in read(p2reg):
    key=r['path_or_stem'].removeprefix('03_original_measured_examples/')
    if key not in p2select:continue
    title,scope=p2select[key]
    image=p2/r['path_or_stem'];original=Path(r['provenance'])
    expected=sha(original);sources=[(original,expected)]
    if 'visual_validation/' in key:sources.append((original.parent/'visual_validation_selection.json',None))
    add(2,'03_phase2_original_measured','Phase 2 — '+title,image,expected,sources,scope,[p2reg]);p2count+=1
assert p2count==6

# 24 exact saved case panels from the historical reviewed shortlist; no substitutes for the 14 missing-media cases.
rvp=AUD/'11A/failure_visual_review/visual_provenance.csv'
rv={r['review_id']:r for r in read(rvp)}
cr=CHECK/'targeted_case_review_register.csv'
case_count=0;missing=[]
for r in read(cr):
    if not r['visual']:
        missing.append(r['review_id']);continue
    v=rv[r['review_id']]
    assert r['visual_sha256']==v['visual_sha256']
    assert r['visual']==v['visual']
    sources=[]
    for name,hs in [('source','source_sha256'),('camera_private','camera_sha256'),('metadata_source','metadata_sha256'),('trajectory_npz','trajectory_npz_sha256'),('reference_npz','reference_npz_sha256')]:
        if v[name]:
            assert v[hs],(r['review_id'],name)
            sources.append((Path(v[name]),v[hs]))
    scope=(f"{r['visual_status']}. {r['verified_evidence']} Limit: {r['remaining_limit']} Purpose-selected historical case, not random frequency estimation.")
    add(r['phase'],'04_historical_exact_case_review',f"Phase {r['phase']} — {r['failure_type'].replace('_',' ')} · {r['review_id']}",r['visual'],r['visual_sha256'],sources,scope,[cr,rvp],privacy='local-only original research case')
    case_count+=1
assert case_count==24 and len(missing)==14,(case_count,missing)

# Existing selected CARLA plate gallery: all 3 case-types × 5 challenge families, each exact original figure.
p9=R/'DriveScene_Phase9_Report_Review'
p9reg=REPO/'phase9_review_evidence/case_inventory.csv'
mirr=p9/'case_plates/case_inventory.csv'
prm=p9/'review_manifest.csv'
review_index={r['relative_path']:r for r in read(prm)}
plate_count=0
for r in read(p9reg):
    pp=p9/'case_plates'/r['file']
    assert review_index['case_plates/'+r['file']]['sha256']==r['sha256']
    scope=(f"Original CARLA {r['case_type'].replace('_',' ')} case, episode {r['episode']}, frame {r['frame']}. "
           f"Original false FREE: {r['original_false_free']} cells; adapted false FREE: {r['false_count']}; selected guard false FREE: {r['guard_false_free']}; "
           "all counts have historical frame-specific support. Purpose-selected geometry case; no independent dense traversability or causal attribution.")
    add(9,'05_phase9_case_plates',f"Phase 9 — {r['family'].replace('_',' ')} · {r['case_type'].replace('_',' ')} · {r['episode']} / {r['frame']}",pp,r['sha256'],[(p9reg,None)],scope,[p9reg,mirr,prm])
    plate_count+=1
assert plate_count==15

# Additional exact downstream P9 case panels. Risk figures only contain geometric intersection flags,
# not the superseded joint ellipse membership score; archived coverage claims are not used here.
for file,title,source,scope in [
('detector_unmatched_target.png','Unmatched eligible detection target','detector_unmatched_target.csv','One purpose-selected eligible target missed by frozen detector; not population miss rate.'),
('tracking_id_switch.png','Identity-switch frame sequence','tracking_id_switch_frames.csv','Adjacent-frame sequence; neighboring images are context, not independent switch incidents.'),
('trajectory_error_cancellation.png','Anchor/displacement cancellation case','trajectory_error_cancellation_metrics.csv','Same archived case paths; absolute and displacement ADE differ, not a unique upstream cause.'),
('risk_new_false_positive.png','New false-positive risk region example','risk_representative_cases.csv','Exact intersection flag against a causal ego-disk proxy; geometric case, not probability. Do not use archived joint coverage.'),
('risk_recovered_positive.png','Recovered positive risk-region example','risk_representative_cases.csv','Exact intersection flag against a causal ego-disk proxy; geometric case, not probability. Do not use archived joint coverage.')
]:
    image=p9/'downstream_cases'/file;datap=p9/'downstream_cases'/source
    add(9,'06_phase9_downstream_cases','Phase 9 — '+title,image,review_index['downstream_cases/'+file]['sha256'],[(datap,review_index['downstream_cases/'+source]['sha256'])],scope,[prm])

# Distinct prior P10 demonstrators. No repeated montage plus its individual panels: select only original archived
# explanatory case figures and 2 perception/mask pairs, none from the corresponding montage/gallery.
atlas=R/'DriveScene_Phase10_Final_Figure_Atlas_20261218_v3'
areg=atlas/'figure_manifest.csv'
choose={
31:'GMC high-consensus accepted case; demonstrates conditional transform acceptance, not calibrated metric localization.',
32:'GMC low-consensus rejected case; demonstrates failure of correspondence gate on archived example.',
33:'GMC all-cadence rejection case; no successful track/geometry claim.',
34:'Shorter-cadence chain recovery example; motion transform acceptance is not position truth.',
37:'Corrected depth correspondence example; relative/image-space consistency does not establish absolute range.',
43:'Archived forecast frame examples; illustrated trajectories use detector-proxy endpoints, not independent metric truth.',
47:'Archived component-propagation figure; use original cohort and distinct metric units, not a universal causal proof.',
162:'Archived deterministic P10_003 review frame; visual perception and track outputs are not actual object truth.',
163:'Archived deterministic P10_003 segmentation mask, paired with the perceptual frame only. Predicted class mask is not manual ground truth.',
178:'Archived deterministic P10_011 review frame; visual perception and track outputs are not actual object truth.',
179:'Archived deterministic P10_011 segmentation mask, paired with the perceptual frame only. Predicted class mask is not manual ground truth.'
}
for r in read(areg):
    i=int(r['id'])
    if i not in choose:continue
    ss=r['source'].split('; ');hh=r['source_sha256'].split('; ')
    assert len(ss)==len(hh)
    src=[(R/s,h) for s,h in zip(ss,hh)]
    add(10,'07_phase10_local_demonstrators',f"Phase 10 — {r['title']}",atlas/r['file'],r['sha256'],src,choose[i]+' '+r['interpretation'],[areg],privacy='private Tesla-derived imagery — workstation only')

# Preflight uniqueness checks before creating destination.
assert len(data)==84,len(data)
assert len(set(x['archived_sha256'] for x in data))==len(data),'duplicate source image'
OUT.mkdir()
# Save exact sources as metadata; only images copied. All output PNGs are independent files.
manifest=[]
for n,r in enumerate(data,1):
    id=f'M{n:03d}'
    dirname=OUT/r['section'];dirname.mkdir(exist_ok=True)
    name=id+'_'+clean(r['title'])[:110]+'.png'
    dest=dirname/name
    prior=Path(r['archived_image'])
    if r['transformation']=='byte-identical PNG copy':
        shutil.copy2(prior,dest)
        assert sha(dest)==r['archived_sha256']
    else:
        with Image.open(prior) as im:
            img=im.copy()
            img.save(dest,format='PNG',compress_level=6)
        with Image.open(prior) as source, Image.open(dest) as rendered:
            assert source.convert('RGB').tobytes()==rendered.convert('RGB').tobytes(),prior
    with Image.open(dest) as im:
        im.load(); assert (im.width,im.height)==(r['width'],r['height']) and im.format=='PNG'
    manifest.append(dict(id=id,file=str(dest.relative_to(OUT)),bytes=dest.stat().st_size,sha256=sha(dest),**r))
assert len(set(r['sha256'] for r in manifest))==len(manifest)
fields=['id','phase','section','title','file','kind','width','height','bytes','sha256','source','source_sha256','interpretation','source_register','source_register_sha256','archived_image','archived_sha256','privacy','transformation']
with (OUT/'manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=fields)
    w.writeheader();w.writerows(manifest)
# Byte verification independent of in-run hash cache.
for r in manifest:
    p=OUT/r['file']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
shutil.copy2(Path(__file__),OUT/'collect_verified_media.py')
summary=dict(status='PASS',figures=len(manifest),unique_png_hashes=len(set(r['sha256'] for r in manifest)),
             sections=dict(Counter(r['section'] for r in manifest)),phases=dict(Counter(r['phase'] for r in manifest)),
             total_png_bytes=sum(r['bytes'] for r in manifest),
             exact_png_copies=sum(r['transformation']=='byte-identical PNG copy' for r in manifest),
             png_from_archived_jpeg=sum(r['transformation']!='byte-identical PNG copy' for r in manifest),
             source_files_rehashed=len([p for p in cache if OUT not in p.parents]),
             original_shortlist_visual_cases=case_count,missing_media_cases=missing,
             source_manifest_sha256=sha(OUT/'manifest.csv'),
             scope='All 84 PNG outputs decoded and hash-verified. Existing historical media preserved. Source hashes rechecked against expected hashes where available; older source-mirror comparisons establish exact copies now, not prior archive integrity where no prior digest exists. Source file paths and scope retained. No new model inference; no private footage exported from workstation.')
(OUT/'verification_receipt.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,indent=2),flush=True)
