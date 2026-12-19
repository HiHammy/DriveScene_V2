"""Frozen 10G timebase audit and conditional pinhole sensitivity; no true calibration."""
import csv, hashlib, json, math, pathlib, sys, itertools
import numpy as np
import cv2

B=pathlib.Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
R=pathlib.Path('/home/michael/DriveScene-phase10')
RUNS=('Phase10_Research_Run_v1','Phase10_Research_Supplement_v1')

def sha(p):
    h=hashlib.sha256()
    with pathlib.Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''): h.update(block)
    return h.hexdigest()
def read(p): return json.loads(p.read_text())
def rows(p):
    with p.open(newline='') as f: return list(csv.DictReader(f))
def put(p, x):
    t=p.with_suffix(p.suffix+'.tmp'); t.write_text(json.dumps(x,indent=2,allow_nan=False)); t.replace(p)
def table(p, data):
    assert data
    t=p.with_suffix(p.suffix+'.tmp')
    with t.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    t.replace(p)
def ray(q, pitch):
    t=math.radians(pitch); den=math.sin(t)+q*math.cos(t)
    num=math.cos(t)-q*math.sin(t)
    return num/den if den>1e-12 and num>0 else None
def selftest():
    assert ray(0,0) is None and ray(-.2,0) is None
    assert math.isclose(ray(1,0),1) and math.isclose(ray(0,45),1)
    assert ray(1e-4,0)>9999
    assert len(nested([0,18,36]))==9
    assert stats([0., .2, .4])['positive_intervals']==2
    assert stats([0., 0., .4])['nonpositive_intervals']==1
def nested(original):
    return sorted({a+round((b-a)*k/4) for a,b in zip(original[:-1],original[1:]) for k in range(4)}|{original[-1]})
def stats(v):
    delta=np.diff(v); pos=delta[np.isfinite(delta)&(delta>0)]
    return dict(intervals=len(delta),positive_intervals=len(pos),nonpositive_intervals=int(np.sum(np.isfinite(delta)&(delta<=0))),missing_intervals=int(np.sum(~np.isfinite(delta))),median_s=float(np.median(pos)) if len(pos) else None,min_s=float(pos.min()) if len(pos) else None,max_s=float(pos.max()) if len(pos) else None)
def time_audit(c, schedule, cohort, dest):
    orig=[int(r['source_frame']) for r in schedule if r['clip_id']==c['clip_id']]
    assert len(orig)==50 and orig==sorted(set(orig))
    frames=nested(orig); assert len(frames)==197 and frames[::4]==orig
    source=B/'Phase10_Intake'/c['relative_path']
    assert sha(source)==c['sha256']
    marker=dest/'complete.json'; ts=dest/'timestamps.csv'
    if marker.exists():
        m=read(marker); assert m['source_sha']==c['sha256'] and m['timestamp_sha']==sha(ts)
        return m['summary']
    cap=cv2.VideoCapture(str(source)); assert cap.isOpened() and cap.getBackendName()=='FFMPEG'
    fps=cap.get(cv2.CAP_PROP_FPS)
    assert math.isclose(fps,float(c['source_fps']),rel_tol=1e-4)
    assert (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))==(1280,960)
    frame_set=set(frames); pts=[]
    # Sequential grab avoids relying on seek accuracy. PTS is decoder/container metadata only.
    try:
        for n in range(frames[-1]+1):
            if not cap.grab(): raise RuntimeError(f'{c["clip_id"]}: grab failed at {n}')
            if n in frame_set:
                assert round(cap.get(cv2.CAP_PROP_POS_FRAMES))==n+1
                t=cap.get(cv2.CAP_PROP_POS_MSEC)
                pts.append(t/1000 if math.isfinite(t) and t>=0 else float('nan'))
    finally: cap.release()
    assert len(pts)==197
    arr=np.asarray(pts); nominal=(np.array(frames)-frames[0])/fps
    elapsed=arr-arr[0]; err=elapsed-nominal
    finite=err[np.isfinite(err)]
    def clean(v):return float(v) if math.isfinite(v) else None
    records=[dict(clip_id=c['clip_id'],cohort=cohort,sample_idx=i,source_frame=n,nominal_2hz=int(i%4==0),nominal_4hz=int(i%2==0),container_pts_s=clean(arr[i]),container_elapsed_s=clean(elapsed[i]),nominal_elapsed_s=float(nominal[i]),container_minus_nominal_s=clean(err[i])) for i,n in enumerate(frames)]
    table(ts,records)
    out=dict(clip_id=c['clip_id'],cohort=cohort,source_sha=c['sha256'],width=1280,height=960,nominal_fps=fps,samples=len(pts),finite_pts=int(np.isfinite(arr).sum()),elapsed_error_median_s=float(np.median(finite)) if len(finite) else None,elapsed_error_abs_p95_s=float(np.percentile(abs(finite),95)) if len(finite) else None,elapsed_error_abs_max_s=float(np.max(abs(finite))) if len(finite) else None)
    for rate,step in [(8,1),(4,2),(2,4)]:
        out.update({f'hz{rate}_{k}':v for k,v in stats(arr[::step]).items()})
    out['container_timebase_usable']=bool(out['finite_pts']==197 and out['hz8_positive_intervals']==196)
    put(marker,dict(source_sha=c['sha256'],timestamp_sha=sha(ts),summary=out))
    return out
def sensitivity(dest):
    detail=[]; summaries=[]
    for vf in [.45,.50,.55,.60,.70,.85,.95]:
        here=[]
        for fov,pitch,off in itertools.product([60,90,120],[0,3,6],[-.03,0,.03]):
            fy=640/math.tan(math.radians(fov/2)); q=(vf*960-(.5+off)*960)/fy
            distance=ray(q,pitch); here.append(distance)
            detail.append(dict(image_row_fraction=vf,hypothetical_hfov_deg=fov,hypothetical_downward_pitch_deg=pitch,hypothetical_cy_offset_fraction=off,focal_length_px_hypothesis=fy,forward_distance_over_H=distance,valid_forward_intersection=int(distance is not None)))
        v=[a for a in here if a is not None]
        summaries.append(dict(image_row_fraction=vf,scenarios=len(here),valid=len(v),invalid=len(here)-len(v),min_distance_over_H=min(v) if v else None,median_distance_over_H=float(np.median(v)) if v else None,max_distance_over_H=max(v) if v else None,max_min_ratio=max(v)/min(v) if v else None))
    table(dest/'hypothetical_ground_grid.csv',detail); table(dest/'hypothetical_ground_summary.csv',summaries)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,5),constrained_layout=True)
    for r in detail:
        if r['forward_distance_over_H'] is not None:
            ax.scatter(r['image_row_fraction'],r['forward_distance_over_H'],s=14,color='#477ca8',alpha=.45)
    ax.plot([s['image_row_fraction'] for s in summaries],[s['median_distance_over_H'] for s in summaries],'-o',color='#e26d38',label='Median of valid hypothetical scenarios')
    ax.set_yscale('log');ax.set_xlabel('Image row / image height');ax.set_ylabel('Forward intersection / camera height H');ax.set_title('Hypothetical flat-ground projection sensitivity (not calibration)');ax.legend();ax.grid(alpha=.2)
    for s in summaries:
        ax.annotate(f"{s['valid']}/27 valid",(s['image_row_fraction'],s['min_distance_over_H']),xytext=(3,-12),textcoords='offset points',fontsize=8)
    fig.savefig(dest/'hypothetical_ground_sensitivity.png',dpi=180);plt.close(fig)
    return summaries
def main():
    selftest()
    if len(sys.argv)==2 and sys.argv[1]=='--selftest': print('synthetic tests PASS'); return
    dest=pathlib.Path(sys.argv[1]); job=sys.argv[2]
    proto=read(dest/'protocol.json'); assert proto['script_sha256']==sha(__file__)
    for f,h in proto['frozen_files'].items(): assert sha(f)==h,f
    assert read(dest.parent/'10G_metadata_preflight/result.json')['status']=='PASS'
    cv2.setNumThreads(1)
    results=[]
    for run in RUNS:
        root=B/run/'freeze'; schedule=rows(root/'frame_schedule.csv')
        for c in rows(root/'clip_manifest_private.csv'):
            d=dest/c['clip_id'];d.mkdir(exist_ok=True)
            results.append(time_audit(c,schedule,run,d));print('checkpoint',c['clip_id'],len(results),flush=True)
    assert len(results)==30 and sum(x['samples'] for x in results)==5910
    table(dest/'timebase_per_clip.csv',results)
    cohort_stats=[]
    for run in RUNS:
        rr=[x for x in results if x['cohort']==run]
        usable=[x for x in rr if x['container_timebase_usable']]
        errors=[x['elapsed_error_abs_max_s'] for x in usable]
        cohort_stats.append(dict(cohort=run,clips=len(rr),usable_container_timestamps=len(usable),max_abs_elapsed_deviation_s=max(errors) if errors else None,median_clip_max_abs_elapsed_deviation_s=float(np.median(errors)) if errors else None))
    table(dest/'timebase_by_cohort.csv',cohort_stats)
    geom=sensitivity(dest)
    put(dest/'result.json',dict(status='PASS',job_id=job,clips=30,timestamp_samples=5910,cohort_stats=cohort_stats,hypothetical_grid=geom,scientific_disposition='CALIBRATION_AND_REFERENCE_UNAVAILABLE',limitations=['Container timestamps are not hardware-synchronized exposure timestamps.','Hypothetical scenarios are not Tesla camera parameter estimates and do not provide metric distances.','No independent calibration or vehicle pose reference verified.']))
if __name__=='__main__': main()
