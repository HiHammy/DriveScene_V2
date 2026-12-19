"""Verify decode of all report PNGs and hash the finalized review folder."""
from pathlib import Path
import csv, hashlib, cv2
R=Path(__file__).resolve().parent
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def main():
    rows=[]
    for p in sorted(R.rglob('*')):
        if not p.is_file() or p.name=='review_manifest.csv' or '__pycache__' in p.parts: continue
        w=h=''
        if p.suffix.lower()=='.png':
            im=cv2.imread(str(p))
            assert im is not None and im.size,p
            h,w=im.shape[:2]
        rows.append((p.relative_to(R).as_posix(),p.stat().st_size,digest(p),w,h))
    with (R/'review_manifest.csv').open('w',newline='') as f:
        writer=csv.writer(f); writer.writerow(['relative_path','bytes','sha256','width_px','height_px']); writer.writerows(rows)
    print(f'{len(rows)} files hashed; {sum(bool(r[3]) for r in rows)} PNGs decoded; {sum(r[1] for r in rows):,} bytes')
if __name__=='__main__': main()
