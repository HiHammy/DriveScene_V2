import argparse
import csv
import json
import random
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]

MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
OUTPUT_DIR = ROOT / "results/v2/ufld_anchor_preview"

NUM_ROW_ANCHORS = 72
NUM_COL_ANCHORS = 81

# Same normalized anchor ranges used by UFLD v2's CULane-style config.
ROW_ANCHORS = np.linspace(0.42, 1.0, NUM_ROW_ANCHORS)
COL_ANCHORS = np.linspace(0.0, 1.0, NUM_COL_ANCHORS)


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--split",
        default="dev",
    )

    parser.add_argument(
        "--count",
        type=int,
        default=12,
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
    )

    return parser.parse_args()


def load_rows(split, count, seed):
    with MANIFEST.open() as file:
        rows = [
            row
            for row in csv.DictReader(file)
            if row["split"] == split
        ]

    random.Random(seed).shuffle(rows)

    return rows[:count]


def get_objects(data):
    frames = data.get("frames", [])

    if frames:
        return frames[0].get("objects", [])

    return data.get("objects", [])


def get_vertices(obj):
    vertices = []

    for point in obj.get("poly2d", []):
        if (
            isinstance(point, list)
            and len(point) >= 2
        ):
            vertices.append(
                (
                    float(point[0]),
                    float(point[1]),
                )
            )

    return vertices


def is_candidate(obj):
    category = obj.get("category", "")
    attrs = obj.get("attributes", {})

    return (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and attrs.get("direction") == "parallel"
    )


def interpolate_x_at_y(vertices, target_y):
    hits = []

    for index in range(len(vertices) - 1):
        x1, y1 = vertices[index]
        x2, y2 = vertices[index + 1]

        if y1 == y2:
            continue

        if min(y1, y2) <= target_y <= max(y1, y2):
            t = (target_y - y1) / (y2 - y1)
            x = x1 + t * (x2 - x1)

            hits.append(float(x))

    if not hits:
        return None

    return float(np.mean(hits))


def interpolate_y_at_x(vertices, target_x):
    hits = []

    for index in range(len(vertices) - 1):
        x1, y1 = vertices[index]
        x2, y2 = vertices[index + 1]

        if x1 == x2:
            continue

        if min(x1, x2) <= target_x <= max(x1, x2):
            t = (target_x - x1) / (x2 - x1)
            y = y1 + t * (y2 - y1)

            hits.append(float(y))

    if not hits:
        return None

    return float(np.mean(hits))


def sample_row_anchors(vertices, width, height):
    samples = []

    for anchor_index, normalized_y in enumerate(ROW_ANCHORS):
        y = normalized_y * height

        x = interpolate_x_at_y(
            vertices,
            y,
        )

        if x is None:
            continue

        if 0 <= x < width:
            samples.append(
                (
                    anchor_index,
                    float(x),
                    float(y),
                )
            )

    return samples


def sample_col_anchors(vertices, width, height):
    samples = []

    for anchor_index, normalized_x in enumerate(COL_ANCHORS):
        x = normalized_x * width

        y = interpolate_y_at_x(
            vertices,
            x,
        )

        if y is None:
            continue

        if 0 <= y < height:
            samples.append(
                (
                    anchor_index,
                    float(x),
                    float(y),
                )
            )

    return samples


def draw_polyline(image, vertices):
    points = np.array(
        vertices,
        dtype=np.int32,
    ).reshape(-1, 1, 2)

    cv2.polylines(
        image,
        [points],
        False,
        (110, 110, 110),
        2,
        cv2.LINE_AA,
    )


def main():
    args = parse_args()

    rows = load_rows(
        args.split,
        args.count,
        args.seed,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    for sample_index, row in enumerate(
        rows,
        start=1,
    ):
        image_path = Path(row["image_path"])
        label_path = Path(row["label_path"])

        if not image_path.is_absolute():
            image_path = ROOT / image_path

        if not label_path.is_absolute():
            label_path = ROOT / label_path

        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            raise RuntimeError(
                f"Could not read image: {image_path}"
            )

        height, width = image.shape[:2]

        with label_path.open() as file:
            data = json.load(file)

        candidate_count = 0
        total_row_hits = 0
        total_col_hits = 0

        for obj in get_objects(data):
            if not is_candidate(obj):
                continue

            vertices = get_vertices(obj)

            if len(vertices) < 2:
                continue

            candidate_count += 1

            draw_polyline(
                image,
                vertices,
            )

            row_samples = sample_row_anchors(
                vertices,
                width,
                height,
            )

            col_samples = sample_col_anchors(
                vertices,
                width,
                height,
            )

            total_row_hits += len(row_samples)
            total_col_hits += len(col_samples)

            # Row-anchor intersections = green circles.
            for _, x, y in row_samples:
                cv2.circle(
                    image,
                    (int(x), int(y)),
                    4,
                    (0, 255, 0),
                    -1,
                )

            # Column-anchor intersections = orange squares.
            for _, x, y in col_samples:
                cv2.rectangle(
                    image,
                    (
                        int(x) - 3,
                        int(y) - 3,
                    ),
                    (
                        int(x) + 3,
                        int(y) + 3,
                    ),
                    (0, 165, 255),
                    -1,
                )

        cv2.putText(
            image,
            "GREEN circles = row-anchor targets",
            (15, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 255, 0),
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            image,
            "ORANGE squares = column-anchor targets",
            (15, 56),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (0, 165, 255),
            2,
            cv2.LINE_AA,
        )

        output_path = (
            OUTPUT_DIR
            / f"{sample_index:02d}_{row['sample_id']}.jpg"
        )

        cv2.imwrite(
            str(output_path),
            image,
        )

        print(
            f"{sample_index:02d}: "
            f"{row['sample_id']} | "
            f"lanes={candidate_count} | "
            f"row_hits={total_row_hits} | "
            f"col_hits={total_col_hits}"
        )

    print("\nSaved anchor previews to:")
    print(OUTPUT_DIR)


if __name__ == "__main__":
    main()
