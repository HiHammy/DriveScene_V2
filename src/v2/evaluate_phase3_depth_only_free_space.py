"""Phase 3 Gate 2B: depth-only single-frame FREE-space baseline.

Purpose
-------
Convert the frozen Phase 2 metric-depth prediction into an ego-centric FREE
space estimate without using road semantics.  This intentionally creates a
controlled baseline for the later ablation:

    depth-only  vs  depth + road/drivable semantics

The frozen Phase 1 SegFormer checkpoint is not currently present on this
Windows machine, so this script does not silently substitute another road
model.

Reference
---------
Evaluation uses the Phase 3 sparse development reference:
- FREE: CAM_FRONT-visible near-ground LiDAR support
- OCCUPIED: exact CAM_FRONT-visible nuScenes 3D annotation footprints
- UNKNOWN: unsupported cells

The consumed Phase 2 final holdout is never used.

Important claim boundary
------------------------
A predicted FREE cell means the frozen monocular depth projects one or more
sampled image pixels into the ego ground plane within the configured vertical
tolerance.  It is not proof of dense traversability, and predicted cells that
land in reference UNKNOWN space are not counted as false merely because no
sparse LiDAR return exists there.
"""
from pathlib import Path
import argparse
import csv
import json
import sys
import time

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from nuscenes.nuscenes import NuScenes
from pyquaternion import Quaternion

from phase3_occupancy_grid import OccupancyGridSpec, OccupancyState


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "v2" / "phase3_occupancy.json"
REFERENCE_DIR = ROOT / "results" / "v2" / "phase3_sparse_reference" / "grids"
OUTDIR = ROOT / "results" / "v2" / "phase3_depth_only_free_space"

INPUT_SIZE = 518
MAX_DEPTH_M = 80.0


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--asset-root",
        type=Path,
        default=Path("/home/michael/DriveScene"),
        help="Repo containing ignored model checkpoints/third_party assets.",
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--pixel-stride", type=int, default=4)
    parser.add_argument("--ground-z-max-m", type=float, default=0.25)
    parser.add_argument("--min-depth-m", type=float, default=1.0)
    parser.add_argument("--max-depth-m", type=float, default=80.0)
    parser.add_argument("--review-count", type=int, default=6)
    return parser.parse_args()


def load_config():
    with CONFIG_PATH.open() as f:
        return json.load(f)


def make_grid_spec(config):
    g = config["grid"]
    return OccupancyGridSpec(
        x_min_m=g["x_forward_min_m"],
        x_max_m=g["x_forward_max_m"],
        y_min_m=g["y_left_min_m"],
        y_max_m=g["y_left_max_m"],
        resolution_m=g["resolution_m"],
    )


def make_depth_model(asset_root, device):
    metric_repo = (
        asset_root
        / "third_party"
        / "Depth-Anything-V2"
        / "metric_depth"
    )
    checkpoint = (
        asset_root
        / "models"
        / "v2"
        / "phase2_metric_depth_head_finetune_run2"
        / "epoch1_range_balanced.pth"
    )

    if not metric_repo.exists():
        raise FileNotFoundError(metric_repo)
    if not checkpoint.exists():
        raise FileNotFoundError(checkpoint)

    sys.path.insert(0, str(metric_repo))
    from depth_anything_v2.dpt import DepthAnythingV2

    model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384],
        max_depth=MAX_DEPTH_M,
    )

    state = torch.load(
        checkpoint,
        map_location="cpu",
        weights_only=True,
    )
    model.load_state_dict(state)
    model = model.to(device).eval()
    return model, checkpoint


@torch.inference_mode()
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
    return pred.detach().cpu().numpy()


def camera_depth_to_ego_free_cells(
    depth,
    K,
    calibrated_sensor,
    spec,
    pixel_stride,
    ground_z_max_m,
    min_depth_m,
    max_depth_m,
):
    """Backproject sampled camera pixels and keep points near ego z=0.

    nuScenes CAM_FRONT optical frame:
      +x image-right, +y image-down, +z camera-forward.

    calibrated_sensor rotation/translation maps camera coordinates into the
    ego frame at camera time.
    """
    if pixel_stride <= 0:
        raise ValueError("pixel_stride must be positive")

    h, w = depth.shape

    vv = np.arange(
        pixel_stride // 2,
        h,
        pixel_stride,
        dtype=np.int32,
    )
    uu = np.arange(
        pixel_stride // 2,
        w,
        pixel_stride,
        dtype=np.int32,
    )
    u_grid, v_grid = np.meshgrid(uu, vv)

    z = depth[v_grid, u_grid].astype(np.float64)

    valid_depth = (
        np.isfinite(z)
        & (z >= min_depth_m)
        & (z < max_depth_m)
    )

    u = u_grid[valid_depth].astype(np.float64)
    v = v_grid[valid_depth].astype(np.float64)
    z = z[valid_depth]

    fx = float(K[0, 0])
    fy = float(K[1, 1])
    cx = float(K[0, 2])
    cy = float(K[1, 2])

    x_cam = (u - cx) * z / fx
    y_cam = (v - cy) * z / fy

    points_cam = np.stack(
        [x_cam, y_cam, z],
        axis=0,
    )

    R_ego_from_cam = Quaternion(
        calibrated_sensor["rotation"]
    ).rotation_matrix
    t_ego_from_cam = np.asarray(
        calibrated_sensor["translation"],
        dtype=np.float64,
    )[:, None]

    points_ego = (
        R_ego_from_cam @ points_cam
        + t_ego_from_cam
    )

    ground = (
        np.abs(points_ego[2])
        <= ground_z_max_m
    )

    x_forward = points_ego[0, ground]
    y_left = points_ego[1, ground]

    rows, cols, in_grid = spec.ego_xy_to_grid(
        x_forward,
        y_left,
    )

    rows = rows[in_grid]
    cols = cols[in_grid]

    free = np.zeros(
        spec.shape,
        dtype=bool,
    )

    if len(rows):
        free[rows, cols] = True

    diagnostics = {
        "sampled_pixels": int(u_grid.size),
        "valid_depth_pixels": int(np.count_nonzero(valid_depth)),
        "near_ground_points": int(np.count_nonzero(ground)),
        "near_ground_points_in_grid": int(len(rows)),
        "predicted_free_cells": int(np.count_nonzero(free)),
    }
    return free, diagnostics


def load_reference(sample_token, spec):
    path = REFERENCE_DIR / f"{sample_token}.npz"
    if not path.exists():
        raise FileNotFoundError(
            f"Missing Phase 3 sparse reference grid: {path}"
        )

    data = np.load(path)
    state = data["state"]

    if state.shape != spec.shape:
        raise ValueError(
            f"Reference shape {state.shape} != grid {spec.shape}"
        )

    ref_free = state == OccupancyState.FREE
    ref_occupied = state == OccupancyState.OCCUPIED
    ref_unknown = state == OccupancyState.UNKNOWN
    return ref_free, ref_occupied, ref_unknown


def safe_div(a, b):
    return float(a / b) if b else float("nan")


def evaluate_free(pred_free, ref_free, ref_occupied, ref_unknown):
    tp = int(np.count_nonzero(pred_free & ref_free))
    fp_occ = int(np.count_nonzero(pred_free & ref_occupied))
    pred_unknown = int(np.count_nonzero(pred_free & ref_unknown))

    ref_free_count = int(np.count_nonzero(ref_free))
    ref_occ_count = int(np.count_nonzero(ref_occupied))
    pred_count = int(np.count_nonzero(pred_free))

    known_pred = tp + fp_occ

    return {
        "free_tp_cells": tp,
        "false_free_on_occupied_cells": fp_occ,
        "predicted_free_in_unknown_cells": pred_unknown,
        "reference_free_cells": ref_free_count,
        "reference_occupied_cells": ref_occ_count,
        "predicted_free_cells": pred_count,
        "free_recall_on_sparse_reference": safe_div(
            tp,
            ref_free_count,
        ),
        "false_free_rate_on_reference_occupied": safe_div(
            fp_occ,
            ref_occ_count,
        ),
        "known_space_free_precision": safe_div(
            tp,
            known_pred,
        ),
        "predicted_free_unknown_fraction": safe_div(
            pred_unknown,
            pred_count,
        ),
    }


def render_grid(state, scale=5):
    palette = np.zeros((3, 3), dtype=np.uint8)
    palette[OccupancyState.UNKNOWN] = (205, 205, 205)
    palette[OccupancyState.FREE] = (245, 245, 245)
    palette[OccupancyState.OCCUPIED] = (50, 50, 220)

    image = palette[state]
    image = np.flipud(np.fliplr(image))
    image = cv2.resize(
        image,
        (
            image.shape[1] * scale,
            image.shape[0] * scale,
        ),
        interpolation=cv2.INTER_NEAREST,
    )
    return image


def render_free_comparison(
    image,
    pred_free,
    ref_free,
    ref_occupied,
    spec,
    label,
):
    pred_state = spec.empty_grid()
    pred_state[pred_free] = OccupancyState.FREE
    pred_state[ref_occupied] = OccupancyState.OCCUPIED

    ref_state = spec.empty_grid()
    ref_state[ref_free] = OccupancyState.FREE
    ref_state[ref_occupied] = OccupancyState.OCCUPIED

    # Explicitly expose false-FREE conflicts instead of allowing the
    # OCCUPIED display layer to hide them.
    pred_rgb = np.full(
        spec.shape + (3,),
        205,
        dtype=np.uint8,
    )
    pred_rgb[pred_free] = (245, 245, 245)
    pred_rgb[ref_occupied] = (50, 50, 220)
    pred_rgb[pred_free & ref_occupied] = (220, 40, 220)
    pred_rgb = np.flipud(np.fliplr(pred_rgb))
    pred_panel = cv2.resize(
        pred_rgb,
        (
            pred_rgb.shape[1] * 5,
            pred_rgb.shape[0] * 5,
        ),
        interpolation=cv2.INTER_NEAREST,
    )

    ref_panel = render_grid(ref_state)

    camera_panel = cv2.resize(
        image,
        (
            pred_panel.shape[1],
            pred_panel.shape[0],
        ),
    )

    panels = [
        ("CAM_FRONT", camera_panel),
        ("Depth-only FREE | magenta=false-FREE", pred_panel),
        ("Sparse reference", ref_panel),
    ]

    output = np.hstack(
        [p[1] for p in panels]
    )

    panel_w = pred_panel.shape[1]
    for idx, (title, _) in enumerate(panels):
        x = idx * panel_w
        cv2.rectangle(
            output,
            (x, 0),
            (x + panel_w - 1, 28),
            (0, 0, 0),
            -1,
        )
        cv2.putText(
            output,
            title,
            (x + 7, 19),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.43,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    cv2.putText(
        output,
        label,
        (8, output.shape[0] - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (20, 20, 20),
        1,
        cv2.LINE_AA,
    )

    return output


def summarize(rows):
    metric_names = [
        "free_recall_on_sparse_reference",
        "false_free_rate_on_reference_occupied",
        "known_space_free_precision",
        "predicted_free_unknown_fraction",
    ]

    result = {
        "frames": len(rows),
    }

    for name in metric_names:
        values = np.asarray(
            [
                r[name]
                for r in rows
                if np.isfinite(r[name])
            ],
            dtype=np.float64,
        )

        result[name + "_mean"] = (
            float(np.mean(values))
            if len(values)
            else None
        )
        result[name + "_median"] = (
            float(np.median(values))
            if len(values)
            else None
        )

    result["mean_predicted_free_cells"] = float(
        np.mean(
            [r["predicted_free_cells"] for r in rows]
        )
    )
    result["mean_near_ground_points_in_grid"] = float(
        np.mean(
            [r["near_ground_points_in_grid"] for r in rows]
        )
    )
    return result


def main():
    args = parse_args()

    config = load_config()
    spec = make_grid_spec(config)

    dev_names = {
        s["name"]
        for s in config["development_scenes"]
    }
    consumed_names = set(
        config["consumed_phase2_holdout_scenes"]
    )

    if dev_names & consumed_names:
        raise AssertionError(
            "Consumed Phase 2 holdout leaked into development"
        )

    dev_tokens = {
        s["token"]
        for s in config["development_scenes"]
    }

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [
        s for s in nusc.sample
        if s["scene_token"] in dev_tokens
    ]

    if args.limit is not None:
        samples = samples[: args.limit]

    if not samples:
        raise RuntimeError("No Phase 3 development samples")

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    if device != "cuda":
        raise RuntimeError(
            "CUDA expected for Phase 3 depth baseline"
        )

    model, checkpoint = make_depth_model(
        args.asset_root,
        device,
    )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("=" * 92)
    print("PHASE 3 GATE 2B — DEPTH-ONLY FREE-SPACE BASELINE")
    print("=" * 92)
    print("Frames:", len(samples))
    print("Device:", device)
    print("Checkpoint:", checkpoint)
    print("Grid:", spec.shape, "@", spec.resolution_m, "m/cell")
    print("Pixel stride:", args.pixel_stride)
    print("Ground |z_ego| max:", args.ground_z_max_m, "m")
    print("Consumed Phase 2 holdout used: NO")
    print("Road semantics used: NO — depth-only controlled baseline")
    print()

    rows = []
    review_indices = set(
        np.linspace(
            0,
            len(samples) - 1,
            min(args.review_count, len(samples)),
            dtype=int,
        ).tolist()
    )
    review_images = []

    t0 = time.perf_counter()

    for i, sample in enumerate(samples):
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

        image_path = (
            Path(config["dataroot"])
            / cam_data["filename"]
        )
        image = cv2.imread(
            str(image_path)
        )
        if image is None:
            raise FileNotFoundError(image_path)

        depth = predict_depth(
            model,
            image,
        )

        pred_free, diag = camera_depth_to_ego_free_cells(
            depth,
            K,
            calib,
            spec,
            args.pixel_stride,
            args.ground_z_max_m,
            args.min_depth_m,
            args.max_depth_m,
        )

        (
            ref_free,
            ref_occupied,
            ref_unknown,
        ) = load_reference(
            sample["token"],
            spec,
        )

        metrics = evaluate_free(
            pred_free,
            ref_free,
            ref_occupied,
            ref_unknown,
        )

        row = {
            "sample_token": sample["token"],
            "scene_token": sample["scene_token"],
            **diag,
            **metrics,
        }
        rows.append(row)

        if i in review_indices:
            label = (
                f"free recall={metrics['free_recall_on_sparse_reference']:.3f} "
                f"| false-free/occ="
                f"{metrics['false_free_rate_on_reference_occupied']:.3f}"
            )
            review_images.append(
                render_free_comparison(
                    image,
                    pred_free,
                    ref_free,
                    ref_occupied,
                    spec,
                    label,
                )
            )

        if (
            i == 0
            or (i + 1) % 10 == 0
            or i + 1 == len(samples)
        ):
            print(
                f"Processed {i + 1}/{len(samples)} "
                f"| pred_free={metrics['predicted_free_cells']} "
                f"| free_recall="
                f"{metrics['free_recall_on_sparse_reference']:.3f} "
                f"| false_free_occ="
                f"{metrics['false_free_rate_on_reference_occupied']:.3f}",
                flush=True,
            )

    elapsed = time.perf_counter() - t0
    overall = summarize(rows)

    csv_path = OUTDIR / (
        f"per_frame_stride{args.pixel_stride}_"
        f"z{args.ground_z_max_m:.2f}.csv"
    )
    with csv_path.open(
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
        "gate": (
            "Phase 3 Gate 2B — depth-only "
            "FREE-space baseline"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(dev_names),
        "consumed_phase2_holdout_reused": False,
        "road_semantics_used": False,
        "frozen_metric_depth_checkpoint": str(
            checkpoint
        ),
        "grid": {
            "shape_rows_cols": list(spec.shape),
            "resolution_m": spec.resolution_m,
        },
        "parameters": {
            "pixel_stride": args.pixel_stride,
            "ground_abs_z_max_m": (
                args.ground_z_max_m
            ),
            "min_depth_m": args.min_depth_m,
            "max_depth_m": args.max_depth_m,
        },
        "overall": overall,
        "elapsed_seconds": elapsed,
        "claim_boundary": (
            "Predicted FREE cells are cells receiving one or more "
            "sampled monocular-depth points that transform near the "
            "ego ground plane. Reference UNKNOWN cells are not treated "
            "as negative ground truth. Exact actor footprints are used "
            "only as occupied-reference/scaffolding for this isolated "
            "free-space experiment. Road/drivable semantic gating is "
            "not yet applied because the frozen Phase 1 SegFormer "
            "checkpoint is not present on this machine."
        ),
    }

    summary_path = OUTDIR / (
        f"summary_stride{args.pixel_stride}_"
        f"z{args.ground_z_max_m:.2f}.json"
    )
    with summary_path.open("w") as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    review_path = OUTDIR / (
        f"review_stride{args.pixel_stride}_"
        f"z{args.ground_z_max_m:.2f}.jpg"
    )
    if review_images:
        contact = np.vstack(review_images)
        if not cv2.imwrite(
            str(review_path),
            contact,
        ):
            raise RuntimeError(
                f"Failed to save {review_path}"
            )

    print()
    print("=" * 92)
    print("DEPTH-ONLY BASELINE SUMMARY")
    print("=" * 92)
    print(
        "Mean sparse FREE recall:",
        overall["free_recall_on_sparse_reference_mean"],
    )
    print(
        "Mean false-FREE rate on exact occupied cells:",
        overall["false_free_rate_on_reference_occupied_mean"],
    )
    print(
        "Mean known-space FREE precision:",
        overall["known_space_free_precision_mean"],
    )
    print(
        "Mean predicted-FREE fraction landing in reference UNKNOWN:",
        overall["predicted_free_unknown_fraction_mean"],
    )
    print(
        "Mean predicted FREE cells:",
        overall["mean_predicted_free_cells"],
    )
    print("Elapsed seconds:", round(elapsed, 2))
    print("Consumed Phase 2 holdout used: NO")
    print()
    print("Saved:", summary_path)
    print("Saved:", csv_path)
    if review_images:
        print("Saved:", review_path)


if __name__ == "__main__":
    main()
