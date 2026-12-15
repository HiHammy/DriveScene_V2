from pathlib import Path
import csv,json,hashlib,shutil,subprocess,ast
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
R=Path('/home/michael/DriveScene-phase4');S=R/'src/v2';V=R/'results/v2';O=V/'phase4_comprehensive_review_assets';M=O/'02_measured_plots';P=O/'04_plot_source_data';F=O/'06_file_reference';W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Review_Graphics')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def write(p,rr):
 rr=list(rr)
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)),lineterminator='\n');w.writeheader();w.writerows(rr)
def js(p):return json.loads(p.read_text())
# Refine two figures after visual inspection, keeping the original content.
p=S/'export_phase4_review_conceptual.py'
t=p.read_text().replace("a.text(11,3.5,'p',ha='center',va='center',weight='bold')","a.text(11,3.5,'p',ha='center',va='center',weight='bold',zorder=6)").replace("(8,7),(-4.5,4.5,-2,6)","(8,7),(-4.5,6,-2,6)")
p.write_text(t)
# Regenerate in a separate temp directory, then update only the inspected diagrams.
temp=V/'phase4_review_graphics_qa_tmp'
assert not temp.exists()
exec(compile(t.replace("O=V/'phase4_comprehensive_review_assets'","O=V/'phase4_review_graphics_qa_tmp'"),str(p),'exec'),{})
for n in ['20_association_mlp','27_front_front_right_shared_actor','29_cross_camera_mlp']:
 for ext in ['png','svg']:shutil.copy2(temp/'01_conceptual_diagrams'/(n+'.'+ext),O/'01_conceptual_diagrams'/(n+'.'+ext))
shutil.rmtree(temp)
plt.rcParams.update({'font.family':'DejaVu Sans','mathtext.fontset':'stix','axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False})
blue='#547180';green='#459282';amber='#b68349';grey='#64748b'
rows=read(F/'measured_equation_manifest.csv')
def save(fig,n,sec,caption,src):
 for ext in ['png','svg']:
  p=M/(n+'.'+ext);fig.savefig(p,dpi=220,bbox_inches='tight',pad_inches=.15,facecolor='white');rows.append(dict(file=str(p.relative_to(O)),section=sec,kind='measured',source=src,caption=caption))
 plt.close(fig)
# Training cohort allocation (actual split manifest).
p=R/'configs/v2/phase4_iteration2_expanded_split.json';j=js(p);shutil.copy2(p,P/'24_scene_allocation_source.json')
a=[dict(cohort=k,scenes=len(j[k]),keyframes=sum(x['nbr_samples'] for x in j[k])) for k in ['train','development','fresh_development','fresh_holdout']];write(P/'24_scene_allocation_plotted.csv',a)
fig,ax=plt.subplots(figsize=(8,3.7));b=ax.barh([r['cohort'].replace('_',' ') for r in a],[r['scenes'] for r in a],color=[blue,amber,green,grey]);ax.bar_label(b,padding=4);ax.set(xlim=(0,30),xlabel='Scenes',title='Frozen second-iteration scene allocation');ax.invert_yaxis();save(fig,'24_scene_allocation','13','Scene allocation, not exported video counts.',str(p.relative_to(R)))
# Compare final candidate and raw classical across the three independent/known cohorts.
a=[]
for k,folder in [('Known development','phase4_gmc_development'),('New confirmation','phase4_gmc_confirmation'),('Final holdout','phase4_iteration3_final_holdout')]:
 p=V/folder/'comparison.csv';b={r['variant']:r for r in read(p)};a.append(dict(cohort=k,baseline=float(b['classical_raw']['HOTA']),candidate=float(b['gmc_appearance_raw']['HOTA']),source=str(p.relative_to(R))))
write(P/'25_three_cohort_hota_source.csv',a);fig,ax=plt.subplots(figsize=(8.5,4));x=np.arange(len(a))
for i,k in enumerate(['baseline','candidate']):
 b=ax.bar(x+(i-.5)*.34,[100*r[k] for r in a],.34,label=['Classical raw','DS-Track-A'][i],color=[blue,green][i]);ax.bar_label(b,fmt='%.2f',padding=3)
ax.set(xticks=x,xticklabels=[r['cohort'] for r in a],ylim=(0,52),ylabel='HOTA (%)',title='Within-cohort HOTA comparisons');ax.legend(frameon=False);save(fig,'25_three_cohort_hota','21','Do not compare different cohort scores as a longitudinal improvement.', 'See 25_three_cohort_hota_source.csv for original source paths.')
# 43/45 grid, exactly the independently verified denominator.
p=V/'phase4_crossview_confirmation/summary.json';j=js(p)['variants']['learned_070'];assert (j['shared'],j['opportunities'])==(43,45);a=[dict(opportunity_index=i+1,illustrative_success=int(i<j['shared'])) for i in range(j['opportunities'])];write(P/'26_shared_id_grid_source.csv',a);fig,ax=plt.subplots(figsize=(9,3));ax.set(xlim=(0,15),ylim=(0,3.4),aspect='equal');ax.axis('off');ax.set_title('43 / 45 shared identities: 95.56%');
for r in a:
 i=r['opportunity_index']-1;ax.add_patch(Rectangle((i%15+.1,2-i//15+.1),.8,.8,fc=green if r['illustrative_success'] else '#b96d56',ec='none'))
save(fig,'26_shared_id_grid','24','Counts only; tiles are not ordered by actual actor ID.',str(p.relative_to(R)))
write(F/'measured_equation_manifest.csv',rows)
# update source code catalog, including this supplemental script
for p in [S/'export_phase4_review_conceptual.py',Path(__file__)]:
 shutil.copy2(p,O/'07_source_scripts'/p.name)
code=read(F/'source_code_catalog.csv');by={r['file']:r for r in code}
for p in [S/'export_phase4_review_conceptual.py',Path(__file__)]:
 t=p.read_text();tree=ast.parse(t);rel=str(p.relative_to(R));by[rel]=dict(file=rel,purpose='Generate or refine explanatory and source-driven review graphics',module_docstring=ast.get_docstring(tree) or '',top_level_definitions='; '.join(x.name for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))),lines=len(t.splitlines()),sha256=sha(p))
write(F/'source_code_catalog.csv',sorted(by.values(),key=lambda r:r['file']))
q=O/'README.md';q.write_text(q.read_text()+'\n## Supplementary figure QA\n\nThe shared-camera actor and MLP diagrams were visually inspected and refined; supplemental scene-allocation, three-cohort HOTA and conditional shared-ID grid plots were added. Source files and full-precision plotted data are retained. All review illustrations are static redraws rather than exact UI exports.\n')
from PIL import Image
for p in O.rglob('*'):
 if p.suffix.lower() in ['.png','.jpg','.jpeg']:
  with Image.open(p) as im:im.verify()
manifest=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p.name not in ['inventory.csv','summary.json']]
# Include existing nested source files named summary.json/inventory.csv, excluding root only.
manifest=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file() and p not in [O/'inventory.csv',O/'summary.json']]
write(O/'inventory.csv',manifest);j=js(O/'summary.json');j.update(measured_plot_png=len(list(M.glob('*.png'))),source_code_files=len(by),files=len(manifest)+2,bytes_before_manifest=sum(r['bytes'] for r in manifest));(O/'summary.json').write_text(json.dumps(j,indent=2)+'\n')
for p in O.rglob('*'):
 if not p.is_file():continue
 d=W/p.relative_to(O)
 if not d.exists() or sha(d)!=sha(p):d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
 assert sha(d)==sha(p)
# Preserve decisions and study guide requirements in tracked project docs, no PDF.
D=R/'docs/V2';A=D/'artifacts/phase4_comprehensive_review_20261215';A.mkdir(exist_ok=False)
for p in [O/'summary.json',O/'inventory.csv',O/'README.md',F/'conceptual_manifest.csv',F/'measured_equation_manifest.csv',F/'original_graphics_index.csv',F/'source_code_catalog.csv',F/'raw_evidence_file_catalog.csv',O/'05_equations'/'equations.tex']:shutil.copy2(p,A/p.name)
note=f"""## Phase 4 comprehensive review asset preservation (2026-12-15)
User reviewed the 37-section chat technical review and approved its direction. Requires a standalone guide for a reader who has not studied Phases 1-3: explain notation, units, assumptions, mathematical symbols and dimensions, architecture selection, comparison and negative outcomes, prior component refresher, supervised vs reinforcement learning distinction, real nuScenes examples. Properly typeset equations; include file reference and source-code appendix. Include all conceptual diagrams, figures, charts and plots, with exact underlying data and source scripts. Especially preserve low/high uncertainty gate, inside/outside gate, front/front-right shared actor and MLP nodes. No new training or PDF initiated; user requested status before PDF.
Review export: {j['conceptual_png']} conceptual PNG/SVG pairs, {j['measured_plot_png']} new measured PNG/SVG pairs, {j['equation_png']} equation PNG/SVG pairs and reusable LaTeX fragments; {j['original_unique_graphics']} unique original image/plot assets including {j['original_measured_stills']} measured JPG stills (original bytes), {j['raw_catalog_entries']} raw evidence paths, {j['source_code_files']} source files cataloged. All {j['files']} review bundle files mirrored and SHA256 verified in Windows Downloads/DriveScene_Phase4_Review_Graphics; original numerical archive unchanged. Static redraws are not pixel-identical exports of chat UI. Chart inputs load saved original CSV/JSON data; conceptual examples separately labeled. Raw evidence catalog uses sampled same-name CSV schemas, not exhaustive per-file field semantics. Original data/weights remain external; local archive not independent backup.
Training verified from exact split configs: single-camera 26 train scenes/1046 keyframes, 9982 pairs; 525 development pairs; ranking uses 2749 within-track comparisons; cross-view 8 train scenes/321 keyframes,613 pairs/70 positives; handoff345 pairs/33 positives. Whole 850-scene dataset not used. No RL performed. Larger training is a possible future experiment only, with newly sealed recording-log-disjoint evaluation data. No Phase 5.
"""
for n,extra in [('phase4_project_log.md',note),('user_requirements_and_continuity.md',note),('final_report_context_notes.md',note)]:
 p=D/n;p.write_text(p.read_text().rstrip()+'\n\n'+extra.rstrip()+'\n')
cmd=['git','-C',str(R)];paths=[str(p.relative_to(R)) for p in [S/'export_phase4_review_conceptual.py',S/'export_phase4_review_measured.py',S/'archive_phase4_comprehensive_review.py',Path(__file__),D/'phase4_project_log.md',D/'user_requirements_and_continuity.md',D/'final_report_context_notes.md',A]]
subprocess.run(cmd+['add']+paths,check=True);subprocess.run(cmd+['diff','--cached','--check'],check=True);subprocess.run(cmd+['commit','-m','Preserve-Phase-4-comprehensive-visual-review-and-file-reference'],check=True)
print('FINAL REVIEW VERIFIED',json.dumps(j),flush=True);print(subprocess.check_output(cmd+['status','--short','--branch'],text=True));print('COMMIT',subprocess.check_output(cmd+['rev-parse','--short','HEAD'],text=True).strip())
