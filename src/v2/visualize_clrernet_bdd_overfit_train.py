#!/usr/bin/env python3
"""Visualize the exact 8 training images used by the CLRerNet overfit test.

This is a diagnostic script, not a benchmark:
- selects the same deterministic 8 samples as train_clrernet_bdd_subset.py
  with --num-train 8 --seed 42
- loads results/v2/clrernet_overfit8/checkpoint_last.pt
- runs native CUDA inference + CLRerNet NMS
- saves side-by-side GT vs prediction images
- never accesses dev or sealed holdout
"""

import argparse
import csv
import random
from pathlib import Path

import cv2
import numpy as np
import torch

from smoke_test_clrernet_bdd import build_model, build_packed_sample


ROOT = Path(__file__).resolve().parents[2]
SPLIT_MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=ROOT / "results/v2/clrernet_overfit8/checkpoint_last.pt",
    )
    parser.add_argument("--num-train", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--conf-threshold", type=float, default=0.10)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_overfit8/train_visuals",
    )
    return parser.parse_args()


def load_same_training_rows(num_train, seed):
    with SPLIT_MANIFEST.open(newline="") as handle:
        rows = [
            row
            for row in csv.DictReader(handle)
            if row["split"] == "train"
        ]

    rng = random.Random(seed)
    rng.shuffle(rows)
    return rows[:num_train]


def lane_tensor_to_pixels(lane, width, height):
    points = lane.detach().cpu().numpy()
    if points.ndim != 2 or points.shape[1] != 2:
        return np.empty((0, 2), dtype=np.int32)

    xs = np.clip(points[:, 0], 0.0, 1.0) * (width - 1)
    ys = np.clip(points[:, 1], 0.0, 1.0) * (height - 1)
    return np.stack([xs, ys], axis=1).round().astype(np.int32)


def draw_gt(image, gt_points):
    canvas = image.copy()
    for lane in gt_points:
        arr = np.asarray(lane, dtype=np.float32).reshape(-1, 2)
        if len(arr) < 2:
            continue
        pts = np.round(arr).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(canvas, [pts], False, (0, 255, 0), 2, cv2.LINE_AA)

    cv2.putText(
        canvas, "Training GT", (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA
    )
    return canvas


def draw_predictions(image, lanes, scores):
    canvas = image.copy()
    score_values = []

    for lane, score in zip(lanes, scores):
        pts = lane_tensor_to_pixels(lane, canvas.shape[1], canvas.shape[0])
        if len(pts) < 2:
            continue

        cv2.polylines(
            canvas, [pts.reshape(-1, 1, 2)],
            False, (0, 0, 255), 2, cv2.LINE_AA
        )

        score_value = float(score.detach().cpu())
        score_values.append(score_value)

        x, y = pts[0]
        cv2.putText(
            canvas, f"{score_value:.2f}", (int(x), int(y)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA
        )

    cv2.putText(
        canvas, f"Predictions: {len(score_values)}", (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA
    )
    return canvas, score_values


def main():
    args = parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable.")
    if not args.checkpoint.exists():
        raise FileNotFoundError(f"Checkpoint not found: {args.checkpoint}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = args.output_dir / "train_prediction_summary.csv"

    device = torch.device("cuda")

    print("=" * 76)
    print("DriveScene CLRerNet overfit-8 TRAIN visualization")
    print("=" * 76)
    print("GPU:", torch.cuda.get_device_name(0))
    print("Checkpoint:", args.checkpoint)
    print("Train images:", args.num_train)
    print("Selection seed:", args.seed)
    print("Confidence threshold:", args.conf_threshold)
    print("Output:", args.output_dir)
    print("Dev access: NONE")
    print("Sealed holdout access: NONE")
    print()

    model = build_model(device)
    checkpoint = torch.load(args.checkpoint, map_location="cpu")
    model.load_state_dict(checkpoint["model"], strict=True)
    model.eval()

    # BDD full-frame geometry, matching the DriveScene training adapter.
    model.bbox_head.test_cfg.conf_threshold = args.conf_threshold
    model.bbox_head.test_cfg.use_nms = True
    model.bbox_head.test_cfg.as_lanes = False
    model.bbox_head.test_cfg.extend_bottom = True
    model.bbox_head.test_cfg.ori_img_w = 1280
    model.bbox_head.test_cfg.ori_img_h = 720
    model.bbox_head.test_cfg.cut_height = 0

    rows = load_same_training_rows(args.num_train, args.seed)
    summary_rows = []

    with torch.inference_mode():
        for index, row in enumerate(rows, start=1):
            packed, raw_candidates, non_monotonic = build_packed_sample(row)

            raw_batch = {
                "inputs": [packed["inputs"]],
                "data_samples": [packed["data_samples"]],
            }
            batch = model.data_preprocessor(raw_batch, training=False)
            output = model(**batch, mode="predict")[0]

            lanes = output["lanes"]
            scores = output["scores"]
            score_tensor = (
                torch.empty(0) if isinstance(scores, list) else scores
            )

            image = (
                packed["inputs"]
                .permute(1, 2, 0)
                .detach().cpu().numpy().copy()
            )
            gt_points = packed["data_samples"].metainfo["gt_points"]

            gt_canvas = draw_gt(image, gt_points)
            pred_canvas, score_values = draw_predictions(
                image, lanes, score_tensor
            )

            separator = np.full(
                (image.shape[0], 4, 3), 255, dtype=np.uint8
            )
            combined = np.concatenate(
                [gt_canvas, separator, pred_canvas], axis=1
            )

            output_path = (
                args.output_dir / f"{index:02d}_{row['sample_id']}.jpg"
            )
            cv2.imwrite(str(output_path), combined)

            summary_rows.append(
                {
                    "rank": index,
                    "sample_id": row["sample_id"],
                    "gt_painted_parallel_candidates": raw_candidates,
                    "gt_non_monotonic_skipped": non_monotonic,
                    "gt_encoded_lanes": packed[
                        "drivescene_encoded_lane_count"
                    ],
                    "predicted_lanes": len(score_values),
                    "max_confidence": (
                        max(score_values) if score_values else ""
                    ),
                    "mean_confidence": (
                        sum(score_values) / len(score_values)
                        if score_values else ""
                    ),
                    "visualization": str(output_path),
                }
            )

            max_score = max(score_values) if score_values else float("nan")
            print(
                f"{index:02d}/{len(rows)}  {row['sample_id']}  "
                f"GT encoded={packed['drivescene_encoded_lane_count']}  "
                f"pred={len(score_values)}  max_conf={max_score:.3f}"
            )

    with summary_path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(summary_rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(summary_rows)

    print()
    print("=" * 76)
    print("OVERFIT-8 TRAIN VISUALIZATION COMPLETE")
    print("=" * 76)
    print("Images written:", len(summary_rows))
    print("Summary:", summary_path)
    print("Gallery:", args.output_dir)


if __name__ == "__main__":
    main()
