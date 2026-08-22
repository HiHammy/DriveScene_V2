from pathlib import Path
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
    / "phase2_metric_depth_calibration"
)

sys.path.insert(0, str(ROOT / "src" / "v2"))
sys.path.insert(0, str(METRIC_REPO))

from evaluate_metric_depth_development_lidar import (
    project_lidar_to_camera,
    calculate_metrics,
)

from depth_anything_v2.dpt import DepthAnythingV2


DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]


def collect_pairs(
    nusc,
    samples,
    model,
    device,
    label,
):
    true_values = []
    pred_values = []

    total = len(samples)

    print()
    print(f"Collecting {label} depth pairs...")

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
            dtype=float,
        )

        image_path = DATAROOT / cam_data["filename"]
        image = cv2.imread(str(image_path))

        if image is None:
            raise FileNotFoundError(image_path)

        # Monocular RGB is the ONLY model input.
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
                f"  {label}: processed "
                f"{index}/{total} frames"
            )

    return (
        np.asarray(true_values, dtype=np.float64),
        np.asarray(pred_values, dtype=np.float64),
    )


def print_metrics(title, metrics):
    print(title)
    print(
        f"  Comparisons:          {metrics['count']}"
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


def depth_bin_metrics(true_depth, pred_depth):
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

        rows.append(
            {
                "min_depth_m": low,
                "max_depth_m": high,
                **metrics,
            }
        )

    return rows


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    calibration_tokens = {
        scene["token"]
        for scene in split["calibration_scenes"]
    }

    validation_tokens = {
        scene["token"]
        for scene in split[
            "internal_validation_scenes"
        ]
    }

    holdout_tokens = {
        scene["token"]
        for scene in split[
            "final_evaluation_holdout"
        ]
    }

    # Leakage protection.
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

    # Hard final-holdout safety checks.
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
    print("PHASE 2 METRIC-DEPTH CALIBRATION EXPERIMENT")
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

    print()
    print(
        "Calibration frames:",
        len(calibration_samples),
    )
    print(
        "Validation frames:",
        len(validation_samples),
    )

    cal_true, cal_pred = collect_pairs(
        nusc,
        calibration_samples,
        model,
        device,
        "CALIBRATION",
    )

    # ----------------------------------------------------------
    # Fit 1: scale only
    #
    # Minimize:
    #
    #     ||a * prediction - truth||^2
    #
    # Closed-form least-squares solution.
    # ----------------------------------------------------------

    scale = float(
        np.dot(cal_pred, cal_true)
        / np.dot(cal_pred, cal_pred)
    )

    # ----------------------------------------------------------
    # Fit 2: scale + offset
    #
    #     truth ~= a * prediction + b
    # ----------------------------------------------------------

    A = np.column_stack(
        [
            cal_pred,
            np.ones_like(cal_pred),
        ]
    )

    affine_params, _, _, _ = np.linalg.lstsq(
        A,
        cal_true,
        rcond=None,
    )

    affine_scale = float(
        affine_params[0]
    )

    affine_offset = float(
        affine_params[1]
    )

    print()
    print("=" * 82)
    print("FITTED USING CALIBRATION SCENES ONLY")
    print("=" * 82)

    print(
        f"Scale-only coefficient a: "
        f"{scale:.8f}"
    )

    print(
        f"Affine scale a:            "
        f"{affine_scale:.8f}"
    )

    print(
        f"Affine offset b [m]:       "
        f"{affine_offset:.8f}"
    )

    # The internal validation scenes are touched only
    # after calibration parameters have been fitted.
    val_true, val_pred_raw = collect_pairs(
        nusc,
        validation_samples,
        model,
        device,
        "INTERNAL VALIDATION",
    )

    val_pred_scale = (
        scale * val_pred_raw
    )

    val_pred_affine = (
        affine_scale * val_pred_raw
        + affine_offset
    )

    raw_metrics = calculate_metrics(
        val_true,
        val_pred_raw,
    )

    scale_metrics = calculate_metrics(
        val_true,
        val_pred_scale,
    )

    affine_metrics = calculate_metrics(
        val_true,
        val_pred_affine,
    )

    print()
    print("=" * 82)
    print("INTERNAL VALIDATION RESULTS")
    print("=" * 82)

    print()
    print_metrics(
        "A. RAW PRETRAINED METRIC DEPTH",
        raw_metrics,
    )

    print()
    print_metrics(
        "B. GLOBAL SCALE ONLY",
        scale_metrics,
    )

    print()
    print_metrics(
        "C. GLOBAL SCALE + OFFSET",
        affine_metrics,
    )

    methods = {
        "raw": val_pred_raw,
        "scale_only": val_pred_scale,
        "scale_plus_offset": val_pred_affine,
    }

    bin_results = {}

    print()
    print("=" * 82)
    print("INTERNAL VALIDATION MAE BY TRUE DEPTH")
    print("=" * 82)

    for name, predictions in methods.items():
        rows = depth_bin_metrics(
            val_true,
            predictions,
        )

        bin_results[name] = rows

        print()
        print(name.upper())

        for row in rows:
            print(
                f"  "
                f"{row['min_depth_m']:>2.0f}-"
                f"{row['max_depth_m']:<2.0f} m:"
                f"  n={row['count']:<7}"
                f"  MAE={row['mae_m']:>7.3f} m"
                f"  Median={row['median_ae_m']:>7.3f} m"
                f"  Rel="
                f"{100 * row['mean_relative_error']:>7.2f}%"
                f"  D1="
                f"{100 * row['delta1']:>6.2f}%"
            )

    result = {
        "dataset": "nuScenes v1.0-mini",
        "model": (
            "Depth Anything V2 Metric VKITTI Small"
        ),
        "inference_input": "CAM_FRONT RGB only",
        "ground_truth": (
            "projected LIDAR_TOP surface depth"
        ),
        "calibration_scene_count": len(
            calibration_tokens
        ),
        "calibration_frame_count": len(
            calibration_samples
        ),
        "calibration_pair_count": int(
            len(cal_true)
        ),
        "internal_validation_scene_count": len(
            validation_tokens
        ),
        "internal_validation_frame_count": len(
            validation_samples
        ),
        "internal_validation_pair_count": int(
            len(val_true)
        ),
        "final_holdout_scenes_touched": 0,
        "fitted_parameters": {
            "scale_only_a": scale,
            "affine_a": affine_scale,
            "affine_b_m": affine_offset,
        },
        "internal_validation": {
            "raw": raw_metrics,
            "scale_only": scale_metrics,
            "scale_plus_offset": affine_metrics,
        },
        "depth_bins": bin_results,
    }

    output_path = (
        OUTDIR
        / "metric_calibration_results.json"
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

    print("Saved:", output_path)
    print()
    print(
        "FINAL HOLDOUT SCENES WERE NOT EVALUATED."
    )


if __name__ == "__main__":
    main()
