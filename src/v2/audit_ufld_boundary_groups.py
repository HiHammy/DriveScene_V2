import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"

SAMPLE_Y_FRACTIONS = [0.50, 0.56, 0.62, 0.68, 0.74, 0.80]
DUPLICATE_DISTANCE_PX = 45.0


def get_objects(data):
    frames = data.get("frames", [])
    if frames:
        return frames[0].get("objects", [])
    return data.get("objects", [])


def get_vertices(obj):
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


def is_candidate(obj):
    category = obj.get("category", "")
    attrs = obj.get("attributes", {})

    return (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and attrs.get("direction") == "parallel"
    )


def interpolate_x(vertices, target_y):
    hits = []

    for i in range(len(vertices) - 1):
        x1, y1 = vertices[i]
        x2, y2 = vertices[i + 1]

        if y1 == y2:
            continue

        if min(y1, y2) <= target_y <= max(y1, y2):
            t = (target_y - y1) / (y2 - y1)
            x = x1 + t * (x2 - x1)
            hits.append(float(x))

    if not hits:
        return None

    return float(np.mean(hits))


def lane_distance(a, b, image_height=720):
    differences = []

    for fraction in SAMPLE_Y_FRACTIONS:
        y = fraction * image_height

        xa = interpolate_x(a, y)
        xb = interpolate_x(b, y)

        if xa is not None and xb is not None:
            differences.append(abs(xa - xb))

    if len(differences) < 2:
        return None

    return float(np.mean(differences))


def count_groups(lanes):
    n = len(lanes)

    if n == 0:
        return 0

    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(a, b):
        ra = find(a)
        rb = find(b)

        if ra != rb:
            parent[rb] = ra

    for i in range(n):
        for j in range(i + 1, n):
            distance = lane_distance(
                lanes[i],
                lanes[j],
            )

            if (
                distance is not None
                and distance <= DUPLICATE_DISTANCE_PX
            ):
                union(i, j)

    return len(
        {
            find(i)
            for i in range(n)
        }
    )


def main():
    with MANIFEST.open() as f:
        rows = [
            row
            for row in csv.DictReader(f)
            if row["split"] in {"train", "dev"}
        ]

    raw_distribution = Counter()
    merged_distribution = Counter()

    raw_over_four = 0
    merged_over_four = 0

    max_merged = 0
    max_examples = []

    for index, row in enumerate(rows, start=1):
        label_path = Path(row["label_path"])

        if not label_path.is_absolute():
            label_path = ROOT / label_path

        with label_path.open() as f:
            data = json.load(f)

        lanes = []

        for obj in get_objects(data):
            if not is_candidate(obj):
                continue

            vertices = get_vertices(obj)

            if len(vertices) >= 2:
                lanes.append(vertices)

        raw_count = len(lanes)
        merged_count = count_groups(lanes)

        raw_distribution[raw_count] += 1
        merged_distribution[merged_count] += 1

        if raw_count > 4:
            raw_over_four += 1

        if merged_count > 4:
            merged_over_four += 1

        if merged_count > max_merged:
            max_merged = merged_count
            max_examples = [row["sample_id"]]

        elif merged_count == max_merged:
            max_examples.append(row["sample_id"])

        if index % 1000 == 0:
            print(f"Processed {index}/{len(rows)}")

    total = len(rows)

    print("\n========================================")
    print("UFLD Boundary Group Audit")
    print("========================================")
    print("Images:", total)

    print(
        f"Raw >4: {raw_over_four} "
        f"({100 * raw_over_four / total:.2f}%)"
    )

    print(
        f"Merged >4: {merged_over_four} "
        f"({100 * merged_over_four / total:.2f}%)"
    )

    print(
        "Maximum merged boundaries:",
        max_merged,
    )

    print("\nMerged-boundary distribution:")

    for count in sorted(merged_distribution):
        n = merged_distribution[count]

        print(
            f"{count:2d}: "
            f"{n:4d} images "
            f"({100 * n / total:5.2f}%)"
        )

    print("\nMaximum-count examples:")

    for sample_id in max_examples[:10]:
        print(" ", sample_id)


if __name__ == "__main__":
    main()
