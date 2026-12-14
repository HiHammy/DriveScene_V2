"""Phase 3 Gate 3A: actor-associated OCCUPIED measurement baseline.

Purpose
-------
Convert the frozen Phase 2 object-associated visible-surface metric measurement
into an ego-centric occupancy-grid observation.

This first Gate 3A experiment intentionally uses exact nuScenes 2D projected
actor boxes as *measurement-region scaffolding*. It isolates metric-depth and
camera->ego geometry from detector error. Gate 3B will replace the 2D box
source with YOLOv8m detections.

Representation contract
-----------------------
Phase 2 does NOT provide a trustworthy physical actor center or full footprint.
Therefore Gate 3A marks one grid cell as OCCUPIED EVIDENCE at the predicted
object-associated visible-surface measurement. It does not hallucinate an
entire car-sized rectangle around that point.

Evaluation
----------
For each eligible visible actor:
- estimate object-associated depth from the central image-box patch,
- backproject to camera XYZ,
- transform camera XYZ into ego XYZ,
- mark the corresponding BEV cell as occupied evidence,
- compare the continuous predicted ego XY point against the exact nuScenes
  oriented ground footprint.

Primary metrics:
- valid measurement rate,
- predicted point inside true footprint rate,
- distance-to-footprint when outside,
- occupied-grid cell precision against exact footprints,
- breakdown by object class and forward range.

The consumed Phase 2 final holdout is never used.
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
from shapely.geometry import Point, Polygon

import evaluate_phase3_depth_only_free_space as base


ROOT = Path(__file__).resolve().parents[2]
OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase3_actor_occupied_measurements"
)

MAX_DEPTH_M = 80.0

RANGE_BINS_M = [
    (0.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

# Categories that have a plausible mapping to the intended standard COCO
# YOLOv8m actor detector. Construction vehicles / trailers are retained because
# a COCO detector may reasonably map them to truck-like classes, but the exact
# Gate 3B mapping will be documented separately.
ELIGIBLE_PREFIXES = (
    "vehicle.",
    "human.pedestrian.",
)

EXCLUDED_EXACT = {
    "vehicle.ego",
}


def project_camera_box_to_2d(
    box,
    K,
    width,
    height,
):
    corners = box.corners()

    if np.any(corners[2] <= 1.0):
        return None

    projected = K @ corners
    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    x1 = float(
        np.clip(np.min(u), 0, width - 1)
    )
    x2 = float(
        np.clip(np.max(u), 0, width - 1)
    )
    y1 = float(
        np.clip(np.min(v), 0, height - 1)
    )
    y2 = float(
        np.clip(np.max(v), 0, height - 1)
    )

    if x2 <= x1 or y2 <= y1:
        return None

    return x1, y1, x2, y2


def robust_object_depth(depth_map, bbox):
    x1, y1, x2, y2 = bbox

    u = 0.5 * (x1 + x2)
    v = 0.5 * (y1 + y2)

    box_w = x2 - x1
    box_h = y2 - y1

    radius = int(
        np.clip(
            0.10 * min(box_w, box_h),
            3,
            12,
        )
    )

    cx = int(round(u))
    cy = int(round(v))

    h, w = depth_map.shape

    xa = max(0, cx - radius)
    xb = min(w, cx + radius + 1)
    ya = max(0, cy - radius)
    yb = min(h, cy + radius + 1)

    patch = depth_map[ya:yb, xa:xb]
    valid = (
        np.isfinite(patch)
        & (patch > 0)
        & (patch <= MAX_DEPTH_M)
    )

    if not np.any(valid):
        return None

    z = float(np.median(patch[valid]))
    return u, v, z, radius


def camera_measurement_to_ego(
    u,
    v,
    z,
    K,
    calibrated_sensor,
):
    fx = float(K[0, 0])
    fy = float(K[1, 1])
    cx = float(K[0, 2])
    cy = float(K[1, 2])

    x_cam = (u - cx) * z / fx
    y_cam = (v - cy) * z / fy

    p_cam = np.asarray(
        [x_cam, y_cam, z],
        dtype=np.float64,
    )

    R = Quaternion(
        calibrated_sensor["rotation"]
    ).rotation_matrix
    t = np.asarray(
        calibrated_sensor["translation"],
        dtype=np.float64,
    )

    return R @ p_cam + t


def global_to_ego(points_global, ego_pose):
    points = np.asarray(
        points_global,
        dtype=np.float64,
    )

    one_point = points.ndim == 1
    if one_point:
        points = points[:, None]

    R = Quaternion(
        ego_pose["rotation"]
    ).rotation_matrix
    t = np.asarray(
        ego_pose["translation"],
        dtype=np.float64,
    )[:, None]

    out = R.T @ (points - t)
    return out[:, 0] if one_point else out


def actor_polygon_ego(ann, ego_pose):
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

    xy = np.column_stack(
        [corners[0], corners[1]]
    )

    polygon = Polygon(xy)
    if not polygon.is_valid:
        polygon = polygon.convex_hull

    return polygon


def actor_grid_footprint(
    polygon,
    spec,
):
    mask = np.zeros(
        spec.shape,
        dtype=np.uint8,
    )

    coords = np.asarray(
        polygon.exterior.coords[:-1],
        dtype=np.float64,
    )

    x = coords[:, 0]
    y = coords[:, 1]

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
        return mask.astype(bool)

    polygon_px = np.rint(
        np.column_stack(
            [col_f, row_f]
        )
    ).astype(np.int32)

    cv2.fillPoly(
        mask,
        [polygon_px],
        1,
    )

    return mask.astype(bool)


def eligible_category(name):
    if name in EXCLUDED_EXACT:
        return False
    return any(
        name.startswith(prefix)
        for prefix in ELIGIBLE_PREFIXES
    )


def range_bin(x_forward):
    for low, high in RANGE_BINS_M:
        if low <= x_forward < high:
            return f"{int(low)}-{int(high)}"
    return "outside"


def safe_div(a, b):
    return float(a / b) if b else float("nan")


def aggregate(rows, key=None):
    groups = (
        {"overall": rows}
        if key is None
        else defaultdict(list)
    )

    if key is not None:
        for row in rows:
            groups[row[key]].append(row)

    output = []

    for group_name, subset in groups.items():
        if not subset:
            continue

        valid = [
            row for row in subset
            if row["measurement_valid"]
        ]

        inside = [
            row for row in valid
            if row["inside_true_footprint"]
        ]

        distances = np.asarray(
            [
                row["distance_to_footprint_m"]
                for row in valid
            ],
            dtype=np.float64,
        )

        output.append(
            {
                "group": group_name,
                "eligible_actors": len(subset),
                "valid_measurements": len(valid),
                "valid_measurement_rate": safe_div(
                    len(valid),
                    len(subset),
                ),
                "inside_footprint_count": len(inside),
                "inside_footprint_rate": safe_div(
                    len(inside),
                    len(valid),
                ),
                "mean_distance_to_footprint_m": (
                    float(np.mean(distances))
                    if len(distances)
                    else None
                ),
                "median_distance_to_footprint_m": (
                    float(np.median(distances))
                    if len(distances)
                    else None
                ),
                "p90_distance_to_footprint_m": (
                    float(np.percentile(distances, 90))
                    if len(distances)
                    else None
                ),
            }
        )

    return output


def main():
    config = base.load_config()
    spec = base.make_grid_spec(config)

    dev_names = {
        item["name"]
        for item in config["development_scenes"]
    }
    consumed_names = set(
        config["consumed_phase2_holdout_scenes"]
    )
    if dev_names & consumed_names:
        raise AssertionError(
            "Consumed Phase 2 holdout leaked"
        )

    dev_tokens = {
        item["token"]
        for item in config["development_scenes"]
    }

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"] in dev_tokens
    ]

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA expected")

    depth_model, depth_checkpoint = (
        base.make_depth_model(
            Path("/home/michael/DriveScene"),
            "cuda",
        )
    )

    rows = []
    frame_rows = []

    print("=" * 96)
    print(
        "PHASE 3 GATE 3A — ACTOR OCCUPIED MEASUREMENT BASELINE"
    )
    print("=" * 96)
    print("Frames:", len(samples))
    print("Depth checkpoint:", depth_checkpoint)
    print("2D actor region source: exact nuScenes projection")
    print(
        "Representation: one occupied-evidence cell per valid actor measurement"
    )
    print("Consumed Phase 2 holdout used: NO")
    print()

    t0 = time.perf_counter()

    for frame_index, sample in enumerate(
        samples,
        start=1,
    ):
        cam_token = sample["data"]["CAM_FRONT"]
        cam_data = nusc.get(
            "sample_data",
            cam_token,
        )
        calib = nusc.get(
            "calibrated_sensor",
            cam_data["calibrated_sensor_token"],
        )
        ego_pose = nusc.get(
            "ego_pose",
            cam_data["ego_pose_token"],
        )

        image_path = (
            Path(config["dataroot"])
            / cam_data["filename"]
        )
        image = cv2.imread(str(image_path))
        if image is None:
            raise FileNotFoundError(image_path)

        height, width = image.shape[:2]
        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        depth = base.predict_depth(
            depth_model,
            image,
        )

        _, camera_boxes, _ = nusc.get_sample_data(
            cam_token,
            box_vis_level=BoxVisibility.ANY,
        )

        predicted_occupied = np.zeros(
            spec.shape,
            dtype=bool,
        )
        exact_occupied = np.zeros(
            spec.shape,
            dtype=bool,
        )

        eligible_count = 0
        valid_count = 0

        for camera_box in camera_boxes:
            ann = nusc.get(
                "sample_annotation",
                camera_box.token,
            )
            category = ann["category_name"]

            if not eligible_category(category):
                continue

            eligible_count += 1

            polygon = actor_polygon_ego(
                ann,
                ego_pose,
            )

            exact_occupied |= actor_grid_footprint(
                polygon,
                spec,
            )

            center_ego = global_to_ego(
                ann["translation"],
                ego_pose,
            )
            true_forward = float(center_ego[0])
            true_left = float(center_ego[1])

            row = {
                "sample_token": sample["token"],
                "annotation_token": ann["token"],
                "category": category,
                "true_center_forward_m": true_forward,
                "true_center_left_m": true_left,
                "range_bin_m": range_bin(true_forward),
                "measurement_valid": False,
                "pred_forward_m": float("nan"),
                "pred_left_m": float("nan"),
                "pred_up_m": float("nan"),
                "inside_true_footprint": False,
                "distance_to_footprint_m": float("nan"),
                "grid_valid": False,
            }

            bbox = project_camera_box_to_2d(
                camera_box,
                K,
                width,
                height,
            )
            if bbox is None:
                rows.append(row)
                continue

            x1, y1, x2, y2 = bbox
            if (
                (x2 - x1) < 12.0
                or (y2 - y1) < 12.0
            ):
                rows.append(row)
                continue

            estimate = robust_object_depth(
                depth,
                bbox,
            )
            if estimate is None:
                rows.append(row)
                continue

            u, v, pred_z, _ = estimate
            p_ego = camera_measurement_to_ego(
                u,
                v,
                pred_z,
                K,
                calib,
            )

            pred_forward = float(p_ego[0])
            pred_left = float(p_ego[1])
            pred_up = float(p_ego[2])

            point = Point(
                pred_forward,
                pred_left,
            )

            # Polygon boundary counts as a hit.
            inside = bool(
                polygon.covers(point)
            )
            distance = float(
                polygon.distance(point)
            )

            rr, cc, valid_grid = (
                spec.ego_xy_to_grid(
                    np.asarray(
                        [pred_forward],
                        dtype=np.float64,
                    ),
                    np.asarray(
                        [pred_left],
                        dtype=np.float64,
                    ),
                )
            )

            grid_valid = bool(valid_grid[0])

            if grid_valid:
                predicted_occupied[
                    rr[0],
                    cc[0],
                ] = True

            row.update(
                {
                    "measurement_valid": True,
                    "pred_forward_m": pred_forward,
                    "pred_left_m": pred_left,
                    "pred_up_m": pred_up,
                    "inside_true_footprint": inside,
                    "distance_to_footprint_m": distance,
                    "grid_valid": grid_valid,
                }
            )
            rows.append(row)
            valid_count += 1

        tp_cells = int(
            np.count_nonzero(
                predicted_occupied
                & exact_occupied
            )
        )
        pred_cells = int(
            np.count_nonzero(
                predicted_occupied
            )
        )

        frame_rows.append(
            {
                "sample_token": sample["token"],
                "eligible_actors": eligible_count,
                "valid_measurements": valid_count,
                "predicted_occupied_cells": pred_cells,
                "predicted_occupied_cells_on_exact_footprint": tp_cells,
                "occupied_measurement_cell_precision": safe_div(
                    tp_cells,
                    pred_cells,
                ),
            }
        )

        if (
            frame_index == 1
            or frame_index % 10 == 0
            or frame_index == len(samples)
        ):
            print(
                f"Processed {frame_index}/{len(samples)}"
                f" | actors={eligible_count}"
                f" | valid={valid_count}"
                f" | cell_precision="
                f"{frame_rows[-1]['occupied_measurement_cell_precision']:.3f}",
                flush=True,
            )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    actor_path = OUTDIR / "per_actor_measurements.csv"
    with actor_path.open(
        "w",
        newline="",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    frame_path = OUTDIR / "per_frame_occupied_measurements.csv"
    with frame_path.open(
        "w",
        newline="",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=frame_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(frame_rows)

    overall = aggregate(rows)[0]
    by_category = aggregate(
        rows,
        key="category",
    )
    by_range = aggregate(
        rows,
        key="range_bin_m",
    )

    frame_precisions = np.asarray(
        [
            row["occupied_measurement_cell_precision"]
            for row in frame_rows
            if np.isfinite(
                row["occupied_measurement_cell_precision"]
            )
        ],
        dtype=np.float64,
    )

    summary = {
        "gate": (
            "Phase 3 Gate 3A — actor OCCUPIED measurement baseline"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(dev_names),
        "frames": len(samples),
        "metric_depth_checkpoint": str(depth_checkpoint),
        "actor_region_source": (
            "exact nuScenes projected 2D box — evaluation scaffolding"
        ),
        "representation": (
            "one occupied-evidence grid cell at each valid "
            "object-associated visible-surface measurement"
        ),
        "consumed_phase2_holdout_reused": False,
        "overall": overall,
        "mean_frame_occupied_measurement_cell_precision": (
            float(np.mean(frame_precisions))
            if len(frame_precisions)
            else None
        ),
        "median_frame_occupied_measurement_cell_precision": (
            float(np.median(frame_precisions))
            if len(frame_precisions)
            else None
        ),
        "by_category": by_category,
        "by_range": by_range,
        "elapsed_seconds": (
            time.perf_counter() - t0
        ),
        "claim_boundary": (
            "This experiment isolates metric depth and camera-to-ego "
            "geometry using exact 2D actor regions. It does not measure "
            "detector performance and does not claim a physical actor "
            "center or full footprint. Gate 3B must replace the 2D region "
            "source with actual YOLO detections."
        ),
    }

    summary_path = (
        OUTDIR
        / "actor_occupied_measurement_summary.json"
    )
    with summary_path.open("w") as handle:
        json.dump(
            summary,
            handle,
            indent=2,
        )

    print()
    print("OVERALL")
    print(
        "Eligible actors:",
        overall["eligible_actors"],
    )
    print(
        "Valid measurement rate:",
        overall["valid_measurement_rate"],
    )
    print(
        "Point-inside-footprint rate:",
        overall["inside_footprint_rate"],
    )
    print(
        "Median distance to footprint:",
        overall["median_distance_to_footprint_m"],
    )
    print(
        "Mean frame occupied-cell precision:",
        summary[
            "mean_frame_occupied_measurement_cell_precision"
        ],
    )
    print("Consumed Phase 2 holdout used: NO")
    print("Saved:", summary_path)
    print("Saved:", actor_path)
    print("Saved:", frame_path)


if __name__ == "__main__":
    main()
