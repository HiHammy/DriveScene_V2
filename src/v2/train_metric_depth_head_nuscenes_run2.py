from pathlib import Path
import copy
import json
import random
import sys
import time

import torch

ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(ROOT / "src" / "v2"))

import train_metric_depth_head_nuscenes as base


OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
)

MODEL_OUTDIR = (
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
)

EPOCHS = 3


def purely_balanced_silog(pred, target):
    """
    Equal contribution from each available true-depth bin.

    Unlike Run 1, there is NO global point-weighted SiLog term.
    """

    bin_losses = []

    for low, high in base.DEPTH_BINS:
        mask = (
            (target >= low)
            & (target < high)
        )

        if int(mask.sum()) < 10:
            continue

        bin_losses.append(
            base.silog_values(
                pred[mask],
                target[mask],
            )
        )

    if not bin_losses:
        return base.silog_values(
            pred,
            target,
        )

    return torch.stack(
        bin_losses
    ).mean()


def train_epoch(
    nusc,
    samples,
    model,
    optimizer,
    epoch,
    total_steps,
    completed_steps,
):
    model.depth_head.train()
    model.pretrained.eval()

    shuffled = list(samples)

    rng = random.Random(
        base.SEED + epoch
    )

    rng.shuffle(shuffled)

    running_loss = 0.0
    epoch_start = time.time()

    for index, sample in enumerate(
        shuffled,
        start=1,
    ):
        optimizer.zero_grad(
            set_to_none=True
        )

        image, xs, ys, true_z = (
            base.prepare_sample(
                nusc,
                sample,
            )
        )

        pred_map = (
            base.predict_original_resolution(
                model,
                image,
            )
        )

        x_tensor = torch.from_numpy(
            xs
        ).to(pred_map.device)

        y_tensor = torch.from_numpy(
            ys
        ).to(pred_map.device)

        target = torch.from_numpy(
            true_z
        ).to(
            device=pred_map.device,
            dtype=pred_map.dtype,
        )

        pred = pred_map[
            y_tensor,
            x_tensor,
        ]

        loss = purely_balanced_silog(
            pred,
            target,
        )

        if not torch.isfinite(loss):
            raise RuntimeError(
                f"Non-finite loss at epoch "
                f"{epoch}, frame {index}"
            )

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            model.depth_head.parameters(),
            max_norm=1.0,
        )

        optimizer.step()

        completed_steps += 1

        progress = (
            completed_steps
            / total_steps
        )

        lr = base.HEAD_LR * (
            1.0 - progress
        ) ** 0.9

        for group in optimizer.param_groups:
            group["lr"] = lr

        running_loss += float(
            loss.item()
        )

        if (
            index == 1
            or index % base.LOG_EVERY == 0
            or index == len(shuffled)
        ):
            elapsed = (
                time.time()
                - epoch_start
            )

            print(
                f"  Epoch {epoch}: "
                f"{index}/{len(shuffled)} frames "
                f"| balanced_silog="
                f"{running_loss/index:.4f} "
                f"| lr={lr:.7f} "
                f"| elapsed="
                f"{elapsed/60:.1f} min"
            )

    return {
        "balanced_silog": (
            running_loss
            / len(shuffled)
        ),
        "completed_steps": (
            completed_steps
        ),
        "runtime_seconds": (
            time.time()
            - epoch_start
        ),
    }


def main():
    random.seed(base.SEED)
    torch.manual_seed(base.SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(
            base.SEED
        )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    MODEL_OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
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

    holdout_tokens = {
        s["token"]
        for s in split[
            "final_evaluation_holdout"
        ]
    }

    assert training_tokens.isdisjoint(
        validation_tokens
    )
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

    training_samples = [
        s for s in nusc.sample
        if s["scene_token"]
        in training_tokens
    ]

    validation_samples = [
        s for s in nusc.sample
        if s["scene_token"]
        in validation_tokens
    ]

    assert not any(
        s["scene_token"] in holdout_tokens
        for s in training_samples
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

    if device != "cuda":
        raise RuntimeError(
            "CUDA required for this run."
        )

    # IMPORTANT:
    # This starts from the ORIGINAL VKITTI checkpoint,
    # not the Run-1 fine-tuned checkpoint.
    model = base.make_model(
        device
    )

    trainable_params = [
        p for p in model.parameters()
        if p.requires_grad
    ]

    optimizer = torch.optim.AdamW(
        trainable_params,
        lr=base.HEAD_LR,
        betas=(0.9, 0.999),
        weight_decay=base.WEIGHT_DECAY,
    )

    print("=" * 88)
    print("PHASE 2 — HEAD-ONLY FINE-TUNING RUN 2")
    print("=" * 88)

    print("Device:", device)
    print(
        "Training frames:",
        len(training_samples),
    )
    print(
        "Validation frames:",
        len(validation_samples),
    )
    print(
        "Final holdout scenes touched: 0"
    )

    print()
    print(
        "Starting checkpoint: "
        "OFFICIAL VKITTI ViT-S"
    )
    print("Encoder: FROZEN")
    print("Depth head: TRAINABLE")
    print(
        "Run-2 loss: "
        "100% equal-depth-bin SiLog"
    )
    print(
        "Change from Run 1: "
        "global point-weighted SiLog removed"
    )

    print()
    print("=" * 88)
    print("BASELINE REPRODUCTION")
    print("=" * 88)

    baseline_overall, baseline_bins = (
        base.evaluate(
            nusc,
            validation_samples,
            model,
            "BASELINE VALIDATION",
        )
    )

    base.print_validation(
        "RAW VKITTI CHECKPOINT",
        baseline_overall,
        baseline_bins,
    )

    difference = abs(
        baseline_overall["mae_m"]
        - base.RAW_VALIDATION_MAE_EXPECTED
    )

    if (
        difference
        > base.BASELINE_TOLERANCE_M
    ):
        raise RuntimeError(
            "Baseline reproduction failed. "
            "Run 2 aborted."
        )

    print()
    print(
        "BASELINE REPRODUCTION: PASS"
    )

    history = {
        "configuration": {
            "experiment": (
                "head-only Run 2"
            ),
            "starting_checkpoint": (
                "official VKITTI metric ViT-S"
            ),
            "epochs": EPOCHS,
            "head_lr": base.HEAD_LR,
            "encoder_frozen": True,
            "loss": (
                "100% per-frame "
                "equal-depth-bin SiLog"
            ),
            "final_holdout_scenes_touched": 0,
        },
        "baseline": {
            "overall": baseline_overall,
            "depth_bins": baseline_bins,
        },
        "epochs": [],
    }

    best_mae = float("inf")
    best_epoch = None

    total_steps = (
        EPOCHS
        * len(training_samples)
    )

    completed_steps = 0
    overall_start = time.time()

    for epoch in range(
        1,
        EPOCHS + 1,
    ):
        print()
        print("=" * 88)
        print(
            f"TRAINING EPOCH "
            f"{epoch}/{EPOCHS}"
        )
        print("=" * 88)

        stats = train_epoch(
            nusc,
            training_samples,
            model,
            optimizer,
            epoch,
            total_steps,
            completed_steps,
        )

        completed_steps = stats[
            "completed_steps"
        ]

        print()
        print(
            f"Epoch {epoch} "
            f"balanced SiLog: "
            f"{stats['balanced_silog']:.4f}"
        )

        print()
        print(
            f"Validating epoch {epoch}..."
        )

        overall, bins = base.evaluate(
            nusc,
            validation_samples,
            model,
            f"EPOCH {epoch} VALIDATION",
        )

        base.print_validation(
            f"EPOCH {epoch} "
            f"INTERNAL VALIDATION",
            overall,
            bins,
        )

        history["epochs"].append(
            {
                "epoch": epoch,
                "training": {
                    "balanced_silog": (
                        stats[
                            "balanced_silog"
                        ]
                    ),
                    "runtime_seconds": (
                        stats[
                            "runtime_seconds"
                        ]
                    ),
                },
                "validation": {
                    "overall": overall,
                    "depth_bins": bins,
                },
            }
        )

        if overall["mae_m"] < best_mae:
            best_mae = (
                overall["mae_m"]
            )
            best_epoch = epoch

            torch.save(
                model.state_dict(),
                MODEL_OUTDIR
                / "best_run2.pth",
            )

            print()
            print(
                "NEW RUN-2 BEST: "
                f"epoch {epoch}, "
                f"MAE={best_mae:.3f} m"
            )

        with open(
            OUTDIR
            / "training_history.json",
            "w",
        ) as f:
            json.dump(
                history,
                f,
                indent=2,
            )

    history["best_epoch"] = best_epoch
    history[
        "best_validation_mae_m"
    ] = best_mae

    history["runtime_seconds"] = (
        time.time()
        - overall_start
    )

    with open(
        OUTDIR
        / "training_history.json",
        "w",
    ) as f:
        json.dump(
            history,
            f,
            indent=2,
        )

    print()
    print("=" * 88)
    print("RUN 2 COMPLETE")
    print("=" * 88)

    print(
        "Raw baseline MAE:       "
        f"{baseline_overall['mae_m']:.3f} m"
    )

    print(
        "Run-1 best MAE:         "
        "3.312 m"
    )

    print(
        "Run-2 best MAE:         "
        f"{best_mae:.3f} m"
    )

    print(
        "Run-2 best epoch:       "
        f"{best_epoch}"
    )

    print(
        "Total Run-2 runtime:    "
        f"{history['runtime_seconds']/60:.2f} min"
    )

    print()
    print(
        "Saved:",
        OUTDIR
        / "training_history.json",
    )

    print(
        "Saved model:",
        MODEL_OUTDIR
        / "best_run2.pth",
    )

    print()
    print(
        "FINAL HOLDOUT SCENES "
        "WERE NOT EVALUATED."
    )


if __name__ == "__main__":
    main()
