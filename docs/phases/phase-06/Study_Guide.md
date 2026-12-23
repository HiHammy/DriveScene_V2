# Phase 06 study guide — Causal velocity, closing rate and learned estimation

**Target study time: 20 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (2 min)

Know how to estimate velocity from intermittent metric measurements, why differencing amplifies position noise, how ego/world/relative frames affect closing rate, and how a learned velocity estimator differs from a trajectory forecast.

## Classical estimation (6 min)

Velocity is the derivative of position in a defined reference frame, $\mathbf v=d\mathbf p/dt$. For two genuine metric samples,

$$\hat{\mathbf v}_{FD}=(\mathbf p_t-\mathbf p_{t-\Delta})/\Delta.$$

Position noise dominates short differences. If independent scalar position errors have variance $\sigma_p^2$, finite-difference velocity noise variance is approximately $2\sigma_p^2/\Delta^2$. Correlated errors invalidate that simple independence model, but the amplification intuition remains. With 0.2 m independent standard deviation and $\Delta=0.1$ s, velocity noise standard deviation is about 2.83 m/s; at 0.5 s, 0.57 m/s. Longer windows reduce noise but introduce lag if motion changes.

A weighted least squares line fit to historical positions uses $\min_{a,b}\sum_i w_i\|p_i-a-b(t_i-t_0)\|^2$; slope $b$ is velocity. Weights can reflect measurement validity or age. Kalman filtering instead propagates a state and covariance through time (Phase 4), then updates from genuine observations. Smoothing offline using future data is not causal at inference; a causal estimator may only use measurements available at or before the anchor.

An ego-frame derivative is not automatically a world velocity. If $\mathbf p_w=R(t)\mathbf p_e+\mathbf t(t)$, differentiating includes rotation, ego translation and actor relative motion. A moving camera makes a stationary world object appear to move. Use aligned reference frames and actual timestamps.

**Closing rate:** for relative position $\mathbf r$ and relative velocity $\mathbf v_{rel}$,

$$\dot d=\frac{\mathbf r^\top\mathbf v_{rel}}{\|\mathbf r\|},\quad c=-\dot d.$$

Positive $c$ means decreasing separation under this sign convention. For $\mathbf r=(20,0)$ m and $\mathbf v_{rel}=(-5,2)$ m/s, closing rate is +5 m/s, while relative speed is $\sqrt{29}\approx5.39$ m/s. Radial closing is not vector magnitude. Do not compute time-to-collision simply from closing unless path/geometry assumptions are appropriate.

## Learned estimator and evidence (6 min)

Histogram Gradient Boosting (HGB) builds an ensemble of decision trees sequentially, each fitting residual-related information to improve an objective. Histogram binning speeds split evaluation. A model consumes causal historical features (e.g., temporal geometry/motion descriptors and valid history), learns against reference velocity, and outputs a velocity vector or components. The actual feature set, target construction and splits are specified by the research report. The algorithm is not a recurrent trajectory generator; it estimates a velocity at the anchor.

Controls matter: zero velocity, finite differences, and Kalman velocity can be strong in different regimes; a learned candidate must be evaluated on equal eligible windows and common references. Use grouped scene/log splits. A large number of points from a small recording cohort does not equal many independent assets.

Metrics:

$$e_v=\|\hat{\mathbf v}-\mathbf v^*\|_2,\qquad e_c=|\hat c-c^*|.$$

Vector MAE here means mean vector norm error, not separate coordinate-wise MAE. Closing error is scalar. A stationary subgroup is essential: a model predicting small movement on stationary objects can inflate false motion. For moving actors, constantly predicting zero also fails. The gate should examine moving and stationary regimes.

**Example:** true relative velocity $(-4,1)$ m/s; estimate $(-3,3)$ gives $\sqrt{1^2+2^2}=\sqrt5=2.236$ m/s vector error. If relative direction is $(1,0)$, true closing=4, estimated closing=3, scalar closing error=1. A good radial closing estimate need not be a good lateral velocity estimate.

## Findings and scaling (3 min)

AB05 common historical actor windows: CV-KF vector error 2.317 m/s → HGB 1.574 m/s on 1,951 supported windows, five logs. In the expanded Phase 6 confirmation (194 training scenes in the scale-up; different frozen confirmation support), HGB vector/closing MAE **1.0758/0.9736 m/s**, zero **1.5108/1.3821 m/s**. Do not combine those values as one experiment: AB05 and the scale-up have different cohorts.

HGB was provisionally retained as a research velocity estimator; Phase 7 uses that velocity in a simple kinematic extrapolation. A velocity result does not prove a full future path; acceleration, turns and interaction remain. A physical localization bias can still dominate future absolute position error. The 116-page canonical Phase 6 PDF includes the scaling addendum, so use it rather than the earlier 89-page version.

## Retrieval practice (3 min)

1. Why does velocity noise grow as the sample interval shrinks?
2. If a stationary world object moves in the camera frame, what could cause that motion?
3. For $\mathbf r=(0,10)$ m and $\mathbf v_{rel}=(3,-2)$ m/s, calculate $c$.
4. Explain why a future-aware smoother cannot be used as a causal runtime estimator.
5. What is the difference between HGB velocity estimation and CV-HGB forecasting?
6. Why must we compare moving and stationary subgroups?

### Answers

1. Position differences are divided by time; noise variance scales with inverse interval squared for independent noise.
2. Ego translation/rotation, depth or measurement error; image-space movement alone is not world motion.
3. $c=-(0\cdot3+10\cdot(-2))/10=2$ m/s.
4. It accesses observations unavailable at the inference anchor, creating leakage.
5. HGB estimates velocity; CV-HGB extrapolates an anchor using constant velocity for future positions.
6. Zero predictions may do well on stationary targets, while a learned estimator can hallucinate movement; overall mixtures can hide these effects.

### Evidence navigation

- [Report pp. 12–21](Technical_Report.pdf#page=12): vector/closing definitions, zero and Kalman controls.
- [Report pp. 39–47](Technical_Report.pdf#page=39): velocity features and HGB.
- [Report pp. 90–95](Technical_Report.pdf#page=90): expanded training/confirmation.
- [Report pp. 104–116](Technical_Report.pdf#page=104): scaling results/closeout.
- [Phase 11 pp. 18–19](../phase-11/Technical_Report.pdf#page=18): matched velocity ablation.
- [AB05 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
