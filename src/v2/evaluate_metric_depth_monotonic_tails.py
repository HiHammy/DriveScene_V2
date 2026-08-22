from pathlib import Path
import json
import sys

import numpy as np
import torch
from nuscenes.nuscenes import NuScenes

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "src" / "v2"))

import evaluate_metric_depth_monotonic_calibration as mono


def apply_tail_safe_mapping(pred, x_knots, y_knots):
    pred = np.asarray(pred, dtype=np.float64)

    corrected = np.interp(
        pred,
        x_knots,
        y_knots,
    )

    # Outside the calibrated knot range, preserve the endpoint
    # correction but continue with slope 1 rather than clamping.
    low = pred < x_knots[0]
    high = pred > x_knots[-1]

    corrected[low] = (
        pred[low]
        + (y_knots[0] - x_knots[0])
    )

    corrected[high] = (
        pred[high]
        + (y_knots[-1] - x_knots[-1])
    )

    return np.clip(
        corrected,
        1.0,
        80.0,
    )


def print_metrics(name, true_depth, pred_depth):
    m = mono.calculate_metrics(
        true_depth,
        pred_depth,
    )

    print()
    print(name)
    print(f"  MAE:       {m['mae_m']:.3f} m")
    print(f"  Median AE: {m['median_ae_m']:.3f} m")
    print(f"  RMSE:      {m['rmse_m']:.3f} m")
    print(
        f"  Rel error: "
        f"{100*m['mean_relative_error']:.2f}%"
    )
    print(
        f"  Delta1:    "
        f"{100*m['delta1']:.2f}%"
    )

    return m


def bin_metrics(true_depth, pred_depth):
    rows = []

    for low, high in mono.DEPTH_BINS:
        mask = (
            (true_depth >= low)
            & (true_depth < high)
        )

        m = mono.calculate_metrics(
            true_depth[mask],
            pred_depth[mask],
        )

        rows.append(m["mae_m"])

        print(
            f"  {low:>2.0f}-{high:<2.0f} m:"
            f" n={m['count']:<7}"
            f" MAE={m['mae_m']:>7.3f} m"
            f" Median={m['median_ae_m']:>7.3f} m"
            f" D1={100*m['delta1']:>6.2f}%"
        )

    return rows


def main():
    with open(mono.SPLIT_PATH) as f:
        split = json.load(f)

    calibration_tokens = {
        s["token"]
        for s in split["calibration_scenes"]
    }

    validation_tokens = {
        s["token"]
        for s in split["internal_validation_scenes"]
    }

    holdout_tokens = {
        s["token"]
        for s in split["final_evaluation_holdout"]
    }

    assert calibration_tokens.isdisjoint(validation_tokens)
    assert calibration_tokens.isdisjoint(holdout_tokens)
    assert validation_tokens.isdisjoint(holdout_tokens)

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(mono.DATAROOT),
        verbose=False,
    )

    calibration_samples = [
        s for s in nusc.sample
        if s["scene_token"] in calibration_tokens
    ]

    validation_samples = [
        s for s in nusc.sample
        if s["scene_token"] in validation_tokens
    ]

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in calibration_samples
    )

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in validation_samples
    )

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    model = mono.DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384],
        max_depth=80,
    )

    state_dict = torch.load(
        mono.CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state_dict)
    model = model.to(device).eval()

    print("=" * 82)
    print("TAIL-SAFE MONOTONIC CALIBRATION TEST")
    print("=" * 82)
    print("Device:", device)
    print("Final holdout scenes touched: 0")

    cal_true, cal_pred = mono.collect_pairs(
        nusc,
        calibration_samples,
        model,
        "CALIBRATION",
    )

    (
        x_knots,
        _,
        y_knots,
        _,
    ) = mono.fit_monotonic_mapping(
        cal_true,
        cal_pred,
    )

    val_true, val_raw = mono.collect_pairs(
        nusc,
        validation_samples,
        model,
        "INTERNAL VALIDATION",
    )

    val_clamped = mono.apply_mapping(
        val_raw,
        x_knots,
        y_knots,
    )

    val_tail_safe = apply_tail_safe_mapping(
        val_raw,
        x_knots,
        y_knots,
    )

    print()
    print("=" * 82)
    print("OVERALL INTERNAL VALIDATION")
    print("=" * 82)

    raw = print_metrics(
        "A. RAW",
        val_true,
        val_raw,
    )

    clamped = print_metrics(
        "B. MONOTONIC — CLAMPED TAILS",
        val_true,
        val_clamped,
    )

    safe = print_metrics(
        "C. MONOTONIC — TAIL SAFE",
        val_true,
        val_tail_safe,
    )

    print()
    print("=" * 82)
    print("TAIL-SAFE RESULT BY TRUE DEPTH")
    print("=" * 82)

    safe_bins = bin_metrics(
        val_true,
        val_tail_safe,
    )

    print()
    print(
        "Equal-bin macro MAE:",
        f"{np.mean(safe_bins):.3f} m",
    )

    result = {
        "final_holdout_scenes_touched": 0,
        "raw": raw,
        "clamped_monotonic": clamped,
        "tail_safe_monotonic": safe,
        "tail_safe_bin_mae_m": safe_bins,
        "tail_safe_macro_bin_mae_m": float(
            np.mean(safe_bins)
        ),
        "tail_rule": (
            "slope-1 extrapolation preserving endpoint offset"
        ),
    }

    outdir = (
        ROOT
        / "results"
        / "v2"
        / "phase2_metric_depth_monotonic"
    )

    outdir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output = (
        outdir
        / "monotonic_tail_safe_results.json"
    )

    with open(output, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("Saved:", output)
    print("FINAL HOLDOUT SCENES WERE NOT EVALUATED.")


if __name__ == "__main__":
    main()
