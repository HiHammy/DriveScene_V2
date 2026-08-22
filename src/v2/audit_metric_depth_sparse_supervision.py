from pathlib import Path
from collections import defaultdict
import csv
import json
import sys

import numpy as np
from nuscenes.nuscenes import NuScenes


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

SPLIT_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_metric_calibration_split.json"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_sparse_supervision_audit"
)

DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

GRID_ROWS = 4
GRID_COLS = 8

sys.path.insert(0, str(ROOT / "src" / "v2"))

from evaluate_metric_depth_development_lidar import (
    project_lidar_to_camera,
)


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    training_scenes = split["calibration_scenes"]
    validation_scenes = split["internal_validation_scenes"]
    holdout_scenes = split["final_evaluation_holdout"]

    training_tokens = {
        s["token"]
        for s in training_scenes
    }

    validation_tokens = {
        s["token"]
        for s in validation_scenes
    }

    holdout_tokens = {
        s["token"]
        for s in holdout_scenes
    }

    # Leakage protection.
    assert training_tokens.isdisjoint(validation_tokens)
    assert training_tokens.isdisjoint(holdout_tokens)
    assert validation_tokens.isdisjoint(holdout_tokens)

    scene_name = {
        s["token"]: s["name"]
        for s in training_scenes
    }

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    training_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"] in training_tokens
    ]

    # Absolutely no validation or holdout samples allowed here.
    assert not any(
        sample["scene_token"] in validation_tokens
        for sample in training_samples
    )

    assert not any(
        sample["scene_token"] in holdout_tokens
        for sample in training_samples
    )

    frame_rows = []
    all_depths = []

    grid_counts = np.zeros(
        (GRID_ROWS, GRID_COLS),
        dtype=np.int64,
    )

    scene_points = defaultdict(int)
    scene_frames = defaultdict(int)

    total_pixels = 0

    print("=" * 88)
    print("PHASE 2 SPARSE METRIC-DEPTH SUPERVISION AUDIT")
    print("=" * 88)
    print("Training/calibration scenes:", len(training_tokens))
    print("Training CAM_FRONT frames:", len(training_samples))
    print("Internal-validation scenes touched: 0")
    print("Final-holdout scenes touched: 0")
    print()

    for index, sample in enumerate(training_samples, start=1):
        cam_token = sample["data"]["CAM_FRONT"]

        cam_data = nusc.get(
            "sample_data",
            cam_token,
        )

        calib = nusc.get(
            "calibrated_sensor",
            cam_data["calibrated_sensor_token"],
        )

        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        width = int(cam_data["width"])
        height = int(cam_data["height"])

        lidar_depth = project_lidar_to_camera(
            nusc,
            sample,
            (height, width, 3),
            K,
        )

        depths = np.asarray(
            list(lidar_depth.values()),
            dtype=np.float64,
        )

        point_count = len(depths)

        if point_count == 0:
            raise RuntimeError(
                f"No projected LiDAR points for sample {sample['token']}"
            )

        total_pixels += width * height
        all_depths.extend(depths.tolist())

        scene = scene_name[sample["scene_token"]]
        scene_points[scene] += point_count
        scene_frames[scene] += 1

        occupied_cells = set()

        for (x, y), depth in lidar_depth.items():
            col = min(
                GRID_COLS - 1,
                int(x * GRID_COLS / width),
            )

            row = min(
                GRID_ROWS - 1,
                int(y * GRID_ROWS / height),
            )

            grid_counts[row, col] += 1
            occupied_cells.add((row, col))

        bin_counts = {}

        for low, high in DEPTH_BINS:
            count = int(
                np.sum(
                    (depths >= low)
                    & (depths < high)
                )
            )

            bin_counts[
                f"{int(low)}_{int(high)}m"
            ] = count

        frame_rows.append(
            {
                "scene": scene,
                "sample_token": sample["token"],
                "projected_lidar_points": point_count,
                "supervised_pixel_percent": (
                    100.0
                    * point_count
                    / (width * height)
                ),
                "occupied_grid_cells": len(
                    occupied_cells
                ),
                "total_grid_cells": (
                    GRID_ROWS * GRID_COLS
                ),
                "median_depth_m": float(
                    np.median(depths)
                ),
                **bin_counts,
            }
        )

        if (
            index == 1
            or index % 50 == 0
            or index == len(training_samples)
        ):
            print(
                f"Processed {index}/"
                f"{len(training_samples)} frames"
            )

    all_depths = np.asarray(
        all_depths,
        dtype=np.float64,
    )

    counts_per_frame = np.asarray(
        [
            row["projected_lidar_points"]
            for row in frame_rows
        ],
        dtype=np.float64,
    )

    densities = np.asarray(
        [
            row["supervised_pixel_percent"]
            for row in frame_rows
        ],
        dtype=np.float64,
    )

    occupied_cells = np.asarray(
        [
            row["occupied_grid_cells"]
            for row in frame_rows
        ],
        dtype=np.float64,
    )

    total_points = int(len(all_depths))

    print()
    print("=" * 88)
    print("SUPERVISION DENSITY")
    print("=" * 88)

    print(f"Total projected metric labels: {total_points:,}")
    print(
        f"Mean points/frame:             "
        f"{np.mean(counts_per_frame):.1f}"
    )
    print(
        f"Median points/frame:           "
        f"{np.median(counts_per_frame):.1f}"
    )
    print(
        f"Minimum points/frame:          "
        f"{np.min(counts_per_frame):.0f}"
    )
    print(
        f"Maximum points/frame:          "
        f"{np.max(counts_per_frame):.0f}"
    )
    print(
        f"Mean supervised pixels/frame:  "
        f"{np.mean(densities):.4f}%"
    )

    print()
    print("=" * 88)
    print("TRUE DEPTH DISTRIBUTION")
    print("=" * 88)

    for low, high in DEPTH_BINS:
        count = int(
            np.sum(
                (all_depths >= low)
                & (all_depths < high)
            )
        )

        pct = 100.0 * count / total_points

        print(
            f"{low:>2.0f}-{high:<2.0f} m:"
            f"  {count:>9,}"
            f"  ({pct:6.2f}%)"
        )

    print()
    print("Depth percentiles:")

    for percentile in [5, 25, 50, 75, 95]:
        value = np.percentile(
            all_depths,
            percentile,
        )

        print(
            f"  P{percentile:<2}: "
            f"{value:6.2f} m"
        )

    print()
    print("=" * 88)
    print("SPATIAL COVERAGE")
    print("=" * 88)

    print(
        f"Image divided into "
        f"{GRID_ROWS} rows x {GRID_COLS} columns "
        f"({GRID_ROWS * GRID_COLS} cells)."
    )

    print(
        f"Mean occupied cells/frame: "
        f"{np.mean(occupied_cells):.2f}/"
        f"{GRID_ROWS * GRID_COLS}"
    )

    print(
        f"Median occupied cells/frame: "
        f"{np.median(occupied_cells):.0f}/"
        f"{GRID_ROWS * GRID_COLS}"
    )

    print()
    print(
        "Aggregate percentage of LiDAR supervision "
        "in each image-grid cell:"
    )
    print(
        "(top image row first; bottom image row last)"
    )
    print()

    grid_percent = (
        100.0 * grid_counts / grid_counts.sum()
    )

    for row in grid_percent:
        print(
            "  "
            + " ".join(
                f"{value:6.2f}%"
                for value in row
            )
        )

    print()
    print("=" * 88)
    print("PER-SCENE SUPERVISION")
    print("=" * 88)

    scene_summary = {}

    for scene in sorted(scene_frames):
        frames = scene_frames[scene]
        points = scene_points[scene]

        mean_points = points / frames

        scene_summary[scene] = {
            "frames": frames,
            "projected_lidar_points": points,
            "mean_points_per_frame": mean_points,
        }

        print(
            f"{scene}: "
            f"frames={frames:<3} "
            f"points={points:>8,} "
            f"mean/frame={mean_points:7.1f}"
        )

    frame_csv = (
        OUTDIR
        / "training_frame_supervision.csv"
    )

    with open(frame_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=frame_rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(frame_rows)

    summary = {
        "dataset": "nuScenes v1.0-mini",
        "purpose": (
            "Audit sparse projected LIDAR_TOP supervision "
            "for CAM_FRONT metric-depth fine-tuning."
        ),
        "training_scene_count": len(training_tokens),
        "training_frame_count": len(training_samples),
        "internal_validation_scenes_touched": 0,
        "final_holdout_scenes_touched": 0,
        "total_projected_metric_labels": total_points,
        "points_per_frame": {
            "mean": float(np.mean(counts_per_frame)),
            "median": float(np.median(counts_per_frame)),
            "min": int(np.min(counts_per_frame)),
            "max": int(np.max(counts_per_frame)),
        },
        "supervised_pixel_percent_per_frame": {
            "mean": float(np.mean(densities)),
            "median": float(np.median(densities)),
        },
        "occupied_grid_cells_per_frame": {
            "grid_rows": GRID_ROWS,
            "grid_cols": GRID_COLS,
            "mean": float(np.mean(occupied_cells)),
            "median": float(np.median(occupied_cells)),
        },
        "depth_percentiles_m": {
            f"p{p}": float(
                np.percentile(all_depths, p)
            )
            for p in [5, 25, 50, 75, 95]
        },
        "scene_summary": scene_summary,
        "aggregate_grid_percent": (
            grid_percent.tolist()
        ),
    }

    summary_path = (
        OUTDIR
        / "training_supervision_summary.json"
    )

    with open(summary_path, "w") as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print("Saved:", frame_csv)
    print("Saved:", summary_path)

    print()
    print("NO DEPTH MODEL WAS RUN.")
    print("INTERNAL VALIDATION WAS NOT USED.")
    print("FINAL HOLDOUT WAS NOT USED.")


if __name__ == "__main__":
    main()
