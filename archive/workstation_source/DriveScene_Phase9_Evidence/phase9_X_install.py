from pathlib import Path
import sys, ast, py_compile, shutil
ROOT=Path('/home/michael/DriveScene-phase9'); SRC=ROOT/'src/v2'; B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Evidence')
for n in ['phase9_X_adapt.py','phase9_X_supervisor.py','phase9_X_downstream.py','phase9_X_analysis.py']:
 if (B/n).exists():shutil.copy2(B/n,SRC/n)
p=SRC/'phase9_X_adapt.py';s=p.read_text();s=s.replace("if d.exists():d.rename(d.with_name(d.name+'.partial_'+str(time.time_ns())))","if d.exists():\n    arc=X/'failed_prediction_shards';arc.mkdir(exist_ok=True);d.rename(arc/(d.parents[2].name+'_'+d.name+'_'+str(time.time_ns())))")
p.write_text(s)
# Exact frozen scorer logic is preserved, but use separate fresh paths and fresh protocol, not the consumed 9B freeze.
s=(SRC/'phase9_C_score.py').read_text()
s=s.replace('from phase9_C_predict import DATA,OUT,ROOT,sha,dump,rows','from phase9_C_predict import ROOT,sha,dump,rows\nfrom phase9_X_adapt import X,COLLECTION,M,check\nimport os\nDATA=COLLECTION\nOUT=X/os.environ["PHASE9_X_VARIANT"]/"9C"\nassert os.environ["PHASE9_X_VARIANT"] in ("original","adapted")')
start=s.index("    if a.split=='holdout':\n")
end=s.index("    work=OUT/",start)
s=s[:start]+'''    assert a.split=='holdout' and not a.smoke
    check()
    assert json.loads((COLLECTION/'summary.json').read_text())['status']=='PASS'
    for variant in ('original','adapted'):
        pp=json.loads((X/variant/'9C/holdout/predictions/progress.json').read_text())
        assert pp['status']=='PASS' and pp['frames']==3200 and pp['plan_sha256']==sha(COLLECTION/'fresh_plan.json') and pp['adapter_protocol_sha256']==sha(M/'protocol.json')
'''+s[end:]
(SRC/'phase9_X_score.py').write_text(s)
shutil.copy2('/mnt/c/Users/Michael/Downloads/DriveScene_Phase9_Preparation/phase9_X_capture.py',SRC/'phase9_X_capture.py')
for p in SRC.glob('phase9_X_*.py'):
 py_compile.compile(str(p),doraise=True); print('COMPILED',p.name)
sys.path.insert(0,str(SRC));sys.path.insert(0,'/home/michael/.cache/drivescene-yolo-py')
sys.path.insert(0,'/home/michael/.cache/drivescene-segformer-py')
import phase9_X_adapt as a
import phase9_C_predict as c
e=next(e for e in sorted(a.DATA.iterdir()) if a.cohort(e)=='fit')
R,rr,refs=a.source(e);T,d,sg,st,t,dt,rf,ro=a.load(e,rr[0],refs);b,core=a.masks(dt);feat=a.features(d,R,T,sg,b,core)
assert feat.shape==(225,400,12) and a.np.isfinite(feat).all()
assert callable(c.ex.actor.robust_object_depth)
for f,h in c.WEIGHTS.items():assert a.sha(f)==h
print('DEVELOPMENT FEATURE / RGB IMPORT / WEIGHT HASH SMOKE PASS',feat.shape)
