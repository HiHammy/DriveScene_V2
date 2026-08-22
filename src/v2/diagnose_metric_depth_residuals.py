from pathlib import Path
import json
import sys
from collections import defaultdict

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes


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
    / "nuscenes_metric_calibration_split.json"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_residual_diagnostic"
)

DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

sys.path.insert(0, str(ROOT / "src" / "v2"))
sys.path.insert(0, str(METRIC_REPO))

from evaluate_metric_depth_development_lidar import (
    project_lidar_to_camera,
    calculate_metrics,
)

from depth_anything_v2.dpt import DepthAnythingV2


def summarize_residuals(true_depth, pred_depth):
    true_depth = np.asarray(true_depth, dtype=np.float64)
    pred_depth = np.asarray(pred_depth, dtype=np.float64)

    residual = pred_depth - true_depth
    ratio = pred_depth / true_depth

    return {
        "count": int(len(true_depth)),
        "mean_true_m": float(np.mean(true_depth)),
        "mean_pred_m": float(np.mean(pred_depth)),
        "mean_signed_error_m": float(np.mean(residual)),
        "median_signed_error_m": float(np.median(residual)),
        "median_pred_over_true": float(np.median(ratio)),
        "mae_m": float(np.mean(np.abs(residual))),
    }


def collect_split(
    nusc,
    samples,
    scene_name_by_token,
    model,
    label,
):
    records = defaultdict(
        lambda: {
            "true": [],
            "pred": [],
        }
    )

    all_true = []
    all_pred = []

    total = len(samples)

    print()
    print(f"Running {label}...")

    for index, sample in enumerate(samples, start=1):
        scene_token = sample["scene_token"]
        scene_name = scene_name_by_token[scene_token]

        cam_token = sample["data"]["CAM_FRONT"]
        cam_data = nusc.get("sample_data", cam_token)

        calib = nusc.get(
            "calibrated_sensor",
            cam_data["calibrated_sensor_token"],
        )

        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        image_path = DATAROOT / cam_data["filename"]
        image = cv2.imread(str(image_path))

        if image is None:
            raise FileNotFoundError(image_path)

        with torch.inference_mode():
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

        for (x, y), true_z in lidar_depth.items():
            pred_z = float(pred_depth[y, x])

            if not np.isfinite(pred_z):
                continue

            if pred_z <= 0:
                continue

            all_true.append(float(true_z))
            all_pred.append(pred_z)

            records[scene_name]["true"].append(
                float(true_z)
            )
            records[scene_name]["pred"].append(
                pred_z
            )

        if (
            index == 1
            or index % 50 == 0
            or index == total
        ):
            print(
                f"  {label}: "
                f"{index}/{total} frames"
            )

    return (
        np.asarray(all_true, dtype=np.float64),
        np.asarray(all_pred, dtype=np.float64),
        records,
    )


def print_range_table(title, true_depth, pred_depth):
    print()
    print(title)
    print("-" * 104)

    print(
        f"{'Range':<10}"
        f"{'N':>10}"
        f"{'MeanErr':>12}"
        f"{'MedianErr':>12}"
        f"{'Median P/T':>14}"
        f"{'MAE':>10}"
    )

    rows = []

    for low, high in DEPTH_BINS:
        mask = (
            (true_depth >= low)
            & (true_depth < high)
        )

        if not np.any(mask):
            continue

        stats = summarize_residuals(
            true_depth[mask],
            pred_depth[mask],
        )

        row = {
            "min_depth_m": low,
            "max_depth_m": high,
            **stats,
        }

        rows.append(row)

        print(
            f"{low:>2.0f}-{high:<2.0f} m"
            f"{stats['count']:>10}"
            f"{stats['mean_signed_error_m']:>12.3f}"
            f"{stats['median_signed_error_m']:>12.3f}"
            f"{stats['median_pred_over_true']:>14.3f}"
            f"{stats['mae_m']:>10.3f}"
        )

    return rows


def print_scene_table(title, records):
    print()
    print(title)
    print("-" * 104)

    print(
        f"{'Scene':<14}"
        f"{'N':>10}"
        f"{'MeanErr':>12}"
        f"{'MedianErr':>12}"
        f"{'Median P/T':>14}"
        f"{'MAE':>10}"
    )

    rows = {}

    for scene_name in sorted(records):
        true_depth = np.asarray(
            records[scene_name]["true"],
            dtype=np.float64,
        )

        pred_depth = np.asarray(
            records[scene_name]["pred"],
            dtype=np.float64,
        )

        stats = summarize_residuals(
            true_depth,
            pred_depth,
        )

        rows[scene_name] = stats

        print(
            f"{scene_name:<14}"
            f"{stats['count']:>10}"
            f"{stats['mean_signed_error_m']:>12.3f}"
            f"{stats['median_signed_error_m']:>12.3f}"
            f"{stats['median_pred_over_true']:>14.3f}"
            f"{stats['mae_m']:>10.3f}"
        )

    return rows


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    calibration_scenes = split[
        "calibration_scenes"
    ]

    validation_scenes = split[
        "internal_validation_scenes"
    ]

    holdout_scenes = split[
        "final_evaluation_holdout"
    ]

    calibration_tokens = {
        s["token"]
        for s in calibration_scenes
    }

    validation_tokens = {
        s["token"]
        for s in validation_scenes
    }

    holdout_tokens = {
        s["token"]
        for s in holdout_scenes
    }

    assert calibration_tokens.isdisjoint(
        validation_tokens
    )
    assert calibration_tokens.isdisjoint(
        holdout_tokens
    )
    assert validation_tokens.isdisjoint(
        holdout_tokens
    )

    scene_name_by_token = {
        s["token"]: s["name"]
        for s in (
            calibration_scenes
            + validation_scenes
            + holdout_scenes
        )
    }

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    calibration_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"]
        in calibration_tokens
    ]

    validation_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"]
        in validation_tokens
    ]

    # Absolute leakage protection.
    assert not any(
        s["scene_token"] in holdout_tokens
        for s in calibration_samples
    )

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in validation_samples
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

    print("=" * 104)
    print("PHASE 2 METRIC-DEPTH SIGNED-RESIDUAL DIAGNOSTIC")
    print("=" * 104)
    print("Device:", device)
    print("Calibration scenes:", len(calibration_tokens))
    print("Internal validation scenes:", len(validation_tokens))
    print("Final holdout scenes touched: 0")

    cal_true, cal_pred, cal_records = collect_split(
        nusc,
        calibration_samples,
        scene_name_by_token,
        model,
        "CALIBRATION",
    )

    val_true, val_pred, val_records = collect_split(
        nusc,
        validation_samples,
        scene_name_by_token,
        model,
        "INTERNAL VALIDATION",
    )

    cal_overall = summarize_residuals(
        cal_true,
        cal_pred,
    )

    val_overall = summarize_residuals(
        val_true,
        val_pred,
    )

    print()
    print("=" * 104)
    print("OVERALL SIGNED ERROR")
    print("=" * 104)

    print()
    print("CALIBRATION")
    print(
        f"  Mean signed error:   "
        f"{cal_overall['mean_signed_error_m']:.3f} m"
    )
    print(
        f"  Median signed error: "
        f"{cal_overall['median_signed_error_m']:.3f} m"
    )
    print(
        f"  Median pred / true:  "
        f"{cal_overall['median_pred_over_true']:.3f}"
    )
    print(
        f"  MAE:                 "
        f"{cal_overall['mae_m']:.3f} m"
    )

    print()
    print("INTERNAL VALIDATION")
    print(
        f"  Mean signed error:   "
        f"{val_overall['mean_signed_error_m']:.3f} m"
    )
    print(
        f"  Median signed error: "
        f"{val_overall['median_signed_error_m']:.3f} m"
    )
    print(
        f"  Median pred / true:  "
        f"{val_overall['median_pred_over_true']:.3f}"
    )
    print(
        f"  MAE:                 "
        f"{val_overall['mae_m']:.3f} m"
    )

    cal_bins = print_range_table(
        "CALIBRATION — SIGNED ERROR BY TRUE DEPTH",
        cal_true,
        cal_pred,
    )

    val_bins = print_range_table(
        "INTERNAL VALIDATION — SIGNED ERROR BY TRUE DEPTH",
        val_true,
        val_pred,
    )

    cal_scene_stats = print_scene_table(
        "CALIBRATION — ERROR BY SCENE",
        cal_records,
    )

    val_scene_stats = print_scene_table(
        "INTERNAL VALIDATION — ERROR BY SCENE",
        val_records,
    )

    result = {
        "dataset": "nuScenes v1.0-mini",
        "model": (
            "Depth Anything V2 Metric VKITTI Small"
        ),
        "model_input": "CAM_FRONT RGB only",
        "ground_truth": (
            "projected LIDAR_TOP surface depth"
        ),
        "final_holdout_scenes_touched": 0,
        "signed_error_definition": (
            "prediction_minus_true_depth_m"
        ),
        "calibration": {
            "overall": cal_overall,
            "depth_bins": cal_bins,
            "scenes": cal_scene_stats,
        },
        "internal_validation": {
            "overall": val_overall,
            "depth_bins": val_bins,
            "scenes": val_scene_stats,
        },
    }

    output_path = (
        OUTDIR
        / "signed_residual_diagnostic.json"
    )

    with open(output_path, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("=" * 104)
    print("DIAGNOSTIC COMPLETE")
    print("=" * 104)
    print("Saved:", output_path)
    print()
    print("Positive residual = prediction TOO FAR.")
    print("Negative residual = prediction TOO CLOSE.")
    print()
    print("FINAL HOLDOUT SCENES WERE NOT EVALUATED.")


if __name__ == "__main__":
    main()
