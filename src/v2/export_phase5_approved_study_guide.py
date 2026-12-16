"""Final approved Phase5 technical guide. Include every required saved asset.
Uses the same renderer as Phase3, not the withdrawn guide.
"""
from pathlib import Path
import csv,json,hashlib,shutil,math,collections
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[2];V=R/'results/v2';G=V/'phase5_review_graphics';C=G/'chat_review_collection';ASSET=G
DEST=G/'09_technical_study_guide';QA=V/'phase5_approved_guide_qa';QA.mkdir(exist_ok=True)
PDF=DEST/'DriveScene_V2_Phase5_Technical_Study_Guide.pdf'
W,H=8.5,11;INK='#17273a';MUT='#506274';TEAL='#087f83';LIGHT='#e9f4f4';LINE='#dbe4ed'
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'mathtext.fontset':'dejavusans','figure.facecolor':'white'})
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def write(p,rows):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
m={r['id']:r for r in js(C/'review_asset_manifest.json')};check={r['id']:r for r in read(C/'pdf_inclusion_checklist.csv')}
assert len(m)==len(check)==105 and set(m)==set(check)
for i,r in m.items():
 assert sha(C/r['png'])==check[i]['image_sha256'],i
pages=[];used=[];allocation={}
def P(t):return ('p',t)
def K(t):return ('key',t)
def T(h,r,w=None):return ('table',h,r,w)
def image_path(n):p=ASSET/n;assert p.is_file(),p;return p
def F(i,h=3.2,cap=None):
 r=m[i];p=(C/r['png']).resolve();assert p.is_file()
 kind={'conceptual':'Conceptual illustration','measured':'Measured result','table':'Reviewed table','equation':'Mathematical reference','measured_camera':'Actual camera evidence','supplemental_measured':'Original measured plot'}[r['kind']]
 caption=f"{i} | {kind}: {r['title']}. "+(cap if cap is not None else r.get('note',''))
 if r['kind'] in ['measured','supplemental_measured']:caption+=' Source: '+(r.get('plot_csv') or r['source'])+'.'
 return ('fig',str(p.relative_to(ASSET)),caption,h,i)
def A(t,section,*el):
 page=len(pages)+1;out=[]
 for e in el:
  if e[0]=='fig':
   i=e[-1];assert i not in allocation,i;allocation[i]=page;out.append(e[:-1])
  else:out.append(e)
 pages.append((t,section,out))
q=js(V/'phase5_final_audit/summary.json');sp=js(R/'docs/V2/artifacts/phase5_split_summary.json');train=js(V/'phase5_learned_models/split_summary.json');mstats=js(V/'phase5_learned_models/classification_metrics.json')
sec='01 / OVERVIEW'
A('Persistent actor world state',sec,
 P('DriveScene V2 is a staged autonomous-driving perception research project. A camera image alone does not say what exists beyond the current view. Phase 1 recognizes road and lane surfaces; Phase 2 estimates metric depth; Phase 3 constructs bird’s-eye-view (BEV) spatial evidence; Phase 4 associates detections over time. Phase 5 adds explicit memory of previously observed actors. This guide assumes no prior knowledge of DriveScene.'),
 F('F01',3.4,'Temporary disappearance is not proof that an object ceases to exist. Example only; not a demonstrated long-gap identity recovery.'),
 T(['Key held-out result','Value'],[['Supported retention','1,401 / 1,505 = 93.09%'],['Unsupported reduction','2,558 to 1,850 = 27.68%'],['Test AUC / AP','0.91108 / 0.88788'],['Observed outputs unchanged','9,129; zero duplicate per-frame IDs']],[.52,.48]),
 K('Phase 5 of 12: point-estimate gates passed, but both five-log confidence intervals cross the required thresholds. Research integration, not a proven autonomous-driving world model.'))
A('The complete DriveScene roadmap',sec,T(['Phase','Research purpose'],[['1','Semantic and lane segmentation: what surface?'],['2','Calibration and metric depth: where is the measured point?'],['3','Occupancy and free-space evidence: what space is supported?'],['4','Temporal tracking and identity: which observations belong together?'],['5','Persistent actor state: retain useful missing-actor hypotheses.'],['6','Metric motion: estimate velocity and ego-relative approach.'],['7','Trajectory forecasting: predict plausible future positions.'],['8','Uncertainty and risk: evaluate conflicts with ego path.'],['9','CARLA simulation: controlled integrated evaluation.'],['10','Personal footage: practical camera-domain evaluation.'],['11','Ablations: isolate contributions and failure propagation.'],['12','Final technical report and technical defense.']],[.14,.86]),
 P('Phase 5 research is complete; Phase 6 has not started. This sequence is not a claim of production autonomy. Each phase freezes a measured interface and carries its unresolved limitations forward.'))
A('What is object permanence?',sec,
 P('An actor is a tracked object such as a vehicle, pedestrian, bicycle or motorcycle. A detector predicts boxes and classes on the current image. A tracker links observations to identities. Neither is guaranteed to detect an object on every frame. Occlusion means the line of sight is obstructed; a missed observation can also arise from low confidence, lighting, truncation or a tracking error.'),
 F('X01',2.8,'Too-short memory removes a real actor before it can be observed again.'),
 F('X02',2.8,'Too-long memory accumulates stale or unsupported hypotheses.'),
 K('The aim is to balance useful coverage against unsupported emissions, not to maximize the number of retained objects.'))
A('From perception to persistence',sec,F('F02',3.7),
 P('SegFormer produces semantic labels; the adapted Depth Anything V2 model produces optical-axis metric depth; Phase 3 fuses surface evidence into a FREE/OCCUPIED/UNKNOWN grid; DS-Track-A supplies confirmed current boxes and track IDs. All four upstream components are frozen to isolate the effect of the new memory mechanism.'),
 F('T01',3.0),K('The selected Phase 5 representation is actor-centric. It does not generate future imagery or predict action-conditioned futures.'))
sec='02 / FOUNDATIONS'
A('What the upstream models measure',sec,
 P('Segmentation assigns a class to each pixel. The road and lane classes help identify drivable surfaces, but lane accuracy is imperfect. Monocular depth predicts distance along the optical axis, not an exact three-dimensional object center. Camera intrinsics and extrinsics transform a pixel and depth into a metric point. The point is a visible-surface proxy, so a correct transform cannot eliminate depth bias or surface/centroid mismatch.'),
 P('Phase 3 projects current evidence to a 160 x 100 BEV grid with 0.5 m cells. FREE means current free evidence, OCCUPIED means current occupied-surface evidence, and UNKNOWN means unsupported or conflicting evidence. UNKNOWN is not free. The sparse LiDAR and projected annotation reference does not establish dense physical ground truth.'),
 P('DS-Track-A associates detections using image-space motion, appearance and camera-motion compensation. It already has internal state through short missing observations, but the frozen tracker emits confirmed current boxes only. Phase 5 adds an explicit missing-actor output without changing association. The experiment is front-camera only: no global cross-camera identity merge or temporal handoff is promoted.'),
 K('An observed 2D track can have a stale metric point when new depth is invalid. Observation age and metric age must stay separate.'))
A('Actor state and its history',sec,F('F03',3.5),F('E01',.78),
 P('Each track has a scene-scoped ID, class, last global surface point, position covariance proxy, last observed box, hit count, observation age, metric age and heuristic relevance score. A new 2D observation resets observation age; a valid metric measurement separately resets metric age. No annotation ID is stored as an inference input.'),
 K('The numbers in the conceptual actor record are examples, not experimental measurements.'))
A('Actor-state field reference',sec,F('T02',4.5),
 P('The memory records source status (observed or hypothesis) as well as timestamp, age and last box. A hypothesis has no new detector measurement. Preserve null metric values when no valid metric measurement exists. Actor IDs are not identities across scenes. The uncertainty proxy is two-dimensional in global XY; height is retained as a surface measurement, not a full 3D distribution.'))
A('Metric coordinates and ego motion',sec,F('F04',4.0),
 P('Ego means the vehicle carrying the camera. A stationary object 20 m ahead becomes 15 m ahead when ego moves forward 5 m. The global point did not move. Thus retaining an image box or old ego-relative coordinate alone would not compensate for vehicle motion.'),
 F('E02',.85),P('Here u,v are image pixel coordinates, fx,fy the focal lengths in pixels, cx,cy the principal point, and z the optical-axis metric depth. Backprojection produces a camera-frame point in meters.'))
A('Camera, ego and global transformations',sec,
 F('E03',.9),P('R_ec and t_ec are calibrated camera-to-ego rotation and translation. The camera frame is mapped into the ego frame.'),
 F('E04',.9),P('R_ge and t_ge are the ego-to-global pose supplied by the dataset. This maps the point into a common world coordinate frame.'),
 F('E05',1.0),P('At a later timestamp the inverse rigid transform uses the CURRENT ego pose. Rotation transpose is its inverse for an orthonormal rotation matrix. The retained global point can remain fixed while the ego-relative position changes.'),
 K('No independently estimated localization is validated here. A moving actor is not stationary in the global frame; motion is Phase 6.'))
sec='03 / CLASSICAL MEMORY'
A('Time to live and the lifecycle',sec,F('E06',.9),F('E07',1.0),
 P('Time to live (TTL) is the maximum allowed duration of a missing-actor hypothesis. Actual timestamps, not nominal frame counts, determine age. Current observations are emitted regardless of the missing-actor gate. A fixed-memory policy retains the last metric point while age is within TTL; the point is not a fresh measurement.'),
 P('We evaluated observed-only, 0.5 s, 1 s, 2 s and 3 s memory. The following pages preserve every setting of the reviewed interactive example, including illustrative settings that were not experimental variants.'),
 F('X03_01',2.2),K('The zero-second policy emits no missing actor. All TTL plots are conceptual policies, not measured recall curves.'))
A('TTL illustration: short windows',sec,F('X03_02',3.15),F('X03_03',3.15),
 P('Short windows suppress older hypotheses, reducing stale memory, but they also discard supported objects. These are static versions of the 0.5 and 1.0 second interactive states.'))
A('TTL illustration: intermediate windows',sec,F('X03_04',3.15),F('X03_05',3.15),
 P('The selected learned gate later operates within the 2-second candidate pool. It can remove candidates but cannot extend that lifetime or create candidates that TTL2 has already expired. The 1.5-second setting is illustrative only.'))
A('TTL illustration: long windows',sec,F('X03_06',3.15),F('X03_07',3.15),
 P('Long windows can preserve useful memory but accumulate unsupported and out-of-view hypotheses. The 2.5-second setting is illustrative only; the 3-second setting is a measured classical candidate elsewhere.'))
A('Uncertainty propagation',sec,F('F05',3.1),F('E08',.85),F('E09',.95),
 P('The stationary global XY model predicts the same position while uncertainty increases with elapsed time. The process-noise proxy q = 4 square meters per second multiplies the time increment and the identity matrix. P is a covariance proxy; its trace gives a radial spread proxy.'),
 K('These ellipses or circles are conceptual position uncertainty, not calibrated probability contours or physical footprints.'))
A('Range-dependent measurement uncertainty',sec,F('F06',3.2),F('T03',3.0),
 P('Fit on 4,669 matched training observations only. Within each depth bin, the radial RMS residual between the predicted global surface and annotation center is divided by sqrt(2) to estimate an isotropic per-axis scale (minimum 1 m). Farther objects generally have larger residuals. This incorporates depth error and surface-to-centroid mismatch.'))
A('Kalman-style measurement correction',sec,F('E10',.95),F('E11',.95),F('E12',1.05),
 P('The gain K compares prior uncertainty P-minus against measurement uncertainty R. In the stationary model, the corrected point is the prior point plus a gain-weighted innovation. The Joseph covariance form preserves numerical symmetry and positive semidefiniteness more reliably than an abbreviated update.'),
 P('The heuristic adaptive variant also requires at least two observed hits, a decaying confidence score of at least 0.18, radial spread no greater than 12 m and valid metric age within TTL. The confidence score is c exp(-age/1.5) (1-exp(-hits)), where c is the last detector confidence. It is not a calibrated existence probability.'),
 K('These equations describe the rejected smoothing variant. The selected MLP leaves observed metric measurements unchanged.'))
A('Why stationary smoothing failed',sec,F('F07',3.0),F('F08',3.2),
 P('Across 8,104 common valid observed points in the paired development scenarios, the mean surface-to-centroid error rose from 5.2448 m to 7.7304 m (47.4%). Smoothing may lag a moving actor; this is a plausible mechanism, not proof that lag explains every error. The observed-position error gate failed. No stationary smoothing promoted.'))
sec='04 / EXPERIMENT DESIGN'
A('Data, splits and exposure limits',sec,F('X04',2.8),
 T(['Partition','Scenes','Logs','Keyframes'],[[k.title(),str(sp[k]['scenes']),str(sp[k]['logs']),str(sp[k]['keyframes'])] for k in ['train','development','test','pilot']],[.4,.2,.2,.2]),
 P('The two-scene 80-frame pilot is a subset of training, not additional data. Training and development reuse frozen compact Phase 4 caches; test uses newly cached scenes from the official nuScenes training partition. All three Phase 5 partitions are mutually log-disjoint.'),
 K('The held-out exact scenes were absent from documented earlier allocations, but their recording logs had been used elsewhere in DriveScene. No completely fresh project-wide recording log remained. No claim of independent pretraining exposure.'))
A('Frozen integration and engineering checks',sec,
 P('The engineering pilot reproduced 123 saved DS-Track-A raw box outputs exactly on a previously exposed development scene. Six synthetic tests checked observed status, growth of uncertainty, TTL expiry, hit gating, observed-only behavior and missing metric handling. The integrated pilot processed 80 training frames with actual frozen segmentation, depth and occupancy models.'),
 P('Candidate design was motivated by temporal track queries (MOTR), attention-based tracking (MO3TR) and recurrent BEV fusion (BEVFormer). The initial review was abstract-level, not paper reproduction or a complete literature-gap claim. We chose controlled small classical and learned alternatives rather than replacing the frozen stack with a large end-to-end model.'),
 T(['Reference','Role in initial design'],[['MOTR (arxiv.org/abs/2105.03247)','Temporal track queries'],['MO3TR (pubmed.ncbi.nlm.nih.gov/36215373)','Attention and occlusion in tracking'],['BEVFormer (ECCV 2022)','Temporal BEV fusion']],[.53,.47]),
 K('Keep experimental changes isolated. A sophisticated architecture is not evidence that its output is better.'))
A('Controlled missing-observation experiment',sec,F('F09',3.1),
 P('At fixed indices 10 and 26, suppress detector outputs for 1, 2, 4 or 6 consecutive keyframes, corresponding nominally to 0.5, 1, 2 and 3 s at 2 Hz. Also evaluate natural observations without artificial masking. Camera imagery and frozen global motion compensation still remain available, including the clean detection mask used by that compensation. This is not complete camera loss.'),
 P('Each scene is replayed under all five scenarios. Outcomes from these repeated scenarios and repeated actors are correlated. Count them as paired experimental cases rather than independent samples.'))
A('Reference anchors and what counts as support',sec,F('X05',3.4),
 P('Observed boxes are matched against eligible projected nuScenes reference boxes with class-compatible IoU (intersection over union) at least 0.5. IoU is the area of overlap divided by the area of union. The prior matched actor forms an evaluation-only anchor. A supported gap is an anchored actor with a current projected reference, including low-visibility and small projections.'),
 P('Annotation present outside projection is a distinct outcome. Annotation absent and unanchored are counted in the unsupported reduction metric; unknowns are not verified false positives. For gap opportunities the anchor is retained up to 3.05 seconds. The evaluation label is never an input to prediction.'),
 K('Natural missing observations are not necessarily physical occlusion. Relevance is not physical existence.'))
A('Classical persistence development curves',sec,F('F10',3.6),P('The 19-scene development partition contains 768 keyframes. Seven classical variants (observed-only, four TTL values, gate-only adaptive and adaptive smoothing) are evaluated across all five loss scenarios. Long fixed lifetimes maximize supported coverage but emit more unsupported hypotheses. The adaptive variants suppress more, but lose too much support.'))
A('Classical development operating points',sec,F('T04',4.0),
 P('There are 2,115 supported opportunities in the paired development scenarios. Fixed TTL2 covers 1,806 (85.39%); adaptive smoothing covers 1,443 (68.23%, 79.9% retention relative to TTL2), while unsupported emissions fall from 3,778 to 1,939. The gate-only version also fails the required support retention. The original preregistered conservative fallback was TTL1 if no learned variant qualifies.'),
 K('The development data justify investigating a learned relevance gate. They do not justify ignoring failed classical approaches.'))
sec='05 / LEARNED RELEVANCE'
A('The supervised learning task',sec,F('F11',4.0),
 P('The model receives a missing-actor candidate from fixed TTL2 and emits a scalar score. It only suppresses hypotheses. It neither generates future positions nor adds new observations or changes tracker identity. Observed actors bypass the learned gate. The candidate pool stays identical across learned architectures, isolating the decision to retain or suppress.'),
 K('Scores in the conceptual gate are illustrative. Actual selected threshold 0.2.'))
A('Causal input feature vector',sec,F('F12',3.5),F('T05',3.6),
 P('All 30 static features are computed from the current candidate and past observations. Reliability includes age, metric validity, hits, reconstructed last confidence and uncertainty. Geometry includes current ego-relative point, normalized box and class. History contains count, three XY displacement pairs and elapsed times. No reference IDs, labels, gap scenario IDs or future observations enter the model.'))
A('Supervised labels and unknowns',sec,F('E13',1.1),F('F13',3.4),
 P('Positive means previously anchored actor projected into the front camera; negative proxy means annotated outside projection or annotation absent. Unanchored candidates receive label -1 and are omitted from the supervised loss, but remain in deployment diagnostics. Treating unknown labels as negatives would inject potentially harmful label noise.'),
 P('Training/internal validation: 7,741 labeled and 6,025 unknown. Development: 3,628 labeled and 3,708 unknown. Test: 3,339 labeled and 2,518 unknown. The samples are correlated due to repeated scenarios and track histories.'))
A('Model A: logistic regression',sec,F('E14',1.0),F('E15',1.0),
 P('Logistic regression forms one linear weighted sum of the 30 standardized features plus a bias and maps the logit through a sigmoid. The sigmoid maps real numbers into (0,1). This model has 31 trainable parameters and is a useful low-capacity baseline. It can learn a linear decision surface but cannot directly represent more complex interactions.'),
 K('A sigmoid value trained on imperfect relevance labels is not a calibrated physical existence probability.'))
A('Model B: multilayer perceptron',sec,F('F14',3.9),F('E16',.82),F('E17',.82),F('E18',.82),
 P('The MLP applies affine transformations and ReLU nonlinearities in hidden layers of width 32 and 16. ReLU(x) = max(0,x). A final linear logit and sigmoid give the relevance score. It uses static features including hand-crafted temporal history.'))
A('MLP trainable parameter count',sec,F('T06',3.2),
 P('A fully connected layer with n inputs and m outputs has n*m weights plus m biases. The 30-to-32 layer has 992 parameters, the 32-to-16 layer 528, and the 16-to-1 layer 17, totaling 1,537. Small size reduces compute, but cannot eliminate overfitting when the independent information content is low.'))
A('Model C: gated recurrent unit',sec,F('F15',4.3),
 P('A GRU learns a recurrent hidden representation. Reset and update gates control how earlier hidden state and new observation features influence the next hidden state. Here up to four past observed records, each with eight channels, are processed by a 16-unit GRU. Padded rows and explicit validity represent missing history. The last hidden state is concatenated with 30 static features, then a 16-unit ReLU classifier and output logit are applied.'),
 P('The model contains 2,017 trainable parameters. It is a supervised temporal classifier, not reinforcement learning, not a learned motion estimator and not a generative future model.'))
sec='06 / TRAINING AND SELECTION'
A('Training objective and protocol',sec,F('E19',1.2),F('T07',4.0),
 P('Weighted binary cross-entropy penalizes incorrect positive and negative labels. The positive weight compensates for class imbalance in the fit set. AdamW performs adaptive gradient updates with decoupled weight decay. Fit-only standardization estimates feature mean and scale from fitting logs; internal validation and development use those frozen values.'),
 P('Six fit logs contain 5,393 labeled candidates; two internal-validation logs contain 2,348. Thirty epochs at batch size 128, seed 42. Select minimum internal-validation weighted BCE; the separate development cohort selects model and threshold.'))
A('Measured MLP training dynamics',sec,F('F16',4.1),F('X06',2.3),
 P('The MLP achieves minimum internal-validation loss at epoch 3 (0.4747), but its final epoch validation BCE is 0.9226. Training loss continues falling. This divergence is evidence of overfitting under the chosen split, and correlated examples reduce the effective independent sample size. The best checkpoint, not epoch 30, is used.'))
A('Comparing validation histories',sec,F('F17',3.8),F('T08',2.7),
 P('AUC is the area under the receiver-operating-characteristic curve, a ranking metric across thresholds. Average precision summarizes precision-recall behavior. GRU has highest development AUC and AP; MLP is slightly lower. Logistic is simpler. Ranking performance alone does not determine the best deployment operating point.'))
A('Frozen promotion metrics',sec,F('E20',1.1),F('E21',.7),F('E22',1.1),F('E23',.7),
 P('Retain at least 90% of fixed TTL2 supported emissions, and reduce annotation-absent plus unanchored hypotheses by at least 20%. Out-of-projection emissions are reported separately. Preserve exact observed outputs and prohibit duplicate per-frame IDs. The metric is a relative trade-off against a chosen baseline, not an absolute existence-accuracy measure.'),
 K('These criteria were frozen before model comparisons on development; the test set is not used to tune the threshold.'))
A('Selecting the operating threshold',sec,F('F18',4.1),F('T09',2.7),
 P('All 27 model-threshold configurations were evaluated on development (three models, nine thresholds 0.1 through 0.9). Six qualified. The selection rule chooses the highest supported retention among qualified configurations, with fewer unsupported emissions as a tie-breaker. MLP threshold 0.2 retains 1,753/1,806 (97.07%) and reduces unsupported 3,778 to 3,001 (20.57%). Outside-projection emissions fall 1,752 to 662.'))
A('Sealing the test before inference',sec,
 P('Freeze the selected checkpoint, normalization, model source, cache configuration and threshold with hashes in phase5_frozen_test_selection.json. The sealed test contains 25 exact scenes and 1,000 keyframes, from five log groups previously exposed elsewhere in the project but disjoint from Phase 5 fit/development logs.'),
 P('The test only compares observed-only, TTL1, TTL2 and the frozen MLP. Do not try alternate thresholds after opening the test. The gate cannot change observed rows, so all observed positions and boxes remain identical by construction and are verified in the output audit.'),
 K('The test is consumed. A subsequent architecture revision requires new validation, not a redefinition of success on these same test outcomes.'))
# Extra camera source photographs requested during PDF creation.
# Preserve byte-identical originals separately from the previously approved collection.
RAW=G/'raw_camera_examples';RAW.mkdir(exist_ok=True)
source_index=read(G/'measured_examples_index.csv')
raw_rows=[]
for r in source_index:
 if not r['file'].endswith('.jpg'):continue
 name=Path(r['file']).stem
 src=Path('/home/michael/datasets/nuscenes_trainval')/r['source_image']
 assert src.is_file() and sha(src)==r['source_image_sha'],src
 dst=RAW/(name+'_raw.jpg')
 if not dst.exists():shutil.copy2(src,dst)
 assert sha(dst)==r['source_image_sha']
 i='RAW_'+name
 m[i]=dict(id=i,title=name+' unmodified nuScenes photograph',kind='measured_camera',png=str(Path('..')/'raw_camera_examples'/dst.name),svg='',source=r['source_image'],plot_csv='',note='Unmodified nuScenes source photograph; no generated or overlaid content.',pdf_required=True)
 check[i]=dict(id=i,title=m[i]['title'],kind='measured_camera',saved='yes',image_sha256=sha(dst),required_in_pdf='yes',pdf_page='',pdf_status='pending_not_generated')
 raw_rows.append(dict(id=i,scene=r['scene'],frame=r['frame'],original_dataset_path=str(src),source_sha256=sha(src),archived_file=dst.name,paired_overlay_id='CAM_'+name))
assert len(raw_rows)==9
write(RAW/'source_photo_manifest.csv',raw_rows)
sec='07 / HELD-OUT RESULTS'
A('Held-out supported-gap coverage',sec,F('F19',4.4),
 P('The five paired scenarios show that the learned MLP remains near the TTL2 coverage baseline while retaining more supported emissions than the shorter TTL1 baseline. It is a strict subset of TTL2, so it cannot improve TTL2 coverage itself. The value of learning must be judged jointly with the reduction of other emissions.'),
 P('The test contains 1,813 supported gap opportunities across the paired scenarios. TTL2 emits 1,505; selected MLP emits 1,401. The corresponding supported coverage is 83.01% and 77.28%, not 93.09% absolute recall. The latter is the ratio of selected to TTL2 emissions.'))
A('What hypotheses were retained?',sec,F('F20',4.0),F('T10',3.2),
 P('The MLP removes 1,934 of 5,857 TTL2 hypotheses (33.0%). Removed: 104 supported, 1,122 outside projection, 15 annotation-absent and 693 unanchored. The 9,129 observed actor rows are exactly unchanged. These are emissions over repeated scenarios, not distinct physical actors.'))
A('Held-out promotion gates and uncertainty',sec,F('F21',4.0),
 P(f"Supported retention is {100*q['retention']:.2f}% with 95% interval [{100*q['retention_ci95'][0]:.2f}, {100*q['retention_ci95'][1]:.2f}]%. Unsupported reduction is {100*q['unsupported_reduction']:.2f}% with interval [{100*q['unsupported_reduction_ci95'][0]:.2f}, {100*q['unsupported_reduction_ci95'][1]:.2f}]%. Both point estimates pass, but neither interval clears its respective gate."),
 P('Intervals use 10,000 resamples of the five recording-log clusters, preserving paired scenarios within each cluster. Five clusters are limited statistical support. The test AUC 0.91108 and AP 0.88788 apply only to the 3,339 labeled candidates, excluding 2,518 unknowns.'),
 K('Select the MLP for continued research integration, not as a conclusively validated or safety-qualified physical world model.'))
sec='08 / SPATIAL INTEGRATION'
A('Two layers in a common BEV grid',sec,F('F22',4.3),
 P('The observed Phase 3 grid is never overwritten by actor hypotheses. The 160 x 100 grid represents x forward [0,80) m and y left [-25,25) m, at 0.5 m per cell. Current free and occupied evidence resolve conflicts to UNKNOWN. The separate actor layer stores observed and missing-hypothesis point counts.'),
 P('Each retained global point is transformed into the current ego frame before grid quantization. Actor points can fall outside the grid, in which case no point cell is emitted. A point is not a footprint and the stored covariance is not a spatial occupancy probability.'))
A('Real camera input: scene-0132, frame 34',sec,F('CAM_F23',4.7,'Unmodified source photo from the nuScenes dataset, source-image SHA-256 verified. No synthetic content.'),
 P('This urban road contains a bus and other vehicles. The following pages show the measured bird’s-eye-view reconstruction from this same timestamp and the seven retained hypotheses. Camera imagery and computed outputs are deliberately distinguished.'))
A('Measured bird’s-eye-view reconstruction',sec,F('F23',7.25),
 P('The original 0.5 m array is preserved; this display pools 2 x 2 cells to 1 m and enlarges point markers. Free/occupied evidence, observed points and hypotheses are distinct. +x is up and +y left.'))
A('Seven retained hypotheses in the example',sec,F('T11',4.1),
 P('The example is from natural observations, not an artificially masked frame. Actor relevance and localization are separate: track 38 receives a learned relevance score near 0.998 yet its surface-to-centroid error is about 13.15 m. That high score does not establish accurate physical position.'),
 P('The archived rows retain ID, class, exact age, global and ego position, uncertainty proxy, gate score, reference status and error where available. The raw camera frame, underlying NPZ and actor CSV are preserved with source provenance.'),
 K('A confidence-like learned score is not a position confidence interval. Do not use it as one.'))
A('Sparse-reference agreement of actor layers',sec,F('F24',4.2),
 T(['Layer','Reference occupied','Reference free','Reference unknown'],[['Observed (2,180 cells)','788','34','1,358'],['Hypothesis (717 cells)','108','12','597']],[.4,.2,.2,.2]),
 P('722 hypothesis points map to 717 distinct frame-cells, including 15 in current observed FREE, 132 OCCUPIED and 570 UNKNOWN. The corresponding sparse reference is unknown for 597 cells. This uncertainty is not a verified false-positive count.'),
 K('The point overlay does not modify the current observed occupancy array.'))
A('What the current grid can and cannot prove',sec,
 T(['Current grid across 1,000 frames','Count'],[['Reference FREE','247,555'],['Reference OCCUPIED','172,840'],['Reference UNKNOWN','15,579,605'],['Free true positives / false free','136,001 / 9,907'],['Occupied true positives / false occupied','41,483 / 1,303']],[.63,.37]),
 P('The reference grid includes LiDAR near-ground support and visible annotation footprints. 97.37% of all 16 million frame-cells are reference unknown. The reference cannot validate dense physical occupancy, and a stale actor point cannot certify occupied space.'),
 P('The Phase 3 observed-state rules are retained. The saved-output audit reconstructs the point overlays and sparse reference counts from all 1,000 NPZs. It does not independently regenerate the reference geometry or neural perception outputs.'))
sec='09 / FAILURE ANALYSIS'
A('The long-gap identity failure',sec,F('F25',3.7),F('T12',2.8),
 P('Within four resumed frames, detection recovery often occurs but original ID recovery vanishes at nominal 2 s and 3 s gaps. These are complete follow-up cases only. The frozen tracker expires old tracks; new detections may be confirmed under new IDs. The learned gate does not change assignment.'))
A('Persistence is not reidentification',sec,F('F26',3.5),
 P('Retaining an old actor hypothesis can preserve a world-state entry while a subsequent detection receives a different tracker ID. This creates an unresolved association problem rather than evidence of continuous identity. Zero duplicate per-frame IDs means output keys are unique, not that every physical actor has only one representation across time.'),
 P('Possible future work includes long-term appearance memory, motion history and uncertainty-aware reassociation with carefully separated development and test data. None of those has been validated in Phase 5.'),
 K('Do not attribute reacquisition to the MLP. Reacquisition is a measurement of frozen DS-Track-A.'))
A('Projected extent is not physical extent',sec,F('F27',3.6),F('E24',1.0),F('E25',1.0),
 P('Bounding-box width and height in pixels can be scaled by a predicted surface depth and camera focal length. This yields projected image-plane spans, not a 3D bounding box. Orientation, truncation, occlusion and depth bias can change the result.'))
A('Measured image-plane dimension proxies',sec,F('F28',4.0),
 P('The diagnostic includes 1,909 matched observed development points. A median car projected width proxy is about 2.285 m and height 1.690 m; a truck proxy width is 4.419 m and height 3.954 m. The motorcycle class has only one observation. Class support is unequal. These are not physical dimensions.'),
 K('No physical extent or BEV footprint estimator was promoted.'))
sec='10 / ACTUAL CAMERA EVIDENCE'
sel=read(G/'selected_scenes.csv')
for j,r in enumerate(sel,1):
 name=r['scene'];label=r['label'];xid=f'X07_{j:02d}'
 A(label.title()+' retention cohort: '+name,sec,F(xid,3.1),
 P(f"Across the paired test scenarios, this scene retained {r['learned_supported']} of {r['base_supported']} TTL2 supported emissions ({100*float(r['retention']):.2f}%). The selection is by relative supported retention, not absolute detection or localization accuracy. The following three pages contain unmodified source images and their corresponding measured annotated camera/BEV outputs."),
 P('Camera boxes and cyan points indicate current tracked observations; magenta points indicate retained missing-actor hypotheses; green indicates current free evidence, amber occupied evidence, gray unknown. The corrected BEV renderer uses forward up and positive lateral left. These are real captured images and actual experimental outputs, not generated driving scenes.'))
 for row in [x for x in raw_rows if x['scene']==name]:
  A(f"{label.title()} cohort | {name} frame {int(row['frame']):02d}",sec,
   F(row['id'],3.25,'Unmodified original nuScenes camera photograph, byte-identical to dataset source.'),
   F(row['paired_overlay_id'],3.6,'Measured DriveScene camera overlay and BEV from the same frame, using frozen outputs.'),
   P('Compare the actual scene with the annotated result. A missing or uncertain point does not imply the physical scene is empty. The original 0.5 m grid and actor records are preserved in the evidence archive.'))
A('Measured video evidence and provenance',sec,
 T(['Video','Scope'],[[Path(r['file']).name,r['selection']] for r in source_index if r['file'].endswith('.mp4')],[.52,.48]),
 P('Three curated videos use actual nuScenes camera images and measured DriveScene output at 2 FPS playback (not throughput). All nine corrected stills are shown with their matching unmodified source images. Figure 23 also has its unmodified source camera photo. Original 75 test visualization stills remain archived separately; their lateral-axis display issue was corrected in the curated overlays, not in the original arrays.'),
 K('No synthetic driving photograph is included as measured output. The conceptual road diagrams earlier in this guide are labeled separately.'))
sec='11 / CONCLUSIONS AND HANDOFF'
A('Final selected research architecture',sec,F('F29',5.2),
 P('Frozen perception supplies current observations. Actor memory generates missing candidates up to 2 seconds, then the MLP filters hypotheses using causal features at threshold 0.2. The selected actor-centric representation carries measurement age and source status. The observed Phase 3 grid and observed DS-A output remain unchanged.'))
A('Research disposition and remaining work',sec,F('T13',5.1),
 P('Research integration is justified by point-estimate gates only. Long-gap identity, physical dimensions, calibrated existence, dense physical occupancy, motion and future prediction are not solved. Prior log exposure and small cluster count limit generalization. No Phase 6 implementation is part of this guide.'))
A('Saved-output audit and verification',sec,F('X08',3.6),
 P('The audit independently recalculated all 500 scene/scenario/variant metric packets, checked all 5,857 learned score decisions, verified 9,129 observed rows with exact parity and zero duplicate IDs, reconstructed 1,000 BEV grids, and hash-verified 1,500 shard files. The test scorer reproduced all 7,336 saved development scores before evaluating held-out scenes.'),
 K('This is a saved-output consistency audit, not independent re-inference of detections, annotation geometry, data association, reference matching or learned scores.'))
A('Phase 6 interface: motion estimation',sec,F('E26',1.3),
 P('Velocity is approximately the change in position divided by elapsed time. A 3 m difference caused solely by depth noise across a 0.5 s interval creates an apparent speed of 6 m/s for a stationary object. Direct differentiation amplifies measurement error. Use timestamps and ego compensation, distinguish measurement from prediction and carry uncertainty.'),
 P('Do not treat a remembered point as a new sensor observation. Motion estimation will need to use real timestamped observations and explicitly handle missing measurements, identity switches and range-dependent depth reliability.'),
 K('No Phase 6 work has started. V3 remains a future research direction: a narrow unresolved question, literature gap, falsifiable hypothesis and strong baselines.'))
A('Technical defense: study checklist',sec,
 P('1. Explain the difference between detection, tracking, actor persistence, metric motion and predictive world modeling. 2. Derive camera backprojection, camera-to-global and inverse ego transforms. 3. Explain why the surface point is not the centroid and why the covariance proxy is not calibrated.'),
 P('4. Derive TTL, uncertainty growth, Kalman gain and Joseph covariance update. Explain why stationary smoothing was rejected. 5. Explain labels, unknowns, 30 causal features and the three architectures. Derive the MLP parameter count and weighted BCE. Explain early overfitting and why AUC is not the final operating-point selection rule.'),
 P('6. Reproduce the 93.09% retention and 27.68% reduction calculations with denominators. Explain the paired scenarios, five-log bootstrap and why passing point estimates is not robust generalization. 7. Explain how the BEV layer is independent from observed occupancy and why sparse reference unknowns cannot be treated as negatives. 8. Explain why detection recovery does not imply identity continuity, and why projected dimensions are not 3D footprints.'),
 K('Be able to explain the project without relying on a script or implying that Phase 5 solves production autonomy.'))
A('Data and code reproduction map',sec,
 T(['Folder under results/v2','Evidence retained'],[['phase5_actor_pilot','Self-tests, residuals, pilot actor CSVs'],['phase5_actor_development','Seven classical variants, five scenarios'],['phase5_learned_train','Train-only candidate rows and labels'],['phase5_learned_models','Features, indices, model weights, histories, scores'],['phase5_test_cache','Detections, embeddings, geometry, reference rows'],['phase5_actor_test','All test actor records, events, scores'],['phase5_bev_test','1,000 NPZs and original stills'],['phase5_final_audit','Reproduced metrics and source manifest'],['phase5_review_graphics','Chat collection, plots, equations, actual images/videos']],[.48,.52]),
 P('Windows Downloads/DriveScene_Phase5_Evidence and Downloads/DriveScene_Phase5_Review_Graphics retain SHA-256 verified mirrors. Original dataset and upstream checkpoints/caches are referenced rather than copied wholesale. Ten original camera photos are copied into review assets (one existing plus nine new). Off-device backup remains outstanding.'))
A('Source scripts and frozen configuration',sec,
 T(['Script','Role'],[['phase5_actor_pilot.py','Memory, replay, residual fit'],['phase5_actor_development.py','Classical development comparison'],['phase5_prepare_learned_train.py','Training-only replay'],['phase5_train_learned_gate.py','Fit, score and select three models'],['phase5_extent_recovery_dev.py','Extent and delayed recovery'],['cache_phase5_sealed_test.py','Frozen test cache'],['phase5_evaluate_sealed_test.py','Held-out gate evaluation'],['phase5_bev_sealed_test.py','Integrated spatial evidence'],['audit_phase5_final.py','Saved-output verification'],['export_phase5_chat_review.py','Approved static visual export'],['export_phase5_approved_study_guide.py','This PDF and inclusion verification']],[.55,.45]),
 P('Configurations: phase5_frozen_split.json, phase5_development_protocol.json, phase5_learned_protocol.json, phase5_frozen_test_selection.json and phase5_research_disposition.json. Project log and report context retain provenance, decisions, negative findings and source hashes.'))
sec='12 / SUPPLEMENTAL PLOTS'
for i,r in m.items():
 if not i.startswith('SUP_'):continue
 A('Original plot | '+r['title'][3:].replace('_',' '),sec,F(i,5.2,'Original archived measured plot; retained even when the chat-review plot contains similar values.'),
 P('The exact plotted source CSV is archived alongside this figure. This appendix preserves the original supplemental plots without treating repeated measurements as independent evidence.'))
assert len(m)==114 and set(m)==set(allocation),(len(m),set(m)-set(allocation))
# Appendix index, including page numbers for all 105 approved items and nine additions.
ordered=sorted(allocation,key=lambda i:(allocation[i],i))
for start in range(0,len(ordered),18):
 ids=ordered[start:start+18]
 A('Visual inclusion index '+str(start//18+1),'13 / ASSET INDEX',
 T(['Asset ID','Saved item','Page'],[[i,m[i]['title'].replace('_',' '),str(allocation[i])] for i in ids],[.35,.55,.10]),
 P('All approved review items and the added unmodified source photographs are included individually. The accompanying CSV has image hashes, source paths and verified PDF page numbers.'))
# Use exact previous guide renderer for continuity.
src=(R/'src/v2/export_phase3_study_guide.py').read_text()
renderer=src[src.index('import math\nfrom matplotlib.backends.backend_agg'):src.index('def main():')].replace('Phase 3 of 12','Phase 5 of 12')
exec(renderer)
if __name__=='__main__':
 DEST.mkdir(exist_ok=True)
 # Render in QA directory first; publish only after verifying.
 temp=QA/'candidate.pdf'
 with PdfPages(temp,metadata={'Author':'Michael Arrant','Title':'DriveScene V2 - Phase 5 Technical Study Guide','Subject':'Persistent actor state, learned relevance and BEV integration','Creator':'DriveScene approved study guide exporter'}) as pdf:
  for i,(title,section,els) in enumerate(pages,1):render_page(i,title,section,els,pdf)
  assert pdf.get_pagecount()==len(pages)
 assert collections.Counter(used)==collections.Counter(str((C/r['png']).resolve().relative_to(ASSET)) for r in m.values())
 import fitz
 doc=fitz.open(temp);assert len(doc)==len(pages)
 for n,p in enumerate(doc,1):
  txt=p.get_text();assert 'DRIVESCENE V2' in txt and len(p.get_links())>=1,(n,'header/footer')
  expected=[i for i in allocation if allocation[i]==n]
  for i in expected:assert i+' |' in txt,(n,i,'missing caption')
  assert len(p.get_image_info())>=len(expected),(n,len(p.get_image_info()),len(expected))
  p.get_pixmap(matrix=fitz.Matrix(1,1)).save(QA/f'pdf_page_{n:03d}.png')
 # Confirm every actual image was drawn and caption present; all 114 IDs distinct.
 inclusion=[]
 for i in ordered:
  r=check[i].copy();r['pdf_page']=allocation[i];r['pdf_status']='verified_rendered';inclusion.append(r)
 write(DEST/'pdf_inclusion_checklist.csv',inclusion)
 # Contact sheets from actual PDF rasterization, 12 pages each.
 ps=sorted(QA.glob('pdf_page_*.png'));assert len(ps)==len(pages)
 for k in range(0,len(ps),12):
  batch=ps[k:k+12];sheet=Image.new('RGB',(3*240,math.ceil(len(batch)/3)*330),'#dbe4ed');dr=ImageDraw.Draw(sheet)
  for j,p in enumerate(batch):
   with Image.open(p) as im:
    im=im.convert('RGB');im.thumbnail((230,306));x=j%3*240;y=j//3*330;sheet.paste(im,(x+(240-im.width)//2,y+2));dr.text((x+8,y+313),p.stem,fill=INK)
  sheet.save(QA/f'contact_{k//12+1:02d}.jpg',quality=90)
 assert not PDF.exists(),PDF
 shutil.copy2(temp,PDF);assert sha(temp)==sha(PDF)
 report=dict(pages=len(pages),original_required=105,additional_raw_photos=9,verified_items=len(allocation),distinct_visuals=len(set(used)),bytes=PDF.stat().st_size,sha256=sha(PDF),scope='All saved visual IDs explicitly rendered, page captions and image presence verified. All actual PDF pages rasterized. Prior 105 unchanged; nine additional unmodified source photos. No new experiments or threshold tuning.')
 dump(DEST/'guide_summary.json',report)
 print('APPROVED GUIDE RENDERED',json.dumps(report),flush=True)
