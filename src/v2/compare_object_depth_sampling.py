from pathlib import Path
import json
import sys

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.geometry_utils import BoxVisibility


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
    / "phase2_metric_depth_head_finetune_run2"
    / "epoch1_range_balanced.pth"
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
    / "phase2_object_metric_xyz"
)

INPUT_SIZE = 518
MAX_DEPTH = 80.0


sys.path.insert(0, str(METRIC_REPO))

from depth_anything_v2.dpt import DepthAnythingV2


@torch.no_grad()
def predict_depth(model, image):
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

    return pred.cpu().numpy()


def project_box_to_2d(box, K, width, height):
    corners = box.corners()

    if np.any(corners[2] <= 1.0):
        return None

    projected = K @ corners

    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    x1 = float(np.clip(np.min(u), 0, width - 1))
    x2 = float(np.clip(np.max(u), 0, width - 1))

    y1 = float(np.clip(np.min(v), 0, height - 1))
    y2 = float(np.clip(np.max(v), 0, height - 1))

    if x2 <= x1 or y2 <= y1:
        return None

    return x1, y1, x2, y2


def valid_values(depth_map, xa, ya, xb, yb):
    h, w = depth_map.shape

    xa = max(0, int(xa))
    xb = min(w, int(xb))

    ya = max(0, int(ya))
    yb = min(h, int(yb))

    if xb <= xa or yb <= ya:
        return None

    patch = depth_map[
        ya:yb,
        xa:xb,
    ]

    values = patch[
        np.isfinite(patch)
        & (patch > 0)
        & (patch <= MAX_DEPTH)
    ]

    if len(values) == 0:
        return None

    return values


def sample_methods(depth_map, bbox):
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

    if not (
        0 <= cx < w
        and 0 <= cy < h
    ):
        return None

    center_value = float(
        depth_map[cy, cx]
    )

    central = valid_values(
        depth_map,
        cx - radius,
        cy - radius,
        cx + radius + 1,
        cy + radius + 1,
    )

    # Lower-center patch.
    lower_cy = int(
        round(
            y1 + 0.65 * box_h
        )
    )

    lower = valid_values(
        depth_map,
        cx - radius,
        lower_cy - radius,
        cx + radius + 1,
        lower_cy + radius + 1,
    )

    # Inner 50% of the bounding box.
    inner = valid_values(
        depth_map,
        x1 + 0.25 * box_w,
        y1 + 0.25 * box_h,
        x2 - 0.25 * box_w,
        y2 - 0.25 * box_h,
    )

    if (
        central is None
        or lower is None
        or inner is None
        or not np.isfinite(center_value)
        or center_value <= 0
    ):
        return None

    return {
        "center_pixel": center_value,

        "central_median": float(
            np.median(central)
        ),

        "central_p25": float(
            np.percentile(
                central,
                25,
            )
        ),

        "central_p75": float(
            np.percentile(
                central,
                75,
            )
        ),

        "lower_center_median": float(
            np.median(lower)
        ),

        "inner_box_median": float(
            np.median(inner)
        ),
    }


def summarize(errors):
    arr = np.asarray(
        errors,
        dtype=np.float64,
    )

    return {
        "count": int(len(arr)),
        "mae_m": float(
            np.mean(np.abs(arr))
        ),
        "median_ae_m": float(
            np.median(np.abs(arr))
        ),
        "mean_signed_error_m": float(
            np.mean(arr)
        ),
    }


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    validation_tokens = {
        s["token"]
        for s in split[
            "internal_validation_scenes"
        ]
    }

    holdout_tokens = {
        s["token"]
        for s in split[
            "final_evaluation_holdout"
        ]
    }

    assert validation_tokens.isdisjoint(
        holdout_tokens
    )

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    samples = [
        s for s in nusc.sample
        if s["scene_token"]
        in validation_tokens
    ]

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in samples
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

    method_errors = {}

    total_objects = 0

    print("=" * 92)
    print("OBJECT DEPTH-SAMPLING COMPARISON")
    print("=" * 92)
    print("Internal-validation frames:", len(samples))
    print("Frozen metric-depth model:", CHECKPOINT)
    print("Consumed final holdout reused: NO")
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

        image_path = (
            DATAROOT
            / cam_data["filename"]
        )

        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            raise FileNotFoundError(
                image_path
            )

        height, width = image.shape[:2]

        depth_map = predict_depth(
            model,
            image,
        )

        _, boxes, K = nusc.get_sample_data(
            cam_token,
            box_vis_level=BoxVisibility.ANY,
        )

        K = np.asarray(
            K,
            dtype=np.float64,
        )

        for box in boxes:
            if not box.name.startswith(
                "vehicle."
            ):
                continue

            ann = nusc.get(
                "sample_annotation",
                box.token,
            )

            if int(
                ann["visibility_token"]
            ) < 3:
                continue

            true_z = float(
                box.center[2]
            )

            if (
                true_z < 1.0
                or true_z >= MAX_DEPTH
            ):
                continue

            bbox = project_box_to_2d(
                box,
                K,
                width,
                height,
            )

            if bbox is None:
                continue

            x1, y1, x2, y2 = bbox

            if (
                x2 - x1 < 12
                or y2 - y1 < 12
            ):
                continue

            values = sample_methods(
                depth_map,
                bbox,
            )

            if values is None:
                continue

            total_objects += 1

            for name, pred_z in values.items():
                method_errors.setdefault(
                    name,
                    [],
                ).append(
                    pred_z - true_z
                )

        if (
            index == 1
            or index % 25 == 0
            or index == len(samples)
        ):
            print(
                f"Processed "
                f"{index}/{len(samples)} frames"
            )

    print()
    print("=" * 92)
    print("DEPTH SAMPLING RESULTS")
    print("=" * 92)

    results = {}

    print(
        f"{'Method':<24}"
        f"{'N':>8}"
        f"{'MAE':>12}"
        f"{'Median AE':>14}"
        f"{'Mean signed':>14}"
    )

    for name in sorted(
        method_errors
    ):
        stats = summarize(
            method_errors[name]
        )

        results[name] = stats

        print(
            f"{name:<24}"
            f"{stats['count']:>8}"
            f"{stats['mae_m']:>12.3f}"
            f"{stats['median_ae_m']:>14.3f}"
            f"{stats['mean_signed_error_m']:>14.3f}"
        )

    output = (
        OUTDIR
        / "object_depth_sampling_comparison.json"
    )

    with open(output, "w") as f:
        json.dump(
            {
                "object_count": total_objects,
                "results": results,
                "frozen_checkpoint": str(
                    CHECKPOINT
                ),
                "evaluation_split": (
                    "internal validation"
                ),
                "consumed_final_holdout_reused": False,
            },
            f,
            indent=2,
        )

    print()
    print("Saved:", output)
    print()
    print(
        "FINAL CONSUMED HOLDOUT WAS NOT REUSED."
    )


if __name__ == "__main__":
    main()
