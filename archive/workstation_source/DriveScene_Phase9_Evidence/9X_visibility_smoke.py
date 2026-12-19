import sys
sys.path.insert(0,'/home/michael/DriveScene-phase9/src/v2')
import phase9_X_visibility_guard as g
g.preregister()
e=next(iter(sorted(g.DATA.iterdir())));R,fr,refs=g.source(e);T,d,sg,st,t,det,rf,ro=g.load(e,fr[0],refs);K=g.np.array(g.read(e/'input/calibration.json')['K'])
m=g.get_guards(st==2,d,K,T,det)
assert set(m)==set(g.NAMES) and all(z.shape==g.S.shape and z.dtype==bool for z in m.values())
assert not m['none'].any() and g.np.array_equal(m['combined'],m['clearance']|m['shadow'])
from export_phase3_candidate_interface import bev
assert callable(bev)
print('Pre-registration + development-only guard geometry smoke PASS')
