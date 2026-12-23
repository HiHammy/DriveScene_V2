# Phase 07 study guide — Causal trajectory forecasting

**Target study time: 25 minutes**, including worked calculations and retrieval practice. Times are estimates, not a deadline; use the PDF pages to investigate unfamiliar concepts. Worked examples are illustrative unless explicitly labeled actual archived results. Try the questions before looking at the answer key.

**Actor:** A road user represented by the perception system, such as another vehicle, a cyclist or a pedestrian. This is not the actor (policy) in reinforcement learning.

## Study objective (3 min)

Learn how a causal history becomes a future trajectory, compare a kinematic forecast with learned recurrent models, calculate ADE/FDE and distinguish absolute position error from displacement error. This lesson depends on Phase 4 tracking, Phase 5 genuine/history flags and Phase 6 velocity.

At prediction time $t_0$, the input contains observations no later than $t_0$. The labels are future reference positions at $t_0+\tau_k$, available only for evaluation/training. The output is a predicted sequence, not actions or a steering plan.

## Algorithms (7 min)

**Hold** assumes the object remains at its current anchor: $\hat{\mathbf p}(t_0+\tau)=\hat{\mathbf p}_0$. It is an important control for stationary/slow actors.

**Constant velocity (CV):**

$$\hat{\mathbf p}_k=\hat{\mathbf p}_0+\tau_k\hat{\mathbf v}_0.$$

CV-KF uses a Kalman velocity; CV-HGB substitutes the Phase 6 learned velocity while leaving the extrapolation form unchanged. A matched comparison isolates the velocity-input change more directly than replacing the entire architecture. Constant acceleration adds $\tfrac12\tau^2 \hat{\mathbf a}_0$; acceleration inferred from noisy samples can be unstable, especially at longer horizons.

**LSTM** (long short-term memory): a recurrent neural network learns features over a historical sequence. In simplified notation,

$$i_t=\sigma(W_i[x_t,h_{t-1}]+b_i),\quad
f_t=\sigma(W_f[x_t,h_{t-1}]+b_f),$$
$$\tilde c_t=\tanh(W_c[x_t,h_{t-1}]+b_c),\quad
c_t=f_t\odot c_{t-1}+i_t\odot\tilde c_t,$$
$$o_t=\sigma(W_o[x_t,h_{t-1}]+b_o),\quad h_t=o_t\odot\tanh(c_t).$$

The forget gate controls carry; input gate controls new information; output gate controls exposed memory. A prediction decoder uses history representation to predict future coordinates/displacements. This is LSTM background; consult the source/report for the exact feature vector and output head. GRU is a related gated model. Sequence modeling can capture nonconstant motion but creates additional data, training, and generalization requirements.

A blend might combine a kinematic and learned predictor by a frozen selection rule. A test-set improvement after inspecting multiple settings is not evidence for a predeclared deployment gate. Training, development selection, confirmation and sealed test have distinct roles; prior log exposure restricts independence.

## Metrics and math (8 min)

For $H$ future timestamps, actual positions $\mathbf p_k^*$:

$$\mathrm{ADE}=\frac1H\sum_{k=1}^H\|\hat{\mathbf p}_k-\mathbf p_k^*\|_2,\quad
\mathrm{FDE}=\|\hat{\mathbf p}_H-\mathbf p_H^*\|_2.$$

Absolute metrics include localization at the anchor. Define each method's relative displacement
$\hat{\mathbf s}_k=\hat{\mathbf p}_k-\hat{\mathbf p}_0$ and
$\mathbf s^*_k=\mathbf p^*_k-\mathbf p^*_0$.
Then displacement ADE/FDE use $\|\hat{\mathbf s}_k-\mathbf s^*_k\|$ instead. Absolute and displacement metrics answer different questions; neither should silently replace the other.

Let anchor error $\mathbf a=\hat{\mathbf p}_0-\mathbf p_0^*$, displacement error $\mathbf d_k=\hat{\mathbf s}_k-\mathbf s_k^*$.
Then

$$\mathbf e_k=\mathbf a+\mathbf d_k,$$
$$\|\mathbf e_k\|^2=\|\mathbf a\|^2+\|\mathbf d_k\|^2+2\mathbf a^\top\mathbf d_k.$$

Errors can reinforce or cancel. It is incorrect to subtract displacement ADE from absolute ADE and call that localization error; the metric averages *norms*, not additive vectors. The identity holds for squared vector errors and supports the Phase 11 decomposition.

**Worked example:** true anchor is (0,0), true positions at 1,2,3 seconds are (2,0),(4,0),(6,0). Predicted anchor is (1,0). Candidate A correctly predicts 2 m/s, so forecasts are (3,0),(5,0),(7,0): absolute ADE=1 m/FDE=1 m, displacement ADE=0/FDE=0. Candidate B predicts 1.5 m/s: positions (2.5,0),(4,0),(5.5,0), absolute errors 0.5,0,0.5 → ADE=0.333 m, FDE=0.5 m. But displacement errors 0.5,1,1.5 → ADE=1 m, FDE=1.5 m. B looks better absolutely because it partially cancels initial bias, although A learned the correct motion.

**Reference validity:** use identical window/timestamp keys and require matching target support. Do not code absent labels as zero error. A model surviving fewer difficult windows may look better conditionally while reducing coverage. Report eligible window count, subgroup support and both error families.

## What DriveScene established (4 min)

Phase 11 AB06 compared the same CV extrapolator with KF versus HGB velocity on the expanded 3,370-window confirmation cohort (seven logs). Three-second displacement ADE **4.162 → 1.629 m**; paired exploratory log bootstrap difference about −2.53 m, interval −3.53 to −1.25 m. This supports HGB's contribution to motion estimation on the matched support.

On the separate 25-scene sealed diagnostic test (1,642 eligible windows), 3 s displacement FDE was **4.999 m CV-HGB**, **4.977 m LSTM**, and **4.907 m blend**. Some learned point estimates were favorable, but the frozen displacement gates did not pass and paired intervals spanned zero for these learned-vs-CV-HGB differences. Retain CV-HGB provisionally; no globally validated learned trajectory model promoted. Report the original and scaling investigations separately.

**Architecture consequence:** improving anchor localization and improving future dynamics are different opportunities. A perfect learned velocity estimator cannot undo a biased starting position. Conversely, an accurate current location cannot guarantee future maneuvers.

## Retrieval practice (3 min)

1. Why does a stationary hold baseline matter?
2. Write CV for an object at (10,2) m moving (3,−1) m/s at 2 s.
3. For errors 1,3,2 m, what are ADE and FDE?
4. Why did the worse motion model in our worked example win absolute FDE?
5. What is leakage if a forecast feature is derived from a future camera frame?
6. A learned model improves absolute FDE by 2% but fails displacement acceptance. Should you automatically promote it?

### Answer key

1. A large stationary cohort can reward simple predictions; compare moving regimes too.
2. (16,0) m.
3. ADE=2 m; FDE=2 m.
4. Its velocity bias opposed the anchor bias, reducing their vector sum.
5. The information isn't available at the prediction anchor; it makes offline performance artificially favorable.
6. No. Apply the predeclared multi-metric gate and uncertainty/support constraints; an isolated favorable point metric does not override it.

### Evidence navigation

- [Report pp. 9–17](Technical_Report.pdf#page=9): anchor, displacement, ADE and FDE.
- [Report pp. 26–39](Technical_Report.pdf#page=26): recurrent and CV models, metric comparisons.
- [Report pp. 48–54](Technical_Report.pdf#page=48): confirmation and learned comparison.
- [Report pp. 57–77](Technical_Report.pdf#page=57): localization/trajectory case comparisons and scope.
- [Phase 11 pp. 19–21](../phase-11/Technical_Report.pdf#page=19): matched forecast comparison.
- [Phase 11 pp. 41–43](../phase-11/Technical_Report.pdf#page=41): exact squared-error identity and cancellation.
- [AB06 register](../phase-11/evidence/selected_controlled_ablation_register.csv).
