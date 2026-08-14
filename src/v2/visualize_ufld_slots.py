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
    ROOT / "results/v2/ufld_slot_preview_v2"
)

# First-pass geometric thresholds.
REFERENCE_Y_FRACTION = 0.72
MIN_VERTICAL_SPAN_PX = 60.0
MAX_HORIZONTAL_VERTICAL_RATIO = 4.0
DUPLICATE_DISTANCE_PX = 45.0


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
    )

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

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
    )

    return parser.parse_args()


def load_rows(path, split):
    with path.open() as file:
        return [
            row
            for row in csv.DictReader(file)
            if row["split"] == split
        ]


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


def annotation_candidate(obj):
    category = obj.get("category", "")
    attributes = obj.get("attributes", {})

    return (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and attributes.get("direction") == "parallel"
    )


def geometry_is_forward(vertices):
    xs = np.array(
        [point[0] for point in vertices],
        dtype=np.float32,
    )

    ys = np.array(
        [point[1] for point in vertices],
        dtype=np.float32,
    )

    vertical_span = float(
        ys.max() - ys.min()
    )

    horizontal_span = float(
        xs.max() - xs.min()
    )

    if vertical_span < MIN_VERTICAL_SPAN_PX:
        return False

    ratio = (
        horizontal_span
        / max(vertical_span, 1.0)
    )

    if ratio > MAX_HORIZONTAL_VERTICAL_RATIO:
        return False

    return True


def interpolate_x(
    vertices,
    target_y,
    allow_small_extrapolation=False,
):
    """
    Estimate x where a polyline crosses target_y.

    First use actual line-segment interpolation.
    If requested, allow a modest linear extrapolation
    for lanes ending slightly above the reference row.
    """

    intersections = []

    for i in range(
        len(vertices) - 1
    ):
        x1, y1 = vertices[i]
        x2, y2 = vertices[i + 1]

        if y1 == y2:
            continue

        low_y = min(y1, y2)
        high_y = max(y1, y2)

        if (
            low_y
            <= target_y
            <= high_y
        ):
            t = (
                (target_y - y1)
                / (y2 - y1)
            )

            x = x1 + t * (x2 - x1)

            intersections.append(
                float(x)
            )

    if intersections:
        return float(
            np.mean(intersections)
        )

    if not allow_small_extrapolation:
        return None

    ys = np.array(
        [p[1] for p in vertices],
        dtype=np.float32,
    )

    xs = np.array(
        [p[0] for p in vertices],
        dtype=np.float32,
    )

    min_y = float(ys.min())
    max_y = float(ys.max())

    # Do not extrapolate far outside the labeled region.
    if target_y < min_y - 20:
        return None

    if target_y > max_y + 60:
        return None

    if max_y - min_y < MIN_VERTICAL_SPAN_PX:
        return None

    slope, intercept = np.polyfit(
        ys,
        xs,
        deg=1,
    )

    return float(
        slope * target_y
        + intercept
    )


def shape_distance(
    lane_a,
    lane_b,
    image_height,
):
    """
    Compare two polylines at several common image rows.

    Small average x-distance means they are probably
    the two labeled edges of the same physical marking.
    """

    sample_fractions = [
        0.50,
        0.56,
        0.62,
        0.68,
        0.72,
        0.76,
    ]

    differences = []

    for fraction in sample_fractions:
        y = fraction * image_height

        xa = interpolate_x(
            lane_a["vertices"],
            y,
            allow_small_extrapolation=False,
        )

        xb = interpolate_x(
            lane_b["vertices"],
            y,
            allow_small_extrapolation=False,
        )

        if (
            xa is not None
            and xb is not None
        ):
            differences.append(
                abs(xa - xb)
            )

    if len(differences) >= 2:
        return float(
            np.mean(differences)
        )

    # Fallback when two short lanes overlap at too few anchors.
    return abs(
        lane_a["reference_x"]
        - lane_b["reference_x"]
    )


def merge_duplicates(
    lanes,
    image_height,
):
    """
    Group lane annotations whose entire shapes are close.

    Uses simple union-find so duplicate pairs do not
    depend on annotation ordering.
    """

    n = len(lanes)

    if n == 0:
        return []

    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[
                parent[i]
            ]
            i = parent[i]

        return i

    def union(a, b):
        root_a = find(a)
        root_b = find(b)

        if root_a != root_b:
            parent[root_b] = root_a

    for i in range(n):
        for j in range(
            i + 1,
            n,
        ):
            distance = shape_distance(
                lanes[i],
                lanes[j],
                image_height,
            )

            if (
                distance
                <= DUPLICATE_DISTANCE_PX
            ):
                union(i, j)

    groups = {}

    for i, lane in enumerate(lanes):
        root = find(i)

        groups.setdefault(
            root,
            [],
        ).append(lane)

    merged = []

    for members in groups.values():
        reference_x = float(
            np.mean(
                [
                    lane["reference_x"]
                    for lane in members
                ]
            )
        )

        # Use the annotation with the largest vertical
        # span as the visual representative.
        representative = max(
            members,
            key=lambda lane: lane[
                "vertical_span"
            ],
        )

        merged.append(
            {
                "members": members,
                "vertices": representative[
                    "vertices"
                ],
                "reference_x": reference_x,
            }
        )

    return sorted(
        merged,
        key=lambda group: group[
            "reference_x"
        ],
    )


def assign_slots(
    groups,
    center_x,
):
    left = [
        group
        for group in groups
        if group["reference_x"] < center_x
    ]

    right = [
        group
        for group in groups
        if group["reference_x"] >= center_x
    ]

    # Choose two physically closest boundaries
    # on either side of the ego/image center.
    left = sorted(
        left,
        key=lambda group: (
            center_x
            - group["reference_x"]
        ),
    )[:2]

    right = sorted(
        right,
        key=lambda group: (
            group["reference_x"]
            - center_x
        ),
    )[:2]

    # UFLD-style fixed ordering:
    #
    # 0 = left outer
    # 1 = left inner
    # 2 = right inner
    # 3 = right outer

    left = sorted(
        left,
        key=lambda group: group[
            "reference_x"
        ],
    )

    right = sorted(
        right,
        key=lambda group: group[
            "reference_x"
        ],
    )

    slots = [
        None,
        None,
        None,
        None,
    ]

    if len(left) == 1:
        slots[1] = left[0]

    elif len(left) == 2:
        slots[0] = left[0]
        slots[1] = left[1]

    if len(right) == 1:
        slots[2] = right[0]

    elif len(right) == 2:
        slots[2] = right[0]
        slots[3] = right[1]

    return slots


def draw_polyline(
    image,
    vertices,
    color,
    thickness,
):
    points = np.array(
        vertices,
        dtype=np.int32,
    ).reshape(-1, 1, 2)

    cv2.polylines(
        image,
        [points],
        False,
        color,
        thickness,
        cv2.LINE_AA,
    )


def main():
    args = parse_args()

    rows = load_rows(
        args.manifest,
        args.split,
    )

    random.Random(
        args.seed
    ).shuffle(rows)

    rows = rows[
        : args.count
    ]

    args.output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    slot_colors = [
        (255, 0, 255),
        (255, 255, 0),
        (0, 255, 255),
        (0, 165, 255),
    ]

    for sample_index, row in enumerate(
        rows,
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
                f"Could not read {image_path}"
            )

        image_height, image_width = (
            image.shape[:2]
        )

        center_x = (
            image_width / 2.0
        )

        reference_y = (
            image_height
            * REFERENCE_Y_FRACTION
        )

        with label_path.open() as file:
            data = json.load(file)

        raw_candidates = []
        geometric_candidates = []

        for obj in get_objects(data):
            if not annotation_candidate(
                obj
            ):
                continue

            vertices = get_vertices(
                obj
            )

            if len(vertices) < 2:
                continue

            raw_candidates.append(
                vertices
            )

            if not geometry_is_forward(
                vertices
            ):
                continue

            reference_x = interpolate_x(
                vertices,
                reference_y,
                allow_small_extrapolation=True,
            )

            if reference_x is None:
                continue

            ys = [
                point[1]
                for point in vertices
            ]

            geometric_candidates.append(
                {
                    "vertices": vertices,
                    "reference_x": (
                        reference_x
                    ),
                    "vertical_span": (
                        max(ys) - min(ys)
                    ),
                    "category": obj.get(
                        "category",
                        "",
                    ),
                }
            )

        # Draw every original annotation candidate faintly.
        for vertices in raw_candidates:
            draw_polyline(
                image,
                vertices,
                (70, 70, 70),
                2,
            )

        groups = merge_duplicates(
            geometric_candidates,
            image_height,
        )

        slots = assign_slots(
            groups,
            center_x,
        )

        # Image/ego center.
        cv2.line(
            image,
            (
                int(center_x),
                int(image_height * 0.42),
            ),
            (
                int(center_x),
                image_height - 1,
            ),
            (255, 255, 255),
            2,
        )

        # Common ranking row.
        cv2.line(
            image,
            (
                0,
                int(reference_y),
            ),
            (
                image_width - 1,
                int(reference_y),
            ),
            (150, 150, 150),
            1,
        )

        for slot_index, group in enumerate(
            slots
        ):
            if group is None:
                continue

            color = slot_colors[
                slot_index
            ]

            draw_polyline(
                image,
                group["vertices"],
                color,
                6,
            )

            x = int(
                group["reference_x"]
            )

            y = int(
                reference_y
            )

            cv2.circle(
                image,
                (x, y),
                7,
                color,
                -1,
            )

            cv2.putText(
                image,
                f"SLOT {slot_index}",
                (
                    max(
                        5,
                        min(
                            image_width - 110,
                            x - 45,
                        ),
                    ),
                    max(
                        30,
                        y - 15,
                    ),
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
                cv2.LINE_AA,
            )

        cv2.putText(
            image,
            (
                "0=left outer | "
                "1=left inner | "
                "2=right inner | "
                "3=right outer"
            ),
            (15, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        output_path = (
            args.output_dir
            / (
                f"{sample_index:02d}_"
                f"{row['sample_id']}.jpg"
            )
        )

        cv2.imwrite(
            str(output_path),
            image,
        )

        active_slots = [
            i
            for i, slot in enumerate(
                slots
            )
            if slot is not None
        ]

        print(
            f"{sample_index:02d}: "
            f"{row['sample_id']} | "
            f"raw={len(raw_candidates)} | "
            f"forward={len(geometric_candidates)} | "
            f"merged={len(groups)} | "
            f"slots={active_slots}"
        )

    print(
        "\nSaved improved previews to:"
    )

    print(
        args.output_dir
    )


if __name__ == "__main__":
    main()
