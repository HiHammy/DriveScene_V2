from pathlib import Path
import json
import sys

import numpy as np
import torch


ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "src" / "v2"))

import train_metric_depth_head_nuscenes as base


FROZEN_CHECKPOINT = (
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
    / "epoch1_range_balanced.pth"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_final_holdout"
)


def print_result(title, overall, bins):
    print()
    print(title)
    print("-" * 92)

    print(
        f"Comparisons:          "
        f"{overall['count']}"
    )

    print(
        f"MAE:                  "
        f"{overall['mae_m']:.3f} m"
    )

    print(
        f"Median AE:            "
        f"{overall['median_ae_m']:.3f} m"
    )

    print(
        f"RMSE:                 "
        f"{overall['rmse_m']:.3f} m"
    )

    print(
        f"Mean relative error:  "
        f"{100 * overall['mean_relative_error']:.2f}%"
    )

    print(
        f"Delta1:               "
        f"{100 * overall['delta1']:.2f}%"
    )

    print()
    print("Depth bins:")

    for row in bins:
        print(
            f"  "
            f"{row['min_depth_m']:>2.0f}-"
            f"{row['max_depth_m']:<2.0f} m:"
            f" n={row['count']:<7}"
            f" MAE={row['mae_m']:>7.3f} m"
            f" Median={row['median_ae_m']:>7.3f} m"
            f" D1={100 * row['delta1']:>6.2f}%"
        )


def macro_bin_mae(bins):
    return float(
        np.mean(
            [
                row["mae_m"]
                for row in bins
            ]
        )
    )


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not FROZEN_CHECKPOINT.exists():
        raise FileNotFoundError(
            FROZEN_CHECKPOINT
        )

    with open(base.SPLIT_PATH) as f:
        split = json.load(f)

    training_tokens = {
        s["token"]
        for s in split[
            "calibration_scenes"
        ]
    }

    validation_tokens = {
        s["token"]
        for s in split[
            "internal_validation_scenes"
        ]
    }

    holdout_scenes = split[
        "final_evaluation_holdout"
    ]

    holdout_tokens = {
        s["token"]
        for s in holdout_scenes
    }

    assert training_tokens.isdisjoint(
        holdout_tokens
    )

    assert validation_tokens.isdisjoint(
        holdout_tokens
    )

    nusc = base.NuScenes(
        version="v1.0-mini",
        dataroot=str(base.DATAROOT),
        verbose=False,
    )

    holdout_samples = [
        s for s in nusc.sample
        if s["scene_token"]
        in holdout_tokens
    ]

    assert not any(
        s["scene_token"] in training_tokens
        for s in holdout_samples
    )

    assert not any(
        s["scene_token"] in validation_tokens
        for s in holdout_samples
    )

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    if device != "cuda":
        raise RuntimeError(
            "CUDA expected for final evaluation."
        )

    print("=" * 92)
    print("PHASE 2 — FINAL UNTOUCHED METRIC-DEPTH HOLDOUT")
    print("=" * 92)

    print("Device:", device)

    print()
    print("FINAL HOLDOUT SCENES:")

    for scene in holdout_scenes:
        print(" ", scene["name"])

    print()
    print(
        "Holdout scene count:",
        len(holdout_tokens),
    )

    print(
        "Holdout CAM_FRONT frames:",
        len(holdout_samples),
    )

    print()
    print(
        "IMPORTANT: These scenes are now being "
        "opened for final evaluation."
    )

    print(
        "No model or hyperparameter changes "
        "may be made based on these results."
    )

    # ----------------------------------------------------------
    # A. RAW OFFICIAL VKITTI MODEL
    # ----------------------------------------------------------

    print()
    print("=" * 92)
    print("A. EVALUATING RAW VKITTI BASELINE")
    print("=" * 92)

    raw_model = base.make_model(
        device
    )

    raw_overall, raw_bins = base.evaluate(
        nusc,
        holdout_samples,
        raw_model,
        "RAW HOLDOUT",
    )

    print_result(
        "RAW VKITTI — FINAL HOLDOUT",
        raw_overall,
        raw_bins,
    )

    raw_macro = macro_bin_mae(
        raw_bins
    )

    del raw_model

    torch.cuda.empty_cache()

    # ----------------------------------------------------------
    # B. FROZEN DRIVESCENE MODEL
    # ----------------------------------------------------------

    print()
    print("=" * 92)
    print("B. EVALUATING FROZEN DRIVESCENE MODEL")
    print("=" * 92)

    adapted_model = base.make_model(
        device
    )

    state = torch.load(
        FROZEN_CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    adapted_model.load_state_dict(
        state
    )

    adapted_model = adapted_model.to(
        device
    ).eval()

    adapted_overall, adapted_bins = base.evaluate(
        nusc,
        holdout_samples,
        adapted_model,
        "FROZEN MODEL HOLDOUT",
    )

    print_result(
        "DRIVESCENE RANGE-BALANCED — FINAL HOLDOUT",
        adapted_overall,
        adapted_bins,
    )

    adapted_macro = macro_bin_mae(
        adapted_bins
    )

    # ----------------------------------------------------------
    # FIXED COMPARISON
    # ----------------------------------------------------------

    mae_change = (
        adapted_overall["mae_m"]
        - raw_overall["mae_m"]
    )

    mae_percent_change = (
        100.0
        * mae_change
        / raw_overall["mae_m"]
    )

    macro_change = (
        adapted_macro
        - raw_macro
    )

    macro_percent_change = (
        100.0
        * macro_change
        / raw_macro
    )

    print()
    print("=" * 92)
    print("FINAL HOLDOUT COMPARISON")
    print("=" * 92)

    print()
    print(
        "Raw overall MAE:          "
        f"{raw_overall['mae_m']:.3f} m"
    )

    print(
        "Adapted overall MAE:      "
        f"{adapted_overall['mae_m']:.3f} m"
    )

    print(
        "Overall MAE change:       "
        f"{mae_change:+.3f} m "
        f"({mae_percent_change:+.2f}%)"
    )

    print()
    print(
        "Raw macro-bin MAE:        "
        f"{raw_macro:.3f} m"
    )

    print(
        "Adapted macro-bin MAE:    "
        f"{adapted_macro:.3f} m"
    )

    print(
        "Macro-bin MAE change:     "
        f"{macro_change:+.3f} m "
        f"({macro_percent_change:+.2f}%)"
    )

    result = {
        "dataset": "nuScenes v1.0-mini",
        "evaluation_type": (
            "final previously untouched scene-level holdout"
        ),
        "holdout_scenes": [
            s["name"]
            for s in holdout_scenes
        ],
        "holdout_frame_count": len(
            holdout_samples
        ),
        "model_selection_frozen_before_evaluation": True,
        "raw_vkitti": {
            "overall": raw_overall,
            "depth_bins": raw_bins,
            "macro_bin_mae_m": raw_macro,
        },
        "frozen_drivescene_model": {
            "checkpoint": str(
                FROZEN_CHECKPOINT
            ),
            "architecture": (
                "Depth Anything V2 Metric ViT-S"
            ),
            "encoder": "frozen DINOv2",
            "adapted_component": "DPT depth head",
            "training_epochs": 1,
            "loss": (
                "100% equal-depth-bin SiLog"
            ),
            "overall": adapted_overall,
            "depth_bins": adapted_bins,
            "macro_bin_mae_m": adapted_macro,
        },
        "comparison": {
            "overall_mae_change_m": (
                mae_change
            ),
            "overall_mae_percent_change": (
                mae_percent_change
            ),
            "macro_bin_mae_change_m": (
                macro_change
            ),
            "macro_bin_mae_percent_change": (
                macro_percent_change
            ),
        },
        "post_holdout_tuning_allowed": False,
    }

    output = (
        OUTDIR
        / "final_holdout_results.json"
    )

    with open(output, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("=" * 92)
    print("FINAL HOLDOUT EVALUATION COMPLETE")
    print("=" * 92)

    print("Saved:", output)

    print()
    print(
        "THE FINAL HOLDOUT HAS NOW BEEN CONSUMED."
    )

    print(
        "These scenes must not be reused as "
        "a model-selection or tuning set."
    )


if __name__ == "__main__":
    main()
