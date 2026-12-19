"""Stage-7 forecast-head CPU benchmark; not end-to-end, no training or GPU."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
 os.environ[k]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import csv,json,hashlib,time,platform,sys,statistics
from pathlib import Path
import numpy as np, torch, sklearn, joblib
from torch import nn
from threadpoolctl import threadpool_limits, threadpool_info
O=Path(__file__).resolve().parent
R=Path('/home/michael/DriveScene-phase7');V=R/'results/v2';C=R/'configs/v2'
T=V/'phase67_scaling_data_test';A=V/'phase67_scaling_models'
S=V/'phase67_scaling_confirmation'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def dump(p,z):p.write_text(json.dumps(z,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Restart requires a new explicit output directory; never overwrite an observed run.
assert not (O/'protocol.json').exists()
methods=['hold','cv_kf','cv_hgb','mlp','gru','lstm','direct']
sizes=[1,128];blocks=6;reps=6;warmups=3
p=read(C/'phase67_scaling_confirmation_selection.json')
q=read(C/'phase67_scaling_model_protocol.json')
assert sha(C/'phase67_scaling_model_protocol.json')==p['model_protocol_sha']
assert sha(C/'phase67_scaling_split.json')==p['split_sha']
assert sha(R/'src/v2/phase7_temporal_train.py')==q['original_temporal_source_sha']
assert sha(R/'src/v2/phase67_scaling_models.py')==q['source_sha']
for name,h in p['model_hashes'].items():assert sha(A/name)==h,name
for name,h in read(T/'summary.json')['sha256'].items():assert sha(T/name)==h,name
for name,h in read(S/'summary.json')['sha256'].items():assert sha(S/name)==h,name
# Pre-register only before collecting timing; same scripted sample selection and all variants.
torch.set_num_threads(1);torch.set_num_interop_threads(1)
core=min(os.sched_getaffinity(0));os.sched_setaffinity(0,{core})
if os.nice(0)<10:os.nice(10-os.nice(0))
hostname=platform.node()
cpu=[x.strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')][0].split(':',1)[1].strip()
protocol=dict(status='FROZEN_BEFORE_TIMING',benchmark_scope='Resident-memory offline forecast stage, single CPU thread. All variants output six 2D future positions per window. Identical pre-sliced archived input cases; cv_kf consumes archived KF state, cv_hgb includes velocity prediction, direct includes horizon broadcast, neural includes feature normalization and world-coordinate output. Excludes model load/disk, perception, depth, tracking, feature construction, batching/queue and scoring; no end-to-end fps claim.',methods=methods,batch_sizes=sizes,blocks=blocks,repeats_per_block=reps,warmups_per_method_size=warmups,order='Cyclic Latin-style rotation and alternating reverse across repeat blocks; each method at each repeat uses identical windows.',sample_rule='For B=1, six equally spaced archival rows, for B=128, floor(i*N/128)+block index; six disjoint blocks sampled across full archived 58 scenes, no labels used for selection.',timing='perf_counter_ns and process_time_ns per invocation, after warmup; no output comparison in timed interval.',contended_rule='For each group median CPU/wall fraction must be >=0.90 and >=80% of intervals must be >=0.80. If failed no reliable wall-clock claim; retain rows and flag for rerun. The foreground job was CAPTURE before benchmarking; not an idle machine certification.',parity_tolerance=dict(rtol=0,atol_m=1e-4),cpu=cpu,platform=platform.platform(),logical_cpu=core,nice=os.nice(0),torch=torch.__version__,numpy=np.__version__,sklearn=sklearn.__version__,joblib=joblib.__version__,python=sys.version,threads=torch.get_num_threads(),selection_sha256=sha(C/'phase67_scaling_confirmation_selection.json'),archive_summary_sha256=sha(S/'summary.json'),source_sha256=sha(Path(__file__)),inputs_sha256={n:sha(T/n) for n in ('trajectory.npz','velocity.npz','trajectory_index.csv')},confirmed_model_hashes=p['model_hashes'])
dump(O/'protocol.json',protocol)
dump(O/'status.json',dict(status='STARTED'))
# Retain exact frozen source semantics, using only the Model class definition.
src=(R/'src/v2/phase7_temporal_train.py').read_text()
exec(src[src.index('class Model(nn.Module):'):src.index('torch.set_num_threads(1);')])
t=dict(np.load(T/'trajectory.npz'));v=dict(np.load(T/'velocity.npz'))
arc=dict(np.load(S/'predictions.npz'))
idx=list(csv.DictReader((T/'trajectory_index.csv').open()))
n=len(t['X']);assert n==len(idx)
models={}
for method in ('mlp','gru','lstm'):
 c=torch.load(A/f'{method}_194.pt',map_location='cpu',weights_only=False)
 m=Model(c['kind']);m.load_state_dict(c['state_dict']);m.eval();models[method]=(m,c)
vmodel=joblib.load(A/'velocity_194.joblib');dmodel=joblib.load(A/'direct_194.joblib')
def batch(ii):
 b={k:t[k][ii] for k in ('X','sequence','mask','query_times','anchor','rotation')}
 jj=t['velocity_index'][ii].astype(int)
 b.update(vkf=v['kf'][jj],vX=v['X'][jj],vQ=v['Q'][jj])
 return b
def predict(method,b):
 a=b['anchor'][:,None,:];ts=b['query_times'][:,:,None]
 if method=='hold':
  return a+ts*np.zeros_like(b['vkf'])[:,None,:]
 if method=='cv_kf':return a+ts*b['vkf'][:,None,:]
 if method=='cv_hgb':
  vel=np.einsum('nij,nj->ni',b['vQ'],vmodel.predict(b['vX']))
  return a+ts*vel[:,None,:]
 if method=='direct':
  z=np.concatenate([np.broadcast_to(b['X'][:,None,:],(len(b['X']),6,46)),ts],axis=2)
  local=dmodel.predict(z.reshape(-1,47)).reshape(-1,6,2)*ts
 else:
  m,c=models[method]
  xx=torch.from_numpy(np.clip((b['X']-c['xm'])/c['xs'],-10,10))
  sq=torch.from_numpy(np.clip((b['sequence']-c['sm'])/c['ss'],-10,10)*b['mask'][:,:,None])
  with torch.no_grad():
   local=m(xx,sq,torch.from_numpy(b['mask']),torch.from_numpy(b['query_times'])).numpy()
 return a+np.einsum('nij,ntj->nti',b['rotation'],local)
assert len(set(methods))==len(methods)
rows=[];parity=[];sample_rows=[];benchmark_start=time.monotonic()
with threadpool_limits(limits=1):
 dump(O/'threadpools.json',threadpool_info())
 # Prepare same batch arrays for all variants; measure only resident forecasting.
 cases={}
 for B in sizes:
  for bl in range(blocks):
   ii=np.array([int(bl*(n-1)/(blocks-1))]) if B==1 else (np.arange(B)*n//B+bl)%n
   cases[(B,bl)]=batch(ii)
   for j in ii:sample_rows.append(dict(batch_size=B,block=bl,row=int(j),scene=idx[j]['scene'],frame=idx[j]['frame'],track_id=idx[j]['id']))
   for method in methods:
    z=predict(method,cases[B,bl]);ref=arc[method][ii]
    err=np.max(np.abs(z-ref))
    ok=bool(np.allclose(z,ref,rtol=0,atol=1e-4,equal_nan=False))
    parity.append(dict(batch_size=B,block=bl,method=method,rows=len(ii),max_abs_coordinate_error_m=float(err),passed=ok))
    assert ok,(B,bl,method,float(err))
 write(O/'sample_manifest.csv',sample_rows);write(O/'prediction_parity.csv',parity)
 for B in sizes:
  for method in methods:
   for _ in range(warmups):predict(method,cases[B,0])
  for bl in range(blocks):
   b=cases[B,bl]
   for rep in range(reps):
    order=methods[(bl*reps+rep)%len(methods):]+methods[:(bl*reps+rep)%len(methods)]
    if rep%2:order=order[::-1]
    for order_index,method in enumerate(order):
     if time.monotonic()-benchmark_start>120:
      raise TimeoutError('Compute budget exceeded')
     cpu0=time.process_time_ns();wall0=time.perf_counter_ns()
     z=predict(method,b)
     dt=time.perf_counter_ns()-wall0;ct=time.process_time_ns()-cpu0
     assert z.shape==(B,6,2)
     rows.append(dict(method=method,batch_size=B,block=bl,repeat=rep,order=order_index,wall_ns=dt,cpu_ns=ct,cpu_wall_ratio=ct/dt))
   print('COMPLETE',B,bl,'rows',len(rows),flush=True)
write(O/'timings.csv',rows)
metrics=[]
for B in sizes:
 for method in methods:
  rr=[r for r in rows if r['method']==method and r['batch_size']==B]
  w=np.array([r['wall_ns'] for r in rr],float)/1e6;c=np.array([r['cpu_ns'] for r in rr],float)/1e6
  frac=np.array([r['cpu_wall_ratio'] for r in rr])
  good=float(np.median(frac))>=.9 and float(np.mean(frac>=.8))>=.8
  metrics.append(dict(method=method,batch_size=B,repetitions=len(rr),median_batch_ms=float(np.median(w)),q25_batch_ms=float(np.quantile(w,.25)),q75_batch_ms=float(np.quantile(w,.75)),sample_p95_batch_ms=float(np.quantile(w,.95)),median_per_window_ms=float(np.median(w)/B),median_cpu_batch_ms=float(np.median(c)),median_cpu_wall_ratio=float(np.median(frac)),fraction_intervals_cpu_wall_ge_0p8=float(np.mean(frac>=.8)),contention_gate=bool(good)))
write(O/'benchmark_summary.csv',metrics)
good=all(r['contention_gate'] for r in metrics)
status='PASS_BOUNDED_INFERENCE_MICROBENCHMARK' if good else 'CONTENTION_FLAGGED_NOT_RELIABLE_WALL_CLOCK'
dump(O/'status.json',dict(status=status,rows=len(rows),parity_checks=len(parity),parity_max_abs_error_m=max(r['max_abs_coordinate_error_m'] for r in parity),all_parity_pass=all(r['passed'] for r in parity),benchmark_seconds=time.monotonic()-benchmark_start,archived_windows=n,archive_scenes=len(p['test_scenes']),unique_sample_windows=len(set(r['row'] for r in sample_rows)),selected_sample_scenes=len(set(r['scene'] for r in sample_rows)),groups_passing_contention=sum(r['contention_gate'] for r in metrics),groups=len(metrics),scope=protocol['benchmark_scope']))
# Plot after timed work. No runtime estimates for full pipeline.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,2,figsize=(11,4.7),layout='constrained',sharey=True)
for ax,B in zip(axs,sizes):
 m=[r for r in metrics if r['batch_size']==B];yy=np.arange(len(m))
 med=np.array([r['median_per_window_ms']*1e3 for r in m]);lo=np.array([r['q25_batch_ms']/B*1e3 for r in m]);hi=np.array([r['q75_batch_ms']/B*1e3 for r in m])
 ax.errorbar(med,yy,xerr=np.stack([med-lo,hi-med]),fmt='o',capsize=3)
 ax.set_yticks(yy,[r['method'] for r in m]);ax.invert_yaxis() if B==1 else None
 ax.set_xscale('log');ax.grid(axis='x',alpha=.25);ax.set_title(f'{B} window'+('' if B==1 else 's')+' per call');ax.set_xlabel('Wall-clock median per window (µs, log scale)')
fig.suptitle('Frozen Phase 7 forecast heads — one-thread resident CPU\nIQR over 36 timed calls per method/batch; excludes upstream computation')
fig.savefig(O/'forecast_latency.png',dpi=180);plt.close(fig)
print(json.dumps(read(O/'status.json'),indent=2))
