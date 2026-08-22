from pathlib import Path

import cv2
import numpy as np
from nuscenes.nuscenes import NuScenes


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
    / "phase2_metric_depth_eval"
)

# Virtual KITTI 2 training focal length.
VKITTI_FOCAL_PX = 725.0087


def patch_median(depth, u, v, radius=6):
    h, w = depth.shape

    cx = int(round(u))
    cy = int(round(v))

    x0 = max(0, cx - radius)
    x1 = min(w, cx + radius + 1)
    y0 = max(0, cy - radius)
    y1 = min(h, cy + radius + 1)

    patch = depth[y0:y1, x0:x1]

    if patch.size == 0:
        return None

    return float(np.median(patch))


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    sample = nusc.sample[0]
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

    nuscenes_focal_px = float(K[0, 0])

    focal_scale = (
        nuscenes_focal_px
        / VKITTI_FOCAL_PX
    )

    depth = np.load(DEPTH_PATH)

    image_path = DATAROOT / cam_data["filename"]
    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(image_path)

    if depth.shape != image.shape[:2]:
        raise RuntimeError(
            f"Depth/image shape mismatch: "
            f"{depth.shape} vs {image.shape[:2]}"
        )

    _, boxes, _ = nusc.get_sample_data(cam_token)

    rows = []

    for box in boxes:
        ann = nusc.get(
            "sample_annotation",
            box.token,
        )

        if not ann["category_name"].startswith("vehicle."):
            continue

        if int(ann["visibility_token"]) < 3:
            continue

        X, Y, Z = np.asarray(
            box.center,
            dtype=float,
        )

        if Z <= 0 or Z >= 80:
            continue

        p = K @ np.array(
            [X, Y, Z],
            dtype=float,
        )

        u = float(p[0] / p[2])
        v = float(p[1] / p[2])

        if not (
            0 <= u < image.shape[1]
            and 0 <= v < image.shape[0]
        ):
            continue

        raw_pred = patch_median(
            depth,
            u,
            v,
            radius=6,
        )

        if raw_pred is None:
            continue

        scaled_pred = (
            raw_pred * focal_scale
        )

        raw_error = abs(
            raw_pred - Z
        )

        scaled_error = abs(
            scaled_pred - Z
        )

        rows.append(
            {
                "category": ann["category_name"],
                "true_z": float(Z),
                "raw_pred": raw_pred,
                "scaled_pred": scaled_pred,
                "raw_error": raw_error,
                "scaled_error": scaled_error,
                "u": u,
                "v": v,
            }
        )

    if not rows:
        raise RuntimeError(
            "No usable vehicles found."
        )

    rows.sort(
        key=lambda x: x["true_z"]
    )

    raw_errors = np.asarray(
        [r["raw_error"] for r in rows]
    )

    scaled_errors = np.asarray(
        [r["scaled_error"] for r in rows]
    )

    raw_rel_errors = np.asarray(
        [
            r["raw_error"] / r["true_z"]
            for r in rows
        ]
    )

    scaled_rel_errors = np.asarray(
        [
            r["scaled_error"] / r["true_z"]
            for r in rows
        ]
    )

    print("=" * 92)
    print("DEPTH ANYTHING V2 METRIC DEPTH — SINGLE FRAME")
    print("=" * 92)

    print()
    print("nuScenes focal length [px]:",
          f"{nuscenes_focal_px:.4f}")

    print("VKITTI training focal [px]:",
          f"{VKITTI_FOCAL_PX:.4f}")

    print("Focal correction factor:",
          f"{focal_scale:.4f}")

    print()
    print(
        f"{'#':>2}  "
        f"{'Category':<20} "
        f"{'True Z':>8} "
        f"{'Raw pred':>10} "
        f"{'Raw err':>9} "
        f"{'Scaled':>10} "
        f"{'Scaled err':>11}"
    )

    print("-" * 92)

    for idx, r in enumerate(
        rows,
        start=1,
    ):
        print(
            f"{idx:>2}  "
            f"{r['category']:<20} "
            f"{r['true_z']:>8.2f} "
            f"{r['raw_pred']:>10.2f} "
            f"{r['raw_error']:>9.2f} "
            f"{r['scaled_pred']:>10.2f} "
            f"{r['scaled_error']:>11.2f}"
        )

    print()
    print("Vehicles evaluated:", len(rows))

    print()
    print("RAW METRIC MODEL")
    print(
        "  MAE [m]:",
        f"{raw_errors.mean():.3f}",
    )
    print(
        "  Median AE [m]:",
        f"{np.median(raw_errors):.3f}",
    )
    print(
        "  Mean relative error:",
        f"{100 * raw_rel_errors.mean():.2f}%",
    )

    print()
    print("FOCAL-CORRECTED METRIC MODEL")
    print(
        "  MAE [m]:",
        f"{scaled_errors.mean():.3f}",
    )
    print(
        "  Median AE [m]:",
        f"{np.median(scaled_errors):.3f}",
    )
    print(
        "  Mean relative error:",
        f"{100 * scaled_rel_errors.mean():.2f}%",
    )

    print()
    print("IMPORTANT:")
    print(
        "This is an initial object-center-pixel diagnostic."
    )
    print(
        "The depth model predicts visible surface depth, while "
        "nuScenes Z here is the 3D box-center depth."
    )
    print(
        "Therefore this is NOT yet the final object-localization metric."
    )


if __name__ == "__main__":
    main()
