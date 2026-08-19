#!/usr/bin/env python3
"""Inspect the exact CLRerNet priors matched to the synthetic GT lane.

This does NOT train. It loads the already-trained synthetic checkpoint and asks:
1) Which prior does CLRerNet's training assigner match to the GT at each refine stage?
2) How close is that raw matched prior to the GT before NMS/visualization?
3) Does the final matched prior itself decode correctly?

This separates training/matching from inference post-processing.
"""

import argparse
import math
from pathlib import Path

import numpy as np
import torch

from clrernet_bdd_model import build_bdd_training_model
from clrernet_synthetic_native_memorization import (
    IMG_H,
    IMG_W,
    N_STRIPS,
    make_packed_sample,
)


ROOT = Path(__file__).resolve().parents[2]


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--run-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_synthetic_native_memorization",
    )
    return ap.parse_args()


def scalar(x):
    return float(x.detach().cpu().item())


def summarize_stage(head, pred_dict, target, img_meta, stage_index):
    device = pred_dict["cls_logits"].device
    target = target.clone().to(device)
    target = target[target[:, 1] == 1]

    with torch.no_grad():
        matched_rows, matched_cols = head.assigner.assign(
            pred_dict,
            target.clone(),
            img_meta,
        )

    print()
    print("-" * 78)
    print(f"REFINE STAGE {stage_index + 1}")
    print("-" * 78)
    print("Matched prior indices:", matched_rows.detach().cpu().tolist())
    print("Matched GT indices:   ", matched_cols.detach().cpu().tolist())

    results = []

    for pair_i, (pred_i_t, gt_i_t) in enumerate(zip(matched_rows, matched_cols), 1):
        pred_i = int(pred_i_t.item())
        gt_i = int(gt_i_t.item())

        logits = pred_dict["cls_logits"][pred_i]
        conf = torch.softmax(logits, dim=0)[1]

        anchor = pred_dict["anchor_params"][pred_i]
        pred_length = pred_dict["lengths"][pred_i, 0]
        pred_xs_norm = pred_dict["xs"][pred_i]

        gt = target[gt_i]
        gt_xs_px = gt[6:]

        valid = (
            torch.isfinite(gt_xs_px)
            & (gt_xs_px >= 0.0)
            & (gt_xs_px < IMG_W)
        )

        pred_xs_px = pred_xs_norm * (IMG_W - 1)

        x_err = torch.abs(pred_xs_px[valid] - gt_xs_px[valid])
        mean_x_err = scalar(x_err.mean()) if x_err.numel() else float("nan")
        max_x_err = scalar(x_err.max()) if x_err.numel() else float("nan")

        pred_start_y = scalar(anchor[0])
        pred_start_x_px = scalar(anchor[1] * (IMG_W - 1))
        pred_theta_deg = scalar(anchor[2] * 180.0)
        pred_length_rows = scalar(pred_length * N_STRIPS)

        gt_start_y = scalar(gt[2])
        gt_start_x_px = scalar(gt[3])
        gt_theta_deg = scalar(gt[4] * 180.0)
        gt_length_rows = scalar(gt[5])

        pred_decoder_start_idx = int(
            round((1.0 - pred_start_y) * N_STRIPS)
        )
        pred_decoder_start_idx = max(0, min(N_STRIPS, pred_decoder_start_idx))

        pred_decoder_length = int(round(pred_length_rows))
        pred_decoder_end_idx = min(
            pred_decoder_start_idx + pred_decoder_length - 1,
            N_STRIPS,
        )

        gt_decoder_start_idx = int(
            round((1.0 - gt_start_y) * N_STRIPS)
        )

        print(f"\nMatched pair {pair_i}")
        print(f"  prior index:                 {pred_i}")
        print(f"  positive confidence:         {scalar(conf):.6f}")
        print()
        print("  RAW PARAMETER COMPARISON")
        print(f"  start_y       pred {pred_start_y:10.6f} | gt {gt_start_y:10.6f}")
        print(f"  start_x px    pred {pred_start_x_px:10.3f} | gt {gt_start_x_px:10.3f}")
        print(f"  theta deg     pred {pred_theta_deg:10.3f} | gt {gt_theta_deg:10.3f}")
        print(f"  length rows   pred {pred_length_rows:10.3f} | gt {gt_length_rows:10.3f}")
        print()
        print("  72-ROW X GEOMETRY")
        print(f"  valid GT rows:               {int(valid.sum().item())}")
        print(f"  mean |pred_x - gt_x|:        {mean_x_err:.3f} px")
        print(f"  max  |pred_x - gt_x|:        {max_x_err:.3f} px")
        print()
        print("  DECODER WINDOW")
        print(f"  predicted start array index: {pred_decoder_start_idx}")
        print(f"  predicted end array index:   {pred_decoder_end_idx}")
        print(f"  GT start array index:        {gt_decoder_start_idx}")

        results.append(
            {
                "pred_i": pred_i,
                "gt_i": gt_i,
                "conf": scalar(conf),
                "mean_x_err": mean_x_err,
                "max_x_err": max_x_err,
                "pred_start_y": pred_start_y,
                "pred_start_x_px": pred_start_x_px,
                "pred_theta_deg": pred_theta_deg,
                "pred_length_rows": pred_length_rows,
                "pred_decoder_start_idx": pred_decoder_start_idx,
                "pred_decoder_end_idx": pred_decoder_end_idx,
            }
        )

    return results


def decode_only_matched_prior(head, pred_dict, result):
    pred_i = result["pred_i"]

    xs = pred_dict["xs"][pred_i : pred_i + 1]
    anchor = pred_dict["anchor_params"][pred_i : pred_i + 1]
    lengths = torch.round(
        pred_dict["lengths"][pred_i : pred_i + 1] * N_STRIPS
    )

    conf = torch.softmax(
        pred_dict["cls_logits"][pred_i : pred_i + 1],
        dim=1,
    )[:, 1]

    old_ori_w = head.test_cfg.ori_img_w
    old_ori_h = head.test_cfg.ori_img_h
    old_cut = head.test_cfg.cut_height

    head.test_cfg.ori_img_w = IMG_W
    head.test_cfg.ori_img_h = IMG_H
    head.test_cfg.cut_height = 0

    lanes = head.predictions_to_lanes(
        xs,
        anchor,
        lengths,
        conf,
        as_lanes=False,
        extend_bottom=False,
    )

    head.test_cfg.ori_img_w = old_ori_w
    head.test_cfg.ori_img_h = old_ori_h
    head.test_cfg.cut_height = old_cut

    if len(lanes) == 0:
        print("  Direct decode produced:      NO LANE")
        return

    lane = lanes[0].detach().cpu().numpy()

    print(f"  Direct decode points:        {len(lane)}")

    if len(lane):
        xs_px = lane[:, 0] * (IMG_W - 1)
        ys_px = lane[:, 1] * (IMG_H - 1)
        print(
            "  Direct decode x range:       "
            f"{xs_px.min():.1f} .. {xs_px.max():.1f} px"
        )
        print(
            "  Direct decode y range:       "
            f"{ys_px.min():.1f} .. {ys_px.max():.1f} px"
        )


def main():
    args = parse_args()

    checkpoint = args.run_dir / "checkpoint_last.pt"
    if not checkpoint.exists():
        raise FileNotFoundError(checkpoint)

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required.")

    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)

    packed, _, _, _, _ = make_packed_sample()

    device = torch.device("cuda")

    print("=" * 78)
    print("CLRerNet SYNTHETIC MATCHED-PRIOR DIAGNOSTIC")
    print("=" * 78)
    print("Checkpoint:", checkpoint)
    print("Training:   NONE")
    print("BDD:        NONE")
    print("NMS:        BYPASSED for matched-prior inspection")
    print("Goal:       compare the raw training-matched prior directly to GT")
    print()

    model = build_bdd_training_model(
        device,
        pretrained=False,
    )

    ckpt = torch.load(checkpoint, map_location="cpu")
    model.load_state_dict(ckpt["model"], strict=True)
    model.eval()

    raw_batch = {
        "inputs": [packed["inputs"]],
        "data_samples": [packed["data_samples"]],
    }

    batch = model.data_preprocessor(
        raw_batch,
        training=False,
    )

    with torch.inference_mode():
        feats = model.extract_feat(batch["inputs"])
        predictions = model.bbox_head(feats)

    target = packed["data_samples"].metainfo["lanes"]
    img_meta = packed["data_samples"]

    all_results = []

    for stage_index, stage_pred in enumerate(predictions):
        pred_dict = {
            key: value[0]
            for key, value in stage_pred.items()
        }

        result = summarize_stage(
            model.bbox_head,
            pred_dict,
            target,
            img_meta,
            stage_index,
        )

        all_results.append((pred_dict, result))

    print()
    print("=" * 78)
    print("FINAL-STAGE MATCHED PRIOR — DIRECT DECODER CHECK")
    print("=" * 78)

    final_pred_dict, final_results = all_results[-1]

    if not final_results:
        print("No final-stage matched prior found.")
    else:
        decode_only_matched_prior(
            model.bbox_head,
            final_pred_dict,
            final_results[0],
        )

    print()
    print("=" * 78)
    print("HOW TO READ THIS")
    print("=" * 78)
    print(
        "If the final matched prior has small parameter/x errors but the normal "
        "visualization was bad, the problem is downstream selection/NMS/decoding."
    )
    print(
        "If the final matched prior itself has large errors, the low training "
        "loss is not translating into accurate raw geometry and we investigate "
        "the loss/assignment semantics next."
    )


if __name__ == "__main__":
    main()
