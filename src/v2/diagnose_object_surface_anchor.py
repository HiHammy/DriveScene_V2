from pathlib import Path
import csv
import json

import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import LidarPointCloud
from nuscenes.utils.geometry_utils import points_in_box


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

INPUT_CSV = (
    ROOT / "results" / "v2" / "phase2_object_metric_xyz"
    / "object_metric_xyz_samples.csv"
)

SPLIT_PATH = (
    ROOT / "results" / "v2" / "phase2_splits"
    / "nuscenes_metric_calibration_split.json"
)

OUTDIR = (
    ROOT / "results" / "v2" / "phase2_object_metric_xyz"
)


def summarize(errors):
    a = np.asarray(errors, dtype=np.float64)
    return {
        "count": int(len(a)),
        "mae_m": float(np.mean(np.abs(a))),
        "median_ae_m": float(np.median(np.abs(a))),
        "mean_signed_error_m": float(np.mean(a)),
    }


def lidar_to_camera(nusc, lidar_token, cam_token, points):
    lidar_sd = nusc.get("sample_data", lidar_token)
    cam_sd = nusc.get("sample_data", cam_token)

    lidar_cal = nusc.get(
        "calibrated_sensor",
        lidar_sd["calibrated_sensor_token"],
    )
    lidar_pose = nusc.get(
        "ego_pose",
        lidar_sd["ego_pose_token"],
    )

    cam_cal = nusc.get(
        "calibrated_sensor",
        cam_sd["calibrated_sensor_token"],
    )
    cam_pose = nusc.get(
        "ego_pose",
        cam_sd["ego_pose_token"],
    )

    p = points.astype(np.float64).copy()

    # LiDAR sensor -> ego at LiDAR time.
    p = Quaternion(
        lidar_cal["rotation"]
    ).rotation_matrix @ p
    p += np.asarray(
        lidar_cal["translation"]
    )[:, None]

    # Ego at LiDAR time -> global.
    p = Quaternion(
        lidar_pose["rotation"]
    ).rotation_matrix @ p
    p += np.asarray(
        lidar_pose["translation"]
    )[:, None]

    # Global -> ego at camera time.
    p -= np.asarray(
        cam_pose["translation"]
    )[:, None]
    p = Quaternion(
        cam_pose["rotation"]
    ).rotation_matrix.T @ p

    # Ego -> camera.
    p -= np.asarray(
        cam_cal["translation"]
    )[:, None]
    p = Quaternion(
        cam_cal["rotation"]
    ).rotation_matrix.T @ p

    return p


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    with open(INPUT_CSV) as f:
        rows = list(csv.DictReader(f))

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    validation_tokens = {
        s["token"]
        for s in split["internal_validation_scenes"]
    }

    holdout_tokens = {
        s["token"]
        for s in split["final_evaluation_holdout"]
    }

    assert validation_tokens.isdisjoint(holdout_tokens)

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    grouped = {}
    for row in rows:
        grouped.setdefault(
            row["sample_token"], []
        ).append(row)

    center_errors = []
    median_surface_errors = []
    local_surface_errors = []
    surface_center_offsets = []
    pixel_distances = []
    output_rows = []

    skipped_no_box = 0
    skipped_no_points = 0

    print("=" * 92)
    print("OBJECT SURFACE-vs-CENTROID DEPTH DIAGNOSTIC")
    print("=" * 92)
    print("Object predictions:", len(rows))
    print("Frames:", len(grouped))
    print("Consumed final holdout reused: NO")
    print()

    for frame_i, (sample_token, frame_rows) in enumerate(
        grouped.items(), start=1
    ):
        sample = nusc.get(
            "sample", sample_token
        )

        assert sample["scene_token"] in validation_tokens
        assert sample["scene_token"] not in holdout_tokens

        cam_token = sample["data"]["CAM_FRONT"]
        lidar_token = sample["data"]["LIDAR_TOP"]

        lidar_sd = nusc.get(
            "sample_data", lidar_token
        )

        pc = LidarPointCloud.from_file(
            str(DATAROOT / lidar_sd["filename"])
        )

        points_lidar = pc.points[:3]

        _, lidar_boxes, _ = nusc.get_sample_data(
            lidar_token
        )

        box_map = {
            box.token: box
            for box in lidar_boxes
        }

        points_cam = lidar_to_camera(
            nusc,
            lidar_token,
            cam_token,
            points_lidar,
        )

        cam_sd = nusc.get(
            "sample_data", cam_token
        )

        cam_cal = nusc.get(
            "calibrated_sensor",
            cam_sd["calibrated_sensor_token"],
        )

        K = np.asarray(
            cam_cal["camera_intrinsic"],
            dtype=np.float64,
        )

        fx = K[0, 0]
        fy = K[1, 1]
        cx = K[0, 2]
        cy = K[1, 2]

        for row in frame_rows:
            ann_token = row["annotation_token"]

            if ann_token not in box_map:
                skipped_no_box += 1
                continue

            box = box_map[ann_token]

            inside = points_in_box(
                box,
                points_lidar,
            )

            idx = np.flatnonzero(inside)

            if len(idx) == 0:
                skipped_no_points += 1
                continue

            p = points_cam[:, idx]

            valid = (
                np.isfinite(p).all(axis=0)
                & (p[2] > 1.0)
                & (p[2] < 80.0)
            )

            p = p[:, valid]

            if p.shape[1] == 0:
                skipped_no_points += 1
                continue

            X, Y, Z = p

            u = fx * X / Z + cx
            v = fy * Y / Z + cy

            anchor_u = float(row["anchor_u"])
            anchor_v = float(row["anchor_v"])

            pixel_d = np.hypot(
                u - anchor_u,
                v - anchor_v,
            )

            nearest = int(np.argmin(pixel_d))

            local_surface_z = float(Z[nearest])
            median_surface_z = float(np.median(Z))

            pred_z = float(row["pred_z_m"])
            center_z = float(row["true_z_m"])

            center_error = pred_z - center_z
            median_error = pred_z - median_surface_z
            local_error = pred_z - local_surface_z
            surface_offset = local_surface_z - center_z

            center_errors.append(center_error)
            median_surface_errors.append(median_error)
            local_surface_errors.append(local_error)
            surface_center_offsets.append(surface_offset)
            pixel_distances.append(
                float(pixel_d[nearest])
            )

            output_rows.append({
                "sample_token": sample_token,
                "annotation_token": ann_token,
                "category": row["category"],
                "lidar_points_in_box": int(
                    p.shape[1]
                ),
                "pred_z_m": pred_z,
                "box_center_z_m": center_z,
                "median_lidar_surface_z_m": (
                    median_surface_z
                ),
                "local_lidar_surface_z_m": (
                    local_surface_z
                ),
                "local_surface_pixel_distance": (
                    float(pixel_d[nearest])
                ),
                "pred_minus_center_m": center_error,
                "pred_minus_median_surface_m": (
                    median_error
                ),
                "pred_minus_local_surface_m": (
                    local_error
                ),
                "local_surface_minus_center_m": (
                    surface_offset
                ),
            })

        if (
            frame_i == 1
            or frame_i % 25 == 0
            or frame_i == len(grouped)
        ):
            print(
                f"Processed {frame_i}/{len(grouped)} "
                f"| matched objects={len(output_rows)}"
            )

    center = summarize(center_errors)
    median_surface = summarize(
        median_surface_errors
    )
    local_surface = summarize(
        local_surface_errors
    )
    surface_offset = summarize(
        surface_center_offsets
    )

    print()
    print("=" * 92)
    print("RESULTS")
    print("=" * 92)
    print("Matched observations:", len(output_rows))

    print()
    print("Prediction vs 3D BOX CENTER")
    print(
        f"  MAE:         {center['mae_m']:.3f} m"
    )
    print(
        f"  Median AE:   {center['median_ae_m']:.3f} m"
    )
    print(
        f"  Mean signed: "
        f"{center['mean_signed_error_m']:+.3f} m"
    )

    print()
    print("Prediction vs MEDIAN LiDAR SURFACE")
    print(
        f"  MAE:         "
        f"{median_surface['mae_m']:.3f} m"
    )
    print(
        f"  Median AE:   "
        f"{median_surface['median_ae_m']:.3f} m"
    )
    print(
        f"  Mean signed: "
        f"{median_surface['mean_signed_error_m']:+.3f} m"
    )

    print()
    print("Prediction vs LOCAL LiDAR SURFACE")
    print(
        f"  MAE:         "
        f"{local_surface['mae_m']:.3f} m"
    )
    print(
        f"  Median AE:   "
        f"{local_surface['median_ae_m']:.3f} m"
    )
    print(
        f"  Mean signed: "
        f"{local_surface['mean_signed_error_m']:+.3f} m"
    )

    print()
    print("Surface -> box-center physical offset")
    print(
        f"  MAE magnitude: "
        f"{surface_offset['mae_m']:.3f} m"
    )
    print(
        f"  Mean signed:   "
        f"{surface_offset['mean_signed_error_m']:+.3f} m"
    )

    print()
    print("Local LiDAR match quality")
    print(
        f"  Mean pixel distance: "
        f"{np.mean(pixel_distances):.2f} px"
    )
    print(
        f"  Median pixel distance: "
        f"{np.median(pixel_distances):.2f} px"
    )

    print()
    print("Skipped:")
    print(
        "  annotation absent at LiDAR time:",
        skipped_no_box,
    )
    print(
        "  no associated LiDAR returns:",
        skipped_no_points,
    )

    csv_path = (
        OUTDIR
        / "object_surface_anchor_samples.csv"
    )

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=output_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(output_rows)

    summary_path = (
        OUTDIR
        / "object_surface_anchor_summary.json"
    )

    with open(summary_path, "w") as f:
        json.dump(
            {
                "matched_object_count": len(
                    output_rows
                ),
                "prediction_vs_box_center": center,
                "prediction_vs_median_lidar_surface": (
                    median_surface
                ),
                "prediction_vs_local_lidar_surface": (
                    local_surface
                ),
                "local_surface_vs_box_center": (
                    surface_offset
                ),
                "nearest_surface_projection": {
                    "mean_pixel_distance": float(
                        np.mean(pixel_distances)
                    ),
                    "median_pixel_distance": float(
                        np.median(pixel_distances)
                    ),
                },
                "evaluation_split": (
                    "internal validation only"
                ),
                "consumed_final_holdout_reused": False,
            },
            f,
            indent=2,
        )

    print()
    print("Saved:", csv_path)
    print("Saved:", summary_path)
    print()
    print("FINAL CONSUMED HOLDOUT WAS NOT REUSED.")


if __name__ == "__main__":
    main()
