"""Phase 3 Gate 2C: semantic-gated FREE-space ablation.

Compare three single-frame FREE-space estimators on the same Phase 3
development frames and sparse reference:

A) depth_only
   Frozen Phase 2 metric depth + ego-ground height gate.

B) strict_main_plus_lane
   A, but the contributing image pixel must be predicted by frozen Phase 1
   SegFormer-B2 as main drivable area (class 1) OR lane marking (class 3).

C) broad_all_drivable_plus_lane
   A, but alternative drivable area (class 2) is also accepted.

Lane pixels are included because the Phase 1 target draws lane markings on top
of drivable polygons, so class 3 is still physically road-surface evidence.

Claim boundaries:
- SegFormer-B2 was trained on the frozen BDD100K Phase 1 split and is deployed
  cross-dataset on nuScenes here.
- The Phase 3 reference is sparse FREE/OCCUPIED/UNKNOWN, not dense truth.
- UNKNOWN is not treated as negative ground truth.
- Exact visible nuScenes actor footprints remain OCCUPIED evaluation
  scaffolding for this isolated FREE-space ablation.
- The consumed Phase 2 final holdout is never reused.
"""
from pathlib import Path
import argparse
import csv
import json
import time

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes

import evaluate_phase3_depth_only_free_space as base
from train_segformer_b2 import DriveSceneSegFormerB2


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHECKPOINT = (
    Path("/home/michael/DriveScene/models/v2")
    / "segformer_b2_8k_recovered_20261214_best.pt"
)
OUTDIR = ROOT / "results" / "v2" / "phase3_semantic_gated_free_space"

SEGMENTATION_WIDTH = 512
SEGMENTATION_HEIGHT = 288
PIXEL_STRIDE = 4
GROUND_Z_MAX_M = 0.25

VARIANTS = {
    "depth_only": None,
    "strict_main_plus_lane": (1, 3),
    "broad_all_drivable_plus_lane": (1, 2, 3),
}

CLASS_COLORS_BGR = np.asarray(
    [
        [0, 0, 0],
        [0, 180, 0],
        [0, 140, 255],
        [255, 255, 255],
    ],
    dtype=np.uint8,
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=DEFAULT_CHECKPOINT,
    )
    parser.add_argument(
        "--asset-root",
        type=Path,
        default=Path("/home/michael/DriveScene"),
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--review-count", type=int, default=6)
    return parser.parse_args()


def load_segformer(checkpoint_path, device):
    if not checkpoint_path.exists():
        raise FileNotFoundError(checkpoint_path)

    checkpoint = torch.load(
        checkpoint_path,
        map_location="cpu",
        weights_only=False,
    )

    model = DriveSceneSegFormerB2()
    model.load_state_dict(
        checkpoint["model_state_dict"],
        strict=True,
    )
    model = model.to(device).eval()

    metadata = {
        "checkpoint": str(checkpoint_path),
        "global_epoch": checkpoint.get("global_epoch", "unknown"),
        "selection_metric": checkpoint.get(
            "selection_metric",
            "foreground_mean_iou",
        ),
        "saved_foreground_miou": checkpoint.get(
            "best_foreground_miou",
            checkpoint.get("foreground_miou"),
        ),
        "saved_lane_iou": checkpoint.get("best_lane_iou"),
        "saved_class_iou": checkpoint.get("class_iou"),
    }
    return model, metadata


@torch.inference_mode()
def predict_semantics(model, image_bgr, device):
    h, w = image_bgr.shape[:2]

    rgb = cv2.cvtColor(
        image_bgr,
        cv2.COLOR_BGR2RGB,
    )
    resized = cv2.resize(
        rgb,
        (SEGMENTATION_WIDTH, SEGMENTATION_HEIGHT),
        interpolation=cv2.INTER_LINEAR,
    )

    tensor = (
        torch.from_numpy(
            resized.astype(np.float32) / 255.0
        )
        .permute(2, 0, 1)
        .unsqueeze(0)
        .to(device)
    )

    logits = model(tensor)
    prediction_small = (
        logits.argmax(dim=1)[0]
        .detach()
        .cpu()
        .numpy()
        .astype(np.uint8)
    )

    return cv2.resize(
        prediction_small,
        (w, h),
        interpolation=cv2.INTER_NEAREST,
    )


def predict_free_variant(
    depth,
    semantic_prediction,
    allowed_classes,
    K,
    calibrated_sensor,
    spec,
):
    if allowed_classes is None:
        gated_depth = depth
        allowed_fraction = 1.0
    else:
        allowed = np.isin(
            semantic_prediction,
            np.asarray(allowed_classes, dtype=np.uint8),
        )
        allowed_fraction = float(np.mean(allowed))
        gated_depth = depth.copy()
        gated_depth[~allowed] = np.nan

    pred_free, diag = (
        base.camera_depth_to_ego_free_cells(
            gated_depth,
            K,
            calibrated_sensor,
            spec,
            PIXEL_STRIDE,
            GROUND_Z_MAX_M,
            1.0,
            80.0,
        )
    )

    diag = dict(diag)
    diag["semantic_allowed_fraction"] = allowed_fraction
    return pred_free, diag


def known_space_f1(metrics):
    precision = metrics["known_space_free_precision"]
    recall = metrics["free_recall_on_sparse_reference"]

    if not np.isfinite(precision) or not np.isfinite(recall):
        return float("nan")
    if precision + recall <= 0:
        return 0.0
    return float(
        2.0 * precision * recall / (precision + recall)
    )


def aggregate(rows):
    names = [
        "free_recall_on_sparse_reference",
        "false_free_rate_on_reference_occupied",
        "known_space_free_precision",
        "known_space_free_f1",
        "predicted_free_unknown_fraction",
        "predicted_free_cells",
        "semantic_allowed_fraction",
    ]

    out = {"frames": len(rows)}

    for name in names:
        values = np.asarray(
            [
                row[name]
                for row in rows
                if np.isfinite(row[name])
            ],
            dtype=np.float64,
        )
        out[name + "_mean"] = (
            float(np.mean(values)) if len(values) else None
        )
        out[name + "_median"] = (
            float(np.median(values)) if len(values) else None
        )

    return out


def semantic_overlay(image_bgr, prediction):
    color = CLASS_COLORS_BGR[prediction]
    foreground = prediction != 0

    output = image_bgr.copy()
    output[foreground] = (
        0.55 * output[foreground].astype(np.float32)
        + 0.45 * color[foreground].astype(np.float32)
    ).astype(np.uint8)

    return output


def render_free_panel(
    pred_free,
    ref_occupied,
    spec,
):
    panel = np.full(
        spec.shape + (3,),
        205,
        dtype=np.uint8,
    )
    panel[pred_free] = (245, 245, 245)
    panel[ref_occupied] = (50, 50, 220)
    panel[pred_free & ref_occupied] = (220, 40, 220)

    panel = np.flipud(np.fliplr(panel))
    return cv2.resize(
        panel,
        (
            panel.shape[1] * 5,
            panel.shape[0] * 5,
        ),
        interpolation=cv2.INTER_NEAREST,
    )


def render_reference(ref_free, ref_occupied, spec):
    state = spec.empty_grid()
    state[ref_free] = base.OccupancyState.FREE
    state[ref_occupied] = base.OccupancyState.OCCUPIED
    return base.render_grid(state)


def add_title(panel, title):
    out = panel.copy()
    cv2.rectangle(
        out,
        (0, 0),
        (out.shape[1] - 1, 28),
        (0, 0, 0),
        -1,
    )
    cv2.putText(
        out,
        title,
        (6, 19),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.38,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )
    return out


def make_review_row(
    image,
    semantics,
    outputs,
    ref_free,
    ref_occupied,
    spec,
):
    depth_panel = render_free_panel(
        outputs["depth_only"],
        ref_occupied,
        spec,
    )
    panel_size = (
        depth_panel.shape[1],
        depth_panel.shape[0],
    )

    camera = cv2.resize(image, panel_size)
    sem = cv2.resize(
        semantic_overlay(image, semantics),
        panel_size,
    )
    strict = render_free_panel(
        outputs["strict_main_plus_lane"],
        ref_occupied,
        spec,
    )
    broad = render_free_panel(
        outputs["broad_all_drivable_plus_lane"],
        ref_occupied,
        spec,
    )
    reference = render_reference(
        ref_free,
        ref_occupied,
        spec,
    )

    return np.hstack(
        [
            add_title(camera, "CAM_FRONT"),
            add_title(sem, "SegFormer prediction"),
            add_title(
                depth_panel,
                "Depth-only | magenta=false-FREE",
            ),
            add_title(strict, "Strict: main+lane"),
            add_title(broad, "Broad: main+alt+lane"),
            add_title(reference, "Sparse reference"),
        ]
    )


def main():
    args = parse_args()
    config = base.load_config()
    spec = base.make_grid_spec(config)

    dev_names = {
        item["name"]
        for item in config["development_scenes"]
    }
    consumed_names = set(
        config["consumed_phase2_holdout_scenes"]
    )
    if dev_names & consumed_names:
        raise AssertionError(
            "Consumed Phase 2 holdout leaked into development"
        )

    dev_tokens = {
        item["token"]
        for item in config["development_scenes"]
    }

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"] in dev_tokens
    ]
    if args.limit is not None:
        samples = samples[: args.limit]

    if not samples:
        raise RuntimeError("No Phase 3 development samples")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device != "cuda":
        raise RuntimeError(
            "CUDA expected for semantic-gated Phase 3 evaluation"
        )

    depth_model, depth_checkpoint = base.make_depth_model(
        args.asset_root,
        device,
    )
    seg_model, seg_metadata = load_segformer(
        args.checkpoint,
        device,
    )

    OUTDIR.mkdir(parents=True, exist_ok=True)

    rows_by_variant = {
        name: [] for name in VARIANTS
    }

    review_indices = set(
        np.linspace(
            0,
            len(samples) - 1,
            min(args.review_count, len(samples)),
            dtype=int,
        ).tolist()
    )
    review_rows = []

    print("=" * 96)
    print(
        "PHASE 3 GATE 2C — SEMANTIC-GATED FREE-SPACE ABLATION"
    )
    print("=" * 96)
    print("Frames:", len(samples))
    print("SegFormer checkpoint:", args.checkpoint)
    print(
        "SegFormer global epoch:",
        seg_metadata["global_epoch"],
    )
    print("Depth checkpoint:", depth_checkpoint)
    print(
        "Strict gate: main drivable (1) OR lane (3)"
    )
    print(
        "Broad gate: main (1) OR alternative (2) OR lane (3)"
    )
    print("Ground |z_ego| max:", GROUND_Z_MAX_M)
    print("Pixel stride:", PIXEL_STRIDE)
    print("Consumed Phase 2 holdout used: NO")
    print()

    t0 = time.perf_counter()

    for index, sample in enumerate(samples):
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
        image = cv2.imread(str(image_path))
        if image is None:
            raise FileNotFoundError(image_path)

        depth = base.predict_depth(
            depth_model,
            image,
        )
        semantics = predict_semantics(
            seg_model,
            image,
            device,
        )

        (
            ref_free,
            ref_occupied,
            ref_unknown,
        ) = base.load_reference(
            sample["token"],
            spec,
        )

        outputs = {}

        for variant_name, allowed_classes in VARIANTS.items():
            pred_free, diag = predict_free_variant(
                depth,
                semantics,
                allowed_classes,
                K,
                calib,
                spec,
            )
            outputs[variant_name] = pred_free

            metrics = base.evaluate_free(
                pred_free,
                ref_free,
                ref_occupied,
                ref_unknown,
            )
            metrics["known_space_free_f1"] = (
                known_space_f1(metrics)
            )

            rows_by_variant[variant_name].append(
                {
                    "sample_token": sample["token"],
                    "scene_token": sample["scene_token"],
                    "variant": variant_name,
                    **diag,
                    **metrics,
                }
            )

        if index in review_indices:
            review_rows.append(
                make_review_row(
                    image,
                    semantics,
                    outputs,
                    ref_free,
                    ref_occupied,
                    spec,
                )
            )

        if (
            index == 0
            or (index + 1) % 10 == 0
            or index + 1 == len(samples)
        ):
            strict = rows_by_variant[
                "strict_main_plus_lane"
            ][-1]
            print(
                f"Processed {index + 1}/{len(samples)}"
                f" | strict recall="
                f"{strict['free_recall_on_sparse_reference']:.3f}"
                f" | strict false-free="
                f"{strict['false_free_rate_on_reference_occupied']:.3f}",
                flush=True,
            )

    elapsed = time.perf_counter() - t0

    all_rows = []
    summary_variants = {}

    for name, rows in rows_by_variant.items():
        all_rows.extend(rows)
        summary_variants[name] = aggregate(rows)

    csv_path = (
        OUTDIR / "per_frame_semantic_gate_ablation.csv"
    )
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=all_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(all_rows)

    baseline = summary_variants["depth_only"]
    comparison = {}

    for name in (
        "strict_main_plus_lane",
        "broad_all_drivable_plus_lane",
    ):
        candidate = summary_variants[name]
        comparison[name] = {
            "delta_free_recall": (
                candidate[
                    "free_recall_on_sparse_reference_mean"
                ]
                - baseline[
                    "free_recall_on_sparse_reference_mean"
                ]
            ),
            "delta_false_free_rate_on_occupied": (
                candidate[
                    "false_free_rate_on_reference_occupied_mean"
                ]
                - baseline[
                    "false_free_rate_on_reference_occupied_mean"
                ]
            ),
            "delta_known_space_precision": (
                candidate[
                    "known_space_free_precision_mean"
                ]
                - baseline[
                    "known_space_free_precision_mean"
                ]
            ),
            "delta_known_space_f1": (
                candidate[
                    "known_space_free_f1_mean"
                ]
                - baseline[
                    "known_space_free_f1_mean"
                ]
            ),
        }

    summary = {
        "gate": (
            "Phase 3 Gate 2C — semantic-gated FREE-space ablation"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(dev_names),
        "frames": len(samples),
        "segformer": seg_metadata,
        "metric_depth_checkpoint": str(depth_checkpoint),
        "consumed_phase2_holdout_reused": False,
        "parameters": {
            "pixel_stride": PIXEL_STRIDE,
            "ground_abs_z_max_m": GROUND_Z_MAX_M,
            "strict_allowed_classes": [1, 3],
            "broad_allowed_classes": [1, 2, 3],
        },
        "variant_results": summary_variants,
        "comparison_vs_depth_only": comparison,
        "elapsed_seconds": elapsed,
        "claim_boundary": (
            "This ablation measures downstream FREE-space behavior when "
            "a BDD100K-trained semantic model is deployed cross-dataset on "
            "nuScenes. Sparse reference UNKNOWN is not a negative label. "
            "Exact actor footprints remain OCCUPIED evaluation scaffolding. "
            "No Phase 2 final holdout frames are used."
        ),
    }

    summary_path = (
        OUTDIR / "semantic_gate_ablation_summary.json"
    )
    with summary_path.open("w") as handle:
        json.dump(summary, handle, indent=2)

    review_path = OUTDIR / "semantic_gate_review.jpg"
    if review_rows:
        contact = np.vstack(review_rows)
        if not cv2.imwrite(
            str(review_path),
            contact,
        ):
            raise RuntimeError(
                f"Failed to write {review_path}"
            )

    print()
    print(
        "variant | recall | precision | F1 | "
        "false-free-occ | pred-free-cells"
    )
    for name in VARIANTS:
        stats = summary_variants[name]
        print(
            f"{name} | "
            f"{stats['free_recall_on_sparse_reference_mean']:.4f} | "
            f"{stats['known_space_free_precision_mean']:.4f} | "
            f"{stats['known_space_free_f1_mean']:.4f} | "
            f"{stats['false_free_rate_on_reference_occupied_mean']:.4f} | "
            f"{stats['predicted_free_cells_mean']:.1f}"
        )

    print()
    print("Elapsed seconds:", round(elapsed, 2))
    print("Consumed Phase 2 holdout used: NO")
    print("Saved:", summary_path)
    print("Saved:", csv_path)
    if review_rows:
        print("Saved:", review_path)


if __name__ == "__main__":
    main()
