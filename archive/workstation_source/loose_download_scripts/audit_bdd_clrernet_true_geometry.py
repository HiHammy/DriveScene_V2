#!/usr/bin/env python3
"""Audit BDD -> CLRerNet row compatibility using decoded BDD path geometry.

This is stricter than the earlier y-span audit:
- preserves BDD C/L semantics;
- decodes the visible path first;
- performs NO bottom extrapolation;
- counts unique in-image row intersections;
- checks contiguous runs and ambiguous multi-x rows;
- excludes the sealed holdout.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from bdd_lane_geometry import (
    contiguous_runs,
    densify_bdd_poly2d,
    fixed_rows,
    sample_rows,
    scale_xy,
    y_direction_changes,
)


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"

MODEL_W = 800.0
MODEL_H = 320.0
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


def main():
    with MANIFEST.open(newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["split"] in {"train", "dev"}
        ]

    grids = {n: fixed_rows(n, MODEL_H) for n in GRID_SIZES}

    total_lanes = 0
    decoded_lanes = 0
    decode_failures = 0
    image_count = 0

    contains_c = 0
    y_nonmonotonic = 0
    true_y_spans = []
    path_patterns = Counter()
    styles = Counter()

    coverage = {n: Counter() for n in GRID_SIZES}
    coverage_by_style = {
        n: defaultdict(Counter)
        for n in GRID_SIZES
    }
    ambiguous_lanes = {n: 0 for n in GRID_SIZES}
    gapped_lanes = {n: 0 for n in GRID_SIZES}
    max_run_lengths = {n: [] for n in GRID_SIZES}

    for row in rows:
        label_path = resolve(row["label_path"])

        with label_path.open() as handle:
            data = json.load(handle)

        image_count += 1

        # Frozen BDD100K lane split uses 1280x720 source images.
        sx = MODEL_W / 1280.0
        sy = MODEL_H / 720.0

        for obj in get_objects(data):
            if not is_painted_parallel_lane(obj):
                continue

            poly2d = obj.get("poly2d", [])
            if len(poly2d) < 2:
                continue

            total_lanes += 1

            pattern = "".join(
                str(point[2]) if len(point) >= 3 else "?"
                for point in poly2d
            )
            path_patterns[pattern] += 1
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
            decoded_lanes += 1

            true_y_spans.append(
                float(dense[:, 1].max() - dense[:, 1].min())
            )

            if y_direction_changes(dense) > 0:
                y_nonmonotonic += 1

            for n, sample_ys in grids.items():
                sampled = sample_rows(dense, sample_ys)

                ambiguous_rows = [
                    sample.row_index
                    for sample in sampled
                    if len(sample.xs) > 1
                ]

                valid_indices = [
                    sample.row_index
                    for sample in sampled
                    if (
                        len(sample.xs) == 1
                        and 0.0 <= sample.xs[0] < MODEL_W
                    )
                ]

                runs = contiguous_runs(valid_indices)
                longest_run = max((len(run) for run in runs), default=0)

                coverage[n][bucket(longest_run)] += 1
                coverage_by_style[n][style][bucket(longest_run)] += 1
                max_run_lengths[n].append(longest_run)

                if ambiguous_rows:
                    ambiguous_lanes[n] += 1
                if len(runs) > 1:
                    gapped_lanes[n] += 1

    print("=" * 88)
    print("BDD -> CLRerNet TRUE-PATH row coverage audit")
    print("=" * 88)
    print(f"Images audited:                 {image_count:,}")
    print("Splits:                         train + dev")
    print("Sealed holdout access:          NONE")
    print(f"Painted parallel markings:      {total_lanes:,}")
    print(f"Decoded markings:               {decoded_lanes:,}")
    print(f"Decode failures:                {decode_failures:,}")
    print(
        f"Contains C control semantics:   {contains_c:,} "
        f"({100.0 * contains_c / max(total_lanes, 1):.2f}%)"
    )
    print(
        f"Non-monotonic decoded y paths:  {y_nonmonotonic:,} "
        f"({100.0 * y_nonmonotonic / max(decoded_lanes, 1):.3f}%)"
    )
    print()

    print("Decoded visible-path vertical span @320h:")
    print(f"  p10:    {percentile(true_y_spans, 10):.2f} px")
    print(f"  p25:    {percentile(true_y_spans, 25):.2f} px")
    print(f"  median: {percentile(true_y_spans, 50):.2f} px")
    print(f"  p75:    {percentile(true_y_spans, 75):.2f} px")
    print()

    denominator = max(decoded_lanes, 1)

    for n in GRID_SIZES:
        c = coverage[n]
        zero = c["0_rows"]
        one = c["1_row"]
        two = c["2plus_rows"]

        print(f"{n} fixed rows — longest contiguous valid in-image run:")
        print(f"  0 rows:      {zero:6,d} ({100.0 * zero / denominator:6.2f}%)")
        print(f"  1 row:       {one:6,d} ({100.0 * one / denominator:6.2f}%)")
        print(f"  >=2 rows:    {two:6,d} ({100.0 * two / denominator:6.2f}%)")
        print(
            f"  ambiguous:   {ambiguous_lanes[n]:6,d} "
            f"({100.0 * ambiguous_lanes[n] / denominator:6.3f}%)"
        )
        print(
            f"  >1 run/gap:  {gapped_lanes[n]:6,d} "
            f"({100.0 * gapped_lanes[n] / denominator:6.3f}%)"
        )
        print(
            f"  median longest run: "
            f"{percentile(max_run_lengths[n], 50):.1f} rows"
        )
        print()

    print("Style breakdown at stock 72 rows:")
    for style, count in styles.most_common():
        c = coverage_by_style[72][style]
        packable = c["2plus_rows"]
        print(
            f"  {style:12s} total={count:6,d}  "
            f">=2 contiguous={packable:6,d} "
            f"({100.0 * packable / max(count, 1):6.2f}%)"
        )

    print()
    print("Top path patterns:")
    for pattern, count in path_patterns.most_common(20):
        print(
            f"  {pattern:20s} {count:7,d} "
            f"({100.0 * count / max(total_lanes, 1):6.2f}%)"
        )

    print()
    print("=" * 88)
    print(
        "Interpretation: stock-72 counts as packable only when the decoded "
        "visible BDD path supplies at least two contiguous, unique, in-image "
        "row samples without invented continuation."
    )
    print("=" * 88)


if __name__ == "__main__":
    main()
