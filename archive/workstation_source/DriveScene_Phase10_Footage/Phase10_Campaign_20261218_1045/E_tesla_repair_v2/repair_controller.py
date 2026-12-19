"""Infrastructure-only checkpoint continuation of E; frozen original GPU source."""
import os,sys,shutil,time,datetime,json,hashlib,subprocess,signal,fcntl
from pathlib import Path
S=Path(__file__).resolve().parent
O=S.parent
OLD=O/'E_tesla'
SRC=Path('/home/michael/DriveScene-phase10/src/v2/phase10_campaign_gpu.py')
PY='/home/michael/DriveScene/.venv-phase2/bin/python'
GIB=2**30
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def read(p):return json.loads(Path(p).read_text())
def put(p,x):
    t=p.with_name(p.name+'.controller.tmp')
    t.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
    t.replace(p)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def status(s,**kw):put(S/'repair_status.json',dict(status=s,utc=now(),unix=time.time(),**kw))
def size(p):
    total=0
    for base,dirs,files in os.walk(p):
        for name in files:
            try:total+=(Path(base)/name).stat().st_size
            except FileNotFoundError:pass # an atomic partial-to-final rename during scan
    return total
def stop(p):
    if p is not None and p.poll() is None:
        os.killpg(p.pid,signal.SIGTERM)
        try:p.wait(timeout=20)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
def run():
    p=None
    lock=(S/'controller.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    origlock=(O/'supervisor.lock').open('a')
    fcntl.flock(origlock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    campaign=read(O/'protocol.json')
    deadline=campaign['deadline_unix']
    ep=read(OLD/'protocol.json')
    original_sha=sha(SRC)
    assert original_sha==campaign['hashes'][str(SRC)]==ep['source_sha']
    assert read(O/'status.json')['status']=='CHECKPOINTED_WITH_BLOCKERS'
    assert read(O/'status.json')['jobs']['E_tesla']['error']=="FileNotFoundError(2, 'No such file or directory')"
    assert time.time()<deadline-30 and not (O/'STOP').exists()
    assert not (S/'repair_protocol.json').exists(), 'checkpoint already initialized; no blind second attempt'
    protocol=dict(status='FROZEN',utc=now(),original_run=O.name,run_id=S.name,original_deadline_unix=deadline,
        source_sha=original_sha,controller_sha=sha(__file__),parent_protocol_sha=sha(O/'protocol.json'),
        original_e_protocol_sha=sha(OLD/'protocol.json'),manifest_sha=ep['manifest_sha'],
        reason='Original supervisor raised FileNotFoundError during active E child monitoring, without child scientific traceback. Exact path absent from exception record; concurrent directory rename/traversal is a plausible but unproven cause. Continue only from validated immutable completed markers in a sibling versioned checkpoint. Avoid recursive log polling in controller. Original partial and all original artifacts remain intact.',
        scope='Same source, manifest, models, sampling, proxy targets, metrics, and protocol. No new training. Same deadline and combined 24 GiB ceiling; 80 GiB free floor. One GPU child. No private data export.')
    put(S/'repair_protocol.json',protocol)
    status('COPYING_VERIFIED_CHECKPOINTS',completed=0,planned=73)
    old_size=size(OLD)
    assert old_size*2<24*GIB
    assert shutil.disk_usage(O).free-old_size>=80*GIB
    markers=sorted(x for x in OLD.iterdir() if x.is_dir() and (x/'complete.json').is_file())
    assert len(markers)==read(OLD/'progress.json')['completed']==64
    copied=0
    for old in markers:
        assert time.time()<deadline-30 and not (O/'STOP').exists()
        q=read(old/'complete.json')
        assert old.name==q['candidate_id']
        assert all(sha(old/f)==h for f,h in q['hashes'].items()),old.name
        shutil.copytree(old,S/old.name)
        copied+=1
        status('COPYING_VERIFIED_CHECKPOINTS',completed=copied,planned=73)
    shutil.copy2(OLD/'protocol.json',S/'protocol.json')
    assert sha(S/'protocol.json')==protocol['original_e_protocol_sha']
    assert sha(SRC)==original_sha
    assert time.time()<deadline-30 and not (O/'STOP').exists()
    # Lock prevents competing original supervisor; independently check GPU campaign children.
    for q in Path('/proc').iterdir():
        if not q.name.isdigit():continue
        try:argv=(q/'cmdline').read_bytes().split(b'\0')
        except (FileNotFoundError,PermissionError,ProcessLookupError):continue
        if str(SRC).encode() in argv:
            raise RuntimeError('GPU campaign process already present; refusing duplicate')
    assert shutil.disk_usage(O).free>=80*GIB
    env=os.environ.copy()
    env.update(PYTHONUNBUFFERED='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    log=S/'attempt_1.log'
    try:
        with log.open('x') as f:
            p=subprocess.Popen([PY,'-u',str(SRC),'E',str(S)],cwd=SRC.parents[2],stdout=f,stderr=subprocess.STDOUT,start_new_session=True,env=env)
            lastsize=-1;lastchange=time.monotonic()
            while p.poll() is None:
                if time.time()>=deadline-25 or (O/'STOP').exists():
                    stop(p);status('DEADLINE_OR_STOP',pid=p.pid);return
                if shutil.disk_usage(O).free<80*GIB or size(S)+old_size>24*GIB:
                    stop(p);status('BLOCKED_DISK_BUDGET',pid=p.pid);return
                sz=log.stat().st_size
                if sz!=lastsize:lastsize=sz;lastchange=time.monotonic()
                if time.monotonic()-lastchange>1800:
                    stop(p);status('BLOCKED_STALL',pid=p.pid);return
                status('RUNNING',pid=p.pid,deadline_unix=deadline,original_checkpoints=64,last_output_age_s=round(time.monotonic()-lastchange))
                time.sleep(10)
        if p.returncode!=0 or not (S/'result.json').is_file():
            status('BLOCKED_REQUIRES_DIAGNOSIS',returncode=p.returncode);return
        result=read(S/'result.json')
        assert result['status']=='PASS' and result['planned_clips']==73
        assert time.time()<=deadline
        assert sha(SRC)==original_sha
        put(S/'receipt.json',dict(status='PASS',source_sha=original_sha,controller_sha=sha(__file__),repair_protocol_sha=sha(S/'repair_protocol.json'),e_protocol_sha=sha(S/'protocol.json'),result_sha=sha(S/'result.json'),completed_clips=result['completed_clips'],planned_clips=result['planned_clips'],frames=result['frames'],utc=now()))
        status('COMPLETE',completed_clips=result['completed_clips'],planned_clips=result['planned_clips'],blocked=result['blocked'],frames=result['frames'])
    finally:stop(p)
if __name__=='__main__':
    try:run()
    except Exception as e:
        import traceback
        traceback.print_exc()
        status('BLOCKED_REQUIRES_DIAGNOSIS',error=repr(e))
        raise
