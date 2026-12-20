from pathlib import Path
import csv, json, hashlib, shutil, sys, os
import fitz
R=Path(__file__).resolve().parents[2]
W=Path('/mnt/c/Users/Michael/Downloads')
G=R/'results/v2/phase6_scaling_review_graphics'
WG=W/'DriveScene_Phase6_Scaling_Review'
P=W/'DriveScene_Phase6_Review_Graphics/09_technical_study_guide/DriveScene_V2_Phase6_Technical_Study_Guide.pdf'
LP=Path('/home/michael/DriveScene-phase6/results/v2/phase6_review_graphics/09_technical_study_guide')/P.name
Q=R/'results/v2/phase6_scaling_pdf_qa'; Q.mkdir(exist_ok=True)
A=R/'docs/V2/artifacts/phase67_scaling'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
inv=rows(G/'inventory.csv'); manifest={r['id']:r for r in rows(G/'review_asset_manifest.csv')}
assert len(manifest)==46
for r in inv:
    assert sha(G/r['path'])==sha(WG/r['path'])==r['sha256'],r['path']
original_sha='7b9ee3e532d7782d05378275c149eb78c2b0eba5e4425f72d16df33dfc87489e'
if sha(P)!=original_sha:
    P=WG/'A6_preappend_original'/P.name
    LP=Q/'preappend_original'/LP.name
assert sha(P)==sha(LP)==original_sha
orig=fitz.open(P); assert len(orig)==89
# All registered graphics included individually; source labels are intentionally concise.
pages=[
('Why Phase 6 was reopened','EXPERIMENT DESIGN',['S6-01','T01'],[
'The original 89-page guide is preserved as the historical small-data experiment. A6 tests whether the same motion estimator improves when trained on more eligible nuScenes recordings. No new perception, tracker, or persistent-state architecture was trained. The original frozen HGB is a control, not a model tuned against the new confirmation data.',
'Training increased from 32 to 194 scenes and from 3,454 to 18,846 labeled velocity observations (5.46x). The recording-log increase is only 8 to 12, so additional rows are not independent experiments.']),
('Expanded dataset and partitions','EXPERIMENT DESIGN',['S6-02','T02'],[
'Training: 194 scenes, 7,818 keyframes, 12 logs. Development: 19 scenes, 768 keyframes, 4 logs. Fresh confirmation: 58 scenes, 2,327 keyframes, 7 logs. The common development cohort remains unchanged. Partition separation is by recording log for this experiment; earlier upstream project exposure and pretraining cannot be excluded.',
'24,662 labeled velocity rows across partitions are not 24,662 independent vehicles. The repeated observations and log clusters matter for uncertainty.']),
('Observation eligibility and causality','EXPERIMENT DESIGN',['T03'],[
'Only genuine, current metric observations with sufficient causal history qualify as velocity features. A reference match is required to score an observation, but annotation identity and future annotation values are not inference inputs. Training contains 33,866 metric rows, 29,764 history-valid rows and 18,846 labeled rows. Confirmation contains 7,835 metric rows, 6,878 history-valid rows and 4,089 labeled rows.',
'Unlabeled rows are not counted as zero error. Results are conditional on current observed actors with usable history and reference support; missing or unsupported actors remain outside this comparison.']),
('Controlled scaling protocol','MODEL AND VALIDATION',['S6-03','T04'],[
'Same original causal feature representation, target definition and HGB architecture. Fixed hyperparameters: 100 boosting iterations, 15 maximum leaf nodes, 30 minimum leaf samples, L2 regularization 3.0, absolute-error loss and seed 42. The original model is frozen. Nested training subsets share one development set. The 194-scene model is the only expanded velocity model selected for final confirmation; no tuning after confirmation.']),
('Velocity representation and training loss','MODEL AND VALIDATION',['E01','E02'],[
'The feature vector phi contains 46 causal values per eligible row. Two histogram-gradient-boosted regressors estimate local-world x and y velocity components in m/s. Local coordinates align with ego yaw; transform the prediction to world coordinates before subtracting ego motion. This is supervised regression, not reinforcement learning or a future-trajectory model.',
'The componentwise absolute-loss objective differs from evaluation vector MAE, which averages Euclidean error magnitudes. Closing-rate MAE compares radial closing scalars. A correct speed magnitude with the wrong direction still incurs vector error.']),
('Training subsets and development curve','MODEL AND VALIDATION',['T05','T06'],[
'Nested subsets contain 32, 64, 128 and 194 scenes. Development vector MAE improves from 1.940 to 1.555 m/s (about 19.8%); closing MAE from 1.821 to 1.437 m/s (about 21.1%). The last increment yields a smaller gain. This suggests diminishing returns on this fixed development cohort, not proof of saturation on all driving data.']),
('Development learning curve','MODEL AND VALIDATION',['S6-04'],['Both metrics decline as training data grow, under an unchanged development split and fixed estimator architecture. The plot is measured, not a hypothetical scaling law. The source CSV retains the full precision and the corresponding training subsets.']),
('Grouped cross-validation','MODEL AND VALIDATION',['S6-05','T07'],[
'Full training uses 12 log-grouped out-of-fold fits: hold one recording log out, fit on the other logs, score only the held-out log, and repeat. No row-random split within a log. Training OOF error for expanded HGB is 1.597 m/s vector and 1.446 m/s closing, compared with zero velocity at 2.374 and 2.169 m/s. The following six pages preserve all twelve conceptual slider states.']),
]
for i in range(1,13,2):
    pages.append((f'Grouped validation: conceptual folds {i} and {i+1}','MODEL AND VALIDATION',[f'S6-05-state-{i:02d}',f'S6-05-state-{i+1:02d}'],['Conceptual illustrations of the held-out recording log in a 12-fold procedure. The same recording log cannot contribute both fit rows and held-out evaluation rows within a fold. These diagrams explain the split, not separate measured learning curves.']))
pages += [
('Fresh confirmation: primary metrics','CONFIRMATION',['S6-06','T08'],[
'On the same 4,089 labeled confirmation rows, expanded HGB vector MAE is 1.075823 m/s versus 1.366912 for original HGB; closing MAE is 0.973595 versus 1.248407. Relative reductions are 21.30% and 22.01%. The comparison is paired on this fresh cohort, not a direct comparison with the original guide test cohort.',
'Zero velocity remains a meaningful baseline because many matched actors are stationary. CV Kalman performs worse overall here; that does not imply it is universally inferior.']),
('Stationary, slow and moving actors','CONFIRMATION',['S6-07','T09'],[
'The common cohort contains 2,768 stationary, 581 slow and 740 moving rows. Expanded HGB reduces original HGB vector MAE in all three groups, but moving actors still have 3.975 m/s mean vector error. The pooled result is influenced strongly by stationary actors. Subgroup comparisons are descriptive, not separate claims of statistical significance.']),
('Range-dependent performance','FAILURE ANALYSIS',['S6-08','T10'],[
'Vector MAE improves over original HGB in all five measured ego-range bins. The 60+ m bin still has 2.249 m/s average error. Different actor speeds, visibility, classes and depth errors confound the range trend. Do not attribute the trend exclusively to depth noise or interpret surface-point range as exact actor-center distance.']),
('The tail remains important','FAILURE ANALYSIS',['S6-09'],[
'The median vector error decreases from 0.445 to 0.220 m/s, but the 95th percentile remains 5.198 m/s and the 99th percentile 10.596 m/s. A strong mean improvement does not establish reliable rare-event behavior. The tail must remain visible in downstream uncertainty work.']),
('Results across recording logs','CONFIRMATION',['S6-10','T11'],[
'All seven confirmation recording logs improve in vector MAE, from about 12% to 34% relative reduction. The seventh log still has 6.375 m/s error after scaling and only 138 labeled rows. Pooled actor-row metrics and per-log improvements answer different questions. No post-test selection or removal of difficult logs.']),
('Paired uncertainty and acceptance','CONFIRMATION',['S6-11','E03'],[
'Paired bootstrap: sample the seven logs with replacement, retaining their rows and comparing pooled error sums in each of 10,000 draws. The improvement intervals are 13.06%-28.84% (vector) and 13.65%-29.87% (closing), above the 5% improvement threshold. Seven clusters are still limited and do not establish safety qualification.',
'All six frozen point criteria pass on confirmation, including stationary and moving conditions and the two old-HGB improvement requirements. This is stronger evidence than the original small-data test, not proof of universal generalization.']),
('Frozen acceptance criteria','CONFIRMATION',['T12'],['All six predeclared point criteria pass on the fresh confirmation cohort. The moving-actor maximum retains at least half the CV Kalman benefit over the stationary baseline; the stationary maximum limits unwanted velocity on stationary actors. Relative improvements against the frozen original HGB exceed five percent. The gate results apply to the reference-supported cohort, not all detected or missing actors.']),
('Representative camera cases','ACTUAL CAMERA EVIDENCE',['S6-12','T13'],[
'Actual held-out images and local motion vectors illustrate improvement, near-parity and regression on selected rows. They are descriptive post-freeze cases, not a random sample or an estimate of scene-level quality. Original photos and separately rendered overlays follow. The annotation-derived vectors are evaluation references only.']),
('Improved: scene-0366 / frame 20','ACTUAL CAMERA EVIDENCE',['S6-12-1-original','S6-12-1-overlay'],[
'Track 1, measured range 29.56 m, five history observations. Vector error falls from 9.03 to 4.06 m/s; substantial improvement, still inaccurate. Reference local velocity (10.42, 2.79), original (1.73, 0.35), expanded (7.18, 0.33) m/s.']),
('Nearly unchanged: scene-0454 / frame 24','ACTUAL CAMERA EVIDENCE',['S6-12-2-original','S6-12-2-overlay'],[
'Track 33, measured range 15.98 m, four history observations. Error is 0.573 versus 0.572 m/s. Reference (-8.93, 0.07), original (-8.38, -0.07), expanded (-9.50, -0.01) m/s. Similar error does not imply identical predicted vectors.']),
('Regressed: scene-1108 / frame 39','ACTUAL CAMERA EVIDENCE',['S6-12-3-original','S6-12-3-overlay'],[
'Track 24, measured range 17.21 m, three history observations. Error rises from 18.17 to 22.71 m/s. Reference (12.79, 0.68), original (-5.31, -1.00), expanded (-9.83, -1.36) m/s. Previous reference continuity is false, a warning of association or support issues, not proof of an identity switch. Both models predict the wrong dominant direction.']),
('Research disposition and Phase 7 handoff','CONCLUSIONS',[],[
'A6 supports the expanded HGB as a research candidate for continued integration. Original Phase 6 evidence and disposition are not silently overwritten; the new evidence is separate. The scaling audit reports all velocity point gates passed and prior qualification passed. No runtime promotion, calibrated uncertainty, collision-risk claim, or upstream retraining is performed by this documentation update.',
'The joint study also improves the constant-velocity trajectory baseline through better velocity inputs. The selected expanded LSTM still fails the frozen Phase 7 motion-only promotion gates. The Phase 7 review must cover the original and expanded experiments together, including negative results, before its PDF is created.',
'The confirmation set is consumed. Do not tune on it. Current surface-point bias, tracking errors, lack of current observations, limited recording-log support, and prior upstream data exposure remain unresolved.']),
('Numerical provenance and reproduction','EVIDENCE',[],[
'Independent saved-output audit: 1,090 source files verified, 1,723,056 forecast points replayed, maximum model replay difference 0.0 m; reference velocity and future annotations independently reconstructed. This does not independently rerun upstream detection, tracking, or feature extraction.',
'Raw evidence: 1,520 files / 225,063,759 bytes, hash-verified WSL and Windows copies. Windows Downloads/DriveScene_Phase67_Scaling_Evidence. Review assets: DriveScene_Phase6_Scaling_Review; 78 inventory entries, 46 registered visual assets. Camera originals and overlays remain local. External backup is outstanding.',
'Code: src/v2/phase67_scaling_models.py, phase67_scaling_data.py, phase67_scaling_freeze.py, phase67_scaling_audit_archive.py, export_phase6_scaling_review.py. Frozen protocol and split: configs/v2; evidence summaries and review assets: docs/V2/artifacts/phase67_scaling. The CSV inclusion index maps every visual to its exact physical PDF page.'])
]
# Preserve all original pages, adding appendix-local pagination to avoid editing existing footers.
ids=[x for _,_,xs,_ in pages for x in xs]; assert len(ids)==len(set(ids))==46 and set(ids)==set(manifest)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
INK=(.09,.15,.23); MUT=(.31,.38,.45); TEAL=(.03,.50,.51); LINE=(.86,.89,.93)
app=fitz.open(); index=[]
def txt(pg,rect,s,size=10.3,bold=False,color=INK):
    v=pg.insert_textbox(fitz.Rect(rect),s,fontname='DVbold' if bold else 'DV',fontsize=size,color=color,lineheight=1.24)
    assert v>=-0.01,(s[:80],rect,v)
def line(pg,y):pg.draw_line((40,y),(572,y),color=LINE,width=.8)
N=len(pages)
for j,(title,section,assets,paras) in enumerate(pages,1):
    pg=app.new_page(width=612,height=792)
    pg.insert_font(fontname='DV',fontfile=str(fontdir/'DejaVuSans.ttf'))
    pg.insert_font(fontname='DVbold',fontfile=str(fontdir/'DejaVuSans-Bold.ttf'))
    txt(pg,(40,26,572,46),'DRIVESCENE V2     /     TECHNICAL STUDY GUIDE',10,True,MUT)
    txt(pg,(40,48,572,65),'A6  /  '+section,10,True,TEAL)
    txt(pg,(40,73,572,120),title,17,True)
    line(pg,120)
    # Allocate generous room for prose; graphics retain original aspect ratio.
    body_y=130
    for p in paras:
        import textwrap
        lines=textwrap.wrap(p,width=94,break_long_words=False,break_on_hyphens=False)
        h=(len(lines)+2)*13.0
        txt(pg,(40,body_y,572,body_y+h),'\n'.join(lines),10.1)
        body_y+=h+3
    if assets:
        available=722-body_y
        assert available>110,(j,available)
        slot=available/len(assets)
        for k,i in enumerate(assets):
            r=manifest[i]; y=body_y+k*slot
            img=G/r['path']; p=fitz.Pixmap(str(img))
            maxh=slot-28; maxw=520; scale=min(maxw/p.width,maxh/p.height)
            ww=p.width*scale; hh=p.height*scale; left=(612-ww)/2
            assert hh>30,(j,i,hh)
            pg.insert_image(fitz.Rect(left,y,left+ww,y+hh),filename=str(img))
            label=i+' | '+r['title']
            txt(pg,(40,y+hh+3,572,y+hh+25),label,8.0,False,MUT)
            index.append(dict(id=i,title=r['title'],path=r['path'],source=r['source'],image_sha256=sha(img),pdf_page=89+j,appendix_page=j,pdf_status='verified_rendered'))
    line(pg,744)
    txt(pg,(40,751,572,765),'Phase 6 of 12  |  A6 scaling addendum  |  December 2026',8.0,False,MUT)
    txt(pg,(40,767,480,782),'Michael Arrant  |  github.com/MichaelArrant/DriveScene_V2',8.0,False,MUT)
    pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(110,766,350,781),'uri':'https://github.com/MichaelArrant/DriveScene_V2'})
    txt(pg,(480,767,580,782),f'A6 {j}/{N}  |  p. {89+j}',8.0,False,MUT)
appendix=Q/'A6_appendix.pdf'; app.set_metadata({'title':'DriveScene V2 - Phase 6 A6 Scaling Addendum','author':'Michael Arrant'}); app.save(appendix,garbage=4,deflate=True); app.close()
candidate=Q/P.name; shutil.copy2(P,candidate)
with fitz.open(candidate) as out,fitz.open(appendix) as ad:
    out.insert_pdf(ad,links=True); out.saveIncr()
with fitz.open(candidate) as out:
    assert len(out)==89+N
    for j in range(89):
        a,b=orig[j],out[j]; assert a.get_text()==b.get_text()
        assert a.get_pixmap(matrix=fitz.Matrix(1,1)).samples==b.get_pixmap(matrix=fitz.Matrix(1,1)).samples,j
    for j,(_,_,assets,_) in enumerate(pages,89):
        pg=out[j]; assert len(pg.get_images())==len(assets),(j,len(pg.get_images()),len(assets))
        for i in assets: assert i in pg.get_text(),(j,i)
        pg.get_pixmap(matrix=fitz.Matrix(1,1)).save(Q/f'appendix_page_{j+1:03d}.png')
    assert out.metadata['author']=='Michael Arrant',out.metadata
orig.close()
with (Q/'A6_pdf_inclusion_checklist.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(index[0]));w.writeheader();w.writerows(index)
summary=dict(original_pages=89,appendix_pages=N,total_pages=89+N,original_sha256=original_sha,updated_sha256=sha(candidate),appendix_sha256=sha(appendix),visuals_verified=len(index),review_inventory_verified=len(inv),original_pages_pixel_identical_at_72dpi=89,original_pages_text_identical=89,scope='Append-only candidate; all added pages rendered and image/caption counts checked. No training or integration.')
dump(Q/'A6_pdf_verification.json',summary)
print(json.dumps(summary,indent=2),flush=True)
