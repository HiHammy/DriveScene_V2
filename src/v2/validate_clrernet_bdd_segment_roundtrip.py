#!/usr/bin/env python3
"""Round-trip validation for DriveScene BDD segment-aware CLRerNet targets."""

import argparse
import csv
from pathlib import Path
import sys

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src/v2"))

from clrernet_bdd_segment_pack import sample_visible_segment_rows  # noqa: E402
from smoke_test_clrernet_bdd import (  # noqa: E402
    MANIFEST,
    TARGET_H,
    TARGET_W,
    build_packed_sample,
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-images", type=int, default=500)
    parser.add_argument(
        "--sample-id",
        default="bb9071ac-9f4af9b1",
    )
    return parser.parse_args()


def fixed_rows():
    return np.arange(
        TARGET_H,
        -1,
        -(TARGET_H / 71),
        dtype=np.float64,
    )


def draw_lane(image, xy, color, thickness):
    if len(xy) < 2:
        return
    pts = np.round(xy).astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(
        image,
        [pts],
        False,
        color,
        thickness,
        cv2.LINE_AA,
    )


def validate_one(row, make_overlay=False):
    packed, raw_count, nonmono_count = build_packed_sample(row)

    meta = packed["data_samples"].metainfo
    targets = meta["lanes"].cpu().numpy()
    gt_points = meta["gt_points"]
    source_indices = meta["drivescene_encoded_source_indices"]
    skip_counts = meta["drivescene_segment_skip_counts"]

    positive = targets[targets[:, 1] == 1]
    sample_ys = fixed_rows()

    failures = []
    max_abs_x_error = 0.0

    if len(positive) != len(source_indices):
        failures.append(
            f"positive/source count mismatch: {len(positive)} vs {len(source_indices)}"
        )

    overlay = None

    if make_overlay:
        overlay = (
            packed["inputs"]
            .permute(1, 2, 0)
            .cpu()
            .numpy()
            .copy()
        )
        if overlay.dtype != np.uint8:
            overlay = np.clip(overlay, 0, 255).astype(np.uint8)

    for encoded_idx, (target, source_idx) in enumerate(
        zip(positive, source_indices)
    ):
        target_xs = target[6:]

        valid = (
            np.isfinite(target_xs)
            & (target_xs >= 0.0)
            & (target_xs < TARGET_W)
        )
        valid_idx = np.flatnonzero(valid)

        if len(valid_idx) < 2:
            failures.append(f"lane {encoded_idx}: <2 valid rows")
            continue

        if not np.all(np.diff(valid_idx) == 1):
            failures.append(f"lane {encoded_idx}: non-contiguous target rows")

        start_idx = int(round((1.0 - float(target[2])) * 71))
        if start_idx != int(valid_idx[0]):
            failures.append(
                f"lane {encoded_idx}: start {start_idx} != first valid {valid_idx[0]}"
            )

        target_length = int(round(float(target[5])))
        if target_length != len(valid_idx):
            failures.append(
                f"lane {encoded_idx}: length {target_length} != {len(valid_idx)}"
            )

        source_lane = gt_points[source_idx]
        fresh = sample_visible_segment_rows(
            source_lane,
            sample_ys,
            TARGET_W,
        )

        if not fresh["ok"]:
            failures.append(
                f"lane {encoded_idx}: fresh source rejected: {fresh['reason']}"
            )
            continue

        expected_idx = fresh["run"]
        if not np.array_equal(valid_idx, expected_idx):
            failures.append(f"lane {encoded_idx}: row-index round-trip mismatch")
            continue

        expected_x = fresh["sampled_xs"][expected_idx]
        err = np.abs(target_xs[valid_idx] - expected_x)

        if len(err):
            max_abs_x_error = max(max_abs_x_error, float(err.max()))

        if np.any(err > 1e-3):
            failures.append(
                f"lane {encoded_idx}: x error {float(err.max()):.6f}px"
            )

        source_xy = np.asarray(
            source_lane,
            dtype=np.float64,
        ).reshape(-1, 2)

        y_min = float(source_xy[:, 1].min())
        y_max = float(source_xy[:, 1].max())
        target_y = sample_ys[valid_idx]

        if np.any(target_y < y_min - 1e-6) or np.any(target_y > y_max + 1e-6):
            failures.append(f"lane {encoded_idx}: extrapolated y row detected")

        if overlay is not None:
            draw_lane(overlay, source_xy, (0, 255, 0), 2)
            decoded_xy = np.stack(
                (target_xs[valid_idx], sample_ys[valid_idx]),
                axis=1,
            )
            draw_lane(overlay, decoded_xy, (255, 255, 0), 2)

    return {
        "raw_count": raw_count,
        "nonmono_count": nonmono_count,
        "encoded": len(positive),
        "skip_counts": skip_counts,
        "failures": failures,
        "max_abs_x_error": max_abs_x_error,
        "overlay": overlay,
    }


def main():
    args = parse_args()

    with MANIFEST.open(newline="") as handle:
        rows = [
            row
            for row in csv.DictReader(handle)
            if row["split"] in {"train", "dev"}
        ]

    visual_row = next(
        (row for row in rows if row["sample_id"] == args.sample_id),
        None,
    )

    if visual_row is None:
        raise RuntimeError("Visual sample not found outside holdout.")

    selected = rows[: args.max_images]

    if all(row["sample_id"] != args.sample_id for row in selected):
        selected.append(visual_row)

    total_raw = 0
    total_encoded = 0
    total_nonmono = 0
    total_failures = 0
    global_max_x_error = 0.0
    skip_totals = {}
    visual_result = None

    print("BDD SEGMENT-AWARE CLRerNet TARGET ROUND-TRIP")
    print("=" * 78)
    print(f"Images selected: {len(selected):,}")
    print("Splits:          train + dev only")
    print("Holdout:         untouched")
    print()

    for index, row in enumerate(selected, start=1):
        result = validate_one(
            row,
            make_overlay=(row["sample_id"] == args.sample_id),
        )

        total_raw += result["raw_count"]
        total_encoded += result["encoded"]
        total_nonmono += result["nonmono_count"]
        total_failures += len(result["failures"])
        global_max_x_error = max(
            global_max_x_error,
            result["max_abs_x_error"],
        )

        for key, value in result["skip_counts"].items():
            skip_totals[key] = skip_totals.get(key, 0) + int(value)

        if result["failures"]:
            print(
                f"FAIL {row['sample_id']}: "
                f"{'; '.join(result['failures'][:3])}"
            )

        if row["sample_id"] == args.sample_id:
            visual_result = result

        if index % 100 == 0 or index == len(selected):
            print(
                f"Validated {index:,}/{len(selected):,} images | "
                f"{total_encoded:,} encoded lanes | "
                f"{total_failures} failures"
            )

    print()
    print("=" * 78)
    print(f"Raw candidates:          {total_raw:,}")
    print(f"Encoded targets:         {total_encoded:,}")
    print(f"Source non-monotonic:    {total_nonmono:,}")
    print(f"Round-trip failures:     {total_failures:,}")
    print(f"Max target-x error:      {global_max_x_error:.8f} px")
    print("Packer skips:")
    for key, value in sorted(skip_totals.items()):
        print(f"  {key:22s} {value:,}")

    if visual_result is not None and visual_result["overlay"] is not None:
        output = (
            ROOT
            / "results/v2/clrernet_segment_roundtrip"
            / f"{args.sample_id}_roundtrip.png"
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output), visual_result["overlay"])

        print()
        print("Visual overlay:", output)
        print("  green = decoded BDD source path")
        print("  cyan  = packed CLRerNet target rows")

    print()

    if total_failures == 0:
        print("RESULT: PASS")
        print(
            "Targets preserve visible BDD geometry at the correct 72-row "
            "indices with no bottom extrapolation."
        )
    else:
        print("RESULT: FAIL")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
