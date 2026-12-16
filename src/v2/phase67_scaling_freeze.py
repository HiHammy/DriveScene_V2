"""Freeze all full-fit candidates and the confirmation protocol before new inference."""
from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[2];V=R/'results/v2';C=R/'configs/v2';A=V/'phase67_scaling_models'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def js(p):return json.loads(p.read_text())
p=C/'phase67_scaling_confirmation_selection.json';assert not p.exists()
assert not (V/'phase67_scaling_test_cache').exists()
q=js(A/'train_selection.json');protocol=js(C/'phase67_scaling_model_protocol.json');split=js(C/'phase67_scaling_split.json')
assert protocol['split_sha']==sha(C/'phase67_scaling_split.json')
assert [r['size'] for r in q['counts']]==[32,64,128,194]
assert q['counts'][-1]['logs']==12
for n,h in q['model_hashes'].items():assert sha(A/n)==h
for n,h in protocol['confirmation_source_sha'].items():assert sha(R/n)==h
p7=js(C/'phase7_frozen_test_selection.json')
f=dict(scope='Fresh 58-scene confirmation, all full-fit models frozen. No fit, no threshold changes. Original and scaled HGB, old LSTM/blend and scaled MLP/GRU/LSTM/direct/residual/blend evaluated; preselected trajectory candidate only for promotion gate. Original small-scale results immutable. No integration before review.',split_sha=protocol['split_sha'],test_scenes=[s['name'] for s in split['test']],source_sha=protocol['confirmation_source_sha'],model_hashes={n:h for n,h in q['model_hashes'].items() if '_194.' in n},training_selection_sha=sha(A/'train_selection.json'),model_protocol_sha=sha(C/'phase67_scaling_model_protocol.json'),velocity_qualified=q['velocity_qualified'],trajectory_qualified=q['trajectory_qualified'],trajectory_candidate=q['trajectory_candidate'],radial_proxy_sha=p7['radial_proxy_sha'])
assert len(f['model_hashes'])==6 and len(f['test_scenes'])==58
p.write_text(json.dumps(f,indent=2)+'\n')
# Stage compact training evidence and full-size model controls before confirmation.
B=R/'docs/V2/artifacts/phase67_scaling';B.mkdir(parents=True,exist_ok=True)
import shutil
for n in ['train_selection.json','learning_curve_velocity.csv','learning_curve_trajectory.csv','training_history.csv','sample_counts.csv','original32_parity.json']:shutil.copy2(A/n,B/n)
for n in f['model_hashes']:shutil.copy2(A/n,B/n);assert sha(B/n)==f['model_hashes'][n]
cmd=['git','-C',str(R)]
subprocess.run(cmd+['add','configs/v2/phase67_scaling_confirmation_selection.json','docs/V2/artifacts/phase67_scaling'],check=True)
subprocess.run(cmd+['add','-f',*[str((B/n).relative_to(R)) for n in f['model_hashes']]],check=True)
subprocess.run(cmd+['commit','-m','Freeze-expanded-models-and-confirmation-selection'],check=True);subprocess.run(cmd+['push','origin','phase7-work'],check=True)
print('CONFIRMATION SELECTION FROZEN',json.dumps(f),flush=True)
