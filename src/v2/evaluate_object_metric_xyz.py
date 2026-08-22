from pathlib import Path
import csv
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

DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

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

    # Skip boxes crossing/behind the camera plane.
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


def robust_object_depth(depth_map, bbox):
    x1, y1, x2, y2 = bbox

    u = 0.5 * (x1 + x2)
    v = 0.5 * (y1 + y2)

    box_w = x2 - x1
    box_h = y2 - y1

    # Central patch only:
    # reduces contamination from box edges/background.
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

    patch = depth_map[
        ya:yb,
        xa:xb,
    ]

    valid = (
        np.isfinite(patch)
        & (patch > 0)
        & (patch <= MAX_DEPTH)
    )

    if not np.any(valid):
        return None

    z = float(
        np.median(patch[valid])
    )

    return u, v, z, radius


def summarize(rows):
    if not rows:
        raise RuntimeError(
            "No valid object rows."
        )

    z_abs = np.asarray(
        [r["abs_error_z_m"] for r in rows],
        dtype=np.float64,
    )

    x_abs = np.asarray(
        [r["abs_error_x_m"] for r in rows],
        dtype=np.float64,
    )

    y_abs = np.asarray(
        [r["abs_error_y_m"] for r in rows],
        dtype=np.float64,
    )

    xyz = np.asarray(
        [r["xyz_error_m"] for r in rows],
        dtype=np.float64,
    )

    ground = np.asarray(
        [r["ground_plane_xz_error_m"] for r in rows],
        dtype=np.float64,
    )

    signed_z = np.asarray(
        [r["signed_error_z_m"] for r in rows],
        dtype=np.float64,
    )

    return {
        "count": len(rows),

        "x_mae_m": float(
            np.mean(x_abs)
        ),

        "y_mae_m": float(
            np.mean(y_abs)
        ),

        "z_mae_m": float(
            np.mean(z_abs)
        ),

        "z_median_ae_m": float(
            np.median(z_abs)
        ),

        "z_mean_signed_error_m": float(
            np.mean(signed_z)
        ),

        "xyz_mean_error_m": float(
            np.mean(xyz)
        ),

        "xyz_median_error_m": float(
            np.median(xyz)
        ),

        "ground_plane_xz_mean_error_m": float(
            np.mean(ground)
        ),

        "ground_plane_xz_median_error_m": float(
            np.median(ground)
        ),
    }


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not CHECKPOINT.exists():
        raise FileNotFoundError(
            CHECKPOINT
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

    if device != "cuda":
        raise RuntimeError(
            "CUDA expected."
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

    model = model.to(
        device
    ).eval()

    rows = []

    skipped_visibility = 0
    skipped_small = 0
    skipped_geometry = 0

    print("=" * 94)
    print("PHASE 2 — OBJECT-LEVEL METRIC XYZ BASELINE")
    print("=" * 94)

    print("Model:", CHECKPOINT)
    print("Device:", device)
    print(
        "Internal-validation scenes:",
        len(validation_tokens),
    )
    print(
        "CAM_FRONT frames:",
        len(samples),
    )
    print(
        "Final consumed holdout used:",
        "NO",
    )

    print()
    print(
        "Object region source: nuScenes GT box "
        "(evaluation scaffolding only)"
    )

    print(
        "Metric depth source: frozen camera-only "
        "DriveScene model"
    )

    print()
    print(
        "This experiment isolates metric geometry "
        "from detector/tracker error."
    )

    for frame_index, sample in enumerate(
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

        fx = float(K[0, 0])
        fy = float(K[1, 1])
        cx = float(K[0, 2])
        cy = float(K[1, 2])

        for box in boxes:
            # Start with vehicles only.
            if not box.name.startswith(
                "vehicle."
            ):
                continue

            ann = nusc.get(
                "sample_annotation",
                box.token,
            )

            # Keep reasonably visible objects.
            if int(
                ann["visibility_token"]
            ) < 3:
                skipped_visibility += 1
                continue

            true_x = float(
                box.center[0]
            )

            true_y = float(
                box.center[1]
            )

            true_z = float(
                box.center[2]
            )

            if (
                true_z < 1.0
                or true_z >= MAX_DEPTH
            ):
                skipped_geometry += 1
                continue

            bbox = project_box_to_2d(
                box,
                K,
                width,
                height,
            )

            if bbox is None:
                skipped_geometry += 1
                continue

            x1, y1, x2, y2 = bbox

            box_w = x2 - x1
            box_h = y2 - y1

            if (
                box_w < 12
                or box_h < 12
            ):
                skipped_small += 1
                continue

            estimate = robust_object_depth(
                depth_map,
                bbox,
            )

            if estimate is None:
                skipped_geometry += 1
                continue

            u, v, pred_z, radius = estimate

            pred_x = (
                (u - cx)
                * pred_z
                / fx
            )

            pred_y = (
                (v - cy)
                * pred_z
                / fy
            )

            dx = pred_x - true_x
            dy = pred_y - true_y
            dz = pred_z - true_z

            xyz_error = float(
                np.sqrt(
                    dx * dx
                    + dy * dy
                    + dz * dz
                )
            )

            ground_error = float(
                np.sqrt(
                    dx * dx
                    + dz * dz
                )
            )

            rows.append(
                {
                    "scene_token": (
                        sample["scene_token"]
                    ),
                    "sample_token": (
                        sample["token"]
                    ),
                    "annotation_token": (
                        box.token
                    ),
                    "category": (
                        box.name
                    ),

                    "bbox_x1": x1,
                    "bbox_y1": y1,
                    "bbox_x2": x2,
                    "bbox_y2": y2,

                    "anchor_u": u,
                    "anchor_v": v,
                    "patch_radius_px": radius,

                    "true_x_m": true_x,
                    "true_y_m": true_y,
                    "true_z_m": true_z,

                    "pred_x_m": pred_x,
                    "pred_y_m": pred_y,
                    "pred_z_m": pred_z,

                    "signed_error_x_m": dx,
                    "signed_error_y_m": dy,
                    "signed_error_z_m": dz,

                    "abs_error_x_m": abs(dx),
                    "abs_error_y_m": abs(dy),
                    "abs_error_z_m": abs(dz),

                    "ground_plane_xz_error_m": (
                        ground_error
                    ),

                    "xyz_error_m": (
                        xyz_error
                    ),
                }
            )

        if (
            frame_index == 1
            or frame_index % 25 == 0
            or frame_index == len(samples)
        ):
            print(
                f"Processed "
                f"{frame_index}/{len(samples)} frames "
                f"| usable vehicle anchors={len(rows)}"
            )

    overall = summarize(
        rows
    )

    print()
    print("=" * 94)
    print("OBJECT-LEVEL XYZ RESULTS")
    print("=" * 94)

    print(
        "Usable vehicle observations:",
        overall["count"],
    )

    print()
    print("AXIS ERRORS")

    print(
        f"  X lateral MAE:       "
        f"{overall['x_mae_m']:.3f} m"
    )

    print(
        f"  Y vertical MAE:      "
        f"{overall['y_mae_m']:.3f} m"
    )

    print(
        f"  Z forward MAE:       "
        f"{overall['z_mae_m']:.3f} m"
    )

    print(
        f"  Z median AE:         "
        f"{overall['z_median_ae_m']:.3f} m"
    )

    print(
        f"  Z mean signed error: "
        f"{overall['z_mean_signed_error_m']:+.3f} m"
    )

    print()
    print("3D POSITION ERRORS")

    print(
        f"  Mean XYZ error:      "
        f"{overall['xyz_mean_error_m']:.3f} m"
    )

    print(
        f"  Median XYZ error:    "
        f"{overall['xyz_median_error_m']:.3f} m"
    )

    print(
        f"  Mean ground XZ err:  "
        f"{overall['ground_plane_xz_mean_error_m']:.3f} m"
    )

    print(
        f"  Median ground XZ:    "
        f"{overall['ground_plane_xz_median_error_m']:.3f} m"
    )

    print()
    print("=" * 94)
    print("ERROR BY TRUE OBJECT-CENTER Z")
    print("=" * 94)

    bin_results = []

    for low, high in DEPTH_BINS:
        subset = [
            r for r in rows
            if (
                r["true_z_m"] >= low
                and r["true_z_m"] < high
            )
        ]

        if not subset:
            continue

        stats = summarize(
            subset
        )

        bin_results.append(
            {
                "min_depth_m": low,
                "max_depth_m": high,
                **stats,
            }
        )

        print(
            f"{low:>2.0f}-{high:<2.0f} m:"
            f" n={stats['count']:<5}"
            f" Z_MAE={stats['z_mae_m']:>7.3f} m"
            f" XYZ={stats['xyz_mean_error_m']:>7.3f} m"
            f" XZ={stats['ground_plane_xz_mean_error_m']:>7.3f} m"
        )

    print()
    print("Skipped:")
    print(
        "  low visibility:",
        skipped_visibility,
    )
    print(
        "  small boxes:",
        skipped_small,
    )
    print(
        "  invalid geometry/depth:",
        skipped_geometry,
    )

    csv_path = (
        OUTDIR
        / "object_metric_xyz_samples.csv"
    )

    with open(
        csv_path,
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "dataset": "nuScenes v1.0-mini",
        "evaluation_split": (
            "internal validation only"
        ),
        "model": (
            "frozen one-epoch "
            "range-balanced metric depth"
        ),
        "checkpoint": str(
            CHECKPOINT
        ),
        "object_region_source": (
            "nuScenes GT projected 3D boxes; "
            "evaluation scaffolding only"
        ),
        "model_input": (
            "CAM_FRONT RGB only"
        ),
        "object_type": (
            "vehicle.*"
        ),
        "visibility_threshold": 3,
        "final_consumed_holdout_reused": False,
        "overall": overall,
        "depth_bins": bin_results,
        "important_claim_boundary": (
            "Depth is sampled from a visible central object region "
            "and backprojected to an object-associated metric anchor. "
            "The comparison target is the nuScenes 3D box center, "
            "so this is an object-center approximation baseline, "
            "not proof that monocular surface depth equals physical "
            "3D object centroid depth."
        ),
    }

    summary_path = (
        OUTDIR
        / "object_metric_xyz_summary.json"
    )

    with open(
        summary_path,
        "w",
    ) as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print("Saved:", csv_path)
    print("Saved:", summary_path)

    print()
    print(
        "FINAL CONSUMED HOLDOUT SCENES "
        "WERE NOT REUSED."
    )


if __name__ == "__main__":
    main()
