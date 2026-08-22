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

DEPTH_REPO = ROOT / "third_party" / "Depth-Anything-V2"
CHECKPOINT = DEPTH_REPO / "checkpoints" / "depth_anything_v2_vits.pth"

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
    / "phase2_relative_depth_dev"
)

sys.path.insert(0, str(DEPTH_REPO))
from depth_anything_v2.dpt import DepthAnythingV2


def project_point(K, xyz):
    p = K @ xyz
    return float(p[0] / p[2]), float(p[1] / p[2])


def median_center_patch(depth, u, v, radius):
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


def projected_box_size(box, K, image_w, image_h):
    corners = box.corners()

    # Skip geometry crossing behind the camera.
    if np.any(corners[2] <= 0):
        return None

    projected = K @ corners
    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    x0 = max(0.0, float(np.min(u)))
    x1 = min(float(image_w - 1), float(np.max(u)))
    y0 = max(0.0, float(np.min(v)))
    y1 = min(float(image_h - 1), float(np.max(v)))

    width = x1 - x0
    height = y1 - y0

    if width <= 0 or height <= 0:
        return None

    return width, height


def pairwise_accuracy(frame_rows, minimum_separation_m):
    correct = 0
    total = 0

    ordered = sorted(
        frame_rows,
        key=lambda r: r["true_forward_depth_m"],
    )

    for i in range(len(ordered)):
        for j in range(i + 1, len(ordered)):
            near = ordered[i]
            far = ordered[j]

            separation = (
                far["true_forward_depth_m"]
                - near["true_forward_depth_m"]
            )

            if separation < minimum_separation_m:
                continue

            total += 1

            # Depth Anything V2 relative output:
            # larger response = nearer in our observed baseline.
            if (
                near["relative_depth_score"]
                > far["relative_depth_score"]
            ):
                correct += 1

    return correct, total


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

    # Safety check: never touch holdout scenes.
    assert not any(
        sample["scene_token"] in holdout_tokens
        for sample in development_samples
    )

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

    object_rows = []
    frame_rows = []

    thresholds = [2.0, 5.0, 10.0]

    totals = {
        threshold: {
            "correct": 0,
            "total": 0,
        }
        for threshold in thresholds
    }

    print("=" * 78)
    print("DEVELOPMENT-SET RELATIVE DEPTH EVALUATION")
    print("=" * 78)
    print("Device:", device)
    print("Development scenes:", len(development_tokens))
    print("Holdout scenes touched: 0")
    print("Development CAM_FRONT keyframes:", len(development_samples))
    print()

    for frame_index, sample in enumerate(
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

        # RGB image is the ONLY inference input.
        depth = model.infer_image(image).astype(np.float32)

        _, boxes, _ = nusc.get_sample_data(cam_token)

        usable = []

        for box in boxes:
            ann = nusc.get(
                "sample_annotation",
                box.token,
            )

            if not ann["category_name"].startswith("vehicle."):
                continue

            # nuScenes visibility levels 3/4 correspond to
            # relatively well-visible annotations.
            if int(ann["visibility_token"]) < 3:
                continue

            X, Y, Z = np.asarray(
                box.center,
                dtype=float,
            )

            if Z <= 0:
                continue

            box_size = projected_box_size(
                box,
                K,
                image.shape[1],
                image.shape[0],
            )

            if box_size is None:
                continue

            box_w, box_h = box_size

            # Tiny distant boxes are especially vulnerable to
            # background contamination. Keep them for later failure
            # analysis, but exclude extremely tiny cases here.
            if box_w < 12 or box_h < 12:
                continue

            u, v = project_point(
                K,
                np.array([X, Y, Z], dtype=float),
            )

            if not (
                0 <= u < image.shape[1]
                and 0 <= v < image.shape[0]
            ):
                continue

            # Adaptive patch based on projected object size.
            radius = int(
                np.clip(
                    0.12 * min(box_w, box_h),
                    3,
                    12,
                )
            )

            relative_score = median_center_patch(
                depth,
                u,
                v,
                radius,
            )

            if relative_score is None:
                continue

            row = {
                "scene_token": sample["scene_token"],
                "sample_token": sample["token"],
                "camera_token": cam_token,
                "category": ann["category_name"],
                "visibility": int(
                    ann["visibility_token"]
                ),
                "true_forward_depth_m": float(Z),
                "relative_depth_score": relative_score,
                "projected_u": u,
                "projected_v": v,
                "projected_box_width_px": float(box_w),
                "projected_box_height_px": float(box_h),
                "sample_radius_px": radius,
            }

            usable.append(row)
            object_rows.append(row)

        frame_result = {
            "sample_token": sample["token"],
            "scene_token": sample["scene_token"],
            "usable_vehicles": len(usable),
        }

        for threshold in thresholds:
            correct, total = pairwise_accuracy(
                usable,
                threshold,
            )

            totals[threshold]["correct"] += correct
            totals[threshold]["total"] += total

            frame_result[
                f"correct_{int(threshold)}m"
            ] = correct

            frame_result[
                f"pairs_{int(threshold)}m"
            ] = total

        frame_rows.append(frame_result)

        if (
            frame_index == 1
            or frame_index % 50 == 0
            or frame_index == len(development_samples)
        ):
            print(
                f"Processed {frame_index}/"
                f"{len(development_samples)} "
                f"development CAM_FRONT keyframes"
            )

    object_csv = OUTDIR / "development_vehicle_depth_samples.csv"

    with open(object_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=object_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(object_rows)

    frame_csv = OUTDIR / "development_frame_summary.csv"

    with open(frame_csv, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=frame_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(frame_rows)

    print()
    print("=" * 78)
    print("RESULTS")
    print("=" * 78)
    print("Development scenes:", len(development_tokens))
    print("Development frames:", len(development_samples))
    print("Usable vehicle observations:", len(object_rows))
    print()

    for threshold in thresholds:
        correct = totals[threshold]["correct"]
        total = totals[threshold]["total"]

        accuracy = (
            100.0 * correct / total
            if total
            else float("nan")
        )

        print(
            f"Pairwise ordering >= {threshold:.0f} m separation:"
        )
        print("  Correct:", correct)
        print("  Total:  ", total)
        print("  Accuracy:", f"{accuracy:.2f}%")
        print()

    print("Saved:", object_csv)
    print("Saved:", frame_csv)
    print()
    print("HOLDOUT SCENES WERE NOT EVALUATED.")


if __name__ == "__main__":
    main()
