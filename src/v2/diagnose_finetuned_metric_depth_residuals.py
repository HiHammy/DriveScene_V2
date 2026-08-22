from pathlib import Path
import json
import sys
from collections import defaultdict

import cv2
import numpy as np
import torch
import torch.nn.functional as F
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
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune"
    / "best_head_finetuned.pth"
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
    / "phase2_metric_depth_head_finetune"
)

INPUT_SIZE = 518
MAX_DEPTH = 80.0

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
)

from depth_anything_v2.dpt import DepthAnythingV2


def summarize(true_depth, pred_depth):
    true_depth = np.asarray(true_depth, dtype=np.float64)
    pred_depth = np.asarray(pred_depth, dtype=np.float64)

    residual = pred_depth - true_depth

    return {
        "count": int(len(true_depth)),
        "mean_true_m": float(np.mean(true_depth)),
        "mean_pred_m": float(np.mean(pred_depth)),
        "mean_signed_error_m": float(np.mean(residual)),
        "median_signed_error_m": float(np.median(residual)),
        "median_pred_over_true": float(
            np.median(pred_depth / true_depth)
        ),
        "mae_m": float(np.mean(np.abs(residual))),
    }


@torch.no_grad()
def predict_original_resolution(model, image):
    tensor, (h, w) = model.image2tensor(
        image,
        INPUT_SIZE,
    )

    pred = model(tensor)

    pred = F.interpolate(
        pred[:, None],
        size=(h, w),
        mode="bilinear",
        align_corners=True,
    )[0, 0]

    return pred


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    validation_scenes = split[
        "internal_validation_scenes"
    ]

    holdout_scenes = split[
        "final_evaluation_holdout"
    ]

    validation_tokens = {
        s["token"]
        for s in validation_scenes
    }

    holdout_tokens = {
        s["token"]
        for s in holdout_scenes
    }

    assert validation_tokens.isdisjoint(
        holdout_tokens
    )

    scene_name_by_token = {
        s["token"]: s["name"]
        for s in validation_scenes
    }

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"]
        in validation_tokens
    ]

    assert not any(
        sample["scene_token"]
        in holdout_tokens
        for sample in samples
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
        max_depth=MAX_DEPTH,
    )

    state = torch.load(
        CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state)
    model = model.to(device).eval()

    all_true = []
    all_pred = []

    scene_records = defaultdict(
        lambda: {
            "true": [],
            "pred": [],
        }
    )

    print("=" * 96)
    print("BEST HEAD-FINETUNED METRIC DEPTH — SIGNED RESIDUAL DIAGNOSTIC")
    print("=" * 96)
    print("Checkpoint:", CHECKPOINT)
    print("Internal-validation scenes:", len(validation_tokens))
    print("Validation frames:", len(samples))
    print("Final holdout scenes touched: 0")
    print()
    print("Positive error = prediction TOO FAR")
    print("Negative error = prediction TOO CLOSE")
    print()

    for index, sample in enumerate(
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

        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        image_path = DATAROOT / cam_data["filename"]

        image = cv2.imread(str(image_path))

        if image is None:
            raise FileNotFoundError(image_path)

        pred_map = predict_original_resolution(
            model,
            image,
        )

        lidar_depth = project_lidar_to_camera(
            nusc,
            sample,
            image.shape,
            K,
        )

        scene_name = scene_name_by_token[
            sample["scene_token"]
        ]

        for (x, y), true_z in lidar_depth.items():
            pred_z = float(
                pred_map[y, x].item()
            )

            if not np.isfinite(pred_z):
                continue

            if pred_z <= 0:
                continue

            all_true.append(float(true_z))
            all_pred.append(pred_z)

            scene_records[scene_name][
                "true"
            ].append(float(true_z))

            scene_records[scene_name][
                "pred"
            ].append(pred_z)

        if (
            index == 1
            or index % 25 == 0
            or index == len(samples)
        ):
            print(
                f"Processed "
                f"{index}/{len(samples)} frames"
            )

    true_depth = np.asarray(
        all_true,
        dtype=np.float64,
    )

    pred_depth = np.asarray(
        all_pred,
        dtype=np.float64,
    )

    overall = summarize(
        true_depth,
        pred_depth,
    )

    print()
    print("=" * 96)
    print("OVERALL")
    print("=" * 96)

    print(
        f"Comparisons:          "
        f"{overall['count']}"
    )
    print(
        f"Mean signed error:    "
        f"{overall['mean_signed_error_m']:.3f} m"
    )
    print(
        f"Median signed error:  "
        f"{overall['median_signed_error_m']:.3f} m"
    )
    print(
        f"Median pred / true:   "
        f"{overall['median_pred_over_true']:.3f}"
    )
    print(
        f"MAE:                  "
        f"{overall['mae_m']:.3f} m"
    )

    print()
    print("=" * 96)
    print("SIGNED ERROR BY TRUE DEPTH")
    print("=" * 96)

    print(
        f"{'Range':<10}"
        f"{'N':>10}"
        f"{'MeanErr':>12}"
        f"{'MedianErr':>12}"
        f"{'Median P/T':>14}"
        f"{'MAE':>10}"
    )

    bin_rows = []

    for low, high in DEPTH_BINS:
        mask = (
            (true_depth >= low)
            & (true_depth < high)
        )

        stats = summarize(
            true_depth[mask],
            pred_depth[mask],
        )

        row = {
            "min_depth_m": low,
            "max_depth_m": high,
            **stats,
        }

        bin_rows.append(row)

        print(
            f"{low:>2.0f}-{high:<2.0f} m"
            f"{stats['count']:>10}"
            f"{stats['mean_signed_error_m']:>12.3f}"
            f"{stats['median_signed_error_m']:>12.3f}"
            f"{stats['median_pred_over_true']:>14.3f}"
            f"{stats['mae_m']:>10.3f}"
        )

    print()
    print("=" * 96)
    print("SIGNED ERROR BY INTERNAL-VALIDATION SCENE")
    print("=" * 96)

    print(
        f"{'Scene':<14}"
        f"{'N':>10}"
        f"{'MeanErr':>12}"
        f"{'MedianErr':>12}"
        f"{'Median P/T':>14}"
        f"{'MAE':>10}"
    )

    scene_rows = {}

    for scene_name in sorted(scene_records):
        scene_true = np.asarray(
            scene_records[scene_name]["true"],
            dtype=np.float64,
        )

        scene_pred = np.asarray(
            scene_records[scene_name]["pred"],
            dtype=np.float64,
        )

        stats = summarize(
            scene_true,
            scene_pred,
        )

        scene_rows[scene_name] = stats

        print(
            f"{scene_name:<14}"
            f"{stats['count']:>10}"
            f"{stats['mean_signed_error_m']:>12.3f}"
            f"{stats['median_signed_error_m']:>12.3f}"
            f"{stats['median_pred_over_true']:>14.3f}"
            f"{stats['mae_m']:>10.3f}"
        )

    result = {
        "checkpoint": str(CHECKPOINT),
        "checkpoint_source": (
            "best epoch 2 head-only nuScenes fine-tune"
        ),
        "model_input": "CAM_FRONT RGB only",
        "ground_truth": (
            "projected LIDAR_TOP surface depth"
        ),
        "signed_error_definition": (
            "prediction_minus_true_depth_m"
        ),
        "internal_validation_scene_count": len(
            validation_tokens
        ),
        "internal_validation_frame_count": len(
            samples
        ),
        "final_holdout_scenes_touched": 0,
        "overall": overall,
        "depth_bins": bin_rows,
        "scenes": scene_rows,
    }

    output = (
        OUTDIR
        / "best_epoch2_signed_residuals.json"
    )

    with open(output, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("Saved:", output)
    print()
    print(
        "FINAL HOLDOUT SCENES WERE NOT EVALUATED."
    )


if __name__ == "__main__":
    main()
