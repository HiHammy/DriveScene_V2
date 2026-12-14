"""Controlled Phase 3 depth-only ground-height sensitivity sweep.

Runs frozen metric-depth inference once per development frame, then evaluates
three predeclared ego-ground vertical tolerances.  This isolates the effect of
the ground-height gate without changing the depth model, grid, dataset, pixel
stride, or reference.
"""
from pathlib import Path
import csv
import json
import time

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes

import evaluate_phase3_depth_only_free_space as base


ROOT = Path(__file__).resolve().parents[2]
OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase3_depth_only_ground_sweep"
)

THRESHOLDS_M = [0.25, 0.50, 1.00]
PIXEL_STRIDE = 4
RANGE_BINS_M = [
    (0.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]


def f1(precision, recall):
    if not np.isfinite(precision) or not np.isfinite(recall):
        return float("nan")
    if precision + recall <= 0:
        return 0.0
    return float(
        2.0 * precision * recall / (precision + recall)
    )


def range_metrics(
    pred_free,
    ref_free,
    ref_occupied,
    spec,
):
    rows = []

    for low, high in RANGE_BINS_M:
        r0 = int(
            np.floor(
                (low - spec.x_min_m)
                / spec.resolution_m
            )
        )
        r1 = int(
            np.floor(
                (high - spec.x_min_m)
                / spec.resolution_m
            )
        )

        pred = pred_free[r0:r1]
        free = ref_free[r0:r1]
        occ = ref_occupied[r0:r1]

        tp = int(
            np.count_nonzero(pred & free)
        )
        fp_occ = int(
            np.count_nonzero(pred & occ)
        )
        free_count = int(
            np.count_nonzero(free)
        )
        occ_count = int(
            np.count_nonzero(occ)
        )

        recall = base.safe_div(
            tp,
            free_count,
        )
        false_free = base.safe_div(
            fp_occ,
            occ_count,
        )

        known_precision = base.safe_div(
            tp,
            tp + fp_occ,
        )

        rows.append(
            {
                "range_min_m": low,
                "range_max_m": high,
                "free_tp_cells": tp,
                "false_free_on_occupied_cells": fp_occ,
                "reference_free_cells": free_count,
                "reference_occupied_cells": occ_count,
                "free_recall_on_sparse_reference": recall,
                "false_free_rate_on_reference_occupied": false_free,
                "known_space_free_precision": known_precision,
                "known_space_free_f1": f1(
                    known_precision,
                    recall,
                ),
            }
        )

    return rows


def aggregate(rows):
    result = {}

    if not rows:
        return result

    metrics = [
        "free_recall_on_sparse_reference",
        "false_free_rate_on_reference_occupied",
        "known_space_free_precision",
        "known_space_free_f1",
        "predicted_free_unknown_fraction",
    ]

    for name in metrics:
        if name not in rows[0]:
            continue

        values = np.asarray(
            [
                row[name]
                for row in rows
                if np.isfinite(row[name])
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

    if "predicted_free_cells" in rows[0]:
        result["mean_predicted_free_cells"] = float(
            np.mean(
                [row["predicted_free_cells"] for row in rows]
            )
        )

    return result


def main():
    config = base.load_config()
    spec = base.make_grid_spec(config)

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

    if not samples:
        raise RuntimeError(
            "No Phase 3 development samples"
        )

    if not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA expected"
        )

    device = "cuda"

    model, checkpoint = base.make_depth_model(
        Path("/home/michael/DriveScene"),
        device,
    )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    rows_by_threshold = {
        threshold: []
        for threshold in THRESHOLDS_M
    }
    ranges_by_threshold = {
        threshold: []
        for threshold in THRESHOLDS_M
    }

    print("=" * 94)
    print(
        "PHASE 3 — DEPTH-ONLY GROUND-HEIGHT "
        "SENSITIVITY SWEEP"
    )
    print("=" * 94)
    print("Frames:", len(samples))
    print("Thresholds:", THRESHOLDS_M)
    print("Pixel stride:", PIXEL_STRIDE)
    print("Grid:", spec.shape, "@", spec.resolution_m)
    print("Consumed Phase 2 holdout used: NO")
    print()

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
            raise FileNotFoundError(
                image_path
            )

        depth = base.predict_depth(
            model,
            image,
        )

        (
            ref_free,
            ref_occupied,
            ref_unknown,
        ) = base.load_reference(
            sample["token"],
            spec,
        )

        for threshold in THRESHOLDS_M:
            pred_free, diag = (
                base.camera_depth_to_ego_free_cells(
                    depth,
                    K,
                    calib,
                    spec,
                    PIXEL_STRIDE,
                    threshold,
                    1.0,
                    80.0,
                )
            )

            metrics = base.evaluate_free(
                pred_free,
                ref_free,
                ref_occupied,
                ref_unknown,
            )

            precision = (
                metrics[
                    "known_space_free_precision"
                ]
            )
            recall = (
                metrics[
                    "free_recall_on_sparse_reference"
                ]
            )

            row = {
                "sample_token": sample["token"],
                "scene_token": sample["scene_token"],
                "ground_abs_z_max_m": threshold,
                **diag,
                **metrics,
                "known_space_free_f1": f1(
                    precision,
                    recall,
                ),
            }

            rows_by_threshold[
                threshold
            ].append(row)

            for r in range_metrics(
                pred_free,
                ref_free,
                ref_occupied,
                spec,
            ):
                ranges_by_threshold[
                    threshold
                ].append(
                    {
                        "sample_token": (
                            sample["token"]
                        ),
                        "ground_abs_z_max_m": (
                            threshold
                        ),
                        **r,
                    }
                )

        if (
            i == 0
            or (i + 1) % 10 == 0
            or i + 1 == len(samples)
        ):
            print(
                f"Processed {i + 1}/{len(samples)}",
                flush=True,
            )

    elapsed = time.perf_counter() - t0

    all_rows = []
    all_range_rows = []

    for threshold in THRESHOLDS_M:
        all_rows.extend(
            rows_by_threshold[threshold]
        )
        all_range_rows.extend(
            ranges_by_threshold[threshold]
        )

    per_frame_path = (
        OUTDIR
        / "per_frame_threshold_sweep.csv"
    )
    with per_frame_path.open(
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=all_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(all_rows)

    range_path = (
        OUTDIR
        / "per_frame_range_sweep.csv"
    )
    with range_path.open(
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=all_range_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(all_range_rows)

    summary_rows = []

    for threshold in THRESHOLDS_M:
        stats = aggregate(
            rows_by_threshold[threshold]
        )

        range_summary = []

        for low, high in RANGE_BINS_M:
            subset = [
                row
                for row
                in ranges_by_threshold[
                    threshold
                ]
                if (
                    row["range_min_m"] == low
                    and row["range_max_m"] == high
                )
            ]

            range_summary.append(
                {
                    "range_min_m": low,
                    "range_max_m": high,
                    **aggregate(subset),
                }
            )

        summary_rows.append(
            {
                "ground_abs_z_max_m": threshold,
                "overall": stats,
                "range_breakdown": range_summary,
            }
        )

    summary = {
        "experiment": (
            "Phase 3 depth-only ground-height "
            "sensitivity sweep"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(
            dev_names
        ),
        "frames": len(samples),
        "pixel_stride": PIXEL_STRIDE,
        "frozen_metric_depth_checkpoint": (
            str(checkpoint)
        ),
        "consumed_phase2_holdout_reused": False,
        "road_semantics_used": False,
        "threshold_results": summary_rows,
        "elapsed_seconds": elapsed,
        "claim_boundary": (
            "This is a development sensitivity test "
            "of one geometric threshold. It does not "
            "convert the sparse reference into dense "
            "ground truth and does not use the consumed "
            "Phase 2 holdout."
        ),
    }

    summary_path = (
        OUTDIR
        / "ground_threshold_sweep_summary.json"
    )
    with summary_path.open("w") as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print(
        "thr(m)  free_recall  known_prec  known_F1  "
        "false_free_occ  pred_free_unknown"
    )

    for row in summary_rows:
        s = row["overall"]

        print(
            f"{row['ground_abs_z_max_m']:>6.2f}  "
            f"{s['free_recall_on_sparse_reference_mean']:>11.4f}  "
            f"{s['known_space_free_precision_mean']:>10.4f}  "
            f"{s['known_space_free_f1_mean']:>8.4f}  "
            f"{s['false_free_rate_on_reference_occupied_mean']:>14.4f}  "
            f"{s['predicted_free_unknown_fraction_mean']:>17.4f}"
        )

    print()
    print("Elapsed seconds:", round(elapsed, 2))
    print("Consumed Phase 2 holdout used: NO")
    print("Saved:", summary_path)
    print("Saved:", per_frame_path)
    print("Saved:", range_path)


if __name__ == "__main__":
    main()
