#!/usr/bin/env python3

import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import InterpolatedUnivariateSpline


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
SAMPLE_ID = "bb9071ac-9f4af9b1"

TARGET_W = 800
TARGET_H = 320
NUM_POINTS = 72
N_STRIPS = NUM_POINTS - 1
STRIP_SIZE = TARGET_H / N_STRIPS
SAMPLE_YS = np.arange(TARGET_H, -1, -STRIP_SIZE)

OUT_PATH = (
    ROOT
    / "results/v2/clrernet_target_preview"
    / f"{SAMPLE_ID}_cubic_vs_linear.jpg"
)


def get_objects(data):
    frames = data.get("frames", [])
    return frames[0].get("objects", []) if frames else data.get("objects", [])


def is_painted_lane(obj):
    category = obj.get("category", "")
    attrs = obj.get("attributes", {})
    return (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and category != "lane/road curb"
        and attrs.get("direction") == "parallel"
    )


def get_points(obj):
    out = []
    for p in obj.get("poly2d", []):
        if isinstance(p, list) and len(p) >= 2:
            out.append((float(p[0]), float(p[1])))
    return out


def make_descending_y(points):
    ys = np.array([p[1] for p in points], dtype=np.float64)
    dy = np.diff(ys)

    if np.all(dy < 0):
        return points

    if np.all(dy > 0):
        return list(reversed(points))

    return None


def sample_preserving_rows(points, mode):
    pts = np.asarray(points, dtype=np.float64)
    x = pts[:, 0]
    y = pts[:, 1]

    y_asc = y[::-1]
    x_asc = x[::-1]

    cubic = None
    if mode == "cubic":
        cubic = InterpolatedUnivariateSpline(
            y_asc,
            x_asc,
            k=min(3, len(pts) - 1),
        )

    domain_min_y = y.min()
    domain_max_y = y.max()

    # Match CLRerNet's bottom extrapolation.
    extrap = np.polyfit(
        pts[:2, 1],
        pts[:2, 0],
        deg=1,
    )

    samples = []

    for sy in SAMPLE_YS:
        if sy > domain_max_y:
            sx = float(np.polyval(extrap, sy))
        elif sy >= domain_min_y:
            if mode == "cubic":
                sx = float(cubic(sy))
            elif mode == "linear":
                sx = float(np.interp(sy, y_asc, x_asc))
            else:
                raise ValueError(mode)
        else:
            continue

        samples.append((float(sx), float(sy)))

    return samples


def inside_points(samples):
    return [
        (int(round(x)), int(round(y)))
        for x, y in samples
        if 0 <= x < TARGET_W
    ]


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with MANIFEST.open() as f:
        rows = {r["sample_id"]: r for r in csv.DictReader(f)}

    row = rows[SAMPLE_ID]

    image_path = Path(row["image_path"])
    label_path = Path(row["label_path"])

    if not image_path.is_absolute():
        image_path = ROOT / image_path

    if not label_path.is_absolute():
        label_path = ROOT / label_path

    image = cv2.imread(str(image_path))
    if image is None:
        raise RuntimeError(f"Could not read image: {image_path}")

    original_h, original_w = image.shape[:2]

    preview = cv2.resize(
        image,
        (TARGET_W, TARGET_H),
        interpolation=cv2.INTER_LINEAR,
    )

    with label_path.open() as f:
        data = json.load(f)

    lane_number = 0

    print("=" * 72)
    print("CLRerNet cubic-vs-linear comparison")
    print("Sample:", SAMPLE_ID)
    print("RED = original BDD polyline")
    print("GREEN = CLRerNet cubic sampling")
    print("CYAN = piecewise-linear sampling")
    print("=" * 72)

    for obj in get_objects(data):
        if not is_painted_lane(obj):
            continue

        lane_number += 1
        points = get_points(obj)

        if len(points) < 2:
            continue

        scaled = [
            (
                x * TARGET_W / original_w,
                y * TARGET_H / original_h,
            )
            for x, y in points
        ]

        ordered = make_descending_y(scaled)

        if ordered is None:
            print(
                f"Lane {lane_number}: skipped "
                "(non-monotonic y)"
            )
            continue

        original_arr = np.array(
            ordered,
            dtype=np.int32,
        ).reshape(-1, 1, 2)

        cv2.polylines(
            preview,
            [original_arr],
            False,
            (0, 0, 255),
            2,
            cv2.LINE_AA,
        )

        cubic = sample_preserving_rows(
            ordered,
            "cubic",
        )
        linear = sample_preserving_rows(
            ordered,
            "linear",
        )

        cubic_inside = inside_points(cubic)
        linear_inside = inside_points(linear)

        if len(cubic_inside) > 1:
            arr = np.array(
                cubic_inside,
                dtype=np.int32,
            ).reshape(-1, 1, 2)
            cv2.polylines(
                preview,
                [arr],
                False,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )

        if len(linear_inside) > 1:
            arr = np.array(
                linear_inside,
                dtype=np.int32,
            ).reshape(-1, 1, 2)
            cv2.polylines(
                preview,
                [arr],
                False,
                (255, 255, 0),
                2,
                cv2.LINE_AA,
            )

        common = min(
            len(cubic),
            len(linear),
        )

        if common:
            deviations = [
                abs(
                    cubic[i][0]
                    - linear[i][0]
                )
                for i in range(common)
            ]

            print(
                f"Lane {lane_number}: "
                f"{obj.get('category')} | "
                f"points={len(ordered)} | "
                f"max cubic-vs-linear dx="
                f"{max(deviations):.2f}px | "
                f"mean dx="
                f"{np.mean(deviations):.2f}px"
            )

    cv2.imwrite(
        str(OUT_PATH),
        preview,
    )

    print()
    print("Saved:", OUT_PATH)


if __name__ == "__main__":
    main()
