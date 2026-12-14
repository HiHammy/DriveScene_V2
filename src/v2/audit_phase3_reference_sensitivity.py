"""Phase 3 reference-sensitivity audit.

This is not a learned occupancy benchmark. It stress-tests two representation
choices used by the conservative Phase 3 development reference:
  1) near-ground LiDAR height threshold used to support FREE cells,
  2) occupancy-grid resolution.

The audit uses only the two Phase 2 internal-validation scenes. The consumed
Phase 2 final holdout is not touched.

FREE support is conservative: a cell is supported only if a CAM_FRONT-visible
LiDAR return falls inside the chosen |z_ego| threshold. OCCUPIED support comes
from exact CAM_FRONT-visible nuScenes 3D annotation footprints. Their overlap is
therefore a useful warning signal: increasing FREE support by relaxing the
height threshold should not silently create many cells that exact object
footprints say are occupied.
"""
from pathlib import Path
import csv
import json

import cv2
import numpy as np
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box, LidarPointCloud
from nuscenes.utils.geometry_utils import BoxVisibility
from pyquaternion import Quaternion


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")
OUTDIR = ROOT / "results" / "v2" / "phase3_reference_sensitivity"

DEV_SCENES = {
    "scene-0655": "bebf5f5b2a674631ab5c88fd1aa9e87a",
    "scene-0796": "c5224b9b454b4ded9b5d2d2634bbda8a",
}
CONSUMED_HOLDOUT = {"scene-0103", "scene-0553"}

X_MIN, X_MAX = 0.0, 80.0
Y_MIN, Y_MAX = -25.0, 25.0
GROUND_THRESHOLDS_M = [0.10, 0.25, 0.50, 1.00]
RESOLUTIONS_M = [0.25, 0.50, 1.00]
FORWARD_BINS_M = [(0, 10), (10, 20), (20, 40), (40, 60), (60, 80)]


def rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=np.float64)[:, None]
    return R @ points + t


def inverse_rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=np.float64)[:, None]
    return R.T @ (points - t)


def global_to_ego(points_global, ego_pose):
    points = np.asarray(points_global, dtype=np.float64)
    one_point = points.ndim == 1
    if one_point:
        points = points[:, None]
    out = inverse_rotate_translate(
        points,
        ego_pose["rotation"],
        ego_pose["translation"],
    )
    return out[:, 0] if one_point else out


def visible_lidar_points_ego(nusc, sample):
    cam_token = sample["data"]["CAM_FRONT"]
    lidar_token = sample["data"]["LIDAR_TOP"]

    cam_data = nusc.get("sample_data", cam_token)
    lidar_data = nusc.get("sample_data", lidar_token)

    cam_calib = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )
    lidar_calib = nusc.get(
        "calibrated_sensor",
        lidar_data["calibrated_sensor_token"],
    )
    cam_ego = nusc.get("ego_pose", cam_data["ego_pose_token"])
    lidar_ego = nusc.get("ego_pose", lidar_data["ego_pose_token"])

    points = LidarPointCloud.from_file(
        str(DATAROOT / lidar_data["filename"])
    ).points[:3].astype(np.float64)

    # LIDAR sensor -> ego@LiDAR -> global -> ego@camera.
    points = rotate_translate(
        points,
        lidar_calib["rotation"],
        lidar_calib["translation"],
    )
    points = rotate_translate(
        points,
        lidar_ego["rotation"],
        lidar_ego["translation"],
    )
    points_ego = inverse_rotate_translate(
        points,
        cam_ego["rotation"],
        cam_ego["translation"],
    )

    # ego@camera -> CAM_FRONT optical frame -> image.
    points_cam = inverse_rotate_translate(
        points_ego,
        cam_calib["rotation"],
        cam_calib["translation"],
    )

    z_cam = points_cam[2]
    valid_depth = (z_cam > 1.0) & (z_cam < 80.0)
    points_cam = points_cam[:, valid_depth]
    points_ego = points_ego[:, valid_depth]

    K = np.asarray(cam_calib["camera_intrinsic"], dtype=np.float64)
    projected = K @ points_cam
    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    in_image = (
        (u >= 0)
        & (u < cam_data["width"])
        & (v >= 0)
        & (v < cam_data["height"])
    )

    return points_ego[:, in_image], cam_token, cam_ego


def grid_shape(resolution):
    rows = int(round((X_MAX - X_MIN) / resolution))
    cols = int(round((Y_MAX - Y_MIN) / resolution))
    return rows, cols


def points_to_cells(points_ego, resolution, z_threshold):
    rows, cols = grid_shape(resolution)

    x = points_ego[0]
    y = points_ego[1]
    z = points_ego[2]

    valid = (
        (np.abs(z) <= z_threshold)
        & (x >= X_MIN)
        & (x < X_MAX)
        & (y >= Y_MIN)
        & (y < Y_MAX)
    )

    x = x[valid]
    y = y[valid]

    if x.size == 0:
        return np.zeros((rows, cols), dtype=bool), 0

    rr = np.floor((x - X_MIN) / resolution).astype(np.int64)
    cc = np.floor((y - Y_MIN) / resolution).astype(np.int64)

    mask = np.zeros((rows, cols), dtype=bool)
    mask[rr, cc] = True
    return mask, int(x.size)


def occupied_footprint_mask(nusc, sample, cam_token, cam_ego, resolution):
    rows, cols = grid_shape(resolution)
    occupied = np.zeros((rows, cols), dtype=np.uint8)

    _, camera_boxes, _ = nusc.get_sample_data(
        cam_token,
        box_vis_level=BoxVisibility.ANY,
    )

    rasterized = 0

    for camera_box in camera_boxes:
        ann = nusc.get("sample_annotation", camera_box.token)

        global_box = Box(
            ann["translation"],
            ann["size"],
            Quaternion(ann["rotation"]),
            name=ann["category_name"],
            token=camera_box.token,
        )

        corners_ego = global_to_ego(
            global_box.bottom_corners(),
            cam_ego,
        )

        x = corners_ego[0]
        y = corners_ego[1]

        row_f = (x - X_MIN) / resolution
        col_f = (y - Y_MIN) / resolution

        if (
            np.all(row_f < 0)
            or np.all(row_f >= rows)
            or np.all(col_f < 0)
            or np.all(col_f >= cols)
        ):
            continue

        polygon = np.rint(
            np.column_stack([col_f, row_f])
        ).astype(np.int32)

        if polygon.shape != (4, 2):
            continue

        cv2.fillPoly(occupied, [polygon], 1)
        rasterized += 1

    return occupied.astype(bool), rasterized


def safe_div(a, b):
    return float(a / b) if b else 0.0


def main():
    if set(DEV_SCENES) & CONSUMED_HOLDOUT:
        raise AssertionError("Consumed holdout leaked into audit")

    OUTDIR.mkdir(parents=True, exist_ok=True)

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    dev_tokens = set(DEV_SCENES.values())
    samples = [
        s for s in nusc.sample
        if s["scene_token"] in dev_tokens
    ]

    if not samples:
        raise RuntimeError("No development samples found")

    rows = []
    range_rows = []

    print("=" * 92)
    print("PHASE 3 — REFERENCE SENSITIVITY AUDIT")
    print("=" * 92)
    print("Development scenes:", sorted(DEV_SCENES))
    print("Frames:", len(samples))
    print("Consumed Phase 2 holdout used: NO")
    print()

    for i, sample in enumerate(samples):
        points_ego, cam_token, cam_ego = visible_lidar_points_ego(
            nusc,
            sample,
        )

        occupied_by_resolution = {}

        for resolution in RESOLUTIONS_M:
            occupied, boxes = occupied_footprint_mask(
                nusc,
                sample,
                cam_token,
                cam_ego,
                resolution,
            )
            occupied_by_resolution[resolution] = (occupied, boxes)

            for threshold in GROUND_THRESHOLDS_M:
                free_support, support_points = points_to_cells(
                    points_ego,
                    resolution,
                    threshold,
                )

                total_cells = free_support.size
                support_cells = int(np.count_nonzero(free_support))
                occupied_cells = int(np.count_nonzero(occupied))
                conflicts = int(
                    np.count_nonzero(free_support & occupied)
                )

                rows.append(
                    {
                        "sample_token": sample["token"],
                        "resolution_m": resolution,
                        "ground_abs_z_max_m": threshold,
                        "camera_visible_lidar_points": int(points_ego.shape[1]),
                        "near_ground_support_points": support_points,
                        "free_support_cells": support_cells,
                        "free_support_area_m2": support_cells * resolution * resolution,
                        "free_support_fraction": safe_div(
                            support_cells,
                            total_cells,
                        ),
                        "occupied_cells": occupied_cells,
                        "visible_boxes_rasterized": boxes,
                        "free_occupied_conflict_cells": conflicts,
                        "conflict_fraction_of_free_support": safe_div(
                            conflicts,
                            support_cells,
                        ),
                    }
                )

        # Range breakdown only for the candidate canonical choice.
        resolution = 0.50
        threshold = 0.25
        free_support, _ = points_to_cells(
            points_ego,
            resolution,
            threshold,
        )

        for low, high in FORWARD_BINS_M:
            r0 = int(np.floor((low - X_MIN) / resolution))
            r1 = int(np.floor((high - X_MIN) / resolution))
            sub = free_support[r0:r1]
            range_rows.append(
                {
                    "sample_token": sample["token"],
                    "range_min_m": low,
                    "range_max_m": high,
                    "free_support_cells": int(np.count_nonzero(sub)),
                    "cells_in_bin": int(sub.size),
                    "free_support_fraction": safe_div(
                        np.count_nonzero(sub),
                        sub.size,
                    ),
                }
            )

        if (i + 1) % 20 == 0 or i + 1 == len(samples):
            print(
                f"Processed {i + 1}/{len(samples)} frames"
            )

    per_frame_path = OUTDIR / "per_frame_sensitivity.csv"
    with per_frame_path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    range_path = OUTDIR / "candidate_range_breakdown.csv"
    with range_path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=range_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(range_rows)

    aggregate = []

    for resolution in RESOLUTIONS_M:
        for threshold in GROUND_THRESHOLDS_M:
            subset = [
                r for r in rows
                if (
                    r["resolution_m"] == resolution
                    and r["ground_abs_z_max_m"] == threshold
                )
            ]

            aggregate.append(
                {
                    "resolution_m": resolution,
                    "ground_abs_z_max_m": threshold,
                    "frames": len(subset),
                    "mean_free_support_fraction": float(
                        np.mean(
                            [r["free_support_fraction"] for r in subset]
                        )
                    ),
                    "median_free_support_fraction": float(
                        np.median(
                            [r["free_support_fraction"] for r in subset]
                        )
                    ),
                    "mean_free_support_area_m2": float(
                        np.mean(
                            [r["free_support_area_m2"] for r in subset]
                        )
                    ),
                    "mean_conflict_cells": float(
                        np.mean(
                            [r["free_occupied_conflict_cells"] for r in subset]
                        )
                    ),
                    "mean_conflict_fraction_of_free_support": float(
                        np.mean(
                            [r["conflict_fraction_of_free_support"] for r in subset]
                        )
                    ),
                    "mean_near_ground_support_points": float(
                        np.mean(
                            [r["near_ground_support_points"] for r in subset]
                        )
                    ),
                }
            )

    range_summary = []
    for low, high in FORWARD_BINS_M:
        subset = [
            r for r in range_rows
            if r["range_min_m"] == low
        ]
        range_summary.append(
            {
                "range_m": f"{low}-{high}",
                "mean_free_support_fraction": float(
                    np.mean(
                        [r["free_support_fraction"] for r in subset]
                    )
                ),
                "median_free_support_fraction": float(
                    np.median(
                        [r["free_support_fraction"] for r in subset]
                    )
                ),
            }
        )

    summary = {
        "audit": "Phase 3 conservative reference sensitivity",
        "dataset": "nuScenes v1.0-mini",
        "development_scenes": sorted(DEV_SCENES),
        "consumed_phase2_holdout_reused": False,
        "bounds_m": {
            "x_forward": [X_MIN, X_MAX],
            "y_left": [Y_MIN, Y_MAX],
        },
        "aggregate": aggregate,
        "candidate_0p5m_0p25m_range_breakdown": range_summary,
        "claim_boundary": (
            "This audit does not estimate occupancy accuracy. It measures how "
            "the conservative sparse FREE-support reference changes with grid "
            "resolution and near-ground height threshold, and how often those "
            "FREE-supported cells overlap exact visible nuScenes object "
            "footprints. Unsupported space remains UNKNOWN."
        ),
    }

    summary_path = OUTDIR / "sensitivity_summary.json"
    with summary_path.open("w") as f:
        json.dump(summary, f, indent=2)

    print()
    print("AGGREGATE SENSITIVITY")
    print(
        "res(m)  zthr(m)  free_frac  free_area(m2)  conflict/free"
    )

    for r in aggregate:
        print(
            f"{r['resolution_m']:>5.2f}   "
            f"{r['ground_abs_z_max_m']:>5.2f}    "
            f"{r['mean_free_support_fraction']:>8.4f}    "
            f"{r['mean_free_support_area_m2']:>10.2f}    "
            f"{r['mean_conflict_fraction_of_free_support']:>8.4f}"
        )

    print()
    print("CANDIDATE 0.5 m GRID / |z| <= 0.25 m SUPPORT BY RANGE")

    for r in range_summary:
        print(
            f"{r['range_m']:>8} m: "
            f"mean support fraction="
            f"{r['mean_free_support_fraction']:.4f}"
        )

    print()
    print("Saved:", summary_path)
    print("Saved:", per_frame_path)
    print("Saved:", range_path)
    print("Consumed Phase 2 holdout used: NO")


if __name__ == "__main__":
    main()
