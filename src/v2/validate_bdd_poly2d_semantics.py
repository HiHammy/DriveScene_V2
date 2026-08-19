#!/usr/bin/env python3
"""Validate BDD100K poly2d path semantics on a real DriveScene sample.

This script intentionally does NOT modify CLRerNet targets or training.
It reproduces the path interpretation used by BDD100K's official
show_labels.py:
    L -> matplotlib.path.Path.LINETO
    C -> matplotlib.path.Path.CURVE4
with the first point forced to MOVETO.

For each painted parallel lane, it:
- prints the raw C/L pattern;
- prints the path segments Matplotlib actually constructs;
- densifies the official path geometry;
- compares it with the naive "treat every point as a polyline vertex" geometry;
- renders an overlay for visual inspection.

The sealed holdout is refused.
"""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np
from matplotlib.path import Path as MplPath


ROOT = Path.home() / "DriveScene"
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
DEFAULT_SAMPLE_ID = "bb9071ac-9f4af9b1"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-id", default=DEFAULT_SAMPLE_ID)
    parser.add_argument("--curve-steps", type=int, default=200)
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output image path.",
    )
    return parser.parse_args()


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


def load_manifest_row(sample_id):
    with MANIFEST.open(newline="") as f:
        row = next(
            (r for r in csv.DictReader(f) if r["sample_id"] == sample_id),
            None,
        )
    if row is None:
        raise RuntimeError(f"Sample not found in manifest: {sample_id}")
    if row["split"] == "holdout":
        raise RuntimeError("Refusing to inspect sealed holdout sample.")
    return row


def build_mpl_path(poly2d):
    vertices = np.asarray(
        [[float(p[0]), float(p[1])] for p in poly2d],
        dtype=np.float64,
    )
    types = [str(p[2]) for p in poly2d]

    code_map = {
        "L": MplPath.LINETO,
        "C": MplPath.CURVE4,
    }

    try:
        codes = np.asarray([code_map[t] for t in types], dtype=np.uint8)
    except KeyError as exc:
        raise ValueError(f"Unexpected poly2d point type: {exc}") from exc

    codes[0] = MplPath.MOVETO
    return MplPath(vertices, codes), vertices, types


def cubic_bezier(p0, p1, p2, p3, steps):
    t = np.linspace(0.0, 1.0, steps, dtype=np.float64)
    omt = 1.0 - t
    return (
        (omt ** 3)[:, None] * p0
        + (3.0 * omt * omt * t)[:, None] * p1
        + (3.0 * omt * t * t)[:, None] * p2
        + (t ** 3)[:, None] * p3
    )


def line_points(p0, p1, steps=25):
    t = np.linspace(0.0, 1.0, steps, dtype=np.float64)
    return p0[None, :] * (1.0 - t[:, None]) + p1[None, :] * t[:, None]


def densify_mpl_path(path, curve_steps):
    dense_parts = []
    segment_descriptions = []
    current = None

    for values, code in path.iter_segments(curves=True, simplify=False):
        if code == MplPath.MOVETO:
            current = np.asarray(values[:2], dtype=np.float64)
            dense_parts.append(current[None, :])
            segment_descriptions.append(
                f"MOVETO ({current[0]:.2f}, {current[1]:.2f})"
            )

        elif code == MplPath.LINETO:
            end = np.asarray(values[:2], dtype=np.float64)
            if current is None:
                raise RuntimeError("LINETO before MOVETO")
            pts = line_points(current, end)
            dense_parts.append(pts[1:])
            segment_descriptions.append(
                f"LINETO -> ({end[0]:.2f}, {end[1]:.2f})"
            )
            current = end

        elif code == MplPath.CURVE4:
            if current is None:
                raise RuntimeError("CURVE4 before MOVETO")
            vals = np.asarray(values, dtype=np.float64).reshape(3, 2)
            c1, c2, end = vals
            pts = cubic_bezier(current, c1, c2, end, curve_steps)
            dense_parts.append(pts[1:])
            segment_descriptions.append(
                "CURVE4 "
                f"c1=({c1[0]:.2f},{c1[1]:.2f}) "
                f"c2=({c2[0]:.2f},{c2[1]:.2f}) "
                f"end=({end[0]:.2f},{end[1]:.2f})"
            )
            current = end

        else:
            raise RuntimeError(f"Unhandled Matplotlib Path code: {code}")

    if not dense_parts:
        return np.zeros((0, 2), dtype=np.float64), segment_descriptions

    return np.vstack(dense_parts), segment_descriptions


def point_to_segment_distance(points, a, b):
    ab = b - a
    denom = float(np.dot(ab, ab))
    if denom == 0.0:
        return np.linalg.norm(points - a[None, :], axis=1)

    t = ((points - a[None, :]) @ ab) / denom
    t = np.clip(t, 0.0, 1.0)
    projection = a[None, :] + t[:, None] * ab[None, :]
    return np.linalg.norm(points - projection, axis=1)


def distance_to_naive_polyline(dense, raw_vertices):
    if len(dense) == 0 or len(raw_vertices) < 2:
        return np.zeros(0, dtype=np.float64)

    distances = []
    for i in range(len(raw_vertices) - 1):
        distances.append(
            point_to_segment_distance(
                dense,
                raw_vertices[i],
                raw_vertices[i + 1],
            )
        )
    return np.min(np.vstack(distances), axis=0)


def draw_polyline(image, points, color, thickness=2):
    if len(points) < 2:
        return
    pts = np.round(points).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(
        image,
        [pts],
        isClosed=False,
        color=color,
        thickness=thickness,
        lineType=cv2.LINE_AA,
    )


def main():
    args = parse_args()
    row = load_manifest_row(args.sample_id)

    image_path = resolve(row["image_path"])
    label_path = resolve(row["label_path"])

    image = cv2.imread(str(image_path))
    if image is None:
        raise RuntimeError(f"Could not read image: {image_path}")

    with label_path.open() as f:
        data = json.load(f)

    lanes = [
        obj for obj in get_objects(data)
        if is_painted_parallel_lane(obj)
        and len(obj.get("poly2d", [])) >= 2
    ]

    canvas = image.copy()

    print("BDD POLY2D SEMANTICS VALIDATION")
    print("=" * 72)
    print("Sample:", args.sample_id)
    print("Split :", row["split"])
    print("Image :", image_path)
    print("Label :", label_path)
    print("Lanes :", len(lanes))
    print()

    for lane_idx, obj in enumerate(lanes, start=1):
        poly2d = obj["poly2d"]
        path, raw_vertices, types = build_mpl_path(poly2d)
        dense, segments = densify_mpl_path(path, args.curve_steps)

        deviation = distance_to_naive_polyline(dense, raw_vertices)
        pattern = "".join(types)

        print("-" * 72)
        print(f"Lane {lane_idx}")
        print("category   :", obj.get("category"))
        print("attributes :", obj.get("attributes", {}))
        print("pattern    :", pattern)
        print("Matplotlib segments:")
        for segment in segments:
            print("  ", segment)

        if len(deviation):
            print(
                "naive-polyline deviation: "
                f"mean={deviation.mean():.2f}px, "
                f"p95={np.percentile(deviation, 95):.2f}px, "
                f"max={deviation.max():.2f}px"
            )

        if len(dense):
            print(
                "official-path y-range: "
                f"{dense[:,1].min():.2f} .. {dense[:,1].max():.2f}"
            )

        # Raw annotation/control polygon: magenta.
        draw_polyline(canvas, raw_vertices, (255, 0, 255), thickness=1)

        # Official BDD path geometry: green.
        draw_polyline(canvas, dense, (0, 255, 0), thickness=3)

        # Mark raw points and their C/L types.
        for point_idx, (xy, t) in enumerate(zip(raw_vertices, types)):
            x, y = np.round(xy).astype(int)
            cv2.circle(canvas, (x, y), 5, (0, 255, 255), -1)
            cv2.putText(
                canvas,
                f"{lane_idx}:{point_idx}{t}",
                (x + 6, y - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (255, 255, 255),
                1,
                cv2.LINE_AA,
            )

    output = args.output
    if output is None:
        output = (
            ROOT
            / "results/v2/bdd_poly2d_semantics"
            / f"{args.sample_id}_poly2d_semantics.png"
        )

    output = resolve(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    if not cv2.imwrite(str(output), canvas):
        raise RuntimeError(f"Failed to write output: {output}")

    print()
    print("=" * 72)
    print("Overlay written to:", output)
    print("Overlay legend:")
    print("  green   = BDD path geometry using official Matplotlib Path semantics")
    print("  magenta = naive control-point/polyline connection")
    print("  yellow  = raw annotated points; labels show lane:point:type")


if __name__ == "__main__":
    main()
