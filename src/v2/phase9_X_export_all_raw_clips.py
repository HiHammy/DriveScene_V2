"""Export all 80 frozen 9X camera episodes from the original capture ledger.
Visualization only: no model inference or recollection, no edits to raw inputs.
"""
import csv
import hashlib
import json
import math
import os
import shutil
import time
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import cv2
cv2.setNumThreads(1)

B = Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
X = B / '9X'
C = X / 'collection'
O = X / 'raw_clips'
O.mkdir(exist_ok=True)

def read(path):
    return json.loads(path.read_text())

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()

def dump(path, obj):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(obj, indent=2))
    temp.replace(path)

def verify(path, expected, size, fps):
    cap = cv2.VideoCapture(str(path))
    assert cap.isOpened(), str(path)
    assert math.isclose(cap.get(cv2.CAP_PROP_FPS), fps, abs_tol=0.01), str(path)
    count = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            assert (frame.shape[1], frame.shape[0]) == size, str(path)
            count += 1
    finally:
        cap.release()
    assert count == expected, (str(path), count, expected)

def main():
    assert read(C / 'summary.json')['status'] == 'PASS'
    plan = read(C / 'fresh_plan.json')
    assert len(plan) == 80
    eps = sorted((C / 'holdout').iterdir())
    assert len(eps) == 80 and {e.name for e in eps} == {p['id'] for p in plan}
    lock = O / 'lock'
    with lock.open('x') as f:
        f.write(str(os.getpid()))
    manifest = []
    try:
        # Let the frozen numerical jobs finish first; do not contend with them.
        while read(X / 'visibility_guard/status.json')['status'] in ('RUNNING','QUEUED'):
            time.sleep(10)
        audit_status = B.parent / 'DriveScene_Phase11_Audit/phase9_integration/status.json'
        for _ in range(30):
            if read(audit_status)['status'] not in ('QUEUED','RUNNING'):
                break
            time.sleep(5)
        dump(O / 'status.json', dict(status='RUNNING', episodes=0, planned=80))
        for i, ep in enumerate(eps):
            assert shutil.disk_usage(O).free > 80 * 1024**3
            ledger = ep / 'input/sensor_frames.csv'
            with ledger.open(newline='') as f:
                rows = list(csv.DictReader(f))
            assert len(rows) == 200 and len({r['frame'] for r in rows}) == 200
            frames = [int(r['frame']) for r in rows]
            assert frames == sorted(frames), ep.name
            times = [float(r['rgb_timestamp']) for r in rows]
            assert all(math.isclose(b-a, 0.1, abs_tol=0.0001) for a,b in zip(times,times[1:])), ep.name
            fps = 10.0
            first = cv2.imread(str(ep / rows[0]['rgb_path']), cv2.IMREAD_COLOR)
            assert first is not None
            size = (first.shape[1], first.shape[0])
            target = O / (ep.name + '.mp4')
            temp = O / (ep.name + '.partial.mp4')
            assert not target.exists() and not temp.exists(), str(target)
            writer = cv2.VideoWriter(str(temp), cv2.VideoWriter_fourcc(*'mp4v'), fps, size)
            assert writer.isOpened(), str(temp)
            try:
                for r in rows:
                    source = ep / r['rgb_path']
                    assert source.is_file(), str(source)
                    frame = cv2.imread(str(source), cv2.IMREAD_COLOR)
                    assert frame is not None and (frame.shape[1],frame.shape[0]) == size
                    writer.write(frame)
            finally:
                writer.release()
            verify(temp, len(rows), size, fps)
            temp.replace(target)
            manifest.append(dict(episode=ep.name, file=target.name, frames=len(rows), fps=fps,
                                 duration_s=len(rows)/fps, size=list(size), bytes=target.stat().st_size,
                                 sha256=sha(target), source_ledger_sha256=sha(ledger)))
            dump(O / 'manifest.json', dict(status='IN_PROGRESS', clips=manifest))
            dump(O / 'status.json', dict(status='RUNNING', episodes=i+1, planned=80))
            print('exported and decoded', i+1, '/80', ep.name, flush=True)
        assert len(manifest) == 80 and sum(r['frames'] for r in manifest) == 16000
        dump(O / 'manifest.json', dict(status='PASS', clips=manifest, frames=16000,
             description='Raw simulated RGB viewing copies of every planned episode, no overlays. Original PNG/JPEG frames unchanged.'))
        dump(O / 'status.json', dict(status='PASS', episodes=80, planned=80, frames=16000,
              bytes=sum(r['bytes'] for r in manifest)))
    except BaseException as exc:
        dump(O / 'status.json', dict(status='STOPPED_WITH_ERROR', episodes=len(manifest), planned=80, error=repr(exc)))
        raise
    finally:
        lock.unlink(missing_ok=True)

if __name__ == '__main__':
    main()
