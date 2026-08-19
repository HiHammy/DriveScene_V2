#!/usr/bin/env python3
"""Diagnose BDD -> CLRerNet bottom extrapolation on one sample.

Green  = original BDD painted/parallel lane annotation
Cyan   = CLRerNet row samples inside the annotated y-domain
Red    = DriveScene/CLRerNet bottom extrapolation below the annotation

No model is loaded and no training occurs.
"""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from clrernet_bdd_adapter import sample_lane_linear_with_rows

ROOT = Path(__file__).resolve().parents[2]
IMG_W = 800
IMG_H = 320
NUM_POINTS = 72
N_STRIPS = NUM_POINTS - 1
STRIP_SIZE = IMG_H / N_STRIPS
SAMPLE_YS = np.arange(IMG_H, -1, -STRIP_SIZE)


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample-id", default="b85b0853-e2b7537e")
    ap.add_argument(
        "--output",
        type=Path,
        default=ROOT / "results/v2/clrernet_debug/extrapolation_b85b0853-e2b7537e.jpg",
    )
    return ap.parse_args()


def get_objects(data):
    if "frames" in data:
        return data["frames"][0]["objects"]
    return data["objects"]


def is_painted_parallel_lane(obj):
    category = obj.get("category", "")
    if not category.startswith("lane/"):
        return False
    if category in {"lane/road curb", "lane/crosswalk"}:
        return False
    attrs = obj.get("attributes", {})
    return attrs.get("direction") == "parallel"


def descending_xy(poly2d):
    pts = np.asarray([[float(p[0]), float(p[1])] for p in poly2d], dtype=np.float64)
    if len(pts) < 2:
        return None

    # bottom -> top
    if np.all(pts[1:, 1] < pts[:-1, 1]):
        return pts
    if np.all(pts[1:, 1] > pts[:-1, 1]):
        return pts[::-1]
    return None


def main():
    args = parse_args()

    image_path = ROOT / "data/bdd100k_source/images/100k/val" / f"{args.sample_id}.jpg"
    label_path = ROOT / "data/bdd100k_source/labels/100k/val" / f"{args.sample_id}.json"

    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(image_path)

    with label_path.open() as f:
        data = json.load(f)

    orig_h, orig_w = image.shape[:2]
    sx = IMG_W / orig_w
    sy = IMG_H / orig_h
    canvas = cv2.resize(image, (IMG_W, IMG_H))

    print("=" * 88)
    print("BDD -> CLRerNet bottom-extrapolation diagnostic")
    print("Sample:", args.sample_id)
    print(f"Original image: {orig_w}x{orig_h}")
    print(f"CLRerNet image: {IMG_W}x{IMG_H}")
    print("Green=raw BDD  Cyan=within annotation  Red=bottom extrapolation")
    print("=" * 88)

    lane_index = 0

    for obj in get_objects(data):
        if not is_painted_parallel_lane(obj):
            continue

        pts = descending_xy(obj.get("poly2d", []))
        if pts is None:
            continue

        lane_index += 1

        scaled = pts.copy()
        scaled[:, 0] *= sx
        scaled[:, 1] *= sy

        flat = scaled.reshape(-1)
        sampled = sample_lane_linear_with_rows(flat, SAMPLE_YS, IMG_W)

        interp = [p for p in sampled if p.source == "linear_interpolation"]
        extrap = [p for p in sampled if p.source == "bottom_extrapolation"]
        extrap_inside = [p for p in extrap if p.inside_image]

        # Draw raw BDD annotation.
        cv2.polylines(
            canvas,
            [np.round(scaled).astype(np.int32).reshape(-1, 1, 2)],
            False,
            (0, 255, 0),
            3,
            cv2.LINE_AA,
        )

        # Draw sampled points/segments by source.
        for seq, color in [(interp, (255, 255, 0)), (extrap_inside, (0, 0, 255))]:
            if len(seq) >= 2:
                arr = np.asarray([[p.x, p.y] for p in seq], dtype=np.float64)
                cv2.polylines(
                    canvas,
                    [np.round(arr).astype(np.int32).reshape(-1, 1, 2)],
                    False,
                    color,
                    2,
                    cv2.LINE_AA,
                )
            for p in seq:
                cv2.circle(
                    canvas,
                    (int(round(p.x)), int(round(p.y))),
                    2,
                    color,
                    -1,
                    cv2.LINE_AA,
                )

        raw_y_min = scaled[:, 1].min()
        raw_y_max = scaled[:, 1].max()

        print()
        print(f"Lane {lane_index}: {obj.get('category')}")
        print(f"  raw points:                 {len(scaled)}")
        print(f"  annotation y-range:         {raw_y_min:.1f} .. {raw_y_max:.1f} px")
        print(f"  within-domain row samples:  {len(interp)}")
        print(f"  bottom-extrapolated rows:   {len(extrap)}")
        print(f"  extrapolated rows in image: {len(extrap_inside)}")

        if sampled:
            inside_total = sum(p.inside_image for p in sampled)
            print(f"  total sampled rows:         {len(sampled)}")
            print(f"  total in-image rows:        {inside_total}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(args.output), canvas)

    print()
    print("=" * 88)
    print("Saved:", args.output)
    print("=" * 88)


if __name__ == "__main__":
    main()
