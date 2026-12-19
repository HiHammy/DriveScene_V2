from pathlib import Path
import json,csv,subprocess,collections
R=Path('/home/michael/DriveScene-phase9');D=R/'docs/V2';E=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
p=D/'phase9_project_log.md';s=p.read_text()
print('MAIN LOG',len(s.splitlines()),'lines',len(s.split()),'words',p.stat().st_size,'bytes')
print('Main log headings:',[x for x in s.splitlines() if x.startswith('#')])
print('Main log tail:', '\n'.join(s.splitlines()[-22:]))
docs=sorted(D.glob('phase9*'))
md=[p for p in docs if p.is_file() and p.suffix=='.md']
print('PHASE9 Markdown',len(md),'total words',sum(len(p.read_text().split()) for p in md))
for p in md:print(p.name,len(p.read_text().split()),'words')
print('Evidence directories and entries:')
for p in docs:
 if p.is_dir():print(p.name,sum(f.is_file() for f in p.rglob('*')))
print('Commit count:',subprocess.check_output(['git','-C',str(R),'log','--format=%h %s','--','docs/V2/phase9_project_log.md']).decode().count('\n'))
for x in ['9X/supervisor/status.json','9X/collection/progress.json','9X/collection/summary.json','9X/collection/audit.json','9X/adapted/9C/holdout/predictions/progress.json','9X/fit/summary.json','9X/visibility_guard/development_summary.json','9X/stress/status.json','9X/visibility_guard/status.json']:
 p=E/x
 if not p.exists():continue
 j=json.loads(p.read_text());print(x,{k:j[k] for k in ('status','stage','episodes','frames','planned','selected','promotion','validation_gate_pass','unsupported_episodes','supported_episodes','sync_repaired_episodes') if k in j})
