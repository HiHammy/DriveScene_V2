"""Portable replay of recorded AB08 fractions; no model inference or private data."""
import csv, pathlib, math
root=pathlib.Path(__file__).resolve().parents[1]
p=root/"docs/phases/phase-11/evidence/selected_controlled_ablation_register.csv"
with p.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
r=next(x for x in rows if x["ablation_id"]=="AB08" and x["metric"]=="false_free")
b=float(r["baseline_value"]);c=float(r["candidate_value"]);delta=float(r["delta_candidate_minus_baseline"])
assert math.isclose(c-b,delta,abs_tol=1e-12)
assert math.isclose(b,0.1813246866802681,abs_tol=1e-12)
assert math.isclose(c,0.1055085980763625,abs_tol=1e-12)
assert c>0.02
print(f"AB08 false-FREE: {100*b:.4f}% -> {100*c:.4f}%; {100*(c-b):+.4f} pp")
print("Acceptance <=2.00%: FAIL (research promotion rejected)")
print("PASS: archived summary arithmetic reproduced; not an independent rerun.")
