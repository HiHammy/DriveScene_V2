import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"


def get_objects(data):
    frames = data.get("frames", [])
    if frames:
        return frames[0].get("objects", [])
    return data.get("objects", [])


def is_candidate(obj):
    category = obj.get("category", "")
    attrs = obj.get("attributes", {})

    return (
        category.startswith("lane/")
        and category != "lane/crosswalk"
        and attrs.get("direction") == "parallel"
    )


def get_points(obj):
    points = []

    for p in obj.get("poly2d", []):
        if isinstance(p, list) and len(p) >= 2:
            points.append((float(p[0]), float(p[1])))

    return points


def classify(points):
    if len(points) < 2:
        return "too_few_points"

    ys = np.array([p[1] for p in points], dtype=np.float64)
    dy = np.diff(ys)

    # CLRerNet wants strictly descending y.
    if np.all(dy < 0):
        return "compatible_as_is"

    # Reversing a monotonically increasing annotation is harmless.
    if np.all(dy > 0):
        return "compatible_if_reversed"

    # Equal-y samples violate the strict monotonic requirement.
    if np.any(dy == 0):
        return "duplicate_y"

    # Changes direction in y: cannot be represented cleanly as x=f(y).
    return "non_monotonic"


def main():
    with MANIFEST.open() as f:
        rows = [
            row
            for row in csv.DictReader(f)
            if row["split"] in {"train", "dev"}
        ]

    lane_counts = Counter()

    total_lanes = 0
    compatible_lanes = 0

    images_with_candidates = 0
    images_all_compatible = 0
    images_with_incompatible = 0

    incompatible_examples = []

    for index, row in enumerate(rows, start=1):
        label_path = Path(row["label_path"])

        if not label_path.is_absolute():
            label_path = ROOT / label_path

        with label_path.open() as f:
            data = json.load(f)

        image_statuses = []

        for obj in get_objects(data):
            if not is_candidate(obj):
                continue

            points = get_points(obj)

            if len(points) < 2:
                continue

            status = classify(points)

            lane_counts[status] += 1
            total_lanes += 1
            image_statuses.append(status)

            if status in {
                "compatible_as_is",
                "compatible_if_reversed",
            }:
                compatible_lanes += 1

            elif len(incompatible_examples) < 20:
                incompatible_examples.append(
                    (
                        row["sample_id"],
                        obj.get("category", ""),
                        status,
                        len(points),
                    )
                )

        if image_statuses:
            images_with_candidates += 1

            all_ok = all(
                status in {
                    "compatible_as_is",
                    "compatible_if_reversed",
                }
                for status in image_statuses
            )

            if all_ok:
                images_all_compatible += 1
            else:
                images_with_incompatible += 1

        if index % 1000 == 0:
            print(f"Processed {index}/{len(rows)}")

    print("\n========================================")
    print("CLRerNet / BDD100K Geometry Audit")
    print("========================================")

    print("Images audited:", len(rows))
    print("Candidate lane polylines:", total_lanes)

    print("\nPolyline compatibility:")

    for status, count in lane_counts.items():
        pct = 100.0 * count / total_lanes if total_lanes else 0.0
        print(f"  {status:24s}: {count:6d} ({pct:6.2f}%)")

    compatible_pct = (
        100.0 * compatible_lanes / total_lanes
        if total_lanes
        else 0.0
    )

    print(
        f"\nCLRerNet-compatible after optional reversal: "
        f"{compatible_lanes}/{total_lanes} "
        f"({compatible_pct:.2f}%)"
    )

    print("\nImage-level compatibility:")
    print("  Images with candidate lanes:", images_with_candidates)

    if images_with_candidates:
        print(
            "  All lanes compatible:",
            images_all_compatible,
            f"({100 * images_all_compatible / images_with_candidates:.2f}%)",
        )

        print(
            "  At least one incompatible lane:",
            images_with_incompatible,
            f"({100 * images_with_incompatible / images_with_candidates:.2f}%)",
        )

    print("\nFirst incompatible examples:")

    for sample_id, category, status, n_points in incompatible_examples:
        print(
            f"  {sample_id} | "
            f"{category} | "
            f"{status} | "
            f"points={n_points}"
        )


if __name__ == "__main__":
    main()
