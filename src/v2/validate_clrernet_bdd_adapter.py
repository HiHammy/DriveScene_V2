#!/usr/bin/env python3
"""Validate DriveScene's linear BDD -> CLRerNet target sampler.

This is a preprocessing audit only. It does not train or run a neural network.
It examines a deterministic sample of BDD100K training images, plus the known
debug case when available, and checks whether linear row sampling produces
well-ordered CLRerNet-compatible targets.
"""

import argparse
import csv
import json
from pathlib import Path

import cv2
import numpy as np

from clrernet_bdd_adapter import (
    sample_lane_linear,
    sample_lane_linear_with_rows,
)


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = (
    ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
)
DEFAULT_OUT_DIR = (
    ROOT / "results/v2/clrernet_linear_adapter_validation"
)

KNOWN_DEBUG_SAMPLE = "bb9071ac-9f4af9b1"

TARGET_W = 800
TARGET_H = 320
NUM_POINTS = 72
N_STRIPS = NUM_POINTS - 1
STRIP_SIZE = TARGET_H / N_STRIPS
SAMPLE_YS = np.arange(
    TARGET_H,
    -1,
    -STRIP_SIZE,
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=100,
        help="Number of training images to audit.",
    )
    parser.add_argument(
        "--preview-count",
        type=int,
        default=12,
        help="Maximum number of preview images to save.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
    )
    return parser.parse_args()


def get_objects(data):
    frames = data.get("frames", [])
    if frames:
        return frames[0].get("objects", [])
    return data.get("objects", [])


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
    points = []

    for p in obj.get("poly2d", []):
        if isinstance(p, list) and len(p) >= 2:
            points.append(
                (
                    float(p[0]),
                    float(p[1]),
                )
            )

    return points


def make_descending_y(points):
    ys = np.asarray(
        [point[1] for point in points],
        dtype=np.float64,
    )

    dy = np.diff(ys)

    if np.all(dy < 0):
        return points

    if np.all(dy > 0):
        return list(reversed(points))

    return None


def flatten_points(points):
    flat = []

    for x, y in points:
        flat.extend([x, y])

    return flat


def outside_samples_are_prefix(sampled):
    """True if no outside-image point occurs after the lane enters the image."""
    seen_inside = False

    for point in sampled:
        if point.inside_image:
            seen_inside = True
        elif seen_inside:
            return False

    return True


def draw_lane_preview(
    preview,
    ordered,
    sampled,
):
    # Original BDD polyline: RED.
    original_arr = np.asarray(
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

    # DriveScene linear CLRerNet samples: CYAN.
    inside_points = [
        (
            int(round(point.x)),
            int(round(point.y)),
        )
        for point in sampled
        if point.inside_image
    ]

    if len(inside_points) > 1:
        sampled_arr = np.asarray(
            inside_points,
            dtype=np.int32,
        ).reshape(-1, 1, 2)

        cv2.polylines(
            preview,
            [sampled_arr],
            False,
            (255, 255, 0),
            2,
            cv2.LINE_AA,
        )

        for point in inside_points:
            cv2.circle(
                preview,
                point,
                2,
                (255, 255, 0),
                -1,
            )


def load_rows(manifest_path):
    with manifest_path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    args = parse_args()

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows = load_rows(args.manifest)

    train_rows = [
        row
        for row in rows
        if row["split"] == "train"
    ][: args.limit]

    # Include the known debug case if it is not holdout and not already sampled.
    selected_ids = {
        row["sample_id"]
        for row in train_rows
    }

    debug_row = next(
        (
            row
            for row in rows
            if (
                row["sample_id"] == KNOWN_DEBUG_SAMPLE
                and row["split"] != "holdout"
            )
        ),
        None,
    )

    if (
        debug_row is not None
        and debug_row["sample_id"] not in selected_ids
    ):
        train_rows.append(debug_row)

    images_examined = 0
    images_with_painted_lanes = 0
    lanes_examined = 0
    lanes_encoded = 0
    lanes_non_monotonic = 0
    lanes_too_few_inside = 0
    prefix_order_violations = 0

    preview_saved = 0
    debug_preview_saved = False

    for row in train_rows:
        image_path = Path(row["image_path"])
        label_path = Path(row["label_path"])

        if not image_path.is_absolute():
            image_path = ROOT / image_path

        if not label_path.is_absolute():
            label_path = ROOT / label_path

        image = cv2.imread(str(image_path))

        if image is None:
            print(
                "Could not read image:",
                image_path,
            )
            continue

        images_examined += 1

        original_h, original_w = (
            image.shape[:2]
        )

        preview = cv2.resize(
            image,
            (TARGET_W, TARGET_H),
            interpolation=cv2.INTER_LINEAR,
        )

        with label_path.open() as handle:
            data = json.load(handle)

        image_lane_count = 0
        image_encoded_count = 0
        image_violation_count = 0

        for obj in get_objects(data):
            if not is_painted_lane(obj):
                continue

            points = get_points(obj)

            if len(points) < 2:
                continue

            image_lane_count += 1
            lanes_examined += 1

            scaled = [
                (
                    x * TARGET_W / original_w,
                    y * TARGET_H / original_h,
                )
                for x, y in points
            ]

            ordered = make_descending_y(
                scaled
            )

            if ordered is None:
                lanes_non_monotonic += 1
                continue

            flat = flatten_points(ordered)

            sampled = (
                sample_lane_linear_with_rows(
                    flat,
                    SAMPLE_YS,
                    TARGET_W,
                )
            )

            xs_outside, xs_inside = (
                sample_lane_linear(
                    flat,
                    SAMPLE_YS,
                    TARGET_W,
                )
            )

            if not outside_samples_are_prefix(
                sampled
            ):
                prefix_order_violations += 1
                image_violation_count += 1

            if len(xs_inside) <= 1:
                lanes_too_few_inside += 1
                continue

            lanes_encoded += 1
            image_encoded_count += 1

            draw_lane_preview(
                preview,
                ordered,
                sampled,
            )

        if image_lane_count > 0:
            images_with_painted_lanes += 1

        should_save_debug = (
            row["sample_id"]
            == KNOWN_DEBUG_SAMPLE
        )

        should_save_regular = (
            image_lane_count > 0
            and preview_saved
            < args.preview_count
        )

        if (
            should_save_debug
            or should_save_regular
        ):
            output_path = (
                args.output_dir
                / (
                    f"{row['sample_id']}"
                    "_linear_preview.jpg"
                )
            )

            cv2.imwrite(
                str(output_path),
                preview,
            )

            if should_save_debug:
                debug_preview_saved = True

            if should_save_regular:
                preview_saved += 1

        if (
            images_examined % 20 == 0
            or images_examined
            == len(train_rows)
        ):
            print(
                f"Audited "
                f"{images_examined}/"
                f"{len(train_rows)} images"
            )

    print()
    print("=" * 72)
    print(
        "DriveScene CLRerNet Linear Adapter Validation"
    )
    print("=" * 72)
    print(
        "Images examined:",
        images_examined,
    )
    print(
        "Images with painted lanes:",
        images_with_painted_lanes,
    )
    print(
        "Painted lanes examined:",
        lanes_examined,
    )
    print(
        "Successfully encoded:",
        lanes_encoded,
    )
    print(
        "Skipped - non-monotonic y:",
        lanes_non_monotonic,
    )
    print(
        "Skipped - <=1 inside sample:",
        lanes_too_few_inside,
    )
    print(
        "Outside-after-inside ordering violations:",
        prefix_order_violations,
    )
    print(
        "Known debug preview saved:",
        debug_preview_saved,
    )
    print(
        "Preview directory:",
        args.output_dir,
    )
    print("=" * 72)

    if prefix_order_violations > 0:
        print()
        print(
            "WARNING: At least one lane has an "
            "outside-image sample after entering "
            "the image. Do not integrate this "
            "adapter into training yet."
        )


if __name__ == "__main__":
    main()
