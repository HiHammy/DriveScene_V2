#!/usr/bin/env python3
"""Final bounded CLRerNet diagnostic for DriveScene V2.

Visualize the TRAINING-MATCHED priors from refinement stages 1, 2, and 3
on the same 8 BDD images used in the corrected-target memorization run.

No training is performed.
No dev or holdout data is accessed.
NMS is bypassed: this asks what geometry each training stage itself matched
to the BDD ground truth, rather than what inference post-processing kept.

Output:
- one 4-panel image per training sample:
    GT | Stage 1 matched priors | Stage 2 matched priors | Stage 3 matched priors
- aggregate per-stage matched-prior x-error/confidence summary
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np
import torch

from clrernet_bdd_model import build_bdd_training_model
from smoke_test_clrernet_bdd import build_packed_sample


ROOT = Path(__file__).resolve().parents[2]
IMG_W = 800
IMG_H = 320
N_STRIPS = 71


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--run-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_segment_overfit8",
    )
    return ap.parse_args()


def lane_to_pixels(lane, w, h):
    pts = lane.detach().cpu().numpy()
    xs = np.clip(pts[:, 0], 0, 1) * (w - 1)
    ys = np.clip(pts[:, 1], 0, 1) * (h - 1)
    return np.stack([xs, ys], axis=1)


def draw_polyline(image, pts, color, thickness=2):
    pts = np.asarray(pts)
    if len(pts) < 2:
        return
    cv2.polylines(
        image,
        [np.round(pts).astype(np.int32).reshape(-1, 1, 2)],
        False,
        color,
        thickness,
        cv2.LINE_AA,
    )


def draw_gt(image, gt_points):
    for lane in gt_points:
        arr = np.asarray(lane, dtype=np.float64).reshape(-1, 2)
        draw_polyline(image, arr, (0, 255, 0), 2)


def inspect_stage(head, stage_pred, target, img_meta):
    pred_dict = {
        key: value[0]
        for key, value in stage_pred.items()
    }

    device = pred_dict["cls_logits"].device

    positive_target = target.clone().to(device)
    positive_target = positive_target[positive_target[:, 1] == 1]

    if len(positive_target) == 0:
        return {
            "matched_count": 0,
            "mean_x_errors": [],
            "max_x_errors": [],
            "confidences": [],
            "decoded_lanes": [],
        }

    with torch.no_grad():
        matched_rows, matched_cols = head.assigner.assign(
            pred_dict,
            positive_target.clone(),
            img_meta,
        )

    mean_x_errors = []
    max_x_errors = []
    confidences = []

    for pred_i_t, gt_i_t in zip(matched_rows, matched_cols):
        pred_i = int(pred_i_t.item())
        gt_i = int(gt_i_t.item())

        gt = positive_target[gt_i]
        gt_xs = gt[6:]

        valid = (
            torch.isfinite(gt_xs)
            & (gt_xs >= 0.0)
            & (gt_xs < IMG_W)
        )

        pred_xs = pred_dict["xs"][pred_i] * (IMG_W - 1)

        if valid.any():
            err = torch.abs(pred_xs[valid] - gt_xs[valid])
            mean_x_errors.append(float(err.mean().detach().cpu()))
            max_x_errors.append(float(err.max().detach().cpu()))

        conf = torch.softmax(
            pred_dict["cls_logits"][pred_i],
            dim=0,
        )[1]
        confidences.append(float(conf.detach().cpu()))

    # Decode ONLY the priors selected by the training assigner.
    if len(matched_rows) > 0:
        xs = pred_dict["xs"][matched_rows]
        anchor_params = pred_dict["anchor_params"][matched_rows]
        lengths = torch.round(
            pred_dict["lengths"][matched_rows] * N_STRIPS
        )
        scores = torch.softmax(
            pred_dict["cls_logits"][matched_rows],
            dim=1,
        )[:, 1]

        old_w = head.test_cfg.ori_img_w
        old_h = head.test_cfg.ori_img_h
        old_cut = head.test_cfg.cut_height

        head.test_cfg.ori_img_w = IMG_W
        head.test_cfg.ori_img_h = IMG_H
        head.test_cfg.cut_height = 0

        decoded_lanes = head.predictions_to_lanes(
            xs,
            anchor_params,
            lengths,
            scores,
            as_lanes=False,
            extend_bottom=False,
        )

        head.test_cfg.ori_img_w = old_w
        head.test_cfg.ori_img_h = old_h
        head.test_cfg.cut_height = old_cut
    else:
        decoded_lanes = []

    return {
        "matched_count": len(matched_rows),
        "mean_x_errors": mean_x_errors,
        "max_x_errors": max_x_errors,
        "confidences": confidences,
        "decoded_lanes": decoded_lanes,
    }


def make_panel(base, gt_points, title, stage_result=None):
    panel = base.copy()
    draw_gt(panel, gt_points)

    if stage_result is not None:
        for lane in stage_result["decoded_lanes"]:
            pts = lane_to_pixels(lane, panel.shape[1], panel.shape[0])
            draw_polyline(panel, pts, (0, 0, 255), 2)

        if stage_result["mean_x_errors"]:
            mean_err = float(np.mean(stage_result["mean_x_errors"]))
        else:
            mean_err = float("nan")

        if stage_result["confidences"]:
            mean_conf = float(np.mean(stage_result["confidences"]))
        else:
            mean_conf = float("nan")

        subtitle = (
            f"matched={stage_result['matched_count']} "
            f"meanX={mean_err:.1f}px conf={mean_conf:.2f}"
        )
    else:
        subtitle = "green = corrected BDD GT"

    cv2.putText(
        panel,
        title,
        (16, 26),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        panel,
        subtitle,
        (16, 52),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.53,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )

    return panel


def main():
    args = parse_args()

    checkpoint = args.run_dir / "checkpoint_last.pt"
    selection = args.run_dir / "selected_training_samples.csv"
    out_dir = args.run_dir / "refine_stage_visuals"
    out_dir.mkdir(parents=True, exist_ok=True)

    if not checkpoint.exists():
        raise FileNotFoundError(checkpoint)

    if not selection.exists():
        raise FileNotFoundError(selection)

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required.")

    with selection.open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    print("=" * 78)
    print("CLRerNet BDD REFINEMENT-STAGE DIAGNOSTIC")
    print("=" * 78)
    print("Checkpoint:", checkpoint)
    print("Training images:", len(rows))
    print("Training: NONE")
    print("NMS: BYPASSED")
    print("extend_bottom: FALSE")
    print("Dev access: NONE")
    print("Holdout access: NONE")
    print()

    device = torch.device("cuda")
    model = build_bdd_training_model(
        device,
        pretrained=False,
    )

    ckpt = torch.load(checkpoint, map_location="cpu")
    model.load_state_dict(ckpt["model"], strict=True)
    model.eval()

    aggregate = {
        0: defaultdict(list),
        1: defaultdict(list),
        2: defaultdict(list),
    }

    with torch.inference_mode():
        for image_index, row in enumerate(rows, 1):
            packed, _, _ = build_packed_sample(row)

            raw_batch = {
                "inputs": [packed["inputs"]],
                "data_samples": [packed["data_samples"]],
            }

            batch = model.data_preprocessor(
                raw_batch,
                training=False,
            )

            feats = model.extract_feat(batch["inputs"])
            stage_predictions = model.bbox_head(feats)

            target = packed["data_samples"].metainfo["lanes"]
            gt_points = packed["data_samples"].metainfo["gt_points"]
            img_meta = packed["data_samples"]

            stage_results = []

            for stage_i, stage_pred in enumerate(stage_predictions):
                result = inspect_stage(
                    model.bbox_head,
                    stage_pred,
                    target,
                    img_meta,
                )
                stage_results.append(result)

                aggregate[stage_i]["mean_x_errors"].extend(
                    result["mean_x_errors"]
                )
                aggregate[stage_i]["max_x_errors"].extend(
                    result["max_x_errors"]
                )
                aggregate[stage_i]["confidences"].extend(
                    result["confidences"]
                )
                aggregate[stage_i]["matched_counts"].append(
                    result["matched_count"]
                )

            base = (
                packed["inputs"]
                .permute(1, 2, 0)
                .cpu()
                .numpy()
                .copy()
            )

            if base.dtype != np.uint8:
                base = np.clip(base, 0, 255).astype(np.uint8)

            panels = [
                make_panel(
                    base,
                    gt_points,
                    "Corrected BDD ground truth",
                    None,
                )
            ]

            for stage_i, result in enumerate(stage_results, 1):
                panels.append(
                    make_panel(
                        base,
                        gt_points,
                        f"Stage {stage_i}: matched priors (red)",
                        result,
                    )
                )

            sep = np.full(
                (base.shape[0], 4, 3),
                255,
                dtype=np.uint8,
            )

            gallery_parts = []
            for i, panel in enumerate(panels):
                if i:
                    gallery_parts.append(sep)
                gallery_parts.append(panel)

            gallery = np.concatenate(gallery_parts, axis=1)

            output = out_dir / f"{image_index:02d}_{row['sample_id']}.jpg"
            cv2.imwrite(str(output), gallery)

            stage_text = []
            for stage_i, result in enumerate(stage_results, 1):
                if result["mean_x_errors"]:
                    err = np.mean(result["mean_x_errors"])
                else:
                    err = float("nan")

                if result["confidences"]:
                    conf = np.mean(result["confidences"])
                else:
                    conf = float("nan")

                stage_text.append(
                    f"S{stage_i}:matched={result['matched_count']} "
                    f"meanX={err:.1f}px conf={conf:.2f}"
                )

            print(
                f"{image_index:02d}/{len(rows)} {row['sample_id']} | "
                + " | ".join(stage_text)
            )

    print()
    print("=" * 78)
    print("AGGREGATE MATCHED-PRIOR RESULTS")
    print("=" * 78)

    for stage_i in range(3):
        errors = aggregate[stage_i]["mean_x_errors"]
        max_errors = aggregate[stage_i]["max_x_errors"]
        confs = aggregate[stage_i]["confidences"]
        counts = aggregate[stage_i]["matched_counts"]

        print(f"Stage {stage_i + 1}")
        print(f"  matched pairs:        {sum(counts)}")
        print(
            f"  mean row-x error:     "
            f"{np.mean(errors):.2f} px"
            if errors else
            "  mean row-x error:     n/a"
        )
        print(
            f"  median row-x error:   "
            f"{np.median(errors):.2f} px"
            if errors else
            "  median row-x error:   n/a"
        )
        print(
            f"  mean max-x error:     "
            f"{np.mean(max_errors):.2f} px"
            if max_errors else
            "  mean max-x error:     n/a"
        )
        print(
            f"  mean positive conf:   "
            f"{np.mean(confs):.3f}"
            if confs else
            "  mean positive conf:   n/a"
        )
        print()

    print("Gallery:", out_dir)
    print()
    print("Decision rule:")
    print(
        "  If stages 1/2 are substantially better than stage 3 on BDD, "
        "late refinement is degrading the adapted targets."
    )
    print(
        "  If all stages are poor, the BDD/CLRerNet mismatch is deeper. "
        "Either result is sufficient to freeze this branch and move on."
    )


if __name__ == "__main__":
    main()
