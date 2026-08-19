#!/usr/bin/env python3
"""Audit whether raw BDD lane-marking spans fit CLRerNet's fixed row grid.

This is a geometry-only diagnostic:
- no model
- no training
- no interpolation
- no bottom extrapolation
- no holdout access

For each painted, parallel BDD lane marking in train+dev, count how many
fixed CLRerNet horizontal sample rows fall inside the annotation's actual
vertical y-domain. This tells us whether a visible BDD marking is naturally
representable without inventing continuation toward the bottom of the image.

The audit compares 72 (stock CLRerNet), 144, and 288 row samples.
"""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
LABEL_DIR = ROOT / "data/bdd100k_source/labels/100k/val"

ORIG_H = 720.0
MODEL_H = 320.0
GRID_SIZES = (72, 144, 288)


def get_objects(data):
    if "frames" in data:
        return data["frames"][0].get("objects", [])
    return data.get("objects", [])


def is_painted_parallel_lane(obj):
    category = obj.get("category", "")
    if not category.startswith("lane/"):
        return False
    if category in {"lane/road curb", "lane/crosswalk"}:
        return False

    attrs = obj.get("attributes", {})
    return attrs.get("direction") == "parallel"


def fixed_rows(num_points):
    n_strips = num_points - 1
    strip_size = MODEL_H / n_strips
    return np.arange(MODEL_H, -1, -strip_size)


def percentile(values, q):
    if not values:
        return float("nan")
    return float(np.percentile(np.asarray(values, dtype=np.float64), q))


def main():
    grids = {n: fixed_rows(n) for n in GRID_SIZES}

    with MANIFEST.open(newline="") as f:
        rows = [
            row for row in csv.DictReader(f)
            if row["split"] in {"train", "dev"}
        ]

    total_lanes = 0
    image_count = 0
    y_spans = []
    raw_point_counts = []
    point_type_counts = Counter()
    style_counts = Counter()
    category_counts = Counter()

    coverage = {
        n: Counter()
        for n in GRID_SIZES
    }

    coverage_by_style = {
        n: defaultdict(Counter)
        for n in GRID_SIZES
    }

    for row in rows:
        sample_id = row["sample_id"]
        label_path = LABEL_DIR / f"{sample_id}.json"

        with label_path.open() as f:
            data = json.load(f)

        image_count += 1

        for obj in get_objects(data):
            if not is_painted_parallel_lane(obj):
                continue

            poly = obj.get("poly2d", [])
            if len(poly) < 2:
                continue

            ys = np.asarray(
                [float(point[1]) for point in poly],
                dtype=np.float64,
            ) * (MODEL_H / ORIG_H)

            if len(ys) < 2:
                continue

            y_min = float(ys.min())
            y_max = float(ys.max())
            span = y_max - y_min

            total_lanes += 1
            y_spans.append(span)
            raw_point_counts.append(len(poly))

            category = obj.get("category", "unknown")
            style = obj.get("attributes", {}).get("style", "unknown")
            category_counts[category] += 1
            style_counts[style] += 1

            for point in poly:
                if len(point) >= 3:
                    point_type_counts[str(point[2])] += 1
                else:
                    point_type_counts["missing"] += 1

            for n, sample_ys in grids.items():
                count = int(
                    np.sum(
                        (sample_ys >= y_min)
                        & (sample_ys <= y_max)
                    )
                )

                if count == 0:
                    bucket = "0_rows"
                elif count == 1:
                    bucket = "1_row"
                else:
                    bucket = "2plus_rows"

                coverage[n][bucket] += 1
                coverage_by_style[n][style][bucket] += 1

    print("=" * 84)
    print("BDD -> CLRerNet fixed-row coverage audit")
    print("=" * 84)
    print(f"Images audited:        {image_count}")
    print(f"Splits:                train + dev")
    print(f"Sealed holdout access: NONE")
    print(f"Painted parallel lanes:{total_lanes:>9}")
    print()

    print("Raw BDD geometry")
    print(f"  median vertical span @320h: {percentile(y_spans, 50):.2f} px")
    print(f"  p10 vertical span @320h:    {percentile(y_spans, 10):.2f} px")
    print(f"  p25 vertical span @320h:    {percentile(y_spans, 25):.2f} px")
    print(f"  p75 vertical span @320h:    {percentile(y_spans, 75):.2f} px")
    print(f"  median raw points/lane:     {percentile(raw_point_counts, 50):.1f}")
    print()

    for n in GRID_SIZES:
        c = coverage[n]
        zero = c["0_rows"]
        one = c["1_row"]
        two = c["2plus_rows"]

        print(f"{n} fixed rows:")
        print(
            f"  0 sampled rows:  {zero:6d} "
            f"({100.0 * zero / total_lanes:6.2f}%)"
        )
        print(
            f"  1 sampled row:   {one:6d} "
            f"({100.0 * one / total_lanes:6.2f}%)"
        )
        print(
            f"  >=2 rows:        {two:6d} "
            f"({100.0 * two / total_lanes:6.2f}%)"
        )
        print(
            f"  CLRerNet-packable without extrapolation "
            f"(>=2): {100.0 * two / total_lanes:.2f}%"
        )
        print()

    print("Style breakdown at stock 72-row grid:")
    for style, count in style_counts.most_common():
        c = coverage_by_style[72][style]
        packable = c["2plus_rows"]
        print(
            f"  {style:10s} total={count:6d}  "
            f">=2 rows={packable:6d} "
            f"({100.0 * packable / count:6.2f}%)"
        )
    print()

    print("Point-type counts:")
    for key, value in point_type_counts.most_common():
        print(f"  {key}: {value}")
    print()

    print("Top lane categories:")
    for key, value in category_counts.most_common():
        print(f"  {key}: {value}")

    print()
    print("=" * 84)
    print(
        "Interpretation: stock CLRerNet requires >1 sampled row to encode a lane. "
        "A low >=2-row percentage means BDD visible markings are too short for "
        "the stock 72-row representation unless we extrapolate, densify the row "
        "grid, or reconstruct longer logical lane instances."
    )
    print("=" * 84)


if __name__ == "__main__":
    main()
