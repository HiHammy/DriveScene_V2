"""Isolated single-development-episode smoke for staged 9D scorer and 9E/F adapter."""
from pathlib import Path
import shutil
import phase9_D_transfer as D
import phase9_EFG_transfer as E
R=Path('/home/michael/DriveScene-phase9/results/v2/phase9_remaining_smoke')
R.mkdir(exist_ok=False,parents=True)
ep=sorted(p for p in (D.OUT/'development/predictions').iterdir() if p.is_dir() and (p/'manifest.json').exists())[0]
data=R/'data/development';data.mkdir(parents=True)
(data/ep.name).symlink_to(D.DATA/'development'/ep.name,target_is_directory=True)
pred=R/'9D/development/predictions';pred.mkdir(parents=True)
(pred/ep.name).symlink_to(ep,target_is_directory=True)
D.dump(pred/'progress.json',dict(status='PASS',episodes=1,frames=40,scope='isolated smoke, one already completed development episode'))
D.DATA=R/'data';D.OUT=R/'9D';D.evaluate_split('development')
E.DATA=D.DATA;E.BASE=R;E.O=R/'9E';E.F=R/'9F';E.G=R/'9G'
E.predict('development');E.score('development')
print('DEV SMOKE PASS',ep.name,flush=True)
