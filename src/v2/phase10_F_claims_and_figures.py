from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
base=Path('/mnt/c/Users/Michael/Downloads/DriveScene_Phase10_Footage')
out=base/'Phase10_10F_Evidence';out.mkdir(exist_ok=True)
rows=[
('Image detector transfer','Phase9 original 2678/2796 eligible actor matches (95.78%); fresh original/adapted 2497/2789 (89.53%); guardrail false boxes and unmatched close vehicle visually verified.','Phase10 coarse AI review: close vehicle and person boxes often plausible; headlamp glare and possible actor dropout in P10_002_R3/R4.','Hypothesis-level overlap: visibility/appearance challenge; no independently labeled Tesla matches, misses, precision or recall. Different frozen detector operating point and scene distribution.','phase9_scientific_disposition.md 9C; phase9_visual_and_uncertainty_closeout.md sections 4,6; combined_ai_assisted_visual_review.csv'),
('Segmentation and free-space semantics','Phase9 oracle depth plus frozen gates 28.81%/24.87% FREE/OCC development validation; removing semantic gates 88.96%/25.14%. Fresh adapted false FREE 9954/54896 (18.13%); all guard variants fail <=2% gate.','Phase10 coarse image masks: potential lane edge vs paint confusion, shoulder overextension, intersection fragmentation, mask holes; no 3D projection.','Image-space ambiguity could propagate into geometric gating, but neither false FREE nor occupied-surface recall measured on Tesla; cannot infer causal rate.','phase9_scientific_disposition.md 9C/9X; combined_ai_assisted_visual_review.csv; visual_review_issue_leads.csv'),
('GMC and tracking association','Phase9 image-space DS-Track-A fresh IDF1 0.5612, MOTA -0.2219, 10 switches, FP 2980; exact GMC primitive and archived per-transition gate outputs.','Phase10 same original GMC primitive, detector-mask and camera image differences; frozen 2Hz DS-Track-A and classical raw track counts; post-hoc cadence diagnostic.','GMC gate acceptance and reason counts comparable descriptively; distinct IDs are not ID switches or accuracy. Need same detector/masks and reference identities for causal comparison.','phase9_scientific_disposition.md 9D; Phase9 9D/holdout and 9X/original/9D/holdout predictions gmc.csv; cross_phase_gmc_summary.csv'),
('Metric depth / geometry','Phase9 fresh depth pooled MAE 6.963->5.485 m while RMSE worsens 10.185->12.039 m; 60–80m MAE worsens 10.153->24.702 m. Guard NO_PROMOTION.','Phase10 intentionally no metric depth, calibrated projection, occupancy or distance.','Not evaluated on Tesla. No transfer claim. Need calibrated intrinsics/extrinsics, time alignment, independent depth or geometry reference.','phase9_scientific_disposition.md 9C/9X; Phase10 frozen protocol'),
('Forecasting, uncertainty and stress','Phase9 CV-KF fresh absolute ADE 13.076->3.482 m, displacement 1.481->1.511 m; corrected joint-region membership and risk tradeoff; no promotion.','Phase10 no metric trajectories, future truth, pose, risk flags, or missing-history evaluation.','Not evaluated on Tesla. No trajectory or uncertainty performance comparison; no road-readiness or risk claim.','phase9_scientific_disposition.md 9E/9F/9X; Phase10 frozen protocol'),
('Data dependence and selection','Phase9 200 formal episodes, 8000 unique primary 2Hz frames, 40k raw 10Hz frames. Adapted and original fresh predictions paired on same 3200 frames.','Phase10 30 separated windows, 1500 frames, 22 roadway/8 controls, three provisional chronology groups, 150 AI visual reviews. Supplement separate and raw-only screened before prediction review.','Different estimands, dependence, event support and ground truth. Not independent drives; primary and supplement combined descriptive only.','phase9_visual_and_uncertainty_closeout.md section 1; Phase10_10B_E_Evidence/summary.json')]
with (out/'cross_phase_scientific_claims.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f);w.writerow(['module','phase9_established_evidence','phase10_observed_evidence','scientific_disposition','source_trace']);w.writerows(rows)
# Standalone editable-style diagram for later report; rendered PNG, no PDF.
fig,ax=plt.subplots(figsize=(13,6));ax.set_xlim(0,13);ax.set_ylim(0,6);ax.axis('off')
def box(x,y,w,h,title,sub,color):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=0.08',fc=color,ec='#444',lw=1.2))
 ax.text(x+w/2,y+h*.68,title,ha='center',va='center',fontsize=12,fontweight='bold')
 ax.text(x+w/2,y+h*.32,sub,ha='center',va='center',fontsize=9,wrap=True)
def arrow(a,b):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=14,color='#4b5563',lw=1.5))
box(.2,3.7,2.4,1.55,'RGB pair','Half-size grayscale\n0.5 s nominal gap','#e4eef7')
box(3.1,3.7,2.4,1.55,'Background mask','Exclude detected actor boxes\nFrozen YOLO output','#e4eef7')
box(6,3.7,2.45,1.55,'Feature tracks','Shi–Tomasi + pyramidal LK\nForward/backward check','#e4eef7')
box(8.95,3.7,3.75,1.55,'RANSAC similarity fit','Scale, rotation, translation\nRobust inlier subset','#e4eef7')
for x in [2.6,5.5,8.45]:arrow((x,4.47),(x+.5,4.47))
box(5.1,1.62,4.4,1.2,'Frozen gate','k ≥ 15; k/n ≥ 0.50; 0.8 ≤ s ≤ 1.25; |θ| ≤ 15°','#fff0ce')
arrow((10.8,3.7),(8.7,2.82))
box(.5,.08,4.0,1.0,'Reject','Identity transform; no GMC warp','#f9dddd')
box(9.1,.08,3.5,1.0,'Accept','Warp image-space Kalman state','#dcefe1')
arrow((5.43,1.62),(3.7,1.08));arrow((9.1,1.62),(10.2,1.08))
ax.text(6.5,5.73,'DriveScene frozen GMC pipeline — diagnostic gate, not ego-pose truth',ha='center',fontsize=16,fontweight='bold')
fig.tight_layout();fig.savefig(out/'gmc_pipeline.png',dpi=180,bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(10.5,5.5));ax.axis('off')
lines=[
('Similarity fit at half resolution',r'$\mathbf{q}_i \approx sR(\theta)\mathbf{p}_i+\mathbf{t}$'),
('RANSAC inlier test (pixels at half resolution)',r'$\left\|\mathbf{q}_i-(sR\mathbf{p}_i+\mathbf{t})\right\|_2\leq 2$'),
('Consensus gate',r'$k\geq15,\quad k/n\geq0.50,\quad 0.8\leq s\leq1.25,\quad |\theta|\leq15^\circ$'),
('Full-resolution translation and residual',r'$\mathbf{t}_{\rm full}=2\mathbf{t},\quad r_{\rm full}=2\,\mathrm{median}_{i\in I}\Vert\mathbf{q}_i-\hat{\mathbf{q}}_i\Vert_2$'),
('Matched-interval chain (diagnostic only)',r'$T_{\mathrm{chain}}=T_mT_{m-1}\cdots T_1,\quad A_{\mathrm{chain}}=\prod_{j=1}^{m}A_j$')]
for i,(label,eq) in enumerate(lines):
 y=.97-i*.19;ax.text(.03,y,label,transform=ax.transAxes,fontsize=11,color='#333',va='top');ax.text(.05,y-.075,eq,transform=ax.transAxes,fontsize=17,color='#17233d',va='top')
fig.savefig(out/'gmc_equations.png',dpi=180,bbox_inches='tight',pad_inches=.3);plt.close(fig)
print('Cross-phase scientific ledger and equation/architecture PNGs complete')
