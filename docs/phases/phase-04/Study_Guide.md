# Phase 04 study guide — Multi-object tracking and the Kalman filter

**Target study time: 25 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (3 min)

Derive a predict/update tracker, explain association and gating, interpret IDF1/MOTA, and understand why camera motion compensation may help on some clips but fail to improve the frozen tracker globally.

A detector is stateless: it returns boxes or points per frame. A tracker estimates persistent identities and states by associating measurements across time while handling missing observations. Identity and position accuracy are different objectives.

## Kalman filtering (7 min)

For a simplified 2D constant-velocity state,

$$\mathbf x=[p_x,p_y,v_x,v_y]^\top,\quad
F=\begin{bmatrix}1&0&\Delta t&0\\0&1&0&\Delta t\\0&0&1&0\\0&0&0&1\end{bmatrix}.$$

This model assumes approximately constant velocity across an interval, not exact vehicle dynamics. In DriveScene, image-space and metric-space tracking have distinct state/measurement meanings; do not label pixel per second as meter per second.

Prediction:

$$\hat x^-_t=F\hat x_{t-1},\qquad P^-_t=F P_{t-1}F^\top+Q.$$

$P$ is state estimation covariance; $Q$ process noise covariance for unmodeled motion. A linear measurement $z=Hx+v$ has noise covariance $R$. For center-only observations, $H$ selects the position components. In image tracking, box size/shape can be additional state dimensions.

Innovation and gain:

$$r=z-H\hat x^-,\quad S=HP^-H^\top+R,\quad K=P^-H^\top S^{-1}.$$

Update:

$$\hat x^+=\hat x^-+Kr,\qquad P^+=(I-KH)P^-.$$

The Joseph covariance update $(I-KH)P^-(I-KH)^\top+KRK^\top$ is numerically robust. The simple equations assume linear-Gaussian modeling; tuning covariance does not guarantee calibrated uncertainty.

**Scalar example:** predicted position=10 m with variance 4 m², measurement=13 m with variance 1 m². Innovation=3 m, $S=5$, $K=4/5=0.8$. Updated location=12.4 m; variance=0.8 m². Lower measurement noise gives the observation more weight. If measurement variance is 16 instead, gain=0.2 and estimate=10.6 m. In a missed detection, predict without a measurement update; uncertainty ordinarily grows.

## Association, gating and lifecycle (6 min)

Before updating, assign measurements to tracks. Build a cost matrix; examples include $1-\mathrm{IoU}$, appearance distance, center distance and motion residual. Gating rejects unlikely associations first. Mahalanobis squared distance:

$$d^2=(z-H\hat x^-)^\top S^{-1}(z-H\hat x^-).$$

Unlike raw Euclidean distance, it accounts for covariance and correlations. High uncertainty permits larger spatial residuals. A threshold chosen for a stated dimensionality/model determines admissibility; actual residuals may be non-Gaussian, so a statistical interpretation needs calibration.

**Example:** residual $(3,1)$ pixels, innovation covariance $\mathrm{diag}(9,1)$ pixel². $d^2=9/9+1/1=2$. Same residual with $\mathrm{diag}(1,1)$ gives 10. A larger positional uncertainty changes gating. This doesn't mean the track is more accurate.

A global assignment algorithm such as Hungarian minimum-cost assignment finds the combination of one-to-one matches minimizing total costs under constraints. The algorithm is generic tracking background; the frozen implementation and its actual association stages are in the report. Unmatched detections may initialize a tentative track; unmatched tracks are predicted, marked lost, or terminated based on lifecycle rules. Confirmation protects against short-lived false detections; excessive persistence can preserve ghosts.

ByteTrack's important intuition is using lower-confidence detections as possible bridge measurements instead of discarding them immediately; a low-confidence detection is not automatically true. The V2 hybrid architecture explores explicit temporal association and metric/multi-camera feasibility rather than simply reproducing V1.

Global motion compensation (GMC) estimates camera-induced image motion (e.g., feature matches plus robust fitting) and aligns observations or states. It can reduce apparent ego motion, but dynamic-object matches, low texture, parallax, low illumination or a poor transform can bias association. A 2D image warp is not equivalent to a full metric ego pose; camera translation creates depth-dependent motion.

## Evaluation and findings (5 min)

Common metrics:

$$\mathrm{IDF1}=\frac{2IDTP}{2IDTP+IDFP+IDFN},$$

$$\mathrm{MOTA}=1-\frac{FN+FP+IDSW}{GT}.$$

Here IDTP/IDFP/IDFN count identity-aligned observations, and GT is the supported reference observation count. MOTA may be negative when errors exceed GT. IDF1 and switch count differ: a lost track, fragmented identity, missed detector and false detection affect them differently.

**Worked example:** if IDTP=80, IDFP=10, IDFN=20, IDF1=$160/190=84.2\%$. If GT=100, FN=20, FP=10, IDSW=5, MOTA=65%. Improving identity association cannot recover a detection that never existed. Comparable metrics need same detector inputs and reference cohort.

AB03, same frozen detector/evaluation scene cohort (45 scenes): IDF1 **0.489034 → 0.488641** with GMC; paired exploratory interval for the difference spans zero (approximately −0.00408 to +0.00318). ID switches did not improve. We retained the frozen hybrid tracker and did not promote GMC globally. This does not mean camera compensation is useless; it means this bundle did not demonstrate the acceptance improvement under this evidence design.

Multi-camera claims require calibrated frame transforms, overlap, comparable measurements and time alignment. Two camera observations of the same actor may have distinct pixel boxes and conflicting confidence. Global identity requires a common physical model, not just combining independent trackers.

## Retrieval practice (4 min)

1. If $\Delta t$ doubles, what happens to the position prediction for fixed velocity?
2. Given a high innovation covariance, why may a large residual still pass gating?
3. Predict first or assign first? Explain the ordering in a tracker cycle.
4. Why can MOTA be negative?
5. Explain how GMC can make a tracker worse even if most static feature matches appear accurate.
6. Why is failing to promote not the same as saying every instance was worse?

### Answer key

1. The modeled position increment doubles. Process noise should reflect the longer unsupported interval.
2. The distance is normalized by $S^{-1}$; model uncertainty makes the deviation less surprising.
3. Predict states to the measurement timestamp, gate/associate detections using those predictions, update matched tracks, then handle misses/births.
4. Total FN+FP+IDSW can exceed GT; MOTA is not bounded below by zero.
5. Parallax/dynamic motion/outliers may make one warp inappropriate for the target; transformation error propagates into the residual.
6. The selection gate is cohort-level, and uncertainty/equivalent support matter; it does not exclude localized wins.

### Evidence navigation

- [Report pp. 4–12](Technical_Report.pdf#page=4): Kalman, tracking workflow and gating.
- [Report pp. 15–16](Technical_Report.pdf#page=15): MOTA/IDF1.
- [Report pp. 22–33](Technical_Report.pdf#page=22): association, Mahalanobis and GMC contrast.
- [Report pp. 70–94](Technical_Report.pdf#page=70): later tracked examples and GMC discussion.
- [Phase 11 pp. 15–17](../phase-11/Technical_Report.pdf#page=15): paired tracking comparison.
- [AB03 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
