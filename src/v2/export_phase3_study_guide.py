"""Standalone Phase 3 technical study guide. Uses saved measured outputs, no new inference."""
from pathlib import Path
import shutil,csv,hashlib,json,textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[2]
ASSET=ROOT/"results/v2/phase3_review_graphics"
DEST=ASSET/"09_technical_study_guide"
DEST.mkdir(exist_ok=True)
PDF=DEST/"DriveScene_V2_Phase3_Technical_Study_Guide.pdf"
QA=ROOT/"results/v2/phase3_study_guide_qa"
QA.mkdir(exist_ok=True)
WIN=Path("/mnt/c/Users/Michael/Downloads/DriveScene_Phase3_Review_Graphics/09_technical_study_guide")
W,H=8.5,11
INK="#17273a"; MUT="#506274"; TEAL="#087f83"; LIGHT="#e9f4f4"; LINE="#dbe4ed"; BG="#ffffff"; RED="#b42318"
plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"mathtext.fontset":"dejavusans","figure.facecolor":BG})
pages=[];used=[]
def P(s):return ("p",s)
def E(s):return ("eq",s)
def K(s):return ("key",s)
def F(n,caption,h=3.0):return ("fig",n,caption,h)
def D(n1,n2,c1,c2,h=2.65):return ("pair",n1,n2,c1,c2,h)
def T(headers,rows,widths=None):return ("table",headers,rows,widths)
def A(title,section,*elements):pages.append((title,section,elements))
def image_path(n):
 if isinstance(n,int):
  folder="01_conceptual_diagrams" if n<=20 else "02_measured_plots"
  files=list((ASSET/folder).glob(f"{n:02d}_*.png"))
  assert len(files)==1,(n,files)
  return files[0]
 p=ASSET/n;assert p.is_file(),p;return p
A("Occupancy and free-space reasoning","01 / OVERVIEW",
 P("DriveScene V2 is a staged autonomous-driving perception research project. Phase 3 takes a front camera image, predicts road semantics, object detections and metric depth, then projects this evidence into a bird's-eye-view (BEV) grid. The goal is a reproducible spatial representation that later tracking and world-state modules can consume."),
 F(1,"Conceptual progression from image perception to spatial and temporal reasoning.",2.65),
 K("This is Phase 3 of 12. The engineering experiments are complete. The result is a research evidence interface, not a production driving or collision-avoidance system."),
 T(["Key result","Independent validation"],[["Dataset","146 scenes / 5,857 keyframes"],["Free-space recall","61.14% frame-macro"],["Occupied-space recall","22.35% frame-macro"],["False-free rate","5.66% overall; 19.47% at 0-10 m"]],[.4,.6]),
 P("How to use this guide: read the roadmap, then the geometry, experiments and evaluation chapters in order. Conceptual figures explain ideas; measured plots and real camera panels document evidence. No prior DriveScene knowledge is required."),
 P("Reading map: roadmap p. 2; foundations pp. 3-6; pipeline experiments pp. 7-11; temporal reasoning pp. 12-13; evaluation pp. 14-16; results pp. 17-19; failure analysis pp. 20-22; real measured examples pp. 23-26; handoff pp. 27-29."))
A("The complete V2 roadmap","01 / OVERVIEW",
 P("Phase 0 is a preparatory baseline freeze, outside the twelve numbered development phases. Each later phase builds on earlier measurements; this guide focuses on Phase 3 only. Future phases below describe intended scope, not completed results."),
 T(["Phase","Purpose","Status"],[
 ["0","Freeze V1 detector/tracker and baseline evidence","Preparatory"],
 ["1","Road and lane semantics; segmentation","Complete"],
 ["2","Camera calibration and metric 3D geometry","Complete"],
 ["3","BEV occupancy and free-space evidence","Current guide / complete"],
 ["4","Custom temporal object tracking and association","Planned"],
 ["5","Persistent world-state model and actor extent","Planned"],
 ["6","Motion-state estimation and ego compensation","Planned"],
 ["7","Trajectory prediction with baselines","Planned"],
 ["8","Uncertainty and potential path conflicts","Planned"],
 ["9","Controlled CARLA simulation validation","Planned"],
 ["10","Personal real-world footage validation","Planned"],
 ["11","Ablations and failure propagation","Planned"],
 ["12","Final report, demo and technical defense","Planned"]],[.10,.64,.26]),
 K("Phase 3 connects the question 'where is the observed surface?' to 'what evidence exists in physical space?' Phase 4 and beyond ask how that world changes over time."),
 P("The roadmap is a research plan, not a claim that this system can drive a vehicle. The camera-only model does not provide verified drivable space."))
A("What is an occupancy grid?","02 / FOUNDATIONS",
 P("A camera image is organized by pixels and perspective. A BEV grid is organized by physical coordinates relative to the ego vehicle (the vehicle carrying the camera). This makes it easier to compare the locations of objects and ground evidence."),
 F(2,"Schematic ego-centric grid. The illustration is reduced; the actual grid has 16,000 cells.",4.0),
 T(["State","Interpretation"],[["0 - UNKNOWN","Insufficient or conflicting evidence; not assumed empty."],["1 - FREE","Near-ground road evidence; not verified traversability."],["2 - OCCUPIED","Detector-associated surface evidence; not a full actor footprint."]],[.27,.73]),
 P("Actual geometry: 160 rows forward, 100 columns lateral, 0.5 m square cells, x in [0,80) m and y in [-25,25) m. Height z points up. Grid resolution is not localization accuracy."))
A("From pixels to metric 3D points","02 / FOUNDATIONS",
 P("The intrinsic matrix K describes the camera focal lengths and principal point. The depth network estimates optical-axis depth Z for each pixel (u,v). A pixel alone defines a viewing direction, not a unique physical location."),
 F(3,"Camera backprojection; the optical-axis depth is not the Euclidean distance along a slanted ray.",3.2),
 E(r"$X_c=(u-c_x)Z/f_x,\quad Y_c=(v-c_y)Z/f_y,\quad Z_c=Z$"),
 E(r"$\mathbf{p}_c=ZK^{-1}[u,v,1]^T$"),
 P("Here f_x and f_y are focal lengths in pixels, c_x and c_y the principal point in pixels. The resulting camera-frame point is in meters when Z is in meters. For example, with f_x=800 px, c_x=800 px, u=880 px and Z=20 m, X_c=2 m right."),
 K("An error in estimated Z moves the reconstructed point in all three coordinates. Calibration converts coordinates correctly; it cannot repair an inaccurate depth estimate."))
A("Coordinate frames and discretization","02 / FOUNDATIONS",
 D(4,5,"Camera axes: right, down, forward. Ego axes: forward, left, up.","Static example: x=18.4 m, y=2.3 m maps to row 36, column 54.",3.0),
 E(r"$\mathbf{p}_e=R_{ec}\mathbf{p}_c+\mathbf{t}_{ec}$"),
 E(r"$r=\lfloor X_e/0.5\rfloor,\qquad c=\lfloor(Y_e+25)/0.5\rfloor$"),
 P("R_ec is the rotation from the camera to ego frame and t_ec is the translation, obtained from nuScenes calibration. Points outside the grid are excluded; cells are referenced by their discrete indices."),
 T(["Geometry test","Measured result"],[["Annotation centers checked","1,235"],["Left/right checks","893/893"],["Maximum planar quantization error","0.35084 m"],["Theoretical maximum (half diagonal)","0.35355 m"]],[.58,.42]),
 K("The geometry checks passed. They validate coordinate bookkeeping, not learned depth or obstacle detection accuracy."))
A("The upstream models and datasets","02 / FOUNDATIONS",
 F(15,"Conceptual comparison: BDD100K supplies road/lane semantics; nuScenes supplies calibrated geometry and 3D references.",2.7),
 T(["Component","Role in the Phase 3 pipeline"],[["SegFormer-B2","Predict main road, alternative road, lane and background."],["Depth Anything V2 Small","Predict metric optical-axis depth from front RGB; adapted head frozen."],["YOLOv8m","Provide object detections and boxes for occupied evidence and free-space veto."],["nuScenes","Camera calibration, ego poses and sparse reference for evaluation."]],[.34,.66]),
 P("The original Phase 1 checkpoint was missing. A documented recovery training reproduced comparable development performance: historical best foreground mIoU 59.95%, recovered 60.10%, recovered lane IoU 35.01%. It is not the same original weight file. Historical best-lane IoU was 35.24% from a different checkpoint."),
 F(36,"Lane perception context. Different development subsets; not a matched head-to-head comparison.",2.2))
A("Experiment 1: depth-only free space","03 / BUILDING THE PIPELINE",
 P("Hypothesis: reconstructed points near the ego ground plane may provide free-space evidence. We tested absolute height tolerances of 0.25, 0.50 and 1.00 m. The geometry filter alone does not know whether a point belongs to pavement, a curb, a tire or a pedestrian."),
 D(6,21,"Conceptual height filter: obstacle contact points may satisfy the same height condition.","Measured threshold sweep on the original 81 development frames.",3.05),
 T(["Height band","FREE recall","False-FREE"],[["+/- 0.25 m","85.55%","15.18%"],["+/- 0.50 m","90.48%","23.07%"],["+/- 1.00 m","91.67%","34.18%"]],[.34,.33,.33]),
 K("Decision: use the conservative 0.25 m band and introduce road semantics. High recall is not sufficient if occupied reference cells are incorrectly called free."),
 P("The near-ground reference itself is sparse, and slopes or depth errors can move actual pavement outside the height band. The experiment identifies a trade-off, not a universal ground threshold."))
A("Experiment 2: semantic and geometric fusion","03 / BUILDING THE PIPELINE",
 F(7,"Conceptual intersection of near-ground points and road/lane semantics.",2.55),
 P("Broad semantic gating accepts main road, alternative road and lane. Strict gating accepts main road and lane. The integrated candidate also rejects pixels inside detection boxes and vetoes cells with actor-point evidence."),
 F(22,"Measured frame-macro recall and false-free rate, 81 development frames.",3.05),
 K("Broad gating preserves more coverage than strict gating. The integrated candidate reduces false-free from 15.18% to 4.26% (about 72% relative), while free recall falls from 85.55% to 61.02%."),
 P("This is conservative evidence fusion, not a probability calculation. Agreement between imperfect models does not guarantee safe free space."))
A("Experiment 3: occupied-space evidence","03 / BUILDING THE PIPELINE",
 P("YOLO detections identify regions likely to contain objects. A representative central-depth sample produces one physical point, not an object footprint. A multi-pixel approach samples many interior pixels and retains plausible non-road 3D surface points."),
 D(8,9,"Single point: useful for a measurement, inadequate for physical extent.","Multi-pixel surface: inner 60% in both axes, stride 4.",2.75),
 F(23,"Independent frame-macro occupied recall for the point and surface policies.",2.9),
 K("The one-pixel surface threshold improves occupied recall from 0.53% to 22.35% (about 42.5x), but absolute recall remains low."),
 P("Frozen surface rule: sample the inner bounding-box region, reject road/lane pixels, require depth in [1,80) m and ego height in (0.25,4) m, and mark a cell if at least one eligible pixel projects there. This produces observed-surface evidence, not a filled physical footprint."))
A("Observed surfaces are not full footprints","03 / BUILDING THE PIPELINE",
 P("A front-facing camera may see only the rear of a vehicle. Ground-truth 3D annotations describe the entire physical footprint, including hidden portions. The predicted visible surface and the evaluation target are therefore different physical quantities."),
 F(10,"Conceptual comparison of a point measurement, visible surface and estimated physical extent.",3.1),
 F(11,"Hypothetical example: depth noise spreads points across a footprint, increasing recall despite worse geometry.",3.25),
 K("A higher footprint recall is not necessarily better surface localization. Do not fill an actor footprint without a defensible estimate of shape, center and orientation."),
 P("Phase 5 should estimate persistent physical extent separately from observed surface evidence."))
A("Resolving conflicting observations","03 / BUILDING THE PIPELINE",
 P("The free-space and occupied-surface masks may overlap. Instead of assuming either source is always correct, the primary occupancy grid abstains where they disagree. A separate conflict mask retains the disagreement."),
 F(12,"Conceptual truth table: FREE only, OCCUPIED only, neither, or conflict.",3.0),
 E(r"$C(i)=F(i)\wedge O(i)$"),
 E(r"$S(i)=1\;\mathrm{if}\;F\wedge\neg O;\quad S(i)=2\;\mathrm{if}\;O\wedge\neg F$"),
 P("Otherwise S(i)=0 (UNKNOWN), including a conflict. F and O are Boolean evidence masks, not probabilities. This is a deliberately simple, conservative rule; it does not implement calibrated probabilistic occupancy."),
 T(["Free evidence","Occupied evidence","Output"],[["Yes","No","FREE"],["No","Yes","OCCUPIED"],["No","No","UNKNOWN"],["Yes","Yes","UNKNOWN + conflict"]],[.32,.36,.32]),
 K("Abstention is not a declaration of safety. A planner must not treat UNKNOWN as free."))
A("Temporal evidence and ego-motion","04 / TEMPORAL EXPERIMENTS",
 P("A stationary car 30 m ahead becomes 25 m ahead if our vehicle moves 5 m toward it. Naively copying its previous ego-grid coordinates would be wrong. We transform previous evidence through global coordinates into the current ego frame."),
 F(13,"Conceptual ego-motion compensation: a stationary world point changes ego-relative coordinates.",4.0),
 E(r"$\mathbf{p}_{e,t}=T_{e_t\leftarrow g}T_{g\leftarrow e_{t-1}}\mathbf{p}_{e,t-1}$"),
 P("The rigid transformations use nuScenes-provided ego poses. Prior cells are transformed and requantized. Only adjacent frames from the same scene with positive time separation no greater than 0.75 s are eligible. This is not a camera-only ego-motion estimator."),
 K("Ego alignment compensates for our own motion, not independently moving actors. Tracking, motion estimation and uncertainty are still necessary."))
A("Experiment 4: temporal fusion trade-offs","04 / TEMPORAL EXPERIMENTS",
 D(14,25,"Four conceptual temporal policies.","Independent frame-macro recall versus false-free trade-off.",3.5),
 T(["Policy","FREE recall","False-FREE"],[["Current frame","61.14%","5.66%"],["Unaligned carry","65.39%","7.18%"],["Ego-aligned carry","64.39%","6.90%"],["Two-frame agreement","51.61%","2.82%"]],[.46,.27,.27]),
 P("Carrying historical free evidence increases coverage but also increases false-free errors. Requiring repeated evidence reduces false-free at the expense of coverage. These are test-set comparisons of policies fixed before the benchmark, not a new policy selection."),
 K("Selected policy: use current-frame evidence as primary. Repeated agreement is available as a conservative advisory layer; historical-only free evidence is not promoted, and moving actors are not accumulated as static obstacles."))
A("How the reference labels are constructed","05 / EVALUATION",
 P("nuScenes provides calibrated RGB cameras, LiDAR returns, ego poses and metric 3D annotations. Reference FREE is supported by camera-frustum near-ground LiDAR returns (absolute ego height <= 0.25 m). Reference OCCUPIED is formed from camera-visible annotated 3D footprints, with occupied precedence. Remaining cells are unknown."),
 F(16,"Revised conceptual diagram: dense physical truth versus sparse reference labels. Full annotated footprints and sparse free returns are deliberately different evidence sources.",3.75),
 F(26,"Actual independent reference distribution across 93,712,000 cell observations.",2.55),
 K("96.46% of reference cells are UNKNOWN. They are not negatives. LiDAR and annotation information are used for scoring, not the RGB prediction pipeline. The reference is not dense physical truth."))
A("Metrics: what exactly is being measured?","05 / EVALUATION",
 F(17,"Conceptual cell-level examples of correct free evidence and errors.",2.5),
 P("Let P_F and P_O denote predicted free and occupied cell sets, and R_F and R_O denote disjoint reference free and occupied sets. Vertical bars denote the number of cells in a set."),
 E(r"$\mathrm{FREE\ recall}=|P_F\cap R_F|/|R_F|$"),
 E(r"$\mathrm{False\!\!-\!\!FREE}=|P_F\cap R_O|/|R_O|$"),
 E(r"$\mathrm{OCC\ recall}=|P_O\cap R_O|/|R_O|$"),
 E(r"$\mathrm{Known\ OCC\ precision}=|P_O\cap R_O|/|P_O\cap(R_F\cup R_O)|$"),
 P("Known free precision is defined symmetrically. False occupied uses the fraction of reference-free cells predicted occupied. Predictions in reference-unknown regions do not enter known-space precision."),
 P("Frame-macro averages the individual supported frame rates, omitting undefined denominators. Pooled micro aggregates counts before division. The two are not interchangeable; a congested frame receives more weight in micro averaging."),
 K("Known precision is not overall physical precision. A reference-unknown prediction is unverified, not necessarily right or wrong."))
A("Experimental scale and independent protocol","05 / EVALUATION",
 F(20,"Development, expanded diagnostic and independent evaluation stages.",3.0),
 P("We developed on 81 keyframes from two mini scenes. The expanded 323-frame diagnostic covered eight mini scenes, including six previously used in depth calibration. It is not an independent test."),
 P("The full nuScenes trainval keyframe download was approximately 45.4 GB. The official validation split contains 150 scenes and 6,019 keyframes. Four mini scenes (0103, 0553, 0796, 0916) were excluded, leaving 146 scenes and 5,857 keyframes."),
 T(["Independent benchmark","Value"],[["Grid observations","93,712,000"],["Reference FREE","1,464,864"],["Reference OCCUPIED","1,849,940"],["Reference UNKNOWN","90,397,196"],["Evaluation runtime after initialization","1,254.2 s / 20.9 min"]],[.58,.42]),
 K("Candidate frozen at a8764db with source, model and split hashes. No test-set tuning. Independence is relative to DriveScene development; foundation-model training overlap is not established. Offline benchmark runtime is not a latency benchmark."))
A("Final results and generalization","06 / RESULTS",
 F(27,"Frozen candidate on 5,857 independent keyframes, frame-macro values.",3.2),
 F(35,"Expanded development versus independent results; same metric definitions.",3.05),
 P("The selected policy's pooled micro FREE recall, false-free and known FREE precision are 61.27%, 4.71% and 91.15%. Pooled occupied recall, false-occupied and known occupied precision are 23.10%, 0.68% and 97.73%."),
 K("The broad conclusions generalize across the larger dataset, but absolute occupancy performance is still weak. Known precision cannot be reported as overall accuracy."))
A("Range-dependent performance","06 / RESULTS",
 D(28,29,"Independent FREE recall by forward distance.","Independent false-free rate by forward distance.",2.85),
 D(30,31,"Independent occupied recall by forward distance.","Phase 2 depth MAE divided by 0.5 m, on a separate holdout.",2.85),
 P("At 0-10 m, frame-macro false-free is 19.47% on 2,153 supported frames; pooled false-free is 10,818/74,637 = 14.49%. At 60-80 m, only 29 of 14,224 reference-free cells are recovered. Low far-range false-free is not evidence of safe perception."),
 K("Depth error at long distances can be much larger than grid resolution. The Phase 2 errors are not measured BEV displacement on the Phase 3 benchmark; they provide context for the failure mechanism."))
A("Reference coverage and uncertainty","06 / RESULTS",
 F("03_original_measured_examples/phase3_independent_range.png","Original report figure: independent frame-macro range breakdown.",3.25),
 P("Of 2,027,025 predicted occupied cells, 427,259 overlap reference occupied, 9,936 overlap reference free and 1,589,830 overlap reference unknown (78.43%). Known-space precision therefore ignores most predicted occupied cells."),
 T(["Equal-scene bootstrap metric","Mean","95% interval"],[["FREE recall","61.14%","59.05-63.28%"],["False-FREE","5.56%","4.85-6.26%"],["OCC recall","22.01%","20.34-23.72%"],["False-OCC","0.76%","0.66-0.89%"]],[.46,.22,.32]),
 P("The intervals use 2,000 resamples of the 146 scenes, seed 42. They describe scene-level variation in this dataset, not independent cell trials, safety guarantees or arbitrary driving domains."),
 K("Scene composition matters. Boston Seaport free recall was 65.56% versus 37.00% in Singapore Holland Village. This does not isolate a causal effect of lighting, traffic or geography."))
A("Root-cause diagnostic: what limits occupancy?","07 / FAILURE ANALYSIS",
 F(24,"Original 81 development frames; frame-macro recall against full annotation footprints. Oracle and LiDAR arms are diagnostic, not deployable.",4.0),
 P("All 81 frozen state grids and reference occupied unions were reproduced exactly. Removing semantic filtering recovered only two additional occupied reference cells; removing the height gate recovered 572. Privileged projected annotation boxes increased recall to 26.90%."),
 P("On the same rays intersecting annotated cuboids, learned depth achieved 29.06% recall and idealized cuboid-front intersections achieved 6.36%. Sparse object-associated LiDAR achieved 6.82%. This highlights the representation mismatch, but does not prove that learned depth is geometrically superior."),
 K("The cuboid oracle ignores occlusion and differs in geometry timestamps; LiDAR is sparse. Effects interact. These ablations are not additive causal error shares and did not tune the independent benchmark."))
A("Detection coverage is a bottleneck","07 / FAILURE ANALYSIS",
 F(34,"Class-compatible Hungarian matching at IoU >= 0.5; 81 development frames.",2.3),
 F(32,"Detection match by class; repeated observations and small class counts limit inference.",3.6),
 P("373 of 802 eligible in-grid actor observations were matched (46.51%). Traffic cones lack a compatible COCO class. An object tracker cannot reliably maintain actors it has never detected, although it may bridge intermittent misses once initialized."),
 K("Phase 4 must distinguish detector failures from association and tracking failures. Do not treat the match rate as general detector mAP or independent benchmark recall."))
A("Where do missed occupied cells arise?","07 / FAILURE ANALYSIS",
 F(33,"Audit of every stored independent grid: no surface evidence versus conflict arbitration.",3.45),
 P("Out of 1,422,681 missed reference-occupied cells, 1,405,515 had no occupied-surface evidence and 17,166 were conflict abstentions. The absence of surface evidence accounts for 98.79% of the misses."),
 P("This is an evidence accounting result, not a causal attribution to depth, detector, segmentation or sampling. The supplemental development diagnostic helps narrow some factors but does not fully isolate near-field false-free causes."),
 T(["Weakness","Implication"],[["Detection coverage","Missed objects cannot reliably supply surfaces."],["Depth localization","Projected points can be displaced or spread."],["Reference mismatch","A visible surface is compared with full extent."],["Sparse reference","Unknown predictions cannot be verified."]],[.34,.66]),
 K("Do not solve the metric by filling invented footprints or by changing arbitration alone. Future actor-state estimation and dense simulation evaluation are better avenues."))
A("Real measured example: better-performing scene","08 / VISUAL EVIDENCE",
 F("08_representative_videos/scene-0104_019_better_performing.jpg","Scene 0104, Boston. Actual frozen-model outputs on the independent benchmark; midpoint keyframe.",4.65),
 T(["Scene-pooled metric","Result"],[["FREE recall","63.70%"],["Occupied recall","38.52%"],["Near-field false-free","0.19% (1/524)"],["Clip","39 keyframes / 19.5 s at 2 fps"]],[.52,.48]),
 P("Read the left column as camera and YOLO detections, SegFormer road/lane evidence, and fixed 0-80 m metric depth. The right panels are predicted BEV, sparse reference and disagreement. The error panel uses amber for falsely FREE and green for occupied-reference abstention."),
 K("Selected post hoc for relatively high occupied recall among scenes with >=1,000 occupied cells, >=100 near occupied cells and <=5% near false-free. Better is relative, not safe or dense occupancy accuracy."))
A("Real measured example: typical night scene","08 / VISUAL EVIDENCE",
 F("03_original_measured_examples/scene-1073_020_typical_occupied_recall.jpg","Scene 1073, nighttime dense traffic, Singapore. Original measured closeout still.",4.65),
 T(["Scene-pooled metric","Result"],[["FREE recall","41.93%"],["Occupied recall","23.08%"],["Near-field false-free","11.03%"],["Clip","40 keyframes / 20 s at 2 fps"]],[.52,.48]),
 P("This scene was chosen because its occupied recall is close to the independent pooled aggregate. It demonstrates a realistic middle case rather than a polished success-only demonstration."),
 K("Examine which objects are detected, where the inferred depth places surfaces, and which occupied footprints are missed. A visually convincing camera overlay is not proof of accurate BEV geometry."))
A("Real measured example: poor occupied recall","08 / VISUAL EVIDENCE",
 F("03_original_measured_examples/scene-0927_020_low_occupied_recall.jpg","Scene 0927, parked cars and pedestrians, Singapore. Original measured closeout still.",4.65),
 T(["Scene-pooled metric","Result"],[["FREE recall","50.95%"],["Occupied recall","1.32% (76/5,749)"],["Near-field false-free","Undefined: no near occupied support"],["Clip","40 keyframes / 20 s at 2 fps"]],[.52,.48]),
 P("Poor occupied recall means the candidate evidence overlaps very little of the annotated occupied footprint in this scene. It does not by itself tell us whether an object was undetected, localized incorrectly, only partially visible, or represented by sparse surface evidence."),
 K("Never report an undefined near-field metric as zero. A lack of labeled support is not proof that the near field is safe."))
A("Real measured example: near-field false-free","08 / VISUAL EVIDENCE",
 F("03_original_measured_examples/scene-0274_001_near_false_free.jpg","Scene 0274, construction zone: measured closeout failure still.",3.45),
 F("03_original_measured_examples/scene-0274_020_near_false_free.jpg","A second keyframe from the same scene. Examine candidate, sparse reference and error panels.",3.45),
 P("Scene-pooled near-field false-free is 54.10% (99/183 reference-occupied cells); occupied recall is 27.25%. This is a serious limitation of the research evidence representation, not a verified collision event. The 40-keyframe clip is 20 s at 2 fps."))
A("What happens in the next phases?","09 / HANDOFF",
 F(18,"Conceptual persistent tracking across a temporary detection miss; not a Phase 4 result.",2.7),
 F(19,"Hypothetical actor-state representation, with illustrative values only.",2.65),
 P("Phase 4 introduces state prediction, covariance propagation, data association and track lifecycle. Phase 5 builds persistent physical actor state and extent, rather than equating current-frame surface evidence with a world model. Phase 6 estimates motion with ego compensation."),
 P("Later phases evaluate trajectories, uncertainty, conflicts and dense simulation ground truth, then validate on personal footage and assess failure propagation."),
 K("Phase 3 is frozen. New improvements should be developed on separate development data and evaluated on a new sealed test, not tuned on the 146-scene benchmark."))
A("Engineering conclusion and study checklist","09 / HANDOFF",
 T(["Area","Assessment"],[["Coordinate implementation","Passed geometry and parity tests."],["Experimental methodology","Frozen independent benchmark and controlled ablations."],["Free evidence","Partial success; near-field false-free remains high."],["Occupied evidence","Weak absolute recall; measurement/reference mismatch."],["Temporal fusion","Useful trade-offs; no reliable persistent occupancy."],["Production readiness","Not established; unsuitable for safety-critical decisions."]],[.34,.66]),
 P("Phase 3 is complete as a research milestone, not a solved perception problem. We should retain the frozen evidence interface and build later temporal modules while keeping its limitations explicit. Technical understanding remains a separate, deferred task."),
 P("Study in this order: (1) pixel backprojection and coordinate frames; (2) grid quantization and state semantics; (3) depth-only and semantic fusion; (4) point, surface and footprint representations; (5) reference construction and metric denominators; (6) ego-motion and temporal fusion; (7) independent testing, root causes and limitations."),
 P("Self-test: Why can noisy depth improve footprint recall? Why is UNKNOWN not free? What is the difference between a scene-pooled and frame-macro score? Why is correct calibration insufficient to guarantee accurate depth? Why is ego compensation insufficient for moving actors?"),
 K("Be able to answer these in your own words and defend the trade-offs before presenting this project in an interview. The elevator pitch, 5-minute, 10-minute and full technical explanations remain outstanding."))
A("Evidence archive and reproducibility","09 / HANDOFF",
 P("The visual archive is saved in results/v2/phase3_review_graphics/ and mirrored to Windows Downloads/DriveScene_Phase3_Review_Graphics/. The guide is in subfolder 09_technical_study_guide."),
 T(["Folder / record","Contents"],[["01_conceptual_diagrams","20 diagrams, PNG and SVG"],["02_measured_plots","16 measured plots, PNG and SVG"],["03_original_measured_examples","Original selected measured stills and range plot"],["04_phase3_full_visual_evidence","734 original stills, 4 videos; 438 review stills from 146 scenes"],["05 / 06 / 07","Phase 1/2 recovery and earlier evidence; classical lane exploration"],["08_representative_videos","Four 2-fps clips, selection metadata and stills"],["visual_evidence_inventory.csv","891 original files, source paths, sizes, SHA-256"]],[.47,.53]),
 P("Primary sources in the project: docs/V2/phase3_project_log.md; docs/V2/final_report/phase3.tex; docs/V2/artifacts/phase3/ (split, provenance, metrics, audit, root_cause_dev and representative_visual_selection.json). Raw grid and metric evidence is preserved in results/v2/phase3_closeout/independent_evidence.zip."),
 P("Source scripts: src/v2/export_phase3_review_graphics.py, export_phase3_representative_videos.py, diagnose_phase3_root_cause.py and export_phase3_study_guide.py. Original figures and footage are local; a Git commit is not a backup of models, datasets or generated media."),
 K("Phase 1 and 2 standalone guides are planned, not produced here. They may need additional conceptual figures and recovery of original measured imagery."))
# Page renderer: point-sized body text, controlled image bounds and searchable text.
import math
from matplotlib.backends.backend_agg import FigureCanvasAgg
def render_page(number,title,section,elements,pdf):
 fig=plt.figure(figsize=(W,H),dpi=150)
 ax=fig.add_axes([0,0,1,1]);ax.set_xlim(0,W);ax.set_ylim(0,H);ax.axis("off")
 canvas=FigureCanvasAgg(fig);canvas.draw();ren=canvas.get_renderer()
 def put(x,y,s,size=11,color=INK,bold=False,ha="left",va="top"):
  return ax.text(x,y,s,fontsize=size,color=color,fontweight="bold" if bold else "normal",ha=ha,va=va,clip_on=False)
 def width(s,size,bold=False):
  prop=FontProperties(family="DejaVu Sans",size=size,weight="bold" if bold else "normal")
  return ren.get_text_width_height_descent(s,prop,False)[0]/fig.dpi
 def wrap(s,w,size,bold=False):
  result=[]
  for para in s.splitlines():
   cur=""
   for word in para.split():
    cand=(cur+" "+word).strip()
    if cur and width(cand,size,bold)>w:result.append(cur);cur=word
    else:cur=cand
   result.append(cur)
  return result
 def textblock(x,y,s,w,size=11,color=INK,bold=False,gap=.09,draw=True):
  lines=wrap(s,w,size,bold);leading=size/72*1.37
  if draw:
   for i,l in enumerate(lines):put(x,y-i*leading,l,size,color,bold)
  return y-len(lines)*leading-gap
 def image_size(n,maxw,maxh):
  p=image_path(n)
  with Image.open(p) as im:iw,ih=im.size
  w=min(maxw,maxh*iw/ih);return p,w,w*ih/iw
 def caption(x,y,s,w,draw=True):return textblock(x,y,s,w,9,MUT,gap=.10,draw=draw)
 x=.62; cw=W-2*x
 def image(x,y,n,w,h,cap,draw):
  p,iw,ih=image_size(n,w,h)
  if draw:
   used.append(str(p.relative_to(ASSET)))
   ia=fig.add_axes([(x+(w-iw)/2)/W,(y-ih)/H,iw/W,ih/H])
   with Image.open(p) as im:ia.imshow(im.convert("RGB"))
   ia.axis("off")
  return caption(x,y-ih-.05,cap,w,draw)
 def elements_y(scale,draw=False):
  y=9.62
  for el in elements:
   typ=el[0]
   if typ=="p":y=textblock(x,y,el[1],cw,10.8,gap=.13,draw=draw)
   elif typ=="key":
    ls=wrap(el[1],cw-.32,10.4,True);h=len(ls)*10.4/72*1.37+.24
    if draw:
     ax.add_patch(Rectangle((x,y-h),cw,h,facecolor=LIGHT,edgecolor="none"))
     ax.add_patch(Rectangle((x,y-h),.055,h,facecolor=TEAL,edgecolor="none"))
     textblock(x+.16,y-.11,el[1],cw-.32,10.4,TEAL,True,0)
    y-=h+.13
   elif typ=="eq":
    if draw:put(W/2,y-.03,el[1],13,INK,ha="center")
    y-=.39
   elif typ=="fig":y=image(x,y,el[1],cw,el[3]*scale,el[2],draw)
   elif typ=="pair":
    gap=.19; pw=(cw-gap)/2
    y=min(image(x,y,el[1],pw,el[5]*scale,el[3],draw),image(x+pw+gap,y,el[2],pw,el[5]*scale,el[4],draw))
   elif typ=="table":
    heads,rows,ws=el[1:];ws=ws or [1/len(heads)]*len(heads);ww=[cw*v for v in ws]
    for rid,row in enumerate([heads]+rows):
     size=9.5 if len(heads)>2 else 10
     bold=rid==0
     lns=[wrap(str(t),w-.18,size,bold) for t,w in zip(row,ww)]
     leading=size/72*1.29; rh=max(len(l) for l in lns)*leading+.13
     if draw:
      ax.add_patch(Rectangle((x,y-rh),cw,rh,facecolor=TEAL if rid==0 else "#f1f6f8" if rid%2 else "#ffffff",edgecolor=LINE,linewidth=.4))
      xx=x
      for l,w in zip(lns,ww):
       for i,t in enumerate(l):put(xx+.09,y-.065-i*leading,t,size,"white" if rid==0 else INK,bold)
       xx+=w
     y-=rh
    y-=.14
  return y
 # Reduce only figure heights if a page would otherwise overflow. Body stays fixed.
 scale=1.0
 while elements_y(scale)<.83 and scale>.35:scale-=.035
 bottom=elements_y(scale)
 assert bottom>=.78,(number,title,bottom,scale)
 ax.add_patch(Rectangle((0,10.75),W,.25,facecolor=TEAL,edgecolor="none"))
 put(x,10.56,"DRIVESCENE V2     /     TECHNICAL STUDY GUIDE",9,TEAL,True)
 put(W-x,10.56,section,9,MUT,True,ha="right")
 title_size=21
 while width(title,title_size,True)>cw and title_size>14:title_size-=.5
 assert width(title,title_size,True)<=cw,(title,title_size)
 put(x,10.21,title,title_size,INK,True)
 ax.plot([x,W-x],[9.83,9.83],color=LINE,lw=1)
 elements_y(scale,True)
 ax.plot([x,W-x],[.57,.57],color=LINE,lw=.8)
 put(x,.43,"Phase 3 of 12  |  Research milestone  |  December 2026",8.6,MUT)
 # Author attribution and repository link, in existing footer whitespace.
 assert width("Michael Arrant  |",8.0)<=5.15-4.15
 assert 5.15+width("github.com/MichaelArrant/DriveScene_V2",8.0)<7.35
 put(4.15,.43,"Michael Arrant  |",8.0,MUT)
 put(5.15,.43,"github.com/MichaelArrant/DriveScene_V2",8.0,TEAL).set_url("https://github.com/MichaelArrant/DriveScene_V2")
 put(W-x,.43,f"{number:02d} / {len(pages):02d}",8.6,MUT,True,ha="right")
 pdf.savefig(fig,dpi=200)
 fig.savefig(QA/f"page_{number:02d}.png",dpi=100)
 plt.close(fig)
 print(f"Page {number:02d}: {title} | layout bottom={bottom:.2f} in | figure scale={scale:.2f}",flush=True)
def main():
 with PdfPages(PDF,metadata={"Author":"Michael Arrant","Title":"DriveScene V2 - Phase 3 Technical Study Guide","Subject":"Occupancy and free-space reasoning","Keywords":"BEV, metric depth, segmentation, nuScenes, perception","Creator":"DriveScene study guide exporter"}) as pdf:
  for i,(title,section,els) in enumerate(pages,1):render_page(i,title,section,els,pdf)
  assert pdf.get_pagecount()==len(pages)
 assert len(set(used))==42,(len(set(used)),sorted(set(used)))
 # All pages were rasterized from the same source figures used for PDF export.
 # Generate a contact sheet for visual QA.
 ps=sorted(QA.glob("page_*.png"));assert len(ps)==len(pages)
 for p in ps:
  with Image.open(p) as im:im.verify()
 cols=4;tilew=224;tileh=303
 sheet=Image.new("RGB",(cols*tilew,math.ceil(len(ps)/cols)*tileh),"#dbe4ed")
 draw=ImageDraw.Draw(sheet)
 for i,p in enumerate(ps):
  im=Image.open(p).convert("RGB");im.thumbnail((tilew-10,tileh-22))
  x=i%cols*tilew;y=i//cols*tileh
  sheet.paste(im,(x+(tilew-im.width)//2,y+2));draw.text((x+8,y+tileh-17),p.stem,fill="#17273a")
 sheet.save(QA/"contact_sheet.jpg",quality=90)
 WIN.mkdir(exist_ok=True)
 shutil.copy2(PDF,WIN/PDF.name)
 assert hashlib.sha256(PDF.read_bytes()).digest()==hashlib.sha256((WIN/PDF.name).read_bytes()).digest()
 print(f"PDF verified: {len(pages)} pages; {len(set(used))} distinct archived figures; {PDF.stat().st_size:,} bytes; mirrored to Windows",flush=True)
if __name__=="__main__":main()
