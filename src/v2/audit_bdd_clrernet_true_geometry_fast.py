#!/usr/bin/env python3
"""Fast audit of BDD -> CLRerNet row compatibility using decoded BDD path geometry.

Same design question as audit_bdd_clrernet_true_geometry.py, but avoids the
very slow per-row/per-segment Python loops. Monotonic decoded paths use
vectorized interpolation. Rare non-monotonic paths are counted separately
rather than silently forced into CLRerNet's single-valued x(y) assumption.

No model is loaded. Train + dev only. Sealed holdout is skipped.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from bdd_lane_geometry import densify_bdd_poly2d, fixed_rows, scale_xy


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"

MODEL_W = 800.0
MODEL_H = 320.0
SOURCE_W = 1280.0
SOURCE_H = 720.0
GRID_SIZES = (72, 144, 288)


def resolve(path_text):
    path = Path(path_text)
    return path if path.is_absolute() else ROOT / path


def get_objects(data):
    frames = data.get("frames", [])
    if frames:
        return frames[0].get("objects", [])
    return data.get("objects", [])


def is_painted_parallel_lane(obj):
    category = obj.get("category", "")
    attrs = obj.get("attributes", {})
    return (
        category.startswith("lane/")
        and category not in {"lane/crosswalk", "lane/road curb"}
        and attrs.get("direction") == "parallel"
    )


def percentile(values, q):
    if not values:
        return float("nan")
    return float(np.percentile(np.asarray(values, dtype=np.float64), q))


def bucket(n):
    if n == 0:
        return "0_rows"
    if n == 1:
        return "1_row"
    return "2plus_rows"


def monotonic_direction(y, tol=1e-7):
    """Return +1 increasing, -1 decreasing, 0 non-monotonic/degenerate."""
    dy = np.diff(y)
    dy = dy[np.abs(dy) > tol]
    if len(dy) == 0:
        return 0
    if np.all(dy > 0):
        return 1
    if np.all(dy < 0):
        return -1
    return 0


def longest_contiguous_true_run(mask):
    """Length of longest contiguous True run in a 1-D bool array."""
    idx = np.flatnonzero(mask)
    if len(idx) == 0:
        return 0, 0

    breaks = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[0, breaks + 1]
    ends = np.r_[breaks, len(idx) - 1]
    lengths = ends - starts + 1
    return int(lengths.max()), int(len(lengths))


def sample_monotonic_path(dense, sample_ys):
    """Return one x per in-domain sample row for a monotonic x(y) path."""
    x = dense[:, 0].astype(np.float64)
    y = dense[:, 1].astype(np.float64)

    direction = monotonic_direction(y)
    if direction == 0:
        return None

    if direction < 0:
        x = x[::-1]
        y = y[::-1]

    # np.interp expects increasing xp. Densification can create numerically
    # repeated y values, so collapse duplicates conservatively.
    keep = np.r_[True, np.diff(y) > 1e-9]
    y = y[keep]
    x = x[keep]

    if len(y) < 2:
        return None

    in_domain = (sample_ys >= y[0]) & (sample_ys <= y[-1])
    xs = np.full(sample_ys.shape, np.nan, dtype=np.float64)

    if np.any(in_domain):
        xs[in_domain] = np.interp(sample_ys[in_domain], y, x)

    return xs


def main():
    with MANIFEST.open(newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["split"] in {"train", "dev"}
        ]

    grids = {n: fixed_rows(n, MODEL_H) for n in GRID_SIZES}

    coverage = {n: Counter() for n in GRID_SIZES}
    coverage_by_style = {n: defaultdict(Counter) for n in GRID_SIZES}
    multi_run = {n: 0 for n in GRID_SIZES}
    run_lengths = {n: [] for n in GRID_SIZES}

    total = 0
    decoded = 0
    decode_failures = 0
    nonmonotonic = 0
    contains_c = 0
    spans = []
    patterns = Counter()
    styles = Counter()

    sx = MODEL_W / SOURCE_W
    sy = MODEL_H / SOURCE_H

    print("Fast BDD true-geometry audit")
    print(f"Images to scan: {len(rows):,}")
    print("Progress prints every 500 images.")
    print()

    for image_i, row in enumerate(rows, start=1):
        with resolve(row["label_path"]).open() as handle:
            data = json.load(handle)

        for obj in get_objects(data):
            if not is_painted_parallel_lane(obj):
                continue

            poly2d = obj.get("poly2d", [])
            if len(poly2d) < 2:
                continue

            total += 1

            pattern = "".join(
                str(p[2]) if len(p) >= 3 else "?"
                for p in poly2d
            )
            patterns[pattern] += 1
            contains_c += int("C" in pattern)

            style = obj.get("attributes", {}).get("style", "unknown")
            styles[style] += 1

            try:
                dense = densify_bdd_poly2d(poly2d)
            except Exception:
                decode_failures += 1
                continue

            if len(dense) < 2:
                decode_failures += 1
                continue

            dense = scale_xy(dense, sx=sx, sy=sy)
            decoded += 1
            spans.append(float(np.ptp(dense[:, 1])))

            if monotonic_direction(dense[:, 1]) == 0:
                nonmonotonic += 1
                # Do not force an ambiguous x(y) lane into CLRerNet.
                for n in GRID_SIZES:
                    coverage[n]["nonmonotonic"] += 1
                continue

            for n, sample_ys in grids.items():
                xs = sample_monotonic_path(dense, sample_ys)

                if xs is None:
                    coverage[n]["nonmonotonic"] += 1
                    continue

                valid = np.isfinite(xs) & (xs >= 0.0) & (xs < MODEL_W)
                longest, n_runs = longest_contiguous_true_run(valid)

                coverage[n][bucket(longest)] += 1
                coverage_by_style[n][style][bucket(longest)] += 1
                run_lengths[n].append(longest)

                if n_runs > 1:
                    multi_run[n] += 1

        if image_i % 500 == 0 or image_i == len(rows):
            print(
                f"Processed {image_i:,}/{len(rows):,} images | "
                f"{total:,} markings"
            )

    print()
    print("=" * 84)
    print("BDD -> CLRerNet TRUE-PATH ROW COVERAGE — FAST AUDIT")
    print("=" * 84)
    print(f"Images audited:               {len(rows):,}")
    print("Splits:                       train + dev")
    print("Sealed holdout access:        NONE")
    print(f"Painted parallel markings:    {total:,}")
    print(f"Decoded markings:             {decoded:,}")
    print(f"Decode failures:              {decode_failures:,}")
    print(
        f"Contains C semantics:         {contains_c:,} "
        f"({100.0*contains_c/max(total,1):.2f}%)"
    )
    print(
        f"Non-monotonic decoded y:      {nonmonotonic:,} "
        f"({100.0*nonmonotonic/max(decoded,1):.3f}%)"
    )
    print()

    print("Decoded visible-path vertical span @320h:")
    print(f"  p10:    {percentile(spans, 10):.2f} px")
    print(f"  p25:    {percentile(spans, 25):.2f} px")
    print(f"  median: {percentile(spans, 50):.2f} px")
    print(f"  p75:    {percentile(spans, 75):.2f} px")
    print()

    monotonic_den = max(decoded - nonmonotonic, 1)

    for n in GRID_SIZES:
        c = coverage[n]
        print(f"{n} fixed rows — monotonic decoded paths:")
        for label, key in [
            ("0 rows", "0_rows"),
            ("1 row ", "1_row"),
            (">=2 rows", "2plus_rows"),
        ]:
            value = c[key]
            print(
                f"  {label}: {value:6,d} "
                f"({100.0*value/monotonic_den:6.2f}%)"
            )
        print(
            f"  >1 valid run/gap: {multi_run[n]:6,d} "
            f"({100.0*multi_run[n]/monotonic_den:6.3f}%)"
        )
        print(
            f"  median longest run: "
            f"{percentile(run_lengths[n], 50):.1f} rows"
        )
        print()

    print("Style breakdown at stock 72 rows:")
    for style, count in styles.most_common():
        c = coverage_by_style[72][style]
        packable = c["2plus_rows"]
        # Denominator includes rare non-monotonic instances of that style,
        # making this percentage slightly conservative.
        print(
            f"  {style:12s} total={count:6,d} "
            f">=2 contiguous={packable:6,d} "
            f"({100.0*packable/max(count,1):6.2f}%)"
        )

    print()
    print("Top path patterns:")
    for pattern, count in patterns.most_common(20):
        print(
            f"  {pattern:20s} {count:7,d} "
            f"({100.0*count/max(total,1):6.2f}%)"
        )

    print()
    print("=" * 84)
    print(
        "Decision use: if non-monotonic/gapped paths are rare and stock 72 "
        "still gives >=2 genuine contiguous rows to the large majority of "
        "markings, keep 72 rows and fix the BDD target adapter rather than "
        "changing CLRerNet row resolution."
    )
    print("=" * 84)


if __name__ == "__main__":
    main()
