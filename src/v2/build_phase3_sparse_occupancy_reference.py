"""Build a conservative nuScenes Phase 3 occupancy/free-space reference.

This is development/evaluation truth construction, NOT the DriveScene monocular
occupancy predictor.

Reference semantics:
  FREE:
    a grid cell containing at least one CAM_FRONT-visible LIDAR_TOP return whose
    camera-time ego-frame height satisfies |z| <= configured ground threshold.
  OCCUPIED:
    a grid cell covered by the ground-plane footprint of a CAM_FRONT-visible
    nuScenes 3D annotation.
  UNKNOWN:
    every other cell.

Occupied overrides free where sparse LiDAR ground evidence and an annotated
object footprint conflict.  The reference is intentionally conservative and
sparse; "not occupied" is never silently treated as free.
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

from phase3_occupancy_grid import OccupancyGridSpec, OccupancyState


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "v2" / "phase3_occupancy.json"
OUTDIR = ROOT / "results" / "v2" / "phase3_sparse_reference"
GRID_DIR = OUTDIR / "grids"


def load_config():
    with CONFIG_PATH.open() as f:
        return json.load(f)


def make_grid_spec(config):
    g = config["grid"]
    return OccupancyGridSpec(
        x_min_m=g["x_forward_min_m"],
        x_max_m=g["x_forward_max_m"],
        y_min_m=g["y_left_min_m"],
        y_max_m=g["y_left_max_m"],
        resolution_m=g["resolution_m"],
    )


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


def visible_lidar_points_ego(
    nusc,
    sample,
    dataroot,
    config,
):
    """Return LIDAR_TOP points visible inside CAM_FRONT, in camera-time ego."""
    ref = config["development_reference"]
    cam_token = sample["data"][ref["camera_channel"]]
    lidar_token = sample["data"][ref["lidar_channel"]]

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

    lidar_path = dataroot / lidar_data["filename"]
    points = LidarPointCloud.from_file(str(lidar_path)).points[:3].astype(np.float64)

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
    valid_depth = (
        (z_cam > ref["min_camera_depth_m"])
        & (z_cam < ref["max_camera_depth_m"])
    )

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

    return points_ego[:, in_image], cam_data, cam_ego


def ground_free_support(spec, points_ego, ground_abs_z_max_m):
    z = points_ego[2]
    ground = np.abs(z) <= ground_abs_z_max_m
    points = points_ego[:, ground]

    if points.shape[1] == 0:
        return np.zeros(spec.shape, dtype=np.uint16), 0

    row, col, valid = spec.ego_xy_to_grid(points[0], points[1])
    row = row[valid]
    col = col[valid]

    counts = np.zeros(spec.shape, dtype=np.uint16)
    np.add.at(counts, (row, col), 1)
    return counts, int(len(row))


def visible_object_occupancy(
    nusc,
    sample,
    cam_token,
    cam_ego,
    spec,
):
    """Rasterize CAM_FRONT-visible nuScenes annotation footprints."""
    _, boxes_cam, _ = nusc.get_sample_data(
        cam_token,
        box_vis_level=BoxVisibility.ANY,
    )

    occupied = np.zeros(spec.shape, dtype=np.uint8)
    category_counts = {}
    boxes_rasterized = 0

    for camera_box in boxes_cam:
        ann = nusc.get("sample_annotation", camera_box.token)
        category = ann["category_name"]

        category_counts[category] = category_counts.get(category, 0) + 1

        global_box = Box(
            ann["translation"],
            ann["size"],
            Quaternion(ann["rotation"]),
            name=category,
            token=camera_box.token,
        )
        footprint_ego = global_to_ego(global_box.bottom_corners(), cam_ego)

        x = footprint_ego[0]
        y = footprint_ego[1]

        # Continuous grid coordinates. cv2 clips polygons that extend beyond
        # image/grid bounds, so partially visible footprints are retained.
        row_f = (x - spec.x_min_m) / spec.resolution_m
        col_f = (y - spec.y_min_m) / spec.resolution_m
        polygon = np.rint(np.column_stack([col_f, row_f])).astype(np.int32)

        if polygon.shape != (4, 2):
            continue

        if (
            np.all(row_f < 0)
            or np.all(row_f >= spec.rows)
            or np.all(col_f < 0)
            or np.all(col_f >= spec.cols)
        ):
            continue

        cv2.fillPoly(occupied, [polygon], 1)
        boxes_rasterized += 1

    return occupied.astype(bool), boxes_rasterized, category_counts


def render_grid(state, scale=5):
    palette = np.zeros((3, 3), dtype=np.uint8)
    palette[OccupancyState.UNKNOWN] = (205, 205, 205)
    palette[OccupancyState.FREE] = (245, 245, 245)
    palette[OccupancyState.OCCUPIED] = (50, 50, 220)

    image = palette[state]
    # Spatial display only: forward up and ego-left left.
    image = np.flipud(np.fliplr(image))
    image = cv2.resize(
        image,
        (image.shape[1] * scale, image.shape[0] * scale),
        interpolation=cv2.INTER_NEAREST,
    )

    h, w = image.shape[:2]
    cv2.putText(
        image,
        "LEFT (+y)",
        (8, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (20, 20, 20),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        image,
        "FORWARD +x",
        (w // 2 - 48, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (20, 20, 20),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        image,
        "RIGHT (-y)",
        (w - 95, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (20, 20, 20),
        1,
        cv2.LINE_AA,
    )

    # Legend.
    y0 = h - 52
    legend = [
        ("UNKNOWN", (205, 205, 205)),
        ("FREE", (245, 245, 245)),
        ("OCCUPIED", (50, 50, 220)),
    ]
    x0 = 8
    for label, color in legend:
        cv2.rectangle(image, (x0, y0), (x0 + 16, y0 + 16), color, -1)
        cv2.rectangle(image, (x0, y0), (x0 + 16, y0 + 16), (80, 80, 80), 1)
        cv2.putText(
            image,
            label,
            (x0 + 22, y0 + 13),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.38,
            (30, 30, 30),
            1,
            cv2.LINE_AA,
        )
        x0 += 115

    return image


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    GRID_DIR.mkdir(parents=True, exist_ok=True)

    config = load_config()
    spec = make_grid_spec(config)
    dataroot = Path(config["dataroot"])
    ref = config["development_reference"]

    dev_tokens = {s["token"] for s in config["development_scenes"]}
    dev_names = {s["name"] for s in config["development_scenes"]}
    consumed_names = set(config["consumed_phase2_holdout_scenes"])

    if dev_names & consumed_names:
        raise AssertionError("Consumed Phase 2 holdout leaked into Phase 3 development")

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=str(dataroot),
        verbose=False,
    )
    samples = [s for s in nusc.sample if s["scene_token"] in dev_tokens]

    if not samples:
        raise RuntimeError("No Phase 3 development samples")

    rows = []
    all_categories = {}
    review_indices = set(
        np.linspace(0, len(samples) - 1, min(6, len(samples)), dtype=int).tolist()
    )
    review_images = []

    total_cells = spec.rows * spec.cols
    total_ground_points = 0
    total_conflict_cells = 0

    print("=" * 92)
    print("PHASE 3 GATE 2A — SPARSE FREE/OCCUPIED/UNKNOWN REFERENCE")
    print("=" * 92)
    print("Development scenes:", sorted(dev_names))
    print("Grid:", spec.shape, "@", spec.resolution_m, "m/cell")
    print("Ground support threshold: |z_ego| <=", ref["ground_abs_z_max_m"], "m")
    print("Consumed Phase 2 holdout used: NO")
    print()

    for i, sample in enumerate(samples):
        points_ego, cam_data, cam_ego = visible_lidar_points_ego(
            nusc,
            sample,
            dataroot,
            config,
        )

        free_support, ground_points = ground_free_support(
            spec,
            points_ego,
            ref["ground_abs_z_max_m"],
        )
        free = free_support > 0

        occupied, boxes_rasterized, category_counts = visible_object_occupancy(
            nusc,
            sample,
            sample["data"][ref["camera_channel"]],
            cam_ego,
            spec,
        )

        conflict = free & occupied
        conflict_cells = int(np.count_nonzero(conflict))

        state = spec.empty_grid()
        state[free] = OccupancyState.FREE
        state[occupied] = OccupancyState.OCCUPIED

        free_cells = int(np.count_nonzero(state == OccupancyState.FREE))
        occupied_cells = int(np.count_nonzero(state == OccupancyState.OCCUPIED))
        unknown_cells = int(np.count_nonzero(state == OccupancyState.UNKNOWN))
        known_cells = free_cells + occupied_cells

        if free_cells + occupied_cells + unknown_cells != total_cells:
            raise AssertionError("Occupancy states do not partition the grid")

        total_ground_points += ground_points
        total_conflict_cells += conflict_cells

        for category, count in category_counts.items():
            all_categories[category] = all_categories.get(category, 0) + count

        grid_path = GRID_DIR / f"{sample['token']}.npz"
        np.savez_compressed(
            grid_path,
            state=state,
            free_support=free_support,
            sample_token=sample["token"],
            scene_token=sample["scene_token"],
        )

        rows.append(
            {
                "sample_token": sample["token"],
                "scene_token": sample["scene_token"],
                "camera_visible_lidar_points": int(points_ego.shape[1]),
                "near_ground_lidar_points_in_grid": ground_points,
                "visible_boxes_rasterized": boxes_rasterized,
                "free_cells": free_cells,
                "occupied_cells": occupied_cells,
                "unknown_cells": unknown_cells,
                "known_cells": known_cells,
                "known_fraction": known_cells / total_cells,
                "free_occupied_conflict_cells_before_override": conflict_cells,
            }
        )

        if i in review_indices:
            rendered = render_grid(state)
            cv2.putText(
                rendered,
                f"frame {i + 1}/{len(samples)}",
                (8, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (20, 20, 20),
                1,
                cv2.LINE_AA,
            )
            review_images.append(rendered)

        if (i + 1) % 25 == 0 or i + 1 == len(samples):
            print(
                f"Processed {i + 1}/{len(samples)} frames "
                f"| mean known fraction so far="
                f"{np.mean([r['known_fraction'] for r in rows]):.3f}"
            )

    csv_path = OUTDIR / "per_frame_reference_summary.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    known = np.asarray([r["known_fraction"] for r in rows], dtype=np.float64)
    free = np.asarray([r["free_cells"] for r in rows], dtype=np.float64)
    occ = np.asarray([r["occupied_cells"] for r in rows], dtype=np.float64)
    unk = np.asarray([r["unknown_cells"] for r in rows], dtype=np.float64)
    conflicts = np.asarray(
        [r["free_occupied_conflict_cells_before_override"] for r in rows],
        dtype=np.float64,
    )

    summary = {
        "gate": "Phase 3 Gate 2A — sparse occupancy reference construction",
        "dataset": config["dataset"],
        "development_scenes": sorted(dev_names),
        "consumed_phase2_holdout_reused": False,
        "frames": len(rows),
        "grid": {
            "shape_rows_cols": list(spec.shape),
            "resolution_m": spec.resolution_m,
            "total_cells": total_cells,
        },
        "reference_semantics": ref["semantics"],
        "ground_abs_z_max_m": ref["ground_abs_z_max_m"],
        "aggregate": {
            "mean_known_fraction": float(np.mean(known)),
            "median_known_fraction": float(np.median(known)),
            "min_known_fraction": float(np.min(known)),
            "max_known_fraction": float(np.max(known)),
            "mean_free_cells_per_frame": float(np.mean(free)),
            "mean_occupied_cells_per_frame": float(np.mean(occ)),
            "mean_unknown_cells_per_frame": float(np.mean(unk)),
            "mean_conflict_cells_before_occupied_override": float(
                np.mean(conflicts)
            ),
            "total_near_ground_lidar_points_in_grid": total_ground_points,
            "total_conflict_cells_before_occupied_override": total_conflict_cells,
        },
        "visible_annotation_category_counts": all_categories,
        "claim_boundary": (
            "This is a conservative sparse development reference, not dense "
            "ground truth for every cell. FREE is supported only where a "
            "camera-visible near-ground LiDAR return exists; OCCUPIED is "
            "supported by a camera-visible nuScenes 3D annotation footprint; "
            "all unsupported cells remain UNKNOWN. CARLA remains the later "
            "source for dense exact occupancy validation."
        ),
    }

    summary_path = OUTDIR / "reference_summary.json"
    with summary_path.open("w") as f:
        json.dump(summary, f, indent=2)

    if review_images:
        contact = np.vstack(review_images)
        review_path = OUTDIR / "reference_review.png"
        if not cv2.imwrite(str(review_path), contact):
            raise RuntimeError(f"Failed to save {review_path}")
    else:
        review_path = None

    print()
    print("Frames:", len(rows))
    print("Mean known fraction:", f"{np.mean(known):.4f}")
    print("Median known fraction:", f"{np.median(known):.4f}")
    print("Mean free cells/frame:", f"{np.mean(free):.1f}")
    print("Mean occupied cells/frame:", f"{np.mean(occ):.1f}")
    print(
        "Mean free/occupied conflicts before override:",
        f"{np.mean(conflicts):.2f}",
    )
    print("Consumed Phase 2 holdout used: NO")
    print()
    print("Saved:", summary_path)
    print("Saved:", csv_path)
    print("Saved grid directory:", GRID_DIR)
    if review_path is not None:
        print("Saved:", review_path)
    print()
    print("PHASE 3 GATE 2A: REFERENCE BUILT")


if __name__ == "__main__":
    main()
