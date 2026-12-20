"""Standalone Phase 2 technical study guide. Uses saved measured outputs, no new inference."""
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
ASSET=ROOT/"results/v2/phase2_review_graphics"
DEST=ASSET/"06_technical_study_guide"
DEST.mkdir(exist_ok=True)
PDF=DEST/"DriveScene_V2_Phase2_Technical_Study_Guide.pdf"
QA=ROOT/"results/v2/phase2_study_guide_qa"
QA.mkdir(exist_ok=True)
WIN=Path("/mnt/c/Users/Michael/Downloads/DriveScene_Phase2_Review_Graphics/06_technical_study_guide")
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
 if isinstance(n,int) or n=="10b":
  stem=f"{n:02d}_" if isinstance(n,int) else "10b_"
  files=[p for folder in ("01_conceptual_diagrams","02_measured_plots") for p in (ASSET/folder).glob(stem+"*.png")]
  assert len(files)==1,(n,files)
  return files[0]
 p=ASSET/n;assert p.is_file(),p;return p
def Q(n,cap="",h=.95):
 p=next((ASSET/'05_equations').glob(f'{n:02d}_*.png'))
 return F(str(p.relative_to(ASSET)),cap or "Mathematical expression used in the review.",h)
def O(folder,pattern,cap,h=2.8):
 p=next((ASSET/'03_original_measured_examples'/folder).glob(pattern))
 return F(str(p.relative_to(ASSET)),cap,h)
src=ASSET/'04_plot_source_data'/'original_results'
hold=json.loads((src/'phase2_metric_depth_final_holdout/final_holdout_results.json').read_text())
A("Calibration and metric geometry","01 / OVERVIEW",
 P("DriveScene V2 is a staged autonomous-driving perception research project. Phase 1 classified road and lane pixels. Phase 2 asks where observations lie in physical space: how can a calibrated monocular camera estimate distances and recover metric 3D coordinates? Phase 3 uses these measurements to construct spatial evidence."),
 F(1,"Illustration: ordinary RGB imagery versus metric depth. Not a measured prediction.",3.0),
 T(["Final holdout metric","Raw VKITTI","DriveScene"],[["Mean absolute error (m)","4.714","2.856"],["Mean relative error","37.57%","15.34%"],["Delta-1 accuracy","23.41%","83.82%"]],[.48,.26,.26]),
 K("Phase 2 of 12: camera geometry validated; metric adaptation improved independent scene-holdout performance. Long-range depth and actor-centroid estimation remain unresolved."),
 P("Reading map: foundations and calibration pp. 2-8; relative depth and LiDAR pp. 9-13; calibration experiments pp. 14-18; training pp. 19-24; final holdout pp. 25-26; object geometry pp. 27-31; visual validation pp. 32-38; integration and evidence pp. 39-41."))
A("The complete V2 roadmap","01 / OVERVIEW",
 P("Phase 0 froze the V1 baseline and is preparatory, outside the twelve numbered phases. Phases 1-3 have reached experimental closeout; phases 4-12 are planned capabilities. This guide focuses on Phase 2 and explains the engineering decisions behind its frozen depth model."),
 F(2,"Complete project roadmap, with Phase 2 highlighted.",5.3),
 K("No meter-level claim is valid without calibrated coordinates and a defensible physical reference. A working model is not necessarily a reliable measuring instrument."))
A("Monocular geometry is ambiguous","02 / FOUNDATIONS",
 P("A single camera projects a three-dimensional scene onto a two-dimensional image. Apparent object size depends on both physical size and distance. A learned model may infer likely geometry from appearance, but plausible visual output does not establish absolute scale."),
 F(3,"Illustrative scene: image appearance does not uniquely determine meters.",3.3),
 T(["Phase 2 problem","What is needed"],[["Camera geometry","Intrinsics, extrinsics and coordinate transforms"],["Metric depth","Physical distance estimates validated against LiDAR"],["Object-level XYZ","A well-defined image anchor and depth measurement"]],[.39,.61]),
 K("The phase separates mathematical geometry from model estimation. Correct projection cannot rescue incorrect depth."))
A("Coordinate frames and optical depth","02 / FOUNDATIONS",
 F(4,"Camera: X right, Y down, Z forward. Ego vehicle: X forward, Y left, Z up.",3.6),
 P("The camera coordinate system is not the same as the ego vehicle or global coordinate system. Optical-axis depth Z is the forward component in the camera frame, not Euclidean ray length. Mixing conventions can introduce large apparent errors even when model predictions are correct."),
 K("Every measurement must state its coordinate frame and depth convention. Phase 3 uses ego-frame geometry; Phase 2's object measurement diagnostics use camera-frame XYZ."))
A("Camera intrinsics and pinhole projection","02 / FOUNDATIONS",
 F(5,"A physical point maps to a pixel through a virtual image plane.",3.05),
 Q(1,"Symbolic intrinsic matrix and actual first CAM_FRONT calibration.",1.65),
 Q(2,"Pinhole projection equations.",.95),
 P("The focal lengths and principal point are measured in pixels. The intrinsic matrix converts camera coordinates to homogeneous image coordinates. A valid point must have positive camera-frame Z before projection."))
A("The calibrated principal point","02 / FOUNDATIONS",
 F(6,"Actual first camera calibration drawn over an illustrative image.",2.7),
 O("phase2_camera_calibration","cam_front_principal_point.jpg","Original measured camera image with calibration markers.",2.7),
 P("The 1600 x 900 image center is (800,450), whereas the calibrated principal point is approximately (816.27,491.51). The offsets are +16.27 and +41.51 pixels. The optical axis need not intersect the geometric image center."),
 K("Use actual metadata rather than assuming the principal point is the center of the image."))
A("Backprojection: from pixels to meters","02 / FOUNDATIONS",
 F(7,"One pixel defines a ray; a depth estimate selects a point.",2.6),
 Q(3,"Backprojection using the inverse intrinsic matrix.",1.25),
 F(8,"Static default of the interactive chat example using u=1200 pixels and Z=20 m.",2.55),
 Q(4,"Computed camera X of approximately 6.06 m.",.9),
 P("Depth error scales the backprojected coordinates. The interactive example was archived as a static PNG/SVG; it is explanatory rather than a measured object."))
A("Rigid transformations and validation","02 / FOUNDATIONS",
 D(9,10,"Global -> ego -> camera -> pixel.","Actual devkit agreement; log scale.",2.9),
 Q(5,"Forward and inverse rigid transforms; rotations from calibration/pose quaternions.",1.15),
 Q(6,"Recorded floating-point disagreement.",.85),
 P("We independently transformed 5,364 annotated box centers across 404 camera keyframes and compared with the official nuScenes devkit. Mean disagreement was 2.7e-14 m and maximum 2.85e-13 m, consistent with floating-point numerical noise."),
 K("The transformation infrastructure passes the numerical consistency test. This is not a claim of physical sensor accuracy."))
A("Measured camera geometry overlays","02 / FOUNDATIONS",
 O("phase2_camera_calibration","cam_front_manual_3d_box.jpg","Original manually projected annotated 3D cuboid.",2.6),
 O("phase2_camera_calibration","cam_front_official_3d_boxes.png","Original official devkit projection for comparison.",2.6),
 O("phase2_camera_calibration","cam_front_manual_projection.jpg","Original manual projected center overlay.",1.7),
 P("These saved images provide a qualitative check on the independently validated transformations. The numerical comparison, not the overlay alone, establishes equivalence to the devkit."))
A("Experiment 2: relative depth","03 / DEPTH BASELINE",
 F(11,"Illustrative relative scores versus physical distances.",2.75),
 F(12,"Actual within-frame ordering accuracy, reconstructed from 1,303 original vehicle observations.",2.8),
 T(["True forward-depth separation","Correct pairs / eligible","Accuracy"],[["At least 2 m","2,312 / 2,502","92.41%"],["At least 5 m","2,105 / 2,242","93.89%"],["At least 10 m","1,738 / 1,817","95.65%"]],[.46,.31,.23]),
 P("Depth Anything V2 Small ranked nearer versus farther annotated vehicles well within a frame. Higher relative scores generally indicate nearer surfaces in this implementation. Ordering does not establish metric scale."))
A("Experiment 3: outdoor metric depth","03 / DEPTH BASELINE",
 F(13,"Simplified Depth Anything V2: DINOv2 ViT-S encoder, DPT depth head, dense output.",3.5),
 O("phase2_relative_depth","*.png","Original relative-depth output; colors indicate relative score rather than physical distance.",1.8),
 O("phase2_metric_depth_single","*.png","Original zero-shot outdoor metric-depth output from the same initial image.",1.8),
 P("We tested the Virtual KITTI outdoor metric checkpoint, configured for 80 m. RGB is the model input. A metric checkpoint can still have substantial camera/domain-specific error."))
A("Early metric-depth hypotheses","03 / DEPTH BASELINE",
 F(14,"Recorded initial single-frame diagnostics; seven vehicles in the original baseline.",3.1),
 O("phase2_relative_depth_eval","single_frame_vehicle_relative_depth.jpg","Original annotated-vehicle relative-depth evaluation overlay.",2.6),
 P("The initial box-center MAE was 13.164 m. Naive focal-length scaling increased MAE to 32.510 m. Comparing predicted depth to an idealized cuboid surface gave 14.849 m, changing the target rather than correcting the model. These small diagnostics did not establish a robust correction."),
 K("Move to a physical sensor reference rather than interpreting a heatmap or a small object-center sample as sufficient evidence."))
A("LiDAR provides sparse physical reference","03 / DEPTH BASELINE",
 F(15,"Conceptual camera image and LiDAR point cloud.",2.6),
 F(16,"Time-aware LiDAR-to-camera transformation chain.",4.4),
 P("LiDAR and camera are spatially separated and captured at potentially different timestamps. The pipeline uses LiDAR extrinsics, LiDAR-time ego pose, inverse camera-time ego pose, inverse camera extrinsics and camera intrinsics. The nearest valid return at a duplicated pixel is retained."),
 K("Vehicle-motion compensation does not eliminate moving-object timing, occlusion or sensor correspondence errors."))
A("Inspecting original depth measurements","03 / DEPTH BASELINE",
 O("phase2_metric_depth_lidar","single_frame_lidar_projected_overlay.jpg","Original measured projection of LiDAR returns onto the first camera image.",2.8),
 T(["First original CSV row","Recorded value"],[["Image u, v","0, 309 pixels"],["Physical LiDAR Z","20.2214588501 m"],["Predicted Z","20.6322650909 m"],["Absolute error","0.4108062409 m"]],[.5,.5]),
 Q(7,"Absolute residual from the original row, shortened for display.",.9),
 P("The original single_frame_lidar_metric_depth.csv contains 3,051 comparisons. Recomputing mean absolute error from all rows yields 5.813994 m. The full-precision CSV and original dense NPY depth array are archived."),
 K("Raw measurements are the evidence; the chart is a derived representation."))
A("Raw data visualized directly","03 / DEPTH BASELINE",
 F(17,"Twenty-one actual records sampled every 150 rows from the first-frame CSV. All three interactive states preserved.",3.05),
 F(18,"The same sampled records against the perfect-agreement diagonal.",3.6),
 P("The plots show measured pixel positions and predicted versus physical depth. Points above the diagonal overestimate depth; points below underestimate. The sample is for illustration, not the full statistic. The entire CSV is preserved."))
A("Evaluating metric depth","03 / DEPTH BASELINE",
 F(19,"Hypothetical absolute errors: 3, 2 and 7 m.",2.25),
 D("05_equations/08_mae.png","05_equations/09_rmse.png","Mean absolute error.","Root mean squared error.",1.35),
 D("05_equations/10_absrel.png","05_equations/11_delta1.png","Mean absolute relative error.","Fraction within a 1.25 ratio.",1.35),
 P("MAE measures error magnitude; RMSE is more sensitive to large residuals; AbsRel measures proportional error; delta-1 measures the fraction of predictions within the stated ratio threshold. The metric denominators must be defined over valid projected LiDAR comparisons."),
 K("No single metric adequately captures errors across all ranges."))
A("Zero-shot development benchmark","04 / CALIBRATION",
 F(20,"Measured zero-shot range-dependent MAE across eight development scenes.",3.55),
 T(["323 frames / 1,005,804 comparisons","Value"],[["MAE","6.526 m"],["Median absolute error","3.300 m"],["RMSE","10.394 m"],["Mean relative error","36.45%"],["Delta-1","29.61%"]],[.61,.39]),
 P("The overall MAE was independently recalculated by weighting each of 323 frame MAEs by its comparison count. The model transfer error is large and especially severe at long range."),
 K("Before retraining, test whether a simple global numerical correction is enough."))
A("Scene-level split and linear calibration","04 / CALIBRATION",
 F(21,"Actual six calibration/training, two internal-validation and two reserved holdout scenes.",2.2),
 F(22,"Original fitted scale and affine functions; lines are corrections, not measurement scatter.",2.95),
 D("05_equations/12_scale_calibration.png","05_equations/13_affine_calibration.png","Scale only.","Scale plus offset.",1.35),
 P("Adjacent keyframes were kept together by splitting at scene level. Calibration/training: 242 frames. Internal validation: 81 frames. Final holdout: 81 frames, kept untouched during selection."))
A("Global calibration failed to generalize","04 / CALIBRATION",
 F(23,"Actual internal-validation MAE across 244,639 comparisons.",2.65),
 F(24,"Actual signed bias across calibration and validation scenes.",3.0),
 Q(14,"Signed error: prediction minus truth.",.7),
 P("Scale-only and affine corrections worsened raw validation MAE of 6.015 m to 6.518 and 7.287 m. In the 20-40 m interval, calibration scenes underestimate by about 4.28 m while validation scenes overestimate by 7.40 m."),
 K("A single global correction cannot reliably accommodate the observed scene-dependent error."))
A("Monotonic calibration and extrapolation","04 / CALIBRATION",
 F(25,"Actual saved calibration knots with original clamped and corrected slope-one tails.",3.45),
 F(26,"Actual overall and 60-80 m error trade-off on internal validation.",3.0),
 P("The original monotonic quantile-median mapping clamped predictions beyond its last knot (~49.44 m) to ~45.61 m. Correcting the tail reduced far-range error from 25.655 to 17.858 m, but it remained worse than raw 14.710 m. Overall MAE improved to 4.614 m."),
 K("Stop optimizing post-processing. Aggregate improvement can conceal a physically important failure."))
A("Sparse LiDAR supervision","05 / MODEL ADAPTATION",
 F(27,"Dense prediction and sparse physical labels; illustrative density.",2.5),
 F(28,"Actual training label distribution from 242 original frame records.",3.0),
 T(["Training support","Value"],[["Projected labels","761,165"],["Average per frame","3,145"],["Directly supervised image pixels","0.2184%"],["Labels at 60-80 m","14,571 (1.91%)"]],[.64,.36]),
 P("Loss is evaluated only where projected LiDAR supplies valid reference depth. The small supervised fraction is not dense physical truth. Most labels represent near and intermediate surfaces."))
A("Head-only depth adaptation","05 / MODEL ADAPTATION",
 F(29,"Frozen DINOv2 encoder; trainable DPT depth head.",3.75),
 T(["Training parameter","Configuration"],[["Initialization","VKITTI Metric ViT-S"],["Optimizer","AdamW"],["Learning rate / weight decay","0.00005 / 0.01"],["Training / validation frames","242 / 81"],["Frozen / trainable parameters","22,056,576 / 2,728,513"]],[.52,.48]),
 P("The encoder retains pretrained visual features; the head adapts their mapping to physical depth. LiDAR provides sparse supervision only. Inference is RGB-only."))
A("Why logarithmic depth errors matter","05 / MODEL ADAPTATION",
 F(30,"Illustrative equal absolute errors at different true distances.",3.2),
 Q(15,"SiLog objective, with lambda = 0.5.",1.55),
 P("Logarithmic residuals represent multiplicative depth relationships. A 5 m error on an object 5 m away is proportionally much larger than 5 m on an object 50 m away. SiLog combines squared log residuals and a mean-residual term."),
 K("A log loss alone does not resolve the imbalance in available physical labels across ranges."))
A("Point weighting versus equal-bin weighting","05 / MODEL ADAPTATION",
 F(31,"Actual global label proportions versus equal weighting when all five bins participate.",3.5),
 T(["True range","Training label count"],[["1-10 m","312,939"],["10-20 m","187,913"],["20-40 m","194,153"],["40-60 m","51,589"],["60-80 m","14,571"]],[.5,.5]),
 P("Range-balanced loss averages eligible bins within a frame; a bin must contain at least ten reference labels. The lower bar is explanatory, not a redistribution of samples or a claim of equal dataset-level gradients."))
A("Training Run 1: mixed objective","05 / MODEL ADAPTATION",
 Q(16,"Equal combination of global and range-balanced SiLog.",.95),
 F(32,"Original three-epoch validation history.",3.55),
 P("Overall MAE decreased from 6.015 m to 3.312 m at epoch two. Far-range MAE rose from 14.710 m to 19.192 m and reached 21.609 m at epoch three. The far bin contained at least ten labels in 217 of 242 training frames, so its degradation cannot simply be attributed to absence of supervision."),
 K("Do not select a checkpoint solely on its aggregate MAE."))
A("Training Run 2: balanced objective","05 / MODEL ADAPTATION",
 Q(17,"Remove the global point-weighted loss.",.9),
 F(33,"Original Run 2 validation history.",3.5),
 P("Epoch one improved every internal-validation range bin compared with raw VKITTI. Further training improved overall MAE slightly while sacrificing far-range performance again. The one-epoch configuration was independently reproduced before freezing."),
 K("A shorter adaptation with the right objective can be preferable to additional training."))
A("Reproduction and model selection","05 / MODEL ADAPTATION",
 F(34,"Actual reproduced one-epoch candidate versus raw VKITTI on internal validation.",2.75),
 F(35,"Actual model-selection trade-off. Lower-left is preferable.",2.75),
 T(["Candidate","Overall MAE","Macro-bin MAE","Far MAE"],[["Raw","6.015","8.717","14.710"],["Tail-safe calibration","4.614","8.488","17.858"],["Run 1 E2","3.312","7.771","19.192"],["Run 2 E1 reproduced","3.702","6.953","14.004"]],[.38,.2,.22,.2]),
 P("Errors are in meters. The reproduced Run 2 epoch-one checkpoint was frozen because it improved every validation bin and had the best macro-bin MAE, despite not minimizing pooled MAE."))
A("Final independent scene holdout","06 / RESULTS",
 F(36,"Measured MAE reduction, derived from the original full-precision JSON.",2.6),
 Q(18,"Relative reduction calculation.",1.0),
 F(37,"Actual proportional error and delta-1 accuracy.",2.65),
 P("Scenes 0103 and 0553: 81 keyframes and 212,778 valid comparisons. No checkpoint selection was performed using these scenes. The holdout was consumed after this evaluation."),
 K("The adapted model improved aggregate MAE by 39.41%; this is not a claim of safety or universal generalization."))
A("Range-specific holdout limitations","06 / RESULTS",
 F(38,"Four of five true-depth bins improved; 40-60 m regressed.",3.05),
 F(39,"Relative MAE change computed from the original bin results.",2.8),
 T(["Metric","Raw","Adapted"],[["Median absolute error (m)","3.261","0.674"],["RMSE (m)","6.359","5.746"],["Macro-bin MAE (m)","8.121","6.940"]],[.52,.24,.24]),
 P("Long-range MAE remains about 15.55 m at 60-80 m. Do not tune against the consumed holdout. A new independent test would be needed for any later model-selection exercise."))
A("Object-associated metric XYZ","07 / OBJECT GEOMETRY",
 F(40,"Central median depth and image anchor from a supplied bounding rectangle.",2.8),
 Q(19,"Center of the clipped projected bounding rectangle.",.85),
 F(41,"Actual first object measurement in camera X/Z coordinates.",2.85),
 P("Projected ground-truth 3D annotations provided regions for these diagnostics. This isolates depth and geometry from detection errors; it is not an autonomous detection pipeline. The 336-row object CSV preserves original coordinates and errors."))
A("Object-position error decomposition","07 / OBJECT GEOMETRY",
 F(42,"Coordinate MAEs recomputed from all 336 original observations.",2.5),
 F(43,"Two privileged oracle substitutions: true depth or true center ray.",2.5),
 F(44,"Measured oracle XYZ error versus original method.",2.5),
 P("Mean XYZ error was 5.326 m. Supplying true depth reduced it to 0.371 m, whereas supplying the true center ray gave 5.361 m. These interventions are not additive causal error components; they support depth as the dominant issue in the tested formulation."))
A("Depth sampling ablation","07 / OBJECT GEOMETRY",
 F(45,"Conceptual sampling regions; central percentiles also tested.",2.55),
 F(46,"Measured forward-depth MAE on the same 336 observations.",3.3),
 P("Lower-center median reduced MAE from 5.083 m to 4.860 m, only about 4.4%, while median absolute error worsened. The predeclared central-median baseline was retained."),
 K("Sampling heuristics do not solve the underlying depth error."))
A("Visible surface versus physical center","07 / OBJECT GEOMETRY",
 F(47,"The visible surface is not the latent physical actor center.",2.8),
 F(48,"Same 275 observations with usable object-associated LiDAR.",3.0),
 P("Center-reference MAE was 4.958 m, median-surface MAE 5.047 m, and nearest projected surface MAE 4.740 m. The nearest surface and center differed by 1.780 m on average; the nearest LiDAR point was 17.55 pixels from the anchor on average. Target mismatch explains only part of the remaining error."),
 K("Frozen measurement definition: object-associated visible-surface XYZ, not a directly observed physical centroid."))
A("Measured visual-validation selection","08 / VISUAL EVIDENCE",
 F(49,"Measured frame-mean object Z errors for six selected internal-validation examples.",3.35),
 O("phase2_visual_validation","*contact_sheet.jpg","Original contact sheet of six selected visual-validation composites.",3.0),
 P("Five deterministic median-distance targets and one highest-error frame were selected from internal validation, not the final holdout. The selection manifest retains scene/sample identifiers, exact errors and reasons. Individual original composites follow."))
vs=json.loads((src/'phase2_visual_validation/visual_validation_selection.json').read_text())['examples']
for v in vs:
 n=v['example']
 A(f"Measured example {n:02d}: "+["near range","near-mid range","mid range","mid-far range","far range","highest error"][n-1],"08 / VISUAL EVIDENCE",
 P(f"{v['scene']} | {v['object_count']} annotated objects | median true Z {v['median_true_z_m']:.2f} m | mean absolute object Z error {v['mean_abs_z_error_m']:.2f} m."),
 O("phase2_visual_validation",f"example_{n:02d}.jpg","Original measured composite: RGB, raw and adapted depth, projected LiDAR, object overlays and top-down X/Z. Fixed depth color scale 0-80 m.",5.75),
 P("Selection: "+v['selection_reason']+". These are post-hoc internal-validation examples, not independent test cases. The original image is preserved unchanged."),
 K("Inspect metric displacement and reference support, not only the visual appeal of the depth colors or camera overlay."))
A("Why image alignment is not enough","08 / VISUAL EVIDENCE",
 F(50,"Conceptual illustration of near-aligned image projections with large metric displacement.",3.5),
 P("A point displaced along its viewing ray can project to the same image pixel. The original X/Z views expose errors that camera overlays can hide. This is why Phase 2 validates physical distances before passing measurements downstream."),
 K("Accurate appearance is not accurate geometry."))
A("Handoff into spatial evidence","09 / HANDOFF",
 F(51,"Semantic evidence, metric geometry and spatial evidence are complementary.",2.85),
 F(52,"Actual Phase 2 holdout MAE divided by Phase 3's 0.5 m grid resolution.",3.0),
 P("The cell-width comparison shows the scale of depth uncertainty; it is not a measured BEV displacement error. The frozen adapted model feeds Phase 3. Later tracking and persistent actor-state estimation must account for upstream uncertainty."),
 K("The grid resolution does not establish physical measurement accuracy."))
A("Engineering conclusion and study checklist","09 / HANDOFF",
 T(["Research objective","Disposition"],[["Camera geometry","Validated against official devkit"],["Relative ordering","Strong within-frame development results"],["Global calibration","Rejected as unreliable"],["Head-only adaptation","Selected and tested on held-out scenes"],["Long-range depth","Substantial residual error; one bin regressed"],["Physical actor center","Not demonstrated"]],[.47,.53]),
 P("Study: camera intrinsics/extrinsics, optical depth vs ray length, rotation and quaternion transforms, time-aware LiDAR projection, MAE/RMSE/AbsRel/delta-1, signed residuals, monotonic calibration, DINOv2/DPT, SiLog, sparse supervision, equal-bin weighting, model selection, oracle interventions and surface-versus-centroid semantics."),
 P("Self-test: Why can a projected point have an accurate image location and an inaccurate metric position? Why did the global calibration fail? Why was the lowest-MAE checkpoint rejected? What does the holdout establish, and what does it not establish?"),
 K("Phase 2 is a completed research milestone, not uniformly accurate physical localization or a safety-qualified system."))
A("Raw measurements and reproducibility","09 / HANDOFF",
 T(["Original evidence file","Records / content"],[["single_frame_lidar_metric_depth.csv","3,051 pixel-depth comparisons"],["development_vehicle_depth_samples.csv","1,303 vehicle observations"],["development_frame_summary.csv","323 dense-depth development frames"],["training_frame_supervision.csv","242 training frames"],["object_metric_xyz_samples.csv","336 object observations"],["object_surface_anchor_samples.csv","275 matched surface observations"],["final_holdout_results.json","212,778 comparisons summarized"],["*_raw_depth_meter.npy","Original dense 1600 x 900 depth array"]],[.65,.35]),
 P("The 376-entry review_plot_data.csv records figure inputs; derived_calculations.csv retains arithmetic; verification.json records independent calculations from original CSVs. The graph exporter reads machine-readable sources where available, with log-only figures identified. Original surviving CSV/JSON/NPY/log files are copied into 04_plot_source_data/original_results."),
 K("Historical holdout per-pixel residuals are not established as preserved. A separately labeled frozen replay can recover comparable intermediate evidence later, but is not performed here."))
A("Archive and closeout boundary","09 / HANDOFF",
 T(["Folder","Contents"],[["01_conceptual_diagrams","23 PNG/SVG pairs"],["02_measured_plots","29 PNG/SVG pairs"],["03_original_measured_examples","15 unchanged original media"],["04_plot_source_data","Original results, source inputs, calculations and verification"],["05_equations","19 PNG/SVG pairs"],["06_technical_study_guide","This PDF"]],[.49,.51]),
 P("The complete 86 visual assets are incorporated. The source scripts, project logs, split manifests and frozen model are retained separately. The main archive is Windows Downloads/DriveScene_V2_Raw_Evidence; the original full sensor datasets remain in their existing roots."),
 P("No new inference, training, tuning or changes to the consumed holdout were performed for this guide. Missing historical records are not fabricated or silently reconstructed. Local archive copies are not an independent off-device backup."),
 K("Phases 1-3 may remain closed for research development unless explicitly reopened. Long-term backup, technical study and targeted reproducibility checks remain distinct from model-development closeout."))
# Derive the reading map from the actual ordered section boundaries.
from collections import defaultdict
sections=defaultdict(list)
for idx,(_,section,_) in enumerate(pages,1):sections[section].append(idx)
reading="Reading map: "+"; ".join(f"{section.split(' / ')[1].title()} pp. {nums[0]}-{nums[-1]}" for section,nums in sections.items())+"."
t,s,els=pages[0];pages[0]=(t,s,els[:-1]+(P(reading),))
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
 def display_image(p):
  return Image.open(p).convert("RGB")
 def image_size(n,maxw,maxh):
  p=image_path(n)
  with display_image(p) as im:iw,ih=im.size
  w=min(maxw,maxh*iw/ih);return p,w,w*ih/iw
 def caption(x,y,s,w,draw=True):return textblock(x,y,s,w,9,MUT,gap=.10,draw=draw)
 x=.62; cw=W-2*x
 def image(x,y,n,w,h,cap,draw):
  p,iw,ih=image_size(n,w,h)
  if draw:
   used.append(str(p.relative_to(ASSET)))
   ia=fig.add_axes([(x+(w-iw)/2)/W,(y-ih)/H,iw/W,ih/H])
   with display_image(p) as im:ia.imshow(im)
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
    prop=FontProperties(family="DejaVu Sans",size=13)
    ew,eh,ed=ren.get_text_width_height_descent(el[1],prop,True)
    assert ew/fig.dpi<=cw,(number,el[1],ew/fig.dpi)
    if draw:put(W/2,y-.03,el[1],13,INK,ha="center")
    y-=max(.48,(eh+ed)/fig.dpi+.22)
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
 put(x,.43,"Phase 2 of 12  |  Research milestone  |  December 2026",8.6,MUT)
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
 with PdfPages(PDF,metadata={"Author":"Michael Arrant","Title":"DriveScene V2 - Phase 2 Technical Study Guide","Subject":"Calibration and metric geometry","Keywords":"nuScenes, camera calibration, metric depth, LiDAR, geometry","Creator":"DriveScene study guide exporter"}) as pdf:
  for i,(title,section,els) in enumerate(pages,1):render_page(i,title,section,els,pdf)
  assert pdf.get_pagecount()==len(pages)
 assert len(set(used))==86,(len(set(used)),sorted(set(used)))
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
