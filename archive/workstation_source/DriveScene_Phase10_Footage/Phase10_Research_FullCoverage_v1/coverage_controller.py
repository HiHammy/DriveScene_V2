"""Continue frozen E inference on 30 prior-window plus 2 short review clips."""
import csv,fcntl,hashlib,json,os,signal,subprocess,time
from pathlib import Path
P=Path(__file__).resolve().parent
ROOT=P.parent/'Phase10_Campaign_20261218_1045'
OLD=ROOT/'E_tesla_repair_v2'
A=ROOT/'A_intake'
CODE=Path('/home/michael/DriveScene-phase10/src/v2/phase10_campaign_gpu.py')
PY='/home/michael/DriveScene/.venv-phase2/bin/python'
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def put(p,obj):
    t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n');t.replace(p)
def status(s,**kw):put(P/'status.json',dict(status=s,unix=time.time(),**kw))
def main():
    import shutil
    lock=(P/'controller.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    orig=(ROOT/'supervisor.lock').open('a');fcntl.flock(orig,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert not (P/'protocol.json').exists(),'never overwrite or blindly restart'
    old=read(OLD/'receipt.json');assert old['status']=='PASS' and old['completed_clips']==73
    assert sha(OLD/'result.json')==old['result_sha']
    frozen=read(OLD/'protocol.json')
    assert sha(CODE)==old['source_sha']==frozen['source_sha']
    for p,h in frozen['inputs'].items():assert sha(Path(p))==h
    q=A/'front_quality_private.csv';allr=rows(q);used=rows(A/'development_manifest_private.csv')
    assert sha(A/'development_manifest_private.csv')==frozen['manifest_sha']
    assert len(allr)==105 and len({r['candidate_id'] for r in allr})==105 and len(used)==73
    selected=[r for r in allr if r['eligibility'] in ('EXCLUDED_PRIOR_WINDOW','REVIEW_REQUIRED')]
    assert len(selected)==32 and sum(r['eligibility']=='EXCLUDED_PRIOR_WINDOW' for r in selected)==30
    assert not ({r['sha256'] for r in selected}&{r['sha256'] for r in used})
    assert {r['candidate_id'] for r in allr}=={r['candidate_id'] for r in used+selected}
    assert all(float(r['fps'])>=8 and int(r['frames'])>8 for r in selected)
    for p in Path('/proc').iterdir():
        if not p.name.isdigit():continue
        try:argv=(p/'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError,PermissionError,ProcessLookupError):continue
        assert str(CODE).encode() not in argv,'another E worker active'
    assert shutil.disk_usage(P).free>=100*2**30
    dest=P/'A_intake';dest.mkdir()
    man=dest/'development_manifest_private.csv'
    with man.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]));w.writeheader();w.writerows(selected)
    put(dest/'result.json',dict(status='PASS',manifest_sha256=sha(man),source_quality_manifest_sha=sha(q),selected=32,prior_window=30,short_review=2,scope='Development-only full accessible clip coverage, short flags retained, no new independent split.'))
    deadline=time.time()+7200
    protocol=dict(status='FROZEN',source_sha=sha(CODE),controller_sha=sha(Path(__file__)),parent_E_protocol_sha=sha(OLD/'protocol.json'),quality_manifest_sha=sha(q),remaining_manifest_sha=sha(man),deadline_unix=deadline,scope='Unmodified frozen E code, same weights, all remaining 32 clips, prior-window and short-review categories separate, no new training or independent test; up to 60 seconds per clip at nested 8/2Hz; local private data. Maximum two hours, one GPU lane, original disk reserve/output caps.')
    put(P/'protocol.json',protocol)
    env=os.environ.copy();env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    with (P/'inference.log').open('x') as log:
        child=subprocess.Popen([PY,'-u',str(CODE),'E',str(P/'E_remaining')],cwd=CODE.parents[2],env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            status('RUNNING',pid=child.pid,planned_clips=32,deadline_unix=deadline)
            while child.poll() is None:
                if time.time()>=deadline or (P/'STOP').exists() or shutil.disk_usage(P).free<80*2**30:
                    os.killpg(child.pid,signal.SIGTERM)
                    status('CHECKPOINTED_STOP',pid=child.pid)
                    return
                time.sleep(5)
            assert child.returncode==0,child.returncode
            r=read(P/'E_remaining'/'result.json')
            assert r['status']=='PASS' and r['planned_clips']==32
            marks=sorted(p for p in (P/'E_remaining').iterdir() if p.is_dir() and (p/'complete.json').is_file())
            assert len(marks)==r['completed_clips']
            for p in marks:
                m=read(p/'complete.json');assert all(sha(p/n)==h for n,h in m['hashes'].items())
            put(P/'receipt.json',dict(status='COMPLETE' if r['completed_clips']==32 else 'COMPLETED_WITH_BLOCKED_CLIPS',completed_clips=r['completed_clips'],planned_clips=32,frames=r['frames'],blocked=r['blocked'],result_sha=sha(P/'E_remaining'/'result.json'),protocol_sha=sha(P/'protocol.json')))
            status('COMPLETE' if r['completed_clips']==32 else 'COMPLETED_WITH_BLOCKED_CLIPS',completed_clips=r['completed_clips'],planned_clips=32,frames=r['frames'])
        finally:
            if child.poll() is None:
                os.killpg(child.pid,signal.SIGTERM)
                try:child.wait(timeout=20)
                except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
if __name__=='__main__':
    try:main()
    except Exception as e:
        status('BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e))
        raise
