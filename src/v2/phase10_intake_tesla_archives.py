"""Private Phase 10 Tesla archive intake (no learned inference, no benchmark selection).
Only the explicitly authorized project archive folder is read. Source archives are immutable.
"""
import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import zipfile
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import cv2
import numpy as np
cv2.setNumThreads(1)

CAMERAS = {'front','back','left_repeater','right_repeater'}
VIDEO = re.compile(r'^(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})-(front|back|left_repeater|right_repeater)\.mp4$')

def dump(path, obj):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n')
    tmp.replace(path)

def csvout(path, rows):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w',newline='',encoding='utf-8') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
    tmp.replace(path)

def inventory(root,out):
    archives = sorted((root/'Decrypted_ZIPs').glob('Tesla_Phase10_Batch_*_28_files.zip'))
    verified = json.loads((root/'Decrypted_ZIPs/archive_crc_verification.json').read_text())
    assert verified['status']=='PASS_ALL_ZIP_CRC'
    assert len(archives)==verified['archive_count']==15
    assert {a.name for a in archives}=={r['archive'] for r in verified['results'] if r['crc_status']=='PASS'}
    members={};counts=collections.Counter()
    for a in archives:
        with zipfile.ZipFile(a) as z:
            for info in z.infolist():
                if not info.filename.lower().endswith('.mp4'):continue
                m=VIDEO.fullmatch(Path(info.filename).name)
                assert m,('unexpected video name',a.name)
                stamp,cam=m.groups()
                assert (stamp,cam) not in members and info.file_size>0
                counts[cam]+=1
                members[stamp,cam]=(a.name,info.filename,info.file_size,format(info.CRC,'08x'))
    assert sum(counts.values())==verified['mp4_count']==420
    stamps=sorted({t for t,_ in members})
    assert len(stamps)==105 and all({c for s,c in members if s==t}==CAMERAS for t in stamps)
    group=0;previous=None;front=[];camera_rows=[]
    for index,stamp in enumerate(stamps,1):
        timestamp=dt.datetime.strptime(stamp,'%Y-%m-%d_%H-%M-%S')
        if previous is None or (timestamp-previous).total_seconds()>300:group+=1
        previous=timestamp
        gid=f'candidate_drive_{group:02d}'
        cid=f'P10_C{index:03d}'
        for cam in sorted(CAMERAS):
            aa,mm,size,crc=members[stamp,cam]
            rr=dict(candidate_id=cid,provisional_drive_group=gid,camera=cam,
                    archive=aa,member_private=mm,bytes=size,zip_crc32=crc)
            camera_rows.append(rr)
            if cam=='front':front.append(rr)
    out.mkdir(parents=True,exist_ok=False)
    csvout(out/'all_camera_inventory_private.csv',camera_rows)
    csvout(out/'front_inventory_private.csv',front)
    stats=dict(status='INVENTORY_COMPLETE',archives=len(archives),camera_files=sum(counts.values()),
               camera_counts=dict(counts),timestamp_groups=len(stamps),front_candidates=len(front),
               front_bytes=sum(r['bytes'] for r in front),provisional_drive_groups=group,
               drive_group_note='Provisional chronology groups split at gaps over 5 minutes; never treated as verified independent drives/events.',
               privacy='Archive/member names are private. Only anonymous candidate IDs are used for review. No GPS metadata read.',
               scope='No model inference, no events selected, original archives unchanged.')
    dump(out/'inventory_summary.json',stats)
    print(json.dumps(stats),flush=True)
    return front

def extract_review(root,out,front):
    ready=out/'front_candidates';ready.mkdir()
    sheets=out/'private_contact_sheets';sheets.mkdir()
    result=[]
    dump(out/'status.json',dict(status='RUNNING',stage='private_front_intake',completed=0,planned=len(front)))
    for i,r in enumerate(front,1):
        assert shutil.disk_usage(out).free>80*1024**3
        cid=r['candidate_id'];target=ready/(cid+'.mp4');temp=ready/(cid+'.partial')
        h=hashlib.sha256()
        with zipfile.ZipFile(root/'Decrypted_ZIPs'/r['archive']) as z:
            with z.open(r['member_private']) as source,temp.open('xb') as dest:
                for block in iter(lambda: source.read(1<<20),b''):
                    dest.write(block);h.update(block)
        assert temp.stat().st_size==r['bytes']
        temp.replace(target)
        cap=cv2.VideoCapture(str(target))
        assert cap.isOpened(),cid
        try:
            nf=int(cap.get(cv2.CAP_PROP_FRAME_COUNT));fps=float(cap.get(cv2.CAP_PROP_FPS))
            width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            assert nf>=10 and width>0 and height>0 and math.isfinite(fps) and fps>0,cid
            panels=[]
            for frac in (.1,.5,.9):
                ix=int(round((nf-1)*frac));cap.set(cv2.CAP_PROP_POS_FRAMES,ix)
                ok,im=cap.read();assert ok and im is not None,(cid,ix)
                pos=int(round(cap.get(cv2.CAP_PROP_POS_FRAMES)))
                if pos>0:assert pos==ix+1,(cid,ix,pos)
                tw=384;th=max(1,int(round(height*tw/width)))
                thumb=cv2.resize(im,(tw,th),interpolation=cv2.INTER_AREA)
                title=np.zeros((30,tw,3),np.uint8);cv2.putText(title,f'{cid} | {ix/fps:.1f}s',(8,20),cv2.FONT_HERSHEY_SIMPLEX,.48,(240,240,240),1,cv2.LINE_AA)
                panels.append(np.vstack([title,thumb]))
            assert cv2.imwrite(str(sheets/(cid+'.jpg')),np.hstack(panels))
        finally:cap.release()
        result.append(dict(candidate_id=cid,relative_path=f'front_candidates/{target.name}',
                           provisional_drive_group=r['provisional_drive_group'],camera='front',
                           sha256=h.hexdigest(),bytes=target.stat().st_size,frames=nf,nominal_fps=fps,
                           width=width,height=height,nominal_duration_s=nf/fps,
                           contact_sheet=f'private_contact_sheets/{cid}.jpg',
                           event_id='',conditions='',review_status='UNREVIEWED'))
        csvout(out/'front_candidate_review_private.csv',result)
        dump(out/'status.json',dict(status='RUNNING',stage='private_front_intake',completed=i,planned=len(front)))
        if i==1 or i%10==0 or i==len(front):print('Private front intake:',i,'/',len(front),flush=True)
    dump(out/'status.json',dict(status='COMPLETE_CANDIDATE_REVIEW_PENDING',completed=len(result),planned=len(front),
         front_bytes=sum(r['bytes'] for r in result),nominal_minutes=sum(r['nominal_duration_s'] for r in result)/60,
         note='Candidate metadata and raw contact sheets prepared; actual event and condition selection not frozen. No inference.'))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--inventory-only',action='store_true')
    args=ap.parse_args();root=args.root.resolve();out=args.out.resolve()
    assert out.is_relative_to(root) and out!=root
    front=inventory(root,out)
    if not args.inventory_only:
        try:extract_review(root,out,front)
        except BaseException as e:
            dump(out/'failure.json',dict(status='STOPPED_WITH_ERROR',error=repr(e)))
            raise

if __name__=='__main__':main()
