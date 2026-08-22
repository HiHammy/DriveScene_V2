from pathlib import Path
import json
import random
import sys

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "src" / "v2"))

import train_metric_depth_head_nuscenes as base
import train_metric_depth_head_nuscenes_run2 as run2


MODEL_OUTDIR = (
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
)

RESULT_OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
)


def main():
    random.seed(base.SEED)
    np.random.seed(base.SEED)
    torch.manual_seed(base.SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(base.SEED)

    with open(base.SPLIT_PATH) as f:
        split = json.load(f)

    training_tokens = {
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

    assert training_tokens.isdisjoint(validation_tokens)
    assert training_tokens.isdisjoint(holdout_tokens)
    assert validation_tokens.isdisjoint(holdout_tokens)

    nusc = base.NuScenes(
        version="v1.0-mini",
        dataroot=str(base.DATAROOT),
        verbose=False,
    )

    training_samples = [
        s for s in nusc.sample
        if s["scene_token"] in training_tokens
    ]

    validation_samples = [
        s for s in nusc.sample
        if s["scene_token"] in validation_tokens
    ]

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in training_samples
    )

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in validation_samples
    )

    device = "cuda" if torch.cuda.is_available() else "cpu"

    if device != "cuda":
        raise RuntimeError("CUDA required.")

    # Start again from original official VKITTI checkpoint.
    model = base.make_model(device)

    optimizer = torch.optim.AdamW(
        [
            p for p in model.parameters()
            if p.requires_grad
        ],
        lr=base.HEAD_LR,
        betas=(0.9, 0.999),
        weight_decay=base.WEIGHT_DECAY,
    )

    print("=" * 88)
    print("REPRODUCE RUN-2 EPOCH-1 RANGE-BALANCED CHECKPOINT")
    print("=" * 88)
    print("Starting checkpoint: OFFICIAL VKITTI")
    print("Encoder: FROZEN")
    print("Depth head: TRAINABLE")
    print("Loss: 100% equal-depth-bin SiLog")
    print("Training frames:", len(training_samples))
    print("Validation frames:", len(validation_samples))
    print("Final holdout scenes touched: 0")

    # IMPORTANT:
    # Use the same 3-epoch LR schedule denominator as original Run 2,
    # even though we stop after epoch 1. This reproduces epoch 1.
    total_steps = 3 * len(training_samples)

    stats = run2.train_epoch(
        nusc,
        training_samples,
        model,
        optimizer,
        epoch=1,
        total_steps=total_steps,
        completed_steps=0,
    )

    print()
    print(
        "Epoch-1 balanced SiLog:",
        f"{stats['balanced_silog']:.4f}",
    )

    overall, bins = base.evaluate(
        nusc,
        validation_samples,
        model,
        "EPOCH-1 REPRODUCTION VALIDATION",
    )

    base.print_validation(
        "REPRODUCED RUN-2 EPOCH 1",
        overall,
        bins,
    )

    MODEL_OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    RESULT_OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    checkpoint_path = (
        MODEL_OUTDIR
        / "epoch1_range_balanced.pth"
    )

    torch.save(
        model.state_dict(),
        checkpoint_path,
    )

    macro_bin_mae = float(
        np.mean(
            [
                row["mae_m"]
                for row in bins
            ]
        )
    )

    result = {
        "checkpoint": str(checkpoint_path),
        "starting_checkpoint": "official VKITTI metric ViT-S",
        "encoder_frozen": True,
        "loss": "100% equal-depth-bin SiLog",
        "epochs_trained": 1,
        "overall": overall,
        "depth_bins": bins,
        "macro_depth_bin_mae_m": macro_bin_mae,
        "final_holdout_scenes_touched": 0,
    }

    result_path = (
        RESULT_OUTDIR
        / "epoch1_range_balanced_results.json"
    )

    with open(result_path, "w") as f:
        json.dump(
            result,
            f,
            indent=2,
        )

    print()
    print("=" * 88)
    print("CHECKPOINT PRESERVED")
    print("=" * 88)
    print("Overall MAE:", f"{overall['mae_m']:.3f} m")
    print("Macro-bin MAE:", f"{macro_bin_mae:.3f} m")
    print("Saved model:", checkpoint_path)
    print("Saved results:", result_path)
    print()
    print("FINAL HOLDOUT SCENES WERE NOT EVALUATED.")


if __name__ == "__main__":
    main()
