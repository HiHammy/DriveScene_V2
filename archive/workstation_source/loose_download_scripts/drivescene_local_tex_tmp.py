from pathlib import Path
import urllib.request,tarfile,os
p=Path('/home/michael/.cache/drivescene-tex');p.mkdir(parents=True,exist_ok=True)
url='https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%400.15.0/tectonic-0.15.0-x86_64-unknown-linux-musl.tar.gz'
f=p/'tectonic.tar.gz'
if not (p/'tectonic').exists():
 urllib.request.urlretrieve(url,f)
 with tarfile.open(f) as a:
  m=next(m for m in a.getmembers() if m.name=='tectonic' and m.isfile())
  (p/'tectonic').write_bytes(a.extractfile(m).read())
 (p/'tectonic').chmod(0o755)
print(p/'tectonic')
