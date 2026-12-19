from pathlib import Path
import csv,itertools
p=Path(__file__).resolve().parent
def longest(xs):
    return max((sum(1 for _ in g) for k,g in itertools.groupby(xs) if k),default=0)
for f in sorted(p.glob('*_states.csv')):
    rows=list(csv.DictReader(f.open()))
    b=[r['baseline_accept']=='1' for r in rows]
    o=[r['temporal_state'] in ('RAW','GUIDED') for r in rows]
    h=[r['temporal_state']=='HELD' for r in rows]
    v=[x or y for x,y in zip(o,h)]
    print(f.stem, 'frames',len(rows),'fresh_recovery',sum(x and not y for x,y in zip(o,b)),
          'baseline_accept_suppressed',sum(y and not x for x,y in zip(o,b)),
          'longest_no_baseline',longest([not x for x in b]),
          'longest_no_fresh',longest([not x for x in o]),
          'longest_no_display',longest([not x for x in v]),
          'baseline_display_transitions',sum(x!=y for x,y in zip(b,b[1:])),
          'temporal_display_transitions',sum(x!=y for x,y in zip(v,v[1:])))
