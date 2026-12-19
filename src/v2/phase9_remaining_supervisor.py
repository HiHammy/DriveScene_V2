"""Persistent, bounded 9D–9H supervisor. No API/ChatGPT dependency.
Local process can finish fixed authorized numerical stages after chat interruption.
"""
import os,sys,time,json,subprocess,shutil,hashlib,csv,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; SRC=ROOT/'src/v2';DOC=ROOT/'docs/V2'
BASE=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
S=BASE/'phase9_supervisor';S.mkdir(exist_ok=True)
lock=S/'supervisor.lock'
def dump(p,x):
    q=p.with_suffix('.tmp');q.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n');q.replace(p)
def read(p):return json.loads(p.read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for x in iter(lambda:f.read(1048576),b''):h.update(x)
    return h.hexdigest()
def status(stage,state,**kw):
    data=dict(stage=stage,status=state,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_s=time.monotonic()-start,**kw);dump(S/'status.json',data)
    with (S/'events.jsonl').open('a') as f:f.write(json.dumps(data)+'\n')
    print(json.dumps(data),flush=True)
def artifact(stage,summary):
    source=BASE/summary;data=read(source);assert data['status'] in ('PASS','PASS_EXECUTION')
    out=DOC/'phase9_remaining_evidence';out.mkdir(exist_ok=True)
    shutil.copy2(source,out/(stage+'.json'))
    # Compact file manifest for stage output folder, without copying bulky raw data.
    root=source.parent
    with (out/(stage+'_manifest.csv')).open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['relative_path','bytes','sha256'])
        for p in sorted(root.rglob('*')):
            if p.is_file():w.writerow([str(p.relative_to(root)),p.stat().st_size,sha(p)])
    log=DOC/'phase9_project_log.md'
    with log.open('a') as f:f.write('\n- '+stage+' executed and summary QA marker read; canonical Windows evidence '+str(root)+'; per-file SHA-256 evidence manifest retained. Numerical execution is not scientific performance acceptance.\n')
    subprocess.run(['git','-C',str(ROOT),'add',str(out/(stage+'.json')),str(out/(stage+'_manifest.csv')),str(log)],check=True)
    if subprocess.run(['git','-C',str(ROOT),'diff','--cached','--quiet']).returncode:subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9 checkpoint '+stage],check=True)
def archive(p,stage,attempt):
    if not p.exists():return
    dest=S/'failed_attempts'/stage/str(attempt)/p.name
    dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists()
    shutil.move(str(p),str(dest))
def run(stage,script,args,summary,cleanup):
    if (S/(stage+'.done')).exists():
        assert (BASE/summary).exists()
        status(stage,'ALREADY_VERIFIED');return
    prior=BASE/summary
    if prior.exists() and read(prior).get('status') in ('PASS','PASS_EXECUTION'):
        artifact(stage,summary);dump(S/(stage+'.done'),{'summary':summary,'sha256':sha(prior)});status(stage,'RECOVERED_COMPLETE');return
    for attempt in range(1,3):
        status(stage,'RUNNING',attempt=attempt)
        remain=deadline-time.monotonic()
        if remain<=0:raise TimeoutError('8h budget exhausted')
        with (S/(stage+'_attempt'+str(attempt)+'.log')).open('a') as f:
            result=subprocess.run([sys.executable,'-u',str(SRC/script),*args],stdout=f,stderr=subprocess.STDOUT,timeout=remain,cwd=ROOT)
        if result.returncode==0 and (BASE/summary).exists() and read(BASE/summary).get('status') in ('PASS','PASS_EXECUTION'):
            artifact(stage,summary);dump(S/(stage+'.done'),{'summary':summary,'sha256':sha(BASE/summary)});status(stage,'PASS_EXECUTION');return
        status(stage,'FAILED_ATTEMPT',attempt=attempt,returncode=result.returncode)
        if attempt==2:raise RuntimeError('Repeated stage execution failure '+stage)
        # preserve all partial outputs, not overwrite original evidence, resume complete shards when possible.
        for glob in cleanup:
            for p in BASE.glob(glob):archive(p,stage,attempt)
def main():
    global start,deadline
    if lock.exists():
        pid=int(lock.read_text());cmd=Path('/proc')/str(pid)/'cmdline'
        if cmd.exists() and b'phase9_remaining_supervisor.py' in cmd.read_bytes():raise RuntimeError('Supervisor already active')
        lock.rename(S/('stale_lock_'+str(time.time_ns())))
    with lock.open('x') as f:f.write(str(os.getpid()))
    start=time.monotonic();deadline=start+8*3600
    try:
        assert read(BASE/'9C-B/progress.json')['status']=='PASS'
        assert read(BASE/'9C-B/attempt2/summary.json')['status']=='PASS_EXECUTION'
        out=DOC/'phase9_remaining_evidence';out.mkdir(exist_ok=True)
        for name in ['summary.json','fit.json','attempt2/summary.json']:
            shutil.copy2(BASE/'9C-B'/name,out/('9CB_'+name.replace('/','_')))
        md=DOC/'phase9_CB_disposition.md'
        md.write_text("""# 9C-B geometry attribution and bounded recovery
Development diagnostics complete: 40 episodes, 1600 frames; fixed paired episode 00/01 fit and 02/03 validation. On validation the exact frozen free/occupied recall was 0.0089%/2.73%. Same-lattice oracle depth with original gates gave 28.81%/24.87%; without semantic gates 88.96%/25.14%. Thus depth, semantics and box-surface support contribute. Fit-monotonic improved depth MAE 8.28→6.15 m and occupied recall to 25.37%, but free recall only 13.80% and false FREE at supported actor surface increased to 1.69%. Causal ground scale improved recall further but false FREE 9.17%. Second attempt flat-plane and box-contact gave ~23%/6.36% free/occupied recall, false FREE ~5.3%. Neither attempt justifies performance promotion or a fresh confirmation collection: meaningful errors remain. Retain original Phase 9C pipeline as frozen diagnostic input for 9D–G. No correction evaluated on consumed holdout. This is not a proof of sensor or architecture validity; no deployment or control. A fresh CARLA collection is required before testing any promoted correction. 9C-B per-frame CSV and fit parameters preserved at canonical evidence root.
""")
        if '# 9C-B closeout' not in (DOC/'phase9_project_log.md').read_text():
            with (DOC/'phase9_project_log.md').open('a') as f:f.write('\n# 9C-B closeout\n'+md.read_text())
        subprocess.run(['git','-C',str(ROOT),'add',str(md),str(DOC/'phase9_project_log.md'),str(out/'9CB_summary.json'),str(out/'9CB_fit.json'),str(out/'9CB_attempt2_summary.json')],check=True)
        if subprocess.run(['git','-C',str(ROOT),'diff','--cached','--quiet']).returncode:subprocess.run(['git','-C',str(ROOT),'commit','-m','Phase9CB-closeout-no-geometry-promotion'],check=True)
        for split in ('development','holdout'):
            run('9D_'+split+'_predict','phase9_D_transfer.py',[split,'predict'],'9D/'+split+'/predictions/progress.json',['9D/'+split+'/predictions/*.partial'])
            run('9D_'+split+'_score','phase9_D_transfer.py',[split,'score'],'9D/'+split+'/evaluation/summary.json',['9D/'+split+'/evaluation'])
        for split in ('development','holdout'):
            run('9E_'+split+'_predict','phase9_EFG_transfer.py',['predict',split],'9E/'+split+'/predictions/summary.json',['9E/'+split+'/predictions'])
            run('9EF_'+split+'_score','phase9_EFG_transfer.py',['score',split],'9E/'+split+'/evaluation/summary.json',['9E/'+split+'/evaluation','9F/'+split])
            if not (S/('9F_'+split+'.done')).exists():
                artifact('9F_'+split,'9F/'+split+'/summary.json');dump(S/('9F_'+split+'.done'),{'summary':'9F/'+split+'/summary.json','sha256':sha(BASE/'9F'/split/'summary.json')})
        run('9G_integrated','phase9_EFG_transfer.py',['integrate'],'9G/summary.json',['9G'])
        run('9H_exports','phase9_H_review.py',[],'9H/summary.json',['9H'])
        status('9H','NUMERICAL_AND_EXPORTS_COMPLETE_REVIEW_PENDING',note='No PDF or Phase10. Review actual plots/videos and scientific results before final closeout.')
    except Exception as e:
        status('supervisor','STOPPED_WITH_ERROR',error=repr(e));raise
    finally:lock.unlink()
if __name__=='__main__':main()
