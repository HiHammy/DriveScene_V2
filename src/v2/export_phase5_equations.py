from pathlib import Path
import json,csv,hashlib,shutil,subprocess
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/home/michael/DriveScene-phase5');V=R/'results/v2';O=V/'phase5_review_graphics';D=R/'docs/V2'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
eq=[
('01_projection',r'\mathbf{p}_c= z K^{-1}[u,v,1]^T','Backproject the measured image point; surface proxy, not centroid.'),
('02_global_transform',r'\mathbf{p}_g=R_{ge}(R_{ec}\mathbf{p}_c+\mathbf{t}_{ec})+\mathbf{t}_{ge}','Camera to ego to global with supplied dataset poses.'),
('03_ego_transform',r'\mathbf{p}_e=R_{ge}^{T}(\mathbf{p}_g-\mathbf{t}_{ge})','Current ego-relative representation; stationary global proxy.'),
('04_age',r'a_t=t-t_{\mathrm{last\ observed}}','Actual seconds, not frame count.'),
('05_ttl',r'\mathrm{emit}_t=\mathbb{1}[a_t\leq\tau]','Fixed lifetime for missing actors. Current observations are retained.'),
('06_covariance',r'P_{t|t-1}=P_{t-1}+q\Delta t I','Heuristic random-walk covariance proxy; not calibrated.'),
('07_kalman',r'K_t=P_{t|t-1}(P_{t|t-1}+R_t)^{-1}','Stationary smoothing candidate; rejected on development.'),
('08_update',r'\hat{x}_t=\hat{x}_{t|t-1}+K_t(z_t-\hat{x}_{t|t-1})','Rejected smoothing variant; not used by selected MLP.'),
('09_survival',r's=c\,e^{-a/1.5}(1-e^{-h})','Heuristic score; not existence probability.'),
('10_gate',r'p_{\theta}(x)=\sigma(f_{\theta}(x)),\quad \mathrm{keep}=\mathbb{1}[p_{\theta}(x)\geq0.2]','Selected learned relevance gate; threshold frozen on development.'),
('11_bce',r'\mathcal{L}=-w_+ y\log p-(1-y)\log(1-p)','Weighted binary cross-entropy on anchored labels only.'),
('12_retention',r'R=\frac{N_{\mathrm{supported,\ learned}}}{N_{\mathrm{supported,\ TTL2}}}','Relative supported emission retention.'),
('13_reduction',r'D=1-\frac{N_{\mathrm{unsupported,\ learned}}}{N_{\mathrm{unsupported,\ TTL2}}}','Annotation absent plus unanchored; not false-positive truth.'),
('14_extent_proxy',r'w_{\mathrm{proxy}}=\frac{(u_2-u_1)z}{f_x},\quad h_{\mathrm{proxy}}=\frac{(v_2-v_1)z}{f_y}','Image-plane span at predicted depth, not physical dimensions.')]
d=O/'equations';rows=[]
for key,tex,note in eq:
 fig=plt.figure(figsize=(8,1.05));fig.text(.5,.55,'$'+tex+'$',ha='center',va='center',fontsize=19);fig.savefig(d/(key+'.png'),dpi=200,bbox_inches='tight',pad_inches=.12,transparent=True);fig.savefig(d/(key+'.svg'),bbox_inches='tight',pad_inches=.12,transparent=True);plt.close(fig);rows.append(dict(id=key,latex=tex,description=note,png=key+'.png',svg=key+'.svg'))
with (d/'equation_index.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(d/'equations.tex').write_text('\n'.join('% '+note+'\n\\['+tex+'\\]' for _,tex,note in eq)+'\n')
q=json.loads((O/'summary.json').read_text());q['equations']=len(eq);(O/'summary.json').write_text(json.dumps(q,indent=2)+'\n')
# Source manifests and explicit review limitations.
(O/'README.md').write_text('''# Phase 5 review graphics

11 measured plots with CSV inputs; 14 equations; 9 curated measured stills and 3 measured MP4s (2 FPS playback). Original 75 held-out grid/camera stills and raw 1000 NPZs remain in the evidence archive. Curated videos use actual camera images and current observed 2D boxes, separate actor-point hypotheses, with +x up and +y left. Original pilot/test stills are preserved unchanged; their renderer did not flip the lateral axis. Curated graphics correct that display orientation, not underlying arrays or metrics.

The learned gate preserves frozen DS-A IDs, boxes and raw metric measurements. It is a front-view relevance classifier, not an existence-probability estimator, physical centroid, full actor footprint, reidentification solution, dense occupancy prediction or generative world model. Confidence intervals cross both point-estimate thresholds. No further test tuning.

Plots use saved comparison CSVs; equations are conceptual expressions used by the tested models, not empirical data. No presentation-ready PDF created yet; review before technical study guide.
''')
print('EQUATIONS COMPLETE',len(eq))
