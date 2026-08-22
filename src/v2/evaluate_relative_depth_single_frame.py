from pathlib import Path
import csv
import sys

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")
DEPTH_REPO = ROOT / "third_party" / "Depth-Anything-V2"
CHECKPOINT = DEPTH_REPO / "checkpoints" / "depth_anything_v2_vits.pth"
OUTDIR = ROOT / "results" / "v2" / "phase2_relative_depth_eval"

sys.path.insert(0, str(DEPTH_REPO))
from depth_anything_v2.dpt import DepthAnythingV2


def sample_patch_median(depth, u, v, radius=8):
    h, w = depth.shape

    x0 = max(0, int(round(u)) - radius)
    x1 = min(w, int(round(u)) + radius + 1)
    y0 = max(0, int(round(v)) - radius)
    y1 = min(h, int(round(v)) + radius + 1)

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

    # Same frame we have been using throughout Phase 2.
    sample = nusc.sample[0]
    cam_token = sample["data"]["CAM_FRONT"]
    cam_data = nusc.get("sample_data", cam_token)

    calib = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )

    K = np.asarray(calib["camera_intrinsic"], dtype=float)

    image_path = DATAROOT / cam_data["filename"]
    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(image_path)

    device = "cuda" if torch.cuda.is_available() else "cpu"

    model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384],
    )

    state_dict = torch.load(
        CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state_dict)
    model = model.to(device).eval()

    # IMPORTANT:
    # The model receives ONLY the RGB camera image here.
    depth = model.infer_image(image).astype(np.float32)

    # Official nuScenes boxes expressed in this camera frame.
    _, boxes, _ = nusc.get_sample_data(cam_token)

    rows = []

    for box in boxes:
        ann = nusc.get("sample_annotation", box.token)

        # Keep vehicles for this first clean sanity test.
        if not ann["category_name"].startswith("vehicle."):
            continue

        # Prefer reasonably visible objects.
        if int(ann["visibility_token"]) < 3:
            continue

        X, Y, Z = np.asarray(box.center, dtype=float)

        if Z <= 0:
            continue

        pixel_h = K @ np.array([X, Y, Z], dtype=float)
        u = pixel_h[0] / pixel_h[2]
        v = pixel_h[1] / pixel_h[2]

        if not (
            0 <= u < image.shape[1]
            and 0 <= v < image.shape[0]
        ):
            continue

        score = sample_patch_median(depth, u, v)

        if score is None:
            continue

        rows.append(
            {
                "category": ann["category_name"],
                "true_forward_depth_m": float(Z),
                "relative_depth_score": score,
                "u": float(u),
                "v": float(v),
                "visibility": int(ann["visibility_token"]),
            }
        )

    if len(rows) < 3:
        raise RuntimeError(
            f"Only {len(rows)} usable vehicles found; expected at least 3."
        )

    # Sort by TRUE physical forward depth.
    rows.sort(key=lambda r: r["true_forward_depth_m"])

    # Pairwise ordinal accuracy:
    # for two objects separated by at least 2 m,
    # the physically closer object should have the stronger relative-depth score.
    correct = 0
    total = 0

    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            zi = rows[i]["true_forward_depth_m"]
            zj = rows[j]["true_forward_depth_m"]

            if abs(zj - zi) < 2.0:
                continue

            si = rows[i]["relative_depth_score"]
            sj = rows[j]["relative_depth_score"]

            total += 1

            if si > sj:
                correct += 1

    ordering_accuracy = correct / total if total else float("nan")

    # Save CSV.
    csv_path = OUTDIR / "single_frame_vehicle_relative_depth.csv"

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "category",
                "true_forward_depth_m",
                "relative_depth_score",
                "u",
                "v",
                "visibility",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    # Annotated image so we can inspect which points were sampled.
    vis = image.copy()

    for idx, row in enumerate(rows, start=1):
        u = int(round(row["u"]))
        v = int(round(row["v"]))

        cv2.circle(vis, (u, v), 7, (255, 0, 255), -1)

        label = (
            f"{idx}: trueZ={row['true_forward_depth_m']:.1f}m "
            f"rel={row['relative_depth_score']:.2f}"
        )

        cv2.putText(
            vis,
            label,
            (u + 8, v - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 0, 255),
            1,
            cv2.LINE_AA,
        )

    image_path_out = OUTDIR / "single_frame_vehicle_relative_depth.jpg"
    cv2.imwrite(str(image_path_out), vis)

    print("=" * 78)
    print("RELATIVE DEPTH VS NUSCENES TRUE DEPTH")
    print("=" * 78)
    print("Device:", device)
    print("Vehicles evaluated:", len(rows))
    print()

    print(
        f"{'#':>2}  {'Category':<22} "
        f"{'True Z [m]':>10}  {'Relative score':>14}"
    )
    print("-" * 78)

    for idx, row in enumerate(rows, start=1):
        print(
            f"{idx:>2}  "
            f"{row['category']:<22} "
            f"{row['true_forward_depth_m']:>10.2f}  "
            f"{row['relative_depth_score']:>14.4f}"
        )

    print()
    print("Pairwise comparisons (>= 2 m separation):", total)
    print("Correct near/far ordering:", correct)
    print("Ordering accuracy:", f"{ordering_accuracy * 100:.2f}%")
    print()
    print("Saved CSV:", csv_path)
    print("Saved visualization:", image_path_out)
    print()
    print("IMPORTANT:")
    print("Relative score is NOT meters.")
    print("This test only evaluates near/far ordering.")


if __name__ == "__main__":
    main()
