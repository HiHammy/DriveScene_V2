from pathlib import Path
import copy
import json
import random
import sys
import time

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from nuscenes.nuscenes import NuScenes


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

METRIC_REPO = (
    ROOT
    / "third_party"
    / "Depth-Anything-V2"
    / "metric_depth"
)

CHECKPOINT = (
    METRIC_REPO
    / "checkpoints"
    / "depth_anything_v2_metric_vkitti_vits.pth"
)

SPLIT_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_metric_calibration_split.json"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_head_finetune"
)

MODEL_OUTDIR = (
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune"
)

INPUT_SIZE = 518
MAX_DEPTH = 80.0

EPOCHS = 3
HEAD_LR = 5e-5
WEIGHT_DECAY = 0.01

GLOBAL_LOSS_WEIGHT = 0.5
BALANCED_LOSS_WEIGHT = 0.5

RAW_VALIDATION_MAE_EXPECTED = 6.015
BASELINE_TOLERANCE_M = 0.05

LOG_EVERY = 50
SEED = 42

DEPTH_BINS = [
    (1.0, 10.0),
    (10.0, 20.0),
    (20.0, 40.0),
    (40.0, 60.0),
    (60.0, 80.0),
]

sys.path.insert(0, str(ROOT / "src" / "v2"))
sys.path.insert(0, str(METRIC_REPO))

from evaluate_metric_depth_development_lidar import (
    project_lidar_to_camera,
    calculate_metrics,
)

from depth_anything_v2.dpt import DepthAnythingV2


def silog_values(pred, target, lambd=0.5):
    pred = torch.clamp(pred, min=1e-4)
    target = torch.clamp(target, min=1e-4)

    diff_log = torch.log(target) - torch.log(pred)

    variance_term = (
        torch.pow(diff_log, 2).mean()
        - lambd * torch.pow(diff_log.mean(), 2)
    )

    return torch.sqrt(
        torch.clamp(
            variance_term,
            min=1e-12,
        )
    )


def depth_balanced_silog(pred, target):
    """
    Preserve the official SiLog objective while preventing the
    extremely common near-range LiDAR points from completely
    dominating the training signal.
    """
    global_loss = silog_values(
        pred,
        target,
    )

    bin_losses = []

    for low, high in DEPTH_BINS:
        mask = (
            (target >= low)
            & (target < high)
        )

        # Avoid allowing a tiny handful of points to dominate a frame.
        if int(mask.sum()) < 10:
            continue

        bin_losses.append(
            silog_values(
                pred[mask],
                target[mask],
            )
        )

    if bin_losses:
        balanced_loss = torch.stack(
            bin_losses
        ).mean()
    else:
        balanced_loss = global_loss

    total = (
        GLOBAL_LOSS_WEIGHT * global_loss
        + BALANCED_LOSS_WEIGHT * balanced_loss
    )

    return total, global_loss, balanced_loss


def make_model(device):
    model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[48, 96, 192, 384],
        max_depth=MAX_DEPTH,
    )

    state = torch.load(
        CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    model.load_state_dict(state)

    # Run 1: protect the useful pretrained visual representation.
    for param in model.pretrained.parameters():
        param.requires_grad = False

    for param in model.depth_head.parameters():
        param.requires_grad = True

    model = model.to(device)

    return model


def prepare_sample(nusc, sample):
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

    image_path = DATAROOT / cam_data["filename"]

    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(image_path)

    lidar_depth = project_lidar_to_camera(
        nusc,
        sample,
        image.shape,
        K,
    )

    if not lidar_depth:
        raise RuntimeError(
            f"No projected LiDAR for {sample['token']}"
        )

    xs = []
    ys = []
    zs = []

    for (x, y), z in lidar_depth.items():
        xs.append(x)
        ys.append(y)
        zs.append(z)

    return (
        image,
        np.asarray(xs, dtype=np.int64),
        np.asarray(ys, dtype=np.int64),
        np.asarray(zs, dtype=np.float32),
    )


def predict_original_resolution(
    model,
    image,
):
    image_tensor, (h, w) = model.image2tensor(
        image,
        INPUT_SIZE,
    )

    pred = model(image_tensor)

    pred = F.interpolate(
        pred[:, None],
        size=(h, w),
        mode="bilinear",
        align_corners=True,
    )[0, 0]

    return pred


@torch.no_grad()
def evaluate(
    nusc,
    samples,
    model,
    label,
):
    model.eval()

    # Keep frozen encoder deterministic.
    model.pretrained.eval()

    all_true = []
    all_pred = []

    total = len(samples)

    for index, sample in enumerate(
        samples,
        start=1,
    ):
        image, xs, ys, true_z = prepare_sample(
            nusc,
            sample,
        )

        pred_map = predict_original_resolution(
            model,
            image,
        )

        x_tensor = torch.from_numpy(xs).to(
            pred_map.device
        )

        y_tensor = torch.from_numpy(ys).to(
            pred_map.device
        )

        pred_z = pred_map[
            y_tensor,
            x_tensor,
        ]

        pred_np = pred_z.detach().cpu().numpy()

        valid = (
            np.isfinite(pred_np)
            & (pred_np > 0)
        )

        all_true.extend(
            true_z[valid].tolist()
        )

        all_pred.extend(
            pred_np[valid].tolist()
        )

        if (
            index == 1
            or index % 50 == 0
            or index == total
        ):
            print(
                f"  {label}: "
                f"{index}/{total} frames"
            )

    true_depth = np.asarray(
        all_true,
        dtype=np.float64,
    )

    pred_depth = np.asarray(
        all_pred,
        dtype=np.float64,
    )

    overall = calculate_metrics(
        true_depth,
        pred_depth,
    )

    bins = []

    for low, high in DEPTH_BINS:
        mask = (
            (true_depth >= low)
            & (true_depth < high)
        )

        metrics = calculate_metrics(
            true_depth[mask],
            pred_depth[mask],
        )

        bins.append(
            {
                "min_depth_m": low,
                "max_depth_m": high,
                **metrics,
            }
        )

    return overall, bins


def print_validation(
    title,
    overall,
    bins,
):
    print()
    print(title)
    print("-" * 88)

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

    # Encoder weights and behavior remain frozen.
    model.pretrained.eval()

    shuffled = list(samples)

    rng = random.Random(
        SEED + epoch
    )

    rng.shuffle(shuffled)

    running_total = 0.0
    running_global = 0.0
    running_balanced = 0.0

    epoch_start = time.time()

    for index, sample in enumerate(
        shuffled,
        start=1,
    ):
        optimizer.zero_grad(
            set_to_none=True
        )

        image, xs, ys, true_z = prepare_sample(
            nusc,
            sample,
        )

        pred_map = predict_original_resolution(
            model,
            image,
        )

        x_tensor = torch.from_numpy(xs).to(
            pred_map.device
        )

        y_tensor = torch.from_numpy(ys).to(
            pred_map.device
        )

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

        loss, global_loss, balanced_loss = (
            depth_balanced_silog(
                pred,
                target,
            )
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

        # Official-style polynomial LR decay.
        progress = (
            completed_steps
            / total_steps
        )

        lr = HEAD_LR * (
            1.0 - progress
        ) ** 0.9

        for group in optimizer.param_groups:
            group["lr"] = lr

        running_total += float(
            loss.item()
        )

        running_global += float(
            global_loss.item()
        )

        running_balanced += float(
            balanced_loss.item()
        )

        if (
            index == 1
            or index % LOG_EVERY == 0
            or index == len(shuffled)
        ):
            elapsed = time.time() - epoch_start

            print(
                f"  Epoch {epoch}: "
                f"{index}/{len(shuffled)} frames "
                f"| loss={running_total/index:.4f} "
                f"| lr={lr:.7f} "
                f"| elapsed={elapsed/60:.1f} min"
            )

    count = len(shuffled)

    return {
        "total_loss": (
            running_total / count
        ),
        "global_silog": (
            running_global / count
        ),
        "balanced_silog": (
            running_balanced / count
        ),
        "completed_steps": completed_steps,
        "runtime_seconds": (
            time.time() - epoch_start
        ),
    }


def main():
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(SEED)

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    MODEL_OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

    training_tokens = {
        s["token"]
        for s in split["calibration_scenes"]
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

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    training_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"]
        in training_tokens
    ]

    validation_samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"]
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
            "This bounded fine-tuning run "
            "is intended for CUDA."
        )

    model = make_model(device)

    trainable_params = [
        p
        for p in model.parameters()
        if p.requires_grad
    ]

    trainable_count = sum(
        p.numel()
        for p in trainable_params
    )

    frozen_count = sum(
        p.numel()
        for p in model.parameters()
        if not p.requires_grad
    )

    optimizer = torch.optim.AdamW(
        trainable_params,
        lr=HEAD_LR,
        betas=(0.9, 0.999),
        weight_decay=WEIGHT_DECAY,
    )

    print("=" * 88)
    print("PHASE 2 — HEAD-ONLY METRIC DEPTH FINE-TUNING")
    print("=" * 88)

    print("Device:", device)

    print(
        "Training scenes:",
        len(training_tokens),
    )

    print(
        "Training frames:",
        len(training_samples),
    )

    print(
        "Internal-validation scenes:",
        len(validation_tokens),
    )

    print(
        "Validation frames:",
        len(validation_samples),
    )

    print("Final holdout scenes touched: 0")

    print()
    print(
        f"Trainable parameters: "
        f"{trainable_count:,}"
    )

    print(
        f"Frozen parameters:    "
        f"{frozen_count:,}"
    )

    print()
    print("Encoder: FROZEN")
    print("Depth head: TRAINABLE")
    print(
        "Loss: 0.5 official SiLog "
        "+ 0.5 depth-bin-balanced SiLog"
    )

    print(
        f"Epochs: {EPOCHS}"
    )

    print(
        f"Initial head LR: {HEAD_LR}"
    )

    # ------------------------------------------------------
    # Mandatory evaluator consistency check BEFORE training.
    # ------------------------------------------------------

    print()
    print("=" * 88)
    print("PRE-TRAINING VALIDATION CONSISTENCY CHECK")
    print("=" * 88)

    baseline_overall, baseline_bins = evaluate(
        nusc,
        validation_samples,
        model,
        "BASELINE VALIDATION",
    )

    print_validation(
        "RAW VKITTI CHECKPOINT",
        baseline_overall,
        baseline_bins,
    )

    difference = abs(
        baseline_overall["mae_m"]
        - RAW_VALIDATION_MAE_EXPECTED
    )

    print()
    print(
        "Expected previous MAE:",
        f"{RAW_VALIDATION_MAE_EXPECTED:.3f} m",
    )

    print(
        "Current script MAE:",
        f"{baseline_overall['mae_m']:.3f} m",
    )

    print(
        "Absolute difference:",
        f"{difference:.3f} m",
    )

    if difference > BASELINE_TOLERANCE_M:
        raise RuntimeError(
            "Baseline reproduction failed. "
            "Training aborted before any weights "
            "were modified."
        )

    print()
    print(
        "BASELINE REPRODUCTION: PASS"
    )

    history = {
        "configuration": {
            "epochs": EPOCHS,
            "head_lr": HEAD_LR,
            "weight_decay": WEIGHT_DECAY,
            "global_loss_weight": (
                GLOBAL_LOSS_WEIGHT
            ),
            "balanced_loss_weight": (
                BALANCED_LOSS_WEIGHT
            ),
            "encoder_frozen": True,
            "final_holdout_scenes_touched": 0,
        },
        "baseline": {
            "overall": baseline_overall,
            "depth_bins": baseline_bins,
        },
        "epochs": [],
    }

    best_mae = baseline_overall["mae_m"]
    best_epoch = 0
    best_state = copy.deepcopy(
        model.state_dict()
    )

    total_steps = (
        EPOCHS
        * len(training_samples)
    )

    completed_steps = 0

    overall_start = time.time()

    for epoch in range(1, EPOCHS + 1):
        print()
        print("=" * 88)
        print(
            f"TRAINING EPOCH {epoch}/{EPOCHS}"
        )
        print("=" * 88)

        train_stats = train_epoch(
            nusc,
            training_samples,
            model,
            optimizer,
            epoch,
            total_steps,
            completed_steps,
        )

        completed_steps = train_stats[
            "completed_steps"
        ]

        print()
        print(
            f"Epoch {epoch} training summary:"
        )

        print(
            f"  Total loss:       "
            f"{train_stats['total_loss']:.4f}"
        )

        print(
            f"  Global SiLog:     "
            f"{train_stats['global_silog']:.4f}"
        )

        print(
            f"  Balanced SiLog:   "
            f"{train_stats['balanced_silog']:.4f}"
        )

        print(
            f"  Epoch runtime:    "
            f"{train_stats['runtime_seconds']/60:.2f} min"
        )

        print()
        print(
            f"Validating epoch {epoch}..."
        )

        val_overall, val_bins = evaluate(
            nusc,
            validation_samples,
            model,
            f"EPOCH {epoch} VALIDATION",
        )

        print_validation(
            f"EPOCH {epoch} INTERNAL VALIDATION",
            val_overall,
            val_bins,
        )

        epoch_record = {
            "epoch": epoch,
            "training": {
                k: v
                for k, v in train_stats.items()
                if k != "completed_steps"
            },
            "validation": {
                "overall": val_overall,
                "depth_bins": val_bins,
            },
        }

        history["epochs"].append(
            epoch_record
        )

        if val_overall["mae_m"] < best_mae:
            best_mae = val_overall["mae_m"]
            best_epoch = epoch

            best_state = copy.deepcopy(
                model.state_dict()
            )

            torch.save(
                best_state,
                MODEL_OUTDIR
                / "best_head_finetuned.pth",
            )

            print()
            print(
                f"NEW BEST CHECKPOINT: "
                f"epoch {epoch}, "
                f"MAE={best_mae:.3f} m"
            )

        with open(
            OUTDIR / "training_history.json",
            "w",
        ) as f:
            json.dump(
                history,
                f,
                indent=2,
            )

    # If no epoch beat raw baseline, still save final
    # for forensic reproducibility.
    torch.save(
        model.state_dict(),
        MODEL_OUTDIR
        / "final_head_finetuned.pth",
    )

    history["best_epoch"] = best_epoch
    history["best_validation_mae_m"] = best_mae

    history["runtime_seconds"] = (
        time.time() - overall_start
    )

    with open(
        OUTDIR / "training_history.json",
        "w",
    ) as f:
        json.dump(
            history,
            f,
            indent=2,
        )

    print()
    print("=" * 88)
    print("TRAINING COMPLETE")
    print("=" * 88)

    print(
        f"Raw baseline MAE: "
        f"{baseline_overall['mae_m']:.3f} m"
    )

    print(
        f"Best validation MAE: "
        f"{best_mae:.3f} m"
    )

    print(
        f"Best epoch: {best_epoch}"
    )

    print(
        f"Total runtime: "
        f"{history['runtime_seconds']/60:.2f} min"
    )

    print()
    print(
        "Saved history:",
        OUTDIR / "training_history.json",
    )

    print(
        "Saved models:",
        MODEL_OUTDIR,
    )

    print()
    print(
        "FINAL HOLDOUT SCENES WERE NOT EVALUATED."
    )


if __name__ == "__main__":
    main()
