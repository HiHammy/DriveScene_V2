"""Freeze development decisions and run the predeclared test once.
This is an on-device computational job; no test access before the committed freeze."""
from pathlib import Path
import csv,json,hashlib,subprocess,time,os,sys
R=Path(__file__).resolve().parents[2];C=R/'configs/v2';V=R/'results/v2';S=R/'src/v2';D=R/'docs/V2';A=D/'artifacts/phase4_comprehensive_review_20261215'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
def js(p):return json.loads(p.read_text())
def run(*args):subprocess.run(args,cwd=R,check=True)
dev=V/'phase4p_online_development';test=V/'phase4p_online_test'
while not (dev/'summary.json').exists():
 if subprocess.run(['pgrep','-f','^/home/michael/DriveScene/.venv-phase2/bin/python -u src/v2/run_phase4p_online.py --cohort development'],stdout=subprocess.DEVNULL).returncode:raise RuntimeError('Development evaluation ended without summary; test stays sealed')
 time.sleep(5)
p=C/'phase4p_online_protocol.json';policy=js(p);split=js(C/'phase4p_frozen_split.json');d=js(dev/'summary.json');assert d['scenes']==len(split['development']) and d['cohort']=='development'
assert js(dev/'provenance.json')['protocol_sha']==sha(p)
for s in split['development']:
 folder=dev/s['name'];q=js(folder/'summary.json')
 for f,h in q['sha256'].items():assert sha(folder/f)==h
for name,h in policy['model_hashes'].items():assert sha(V/'phase4p_training'/name/'model.pt')==h
def decisions(d):
 a={r['variant']:r for r in d['single']};b={r['variant']:r for r in d['cross']}
 base=a['ds_track_a'];learned=[r for r in a.values() if r['variant'] not in ['ds_track_a','classical_raw','classical_filtered']]
 def single_ok(r):return r['HOTA']>=base['HOTA']+.01 and r['idf1']>=base['idf1'] and r['mota']>=base['mota']-.02
 eligible=[r for r in learned if single_ok(r)];best=max(eligible or learned,key=lambda r:r['HOTA'])
 old=b['small_overlap'];overlap=[b[k] for k in ['intermediate_overlap','large_overlap']]
 def cross_ok(r):return r['shared_rate']>=old['shared_rate']+.02 and r['overlap_precision']>=.9 and r['duplicates']==0
 oq=[r for r in overlap if cross_ok(r)];ob=max(oq,key=lambda r:r['shared_rate']) if oq else old
 base=b['large_overlap'];heur=b['heuristic_handoff'];hs=[r for k,r in b.items() if 'handoff' in k and k!='heuristic_handoff']
 def hand_ok(r):return r['handoff_same']+r['handoff_different']>=20 and r['handoff_precision']>=.9 and r['duplicates']==0 and r['shared_rate']>=base['shared_rate']-.02 and r['handoff_rate']>=heur['handoff_rate']+.05
 hq=[r for r in hs if hand_ok(r)];hb=max(hq,key=lambda r:r['handoff_rate']) if hq else None
 return dict(single_candidate=best['variant'],single_qualified=bool(eligible),single_selected=best['variant'] if eligible else 'ds_track_a',single_qualified_variants=[r['variant'] for r in eligible],overlap_selected=ob['variant'],overlap_qualified_variants=[r['variant'] for r in oq],handoff_candidate=hb['variant'] if hb else None,handoff_qualified_variants=[r['variant'] for r in hq],handoff_eligible_for_promotion=bool(hb and ob['variant']=='large_overlap'))
selection=C/'phase4p_frozen_test_selection.json'
assert not selection.exists() and not (V/'phase4p_test_cache').exists() and not test.exists()
q=dict(protocol_sha=sha(p),split_sha=sha(C/'phase4p_frozen_split.json'),development_summary_sha=sha(dev/'summary.json'),radial_proxy_sha=sha(V/'phase4p_pairs/metric_reliability.json'),test_scenes=[s['name'] for s in split['test']],development_decision=decisions(d),single_variants=policy['single_variants'],cross_variants=policy['cross_variants'],source_hashes={n:sha(S/n) for n in ['cache_phase4p_test.py','prepare_phase4p_test_pairs.py','run_phase4p_online.py','run_phase4p_test_pipeline.py']},scope='All previously declared variants evaluated once on test for transparency; promotion limited to development-selected variants that also meet identical test gates. No post-test selection or threshold adjustment.')
dump(selection,q);shutil_files=[]
for n in ['single_comparison.csv','cross_comparison.csv','summary.json','provenance.json']:
 target=A/('phase4p_development_'+n);assert not target.exists();target.write_bytes((dev/n).read_bytes());shutil_files.append(str(target.relative_to(R)))
log=D/'phase4_project_log.md';log.write_text(log.read_text().rstrip()+'\n\nPhase 4P: completed online development; freeze before any test cache. '+json.dumps(q['development_decision'])+'. All 23 fixed variants carried to new test for transparency. Test promotion limited to development-selected variants and predeclared gates. No further tuning.\n')
run('git','add',str(selection.relative_to(R)),str(log.relative_to(R)),*shutil_files);run('git','diff','--cached','--check');run('git','commit','-m','Freeze-Phase-4P-development-decisions-before-independent-test')
print('DEVELOPMENT FROZEN',json.dumps(q['development_decision']),flush=True)
for n,h in q['source_hashes'].items():assert sha(S/n)==h
for n,args in [('cache_phase4p_test.py',['--cohort','test']),('prepare_phase4p_test_pairs.py',[]),('run_phase4p_online.py',['--cohort','test'])]:
 print('TEST STAGE',n,flush=True);run(sys.executable,'-u',str(S/n),*args)
z=js(test/'summary.json');assert z['cohort']=='test' and z['scenes']==len(split['test'])
td=decisions(z);dd=q['development_decision']
a={r['variant']:r for r in z['single']};b={r['variant']:r for r in z['cross']}
base=a['ds_track_a'];r=a[dd['single_candidate']]
singlepass=dd['single_qualified'] and r['HOTA']>=base['HOTA']+.01 and r['idf1']>=base['idf1'] and r['mota']>=base['mota']-.02
old=b['small_overlap'];r=b[dd['overlap_selected']]
crosspass=dd['overlap_selected']!='small_overlap' and r['shared_rate']>=old['shared_rate']+.02 and r['overlap_precision']>=.9 and r['duplicates']==0
handpass=False
if dd['handoff_candidate']:
 r=b[dd['handoff_candidate']];base=b['large_overlap'];heur=b['heuristic_handoff']
 handpass=dd['handoff_eligible_for_promotion'] and crosspass and r['handoff_same']+r['handoff_different']>=20 and r['handoff_precision']>=.9 and r['duplicates']==0 and r['shared_rate']>=base['shared_rate']-.02 and r['handoff_rate']>=heur['handoff_rate']+.05
decision=dict(development=dd,test_diagnostic_rankings=td,single_pass=bool(singlepass),cross_pass=bool(crosspass),handoff_pass=bool(handpass),single_final=dd['single_candidate'] if singlepass else 'ds_track_a',cross_final=dd['overlap_selected'] if crosspass else 'retain_original_DS-Track-X',handoff_final=dd['handoff_candidate'] if handpass else 'no_promotion',test_summary_sha=sha(test/'summary.json'),selection_sha=sha(selection),scope='Provisional predeclared gate results; independent metric audit, raw evidence archive and technical review still required. No tuning.')
dump(test/'gate_results.json',decision);print('TEST GATES',json.dumps(decision),flush=True)
