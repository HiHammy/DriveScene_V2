import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]

# Import CLRerNet's actual sampling function.
sys.path.insert(0, str(ROOT / "third_party/CLRerNet"))
from libs.utils.lane_utils import sample_lane


MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"

OUT_DIR = ROOT / "results/v2/clrernet_target_preview"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Same general examples we have already inspected.
SAMPLE_IDS = [
    "c511b716-7ee2a314",
    "befa4c0b-b55a4465",
    "c82ab19a-024cc3bc",
    "c8b7358d-fcb96006",
    "b2828509-8e8fa55f",
    "be554fed-b1ed30d1",
    "bb9071ac-9f4af9b1",
    "c5d864fa-34365f4f",
]

# Initial BDD/CLRerNet feasibility configuration.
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
    ys = np.array([p[1] for p in points])
    dy = np.diff(ys)

    if np.all(dy < 0):
        return points

    if np.all(dy > 0):
        return list(reversed(points))

    return None


def main():
    with MANIFEST.open() as f:
        rows = {
            row["sample_id"]: row
            for row in csv.DictReader(f)
        }

    total_lanes = 0
    encoded_lanes = 0
    skipped_lanes = 0

    for sample_id in SAMPLE_IDS:
        if sample_id not in rows:
            print(f"Missing from manifest: {sample_id}")
            continue

        row = rows[sample_id]

        image_path = Path(row["image_path"])
        label_path = Path(row["label_path"])

        if not image_path.is_absolute():
            image_path = ROOT / image_path

        if not label_path.is_absolute():
            label_path = ROOT / label_path

        image = cv2.imread(str(image_path))

        if image is None:
            print(f"Could not read image: {image_path}")
            continue

        original_h, original_w = image.shape[:2]

        preview = cv2.resize(
            image,
            (TARGET_W, TARGET_H),
            interpolation=cv2.INTER_LINEAR,
        )

        with label_path.open() as f:
            data = json.load(f)

        image_total = 0
        image_encoded = 0
        image_skipped = 0

        for obj in get_objects(data):
            if not is_painted_lane(obj):
                continue

            points = get_points(obj)

            if len(points) < 2:
                continue

            total_lanes += 1
            image_total += 1

            # Scale original BDD coordinates to the CLRerNet preview size.
            scaled = [
                (
                    x * TARGET_W / original_w,
                    y * TARGET_H / original_h,
                )
                for x, y in points
            ]

            ordered = make_descending_y(scaled)

            if ordered is None:
                skipped_lanes += 1
                image_skipped += 1
                continue

            # Original BDD polyline: RED.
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

            flat_points = []

            for x, y in ordered:
                flat_points.extend([x, y])

            try:
                xs_outside, xs_inside = sample_lane(
                    flat_points,
                    SAMPLE_YS,
                    TARGET_W,
                )
            except Exception:
                skipped_lanes += 1
                image_skipped += 1
                continue

            if len(xs_inside) <= 1:
                skipped_lanes += 1
                image_skipped += 1
                continue

            # This reproduces CLRerNet's target ordering.
            all_xs = np.hstack(
                (
                    xs_outside,
                    xs_inside,
                )
            )

            # CLRerNet samples from the bottom of the image upward.
            target_points = []

            for idx, x in enumerate(all_xs):
                if idx >= len(SAMPLE_YS):
                    break

                y = SAMPLE_YS[idx]

                if 0 <= x < TARGET_W:
                    target_points.append(
                        (
                            int(round(x)),
                            int(round(y)),
                        )
                    )

            if len(target_points) <= 1:
                skipped_lanes += 1
                image_skipped += 1
                continue

            # CLRerNet reconstructed target: GREEN.
            target_arr = np.array(
                target_points,
                dtype=np.int32,
            ).reshape(-1, 1, 2)

            cv2.polylines(
                preview,
                [target_arr],
                False,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )

            for x, y in target_points:
                cv2.circle(
                    preview,
                    (x, y),
                    2,
                    (0, 255, 0),
                    -1,
                )

            encoded_lanes += 1
            image_encoded += 1

        cv2.putText(
            preview,
            f"BDD red | CLRerNet target green | "
            f"lanes={image_total} encoded={image_encoded} skipped={image_skipped}",
            (10, 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

        output_path = OUT_DIR / f"{sample_id}.jpg"
        cv2.imwrite(str(output_path), preview)

        print(
            f"{sample_id} | "
            f"painted={image_total} | "
            f"encoded={image_encoded} | "
            f"skipped={image_skipped}"
        )

    print("\n========================================")
    print("CLRerNet Target Preview")
    print("========================================")
    print("Painted lanes examined:", total_lanes)
    print("Successfully encoded:", encoded_lanes)
    print("Skipped:", skipped_lanes)
    print("\nSaved previews to:")
    print(OUT_DIR)


if __name__ == "__main__":
    main()
