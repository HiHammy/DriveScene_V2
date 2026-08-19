#!/usr/bin/env python3
"""First real multi-image DriveScene CLRerNet training run on BDD100K.

Purpose:
- Use the frozen V2 training split only.
- Reuse the already validated BDD -> linear CLRerNet target adapter.
- Train on a deterministic subset for multiple epochs.
- Exercise batching, repeated optimization, checkpointing, timing, and VRAM.
- Keep the sealed holdout untouched.

This is an integration/profiling run, not the final CLRerNet baseline:
the imported smoke-test model builder intentionally disables external
backbone pretraining and the CULane-specific auxiliary segmentation loss.
"""

import argparse
import csv
import math
import random
import time
from collections import defaultdict
from pathlib import Path

import torch

from smoke_test_clrernet_bdd import build_model, build_packed_sample


ROOT = Path(__file__).resolve().parents[2]
SPLIT_MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--num-train", type=int, default=256)
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--lr", type=float, default=6e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--device", default="cuda")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "results/v2/clrernet_subset_256",
    )
    return parser.parse_args()


def load_training_rows(num_train, seed):
    with SPLIT_MANIFEST.open(newline="") as handle:
        rows = [
            row
            for row in csv.DictReader(handle)
            if row["split"] == "train"
        ]

    if num_train > len(rows):
        raise ValueError(
            f"Requested {num_train} training samples, "
            f"but only {len(rows)} are available."
        )

    rng = random.Random(seed)
    rng.shuffle(rows)
    return rows[:num_train]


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
        raise ValueError("This first subset trainer is intended for CUDA.")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but torch.cuda.is_available() is False.")

    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    rows = load_training_rows(args.num_train, args.seed)
    steps_per_epoch = math.ceil(len(rows) / args.batch_size)
    total_steps = steps_per_epoch * args.epochs

    args.output_dir.mkdir(parents=True, exist_ok=True)
    history_path = args.output_dir / "training_history.csv"
    checkpoint_path = args.output_dir / "checkpoint_last.pt"

    device = torch.device(args.device)

    print("=" * 76)
    print("DriveScene CLRerNet BDD multi-image subset training")
    print("=" * 76)
    print("Device:", torch.cuda.get_device_name(0))
    print("Train samples:", len(rows))
    print("Epochs:", args.epochs)
    print("Batch size:", args.batch_size)
    print("Steps/epoch:", steps_per_epoch)
    print("Total optimizer steps:", total_steps)
    print("Learning rate:", args.lr)
    print("Manifest:", SPLIT_MANIFEST)
    print("Output:", args.output_dir)
    print("Sealed holdout access: NONE")
    print()
    print(
        "NOTE: This integration/profiling run reuses the smoke-test model "
        "builder (no external backbone pretraining; CULane auxiliary "
        "segmentation loss disabled)."
    )
    print()

    print("Building CLRerNet...")
    model = build_model(device)

    trainable = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )
    print("Trainable parameters:", f"{trainable:,}")

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)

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
                    vram_gb = torch.cuda.max_memory_allocated() / (1024**3)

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
            max_vram_gb = torch.cuda.max_memory_allocated() / (1024**3)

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
            print(f"  throughput:      {samples_per_second:.2f} samples/s")
            print(f"  peak VRAM:       {max_vram_gb:.2f} GB")
            print()

            torch.save(
                {
                    "epoch": epoch,
                    "global_step": global_step,
                    "model": model.state_dict(),
                    "optimizer": optimizer.state_dict(),
                    "scheduler": scheduler.state_dict(),
                    "args": vars(args),
                },
                checkpoint_path,
            )

    print("=" * 76)
    print("SUBSET TRAINING COMPLETE")
    print("=" * 76)
    print("History:", history_path)
    print("Checkpoint:", checkpoint_path)


if __name__ == "__main__":
    main()
