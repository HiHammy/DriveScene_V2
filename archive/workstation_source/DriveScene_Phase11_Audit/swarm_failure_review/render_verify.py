"""Create summary figures and independently check output completeness."""
from pathlib import Path
import csv,json,hashlib,collections
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=Path(__file__).parent
def rows(n):return list(csv.DictReader((O/n).open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
case=rows('case_assessments.csv');assert len(case)==len({r['review_id'] for r in case})==38
assert collections.Counter(int(r['phase']) for r in case)=={3:6,4:12,5:2,6:6,7:6,8:6}
p3=rows('phase3_grid_causal_diagnostic.csv');p6=rows('phase6_velocity_outlier_cases.csv');p7=[r for r in rows('phase7_oracle_anchor_cases.csv') if r['method']=='cv_hgb'];p8=rows('phase8_region_miss_cases.csv')
fig,ax=plt.subplots(2,2,figsize=(14,9));ax=ax.ravel()
names=[r['scene'].split('-')[1] for r in p3];x=np.arange(6);w=.35
for i,(name,n,d) in enumerate([('Baseline','baseline_false_free','reference_occupied'),('Repeated FREE','false_free_with_repeat','reference_occupied')]):
 ax[0].bar(x+(i-.5)*w,[100*float(r[n])/float(r[d]) for r in p3],w,label=name)
ax[0].set_xticks(x,names);ax[0].set_ylabel('False FREE on occupied support (%)');ax[0].set_title('Phase 3: exact saved mask intervention');ax[0].legend()
ax[1].scatter([float(r['reference_speed_mps']) for r in p6],[float(r['predicted_speed_mps']) for r in p6],color='#b45309')
ax[1].plot([0,17],[0,17],color='gray',ls='--',label='Perfect speed magnitude')
for r in p6:ax[1].annotate(r['scene'].split('-')[1],(float(r['reference_speed_mps']),float(r['predicted_speed_mps'])),xytext=(3,4),textcoords='offset points',fontsize=8)
ax[1].set(xlabel='Reference center speed (m/s)',ylabel='HGB speed magnitude (m/s)',title='Phase 6: severe selected velocity cases');ax[1].legend(loc='upper left')
for i,(name,k) in enumerate([('Absolute ADE','absolute_ade_m'),('Oracle-anchor ADE','oracle_anchor_ade_m')]):ax[2].bar(x+(i-.5)*w,[float(r[k]) for r in p7],w,label=name)
ax[2].set_xticks(x,[r['scene'].split('-')[1] for r in p7]);ax[2].set_ylabel('3-second forecast ADE (m)');ax[2].set_title('Phase 7: fixed forecast motion, translated anchor');ax[2].legend()
ms=['fixed_circle','fixed_propagated_ellipse','conditioned_propagated_ellipse']
for m in ms:
 rr=[r for r in p8 if r['method']==m];ax[3].plot(x,[float(r['max_normalized_radius']) for r in rr],marker='o',label=m.replace('_',' '))
ax[3].axhline(1,color='gray',ls='--');ax[3].set_xticks(x,[r['scene'].split('-')[1] for r in p8 if r['method']==ms[0]]);ax[3].set_ylabel('Peak normalized radius (>1 means miss)');ax[3].set_title('Phase 8: same center, different frozen region geometry');ax[3].legend(fontsize=8)
fig.suptitle('DriveScene V2 | Phase 11 targeted numerical failure diagnostics\nSelected examples, not prevalence or deployable performance',fontsize=14);fig.tight_layout(rect=(0,0,1,.94));fig.savefig(O/'targeted_failure_diagnostics.png',dpi=160);plt.close(fig)
# Output-only integrity manifest. Source files and archived visual hashes remain independently recorded in input_provenance.csv.
from PIL import Image
with Image.open(O/'targeted_failure_diagnostics.png') as im:
 size=im.size;im.verify()
csvs=[p for p in sorted(O.glob('*.csv'))]
for p in csvs:
 a=list(csv.DictReader(p.open()));assert a and all(len(r)==len(a[0]) for r in a),p
s=json.loads((O/'summary.json').read_text());assert s['shortlist_cases']==38 and s['verified_visual_hashes']==24
record={'status':'PASS_OUTPUT_SCHEMA_AND_FILE_INTEGRITY','case_rows':38,'output_csv_files':len(csvs),'figure_size_px':size,'scope':'File integrity and numerical output review; not human pixel-level causal review.'}
(O/'verification.json').write_text(json.dumps(record,indent=2)+'\n')
print(record)
