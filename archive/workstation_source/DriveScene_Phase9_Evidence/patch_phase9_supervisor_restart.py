"""Update supervisor source for explicit restart recovery, preserving live process."""
from pathlib import Path
p=Path('/home/michael/DriveScene-phase9/src/v2/phase9_remaining_supervisor.py')
s=p.read_text()
s=s.replace("subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9 checkpoint '+stage],check=True)","if subprocess.run(['git','-C',str(ROOT),'diff','--cached','--quiet']).returncode:subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9 checkpoint '+stage],check=True)")
s=s.replace("    for attempt in range(1,3):\n        status(stage,'RUNNING',attempt=attempt)","    prior=BASE/summary\n    if prior.exists() and read(prior).get('status') in ('PASS','PASS_EXECUTION'):\n        artifact(stage,summary);dump(S/(stage+'.done'),{'summary':summary,'sha256':sha(prior)});status(stage,'RECOVERED_COMPLETE');return\n    for attempt in range(1,3):\n        status(stage,'RUNNING',attempt=attempt)")
s=s.replace("    with lock.open('x') as f:f.write(str(os.getpid()))","    if lock.exists():\n        pid=int(lock.read_text());cmd=Path('/proc')/str(pid)/'cmdline'\n        if cmd.exists() and b'phase9_remaining_supervisor.py' in cmd.read_bytes():raise RuntimeError('Supervisor already active')\n        lock.rename(S/('stale_lock_'+str(time.time_ns())))\n    with lock.open('x') as f:f.write(str(os.getpid()))")
s=s.replace("        with (DOC/'phase9_project_log.md').open('a') as f:f.write('\\n# 9C-B closeout\\n'+md.read_text())","        if '# 9C-B closeout' not in (DOC/'phase9_project_log.md').read_text():\n            with (DOC/'phase9_project_log.md').open('a') as f:f.write('\\n# 9C-B closeout\\n'+md.read_text())")
s=s.replace("        subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9CB-closeout-no-geometry-promotion'],check=True)","        if subprocess.run(['git','-C',str(ROOT),'diff','--cached','--quiet']).returncode:subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9CB-closeout-no-geometry-promotion'],check=True)")
s=s.replace("            artifact('9F_'+split,'9F/'+split+'/summary.json')","            if not (S/('9F_'+split+'.done')).exists():\n                artifact('9F_'+split,'9F/'+split+'/summary.json');dump(S/('9F_'+split+'.done'),{'summary':'9F/'+split+'/summary.json','sha256':sha(BASE/'9F'/split/'summary.json')})")
compile(s,str(p),'exec')
p.write_text(s)
print('Recovery source patch validated')
