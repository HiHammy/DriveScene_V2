"""Phase 6 approved study guide. Exact prior renderer; every manifest ID required."""
from pathlib import Path
import csv,json,hashlib,shutil,collections,math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[2];V=R/'results/v2';ASSET=V/'phase6_review_graphics';QA=V/'phase6_pdf_qa';DEST=ASSET/'09_technical_study_guide'
PDF=DEST/'DriveScene_V2_Phase6_Technical_Study_Guide.pdf'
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
def write(p,a):
 with p.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader();w.writerows(a)
def dump(p,q):p.write_text(json.dumps(q,indent=2)+'\n')
m={r['id']:r for r in js(ASSET/'review_asset_manifest.json')};ck={r['id']:r for r in read(ASSET/'pdf_inclusion_checklist.csv')}
assert len(m)==len(ck)==130 and set(m)==set(ck)
for i,r in m.items():assert sha(ASSET/r['png'])==ck[i]['image_sha256'],i
pages=[];used=[];allocation={}
def P(t):return ('p',t)
def K(t):return ('key',t)
def T(h,r,w=None):return ('table',h,r,w)
def image_path(n):p=ASSET/n;assert p.is_file(),p;return p
def F(i,h=3.4,cap=None):
 r=m[i];kind={'conceptual':'Conceptual illustration','measured':'Measured result','summary':'Summary visual','table':'Reviewed table','equation':'Equation','actual_camera':'Original nuScenes photo','measured_overlay':'Measured camera overlay'}[r['kind']]
 c=f"{i} | {kind}: {r['title']}."
 if cap:c+=' '+cap
 elif r['note']:c+=' '+r['note']
 if r['kind']=='measured':c+=' Numerical source: '+(r['plot_csv'] or r['source'])+'.'
 return ('fig',r['png'],c,h,i)
def A(title,section,*el):
 out=[]
 for e in el:
  if e[0]=='fig':
   i=e[-1];assert i not in allocation,i;allocation[i]=len(pages)+1;out.append(e[:-1])
  else:out.append(e)
 pages.append((title,section,out))
q=js(V/'phase6_final_audit/summary.json')
sec='01 / OVERVIEW'
A('Metric motion and velocity estimation',sec,
 P('DriveScene V2 is a staged autonomous-driving perception research project. Earlier phases recognize road surfaces, estimate metric depth, form bird’s-eye-view (BEV) spatial evidence, associate actors across time and preserve hypotheses during missed observations. Phase 6 asks how those actors move through the physical world. This standalone guide assumes no prior DriveScene knowledge.'),
 F('X01',3.4),
 T(['Held-out result','Value'],[['Test cohort','25 scenes, 1,009 camera keyframes'],['Common labeled velocity comparisons','1,951'],['Selected estimator','Histogram gradient boosting'],['Acceptance gates','4 of 4 point estimates pass']],[.53,.47]),
 K('Phase 6 of 12: selected for continued research integration. Both five-log confidence intervals cross the required 5% improvement; no production or safety-qualified motion system is claimed.'))
A('The DriveScene research roadmap',sec,F('F01',5.7),P('The sequence progresses from spatial perception to temporal motion and then future prediction. Phase 6 estimates velocity, not future trajectories or collision risk. The camera geometry, tracking and persistent-state interfaces remain frozen.'))
A('Complete twelve-phase roadmap',sec,F('T01',6.7),P('A later stage consumes the output and limitations of earlier stages. Phase 7 will estimate future trajectories; Phase 8 will reason about uncertainty and conflicts with ego motion. No Phase 7 experiment is included here.'))
A('Upstream interfaces and limitations',sec,
 T(['Stage','Input to Phase 6'],[['Segmentation','Road and lane labels; not used as physical velocity truth.'],['Metric depth','Camera optical-axis distance converted into a visible-surface point.'],['Occupancy','Current FREE/OCCUPIED/UNKNOWN spatial evidence; never overwritten by this estimator.'],['Tracking','Confirmed current detections, scene-local track IDs, boxes and timestamps.'],['Persistent state','Observed vs missing hypothesis, metric age, last point and history.']],[.3,.7]),
 P('The upstream DS-Track-A association and Phase 5 TTL2 plus MLP relevance decision are not retrained. Natural front-camera current observations feed the motion estimator; artificial detector loss is only a separate propagation diagnostic. The reference labels are used only for supervised targets and scoring.'),
 K('A detected object is not necessarily tracked correctly, a surface point is not a centroid, and an old remembered point is not a current measurement. These distinctions are central to this phase.'))
sec='02 / MOTION FOUNDATIONS'
A('Apparent motion versus world motion',sec,F('F02',4.7),
 P('An ego vehicle moving 5 m toward a stopped vehicle changes the separation from 20 m to 15 m in one second. The stopped vehicle still has zero world velocity. Its image size and position change because the camera moved. The purpose of ego compensation is to place observations in a common physical frame before comparing them.'),
 P('World velocity describes motion relative to the environment; relative velocity subtracts ego velocity; radial closing rate measures how quickly distance along the current line of sight decreases. None is a substitute for the others.'))
A('Interactive illustration: closing',sec,F('F03',3.1),F('X03_equal',3.1),
 P('Same-lane simplification: ego at 10 m/s and actor at 4 m/s gives actor relative velocity -6 m/s and closing rate +6 m/s. Equal world speeds imply zero relative speed.'))
A('Interactive illustration: receding and stopped',sec,F('X03_away',3.1),F('X03_stopped',3.1),
 P('If the actor travels faster than ego, the separation increases. A stationary actor ahead of an ego vehicle traveling at 10 m/s has positive closing rate 10 m/s. All 336 slider input/output combinations are archived in F03_all_slider_states.csv, including these four static cases.'),
 K('These are conceptual 1D examples, not measured nuScenes results.'))
A('Backprojecting the camera observation',sec,F('F04',4.2),F('E01',1.05),
 P('u and v are pixel coordinates, fx and fy focal lengths in pixels, cx and cy principal point, and z optical-axis metric depth in meters. The pinhole model backprojects a pixel into a three-dimensional camera-frame point. In DriveScene this is a visible-surface proxy obtained from the detection region, not an exact actor centroid.'))
A('Camera, ego and world coordinates',sec,F('F05',3.7),F('E02',.95),F('E03',.95),
 P('R_ec and t_ec are the calibrated camera-to-ego rotation and translation. R_ge and t_ge use the dataset ego pose to map the point into the global frame. Comparing global points across timestamps removes ideal rigid ego motion. The experiment assumes supplied calibration and localization; it does not independently validate localization.'))
A('Finite differences amplify position noise',sec,F('E04',1.1),F('E05',.95),F('E06',.95),
 P('For a stationary actor at 30 m, estimates of 28 and 32 m separated by 0.5 s imply a spurious 8 m/s velocity (28.8 km/h). For independent equal-variance position noise, subtracting two noisy measurements adds their variances, and dividing by elapsed time scales variance by the inverse square of the interval. Actual depth residuals may be temporally correlated.'),
 K('The shorter the differentiation interval, the greater the independent-noise amplification. A smoother estimate may lag real motion.'))
A('Illustrative position and velocity noise',sec,F('F06A',3.4),F('F06B',3.4),P('These numerical examples are synthetic mathematical illustrations. They explain the baseline failure, not an experimentally measured distribution. The underlying example numbers are preserved in CSV.'))
A('Relative motion and closing rate',sec,F('F07',3.6),F('E07',.9),F('E08',.9),F('E09',.9),
 P('Subtract ego velocity in the same world frame. Normalize the displacement from ego to actor to obtain a unit line-of-sight direction. The negative dot product is positive when separation is decreasing. An actor moving perpendicular to the line of sight may have near-zero radial closing rate while moving rapidly.'),
 K('Instantaneous radial closing rate alone cannot predict collision. Trajectory intersection, uncertainty and the ego path are separate problems.'))
sec='03 / EXPERIMENT DESIGN'
A('Frozen dataset allocation',sec,F('F08',2.5),F('T02',3.25),
 P('The pilot is two training scenes, 80 frames, not extra data. Training and development reuse compact Phase 4/5 caches. The final test contains 25 previously unallocated exact scenes from official nuScenes training data, excluding documented historical scene allocations and mini/official-validation cohorts.'),
 K('The 17 logs are disjoint between Phase 6 partitions, but the five test recording logs had prior project-level exposure. This is not a claim of independence from all historical data or model pretraining.'))
A('Annotation-derived velocity reference',sec,F('F09',3.6),F('E10',1.05),
 P('Use adjacent annotation centers and actual sample timestamps to calculate a centered finite difference when both neighbors exist. Use permitted one-sided differences at track boundaries; reject intervals outside (0, 1.6] seconds. Future annotation data are used only in reference targets, never in inference features.'),
 P('Camera and sample timestamps are asynchronous; all timing offsets are retained. The reference audit reconstructed 3,850 measurement records and 1,009 frame timing records. The reference is a center-displacement derivative rather than exact instantaneous physical velocity.'))
A('Causality, eligibility and error definitions',sec,
 P('A current observed row with a valid raw surface point is eligible to update the estimator. Missing hypotheses and observed rows without current metric depth do not update it. Velocity needs at least two observations; reset history if time between valid points exceeds 2.05 s. Earlier features and current measurements only are allowed.'),
 P('Match current tracked detections to annotation references using the frozen evaluation protocol. The reference ID is joined after feature extraction. Evaluate all models on the same current-metric, history-valid, reference-supported rows. Report missing support instead of assuming unmatched actors are wrong.'),
 P('Ego velocity is the causal backward difference of supplied ego positions on camera timestamps. Estimated radial closing uses measured surface line of sight; reference closing uses annotation-center line of sight and the same ego velocity. Yaw-longitudinal relative velocity is separately evaluated.'),
 K('The motion error includes effects of depth, visible-surface changes, reference association and timestamp mismatch. It is not a pure isolated velocity-sensor error.'))
sec='04 / CLASSICAL ESTIMATION'
A('Stationary, finite difference and EMA',sec,F('E11',.95),F('E12',1.0),
 P('Zero-world-velocity is a meaningful baseline because many observed actors are parked. It does not imply zero radial closing. Finite differences are defined in E04. Exponential moving average (EMA) combines the current finite-difference velocity with the earlier smoothed estimate. Alpha=0.35; smaller alpha rejects rapid fluctuations but can delay responses.'),
 P('For every method, compare the same reference-supported history rows. Treat the first observation as unavailable for nonzero estimators. The stationary baseline is evaluated on that common subset.'))
A('Weighted least-squares regression',sec,F('F10',3.8),F('E13',1.0),F('E14',.95),
 P('Fit a line to global XY observations within the preceding 2.05 seconds. The intercept is a position and the slope a velocity. The weights are inversely proportional to the squared training-derived per-axis residual scale (floor 1). The plotted points are conceptual.'),
 P('The uncertainty proxy reflects both depth error and visible-surface-to-center mismatch. It is not a calibrated measurement-noise model.'))
A('Constant-velocity Kalman state',sec,F('E15',.95),F('E16',2.3),F('E17',1.65),
 P('The four-dimensional state stores XY position and XY velocity. The transition matrix advances position by velocity times actual elapsed time. The observation matrix selects position only because the camera pipeline supplies a metric point, not direct velocity. Initial velocity is zero with variance 100 (m/s)^2 per axis; initial position variance uses the range proxy.'))
A('Kalman prediction and process uncertainty',sec,F('E18',.95),F('E19',1.0),F('E20',1.75),
 P('Propagate the previous state and covariance through the constant-velocity transition. Acceleration-noise standard deviation is 2 m/s²; the matrix G maps acceleration into the position and velocity state. Q=4GGᵀ adds uncertainty during prediction. The choice was a fixed pilot setting, not a calibrated physical motion prior.'))
A('Kalman correction and covariance',sec,F('E21',1.1),F('E22',1.05),F('E23',1.05),
 P('The Kalman gain weighs the innovation, the difference between a new observed position and the predicted position. The measurement covariance uses the per-axis range residual proxy. The Joseph covariance update improves numerical stability. The filter retains position-velocity correlation so position measurements can correct inferred velocity.'),
 K('A missing observation causes no correction. The filter covariance is not a calibrated physical velocity confidence interval.'))
A('Complete Kalman estimation pipeline',sec,F('F11',5.8),
 P('Use actual timestamps, valid positions and persistent tracker identity. Prediction precedes measurement correction. Do not reinsert the predicted position as an independent measurement. The CV filter is a baseline, not the selected final estimator.'))
A('Train-only pilot results',sec,F('F12',4.8),
 P('Two training scenes, 80 keyframes and 265 common reference-supported comparisons. Constant-velocity KF mean vector error 2.516 m/s is modestly below the stationary baseline 2.663 m/s; finite differences are 5.756 m/s. Five synthetic sanity tests verified initialization, exact constant velocity, irregular intervals, ego closing and history reset.'),
 K('A small pilot is for feasibility, not architecture selection or generalization.'))
A('Full training baseline results',sec,F('F13',4.7),
 P('Across 32 training scenes, 1,281 keyframes and 3,454 common labeled rows, the stationary baseline is 2.117 m/s, while CVKF is 3.189 m/s. Finite differences, EMA and WLS are also worse than the stationary assumption. The two-scene pilot improvement did not persist across the wider training cohort.'))
A('Stationary versus moving failure',sec,F('F14',4.1),F('T03',2.4),
 P('Stationary actors comprise about 61% of the common training rows. The filter reduces moving-actor error from 7.336 to 4.061 m/s but increases stationary error from 0.066 to 3.115 m/s. Pooling hides this trade-off. The next experiment asks whether the filter can be selectively suppressed.'))
sec='05 / ADAPTIVE ESTIMATION'
A('Adaptive motion-gating architecture',sec,F('F15',3.4),F('E24',1.0),
 P('The first learned approach multiplies the existing Kalman velocity vector by a scalar between zero and one. The model can suppress false motion but cannot rotate a wrong direction or invent a missing component. Compare deterministic scaling, speed gates, uncertainty-normalized shrinkage and a learned logistic motion score.'))
A('Adaptive scaling policies',sec,F('F16',4.5),
 P('Fixed weights 0.25, 0.5 and 0.75 shrink every velocity. Noise-aware shrinkage uses net displacement divided by the combined uncertainty proxy of current and oldest retained points. A speed gate either keeps or discards the complete Kalman estimate. Curves above are conceptual illustrations.'))
A('Logistic motion score and hard/soft gates',sec,F('E25',1.05),F('E26',.95),F('E27',1.65),
 P('The positive target is reference speed >=2 m/s. Nineteen causal features encode sigma, range, history count and span, four classical speed estimates, net displacement, displacement-to-noise ratio, path length, directional consistency, KF/WLS disagreement and six class indicators. Standardize and fit logistic regression inside each training log fold.'),
 P('The learned soft gate uses the sigmoid score directly; hard gates compare to thresholds 0.3, 0.5 and 0.7. The score is not a calibrated probability of physical motion.'))
A('All adaptive training results',sec,F('T04',6.3),P('The best heuristic fixed scale 0.25 has 2.214 m/s pooled vector MAE; the best learned hard gate 0.7 reaches 2.106 m/s, only about 0.53% below stationary. No configuration meets all frozen criteria.'))
A('Adaptive operating points',sec,F('F17',4.7),
 P('Eight recording-log-out-of-fold scores yield motion classification AUC 0.7722. A classifier can rank moving actors reasonably while still failing the quantitative velocity objective. Fit a final logistic model on all training logs; select the best heuristic and learned gate for diagnostic development only.'))
A('Adaptive development failure',sec,F('F18',4.6),
 P('On 19 scenes, 768 keyframes and 1,727 common labeled rows, the learned gate improves pooled vector error from 3.229 to 2.655 m/s and closing error from 3.010 to 2.435 m/s. Its moving-actor error 6.653 m/s exceeds the required 5.989 m/s maximum. The learned gate is rejected, despite pooled improvement.'),
 K('Scalar gating is fundamentally restricted by the quality and direction of its underlying velocity estimate.'))
sec='06 / MISSING OBSERVATIONS'
A('Motion through temporary observation loss',sec,F('F19',4.4),
 P('Phase 5 retains missing-actor candidates using fixed TTL2 and an MLP relevance gate. Phase 6D examines the TTL2 candidate pool before learned relevance filtering. In natural and artificially induced detector-output gaps, use only the last genuine metric measurement and a causal velocity history. This is not total sensor blackout: camera and global motion compensation remain available.'))
A('Three candidate propagation policies',sec,F('E28',1.0),F('E29',1.0),F('E30',1.0),
 P('Hold the last global surface point; add full CV Kalman velocity times elapsed time; or add 0.25 times that displacement. The propagated point is never fed back into the observation update. A missing actor must have valid prior velocity history and age <=2.05 s to enter this diagnostic. The reference is a current projected annotation center, not dense physical truth.'))
A('Development and held-out propagation',sec,F('F20',4.7),
 P('Development contains 1,656 supported hypotheses with prior velocity history (199 natural and 1,457 masked). Mean surface-to-centroid error drops from 6.121 m to 5.844 m for scaled propagation (4.54%). The held-out improvement shrinks to roughly 0.63%: 7.229 to 7.184 m. Full CV worsens pooled test error to 7.501 m.'))
A('Natural versus induced observation gaps',sec,F('F21',4.0),F('T05',2.5),
 P('Natural scaled propagation slightly regresses relative to stationary memory. Masked and natural scenarios share actors and frames, so these counts are not independent physical actors. This is a fixed CV propagation diagnostic, not evaluation of the selected learned HGB velocity on gaps or specifically the Phase 5 MLP-selected hypotheses.'),
 K('Do not change Phase 5 persistence. Missing-actor propagation remains unresolved.'))
sec='07 / LEARNED GEOMETRY'
A('Direct velocity regression',sec,F('F22',4.1),
 P('Instead of merely suppressing a potentially incorrect Kalman vector, the second learned approach estimates both velocity components directly. The richer input combines image-plane geometry, depth history, ego compensation and classical velocity features. If the actor were stationary, its previous global point should project into the current camera at a predictable location. Actual observations can deviate from that stationary prediction.'),
 K('The geometric cues remain imperfect: partial occlusion, truncation, changing orientation and depth bias may create apparent movement.'))
A('Pinhole scaling as a motion cue',sec,F('E31',.95),F('E32',.95),F('E33',1.05),
 P('For an ideal upright object of physical height H at depth z, projected pixel height is proportional to focal length times H divided by depth. Taking logarithms converts multiplicative changes into additive differences. The log-height rate can encode approach or recession, but object orientation and detector-box boundaries may also change. The model uses width and height rates, not an assumed known physical height.'))
A('Ego-compensated bearing residual',sec,F('E34',1.1),
 P('Project the previous global point into the current camera using the current calibrated pose. Divide its camera-frame X and Y by optical-axis depth to obtain a normalized bearing. Subtract this stationary projection from the observed box-center bearing and divide by elapsed time. The implementation guards near-zero projection depth. Use the most recent and earliest retained metric records to capture short- and longer-history cues.'),
 P('Static reprojection is only a feature: a bad prior depth or a change in visible surface produces a residual even for a stationary actor. No reference annotation is used to form the feature.'))
A('The 46-dimensional feature vector',sec,F('F23',3.5),F('T06',3.8),
 P('Fifteen current geometry/reliability features, eight classical velocity components, sixteen temporal residuals, one net-to-path displacement ratio and six class indicators. This schema is frozen and the exact field order archived.'))
A('Local versus global velocity targets',sec,F('E35',1.0),F('E36',1.6),F('E37',1.0),
 P('Rotate the world-frame velocity into axes aligned with the current ego yaw. This makes forward/lateral relationships less dependent on arbitrary road orientation. It does not subtract ego velocity: these are world velocity components represented in local axes. After inference, rotate the predicted vector back to global XY. Ego-relative velocity and closing are then derived using ego motion.'),
 K('The local-to-global rotation is orthonormal, so the Euclidean velocity vector error is invariant to this change of coordinates.'))
A('Exact feature schema and inference contract',sec,
 T(['Family','Example features'],[['Ego motion and geometry','Yaw-aligned ego velocity, actor XY, range, optical depth'],['Reliability','Sigma proxy, observation count/span, hits, score'],['Box cues','Log width/height, normalized bearing'],['Classical motion','FD, EMA, WLS and CVKF local XY'],['Latest / earliest history','Displacement rates, bearing residuals, log scale rates, depth and scale residuals'],['Consistency and class','Net/path ratio and six class indicators']],[.34,.66]),
 P('Current metric observation and sufficient valid history are required. Only historical and current measurements are available to inference. Feature clipping to [-1000,1000] prevents extreme numerical inputs. Reference annotation centers and velocities are joined after feature extraction. The target is local world velocity; models are fitted on labeled rows and may infer on rows without reference support.'),
 K('The 46-feature matrix, label array, feature index and frozen model are saved separately, so training and evaluation can be audited.'))
sec='08 / MODEL ARCHITECTURES'
A('Linear and tree ensemble baselines',sec,F('F24A',3.0),F('E38',.95),F('F24B',2.7),
 P('Ridge regression minimizes squared residuals with an L2 penalty (alpha=30), after fitting feature standardization on the training fold. Extra Trees averages randomized decision-tree predictions, using 80 trees, minimum leaf size 12 and max_features 0.8. Trees can model nonlinear feature interactions without assuming linear velocity relationships.'))
A('Boosting and neural network baselines',sec,F('F24C',3.1),F('F24D',3.1),
 P('Gradient boosting sequentially adds trees that improve the existing prediction. Histogram binning makes numerical split selection efficient. The MLP is a nonlinear fully connected network with hidden widths 32 and 16. Architecture drawings are schematic, not exact counts of trees or neurons.'))
A('Selected histogram gradient boosting',sec,F('E39',1.15),F('E40',1.15),F('F25',3.8),
 P('Fit separate histogram gradient-boosting regressors for forward and lateral local-world velocity. Absolute-error loss is less sensitive to large residuals than squared error. The fitted objective is componentwise absolute error, which differs from the Euclidean vector MAE used for final evaluation.'))
A('Model configuration and limitations',sec,F('T07',4.2),
 P('The selected HGB uses absolute loss, at most 100 iterations, maximum 15 leaves per tree, minimum 30 samples per leaf, L2 regularization 3 and seed 42. The MLP uses learning rate 0.002, batch 128, alpha 0.1, maximum 100 iterations and seed 42. The MLP reached its iteration limit with convergence warnings.'),
 K('This supports rejecting the evaluated MLP configuration, not concluding neural networks are inherently unsuitable. The selected estimator is a supervised tree ensemble, not reinforcement learning or a generative world model.'))
sec='09 / TRAINING AND SELECTION'
A('Recording-log cross-validation',sec,F('F26',4.5),
 P('The eight training logs form eight leave-one-log-out folds. For each candidate, fit on the other seven logs and predict every held-out log. Standardization and model fitting use only the fitting portion. Pool out-of-fold predictions for candidate selection. The final chosen model is refit on all training data before development. This avoids random frame-level leakage between highly correlated observations.'))
A('Training out-of-fold comparison',sec,F('F27',4.8),
 P('The stationary baseline gives 2.117 m/s vector MAE; ridge 2.499, Extra Trees 2.002, HGB 1.900 and MLP 2.292. HGB closing MAE is 1.743 versus stationary 1.966. Both Extra Trees and HGB pass the training gates. Select the gate-qualified candidate with lowest pooled vector MAE: HGB.'))
A('Training subgroup trade-offs',sec,F('F28',4.8),
 P('HGB has stationary MAE 0.824 m/s and moving MAE 4.809 m/s. The Kalman filter remains better for moving actors (4.061 m/s), but has stationary MAE 3.115 m/s. HGB preserves enough of the moving improvement while reducing false motion on stationary actors. This is a trade-off, not a universally superior model.'))
A('Exploratory development comparison',sec,F('F29',4.8),
 P('HGB improves vector MAE from 3.229 to 1.940 m/s (39.9%) and closing MAE from 3.010 to 1.821 m/s (39.5%). All four development point-estimate gates pass. The model was selected from training out-of-fold results, but development had already been examined during the earlier adaptive and gap experiments. Treat this as exploratory development evidence.'),
 K('Freeze exact model, source files, split, feature schema and acceptance rules before accessing the reserved test.'))
sec='10 / HELD-OUT RESULTS'
A('Sealed test cache and provenance',sec,F('F30',3.4),
 P('The reserved 25 exact scenes contain 1,009 CAM_FRONT keyframes, 9,920 detections and 9,898 valid metric detection points. Reuse frozen YOLO detection, metric depth, appearance embedding and DS-A tracking configuration. Cache only compact per-detection geometry, embeddings, references and frame metadata; no dense depth maps.'),
 P('Replay natural observations and the four artificial detector-loss durations using frozen upstream association. No model changes after opening the test. The new scene allocation is log-disjoint within Phase 6, not across the entire project.'))
A('Which observations enter the comparison?',sec,F('F31',4.3),
 P('3,851 observed track rows produce 3,850 valid current metric measurements; 3,444 have sufficient history. Of these, 1,951 have a valid matched reference velocity and enter the common comparison. That is approximately 50.7% of observed rows. The remaining rows are not necessarily incorrect, but cannot contribute to this particular labeled metric.'),
 K('Reference-supported performance is conditional on detection, tracking, valid metric observations, history and reference support. It is not end-to-end recall.'))
A('Final held-out estimator comparison',sec,F('F32',4.8),
 P('HGB yields 1.574 m/s mean velocity vector error and 1.351 m/s radial closing-rate error. Stationary gives 1.904 and 1.614; CVKF 2.317 and 2.071. Finite difference, EMA and WLS are also worse in pooled error. Compare identical common reference-supported rows, not different availability populations.'))
A('Vector error versus speed error',sec,F('E41',1.1),F('E42',1.1),F('T08',3.6),
 P('Vector MAE averages Euclidean prediction error; speed MAE compares magnitudes only. A correct speed with the wrong direction can have a large vector error. RMSE weights larger errors more heavily. Yaw-longitudinal error describes the forward relative component, while radial closing uses the instantaneous line of sight.'))
A('Motion composition and subgroup results',sec,F('F33',3.6),F('F34',3.4),
 P('The test includes 1,249 stationary, 218 slow and 484 moving comparisons. The selected model is much better than zero for moving actors (4.421 vs 6.968 m/s), yet worse than CVKF (3.679 m/s). For stationary actors HGB error is 0.542 m/s, compared with CVKF 1.860 and zero 0.066. The selected model balances groups rather than dominating all.'))
A('Predeclared acceptance criteria',sec,F('T09',3.5),F('E43',1.1),
 P('Require >=5% improvement on pooled vector and closing MAE, stationary vector MAE <=1.25 m/s and retention of at least half the CVKF gain over zero for moving actors. All four point estimates pass: 17.34%, 16.28%, 4.421 m/s against maximum 5.323 and 0.542 m/s against maximum 1.25.'),
 K('Passing the point estimates does not establish that the improvement generalizes.'))
A('Paired log-cluster uncertainty',sec,F('F35',4.1),
 P('Use 10,000 paired resamples of the five test recording-log clusters. Each resample keeps within-log observations together and compares pooled error sums. The vector improvement interval is 0.92% to 30.28%; closing improvement interval is -1.91% to 30.88%. Both cross the 5% gate, and the closing interval includes zero. Five clusters provide limited statistical support.'),
 K('Promote only for research integration, not a proven robust or safety-qualified estimator.'))
A('Recording-log variability',sec,F('F36',4.6),
 P('Four logs improve in both primary metrics and one regresses substantially. The log-level spread is not independent actor-level uncertainty. These post-freeze descriptive diagnostics are not used to tune the consumed test set.'))
sec='11 / FAILURE ANALYSIS'
A('Range-dependent motion reliability',sec,F('F37',4.7),
 P('Within 10 m HGB is worse than both zero and CVKF on the pooled range slice. Intermediate and far groups improve over both baselines, but far error remains worse than intermediate. Monocular depth reliability is a plausible contributor; different speed and class compositions across ranges prevent a causal attribution from the subgroup alone.'))
A('Actor class limitations',sec,F('F38',4.2),F('T10',2.8),
 P('Cars account for 1,491 of 1,951 common labeled rows (76.4%). Truck, pedestrian and bus results vary; bicycle support is only 12 rows and motorcycles have none. The test cannot establish consistent motion performance across all road-user categories.'))
A('Reference continuity and association errors',sec,F('F39',4.8),
 P('For 1,656 rows with the same previous reference identity, HGB error is 1.493 m/s; for 295 rows with a different or unmatched prior reference, it is 2.025 m/s. CVKF deteriorates especially strongly in the latter group. The category includes missing prior matches and possible identity changes, not a verified count of ID switches.'),
 K('Track identity errors can create physically meaningless differences between positions. The motion estimator does not repair association.'))
sec='12 / ACTUAL CAMERA EVIDENCE'
A('Measured scene selection',sec,F('F40',4.3),
 P('Eligible test scenes have at least 20 reference-supported velocity comparisons. Select lowest, median and highest scene HGB vector MAE among eligible scenes: scene-0376, scene-1045 and scene-0377. This is a descriptive post-freeze selection of velocity-error cohorts, not a ranking of complete perception quality.'))
cm=read(ASSET/'camera/source_photo_manifest.csv')
for j,(scene,co,primary,fig) in enumerate([('scene-0376','Lower error','21','41'),('scene-1045','Middle error','21','42'),('scene-0377','Higher error','23','43')],1):
 extra=([F('T11',2.5)] if j==2 else [F('T12',2.5)] if j==3 else [])
 note=['Daylight urban road with parked vehicles. The estimator returns relatively small velocities for several actors. Frame 21 includes track 19 and track 7 with about 0.33 and 0.25 m/s errors.','Nighttime scene with wet pavement, reflections and surrounding traffic. Track 17 has an accurately estimated global Y component but a large global X error (5.91 m/s vector error).','Daylight scene with a relatively distant vehicle ahead. Track 2 has an 8.25 m/s vector error: the estimate substantially underestimates physical speed. A visually ordinary scene can still expose motion-estimation failure.'][j-1]
 A(co+' scene: '+scene,sec,F('X13_'+str(j),3.3),*extra,P(note),P('The following three pages pair unmodified dataset photos with corresponding measured outputs. The scene mean is computed over all eligible reference-supported velocity rows, not just these selected frames.'))
 for r in [r for r in cm if r['scene']==scene]:
  f=r['frame'];ida='F'+fig+'A' if f==primary else 'CAM_'+scene+'_'+f+'_A';idb='F'+fig+'B' if f==primary else 'CAM_'+scene+'_'+f+'_B'
  A(f'{co} | {scene} frame {int(f):02d}',sec,F(ida,3.35,'Byte-identical original dataset photograph; source hash verified.'),F(idb,3.75,'Current tracked boxes and measured velocity vectors. Cyan=HGB; amber=annotation-derived reference.'),
   P('Both arrows originate at the measured surface point and use a one-second vector scale. They are not predicted future trajectories, object footprints or a new occupancy grid. The reference arrows are evaluation overlays, not inference inputs.'))
A('Measured distant-actor vector failure',sec,F('F44',4.6),
 P('Track 2 in scene-0377 frame 23: estimate (+2.04,-0.73) m/s versus reference (+9.48,-4.29) m/s. Euclidean vector error is 8.25 m/s. The actor is detected and tracked but estimated motion is inaccurate. The figure uses equal axis scaling and a common vector origin.'))
A('Real photographs, overlays and videos',sec,F('X14',3.2),
 P('Nine original source photos and nine measured overlays are embedded in the nine paired example pages. Three actual driving videos are saved separately in the videos folder at 2 FPS playback, not measured inference throughput. The source-photo manifest links the original image path and SHA-256 to the exact overlay.'),
 T(['Saved media','Location'],[['Original images','camera/raw_camera/'],['Measured overlays','camera/measured_overlays/'],['Three videos','videos/'],['Source photo manifest','camera/source_photo_manifest.csv']],[.46,.54]),
 K('Conceptual diagrams elsewhere in this guide are explicitly distinguished from actual photographs and measured output.'))
sec='13 / CONCLUSIONS'
A('Final research architecture',sec,F('F45',5.8),
 P('Frozen perception -> current metric actor observations -> causal measurement history -> 46-dimensional features -> HGB local-world velocity -> global conversion -> relative and radial motion. Observed Phase 3 occupancy, Phase 4 identities and Phase 5 persistence remain unchanged. No velocity is fabricated when sufficient metric history is unavailable.'))
A('Research disposition and limits',sec,F('T13',5.9),
 P('All held-out point-estimate gates pass. The confidence intervals cross both primary improvement requirements, near-range performance and moving-actor errors remain problematic, and missing-observation motion propagation is not promoted. No calibrated velocity uncertainty, future prediction or collision-risk estimate is established.'))
A('Independent saved-output audit',sec,F('F46',3.8),
 P('400 test shard files hash-verified; 10,332 velocity prediction rows checked; 3,850 annotation-derived measurement references and 1,009 frame timings audited; frozen model inference reproduced exactly from saved feature rows. Error metrics and gap propagation equations were independently recalculated from the saved outputs.'),
 K('This is not independent re-inference of all upstream detections, tracking assignments or feature extraction. Reference associations may still be wrong.'))
A('Technical defense and self-test',sec,
 P('1. Derive the camera backprojection and camera-to-global transforms. Explain optical-axis depth versus radial distance and visible surface versus annotation center. 2. Derive finite-difference noise variance under independent equal-variance assumptions. Explain why stationary wins pooled training error. 3. Derive the four-state constant-velocity Kalman filter, H, Q, K and Joseph covariance update. Explain why predicted memory is not a new observation.'),
 P('4. Explain why scalar velocity gating fails when direction is wrong. Derive the normalized bearing residual and log box-scale rate. Explain the 46 input features and ego-yaw-aligned targets. 5. Explain how HGB differs from an MLP and why the absolute-loss objective is not identical to vector MAE. 6. Explain grouped cross-validation, frozen test gates and five-log bootstrap. Reproduce 17.34% and 16.28% improvements.'),
 P('7. Explain the support funnel, class imbalance, near-range regression, and why moving-actor performance matters. 8. Explain why radial closing is not collision probability and why Phase 7 still needs a trajectory prediction baseline.'),
 K('Be able to explain the limitations as clearly as the headline metrics.'))
A('Evidence archive and reproduction',sec,
 T(['Folder under results/v2','Contents'],[['phase6_motion_pilot / train / development / test','Classical comparisons, measurement rows, frame timing, source hashes'],['phase6_adaptive_train / development','Logistic model, out-of-fold scores, feature CSV, predictions'],['phase6_geometry_train / development / test','46-feature NPZ, index, model weights, predictions, metrics'],['phase6_gap_development / test','Raw candidate propagation outputs, comparisons'],['phase6_test_cache / actor_test','Compact detection cache and frozen replay'],['phase6_final_audit / reference_audit','Verified metrics, paired log sums and reference audit'],['phase6_review_graphics','All reviewed diagrams, equations, plots, real images and videos']],[.48,.52]),
 P('Windows Downloads contains DriveScene_Phase6_Evidence and DriveScene_Phase6_Review_Graphics. The original 614 experimental files total 91.56 MB; the review collection is 335 inventoried files (24.01 MB) before this guide. Upstream caches and datasets are referenced rather than duplicated. Off-device backup remains outstanding.'))
A('Code, frozen configuration and handoff',sec,
 P('Primary scripts: phase6_motion_pilot.py, phase6_motion_development.py, phase6_motion_test.py, phase6_adaptive_motion.py, phase6_geometry_motion.py, phase6_gap_development.py, phase6_gap_test.py, cache_phase6_sealed_test.py, phase6_replay_test.py, phase6_audit_test.py and phase6_audit_reference.py. Visual preservation uses export_phase6_chat_review.py and phase6_finalize_review.py.'),
 P('Frozen configuration: phase6_frozen_split.json, phase6_pilot_protocol.json, phase6_adaptive_protocol.json, phase6_geometry_protocol.json, phase6_geometry_train_selection.json, phase6_frozen_test_selection.json and phase6_research_disposition.json. The project log records rejected approaches, model selection and caveats. The final test is consumed. Do not retune using it.'),
 P('Phase 7 should use the selected observed-actor velocity as a candidate input with explicit availability and measurement provenance, not assume accuracy or extend stale memory as ground truth. Start with controlled kinematic forecasts and appropriate reference-supported evaluation. No Phase 7 implementation has started.'))
A('Review and preservation checkpoint',sec,F('X15',3.8),
 P('The technical review was approved for preservation before PDF authorization. This guide embeds the entire registered review collection. The checkpoint graphic records that earlier state; the current PDF is authorized. The page index and separate CSV verify every original asset hash and its actual rendered page.'))
assert set(allocation)==set(m),(set(m)-set(allocation),set(allocation)-set(m))
ordered=sorted(allocation,key=lambda i:(allocation[i],i))
for k in range(0,len(ordered),18):
 ids=ordered[k:k+18]
 A('Visual inclusion index '+str(k//18+1),'14 / ASSET INDEX',T(['Asset ID','Saved item','Page'],[[i,m[i]['title'],str(allocation[i])] for i in ids],[.32,.58,.10]),P('Every registered visual is explicitly included. Image hashes and verification status are retained in the accompanying PDF inclusion checklist.'))
# Reuse the actual previous guide renderer.
src=(R/'src/v2/export_phase3_study_guide.py').read_text()
renderer=src[src.index('import math\nfrom matplotlib.backends.backend_agg'):src.index('def main():')].replace('Phase 3 of 12','Phase 6 of 12')
exec(renderer)
if __name__=='__main__':
 QA.mkdir(exist_ok=True)
 candidate=QA/'candidate.pdf'
 with PdfPages(candidate,metadata={'Author':'Michael Arrant','Title':'DriveScene V2 - Phase 6 Technical Study Guide','Subject':'Metric motion and velocity estimation','Creator':'DriveScene approved study guide exporter'}) as pdf:
  for i,(title,section,els) in enumerate(pages,1):render_page(i,title,section,els,pdf)
  assert pdf.get_pagecount()==len(pages)
 assert collections.Counter(used)==collections.Counter(r['png'] for r in m.values())
 import fitz
 doc=fitz.open(candidate);assert len(doc)==len(pages)
 for n,p in enumerate(doc,1):
  txt=p.get_text();assert 'DRIVESCENE V2' in txt and len(p.get_links())>=1,(n,'header/footer')
  expected=[i for i in allocation if allocation[i]==n]
  for i in expected:assert i+' |' in txt,(n,i,'missing caption')
  assert len(p.get_image_info())>=len(expected),(n,len(p.get_image_info()),len(expected))
  for b in p.get_text('blocks'):
   assert b[0]>=-1 and b[1]>=-1 and b[2]<=613 and b[3]<=793,(n,b[:4])
  p.get_pixmap(matrix=fitz.Matrix(1,1)).save(QA/f'pdf_page_{n:03d}.png')
 inclusion=[]
 for i in ordered:
  r=ck[i].copy();r['pdf_page']=allocation[i];r['pdf_status']='verified_rendered';inclusion.append(r)
 write(QA/'pdf_inclusion_checklist.csv',inclusion)
 ps=sorted(QA.glob('pdf_page_*.png'));assert len(ps)==len(pages)
 for k in range(0,len(ps),12):
  batch=ps[k:k+12];sheet=Image.new('RGB',(3*240,math.ceil(len(batch)/3)*330),'#dbe4ed');dr=ImageDraw.Draw(sheet)
  for j,p in enumerate(batch):
   with Image.open(p) as im:
    im=im.convert('RGB');im.thumbnail((230,306));x=j%3*240;y=j//3*330;sheet.paste(im,(x+(240-im.width)//2,y+2));dr.text((x+8,y+313),p.stem,fill=INK)
  sheet.save(QA/f'contact_{k//12+1:02d}.jpg',quality=90)
 report=dict(pages=len(pages),verified_items=len(allocation),distinct_visuals=len(set(used)),bytes=candidate.stat().st_size,sha256=sha(candidate),raw_photos=9,measured_overlays=9,equations=43,tables=13,scope='All 130 approved assets rendered; caption and image presence verified in actual PDF, all pages rasterized. Prior asset hashes unchanged. No new experiments or test tuning.')
 dump(QA/'guide_summary.json',report)
 print('CANDIDATE VERIFIED',json.dumps(report),flush=True)
