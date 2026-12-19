from pathlib import Path
import csv,json,hashlib,shutil,subprocess
from PIL import Image
B=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit');R=Path('/home/michael/DriveScene-phase9');D=R/'docs/V2/phase11_swarm_evidence'
def read(p):return json.loads(p.read_text())
def rows(p):
 with p.open(newline='') as f:return sum(1 for _ in csv.DictReader(f))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
paths=[]
def cp(src,dest):
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dest);paths.append(str(dest.relative_to(R)))
records={}
# Independent verification of actual completed outputs (other agents' results).
for name,scope,marker,expected,files,script in [
 ('swarm_original_carla','original_carla','summary.json','PASS_NUMERIC_DESCRIPTIVE_REVIEW_PENDING',['protocol.json','summary.json','actor_funnel_by_condition.csv','paired_scenario_contrasts.csv','decision_tradeoff.csv','actor_support_funnel.png','risk_decision_tradeoff.png','input_provenance.csv'],B/'phase11_swarm_original_carla.py'),
 ('swarm_propagation','error_propagation','summary.json','PASS_NUMERICAL_REVIEW',['summary.json','protocol.json','trajectory_strata.csv','paired_log_bootstrap.csv','phase8_uncertainty_strata.csv','phase8_uncertainty_paired_bootstrap.csv','numeric_parity.csv','input_provenance.csv','trajectory_error_decomposition.png','phase8_coverage_by_anchor_error.png'],B/'swarm_propagation/phase11_propagation.py'),
 ('swarm_benchmark','forecast_benchmark','status.json','PASS_BOUNDED_INFERENCE_MICROBENCHMARK',['status.json','protocol.json','README.md','benchmark_summary.csv','timings.csv','prediction_parity.csv','sample_manifest.csv','threadpools.json','forecast_latency.png'],B/'swarm_benchmark/benchmark.py'),
 ('swarm_reproduction','motion_reproduction','status.json','PASS_SEALED_MOTION_REPRODUCTION',['status.json','protocol.json','verification.json','README.md','replay.log'],B/'swarm_reproduction/run_motion_replay.py')]:
 p=B/name;z=read(p/marker);assert z['status']==expected,(name,z['status'])
 out=D/scope;cp(script,R/'src/v2'/('phase11_swarm_'+script.name if script.name in ('benchmark.py','run_motion_replay.py') else script.name))
 for n in files:
  f=p/n;assert f.is_file() and f.stat().st_size>0,f
  if f.suffix=='.png':
   with Image.open(f) as im:im.verify()
  cp(f,out/n)
 # Raw data and original reproducibility replay outputs retained locally, cataloged with hashes.
 m=[]
 for f in sorted(p.rglob('*')):
  if not f.is_file() or 'raw_replay' in f.parts or '__pycache__' in f.parts:continue
  if f.suffix not in ('.csv','.png','.json','.py','.md','.log','.npz'):continue
  m.append(dict(relative_path=str(f.relative_to(p)),bytes=f.stat().st_size,sha256=sha(f),rows=rows(f) if f.suffix=='.csv' else None))
 q=out/'local_manifest.json';q.write_text(json.dumps(m,indent=2));paths.append(str(q.relative_to(R)));records[scope]=dict(status=z['status'],files_hashed=len(m))
# Parity details and actual support row counts, not repeated-frame independent claims.
assert rows(B/'swarm_original_carla/matched_actor_funnel.csv')==2796
assert rows(B/'swarm_propagation/trajectory_window_errors.csv')==18002
assert rows(B/'swarm_propagation/phase8_uncertainty_window_join.csv')==23676
assert rows(B/'swarm_benchmark/timings.csv')==504
assert read(B/'swarm_reproduction/status.json')['all_primary_files_byte_identical']
q=D/'README.md';q.write_text("""# Swarm evidence checkpoint — Phases 11/12
All experiments here were executed on the workstation without competing for GPU inference. Inputs came from immutable retained ledgers and frozen checkpoints. Raw outputs remain local at C:/Users/Michael/Downloads/DriveScene_Phase11_Audit; manifests give their exact paths relative to each named swarm directory. No Phase11 or Phase12 closure yet.

Original CARLA holdout (80 episodes, 40 paired scenarios): 2,796 eligible actor-frame rows; 2,678 raw detections matched and 2,629 DS-Track-A matched (in this cohort, 49 raw-only and no track-only); 2,531 scored motion histories and 2,195 supported future labels/uncertainty rows. These are matched records, not 2,796 independent actors. HGB vs CV-KF absolute ADE 12.73 -> 10.97 m while displacement ADE worsens 1.61 -> 2.97 m; CV-KF true-anchor diagnostic 1.61 m, oracle velocity alone worsens absolute ADE. Errors may cancel; no attribution solely to depth. Conditioned ellipse smaller (539 vs 1,513 m2) at 100% joint coverage on scored windows, but exact intersection missed 11/90 positive actual-disk rows versus 0/90 for outer intersection at substantially more false positives. Decision intersection is not risk probability, uncertainty scored only on matched future labels, no safety conclusion.

Error propagation: 18,002 method-window rows and 23,676 uncertainty rows across two separate NuScenes cohorts with no overlap in scenes or logs. Exact per-window squared-error decomposition, not additive ADE. Phase7 CV-HGB anchor squared contribution / absolute squared error ~78.4%; cross terms remain explicit and can be negative. Phase8 transfer conditioned-ellipse coverage 93.0% overall but 76.6% at reference anchor error >=10 m. This stratum uses truth labels; never an operational filter. All 169 numeric checks passed.

CPU-only bounded forecast-stage benchmark: 504 calls, 84 parity checks, 14 contention gates passed, 773 unique windows in 51 scenes. Includes only resident forecast stage, not end-to-end pipeline FPS; CV-KF consumes precomputed state, CV-HGB includes velocity model. Timing noise varies with hardware/system load.

Phase12 second original evaluator replay: same host, 58 scenes, 2,327 frames, 7,835 available metric observations and five fixed estimators. 723,857 numerical fields verified, four primary CSVs byte-identical; 232 historical manifest inputs independently hashed, no mutation. This begins from archived actor observations, not raw images or an independent machine. Motion baseline negative result preserved. The first Phase7 feature-to-trajectory reproduction is separately documented.

The fresh Phase9 expansion, raw-image reproduction, personal-footage Phase10 and full causal/qualitative review are outstanding. Do not interpret completed numerical execution as generalization or deployment acceptance.
""");paths.append(str(q.relative_to(R)))
q=D/'checkpoint_status.json';q.write_text(json.dumps(records,indent=2));paths.append(str(q.relative_to(R)))
subprocess.run(['git','-C',str(R),'add','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'commit','-m','Consolidate verified swarm CARLA diagnostics, error decomposition and CPU reproduction','--',*paths],check=True)
subprocess.run(['git','-C',str(R),'status','--short'],check=True)
print('Verified',json.dumps(records))
