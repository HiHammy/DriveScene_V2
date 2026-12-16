"""Generate Phase6 test runners from already-audited upstream replay. No test inference here."""
from pathlib import Path
R=Path(__file__).resolve().parents[2];S=R/'src/v2'
t=(S/'cache_phase5_sealed_test.py').read_text().replace("O=V/'phase5_test_cache'","O=V/'phase6_test_cache'")
a=t.index("p5=json.loads(");b=t.index("\nfrozen=dict(",a)
t=t[:a]+"""p6=json.loads((C/'phase6_frozen_split.json').read_text());names=p6['test'];split['camera_channels']=['CAM_FRONT'];selection=json.loads((C/'phase6_frozen_test_selection.json').read_text())
assert args.cohort=='test' and selection['split_sha']==sha(C/'phase6_frozen_split.json')
assert [x['name'] for x in names]==selection['test_scenes']
assert selection['source_sha']['src/v2/cache_phase6_sealed_test.py']==sha(Path(__file__))"""+t[b:]
t=t.replace("split_sha=sha(C/'phase5_frozen_split.json')","split_sha=sha(C/'phase6_frozen_split.json')")
(S/'cache_phase6_sealed_test.py').write_text(t)
t=(S/'phase6_motion_development.py').read_text().replace("choices=['development'],default='development'","choices=['test'],default='test'").replace("'phase6_motion_development'","'phase6_motion_test'")
t=t.replace("names=protocol['development_scenes'];assert set(names).isdisjoint(protocol['train_scenes'])","selection=js(R/'configs/v2/phase6_frozen_test_selection.json');assert selection['source_sha']['src/v2/phase6_motion_test.py']==sha(Path(__file__));names=selection['test_scenes'];assert set(names).isdisjoint(protocol['train_scenes']+protocol['development_scenes'])")
t=t.replace("base=P/'results/v2/phase5_actor_development'/n;cache=K/n","base=R/'results/v2/phase6_actor_test'/n;cache=R/'results/v2/phase6_test_cache'/n")
t=t.replace("Phase6 development diagnostic only.","Phase6 sealed test; fixed estimators only.")
assert "phase6_actor_test" in t and "selection['test_scenes']" in t
(S/'phase6_motion_test.py').write_text(t)
t=(S/'phase6_gap_development.py').read_text().replace("P=Path('/home/michael/DriveScene-phase5/results/v2/phase5_actor_development')","P=V/'phase6_actor_test'").replace("K=Path('/home/michael/DriveScene-phase4/results/v2/phase4p_compact_cache')","K=V/'phase6_test_cache'").replace("O=V/'phase6_gap_development'","O=V/'phase6_gap_test'")
t=t.replace("names=[r['name'] for r in split['development']]","selection=js(R/'configs/v2/phase6_frozen_test_selection.json');assert selection['source_sha']['src/v2/phase6_gap_test.py']==sha(Path(__file__));names=selection['test_scenes']")
t=t.replace("Development diagnostic only, TTL2","Sealed test diagnostic, TTL2").replace("No test.","No post-test tuning.")
(S/'phase6_gap_test.py').write_text(t)
print('Prepared cache, velocity and gap runners; no test accessed.')
