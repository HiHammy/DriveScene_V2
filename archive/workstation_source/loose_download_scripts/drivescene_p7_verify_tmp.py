from pathlib import Path
import csv,hashlib,json,collections
R=Path('/home/michael/DriveScene-phase7');S=R/'results/v2/phase7_chat_review_20261216';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase7_Review_Graphics')
def read(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=read(S/'inventory.csv');a=read(S/'review_asset_manifest.csv');bad=[z['path'] for z in r if sha(S/z['path'])!=z['sha256'] or sha(W/z['path'])!=z['sha256']]
print('INVENTORY',len(r),'BYTES',sum(int(z['bytes']) for z in r),'BAD',bad,'ASSETS',len(a),'KINDS',dict(collections.Counter(z['kind'] for z in a)))
print('GATES', (S/'plot_sources/T12.csv').read_text() if (S/'plot_sources/T12.csv').exists() else 'see table image')
print('PDF',list(W.rglob('*.pdf')))
print('TEX', (S/'equations/equations.tex').read_text().count(r'\tag{'))
