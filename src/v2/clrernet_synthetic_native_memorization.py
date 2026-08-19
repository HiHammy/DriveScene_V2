#!/usr/bin/env python3
"""Final CLRerNet isolation test for DriveScene V2.

Question:
Can the current CLRerNet CUDA/model/loss pipeline memorize ONE simple,
native-style 72-row lane target when BDD parsing and BDD geometry conversion
are completely bypassed?

This test:
- does NOT read BDD images;
- does NOT read BDD JSON;
- does NOT use the BDD path decoder;
- does NOT use the DriveScene BDD target packer;
- constructs one synthetic image and one CLRerNet 78-value target directly;
- repeats that same sample in a batch;
- trains for a small fixed number of optimizer steps;
- renders BEFORE vs AFTER predictions.

If this succeeds while the corrected BDD overfit-8 test fails, the remaining
problem is strongly localized to the BDD <-> CLRerNet representation/task
interface rather than the basic CUDA/model/optimizer plumbing.
"""

import argparse
import csv
import math
import time
from pathlib import Path

import cv2
import numpy as np
import torch
from mmcv.transforms import to_tensor
from mmdet.structures import DetDataSample
from mmengine.structures import InstanceData

from clrernet_bdd_model import build_bdd_training_model


ROOT = Path(__file__).resolve().parents[2]

IMG_W = 800
IMG_H = 320
N_OFFSETS = 72
N_STRIPS = N_OFFSETS - 1
STRIP_SIZE = IMG_H / N_STRIPS
INVALID_X = -1e5


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=300)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--lr", type=float, default=6e-4)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--conf-threshold", type=float, default=0.05)
    ap.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_synthetic_native_memorization",
    )
    return ap.parse_args()


def make_synthetic_geometry():
    """Return bottom->top fixed rows and one realistic long straight lane."""
    ys = np.arange(
        IMG_H,
        -1,
        -STRIP_SIZE,
        dtype=np.float64,
    )

    # A simple lane that leans toward image center as it goes upward.
    # row 0 (bottom): x = 520
    # row 71 (top):   x = 378
    row_idx = np.arange(N_OFFSETS, dtype=np.float64)
    xs = 520.0 - 2.0 * row_idx

    return xs, ys


def theta_from_xs(xs):
    thetas = []

    for i in range(1, len(xs)):
        theta = (
            math.atan(
                i * STRIP_SIZE / (xs[i] - xs[0] + 1e-5)
            )
            / math.pi
        )
        theta = theta if theta > 0 else 1 - abs(theta)
        thetas.append(theta)

    return float(sum(thetas) / len(thetas))


def make_native_target():
    """Construct CLRerNet's 32x78 target tensor directly.

    No DriveScene BDD adapter or BDD packer is involved.
    """
    xs, ys = make_synthetic_geometry()

    lanes = (
        np.ones(
            (32, 2 + 1 + 1 + 2 + N_OFFSETS),
            dtype=np.float32,
        )
        * INVALID_X
    )

    # Background slots.
    lanes[:, 0] = 1.0
    lanes[:, 1] = 0.0

    # One positive lane spanning every stock row.
    lanes[0, 0] = 0.0
    lanes[0, 1] = 1.0
    lanes[0, 2] = 1.0          # start_y -> bottom row (row index 0)
    lanes[0, 3] = xs[0]        # start_x in model pixels
    lanes[0, 4] = theta_from_xs(xs)
    lanes[0, 5] = N_OFFSETS    # full 72-row length
    lanes[0, 6:] = xs

    return torch.from_numpy(lanes), xs, ys


def make_image(xs, ys):
    """Create a simple road-like image with the target lane painted on it."""
    image = np.zeros((IMG_H, IMG_W, 3), dtype=np.uint8)

    # Gentle vertical road gradient to avoid a completely featureless image.
    for y in range(IMG_H):
        value = int(35 + 45 * (y / max(IMG_H - 1, 1)))
        image[y, :, :] = value

    pts = np.stack([xs, ys], axis=1)
    pts[:, 1] = np.clip(pts[:, 1], 0, IMG_H - 1)

    cv2.polylines(
        image,
        [np.round(pts).astype(np.int32).reshape(-1, 1, 2)],
        False,
        (245, 245, 245),
        8,
        cv2.LINE_AA,
    )

    return image


def make_packed_sample():
    lanes, xs, ys = make_native_target()
    image = make_image(xs, ys)

    sample = DetDataSample()
    sample.gt_instances = InstanceData()
    sample.set_metainfo(
        {
            "filename": "synthetic_native_lane.png",
            "sub_img_name": "synthetic_native_lane",
            "ori_shape": image.shape,
            "img_shape": image.shape,
            "gt_points": [
                np.stack([xs, ys], axis=1).reshape(-1).tolist()
            ],
            "lanes": lanes,
        }
    )

    inputs = (
        to_tensor(image)
        .permute(2, 0, 1)
        .contiguous()
    )

    return {
        "inputs": inputs,
        "data_samples": sample,
    }, image, xs, ys, lanes


def make_batch(packed, batch_size):
    return {
        "inputs": [
            packed["inputs"].clone()
            for _ in range(batch_size)
        ],
        "data_samples": [
            packed["data_samples"].clone()
            for _ in range(batch_size)
        ],
    }


def lane_to_pixels(lane, w, h):
    pts = lane.detach().cpu().numpy()
    xs = np.clip(pts[:, 0], 0, 1) * (w - 1)
    ys = np.clip(pts[:, 1], 0, 1) * (h - 1)
    return np.stack([xs, ys], axis=1)


def line_distance(points, p0, p1):
    if len(points) == 0:
        return float("inf")

    v = p1 - p0
    denom = float(np.dot(v, v))

    if denom <= 0:
        return float("inf")

    rel = points - p0
    t = np.clip((rel @ v) / denom, 0.0, 1.0)
    proj = p0 + t[:, None] * v
    dist = np.linalg.norm(points - proj, axis=1)
    return float(np.mean(dist))


def predict(model, packed, conf_threshold):
    model.eval()

    model.bbox_head.test_cfg.conf_threshold = conf_threshold
    model.bbox_head.test_cfg.use_nms = True
    model.bbox_head.test_cfg.as_lanes = False
    model.bbox_head.test_cfg.extend_bottom = False
    model.bbox_head.test_cfg.nms_topk = 16
    model.bbox_head.test_cfg.ori_img_w = IMG_W
    model.bbox_head.test_cfg.ori_img_h = IMG_H
    model.bbox_head.test_cfg.cut_height = 0

    raw = {
        "inputs": [packed["inputs"]],
        "data_samples": [packed["data_samples"]],
    }

    batch = model.data_preprocessor(raw, training=False)

    with torch.inference_mode():
        pred = model(**batch, mode="predict")[0]

    lanes = pred["lanes"]
    scores = pred["scores"]

    items = []

    if not isinstance(scores, list):
        for lane, score in zip(lanes, scores):
            points = lane_to_pixels(lane, IMG_W, IMG_H)
            items.append(
                {
                    "points": points,
                    "score": float(score.detach().cpu()),
                }
            )

    return items


def prediction_summary(items, gt_xs, gt_ys):
    p0 = np.array([gt_xs[0], np.clip(gt_ys[0], 0, IMG_H - 1)])
    p1 = np.array([gt_xs[-1], np.clip(gt_ys[-1], 0, IMG_H - 1)])

    distances = [
        line_distance(item["points"], p0, p1)
        for item in items
    ]

    best_idx = int(np.argmin(distances)) if distances else None

    return {
        "count": len(items),
        "max_conf": max(
            [item["score"] for item in items],
            default=float("nan"),
        ),
        "best_distance_px": (
            distances[best_idx]
            if best_idx is not None
            else float("inf")
        ),
        "best_distance_score": (
            items[best_idx]["score"]
            if best_idx is not None
            else float("nan")
        ),
    }


def draw_panel(base, title, gt_xs, gt_ys, preds=None):
    panel = base.copy()

    gt_pts = np.stack(
        [
            gt_xs,
            np.clip(gt_ys, 0, IMG_H - 1),
        ],
        axis=1,
    )

    cv2.polylines(
        panel,
        [np.round(gt_pts).astype(np.int32).reshape(-1, 1, 2)],
        False,
        (0, 255, 0),
        3,
        cv2.LINE_AA,
    )

    if preds is not None:
        for item in preds:
            pts = np.round(item["points"]).astype(np.int32)
            if len(pts) >= 2:
                cv2.polylines(
                    panel,
                    [pts.reshape(-1, 1, 2)],
                    False,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA,
                )

    cv2.putText(
        panel,
        title,
        (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    return panel


def main():
    args = parse_args()

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for this isolation test.")

    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    history_path = args.output_dir / "training_history.csv"
    checkpoint_path = args.output_dir / "checkpoint_last.pt"
    visual_path = args.output_dir / "synthetic_before_after.jpg"
    source_path = args.output_dir / "synthetic_training_image.jpg"

    packed, image, gt_xs, gt_ys, native_target = make_packed_sample()

    positive = native_target[0]

    print("=" * 78)
    print("CLRerNet FINAL SYNTHETIC NATIVE-TARGET MEMORIZATION TEST")
    print("=" * 78)
    print("BDD images:                 NONE")
    print("BDD JSON:                   NONE")
    print("BDD C/L decoder:            BYPASSED")
    print("BDD target packer:          BYPASSED")
    print("Synthetic samples:          1 repeated")
    print("Positive lanes/sample:      1")
    print("Target rows:                72 / 72 genuine rows")
    print("start_y:", float(positive[2]))
    print("start_x:", float(positive[3]))
    print("theta:", float(positive[4]))
    print("length:", int(positive[5]))
    print("Optimizer steps:", args.steps)
    print("Repeated batch size:", args.batch_size)
    print("Learning rate:", args.lr)
    print("ImageNet-pretrained DLA-34: YES")
    print("extend_bottom for judging:  FALSE")
    print("nms_topk for judging:       16")
    print("Device:", torch.cuda.get_device_name(0))
    print("Output:", args.output_dir)
    print()

    cv2.imwrite(str(source_path), image)

    print("Building CLRerNet...")
    model = build_bdd_training_model(
        torch.device("cuda"),
        pretrained=True,
    )

    before = predict(
        model,
        packed,
        args.conf_threshold,
    )

    before_summary = prediction_summary(
        before,
        gt_xs,
        gt_ys,
    )

    print()
    print("BEFORE TRAINING")
    print(
        f"  predictions: {before_summary['count']} | "
        f"max_conf: {before_summary['max_conf']:.3f} | "
        f"best mean distance to GT: "
        f"{before_summary['best_distance_px']:.2f} px"
    )
    print()

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=args.lr,
    )

    fieldnames = [
        "step",
        "loss",
        "loss_cls",
        "loss_reg_xytl",
        "loss_iou",
        "seconds",
        "max_vram_gb",
    ]

    raw_batch = make_batch(
        packed,
        args.batch_size,
    )

    print("Training...")
    print("Progress prints every 25 optimizer steps.")
    print()

    train_start = time.perf_counter()

    with history_path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
        )
        writer.writeheader()

        for step in range(1, args.steps + 1):
            model.train()
            torch.cuda.reset_peak_memory_stats()

            t0 = time.perf_counter()

            batch = model.data_preprocessor(
                raw_batch,
                training=True,
            )

            optimizer.zero_grad(set_to_none=True)

            losses = model(**batch, mode="loss")
            total_loss, log_vars = model.parse_losses(losses)

            if not torch.isfinite(total_loss):
                raise RuntimeError(
                    f"Non-finite loss at step {step}."
                )

            total_loss.backward()
            optimizer.step()

            dt = time.perf_counter() - t0

            def get_log(name):
                value = log_vars.get(name)
                if value is None:
                    return float("nan")
                if torch.is_tensor(value):
                    return float(value.detach().cpu())
                return float(value)

            row = {
                "step": step,
                "loss": float(total_loss.detach().cpu()),
                "loss_cls": get_log("loss_cls"),
                "loss_reg_xytl": get_log("loss_reg_xytl"),
                "loss_iou": get_log("loss_iou"),
                "seconds": dt,
                "max_vram_gb": (
                    torch.cuda.max_memory_allocated()
                    / (1024 ** 3)
                ),
            }
            writer.writerow(row)

            if step == 1 or step % 25 == 0 or step == args.steps:
                print(
                    f"step {step:4d}/{args.steps} | "
                    f"loss {row['loss']:.4f} | "
                    f"cls {row['loss_cls']:.4f} | "
                    f"reg {row['loss_reg_xytl']:.4f} | "
                    f"iou {row['loss_iou']:.4f} | "
                    f"maxVRAM {row['max_vram_gb']:.2f} GB"
                )

    total_seconds = time.perf_counter() - train_start

    torch.save(
        {
            "model": model.state_dict(),
            "steps": args.steps,
            "lr": args.lr,
            "seed": args.seed,
            "synthetic_native_target": native_target,
        },
        checkpoint_path,
    )

    after = predict(
        model,
        packed,
        args.conf_threshold,
    )

    after_summary = prediction_summary(
        after,
        gt_xs,
        gt_ys,
    )

    print()
    print("AFTER TRAINING")
    print(
        f"  predictions: {after_summary['count']} | "
        f"max_conf: {after_summary['max_conf']:.3f} | "
        f"best mean distance to GT: "
        f"{after_summary['best_distance_px']:.2f} px | "
        f"that lane confidence: "
        f"{after_summary['best_distance_score']:.3f}"
    )
    print(f"  total training time: {total_seconds:.1f} s")
    print()

    gt_panel = draw_panel(
        image,
        "Synthetic GT (green)",
        gt_xs,
        gt_ys,
        preds=None,
    )
    before_panel = draw_panel(
        image,
        "Before training: predictions red",
        gt_xs,
        gt_ys,
        preds=before,
    )
    after_panel = draw_panel(
        image,
        "After training: predictions red",
        gt_xs,
        gt_ys,
        preds=after,
    )

    sep = np.full(
        (IMG_H, 4, 3),
        255,
        dtype=np.uint8,
    )

    gallery = np.concatenate(
        [
            gt_panel,
            sep,
            before_panel,
            sep,
            after_panel,
        ],
        axis=1,
    )

    cv2.imwrite(
        str(visual_path),
        gallery,
    )

    print("=" * 78)
    print("TEST COMPLETE")
    print("=" * 78)
    print("History:", history_path)
    print("Checkpoint:", checkpoint_path)
    print("Visualization:", visual_path)
    print()
    print(
        "Interpretation: compare the AFTER panel and the final losses with "
        "the BEFORE state. A successful isolation test should produce a "
        "clearly dominant red prediction aligned with the one green lane "
        "and a dramatic reduction in training loss."
    )


if __name__ == "__main__":
    main()
