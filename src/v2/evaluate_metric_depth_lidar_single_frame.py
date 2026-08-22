from pathlib import Path
import csv

import cv2
import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import LidarPointCloud


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

DEPTH_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_single"
    / "n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460_raw_depth_meter.npy"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_lidar"
)

MIN_DEPTH_M = 1.0
MAX_DEPTH_M = 80.0


def rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=float)[:, None]
    return R @ points + t


def inverse_rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=float)[:, None]
    return R.T @ (points - t)


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    # Same sample used throughout Phase 2.
    sample = nusc.sample[0]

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

    cam_ego = nusc.get(
        "ego_pose",
        cam_data["ego_pose_token"],
    )
    lidar_ego = nusc.get(
        "ego_pose",
        lidar_data["ego_pose_token"],
    )

    K = np.asarray(
        cam_calib["camera_intrinsic"],
        dtype=float,
    )

    image_path = DATAROOT / cam_data["filename"]
    lidar_path = DATAROOT / lidar_data["filename"]

    image = cv2.imread(str(image_path))
    if image is None:
        raise FileNotFoundError(image_path)

    pred_depth = np.load(DEPTH_PATH).astype(np.float32)

    if pred_depth.shape != image.shape[:2]:
        raise RuntimeError(
            f"Depth/image shape mismatch: "
            f"{pred_depth.shape} vs {image.shape[:2]}"
        )

    # Load LiDAR points in the LIDAR_TOP sensor frame.
    pc = LidarPointCloud.from_file(str(lidar_path))
    points = pc.points[:3, :].astype(float)

    raw_point_count = points.shape[1]

    # ------------------------------------------------------------
    # LIDAR SENSOR -> EGO VEHICLE AT LIDAR TIME
    # ------------------------------------------------------------
    points = rotate_translate(
        points,
        lidar_calib["rotation"],
        lidar_calib["translation"],
    )

    # ------------------------------------------------------------
    # EGO AT LIDAR TIME -> GLOBAL
    # ------------------------------------------------------------
    points = rotate_translate(
        points,
        lidar_ego["rotation"],
        lidar_ego["translation"],
    )

    # ------------------------------------------------------------
    # GLOBAL -> EGO AT CAMERA TIME
    # ------------------------------------------------------------
    points = inverse_rotate_translate(
        points,
        cam_ego["rotation"],
        cam_ego["translation"],
    )

    # ------------------------------------------------------------
    # EGO AT CAMERA TIME -> CAMERA
    # ------------------------------------------------------------
    points_cam = inverse_rotate_translate(
        points,
        cam_calib["rotation"],
        cam_calib["translation"],
    )

    X = points_cam[0]
    Y = points_cam[1]
    Z = points_cam[2]

    # Keep physically valid metric depth range.
    valid = (
        (Z > MIN_DEPTH_M)
        & (Z < MAX_DEPTH_M)
    )

    X = X[valid]
    Y = Y[valid]
    Z = Z[valid]

    # CAMERA -> IMAGE
    projected = K @ np.vstack((X, Y, Z))

    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    h, w = image.shape[:2]

    in_image = (
        (u >= 0)
        & (u < w)
        & (v >= 0)
        & (v < h)
    )

    u = u[in_image]
    v = v[in_image]
    Z = Z[in_image]

    projected_point_count = len(Z)

    # ------------------------------------------------------------
    # Convert to integer image pixels.
    #
    # Multiple LiDAR returns may hit the same image pixel.
    # Keep the nearest physical surface for that pixel.
    # ------------------------------------------------------------
    pixel_to_depth = {}

    for ui, vi, zi in zip(u, v, Z):
        x = int(round(ui))
        y = int(round(vi))

        if x < 0 or x >= w or y < 0 or y >= h:
            continue

        key = (x, y)

        if key not in pixel_to_depth or zi < pixel_to_depth[key]:
            pixel_to_depth[key] = float(zi)

    rows = []

    for (x, y), true_z in pixel_to_depth.items():
        pred_z = float(pred_depth[y, x])

        if not np.isfinite(pred_z):
            continue

        abs_error = abs(pred_z - true_z)
        rel_error = abs_error / true_z

        rows.append(
            {
                "u": x,
                "v": y,
                "true_lidar_z_m": true_z,
                "predicted_z_m": pred_z,
                "absolute_error_m": abs_error,
                "relative_error": rel_error,
            }
        )

    if not rows:
        raise RuntimeError("No valid LiDAR/image depth comparisons.")

    true_depths = np.asarray(
        [r["true_lidar_z_m"] for r in rows],
        dtype=float,
    )

    pred_depths = np.asarray(
        [r["predicted_z_m"] for r in rows],
        dtype=float,
    )

    abs_errors = np.abs(pred_depths - true_depths)
    rel_errors = abs_errors / true_depths

    rmse = float(
        np.sqrt(
            np.mean(
                (pred_depths - true_depths) ** 2
            )
        )
    )

    # Standard depth-style delta threshold.
    ratio = np.maximum(
        pred_depths / true_depths,
        true_depths / np.maximum(pred_depths, 1e-8),
    )

    delta1 = float(np.mean(ratio < 1.25))

    # ------------------------------------------------------------
    # Error by true-distance range.
    # ------------------------------------------------------------
    bins = [
        (1, 10),
        (10, 20),
        (20, 40),
        (40, 60),
        (60, 80),
    ]

    print("=" * 86)
    print("METRIC DEPTH VS PROJECTED NUSCENES LIDAR")
    print("=" * 86)

    print()
    print("Raw LIDAR_TOP points:", raw_point_count)
    print("Projected points inside CAM_FRONT:", projected_point_count)
    print("Unique visible image pixels compared:", len(rows))

    print()
    print("OVERALL")
    print("  MAE [m]:", f"{abs_errors.mean():.3f}")
    print("  Median AE [m]:", f"{np.median(abs_errors):.3f}")
    print("  RMSE [m]:", f"{rmse:.3f}")
    print("  Mean relative error:", f"{100 * rel_errors.mean():.2f}%")
    print("  Delta1 (<1.25x):", f"{100 * delta1:.2f}%")

    print()
    print("ERROR BY TRUE LIDAR DEPTH")
    print("-" * 86)

    for low, high in bins:
        mask = (
            (true_depths >= low)
            & (true_depths < high)
        )

        count = int(mask.sum())

        if count == 0:
            print(
                f"  {low:>2}-{high:<2} m:"
                f"  n=0"
            )
            continue

        bin_abs = abs_errors[mask]
        bin_rel = rel_errors[mask]

        print(
            f"  {low:>2}-{high:<2} m:"
            f"  n={count:<5}"
            f"  MAE={bin_abs.mean():>7.3f} m"
            f"  Median={np.median(bin_abs):>7.3f} m"
            f"  Rel={100 * bin_rel.mean():>7.2f}%"
        )

    # Save per-pixel comparisons.
    csv_path = OUTDIR / "single_frame_lidar_metric_depth.csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(rows)

    # ------------------------------------------------------------
    # Create a ground-truth LiDAR overlay for visual sanity.
    # Red/yellow = nearer, blue = farther using TURBO colormap.
    # ------------------------------------------------------------
    overlay = image.copy()

    for row in rows:
        normalized = np.clip(
            row["true_lidar_z_m"] / MAX_DEPTH_M,
            0.0,
            1.0,
        )

        value = np.uint8(
            round(normalized * 255)
        )

        color = cv2.applyColorMap(
            np.array([[value]], dtype=np.uint8),
            cv2.COLORMAP_TURBO,
        )[0, 0]

        color_tuple = tuple(
            int(x) for x in color
        )

        cv2.circle(
            overlay,
            (row["u"], row["v"]),
            2,
            color_tuple,
            -1,
            cv2.LINE_AA,
        )

    overlay_path = (
        OUTDIR
        / "single_frame_lidar_projected_overlay.jpg"
    )

    cv2.imwrite(
        str(overlay_path),
        overlay,
    )

    print()
    print("Saved CSV:", csv_path)
    print("Saved LiDAR overlay:", overlay_path)

    print()
    print("IMPORTANT:")
    print(
        "Depth Anything receives only the RGB camera image."
    )
    print(
        "LiDAR is used only as metric ground truth for evaluation."
    )
    print(
        "These are measured surface-depth comparisons, not 3D-box-center comparisons."
    )


if __name__ == "__main__":
    main()
