# Phase 02 study guide — Camera calibration and metric depth

**Target study time: 18 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

## Study objective (2 min)

Explain how a pixel and a depth estimate become a three-dimensional point; distinguish relative depth, metric depth, camera calibration, rigid transforms and the reference against which we measure error. The next occupancy phase depends on the physical scale established here.

## Geometry (6 min)

A monocular camera projects 3D coordinates onto a 2D plane. In the ideal pinhole model, with camera-frame coordinates $(X,Y,Z)$ and intrinsic matrix

$$K=\begin{bmatrix} f_x&0&c_x\\0&f_y&c_y\\0&0&1\end{bmatrix},$$

$$u=f_xX/Z+c_x,\qquad v=f_yY/Z+c_y.$$

Focal lengths have pixel units, principal point is in pixels; $Z$ is depth along the camera optical axis, not necessarily Euclidean range. If $Z$ is known,

$$\mathbf p_c=ZK^{-1}[u,v,1]^\top.$$

The camera-to-reference transform is

$$\mathbf p_r=R_{r\leftarrow c}\mathbf p_c+\mathbf t_{r\leftarrow c}.$$

Rotation $R$ is orthonormal; translation $\mathbf t$ is metric. The inverse is $R^\top(\mathbf p_r-\mathbf t)$. Always label the direction of a transform; applying the inverse incorrectly can put objects behind the vehicle.

**Worked example (illustrative):** $f_x=f_y=800$, $c_x=640$, $c_y=360$, pixel $(u,v)=(800,440)$, and $Z=10$ m. Then $X=10(160/800)=2$ m, $Y=10(80/800)=1$ m. Euclidean distance is $\sqrt{2^2+1^2+10^2}\approx10.25$ m, not 10 m. If depth is overestimated by 20%, the reconstructed $X,Y,Z$ all scale by 1.2. This is why depth bias propagates into occupancy, velocity and forecasting.

**Depth ambiguity:** one image cannot generally determine absolute scale without assumptions, calibration or metric reference. A pretrained depth network may provide a useful relative signal but its units and direction must be established. A scale/shift fit must respect the model's actual output convention (depth, inverse depth, or relative signal); these are not interchangeable. LiDAR projected into time-aligned camera images supplies sparse metric support, not a full dense depth label.

## Calibration and evaluation (5 min)

An illustrative scalar calibration is $\hat Z=as+b$ for model signal $s$. An ordinary least-squares fit minimizes $\sum_i(as_i+b-Z_i)^2$ on development points, not the final test. If an inverse-depth convention is more appropriate, a different transformation is necessary. This is the conceptual operation, not a blanket description of every Phase 2 fit.

$$\mathrm{MAE}=\frac{1}{N}\sum_i|\hat Z_i-Z_i|,\quad
\mathrm{RMSE}=\sqrt{\frac{1}{N}\sum_i(\hat Z_i-Z_i)^2}.$$

RMSE penalizes large deviations more. A range-stratified metric reveals near/far behavior. With $N_b$ points in bin $b$ and error mean $e_b$:

$$\mathrm{MAE}_{point}=\frac{\sum_b N_b e_b}{\sum_bN_b},\qquad
\mathrm{MAE}_{bin}=\frac1B\sum_b e_b.$$

Point weighting describes the distribution of observed points; equal bin weighting gives each supported range equal importance. Neither is automatically "the truth." Sparse LiDAR matches are correlated across frames and scenes. Good pooled calibration is not proof that long-range error is acceptable.

**Exercise:** two bins contain 900 points with 1 m MAE and 100 points with 9 m MAE. Point-weighted MAE=1.8 m; equal-bin MAE=5 m. Both are mathematically correct. If safety-sensitive far objects are underrepresented, the pooled result hides an important regression.

## What DriveScene established (2 min)

Phase 11 AB01 compared raw and adapted calibration on the same two frozen holdout scenes and 212,778 depth points. Pooled MAE changed **4.714 m → 2.856 m**. Relative reduction approximately 39.4%; far-range 40–60 m regression still limited the claim. This supports a research metric interface, not universal camera range accuracy. Tesla monocular signal cannot be converted to validated metric range merely by reusing nuScenes calibration.

## Retrieval practice (3 min)

1. What do camera intrinsics describe versus extrinsics?
2. Back-project pixel $(720,360)$ at $Z=8$ m for the camera in the worked example.
3. Why is a monocular relative signal not a metric depth estimate?
4. Why would RMSE increase even when MAE falls?
5. Which evaluation aggregation answers "what is the error for the most typical supported point" and which exposes equal range-bin performance?

### Answers

1. Intrinsics model image projection; extrinsics model rigid transform between coordinate frames.
2. $(0.8,0,8)$ m in the camera frame.
3. Scale and projection ambiguities; reference calibration and output convention are necessary.
4. Fewer but larger outliers can dominate squared errors.
5. Point-weighted versus equal-bin. Report both, plus support and range-specific results.

### Evidence navigation

- [Report pp. 5–7](Technical_Report.pdf#page=5): camera intrinsics and projection.
- [Report pp. 10–14](Technical_Report.pdf#page=10): relative depth, transforms and projected LiDAR.
- [Report pp. 18–21](Technical_Report.pdf#page=18): calibration.
- [Report pp. 25–29](Technical_Report.pdf#page=25): range/MAE results.
- [Phase 11 pp. 11–13](../phase-11/Technical_Report.pdf#page=11): paired depth contrast and aggregation.
- [AB01 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
