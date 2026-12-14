"""Diagnose depth-only FREE conflicts against visible nuScenes object footprints.

This is a development-only failure analysis for the frozen Phase 3 Gate 2B
baseline (pixel stride 4, |z_ego| <= 0.25 m).  It asks which object classes and
ranges most often receive erroneous FREE support.
"""
from pathlib import Path
import csv
import json
import time
from collections import defaultdict

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box
from nuscenes.utils.geometry_utils import BoxVisibility
from pyquaternion import Quaternion

import evaluate_phase3_depth_only_free_space as base


ROOT = Path(__file__).resolve().parents[2]
OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase3_depth_only_conflicts"
)

PIXEL_STRIDE = 4
GROUND_Z_MAX_M = 0.25
RANGE_BINS_M = [
    (0.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]


def global_to_ego(points_global, ego_pose):
    points = np.asarray(
        points_global,
        dtype=np.float64,
    )
    one_point = points.ndim == 1

    if one_point:
        points = points[:, None]

    R_global_from_ego = Quaternion(
        ego_pose["rotation"]
    ).rotation_matrix
    t_global_ego = np.asarray(
        ego_pose["translation"],
        dtype=np.float64,
    )[:, None]

    out = R_global_from_ego.T @ (
        points - t_global_ego
    )

    return out[:, 0] if one_point else out


def footprint_mask(
    ann,
    ego_pose,
    spec,
):
    box = Box(
        ann["translation"],
        ann["size"],
        Quaternion(ann["rotation"]),
        name=ann["category_name"],
        token=ann["token"],
    )

    corners = global_to_ego(
        box.bottom_corners(),
        ego_pose,
    )

    x = corners[0]
    y = corners[1]

    row_f = (
        (x - spec.x_min_m)
        / spec.resolution_m
    )
    col_f = (
        (y - spec.y_min_m)
        / spec.resolution_m
    )

    if (
        np.all(row_f < 0)
        or np.all(row_f >= spec.rows)
        or np.all(col_f < 0)
        or np.all(col_f >= spec.cols)
    ):
        return None

    polygon = np.rint(
        np.column_stack(
            [col_f, row_f]
        )
    ).astype(np.int32)

    if polygon.shape != (4, 2):
        return None

    mask = np.zeros(
        spec.shape,
        dtype=np.uint8,
    )
    cv2.fillPoly(
        mask,
        [polygon],
        1,
    )

    return mask.astype(bool)


def range_label(x_forward):
    for low, high in RANGE_BINS_M:
        if low <= x_forward < high:
            return f"{int(low)}-{int(high)}"
    return "outside"


def safe_div(a, b):
    return float(a / b) if b else float("nan")


def aggregate(rows, key):
    grouped = defaultdict(list)

    for row in rows:
        grouped[row[key]].append(row)

    out = []

    for value, subset in sorted(
        grouped.items(),
        key=lambda item: item[0],
    ):
        footprint_cells = sum(
            r["footprint_cells"]
            for r in subset
        )
        conflict_cells = sum(
            r["false_free_cells"]
            for r in subset
        )
        boxes_with_conflict = sum(
            r["false_free_cells"] > 0
            for r in subset
        )

        per_box = np.asarray(
            [
                r["false_free_fraction"]
                for r in subset
                if np.isfinite(
                    r["false_free_fraction"]
                )
            ],
            dtype=np.float64,
        )

        out.append(
            {
                key: value,
                "boxes": len(subset),
                "boxes_with_any_false_free": int(
                    boxes_with_conflict
                ),
                "boxes_with_any_false_free_fraction": (
                    boxes_with_conflict
                    / len(subset)
                ),
                "total_footprint_cells": int(
                    footprint_cells
                ),
                "total_false_free_cells": int(
                    conflict_cells
                ),
                "cell_weighted_false_free_fraction": (
                    safe_div(
                        conflict_cells,
                        footprint_cells,
                    )
                ),
                "mean_per_box_false_free_fraction": (
                    float(np.mean(per_box))
                    if len(per_box)
                    else None
                ),
                "median_per_box_false_free_fraction": (
                    float(np.median(per_box))
                    if len(per_box)
                    else None
                ),
            }
        )

    return out


def main():
    config = base.load_config()
    spec = base.make_grid_spec(config)

    dev_names = {
        s["name"]
        for s in config[
            "development_scenes"
        ]
    }
    consumed = set(
        config[
            "consumed_phase2_holdout_scenes"
        ]
    )

    if dev_names & consumed:
        raise AssertionError(
            "Consumed holdout leaked"
        )

    dev_tokens = {
        s["token"]
        for s in config[
            "development_scenes"
        ]
    }

    nusc = NuScenes(
        version=config["dataset"].split(
            "nuScenes "
        )[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [
        s for s in nusc.sample
        if s["scene_token"] in dev_tokens
    ]

    if not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA expected"
        )

    model, checkpoint = base.make_depth_model(
        Path("/home/michael/DriveScene"),
        "cuda",
    )

    rows = []
    t0 = time.perf_counter()

    print("=" * 92)
    print(
        "PHASE 3 — DEPTH-ONLY FALSE-FREE "
        "CONFLICT DIAGNOSTIC"
    )
    print("=" * 92)
    print("Frames:", len(samples))
    print(
        "Baseline: stride",
        PIXEL_STRIDE,
        "|z_ego| <=",
        GROUND_Z_MAX_M,
    )
    print(
        "Consumed Phase 2 holdout used: NO"
    )
    print()

    for i, sample in enumerate(samples):
        cam_token = sample["data"][
            "CAM_FRONT"
        ]
        cam_data = nusc.get(
            "sample_data",
            cam_token,
        )
        calib = nusc.get(
            "calibrated_sensor",
            cam_data[
                "calibrated_sensor_token"
            ],
        )
        ego_pose = nusc.get(
            "ego_pose",
            cam_data["ego_pose_token"],
        )

        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        image_path = (
            Path(config["dataroot"])
            / cam_data["filename"]
        )
        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            raise FileNotFoundError(
                image_path
            )

        depth = base.predict_depth(
            model,
            image,
        )

        pred_free, _ = (
            base.camera_depth_to_ego_free_cells(
                depth,
                K,
                calib,
                spec,
                PIXEL_STRIDE,
                GROUND_Z_MAX_M,
                1.0,
                80.0,
            )
        )

        _, boxes_cam, _ = (
            nusc.get_sample_data(
                cam_token,
                box_vis_level=(
                    BoxVisibility.ANY
                ),
            )
        )

        for camera_box in boxes_cam:
            ann = nusc.get(
                "sample_annotation",
                camera_box.token,
            )

            mask = footprint_mask(
                ann,
                ego_pose,
                spec,
            )

            if mask is None:
                continue

            footprint_cells = int(
                np.count_nonzero(mask)
            )
            if footprint_cells == 0:
                continue

            false_free_cells = int(
                np.count_nonzero(
                    pred_free & mask
                )
            )

            center_ego = global_to_ego(
                ann["translation"],
                ego_pose,
            )
            x_forward = float(
                center_ego[0]
            )
            y_left = float(
                center_ego[1]
            )

            rows.append(
                {
                    "sample_token": (
                        sample["token"]
                    ),
                    "annotation_token": (
                        camera_box.token
                    ),
                    "category": (
                        ann["category_name"]
                    ),
                    "x_forward_m": x_forward,
                    "y_left_m": y_left,
                    "range_bin_m": (
                        range_label(x_forward)
                    ),
                    "footprint_cells": (
                        footprint_cells
                    ),
                    "false_free_cells": (
                        false_free_cells
                    ),
                    "false_free_fraction": (
                        false_free_cells
                        / footprint_cells
                    ),
                }
            )

        if (
            i == 0
            or (i + 1) % 10 == 0
            or i + 1 == len(samples)
        ):
            print(
                f"Processed {i + 1}/{len(samples)} "
                f"| visible footprints={len(rows)}",
                flush=True,
            )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    per_box_path = (
        OUTDIR / "per_box_conflicts.csv"
    )
    with per_box_path.open(
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    by_category = aggregate(
        rows,
        "category",
    )
    by_range = aggregate(
        rows,
        "range_bin_m",
    )

    summary = {
        "experiment": (
            "Phase 3 depth-only false-FREE "
            "conflict diagnostic"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(
            dev_names
        ),
        "frames": len(samples),
        "baseline": {
            "pixel_stride": PIXEL_STRIDE,
            "ground_abs_z_max_m": (
                GROUND_Z_MAX_M
            ),
            "checkpoint": str(
                checkpoint
            ),
        },
        "consumed_phase2_holdout_reused": (
            False
        ),
        "visible_footprints": len(rows),
        "by_category": by_category,
        "by_range": by_range,
        "elapsed_seconds": (
            time.perf_counter() - t0
        ),
        "claim_boundary": (
            "False-FREE conflicts are measured "
            "against exact visible nuScenes 3D "
            "annotation footprints. This isolates "
            "where the depth-only ground filter "
            "collides with known occupied space; "
            "it is not a complete dense occupancy "
            "accuracy metric."
        ),
    }

    summary_path = (
        OUTDIR / "conflict_summary.json"
    )
    with summary_path.open("w") as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print("TOP CATEGORY CONFLICTS")
    print(
        "category | boxes | any_conflict | "
        "cell_weighted_conflict"
    )

    for row in sorted(
        by_category,
        key=lambda r: (
            r[
                "cell_weighted_false_free_fraction"
            ]
            if np.isfinite(
                r[
                    "cell_weighted_false_free_fraction"
                ]
            )
            else -1
        ),
        reverse=True,
    ):
        print(
            f"{row['category']} | "
            f"{row['boxes']} | "
            f"{row['boxes_with_any_false_free_fraction']:.3f} | "
            f"{row['cell_weighted_false_free_fraction']:.3f}"
        )

    print()
    print("BY RANGE")

    for row in by_range:
        print(
            f"{row['range_bin_m']} m | "
            f"boxes={row['boxes']} | "
            f"any={row['boxes_with_any_false_free_fraction']:.3f} | "
            f"cell={row['cell_weighted_false_free_fraction']:.3f}"
        )

    print()
    print(
        "Consumed Phase 2 holdout used: NO"
    )
    print("Saved:", summary_path)
    print("Saved:", per_box_path)


if __name__ == "__main__":
    main()
