from pathlib import Path
import csv,json,hashlib
R=Path('/home/michael/DriveScene-phase7');W=Path('/mnt/c/Users/Michael/Downloads')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
for folder in ['DriveScene_Phase7_Evidence','DriveScene_Phase67_Scaling_Evidence']:
 p=W/folder;rows={}
 for inv in sorted(p.glob('*inventory.csv')):
  for r in csv.DictReader(inv.open()):
   if r['path'] in rows:assert rows[r['path']]['sha256']==r['sha256'],r['path']
   rows[r['path']]=r
 bad=[];wb=0;ws=0
 for n,r in rows.items():
  a=p/n; b=R/n
  if not a.is_file() or sha(a)!=r['sha256']:bad.append('Windows:'+n)
  else:wb+=1
  if not b.is_file() or sha(b)!=r['sha256']:bad.append('WSL:'+n)
  else:ws+=1
 print(folder,len(rows),wb,ws,sum(int(x['bytes']) for x in rows.values()),'bad',len(bad),bad[:12],flush=True)
