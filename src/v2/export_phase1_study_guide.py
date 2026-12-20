"""Standalone Phase 1 technical study guide. Uses saved measured outputs, no new inference."""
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
ASSET=ROOT/"results/v2/phase1_review_graphics"
DEST=ASSET/"05_technical_study_guide"
DEST.mkdir(exist_ok=True)
PDF=DEST/"DriveScene_V2_Phase1_Technical_Study_Guide.pdf"
QA=ROOT/"results/v2/phase1_study_guide_qa"
QA.mkdir(exist_ok=True)
WIN=Path("/mnt/c/Users/Michael/Downloads/DriveScene_Phase1_Review_Graphics/05_technical_study_guide")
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
A("Road and lane perception","01 / OVERVIEW",
 P("DriveScene V2 is a staged autonomous-driving perception research project. Phase 1 asks what the camera sees: which image pixels represent the main road, alternative drivable area, lane markings or background? Its semantic output later helps constrain spatial evidence in Phase 3."),
 F(1,"Conceptual road scene with semantic overlays. This is an illustration, not a measured prediction.",2.8),
 K("Phase 1 of 12: the semantic road/lane rebuild is complete as a research milestone. Structured lane identities and topology remain unresolved."),
 T(["Key result","Common 1,000-image development split"],[["V1 lane IoU","13.87%"],["8k DeepLabV3 lane IoU","21.20%"],["8k SegFormer-B2 best lane IoU","35.24%"],["Recovered SegFormer foreground mIoU","60.10%"]],[.55,.45]),
 P("Reading map: roadmap p. 2; foundations pp. 3-6; semantic experiments pp. 7-12; measured examples pp. 13-18; structured lane experiments pp. 19-25; classical supplement pp. 26-28; integration and handoff pp. 29-31."))
A("The complete V2 roadmap","01 / OVERVIEW",
 P("Phase 0 froze the V1 baseline and is preparatory, outside the twelve numbered development phases. We focus on Phase 1; subsequent phases use its output while addressing different research questions."),
 F(2,"The numbered project roadmap. Phase 1 is highlighted.",4.65),
 P("Phases 1-3 have reached experimental closeout. Phases 4-12 describe intended work, not completed capabilities. This document is a standalone study guide, not a claim that the overall system drives a car."),
 K("The sequence matters: semantics describe what pixels represent; metric geometry describes their location; occupancy aggregates spatial evidence; tracking and world modeling address change over time."))
A("The V1 starting point","02 / FOUNDATIONS",
 P("V1 established object detection and tracking, plus coarse semantic segmentation. The frozen V1 DeepLabV3-MobileNetV3 model was re-evaluated on the new Phase 1 development set, excluding the original small V1 segmentation sample."),
 F(3,"Three different representations of the same scene. Structured lane identities remain a separate problem.",3.2),
 T(["V1 controlled baseline","Value"],[["Pixel accuracy","89.35%"],["Overall mIoU","47.70%"],["Foreground mIoU","32.98%"],["Main drivable IoU","54.93%"],["Alternative-area IoU","30.14%"],["Lane IoU","13.87%"]],[.58,.42]),
 P("The original V1 report quoted roughly 30.5% foreground mIoU on its earlier evaluation. The 32.98% here is a different, controlled development evaluation. Do not mix the two."),
 K("Phase 1 therefore pursued two complementary branches: improve semantic segmentation and investigate explicit structured lane geometry."))
A("Pixels, classes and semantic masks","02 / FOUNDATIONS",
 F(4,"Conceptual RGB image and four-class semantic mask. Colors identify categories, not physical lane identities.",2.7),
 F(5,"Hypothetical per-pixel class probabilities. The largest class score determines the predicted label.",2.7),
 E(r"$\hat y_{u,v}=\arg\max_c p(c\mid I,u,v)$"),
 P("At the training resolution of 288 x 512, the model predicts four class scores for each of 147,456 image locations. A softmax converts scores to probabilities; these scores are not automatically calibrated confidence."),
 K("The mask contains neither physical depth nor persistent lane identity. A road label is not proof of verified traversability."))
A("Dataset and experimental governance","02 / FOUNDATIONS",
 F(6,"Actual BDD100K subset allocation: 8,000 training, 1,000 development and 1,000 designated holdout images.",2.7),
 T(["Split","Role"],[["Training","Optimize model weights."],["Development","Compare architectures and select checkpoints."],["Designated holdout","Reserved for an independent evaluation."]],[.28,.72]),
 P("The four-class target and 288 x 512 resolution were held constant for the main semantic comparison. Re-evaluating V1 on the same 1,000 development images reduces confounding from different evaluation cohorts."),
 P("BDD labels distinguish main drivable and alternative drivable areas and contain structured lane paths. The semantic branch rasterizes markings into a lane class. The structured branch investigates retaining path identity and geometry."),
 K("All headline Phase 1 scores in this guide are development results. No completed final Phase 1 holdout evaluation is established by the available records."))
A("Intersection over Union and class imbalance","02 / FOUNDATIONS",
 F(7,"Illustrative example: four correct lane pixels, three false positives and one missed pixel.",2.5),
 E(r"$\mathrm{IoU}=\frac{TP}{TP+FP+FN}$"),
 E(r"$\mathrm{Foreground\ mIoU}=\frac{IoU_{road}+IoU_{alt}+IoU_{lane}}{3}$"),
 F(8,"Hypothetical all-background prediction: 95% pixel accuracy but zero lane IoU.",2.5),
 P("IoU penalizes missed and excessive predicted pixels. Foreground mean IoU excludes background; overall mean IoU includes it. Pixel accuracy alone can hide failure on thin markings. Use pooled intersection/union counts for the recorded dataset-level class IoU; do not confuse it with a mean of per-image IoUs."))
A("Experiment 1: scaling DeepLabV3","03 / SEMANTIC REBUILD",
 P("Our first hypothesis was that the V1 model was data-limited. We increased the training set to 8,000 images while retaining the same four semantic classes and resolution."),
 F(9,"Simplified CNN feature extraction and atrous spatial pyramid pooling (ASPP). Multiple dilation scales gather context; illustrated rates are not the exact checkpoint configuration.",3.2),
 T(["Training parameter","Configuration"],[["Model","DeepLabV3-MobileNetV3"],["Input","288 x 512 RGB"],["Training / development","8,000 / 1,000"],["Classifier head only","8 epochs"],["Full-network fine-tuning","20 epochs"],["Objective","Weighted cross-entropy + foreground Dice"]],[.47,.53]),
 P("Convolution uses shared spatial filters. Atrous convolution samples with gaps between filter positions to expand the receptive field. DeepLab combines multi-scale context for dense classification."),
 K("This experiment tested the effect of additional data and the associated retraining, not an isolated causal change in dataset size alone."))
A("Transfer learning and class-weighted losses","03 / SEMANTIC REBUILD",
 F(10,"Two-stage training. First train the new classifier while freezing the pretrained backbone, then update the entire network.",3.1),
 P("The original classifier does not predict our four classes. Head-only training adapts it without immediately altering the pretrained feature extractor. Fine-tuning then allows features to adapt to the road domain."),
 P("Weighted cross-entropy penalizes incorrect pixel classifications, with class weights used to address imbalance. Dice measures overlap and complements pixel-level supervision."),
 E(r"$L_{CE}=-\sum_c w_c y_c\log p_c$"),
 E(r"$\mathrm{Dice}(p,y)=\frac{2\sum_i p_i y_i+\epsilon}{\sum_i p_i+\sum_i y_i+\epsilon}$"),
 P("These are explanatory formulas for the loss families, not a claim about unverified exact reduction, smoothing or weighting implementation details. The training configuration and source code are preserved in the archive."),
 K("A training objective is not itself the final performance metric. We monitor development IoU separately."))
A("Did additional data help?","03 / SEMANTIC REBUILD",
 F("10b","Measured V1 versus 8k DeepLabV3 development comparison.",3.35),
 T(["Metric","Frozen V1","8k DeepLabV3"],[["Lane IoU","13.87%","21.20%"],["Foreground mIoU","32.98%","49.04%"]],[.42,.29,.29]),
 E(r"$\frac{0.2120-0.1387}{0.1387}\times100\approx52.85\%$"),
 P("The lane gain is 7.33 percentage points, or about 52.8% relative to the baseline. Foreground mIoU increased by 16.06 percentage points. The source values and arithmetic are preserved in derived_calculations.csv."),
 K("The semantic approach was viable, but lane performance remained weak. That motivated testing a stronger architecture at the same data scale."))
A("Experiment 2: attention and SegFormer-B2","03 / SEMANTIC REBUILD",
 F(11,"Conceptual local convolution versus content-dependent attention. CNNs also build large receptive fields through stacked and dilated layers.",2.5),
 F(12,"Simplified SegFormer: hierarchical encoder features are projected and fused by a lightweight decoder.",3.35),
 E(r"$\mathrm{Attention}(Q,K,V)=\mathrm{softmax}(QK^T/\sqrt{d_k})V$"),
 P("Queries describe what a feature seeks, keys help determine relevance and values supply information. SegFormer uses efficient hierarchical attention rather than unrestricted attention over every full-resolution pixel. Long, interrupted markings motivated testing this architecture; the comparison does not isolate attention as the sole cause."))
A("The semantic rebuild outcome","03 / SEMANTIC REBUILD",
 P("SegFormer-B2 used ADE20K-pretrained weights with a new four-class head, the same 8k/1k split and 288 x 512 resolution. Four head-only epochs preceded eight full fine-tuning epochs. Apple MPS backward limitations required physical batch size one in the historical run."),
 F(13,"Historical development progression. Best lane IoU and best foreground mIoU were obtained at different SegFormer epochs.",3.55),
 T(["Experiment","Lane IoU","FG mIoU"],[["V1 DeepLabV3","13.87%","32.98%"],["8k DeepLabV3","21.20%","49.04%"],["8k SegFormer-B2","35.24%","59.95%"]],[.46,.27,.27]),
 P("Lane IoU increased 66.23% relative to 8k DeepLabV3, or 14.04 percentage points. The historical 12-epoch run took approximately 441.06 minutes (7.35 hours)."),
 K("Freeze the stronger semantic formulation for later phases. These results are not evidence that complete lane geometry or production perception has been solved."))
A("Checkpoint recovery and learning curves","04 / RESULTS",
 P("The exact historical SegFormer weights and some original evaluation records could not be recovered. A separate recovery run on the RTX 2080 SUPER reproduced comparable development performance; it did not recreate identical weights or predictions."),
 F(14,"Actual recovered training history. The shaded first four epochs train only the head.",2.9),
 F(15,"Actual recovered train and development loss. Validation loss is not monotonic, even as training loss decreases.",2.9),
 P("The recovery run retained its original full-precision epoch CSV. Its selected foreground checkpoint reached 60.1028% foreground mIoU and 35.0115% lane IoU; historical best scores were 59.95% and 35.24% from separate checkpoints. The recovered model, not the missing historical one, was used in Phase 3."))
A("Class-level performance and errors","04 / RESULTS",
 F(16,"Recovered checkpoint class IoU across the original 1,000-image development split.",3.1),
 T(["Metric","Recovered result"],[["Pixel accuracy","95.1940%"],["Overall mIoU","69.1074%"],["Foreground mIoU","60.1028%"],["Lane IoU","35.0115%"]],[.55,.45]),
 P("945 images contained annotated lane pixels; eight had zero correct lane intersection. Of the 55 images without annotated lane pixels, 23 had nonzero predicted lane pixels. These counts are calculated from the original per-image CSV."),
 E(r"$IoU_{lane}=1,419,798/4,055,228\approx0.350115$"),
 K("The high background IoU and pixel accuracy coexist with comparatively weak lane overlap. Absence of annotated lanes is not proof that every real marking is absent."))
A("Measured examples: interpreting the panels","05 / VISUAL EVIDENCE",
 F(17,"Original recovered-model visualization strips assembled into a measured comparison. Each row is a different development image.",4.3),
 P("Each original strip shows RGB, ground truth, prediction, predicted overlay and lane overlap/error. Green is main drivable road, orange is alternative area, white is lane in the masks; yellow indicates lane overlap, red misses and cyan false-positive pixels in the error panel."),
 T(["Example","Lane IoU","Interpretation"],[["Better","66.40%","840 / 1,265 union pixels"],["Typical","34.45%","1,749 / 5,077 union pixels"],["Poor","0.00%","No annotated lanes; 528 predicted pixels"]],[.25,.22,.53]),
 K("Examples were selected post hoc from development results, not sampled for independent testing. The actual images below preserve their original outputs; no new inference was run."))
# Original measured panels are included individually, not substituted by conceptual drawings.
examples=ASSET/"03_original_measured_examples"
raw=list(csv.DictReader((ASSET/"04_plot_source_data/per_image_lane_iou.csv").open()))
def sample_panel(p):
 r=next(x for x in raw if x["sample_id"] in p.name)
 cat={"best":"Better","middle":"Middle","worst":"Zero IoU"}[p.name.split("_")[0]]
 cap=f"{cat} | {r['sample_id']} | IoU {float(r['lane_iou'])*100:.2f}% | intersection {int(r['lane_intersection_pixels']):,}; union {int(r['lane_union_pixels']):,}; annotated {int(r['ground_truth_lane_pixels']):,}; predicted {int(r['predicted_lane_pixels']):,} pixels."
 return F("03_original_measured_examples/"+p.name,cap,2.35)
all_examples=sum([sorted(examples.glob(k+"_*.png")) for k in ["best","middle","worst"]],[])
assert len(all_examples)==12
for start,title,body in [
 (0,"Measured examples: stronger predictions","These development examples have higher per-image lane overlap. The first is a nighttime image despite challenging lighting. Examine both the thin annotated markings and the broader predicted ones."),
 (3,"Measured examples: stronger to typical","The final higher-overlap example and two middle examples illustrate the range of segmentation behavior. Thick predicted lanes, missed segments and alternative-road confusion remain visible."),
 (6,"Measured examples: typical to poor","Middle-ranked predictions can look plausible while producing limited pixel overlap. The zero-IoU example has no annotated lane pixels; its nonzero prediction is an error relative to the reference."),
 (9,"Measured examples: zero lane overlap","These remaining saved worst-ranked examples have no annotated lane pixels and predict some lane pixels. They do not represent every failure mode: eight lane-positive images also had zero correct overlap. Do not equate annotation absence with physical certainty.")
]:
 A(title,"05 / VISUAL EVIDENCE",P(body),*[sample_panel(p) for p in all_examples[start:start+3]],P("Each original five-panel strip is rearranged into two rows for readability: RGB, ground truth, prediction; overlay, lane overlap/error. No prediction pixels are changed. Source strips and per-image counts are retained."))
A("Why semantics are not lane topology","06 / STRUCTURED LANES",
 F(18,"A single semantic lane class versus individual boundary identities. The right-hand representation is conceptual, not a demonstrated output.",3.3),
 P("The original V2 objective included richer structured lanes: separate marking identities, ego-lane assignment, adjacency and connectivity, and actor-to-lane relationships. Semantic segmentation classifies pixels but cannot establish these relationships by itself."),
 T(["Semantic branch provides","Still unresolved"],[["Road and lane category pixels","Persistent marking identity"],["Dense image-space evidence","Ego-lane assignment"],["Input to Phase 3 gating","Connectivity and topology"],["Improved overlap scores","Actor-to-lane association"]],[.49,.51]),
 K("The structured-lane investigation is essential to the project's story. Do not rewrite the original objective after seeing what the semantic branch achieved."))
A("Experiment 3: UFLD V2 feasibility","06 / STRUCTURED LANES",
 F(19,"Row anchors sample an x-coordinate where a lane intersects a predefined horizontal row. UFLD V2 also uses column anchors.",2.6),
 F(20,"A fixed four-slot representation cannot encode every candidate in a complex road scene.",2.65),
 P("The standard four-lane output formulation was not a natural fit for the full BDD100K lane inventory. A narrower ego-centric task could use four lanes, but that is not equivalent to representing all annotated markings."),
 K("UFLD V2 was investigated for representation feasibility, not trained at scale. This audit motivated testing a more flexible lane-prior detector."))
A("What the lane inventory showed","06 / STRUCTURED LANES",
 F(21,"Measured audit of the 9,000 combined training and development images.",3.3),
 T(["Boundary-count measure","Result"],[["More than 4 raw candidates","5,178 / 9,000 (57.53%)"],["More than 4 after grouping","3,790 / 9,000 (42.11%)"],["Maximum grouped count","25"]],[.55,.45]),
 P("The exploratory duplicate-boundary grouping heuristic reduced counts but did not eliminate the mismatch with four slots. The grouped counts are not independently verified lane-instance ground truth."),
 K("Decision: do not scale the standard fixed-four-lane configuration for the entire BDD task. Explore a representation with a more flexible candidate count."))
A("Experiment 4: CLRerNet lane priors","06 / STRUCTURED LANES",
 F(22,"Conceptual prior refinement: begin with candidate lane geometry, refine it using image features, and aim for alignment with the target. The desired final result was not achieved.",3.1),
 P("CLRerNet was selected as a prior-based detector not fundamentally restricted to four lane slots. The official repository was pinned at dae038f67da57e292e5293a68c9c1c2922de13c2 and reproduced on the RTX 2080 SUPER."),
 T(["Diagnostic","Result"],[["CUDA / OpenMMLab stack","Passed"],["Backbone loading, forward/backward","Passed"],["Finite gradients / optimizer / checkpoints","Passed"],["Custom lane-NMS extension","Passed"],["One-image smoke test","0.74 s model-step time"]],[.64,.36]),
 K("Software functionality is not evidence of correct target geometry or successful learning. The next checks exposed a data-model representation mismatch."))
A("BDD path semantics and Bezier curves","06 / STRUCTURED LANES",
 P("BDD poly2d annotations include path types, not merely x/y vertices. L denotes line operations and C entries participate in cubic Bezier geometry. The original parser discarded this distinction, changing the interpreted geometry before it was converted into model targets."),
 F(23,"Connecting all control points as vertices differs from evaluating a cubic Bezier path.",2.75),
 E(r"$B(t)=(1-t)^3P_0+3(1-t)^2tP_1+3(1-t)t^2P_2+t^3P_3$"),
 F(24,"Static version of the approved interactive curve at t=0.5. The middle control points influence the curve without generally lying on it.",2.7),
 P("Initially, replacing cubic interpolation with a piecewise-linear interpretation appeared to remove artificial hooks. That conclusion was superseded when the discarded C/L semantics were identified. Correct the source path first; then sample it."))
A("Correcting the lane target adapter","06 / STRUCTURED LANES",
 F(25,"Extrapolating beyond visible segments creates invented supervision. Valid row indices must be retained.",2.65),
 F(26,"Corrected target validation flow and actual audit counts.",2.8),
 F("03_original_measured_examples/01_clrernet_target_roundtrip.png","Actual BDD-to-CLRerNet round-trip overlay, preserved from the original project.",1.8),
 P("The corrected decoder preserved C/L operations, reconstructed visible geometry, sampled on 72 fixed rows, and used segment-aware packing without invented bottom continuation. The audit decoded 36,361 painted parallel markings and checked 501 image round trips with zero failures."),
 K("The target conversion passed. That does not establish that the learning formulation can fit the target."))
A("Eight-image memorization: the no-go decision","06 / STRUCTURED LANES",
 F(27,"Conceptual expected fit versus observed failure pattern.",2.2),
 F("03_original_measured_examples/02_clrernet_memorization_failure.jpg","Actual training-image failure: annotated lanes versus 16 predicted curves on a nighttime intersection.",1.9),
 T(["Diagnostic configuration","Value"],[["Positive training images / targets","8 / 40"],["Backbone / optimizer","ImageNet DLA-34 / AdamW"],["Batch / epochs / learning rate","4 / 100 / 0.0006"],["Epoch 100 total loss","13.321"],["Observed max confidence","Approximately 0.22-0.34"]],[.58,.42]),
 F(28,"Software and adapter checks passed; learned geometry failed.",2.45),
 K("NO-GO under the tested formulation. A decreasing training loss did not establish a correct learned fit, even on the training set. This is not proof that CLRerNet fails universally."))
A("Later supplement: classical lane detection","07 / CLASSICAL SUPPLEMENT",
 P("After the main Phase 1 closeout, a separate OpenCV investigation revisited classical lane extraction. It reproduced a visually attractive clean-highway demonstration, then examined more difficult footage and annotated development data. It did not replace the frozen semantic model."),
 F(29,"Representative pipeline: image filtering, geometric constraints and curve fitting.",2.5),
 F(30,"Illustrative clean, low-visibility and curved-road conditions.",2.5),
 P("Classical methods can be interpretable and computationally lightweight. Their weaknesses become evident when paint, illumination, clutter or road geometry violate the assumptions."),
 K("An accepted, plausible-looking fitted lane is not necessarily a correct lane. Acceptance rate must not be reported as annotation accuracy."))
A("Classical results versus learned perception","07 / CLASSICAL SUPPLEMENT",
 F(31,"Exploratory comparison of historical IoU values. The stronger classical result used a different 800-image comparison subset.",3.4),
 T(["Classical experiment","Lane IoU"],[["Paint filtering, historical mask","2.3699%"],["Fitted ego boundaries","0.4370%"],["Improved line segments / convergence","9.4347%"]],[.63,.37]),
 P("The stronger classical line-segment method was selected on 200 development images and evaluated on the remaining 800-image comparison subset. The learned scores are from the 1,000-image development split; this is not a matched independent benchmark."),
 P("Fixed-geometry and oracle-mask diagnostics also showed that fitting plausible lines is not equivalent to correctly identifying the ego boundaries. The classical outputs, CSVs and 29 videos remain archived."),
 K("Decision: retain SegFormer as the semantic backbone. Classical geometry is a possible complementary component, not a validated substitute."))
A("Robust curve fitting: where geometry helped","07 / CLASSICAL SUPPLEMENT",
 F(32,"Conceptual comparison: least squares is influenced by outliers; RANSAC seeks a consensus fit.",2.75),
 F(33,"Measured synthetic contamination diagnostic; lower pixel error is better.",3.0),
 P("With correctly associated, privileged lane observations, quadratic fitting produced low held-row error (0.196 px MAE). Under synthetic 20% contamination, least squares reached 10.851 px MAE versus 0.943 for RANSAC; at 40%, 15.687 versus 3.692 px."),
 K("These results isolate fitting behavior under controlled assumptions. They are not end-to-end camera lane detection performance. Correct observation association remains a separate unresolved problem."))
A("How Phase 1 feeds Phase 3","08 / HANDOFF",
 F(34,"Semantics, metric depth and BEV evidence are complementary representations.",2.7),
 F(35,"Measured downstream semantic-gating ablation, 81 development frames.",3.0),
 P("Depth-only FREE recall was 85.55% with 15.18% false-FREE. Broad semantic gating reduced false-FREE to 5.44% while FREE recall fell to 61.58%. The integrated candidate with additional actor vetoes reached 61.02% recall and 4.26% false-FREE."),
 K("Semantic evidence improves the spatial evidence interface but does not guarantee empty or traversable space. Later tracking and world-model modules must account for upstream errors."))
A("Engineering conclusion and study checklist","08 / HANDOFF",
 T(["Area","Assessment"],[["Semantic road/lane rebuild","Substantial development improvement"],["Lane-marking accuracy","Improved, but absolute IoU remains modest"],["Structured lane identities / topology","Unresolved; CLRerNet adaptation no-go"],["Downstream use","Semantic gating demonstrated in Phase 3"],["Original checkpoint preservation","Historical weights missing; recovery retained"],["Production readiness","Not established"]],[.44,.56]),
 P("Study in sequence: pixel classification and class imbalance; IoU and foreground mIoU; weighted cross-entropy and Dice; CNN receptive fields and ASPP; attention and hierarchical SegFormer; transfer learning; row anchors and lane priors; Bezier geometry; target round trips; tiny-set memorization; least squares and RANSAC; split governance and error propagation."),
 P("Self-test: Why can a high pixel accuracy hide lane errors? Why is a semantic lane mask not a set of lane instances? What did the data-scale experiment establish and what did it not isolate? Why can correct target conversion coexist with failed memorization? Why does 52.8% relative improvement differ from 7.33 percentage points?"),
 K("Phase 1 closes a usable semantic research interface, not the entire structured-lane requirement. Technical defense and mastery remain distinct from completed experiments."))
A("Evidence archive and reproducibility","08 / HANDOFF",
 P("This guide embeds every exported Phase 1 figure, including 36 review graphics and 14 original measured images. The original images and machine-readable results are preserved independently of this PDF."),
 T(["Folder / record","Contents"],[["01_conceptual_diagrams","25 conceptual redraws, PNG/SVG"],["02_measured_plots","11 plots / measured montages, PNG/SVG"],["03_original_measured_examples","12 recovered SegFormer panels and 2 CLRerNet originals"],["04_plot_source_data","Original available training and per-image CSVs, plot values and calculations"],["05_technical_study_guide","Standalone Phase 1 PDF"],["DriveScene_V2_Raw_Evidence","8,167 original files, 5.35 GB, SHA-256 inventory"]],[.49,.51]),
 P("Primary project sources: docs/V2/phase1_project_log.md, phase1_visual_review.md, final_report/main.tex and raw_evidence_retention_standard.md. Figure generation and PDF source scripts are in src/v2/. Original numerical inputs and exact formula provenance are retained, including full-precision recovery data; historical rounded metrics are labeled accordingly."),
 P("The local Windows archive is not an independent off-device backup. The original historical SegFormer weights and some historical raw records remain missing. The recovered checkpoint is separate. Full BDD and nuScenes source datasets remain in their existing roots."),
 K("No new experiment, retraining or tuning was performed to make this guide. Phase 2's illustrated review and standalone PDF remain separate future work."))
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
  im=Image.open(p).convert("RGB")
  if p.parent.name=="03_original_measured_examples" and p.name.startswith(("best_","middle_","worst_")):
   sw,sh=im.size
   # Original five equal-width image panels; preserve original pixels, including header.
   cell=sw//5
   gap=max(6,cell//45)
   result=Image.new("RGB",(cell*3+gap*2,sh*2+gap),"white")
   for j in range(5):
    crop=im.crop((round(sw*j/5),0,round(sw*(j+1)/5),sh))
    x=(j%3)*(cell+gap);y=(j//3)*(sh+gap)
    result.paste(crop,(x,y))
   return result
  return im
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
 put(x,.43,"Phase 1 of 12  |  Research milestone  |  December 2026",8.6,MUT)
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
 with PdfPages(PDF,metadata={"Author":"Michael Arrant","Title":"DriveScene V2 - Phase 1 Technical Study Guide","Subject":"Road and lane perception","Keywords":"BDD100K, segmentation, SegFormer, DeepLabV3, CLRerNet, perception","Creator":"DriveScene study guide exporter"}) as pdf:
  for i,(title,section,els) in enumerate(pages,1):render_page(i,title,section,els,pdf)
  assert pdf.get_pagecount()==len(pages)
 assert len(set(used))==50,(len(set(used)),sorted(set(used)))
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
