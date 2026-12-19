from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request, time, os, hashlib, json, zipfile, shutil, threading
from datetime import datetime,timezone

URL='https://downloads.carlasim.com/Windows/CARLA_0.9.16.zip'
SIZE=7812252810
ETAG='"ee067f2519194c02ea0120f1657c09c9-117"'
home=Path.home()
archive=home/'Downloads/CARLA_0.9.16.zip'
prep=home/'Downloads/DriveScene_Phase9_Preparation'
parts=prep/'carla_download_parts'
parts.mkdir(exist_ok=True)
install=home/'CARLA_0.9.16'
stage=home/'CARLA_0.9.16_extracting'
prefix=archive.stat().st_size if archive.exists() else 0
assert 0<=prefix<=SIZE, prefix
if prefix:
    with archive.open('rb') as f: assert f.read(4)==b'PK\x03\x04'
assert not install.exists(), f'Refusing to overwrite {install}'
assert not stage.exists(), f'Refusing to overwrite {stage}'
planfile=parts/'range_plan.json'
if planfile.exists():
    plan=json.loads(planfile.read_text())
    assert plan['prefix']==prefix and plan['size']==SIZE and plan['etag']==ETAG
    ranges=[tuple(x) for x in plan['ranges']]
else:
    remaining=SIZE-prefix
    n=8
    ranges=[(prefix+remaining*i//n,prefix+remaining*(i+1)//n-1) for i in range(n)] if remaining else []
    plan={'prefix':prefix,'size':SIZE,'etag':ETAG,'ranges':ranges}
    planfile.write_text(json.dumps(plan,indent=2))
print('Download starting from preserved prefix:',prefix,'bytes; remaining parts:',len(ranges),flush=True)
def download(r):
    start,end=r; p=parts/f'{start}_{end}.part'
    expected=end-start+1
    for attempt in range(8):
        done=p.stat().st_size if p.exists() else 0
        assert done<=expected
        if done==expected:return p
        req=urllib.request.Request(URL,headers={'Range':f'bytes={start+done}-{end}','If-Match':ETAG,'User-Agent':'DriveScene-CARLA-install/1.0','Accept-Encoding':'identity'})
        try:
            with urllib.request.urlopen(req,timeout=60) as resp:
                assert resp.status==206 and resp.headers.get('ETag')==ETAG,(resp.status,resp.headers.get('ETag'))
                assert resp.headers.get('Content-Range')==f'bytes {start+done}-{end}/{SIZE}',resp.headers.get('Content-Range')
                with p.open('ab') as f:
                    while True:
                        chunk=resp.read(1024*1024)
                        if not chunk:break
                        f.write(chunk)
            if p.stat().st_size==expected:
                print(f'Range {start}-{end} completed',flush=True)
                return p
        except Exception as e:
            print(f'Range {start}-{end} retry {attempt+1}: {e}',flush=True)
        time.sleep(min(20,2**attempt))
    raise RuntimeError(f'Download incomplete for {r}')
def status(stop):
    last=prefix; t=time.time()
    while not stop.wait(10):
        cur=prefix+sum(p.stat().st_size for p in parts.glob('*.part'))
        now=time.time()
        print(f'Download {100*cur/SIZE:.1f}% ({cur/1e9:.2f}/{SIZE/1e9:.2f} GB), {(cur-last)/max(now-t,1)/1e6:.1f} MB/s',flush=True)
        last,t=cur,now
stop=threading.Event()
thread=threading.Thread(target=status,args=(stop,),daemon=True)
thread.start()
try:
    with ThreadPoolExecutor(max_workers=8) as e:
        files=list(e.map(download,ranges))
finally:
    stop.set();thread.join()
assert sum(p.stat().st_size for p in files)+prefix==SIZE
if files:
    print('Merging validated byte ranges',flush=True)
    with archive.open('ab') as f:
        for p in files:
            with p.open('rb') as inp:shutil.copyfileobj(inp,f,16*1024*1024)
    assert archive.stat().st_size==SIZE
    for p in files:p.unlink()
assert archive.stat().st_size==SIZE
h=hashlib.sha256()
with archive.open('rb') as file:
    for b in iter(lambda:file.read(16*1024*1024),b''):h.update(b)
digest=h.hexdigest()
print('ZIP SHA256',digest,flush=True)
with zipfile.ZipFile(archive) as z:
    entries=z.infolist(); total=sum(i.file_size for i in entries)
    print(f'Archive has {len(entries)} files, {total/1e9:.2f} GB expanded. Checking paths and free space.',flush=True)
    assert shutil.disk_usage(home).free>total+10*1024**3
    stage.mkdir()
    for i in entries:
        dest=(stage/i.filename).resolve()
        assert dest.is_relative_to(stage.resolve()),i.filename
        assert not (i.external_attr>>16)&0o170000==0o120000,i.filename
    done=0; last=time.time()
    for i in entries:
        z.extract(i,stage)
        done+=i.file_size
        if time.time()-last>=10:
            print(f'Extracting {100*done/total:.1f}% ({done/1e9:.2f}/{total/1e9:.2f} GB)',flush=True);last=time.time()
exe=list(stage.rglob('CarlaUE4.exe'))
assert len(exe)==1,exe
root=exe[0].parent
if root==stage:stage.rename(install)
else:
    root.rename(install)
    if not any(stage.iterdir()):stage.rmdir()
assert (install/'CarlaUE4.exe').is_file()
manifest={'version':'0.9.16','source':URL,'archive_bytes':SIZE,'archive_sha256':digest,'release_etag':ETAG,'uncompressed_bytes':total,'archive_entries':len(entries),'install_path':str(install),'client_python':str(home/'CARLA-client-0.9.16/Scripts/python.exe'),'installed_at':datetime.now(timezone.utc).isoformat(),'verification':'Archive length, complete validated ranges and archive-member CRC checked during extraction. SHA-256 recorded locally; not matched to an upstream published checksum. Simulator launch and API smoke test pending.'}
(prep/'carla_install_manifest.json').write_text(json.dumps(manifest,indent=2))
print('INSTALL COMPLETE:',install,flush=True)
print(json.dumps(manifest,indent=2),flush=True)
