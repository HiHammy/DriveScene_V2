
import argparse
import csv
import json
import random
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]

DEFAULT_MANIFEST = (
    ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
)

DEFAULT_OUTPUT = (
    ROOT / "results/v2/lane_slot_inspection"
)


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "Visualize BDD100K lane polylines and attributes "
            "before defining UFLD lane-slot assignment."
        )
    )

    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
    )

    parser.add_argument(
        "--split",
        default="dev",
        choices=["train", "dev", "holdout"],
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

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
    )

    return parser.parse_args()


def load_manifest(path, split):
    rows = []

    with path.open("r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["split"] == split:
                rows.append(row)

    return rows


def get_objects(label_data):
    frames = label_data.get("frames", [])

    if frames:
        return frames[0].get("objects", [])

    return label_data.get("objects", [])


def get_lane_vertices(obj):
    """
    BDD100K format in this project:

        "poly2d": [
            [x, y, point_type],
            [x, y, point_type],
            ...
        ]

    We only need x and y here.

    This function also tolerates the alternate nested-dictionary
    representation in case one appears elsewhere.
    """

    poly2d = obj.get("poly2d", [])

    if not poly2d:
        return []

    vertices = []

    # Current DriveScene BDD100K format:
    # [[x, y, "L"], [x, y, "L"], ...]
    if isinstance(poly2d[0], list):
        for vertex in poly2d:
            if len(vertex) >= 2:
                vertices.append(
                    (
                        float(vertex[0]),
                        float(vertex[1]),
                    )
                )

        return vertices

    # Fallback for dictionary-style poly2d.
    for poly in poly2d:
        if not isinstance(poly, dict):
            continue

        for vertex in poly.get("vertices", []):
            if len(vertex) >= 2:
                vertices.append(
                    (
                        float(vertex[0]),
                        float(vertex[1]),
                    )
                )

    return vertices


def classify_lane(obj):
    category = obj.get(
        "category",
        "",
    )

    attributes = obj.get(
        "attributes",
        {},
    )

    direction = attributes.get(
        "direction",
        "undefined",
    )

    style = attributes.get(
        "style",
        "undefined",
    )

    # Initial candidate rule only.
    #
    # We are NOT committing to this as the final UFLD rule yet.
    # We are visualizing it first.
    candidate = (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and direction == "parallel"
    )

    return (
        category,
        direction,
        style,
        candidate,
    )


def draw_lane(
    image,
    vertices,
    index,
    candidate,
):
    if len(vertices) < 2:
        return None

    points = np.array(
        vertices,
        dtype=np.int32,
    ).reshape(-1, 1, 2)

    if candidate:
        color = (0, 255, 0)
        thickness = 4
    else:
        color = (0, 0, 255)
        thickness = 2

    cv2.polylines(
        image,
        [points],
        False,
        color,
        thickness,
        cv2.LINE_AA,
    )

    # Lowest visible point is useful for thinking about
    # left-to-right lane ordering near the ego vehicle.
    lowest_point = max(
        vertices,
        key=lambda point: point[1],
    )

    label_x = int(lowest_point[0])
    label_y = int(lowest_point[1])

    label_x = max(
        0,
        min(image.shape[1] - 1, label_x),
    )

    label_y = max(
        0,
        min(image.shape[0] - 1, label_y),
    )

    cv2.circle(
        image,
        (label_x, label_y),
        7,
        color,
        -1,
    )

    cv2.putText(
        image,
        f"#{index}",
        (
            min(image.shape[1] - 60, label_x + 10),
            max(25, label_y - 8),
        ),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        color,
        2,
        cv2.LINE_AA,
    )

    return lowest_point


def add_header(
    image,
    sample_id,
    total_lanes,
    candidate_count,
):
    overlay = image.copy()

    cv2.rectangle(
        overlay,
        (0, 0),
        (image.shape[1], 80),
        (0, 0, 0),
        -1,
    )

    cv2.addWeighted(
        overlay,
        0.7,
        image,
        0.3,
        0,
        image,
    )

    cv2.putText(
        image,
        sample_id,
        (15, 27),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        image,
        (
            f"GREEN = candidate | RED = excluded | "
            f"lanes={total_lanes} | candidates={candidate_count}"
        ),
        (15, 58),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.52,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )


def save_metadata(
    path,
    sample_id,
    lane_info,
):
    metadata = {
        "sample_id": sample_id,
        "lanes": lane_info,
    }

    with path.open("w") as file:
        json.dump(
            metadata,
            file,
            indent=2,
        )


def main():
    args = parse_args()

    rows = load_manifest(
        args.manifest,
        args.split,
    )

    if not rows:
        raise RuntimeError(
            f"No rows found for split '{args.split}'."
        )

    rng = random.Random(
        args.seed
    )

    rng.shuffle(rows)

    selected_rows = rows[
        : args.count
    ]

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(
        f"Inspecting {len(selected_rows)} "
        f"BDD100K {args.split} images."
    )

    for sample_number, row in enumerate(
        selected_rows,
        start=1,
    ):
        image_path = Path(
            row["image_path"]
        )

        label_path = Path(
            row["label_path"]
        )

        if not image_path.is_absolute():
            image_path = (
                ROOT / image_path
            )

        if not label_path.is_absolute():
            label_path = (
                ROOT / label_path
            )

        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            raise RuntimeError(
                f"Could not read image: {image_path}"
            )

        with label_path.open("r") as file:
            label_data = json.load(
                file
            )

        objects = get_objects(
            label_data
        )

        lane_info = []
        lane_index = 0

        for obj in objects:
            category = obj.get(
                "category",
                "",
            )

            if not category.startswith(
                "lane/"
            ):
                continue

            vertices = get_lane_vertices(
                obj
            )

            if len(vertices) < 2:
                continue

            (
                category,
                direction,
                style,
                candidate,
            ) = classify_lane(
                obj
            )

            lowest_point = draw_lane(
                image=image,
                vertices=vertices,
                index=lane_index,
                candidate=candidate,
            )

            if lowest_point is None:
                continue

            lane_info.append(
                {
                    "index": lane_index,
                    "category": category,
                    "direction": direction,
                    "style": style,
                    "candidate": candidate,
                    "lowest_x": float(
                        lowest_point[0]
                    ),
                    "lowest_y": float(
                        lowest_point[1]
                    ),
                    "vertices": [
                        [float(x), float(y)]
                        for x, y in vertices
                    ],
                }
            )

            lane_index += 1

        candidate_count = sum(
            int(info["candidate"])
            for info in lane_info
        )

        add_header(
            image=image,
            sample_id=row["sample_id"],
            total_lanes=len(
                lane_info
            ),
            candidate_count=(
                candidate_count
            ),
        )

        image_output = (
            args.output_dir
            / (
                f"{sample_number:02d}_"
                f"{row['sample_id']}.jpg"
            )
        )

        json_output = (
            args.output_dir
            / (
                f"{sample_number:02d}_"
                f"{row['sample_id']}.json"
            )
        )

        cv2.imwrite(
            str(image_output),
            image,
        )

        save_metadata(
            path=json_output,
            sample_id=row[
                "sample_id"
            ],
            lane_info=lane_info,
        )

        print(
            f"{sample_number:02d}: "
            f"{row['sample_id']} | "
            f"{len(lane_info)} lane annotations | "
            f"{candidate_count} current candidates"
        )

    print(
        "\nSaved visualizations to:"
    )

    print(
        args.output_dir
    )


if __name__ == "__main__":
    main()
PY