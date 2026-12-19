import json
from pathlib import Path
p=Path("results/v2/phase3_expanded_mini_diagnostic/summary.json")
s=json.loads(p.read_text())
def compact(v):
    return {k:round(v[k]["mean"],5) if v[k] else None for k in ("free_recall","false_free","occupied_recall","false_occupied","free_known_precision","occupied_known_precision")}
for name,v in s["per_scene"].items():print("SCENE",name,v["frames"],compact(v))
for name,v in s["per_range"].items():print("RANGE",name,compact(v),"known",v["reference_free"],v["reference_occupied"])
for name,v in s["cohorts"]["all"].items():print("VARIANT",name,compact(v))
v=s["cohorts"]["all"]["surface_1"];print("COUNTS", {k:v[k] for k in ("reference_free","reference_occupied","reference_unknown","predicted_occupied","predicted_occupied_unknown")});print("MICRO",v["micro"])
