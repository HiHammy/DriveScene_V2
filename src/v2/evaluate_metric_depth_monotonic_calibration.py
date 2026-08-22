from pathlib import Path
import csv
import json
import sys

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
    / "phase2_metric_depth_monotonic"
)

NUM_QUANTILE_BINS = 32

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


def collect_pairs(
    nusc,
    samples,
    model,
    label,
):
    true_values = []
    pred_values = []

    total = len(samples)

    print()
    print(f"Collecting {label} pairs...")

    for index, sample in enumerate(samples, start=1):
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

        image_path = DATAROOT / cam_data["filename"]

        image = cv2.imread(str(image_path))

        if image is None:
            raise FileNotFoundError(image_path)

        # RGB camera image remains the ONLY inference input.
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

            true_values.append(float(true_z))
            pred_values.append(pred_z)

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
        np.asarray(true_values, dtype=np.float64),
        np.asarray(pred_values, dtype=np.float64),
    )


def weighted_pava(values, weights):
    """
    Weighted pooled-adjacent-violators algorithm.

    Converts a sequence into the closest non-decreasing
    sequence under weighted squared error.
    """
    blocks = []

    for i, (value, weight) in enumerate(
        zip(values, weights)
    ):
        blocks.append(
            {
                "start": i,
                "end": i,
                "weight": float(weight),
                "value": float(value),
            }
        )

        while (
            len(blocks) >= 2
            and blocks[-2]["value"] > blocks[-1]["value"]
        ):
            right = blocks.pop()
            left = blocks.pop()

            total_weight = (
                left["weight"]
                + right["weight"]
            )

            merged_value = (
                left["value"] * left["weight"]
                + right["value"] * right["weight"]
            ) / total_weight

            blocks.append(
                {
                    "start": left["start"],
                    "end": right["end"],
                    "weight": total_weight,
                    "value": merged_value,
                }
            )

    output = np.empty(
        len(values),
        dtype=np.float64,
    )

    for block in blocks:
        output[
            block["start"]:
            block["end"] + 1
        ] = block["value"]

    return output


def fit_monotonic_mapping(
    true_depth,
    pred_depth,
):
    quantiles = np.linspace(
        0.0,
        1.0,
        NUM_QUANTILE_BINS + 1,
    )

    edges = np.quantile(
        pred_depth,
        quantiles,
    )

    edges = np.unique(edges)

    x_knots = []
    y_knots = []
    counts = []

    for i in range(len(edges) - 1):
        low = edges[i]
        high = edges[i + 1]

        if i == len(edges) - 2:
            mask = (
                (pred_depth >= low)
                & (pred_depth <= high)
            )
        else:
            mask = (
                (pred_depth >= low)
                & (pred_depth < high)
            )

        if not np.any(mask):
            continue

        x_knots.append(
            float(np.median(pred_depth[mask]))
        )

        y_knots.append(
            float(np.median(true_depth[mask]))
        )

        counts.append(
            int(np.sum(mask))
        )

    x_knots = np.asarray(
        x_knots,
        dtype=np.float64,
    )

    y_knots = np.asarray(
        y_knots,
        dtype=np.float64,
    )

    counts = np.asarray(
        counts,
        dtype=np.float64,
    )

    monotonic_y = weighted_pava(
        y_knots,
        counts,
    )

    return (
        x_knots,
        y_knots,
        monotonic_y,
        counts.astype(int),
    )


def apply_mapping(
    pred_depth,
    x_knots,
    y_knots,
):
    corrected = np.interp(
        pred_depth,
        x_knots,
        y_knots,
        left=y_knots[0],
        right=y_knots[-1],
    )

    # Evaluation domain is explicitly 1-80 m.
    corrected = np.clip(
        corrected,
        1.0,
        80.0,
    )

    return corrected


def print_metrics(title, metrics):
    print()
    print(title)

    print(
        f"  Comparisons:          "
        f"{metrics['count']}"
    )

    print(
        f"  MAE [m]:              "
        f"{metrics['mae_m']:.3f}"
    )

    print(
        f"  Median AE [m]:        "
        f"{metrics['median_ae_m']:.3f}"
    )

    print(
        f"  RMSE [m]:             "
        f"{metrics['rmse_m']:.3f}"
    )

    print(
        f"  Mean relative error:  "
        f"{100 * metrics['mean_relative_error']:.2f}%"
    )

    print(
        f"  Delta1 (<1.25x):      "
        f"{100 * metrics['delta1']:.2f}%"
    )


def print_depth_bins(
    title,
    true_depth,
    pred_depth,
):
    print()
    print(title)
    print("-" * 82)

    rows = []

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

        row = {
            "min_depth_m": low,
            "max_depth_m": high,
            **metrics,
        }

        rows.append(row)

        print(
            f"{low:>2.0f}-{high:<2.0f} m:"
            f"  n={metrics['count']:<7}"
            f"  MAE={metrics['mae_m']:>7.3f} m"
            f"  Median={metrics['median_ae_m']:>7.3f} m"
            f"  Rel="
            f"{100 * metrics['mean_relative_error']:>7.2f}%"
            f"  D1="
            f"{100 * metrics['delta1']:>6.2f}%"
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
        scene["token"]
        for scene in calibration_scenes
    }

    validation_tokens = {
        scene["token"]
        for scene in validation_scenes
    }

    holdout_tokens = {
        scene["token"]
        for scene in holdout_scenes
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

    assert not any(
        sample["scene_token"] in holdout_tokens
        for sample in calibration_samples
    )

    assert not any(
        sample["scene_token"] in holdout_tokens
        for sample in validation_samples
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

    print("=" * 82)
    print("PHASE 2 MONOTONIC METRIC-DEPTH CALIBRATION")
    print("=" * 82)

    print("Device:", device)
    print(
        "Calibration scenes:",
        len(calibration_tokens),
    )
    print(
        "Internal validation scenes:",
        len(validation_tokens),
    )
    print("Final holdout scenes touched: 0")
    print(
        "Monotonic quantile bins:",
        NUM_QUANTILE_BINS,
    )

    cal_true, cal_pred = collect_pairs(
        nusc,
        calibration_samples,
        model,
        "CALIBRATION",
    )

    (
        x_knots,
        raw_y_knots,
        monotonic_y_knots,
        knot_counts,
    ) = fit_monotonic_mapping(
        cal_true,
        cal_pred,
    )

    print()
    print("=" * 82)
    print("FITTED MONOTONIC MAPPING")
    print("=" * 82)

    print()
    print(
        f"{'Predicted':>12}"
        f"{'Raw GT med':>14}"
        f"{'Monotonic':>14}"
        f"{'N':>10}"
    )

    for x, raw_y, mono_y, count in zip(
        x_knots,
        raw_y_knots,
        monotonic_y_knots,
        knot_counts,
    ):
        print(
            f"{x:>12.3f}"
            f"{raw_y:>14.3f}"
            f"{mono_y:>14.3f}"
            f"{count:>10}"
        )

    val_true, val_pred_raw = collect_pairs(
        nusc,
        validation_samples,
        model,
        "INTERNAL VALIDATION",
    )

    val_pred_corrected = apply_mapping(
        val_pred_raw,
        x_knots,
        monotonic_y_knots,
    )

    raw_metrics = calculate_metrics(
        val_true,
        val_pred_raw,
    )

    corrected_metrics = calculate_metrics(
        val_true,
        val_pred_corrected,
    )

    print()
    print("=" * 82)
    print("INTERNAL VALIDATION RESULTS")
    print("=" * 82)

    print_metrics(
        "A. RAW PRETRAINED METRIC DEPTH",
        raw_metrics,
    )

    print_metrics(
        "B. MONOTONIC NONLINEAR CALIBRATION",
        corrected_metrics,
    )

    mae_change = (
        corrected_metrics["mae_m"]
        - raw_metrics["mae_m"]
    )

    mae_percent_change = (
        100.0
        * mae_change
        / raw_metrics["mae_m"]
    )

    print()
    print(
        "MAE change:"
        f" {mae_change:+.3f} m"
        f" ({mae_percent_change:+.2f}%)"
    )

    raw_bins = print_depth_bins(
        "RAW — MAE BY TRUE DEPTH",
        val_true,
        val_pred_raw,
    )

    corrected_bins = print_depth_bins(
        "MONOTONIC CALIBRATION — MAE BY TRUE DEPTH",
        val_true,
        val_pred_corrected,
    )

    knot_csv = (
        OUTDIR
        / "monotonic_calibration_knots.csv"
    )

    with open(knot_csv, "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow(
            [
                "predicted_depth_knot_m",
                "raw_median_true_depth_m",
                "monotonic_true_depth_m",
                "calibration_count",
            ]
        )

        for row in zip(
            x_knots,
            raw_y_knots,
            monotonic_y_knots,
            knot_counts,
        ):
            writer.writerow(row)

    result = {
        "dataset": "nuScenes v1.0-mini",
        "model": (
            "Depth Anything V2 Metric VKITTI Small"
        ),
        "model_input": "CAM_FRONT RGB only",
        "ground_truth": (
            "projected LIDAR_TOP surface depth"
        ),
        "method": (
            "32-bin prediction-quantile median mapping "
            "with weighted pooled-adjacent-violators "
            "monotonic constraint"
        ),
        "calibration_scenes": [
            s["name"]
            for s in calibration_scenes
        ],
        "internal_validation_scenes": [
            s["name"]
            for s in validation_scenes
        ],
        "final_holdout_scenes_touched": 0,
        "calibration_pairs": int(
            len(cal_true)
        ),
        "validation_pairs": int(
            len(val_true)
        ),
        "internal_validation": {
            "raw": raw_metrics,
            "monotonic_calibration": corrected_metrics,
            "mae_change_m": float(
                mae_change
            ),
            "mae_percent_change": float(
                mae_percent_change
            ),
        },
        "raw_depth_bins": raw_bins,
        "corrected_depth_bins": corrected_bins,
    }

    output_path = (
        OUTDIR
        / "monotonic_calibration_results.json"
    )

    with open(output_path, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("=" * 82)
    print("EXPERIMENT COMPLETE")
    print("=" * 82)

    print("Saved:", knot_csv)
    print("Saved:", output_path)

    print()
    print(
        "FINAL HOLDOUT SCENES WERE NOT EVALUATED."
    )


if __name__ == "__main__":
    main()
