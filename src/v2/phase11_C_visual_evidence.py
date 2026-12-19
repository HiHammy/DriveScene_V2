"""Exact-frame failure review graphics from retained data, no new model inference."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import csv,json,hashlib,shutil,textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
H=Path('/home/michael');A=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase11_Audit/11A')
V=A/'failure_visual_review';V.mkdir(exist_ok=True);raw=V/'raw_camera_private';raw.mkdir(exist_ok=True)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def txt(ax,r):
 ax.axis('off')
 s=r['observation']+'\n\nResearch priority: '+r['severity']+'\n\nPossible downstream effect (not proven causal): '+r['possible_downstream_effect']+'\n\nNext review: '+r['next_experiment']
 ax.text(.02,.98,textwrap.fill(s,width=45,replace_whitespace=False),va='top',ha='left',fontsize=10,transform=ax.transAxes)
def frame(r,n):
 i=int(r['phase']);name={6:'phase6_test_cache',7:'phase67_scaling_test_cache',8:'phase8G_transfer_test_cache'}[i]
 fp=H/f'DriveScene-phase{i}/results/v2'/name/r['scene']/'frames.csv'
 assert fp.exists(),fp
 m=[x for x in read(fp) if x['frame']==r['frame'] and x['camera']=='CAM_FRONT'];assert len(m)==1
 m=m[0]
 if i in (7,8):assert m['sample_token']==r['reference_key'].split('/')[0]
 ip=H/'datasets/nuscenes_trainval'/m['image'];assert ip.is_file() and sha(ip)==m['sha256']
 dst=raw/(n+'.jpg');shutil.copy2(ip,dst);assert sha(dst)==m['sha256']
 return dst,m,fp
def main():
 rr=read(A/'failure_review_shortlist.csv');out=[]
 data=H/'DriveScene-phase7/results/v2/phase67_scaling_data_test';pred=H/'DriveScene-phase7/results/v2/phase67_scaling_confirmation/predictions.npz'
 ix=read(data/'trajectory_index.csv');index={(r['scene'],r['frame'],r['id']):i for i,r in enumerate(ix)}
 with np.load(data/'trajectory.npz',allow_pickle=False) as z:ref=z['reference'];ra=z['reference_anchor'];anchor=z['anchor']
 with np.load(pred,allow_pickle=False) as z:fore={n:z[n] for n in ('cv_kf','cv_hgb','lstm')}
 for k,r in enumerate(rr):
  i=int(r['phase']);n=f'R{k+1:03d}_P{i}_{r["scene"]}';f=V/(n+'.png');record=dict(review_id=n,phase=i,scene=r['scene'],frame=r['frame'],failure_type=r['failure_type'],visual_status='PENDING')
  if i==3:
   p=H/'DriveScene-phase3/results/v2/phase3_independent_validation'
   matches=list((p/'frames').glob('*'+r['reference_key']+'.npz'));assert len(matches)==1
   zpath=matches[0]
   with np.load(zpath,allow_pickle=False) as z:
    state=z['state'];rf=z['reference_free'];ro=z['reference_occupied'];refs=np.zeros_like(state);refs[rf]=1;refs[ro]=2
    false=(state==1)&ro
    assert np.sum(false)>0 and abs(float(false.sum()/ro.sum())-float(r['value']))<1e-9
    # Original occupancy state and sparse reference preserved; false-free cells in magenta.
    display=state.copy();display[false]=3
   cm=ListedColormap(['#d1d5db','#2ca25f','#d73027','#a21caf'])
   fig,axs=plt.subplots(1,3,figsize=(12,5))
   axs[0].imshow(display,origin='lower',cmap=cm,vmin=0,vmax=3);axs[0].set_title('Saved predicted grid')
   axs[1].imshow(refs,origin='lower',cmap=cm,vmin=0,vmax=3);axs[1].set_title('Sparse reference grid')
   for ax in axs[:2]:ax.set_xlabel('Stored grid column');ax.set_ylabel('Stored grid row')
   txt(axs[2],r)
   fig.legend(handles=[Patch(color='#d1d5db',label='Unknown'),Patch(color='#2ca25f',label='Free'),Patch(color='#d73027',label='Occupied'),Patch(color='#a21caf',label='False FREE')],loc='lower center',ncol=4)
   fig.suptitle(f'Actual archived arrays | {n}');fig.tight_layout(rect=(0,.08,1,.95));fig.savefig(f,dpi=170);plt.close(fig)
   record.update(visual_status='EXACT_SAVED_GRID_AND_REFERENCE',source=str(zpath),source_sha256=sha(zpath),visual=str(f),visual_sha256=sha(f))
  elif i in (6,7,8):
   img,m,fp=frame(r,n)
   if i==7:
    idx=index[(r['scene'],r['frame'],r['actor_id'])];assert ix[idx]['reference_id']==r['reference_key'].split('/')[1]
    origin=ra[idx];fig,axs=plt.subplots(1,3,figsize=(15,5),gridspec_kw={'width_ratios':[1.35,1,1]})
    ax=axs[1];a=ref[idx]-origin;ax.plot(a[:,0],a[:,1],'-o',label='Reference',lw=2,color='black')
    for name,color in [('cv_kf','#b45309'),('cv_hgb','#2563eb'),('lstm','#16a34a')]:
     q=fore[name][idx]-origin;ax.plot(q[:,0],q[:,1],'-o',ms=3,label=name,color=color)
    a=anchor[idx]-origin;ax.scatter([0,a[0]],[0,a[1]],marker='x',s=70,color=['black','#2563eb']);ax.set_aspect('equal',adjustable='datalim');ax.set_xlabel('World X offset (m)');ax.set_ylabel('World Y offset (m)');ax.set_title('Saved 3 s forecasts');ax.legend(fontsize=7);ax.grid(alpha=.2);txt(axs[2],r)
    record.update(trajectory_npz=str(pred),trajectory_npz_sha256=sha(pred),reference_npz=str(data/'trajectory.npz'),reference_npz_sha256=sha(data/'trajectory.npz'),array_row=idx)
   else:
    fig,axs=plt.subplots(1,2,figsize=(12,5),gridspec_kw={'width_ratios':[1.6,1]});txt(axs[1],r)
   axs[0].imshow(plt.imread(img));axs[0].axis('off');axs[0].set_title('Actual matching CAM_FRONT keyframe (unannotated)')
   fig.suptitle(f'{n} | frame {r["frame"]} | actor {r["actor_id"]}');fig.tight_layout();fig.savefig(f,dpi=160);plt.close(fig)
   record.update(visual_status='EXACT_FRAME_CONTEXT_AND_SAVED_METRIC'+('_WITH_TRAJECTORIES' if i==7 else ''),sample_token=m['sample_token'],camera_sha256=m['sha256'],camera_private=str(img),metadata_source=str(fp),metadata_sha256=sha(fp),visual=str(f),visual_sha256=sha(f))
  else:
   record.update(visual_status='AGGREGATE_OR_CROSSVIEW_EVENT_NEEDS_EXACT_PROVENANCE',note='Do not substitute arbitrary footage for this event')
  out.append(record)
 with (V/'visual_provenance.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in out for k in r)));w.writeheader();w.writerows(out)
 summary=dict(status='PASS_EXECUTION_VISUAL_REVIEW_PENDING',requested=len(rr),rendered=sum('visual' in r for r in out),unresolved=sum('visual' not in r for r in out),verified_raw_cameras=sum('camera_sha256' in r for r in out),scope='Exact saved model/reference arrays and hash-verified original nuScenes camera frames. Raw imagery not exported for public distribution; no added inference. Camera frames in P6/8 are context, not actor projections; P7 actual arrays plotted in world offsets, not camera overlay. Aggregate or unresolved cross-view failures remain pending.')
 (V/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':main()
