from pathlib import Path
import csv,json,hashlib,shutil,ast,collections
from PIL import Image
R=Path('/home/michael/DriveScene-phase4');V=R/'results/v2';S=R/'src/v2'
O=V/'phase4_comprehensive_review_assets';F=O/'06_file_reference';P=O/'04_plot_source_data'
W=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Review_Graphics');raw=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Evidence')
assert not W.exists()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4194304),b''):h.update(b)
 return h.hexdigest()
def write(p,rr):
 rr=list(rr)
 if not rr:return
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rr for k in r)),lineterminator='\n');w.writeheader();w.writerows(rr)
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
# All archived original graphics, not just the subset shown in chat. Preserve original bytes.
# Traverse WSL outputs and planning folder rather than the slower Windows raw mirror.
plan=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase4_Planning_Graphics')
roots=[plan]+[p for p in sorted(V.glob('phase4*')) if p.is_dir() and p!=O]
seen={};original=[]
for base in roots:
 for p in sorted(base.rglob('*')):
  if not p.is_file() or p.suffix.lower() not in ['.png','.svg','.jpg','.jpeg']:continue
  h=sha(p);kind='original measured still' if p.suffix.lower() in ['.jpg','.jpeg'] else 'original preserved graphic'
  if h not in seen:
   d=O/('03_original_measured_images' if kind=='original measured still' else '08_original_preserved_graphics')/base.name/p.relative_to(base);d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d);assert sha(d)==h;seen[h]=d
  original.append(dict(original=str(p),preserved=str(seen[h].relative_to(O)),sha256=h,bytes=p.stat().st_size,kind=kind))
write(F/'original_graphics_index.csv',original)
for base in [plan,V/'phase4_iteration2_review',V/'phase4_iteration3_review',V/'phase4_final_holdout']:
 for p in base.rglob('*.csv'):
  if ('source' not in p.name and 'plot_source_data' not in str(p)) or 'inventory' in p.name:continue
  d=P/'original_plot_sources'/base.name/p.relative_to(base);d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
print('Original graphics unique',len(seen),'source references',len(original),flush=True)
# Inventory all numerical files and exact headers. The large raw archive is referenced, not duplicated.
def describe(p):
 n=p.name.lower();e=p.suffix.lower()
 if e=='.npz':return 'Compressed NumPy arrays; numerical model outputs or training arrays. Inspect named arrays, shapes and dtypes.'
 if e=='.npy':return 'NumPy array, typically appearance embeddings; join using detection_labels.csv.'
 if e in ['.pt','.pth']:return 'PyTorch model checkpoint, trained weights and metadata.'
 if e=='.mp4':return 'Measured sequence visualization; playback rate is not inference throughput.'
 if e in ['.png','.jpg','.jpeg','.svg']:return 'Visual artifact; see parent experiment and figure manifest for provenance.'
 for keys,desc in [
 (('detection_labels',),'Detection-to-embedding and/or reference label mapping.'),
 (('training_history','training_loss'),'Epoch-by-epoch training and development loss.'),
 (('pair_predictions','predictions','scored_'),'Model or association scores and keys for verification.'),
 (('training_pairs','candidate_pairs','handoff_candidates','ranking_pair'),'Association examples, features, labels or row indices.'),
 (('candidate_costs','_costs'),'Track/detection association costs and gating decisions.'),
 (('_states','covariance'),'Track states, uncertainty/covariance and lifecycle snapshots.'),
 (('_events','match_events'),'Matching events, misses, unmatched outputs, switches and fragments.'),
 (('_tracks','local_tracks','global_ids'),'Track IDs, bounding-box coordinates and source detections.'),
 (('frame_geometry','calibration','ego_pose'),'Calibration and timestamp-specific camera/ego geometry.'),
 (('motion_estimates',),'Background motion transform coefficients, validity and quality.'),
 (('per_frame_runtime',),'Stage and total latency in milliseconds per frame execution.'),
 (('reference','annotation'),'Projected reference observations, persistent instance IDs, visibility or eligibility.'),
 (('detections','detector'),'Frozen detection observations or configuration (box, class, confidence).'),
 (('frames','timestamp','source_image_hash'),'Frame metadata, camera paths, timestamps and/or hashes.'),
 (('reliability','uncertainty','residual'),'Metric residuals, empirical bounds or uncertainty proxy.'),
 (('links','link_events'),'Cross-camera link candidates, accepted links and verification status.'),
 (('comparison','metrics','summary','breakdown'),'Aggregate or grouped measured results; scope in parent experiment.'),
 (('inventory','manifest','provenance','verification','sha256'),'Inventory, verification or model/data provenance.'),
 (('split','selection','config','requirements'),'Split, frozen configuration, selection rule or dependencies.'),
 (('source',),'Plotting or reproducibility inputs.'),
 (('readme',),'Experiment instructions, scope and limitations.')]:
  if any(k in n for k in keys):return desc
 if e=='.py':return 'Python implementation, evaluator, exporter or audit; see source-code catalog.'
 return 'Experiment-specific artifact; inspect parent README, header and source code.'
# Use Windows inventory as authority for physical paths and size. Headers are read once per basename
# and folder/schema family to avoid thousands of redundant remote reads; per-file headers marked sampled.
headers={};files=[]
for p in sorted(raw.rglob('*')):
 if not p.is_file():continue
 key=(p.relative_to(raw).parts[0],p.name)
 header='';status=''
 if p.suffix.lower()=='.csv':
  if key not in headers:
   try:
    with p.open(encoding='utf-8-sig') as f:headers[key]=f.readline(4096).strip()
   except Exception:headers[key]='unavailable'
   status='read this file'
  else:status='same-name schema sample; verify individual header if needed'
  header=headers[key]
 files.append(dict(relative_path=str(p.relative_to(raw)),bytes=p.stat().st_size,format=p.suffix.lower(),purpose=describe(p),csv_columns=header,header_status=status))
write(F/'raw_evidence_file_catalog.csv',files)
print('Raw archive catalog complete',len(files),'paths',flush=True)
def purpose(n):
 a=n.removesuffix('.py')
 if a.startswith('drivescene_tracker'):return 'Core tracking implementation: '+a.replace('_',' ')
 for pre,verb in [('archive_','Mirror evidence, preserve provenance and verify archive'),('audit_','Audit measured data, errors or feasibility'),('benchmark_','Controlled computational timing'),('cache_','Cache detector, geometry or appearance inputs'),('export_','Generate explanatory or measured graphics'),('merge_','Combine frozen cached input datasets'),('prepare_','Prepare split or projected reference'),('run_','Execute experiment or evaluation'),('select_','Apply frozen architecture-selection rule'),('train_','Supervised model training and online evaluation'),('verify_','Independently check metrics, hashes or evidence')]:
  if a.startswith(pre):return verb+': '+a[len(pre):].replace('_',' ')
 return 'Diagnostic evaluation and reference matching utilities.'
code=[]
for p in sorted(list(S.glob('*phase4*.py'))+list(S.glob('drivescene_tracker*.py'))):
 txt=p.read_text();tree=ast.parse(txt);doc=ast.get_docstring(tree) or '';defs=[x.name for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))]
 code.append(dict(file=str(p.relative_to(R)),purpose=purpose(p.name),module_docstring=doc,top_level_definitions='; '.join(defs),lines=len(txt.splitlines()),sha256=sha(p)));shutil.copy2(p,O/'07_source_scripts'/p.name)
write(F/'source_code_catalog.csv',code)
for n in ['phase4_iteration2_expanded_split.json','phase4_iteration2_crossview_split.json','phase4_iteration3_final_selection.json','phase4_research_disposition.json']:shutil.copy2(R/'configs/v2'/n,F/n)
# Include exact saved source configs and the numerical summary inputs in the final index.
doc=['# DriveScene V2 Phase 4: file reference and reproduction map','','Author: Michael Arrant. Prepared before PDF; no new inference or training.','','The review graphics are static redraws of chat diagrams, not pixel-identical exports. Original experimental plots and actual nuScenes stills are preserved separately. Measured figures read archived CSV/JSON sources; conceptual figures are labeled. Equations are vector/PNG mathematical typesetting plus TeX fragments. No PDF compiled.','','## Where to begin','','- 01_conceptual_diagrams: standalone illustrations, state estimation, gating, learned association, camera overlap.','- 02_measured_plots: source-driven figures. 04_plot_source_data includes exact inputs and derived tables.','- 03_original_measured_images: actual camera overlays, not generated images.','- 05_equations: PNG/SVG plus equations.tex, indexed by review section.','- 06_file_reference: per-path raw evidence catalog, CSV schemas, graphics and source-code indices, split and disposition manifests.','- 07_source_scripts: source code and exporters.','- 08_original_preserved_graphics: original PNG/SVG graphics, deduplicated by SHA256.','','## Raw evidence directory map','']
descs=['Initial projected reference and detector smoke test','ByteTrack smoke baseline and metric checks','Custom 2D, metric, hybrid and context smoke experiments','806-frame development cache and 13 tracker comparisons','Six-camera feasibility and front/right metric-link pilot','Original frozen 803-frame holdout','Second-iteration supervised association pilot and diagnostics','Expanded single-camera training and development comparisons','Cross-camera learned experiments','Second-iteration runtime and provenance','Third-iteration confirmation, final holdout, verification, runtime, handoff and media']
for d,desc in zip(sorted(p for p in raw.iterdir() if p.is_dir()),descs):doc.append(f'- {d.name}: {desc}.')
doc+=['','Raw evidence is not duplicated here; original Windows tree and WSL originals remain intact. Existing SHA256 inventories accompany the archives. raw_evidence_file_catalog.csv lists every observed file, purpose, size, format and CSV column sample; repeated per-scene files with identical basename share a sampled header, explicitly marked. Descriptions are filename-based categories, not exhaustive schema definitions. Original RGB datasets and upstream weights remain external dependencies. Off-device backup remains outstanding.','','## Key raw file types','','- frames.csv: scene/frame keys, camera paths, actual timestamps.','- detections.csv: raw detector outputs and confidence.','- references.csv: projected boxes, instance identity, eligibility.','- detection_labels.csv: join keys into appearance embeddings or supervision.','- training_pairs.csv: supervised pairs; unknown labels excluded from training.','- training_history.csv: epoch losses.','- *_tracks.csv: emitted identity and box coordinates.','- *_states.csv: temporal filter states and covariance snapshots.','- *_costs.csv: association costs and gating.','- *_events.csv: evaluator outcomes and identity-switch records.','- appearance_embeddings.npy: numerical features, row-aligned with detection labels.','- NPZ arrays: compressed tensors, inspect keys and shapes before use.','- *.pt: trained checkpoint, not a dataset.','- summary.json / comparison.csv: aggregate outcomes, not substitutes for raw arrays.','- inventory.csv: file SHA256 and size checks.','','## Source-code catalog','']
for r in code:doc.append(f"- {r['file']}  {r['purpose']}. "+(r['module_docstring'].splitlines()[0] if r['module_docstring'] else '')+(f" Definitions: {r['top_level_definitions']}." if r['top_level_definitions'] else ''))
doc+=['','## Reproduction and interpretation','','Use frozen cached observations and source scripts. Never treat consumed final holdouts as tuning data. The projected reference is an approximate class-compatible 2D cuboid projection, not official nuScenes 3D MOT. Unknown/unverified matches are not automatically incorrect. DS-Track-A and DS-Track-X were validated separately. No reinforcement learning was performed. No full-dataset training or Phase 5 work started.','','## Training scope','','26 training scenes (1,046 keyframes), 9,982 single-camera pairs; 525 development pairs. Ranking: same labels plus 2,749 within-track comparisons. Cross-camera 8 train scenes (321 keyframes), 613 pairs, 70 positive; handoff 345 pairs, 33 positive. Scenes are not counts of exported videos. The whole 850-scene set was not used. Preserve new recording-log-disjoint evaluation data before any expansion.','','## Standalone guide requirements','','Define symbols, dimensions, units and assumptions before equations. Distinguish camera, ego and global coordinates. Explain detection vs tracking, association, supervised vs reinforcement learning, model training scope, negative results, validation and all limitations. Include actual good/typical/poor nuScenes stills and original training curves. Include all conceptual diagrams and measured plot groups; keep original visual archive even if duplicate versions are consolidated in guide. Include source-code/file appendix and author/link footer consistent with previous phases. No PDF until user approval.','']
(O/'README.md').write_text('\n'.join(doc))
for p in O.rglob('*'):
 if p.suffix.lower() in ['.png','.jpg','.jpeg']:
  with Image.open(p) as im:im.verify()
manifest=[dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(O.rglob('*')) if p.is_file()]
write(O/'inventory.csv',manifest)
stats=dict(conceptual_png=len(list((O/'01_conceptual_diagrams').glob('*.png'))),measured_plot_png=len(list((O/'02_measured_plots').glob('*.png'))),equation_png=len(list((O/'05_equations').glob('*.png'))),original_unique_graphics=len(seen),original_measured_stills=len(list((O/'03_original_measured_images').rglob('*.jpg')))+len(list((O/'03_original_measured_images').rglob('*.jpeg'))),source_code_files=len(code),raw_catalog_entries=len(files),files=len(manifest)+2,bytes_before_manifest=sum(x['bytes'] for x in manifest),scope='Visual review assets, no PDF or new training. Raw evidence referenced in place.')
(O/'summary.json').write_text(json.dumps(stats,indent=2)+'\n');shutil.copytree(O,W)
for p in O.rglob('*'):
 if p.is_file():assert sha(p)==sha(W/p.relative_to(O))
print('REVIEW GRAPHICS VERIFIED',json.dumps(stats),flush=True)
