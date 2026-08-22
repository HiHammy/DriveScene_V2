from pathlib import Path
import csv
import json
import sys

import cv2
import numpy as np
import torch
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import LidarPointCloud


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

METRIC_REPO = (
    ROOT
    / "third_party"
    / "Depth-Anything-V2"
    / "metric_depth"
)

CHECKPOINT = (
    METRIC_REPO
    / "checkpoints"
    / "depth_anything_v2_metric_vkitti_vits.pth"
)

SPLIT_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_mini_scene_split.json"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_dev_lidar"
)

MIN_DEPTH_M = 1.0
MAX_DEPTH_M = 80.0

DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

sys.path.insert(0, str(METRIC_REPO))
from depth_anything_v2.dpt import DepthAnythingV2


def rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=float)[:, None]
    return R @ points + t


def inverse_rotate_translate(points, rotation, translation):
    R = Quaternion(rotation).rotation_matrix
    t = np.asarray(translation, dtype=float)[:, None]
    return R.T @ (points - t)


def project_lidar_to_camera(
    nusc,
    sample,
    image_shape,
    camera_intrinsic,
):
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

    lidar_path = DATAROOT / lidar_data["filename"]

    pc = LidarPointCloud.from_file(str(lidar_path))
    points = pc.points[:3, :].astype(float)

    # LIDAR -> ego at lidar timestamp.
    points = rotate_translate(
        points,
        lidar_calib["rotation"],
        lidar_calib["translation"],
    )

    # Ego at lidar timestamp -> global.
    points = rotate_translate(
        points,
        lidar_ego["rotation"],
        lidar_ego["translation"],
    )

    # Global -> ego at camera timestamp.
    points = inverse_rotate_translate(
        points,
        cam_ego["rotation"],
        cam_ego["translation"],
    )

    # Ego at camera timestamp -> camera.
    points_cam = inverse_rotate_translate(
        points,
        cam_calib["rotation"],
        cam_calib["translation"],
    )

    X = points_cam[0]
    Y = points_cam[1]
    Z = points_cam[2]

    valid = (
        np.isfinite(X)
        & np.isfinite(Y)
        & np.isfinite(Z)
        & (Z >= MIN_DEPTH_M)
        & (Z < MAX_DEPTH_M)
    )

    X = X[valid]
    Y = Y[valid]
    Z = Z[valid]

    projected = (
        camera_intrinsic
        @ np.vstack((X, Y, Z))
    )

    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    h, w = image_shape[:2]

    valid = (
        (u >= 0)
        & (u < w)
        & (v >= 0)
        & (v < h)
    )

    u = u[valid]
    v = v[valid]
    Z = Z[valid]

    # Keep nearest LiDAR surface for each integer image pixel.
    pixel_to_depth = {}

    for ui, vi, zi in zip(u, v, Z):
        x = int(round(ui))
        y = int(round(vi))

        if x < 0 or x >= w or y < 0 or y >= h:
            continue

        key = (x, y)

        if (
            key not in pixel_to_depth
            or zi < pixel_to_depth[key]
        ):
            pixel_to_depth[key] = float(zi)

    return pixel_to_depth


def calculate_metrics(true_depth, pred_depth):
    true_depth = np.asarray(true_depth, dtype=float)
    pred_depth = np.asarray(pred_depth, dtype=float)

    error = pred_depth - true_depth
    abs_error = np.abs(error)
    relative_error = abs_error / true_depth

    rmse = float(
        np.sqrt(np.mean(error ** 2))
    )

    ratio = np.maximum(
        pred_depth / true_depth,
        true_depth / np.maximum(pred_depth, 1e-8),
    )

    return {
        "count": int(len(true_depth)),
        "mae_m": float(np.mean(abs_error)),
        "median_ae_m": float(np.median(abs_error)),
        "rmse_m": rmse,
        "mean_relative_error": float(
            np.mean(relative_error)
        ),
        "delta1": float(
            np.mean(ratio < 1.25)
        ),
    }


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    development_tokens = {
        item["token"]
        for item in split["development"]
    }

    holdout_tokens = {
        item["token"]
        for item in split["final_evaluation_holdout"]
    }

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    development_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"] in development_tokens
    ]

    # Hard safety check.
    assert not any(
        sample["scene_token"] in holdout_tokens
        for sample in development_samples
    )

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384],
        max_depth=80,
    )

    state_dict = torch.load(
        CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state_dict)
    model = model.to(device).eval()

    all_true = []
    all_pred = []

    frame_rows = []

    print("=" * 82)
    print("DEVELOPMENT-SET METRIC DEPTH VS NUSCENES LIDAR")
    print("=" * 82)
    print("Device:", device)
    print("Development scenes:", len(development_tokens))
    print("Development CAM_FRONT frames:", len(development_samples))
    print("Holdout scenes touched: 0")
    print()

    for index, sample in enumerate(
        development_samples,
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

        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=float,
        )

        image_path = DATAROOT / cam_data["filename"]
        image = cv2.imread(str(image_path))

        if image is None:
            raise FileNotFoundError(image_path)

        # RGB camera image is the ONLY model input.
        pred_depth = model.infer_image(
            image,
            input_size=518,
        ).astype(np.float32)

        lidar_depth = project_lidar_to_camera(
            nusc,
            sample,
            image.shape,
            K,
        )

        frame_true = []
        frame_pred = []

        for (x, y), true_z in lidar_depth.items():
            pred_z = float(
                pred_depth[y, x]
            )

            if not np.isfinite(pred_z):
                continue

            if pred_z <= 0:
                continue

            frame_true.append(true_z)
            frame_pred.append(pred_z)

        if frame_true:
            metrics = calculate_metrics(
                frame_true,
                frame_pred,
            )

            all_true.extend(frame_true)
            all_pred.extend(frame_pred)

            frame_rows.append(
                {
                    "scene_token": sample["scene_token"],
                    "sample_token": sample["token"],
                    "comparisons": metrics["count"],
                    "mae_m": metrics["mae_m"],
                    "median_ae_m": metrics["median_ae_m"],
                    "rmse_m": metrics["rmse_m"],
                    "mean_relative_error": metrics[
                        "mean_relative_error"
                    ],
                    "delta1": metrics["delta1"],
                }
            )

        if (
            index == 1
            or index % 50 == 0
            or index == len(development_samples)
        ):
            print(
                f"Processed {index}/"
                f"{len(development_samples)} "
                f"development CAM_FRONT frames"
            )

    if not all_true:
        raise RuntimeError(
            "No LiDAR metric-depth comparisons generated."
        )

    true_depth = np.asarray(
        all_true,
        dtype=float,
    )

    pred_depth = np.asarray(
        all_pred,
        dtype=float,
    )

    overall = calculate_metrics(
        true_depth,
        pred_depth,
    )

    bin_rows = []

    for low, high in DEPTH_BINS:
        mask = (
            (true_depth >= low)
            & (true_depth < high)
        )

        if not np.any(mask):
            continue

        metrics = calculate_metrics(
            true_depth[mask],
            pred_depth[mask],
        )

        bin_rows.append(
            {
                "min_depth_m": low,
                "max_depth_m": high,
                **metrics,
            }
        )

    print()
    print("=" * 82)
    print("OVERALL DEVELOPMENT RESULTS")
    print("=" * 82)

    print(
        "LiDAR/image depth comparisons:",
        overall["count"],
    )

    print(
        "MAE [m]:",
        f"{overall['mae_m']:.3f}",
    )

    print(
        "Median AE [m]:",
        f"{overall['median_ae_m']:.3f}",
    )

    print(
        "RMSE [m]:",
        f"{overall['rmse_m']:.3f}",
    )

    print(
        "Mean relative error:",
        f"{100 * overall['mean_relative_error']:.2f}%",
    )

    print(
        "Delta1 (<1.25x):",
        f"{100 * overall['delta1']:.2f}%",
    )

    print()
    print("ERROR BY TRUE LIDAR DEPTH")
    print("-" * 82)

    for row in bin_rows:
        print(
            f"{row['min_depth_m']:>2.0f}-"
            f"{row['max_depth_m']:<2.0f} m:"
            f"  n={row['count']:<7}"
            f"  MAE={row['mae_m']:>7.3f} m"
            f"  Median={row['median_ae_m']:>7.3f} m"
            f"  Rel={100 * row['mean_relative_error']:>7.2f}%"
            f"  D1={100 * row['delta1']:>6.2f}%"
        )

    frame_csv = (
        OUTDIR
        / "development_frame_summary.csv"
    )

    with open(frame_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=frame_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(frame_rows)

    bin_csv = (
        OUTDIR
        / "development_depth_bin_summary.csv"
    )

    with open(bin_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=bin_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(bin_rows)

    summary_path = (
        OUTDIR
        / "development_summary.json"
    )

    summary = {
        "dataset": "nuScenes v1.0-mini",
        "model": (
            "Depth Anything V2 Metric VKITTI Small"
        ),
        "model_inference_input": (
            "CAM_FRONT RGB only"
        ),
        "ground_truth": (
            "projected LIDAR_TOP surface points"
        ),
        "development_scenes": len(
            development_tokens
        ),
        "development_frames": len(
            development_samples
        ),
        "holdout_scenes_touched": 0,
        "overall": overall,
        "depth_bins": bin_rows,
    }

    with open(summary_path, "w") as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print("Saved:", frame_csv)
    print("Saved:", bin_csv)
    print("Saved:", summary_path)

    print()
    print("HOLDOUT SCENES WERE NOT EVALUATED.")


if __name__ == "__main__":
    main()
