#!/usr/bin/env python3
"""Visualize exact training samples from pretrained CLRerNet overfit diagnostic."""

import argparse
import csv
from pathlib import Path

import cv2
import numpy as np
import torch

from clrernet_bdd_model import build_bdd_training_model
from smoke_test_clrernet_bdd import build_packed_sample

ROOT = Path(__file__).resolve().parents[2]


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--run-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_pretrained_overfit8",
    )
    ap.add_argument("--conf-threshold", type=float, default=0.10)
    return ap.parse_args()


def lane_to_pixels(lane, w, h):
    pts = lane.detach().cpu().numpy()
    xs = np.clip(pts[:, 0], 0, 1) * (w - 1)
    ys = np.clip(pts[:, 1], 0, 1) * (h - 1)
    return np.stack([xs, ys], axis=1).round().astype(np.int32)


def main():
    args = parse_args()
    ckpt_path = args.run_dir / "checkpoint_last.pt"
    selection_path = args.run_dir / "selected_training_samples.csv"
    out_dir = args.run_dir / "train_visuals"
    out_dir.mkdir(parents=True, exist_ok=True)

    with selection_path.open(newline="") as f:
        rows = list(csv.DictReader(f))

    device = torch.device("cuda")
    model = build_bdd_training_model(device, pretrained=False)

    ckpt = torch.load(ckpt_path, map_location="cpu")
    model.load_state_dict(ckpt["model"], strict=True)
    model.eval()

    model.bbox_head.test_cfg.conf_threshold = args.conf_threshold
    model.bbox_head.test_cfg.use_nms = True
    model.bbox_head.test_cfg.as_lanes = False
    model.bbox_head.test_cfg.extend_bottom = False
    model.bbox_head.test_cfg.nms_topk = 16
    model.bbox_head.test_cfg.ori_img_w = 1280
    model.bbox_head.test_cfg.ori_img_h = 720
    model.bbox_head.test_cfg.cut_height = 0

    print("=" * 72)
    print("Pretrained CLRerNet overfit-8: exact training-set visualization")
    print("Checkpoint:", ckpt_path)
    print("Images:", len(rows))
    print("Confidence threshold:", args.conf_threshold)
    print("Dev access: NONE")
    print("Holdout access: NONE")
    print("=" * 72)

    with torch.inference_mode():
        for i, row in enumerate(rows, 1):
            packed, _, _ = build_packed_sample(row)
            batch = model.data_preprocessor(
                {
                    "inputs": [packed["inputs"]],
                    "data_samples": [packed["data_samples"]],
                },
                training=False,
            )
            pred = model(**batch, mode="predict")[0]
            lanes = pred["lanes"]
            scores = pred["scores"]

            image = packed["inputs"].permute(1, 2, 0).cpu().numpy().copy()
            gt = image.copy()
            pr = image.copy()

            for lane in packed["data_samples"].metainfo["gt_points"]:
                arr = np.asarray(lane, dtype=np.float32).reshape(-1, 2)
                if len(arr) >= 2:
                    cv2.polylines(
                        gt,
                        [np.round(arr).astype(np.int32).reshape(-1, 1, 2)],
                        False,
                        (0, 255, 0),
                        2,
                        cv2.LINE_AA,
                    )

            score_vals = []
            if not isinstance(scores, list):
                for lane, score in zip(lanes, scores):
                    pts = lane_to_pixels(lane, pr.shape[1], pr.shape[0])
                    if len(pts) >= 2:
                        cv2.polylines(
                            pr,
                            [pts.reshape(-1, 1, 2)],
                            False,
                            (0, 0, 255),
                            2,
                            cv2.LINE_AA,
                        )
                        score_vals.append(float(score.detach().cpu()))

            cv2.putText(gt, "Training GT", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
            cv2.putText(pr, f"Predictions: {len(score_vals)}", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

            sep = np.full((image.shape[0], 4, 3), 255, np.uint8)
            combined = np.concatenate([gt, sep, pr], axis=1)

            out = out_dir / f"{i:02d}_{row['sample_id']}.jpg"
            cv2.imwrite(str(out), combined)

            max_conf = max(score_vals) if score_vals else float("nan")
            print(
                f"{i:02d}/{len(rows)} {row['sample_id']} "
                f"GT={packed['drivescene_encoded_lane_count']} "
                f"pred={len(score_vals)} max_conf={max_conf:.3f}"
            )

    print()
    print("Gallery:", out_dir)


if __name__ == "__main__":
    main()
