#!/usr/bin/env python3
"""DriveScene CLRerNet pretrained subset/overfit trainer.

Key differences from the original integration subset trainer:
- Uses the official ImageNet-pretrained DLA-34 backbone by default.
- Keeps CULane-specific auxiliary segmentation loss disabled.
- Can deliberately select only training images with >= N encoded BDD lanes.
- Never accesses dev or sealed holdout.
- Uses AdamW at CLRerNet's official starting LR (6e-4 by default).
- Scheduler can be disabled for a clean tiny-set memorization diagnostic.

This is still a diagnostic/subset trainer, not the final 8k baseline recipe.
"""

import argparse
import csv
import math
import random
import time
from collections import defaultdict
from pathlib import Path

import torch

from clrernet_bdd_model import build_bdd_training_model
from smoke_test_clrernet_bdd import build_packed_sample


ROOT = Path(__file__).resolve().parents[2]
SPLIT_MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-train", type=int, default=8)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--lr", type=float, default=6e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="cuda")
    parser.add_argument(
        "--min-encoded-lanes",
        type=int,
        default=1,
        help="Only select train images with at least this many encoded lanes.",
    )
    parser.add_argument(
        "--scheduler",
        choices=["none", "cosine"],
        default="none",
        help="Use no LR scheduler for a clean overfit test, or cosine per step.",
    )
    parser.add_argument(
        "--no-pretrained",
        action="store_true",
        help="Disable ImageNet DLA-34 pretraining (debug only).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_pretrained_overfit8",
    )
    return parser.parse_args()


def load_training_rows(num_train, seed, min_encoded_lanes):
    with SPLIT_MANIFEST.open(newline="") as handle:
        candidates = [
            row
            for row in csv.DictReader(handle)
            if row["split"] == "train"
        ]

    rng = random.Random(seed)
    rng.shuffle(candidates)

    selected = []
    inspected = 0

    print(
        f"Selecting {num_train} training images with "
        f">= {min_encoded_lanes} encoded lane(s)..."
    )

    for row in candidates:
        packed, _, _ = build_packed_sample(row)
        inspected += 1

        if packed["drivescene_encoded_lane_count"] >= min_encoded_lanes:
            selected.append(row)

        if len(selected) == num_train:
            break

    if len(selected) != num_train:
        raise RuntimeError(
            f"Could only find {len(selected)} qualifying samples "
            f"after inspecting {inspected} training rows."
        )

    print(
        f"Selected {len(selected)} qualifying samples "
        f"after inspecting {inspected} rows."
    )
    return selected


def make_batch(rows):
    packed_items = []
    raw_candidates = 0
    non_monotonic = 0
    encoded = 0

    for row in rows:
        packed, raw_count, nonmono_count = build_packed_sample(row)
        packed_items.append(packed)
        raw_candidates += raw_count
        non_monotonic += nonmono_count
        encoded += packed["drivescene_encoded_lane_count"]

    raw_batch = {
        "inputs": [item["inputs"] for item in packed_items],
        "data_samples": [item["data_samples"] for item in packed_items],
    }

    return raw_batch, raw_candidates, non_monotonic, encoded


def main():
    args = parse_args()

    if args.device != "cuda":
        raise ValueError("This diagnostic trainer is intended for CUDA.")

    if not torch.cuda.is_available():
        raise RuntimeError(
            "CUDA requested but torch.cuda.is_available() is False."
        )

    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    rows = load_training_rows(
        args.num_train,
        args.seed,
        args.min_encoded_lanes,
    )

    steps_per_epoch = math.ceil(len(rows) / args.batch_size)
    total_steps = steps_per_epoch * args.epochs

    args.output_dir.mkdir(parents=True, exist_ok=True)
    history_path = args.output_dir / "training_history.csv"
    checkpoint_path = args.output_dir / "checkpoint_last.pt"
    selection_path = args.output_dir / "selected_training_samples.csv"

    with selection_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    device = torch.device(args.device)
    use_pretrained = not args.no_pretrained

    print("=" * 76)
    print("DriveScene CLRerNet pretrained BDD diagnostic training")
    print("=" * 76)
    print("Device:", torch.cuda.get_device_name(0))
    print("Train samples:", len(rows))
    print("Minimum encoded lanes/image:", args.min_encoded_lanes)
    print("Epochs:", args.epochs)
    print("Batch size:", args.batch_size)
    print("Steps/epoch:", steps_per_epoch)
    print("Total optimizer steps:", total_steps)
    print("Learning rate:", args.lr)
    print("Scheduler:", args.scheduler)
    print("ImageNet-pretrained DLA-34:", use_pretrained)
    print("CULane auxiliary segmentation loss: DISABLED")
    print("Manifest:", SPLIT_MANIFEST)
    print("Output:", args.output_dir)
    print("Dev access: NONE")
    print("Sealed holdout access: NONE")
    print()

    print("Building CLRerNet...")
    if use_pretrained:
        print(
            "First run may download the official DLA-34 ImageNet weights "
            "into the PyTorch cache."
        )

    model = build_bdd_training_model(
        device,
        pretrained=use_pretrained,
    )

    trainable = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )
    print("Trainable parameters:", f"{trainable:,}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)

    scheduler = None
    if args.scheduler == "cosine":
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer,
            T_max=max(total_steps, 1),
            eta_min=0.0,
        )

    fieldnames = [
        "epoch",
        "samples",
        "steps",
        "avg_loss",
        "avg_loss_cls",
        "avg_loss_reg_xytl",
        "avg_loss_iou",
        "raw_lane_candidates",
        "non_monotonic_skipped",
        "encoded_lanes",
        "epoch_seconds",
        "samples_per_second",
        "max_vram_gb",
        "ending_lr",
    ]

    with history_path.open("w", newline="") as history_file:
        writer = csv.DictWriter(history_file, fieldnames=fieldnames)
        writer.writeheader()

        global_step = 0

        for epoch in range(1, args.epochs + 1):
            model.train()
            torch.cuda.reset_peak_memory_stats()

            epoch_start = time.perf_counter()
            sums = defaultdict(float)
            epoch_raw = 0
            epoch_nonmono = 0
            epoch_encoded = 0
            seen = 0

            for start in range(0, len(rows), args.batch_size):
                batch_rows = rows[start : start + args.batch_size]

                (
                    raw_batch,
                    raw_candidates,
                    non_monotonic,
                    encoded,
                ) = make_batch(batch_rows)

                batch = model.data_preprocessor(
                    raw_batch,
                    training=True,
                )

                optimizer.zero_grad(set_to_none=True)

                losses = model(**batch, mode="loss")
                total_loss, log_vars = model.parse_losses(losses)

                if not torch.isfinite(total_loss):
                    raise RuntimeError(
                        f"Non-finite total loss at epoch {epoch}, "
                        f"global step {global_step + 1}."
                    )

                total_loss.backward()
                optimizer.step()

                if scheduler is not None:
                    scheduler.step()

                global_step += 1
                seen += len(batch_rows)
                epoch_raw += raw_candidates
                epoch_nonmono += non_monotonic
                epoch_encoded += encoded

                for name, value in log_vars.items():
                    sums[name] += float(value.detach().cpu())

                if (
                    global_step == 1
                    or global_step % 10 == 0
                    or seen == len(rows)
                ):
                    current_loss = float(total_loss.detach().cpu())
                    current_lr = optimizer.param_groups[0]["lr"]
                    vram_gb = (
                        torch.cuda.max_memory_allocated() / (1024**3)
                    )

                    print(
                        f"epoch {epoch}/{args.epochs}  "
                        f"samples {seen}/{len(rows)}  "
                        f"step {global_step}/{total_steps}  "
                        f"loss {current_loss:.4f}  "
                        f"lr {current_lr:.6g}  "
                        f"maxVRAM {vram_gb:.2f} GB",
                        flush=True,
                    )

            torch.cuda.synchronize()
            epoch_seconds = time.perf_counter() - epoch_start
            n_steps = math.ceil(len(rows) / args.batch_size)
            samples_per_second = len(rows) / epoch_seconds
            max_vram_gb = (
                torch.cuda.max_memory_allocated() / (1024**3)
            )

            row = {
                "epoch": epoch,
                "samples": len(rows),
                "steps": n_steps,
                "avg_loss": sums["loss"] / n_steps,
                "avg_loss_cls": sums["loss_cls"] / n_steps,
                "avg_loss_reg_xytl": sums["loss_reg_xytl"] / n_steps,
                "avg_loss_iou": sums["loss_iou"] / n_steps,
                "raw_lane_candidates": epoch_raw,
                "non_monotonic_skipped": epoch_nonmono,
                "encoded_lanes": epoch_encoded,
                "epoch_seconds": epoch_seconds,
                "samples_per_second": samples_per_second,
                "max_vram_gb": max_vram_gb,
                "ending_lr": optimizer.param_groups[0]["lr"],
            }
            writer.writerow(row)
            history_file.flush()

            print()
            print(f"Epoch {epoch} complete")
            print(f"  avg loss:        {row['avg_loss']:.6f}")
            print(f"  avg cls:         {row['avg_loss_cls']:.6f}")
            print(f"  avg reg_xytl:    {row['avg_loss_reg_xytl']:.6f}")
            print(f"  avg lane IoU:    {row['avg_loss_iou']:.6f}")
            print(f"  encoded lanes:   {epoch_encoded}")
            print(f"  skipped nonmono: {epoch_nonmono}")
            print(f"  epoch time:      {epoch_seconds:.1f} s")
            print(
                f"  throughput:      {samples_per_second:.2f} samples/s"
            )
            print(f"  peak VRAM:       {max_vram_gb:.2f} GB")
            print()

            torch.save(
                {
                    "epoch": epoch,
                    "global_step": global_step,
                    "model": model.state_dict(),
                    "optimizer": optimizer.state_dict(),
                    "scheduler": (
                        scheduler.state_dict()
                        if scheduler is not None
                        else None
                    ),
                    "args": vars(args),
                    "selected_sample_ids": [
                        row["sample_id"] for row in rows
                    ],
                },
                checkpoint_path,
            )

    print("=" * 76)
    print("PRETRAINED DIAGNOSTIC TRAINING COMPLETE")
    print("=" * 76)
    print("Selection:", selection_path)
    print("History:", history_path)
    print("Checkpoint:", checkpoint_path)


if __name__ == "__main__":
    main()
