import argparse
import csv
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader


ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"
V2_SRC_DIR = ROOT / "src" / "v2"

sys.path.insert(0, str(SRC_DIR))
sys.path.insert(0, str(V2_SRC_DIR))

from lane_segmentation_dataset import V2LaneSegmentationDataset
from road_segmentation_model import get_device
from road_segmentation_pretrained_model import PretrainedDeepLabV3


NUM_CLASSES = 4

CLASS_NAMES = [
    "background",
    "drivable",
    "alternative",
    "lane",
]


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "DriveScene V2 data-scale experiment: "
            "train the V1 DeepLabV3-MobileNetV3 architecture "
            "on the larger V2 lane dataset."
        )
    )

    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "data/manifests/v2/bdd100k_lane_split.csv",
    )

    parser.add_argument("--image-height", type=int, default=288)
    parser.add_argument("--image-width", type=int, default=512)
    parser.add_argument("--batch-size", type=int, default=8)

    parser.add_argument("--head-epochs", type=int, default=8)
    parser.add_argument("--finetune-epochs", type=int, default=20)

    parser.add_argument(
        "--head-learning-rate",
        type=float,
        default=0.001,
    )

    parser.add_argument(
        "--finetune-learning-rate",
        type=float,
        default=0.0001,
    )

    parser.add_argument("--dice-weight", type=float, default=1.0)
    parser.add_argument("--gradient-clip", type=float, default=1.0)
    parser.add_argument("--patience", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)

    parser.add_argument(
        "--train-limit",
        type=int,
        default=None,
        help="Optional training-sample limit for smoke tests.",
    )

    parser.add_argument(
        "--dev-limit",
        type=int,
        default=None,
        help="Optional development-sample limit for smoke tests.",
    )

    parser.add_argument(
        "--model-out",
        type=Path,
        default=ROOT / "models/v2/deeplabv3_data_scale_best.pt",
    )

    parser.add_argument(
        "--history-out",
        type=Path,
        default=ROOT / "results/v2/deeplabv3_data_scale_history.csv",
    )

    return parser.parse_args()


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def count_class_pixels(dataset):
    counts = torch.zeros(
        NUM_CLASSES,
        dtype=torch.long,
    )

    total_samples = len(dataset)

    print("\nCounting training-mask pixels...")

    for index, sample in enumerate(dataset, start=1):
        mask = sample["mask"]

        counts += torch.bincount(
            mask.reshape(-1),
            minlength=NUM_CLASSES,
        )

        if (
            index % 1000 == 0
            or index == total_samples
        ):
            print(
                f"  Processed {index}/{total_samples} masks"
            )

    return counts


def calculate_class_weights(pixel_counts):
    frequencies = (
        pixel_counts.float()
        / pixel_counts.sum().float()
    )

    inverse_square_root = (
        1.0
        / torch.sqrt(
            frequencies.clamp_min(1e-8)
        )
    )

    weights = (
        inverse_square_root
        / inverse_square_root.mean()
    )

    return frequencies, weights


def foreground_dice_loss(
    logits,
    targets,
):
    probabilities = torch.softmax(
        logits,
        dim=1,
    )

    target_one_hot = F.one_hot(
        targets,
        num_classes=NUM_CLASSES,
    )

    target_one_hot = (
        target_one_hot
        .permute(0, 3, 1, 2)
        .float()
    )

    foreground_probabilities = (
        probabilities[:, 1:]
    )

    foreground_targets = (
        target_one_hot[:, 1:]
    )

    dimensions = (0, 2, 3)

    intersection = (
        foreground_probabilities
        * foreground_targets
    ).sum(dim=dimensions)

    denominator = (
        foreground_probabilities.sum(
            dim=dimensions
        )
        + foreground_targets.sum(
            dim=dimensions
        )
    )

    smooth = 1e-6

    dice_scores = (
        (2.0 * intersection + smooth)
        / (denominator + smooth)
    )

    return 1.0 - dice_scores.mean()


def update_confusion_matrix(
    confusion_matrix,
    predictions,
    targets,
):
    valid = (
        (targets >= 0)
        & (targets < NUM_CLASSES)
    )

    encoded = (
        targets[valid] * NUM_CLASSES
        + predictions[valid]
    )

    batch_matrix = torch.bincount(
        encoded,
        minlength=NUM_CLASSES * NUM_CLASSES,
    )

    batch_matrix = batch_matrix.reshape(
        NUM_CLASSES,
        NUM_CLASSES,
    )

    confusion_matrix += batch_matrix


def calculate_metrics(
    confusion_matrix,
):
    matrix = confusion_matrix.float()

    true_positive = torch.diag(matrix)

    false_positive = (
        matrix.sum(dim=0)
        - true_positive
    )

    false_negative = (
        matrix.sum(dim=1)
        - true_positive
    )

    denominator = (
        true_positive
        + false_positive
        + false_negative
    )

    class_iou = torch.where(
        denominator > 0,
        true_positive / denominator,
        torch.nan,
    )

    pixel_accuracy = (
        true_positive.sum()
        / matrix.sum().clamp_min(1.0)
    ).item()

    mean_iou = torch.nanmean(
        class_iou
    ).item()

    foreground_mean_iou = (
        torch.nanmean(
            class_iou[1:]
        ).item()
    )

    return {
        "pixel_accuracy": pixel_accuracy,
        "mean_iou": mean_iou,
        "foreground_mean_iou": foreground_mean_iou,
        "class_iou": class_iou.tolist(),
    }


def configure_training_stage(
    model,
    freeze_backbone,
):
    for parameter in model.parameters():
        parameter.requires_grad = True

    if freeze_backbone:
        for parameter in (
            model.model.backbone.parameters()
        ):
            parameter.requires_grad = False


def train_one_epoch(
    model,
    data_loader,
    optimizer,
    cross_entropy,
    device,
    dice_weight,
    gradient_clip,
    freeze_backbone,
):
    model.train()

    if freeze_backbone:
        model.model.backbone.eval()

    total_loss = 0.0
    total_samples = 0

    start_time = time.perf_counter()

    for batch_index, batch in enumerate(
        data_loader,
        start=1,
    ):
        images = batch["image"].to(device)
        masks = batch["mask"].to(device)

        optimizer.zero_grad(
            set_to_none=True
        )

        logits = model(images)

        cross_entropy_loss = cross_entropy(
            logits,
            masks,
        )

        dice_loss = foreground_dice_loss(
            logits,
            masks,
        )

        loss = (
            cross_entropy_loss
            + dice_weight * dice_loss
        )

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            model.parameters(),
            max_norm=gradient_clip,
        )

        optimizer.step()

        batch_size = images.shape[0]

        total_loss += (
            loss.item() * batch_size
        )

        total_samples += batch_size

        if (
            batch_index % 100 == 0
            or batch_index == len(data_loader)
        ):
            print(
                f"    train: "
                f"{total_samples}/"
                f"{len(data_loader.dataset)}"
            )

    elapsed_seconds = (
        time.perf_counter()
        - start_time
    )

    return (
        total_loss / total_samples,
        elapsed_seconds,
    )


@torch.inference_mode()
def evaluate(
    model,
    data_loader,
    cross_entropy,
    device,
    dice_weight,
):
    model.eval()

    total_loss = 0.0
    total_samples = 0

    # Metrics stay on CPU because torch.bincount
    # is extremely slow on Apple MPS for this workload.
    confusion_matrix = torch.zeros(
        NUM_CLASSES,
        NUM_CLASSES,
        dtype=torch.long,
    )

    start_time = time.perf_counter()

    for batch_index, batch in enumerate(
        data_loader,
        start=1,
    ):
        images = batch["image"].to(device)

        # Keep the original mask on CPU for metrics.
        masks_cpu = batch["mask"]

        # Copy mask to MPS only for loss computation.
        masks_device = masks_cpu.to(device)

        logits = model(images)

        cross_entropy_loss = cross_entropy(
            logits,
            masks_device,
        )

        dice_loss = foreground_dice_loss(
            logits,
            masks_device,
        )

        loss = (
            cross_entropy_loss
            + dice_weight * dice_loss
        )

        # Model inference remains on MPS.
        # Only the integer predictions move to CPU.
        predictions_cpu = (
            logits.argmax(dim=1)
            .cpu()
        )

        update_confusion_matrix(
            confusion_matrix,
            predictions_cpu,
            masks_cpu,
        )

        batch_size = images.shape[0]

        total_loss += (
            loss.item() * batch_size
        )

        total_samples += batch_size

        if (
            batch_index % 50 == 0
            or batch_index == len(data_loader)
        ):
            print(
                f"    dev: "
                f"{total_samples}/"
                f"{len(data_loader.dataset)}"
            )

    metrics = calculate_metrics(
        confusion_matrix
    )

    metrics["loss"] = (
        total_loss / total_samples
    )

    metrics["elapsed_seconds"] = (
        time.perf_counter()
        - start_time
    )

    return metrics


def count_parameters(model):
    total = sum(
        parameter.numel()
        for parameter in model.parameters()
    )

    trainable = sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )

    return total, trainable


def main():
    args = parse_args()

    set_seed(args.seed)

    experiment_start = time.perf_counter()

    device = get_device()

    image_size = (
        args.image_height,
        args.image_width,
    )

    train_dataset = V2LaneSegmentationDataset(
        manifest_path=args.manifest,
        split="train",
        image_size=image_size,
        lane_width=6,
        limit=args.train_limit,
    )

    development_dataset = V2LaneSegmentationDataset(
        manifest_path=args.manifest,
        split="dev",
        image_size=image_size,
        lane_width=6,
        limit=args.dev_limit,
    )

    generator = torch.Generator()
    generator.manual_seed(args.seed)

    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=0,
        generator=generator,
    )

    development_loader = DataLoader(
        development_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    pixel_counts = count_class_pixels(
        train_dataset
    )

    frequencies, class_weights = (
        calculate_class_weights(
            pixel_counts
        )
    )

    print(
        "\nTraining pixel distribution:"
    )

    for class_index, class_name in enumerate(
        CLASS_NAMES
    ):
        print(
            f"  Class {class_index} "
            f"({class_name}): "
            f"{pixel_counts[class_index]:,} pixels | "
            f"frequency="
            f"{frequencies[class_index]:.6f} | "
            f"weight="
            f"{class_weights[class_index]:.4f}"
        )

    model = PretrainedDeepLabV3(
        num_classes=NUM_CLASSES,
    ).to(device)

    cross_entropy = torch.nn.CrossEntropyLoss(
        weight=class_weights.to(device)
    )

    model_output_path = args.model_out
    history_output_path = args.history_out

    model_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    history_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    history_fields = [
        "stage",
        "stage_epoch",
        "global_epoch",
        "learning_rate",
        "train_loss",
        "validation_loss",
        "pixel_accuracy",
        "mean_iou",
        "foreground_mean_iou",
        "background_iou",
        "drivable_iou",
        "alternative_iou",
        "lane_iou",
        "train_seconds",
        "validation_seconds",
    ]

    stages = [
        {
            "name": "classifier_head",
            "epochs": args.head_epochs,
            "learning_rate": args.head_learning_rate,
            "freeze_backbone": True,
        },
        {
            "name": "full_finetuning",
            "epochs": args.finetune_epochs,
            "learning_rate": args.finetune_learning_rate,
            "freeze_backbone": False,
        },
    ]

    best_foreground_mean_iou = -1.0
    best_validation_loss = float("inf")
    best_global_epoch = 0
    global_epoch = 0

    print("\n" + "=" * 70)
    print(
        "DriveScene V2 "
        "DeepLabV3 Data-Scale Experiment"
    )
    print("=" * 70)

    print(f"Device: {device}")
    print(
        f"Training samples: "
        f"{len(train_dataset)}"
    )
    print(
        f"Development samples: "
        f"{len(development_dataset)}"
    )
    print(
        f"Batch size: "
        f"{args.batch_size}"
    )
    print(
        f"Image size: "
        f"{image_size}"
    )
    print(
        f"Dice weight: "
        f"{args.dice_weight}"
    )
    print(
        f"Model output: "
        f"{model_output_path}"
    )
    print(
        f"History output: "
        f"{history_output_path}"
    )

    print("=" * 70)

    with history_output_path.open(
        "w",
        newline="",
    ) as history_file:

        history_writer = csv.DictWriter(
            history_file,
            fieldnames=history_fields,
        )

        history_writer.writeheader()

        for stage in stages:
            stage_epochs = stage["epochs"]

            if stage_epochs <= 0:
                continue

            configure_training_stage(
                model,
                freeze_backbone=stage[
                    "freeze_backbone"
                ],
            )

            (
                total_parameters,
                trainable_parameters,
            ) = count_parameters(model)

            optimizer = torch.optim.Adam(
                [
                    parameter
                    for parameter in model.parameters()
                    if parameter.requires_grad
                ],
                lr=stage["learning_rate"],
            )

            scheduler = (
                torch.optim.lr_scheduler
                .ReduceLROnPlateau(
                    optimizer,
                    mode="min",
                    factor=0.5,
                    patience=2,
                    min_lr=1e-7,
                )
            )

            epochs_without_improvement = 0

            print("\n" + "=" * 70)
            print(
                f"Stage: "
                f"{stage['name']}"
            )
            print(
                f"Freeze backbone: "
                f"{stage['freeze_backbone']}"
            )
            print(
                f"Starting learning rate: "
                f"{stage['learning_rate']}"
            )
            print(
                f"Total parameters: "
                f"{total_parameters:,}"
            )
            print(
                f"Trainable parameters: "
                f"{trainable_parameters:,}"
            )
            print("=" * 70)

            for stage_epoch in range(
                1,
                stage_epochs + 1,
            ):
                global_epoch += 1

                current_learning_rate = (
                    optimizer.param_groups[0]["lr"]
                )

                print(
                    f"\nEpoch start | "
                    f"stage={stage['name']} | "
                    f"stage_epoch="
                    f"{stage_epoch}/"
                    f"{stage_epochs} | "
                    f"global_epoch="
                    f"{global_epoch}"
                )

                (
                    train_loss,
                    train_seconds,
                ) = train_one_epoch(
                    model=model,
                    data_loader=train_loader,
                    optimizer=optimizer,
                    cross_entropy=cross_entropy,
                    device=device,
                    dice_weight=args.dice_weight,
                    gradient_clip=args.gradient_clip,
                    freeze_backbone=stage[
                        "freeze_backbone"
                    ],
                )

                validation_metrics = evaluate(
                    model=model,
                    data_loader=development_loader,
                    cross_entropy=cross_entropy,
                    device=device,
                    dice_weight=args.dice_weight,
                )

                validation_loss = (
                    validation_metrics["loss"]
                )

                foreground_mean_iou = (
                    validation_metrics[
                        "foreground_mean_iou"
                    ]
                )

                validation_seconds = (
                    validation_metrics[
                        "elapsed_seconds"
                    ]
                )

                scheduler.step(
                    validation_loss
                )

                class_iou = (
                    validation_metrics[
                        "class_iou"
                    ]
                )

                formatted_class_iou = [
                    f"{value:.3f}"
                    for value in class_iou
                ]

                print(
                    f"\nStage "
                    f"{stage['name']} | "
                    f"Epoch "
                    f"{stage_epoch}/"
                    f"{stage_epochs} | "
                    f"Global epoch "
                    f"{global_epoch} | "
                    f"lr="
                    f"{current_learning_rate:.7f}"
                )

                print(
                    f"  train_loss="
                    f"{train_loss:.4f} | "
                    f"dev_loss="
                    f"{validation_loss:.4f}"
                )

                print(
                    f"  pixel_acc="
                    f"{validation_metrics['pixel_accuracy']:.4f} | "
                    f"mIoU="
                    f"{validation_metrics['mean_iou']:.4f} | "
                    f"foreground_mIoU="
                    f"{foreground_mean_iou:.4f}"
                )

                print(
                    "  Class IoU "
                    "[background, drivable, "
                    "alternative, lane]: "
                    f"{formatted_class_iou}"
                )

                print(
                    f"  Train time: "
                    f"{train_seconds / 60:.2f} min | "
                    f"Dev time: "
                    f"{validation_seconds / 60:.2f} min"
                )

                history_writer.writerow(
                    {
                        "stage": stage["name"],
                        "stage_epoch": stage_epoch,
                        "global_epoch": global_epoch,
                        "learning_rate": current_learning_rate,
                        "train_loss": train_loss,
                        "validation_loss": validation_loss,
                        "pixel_accuracy": (
                            validation_metrics[
                                "pixel_accuracy"
                            ]
                        ),
                        "mean_iou": (
                            validation_metrics[
                                "mean_iou"
                            ]
                        ),
                        "foreground_mean_iou": (
                            foreground_mean_iou
                        ),
                        "background_iou": class_iou[0],
                        "drivable_iou": class_iou[1],
                        "alternative_iou": class_iou[2],
                        "lane_iou": class_iou[3],
                        "train_seconds": train_seconds,
                        "validation_seconds": (
                            validation_seconds
                        ),
                    }
                )

                history_file.flush()

                improved = (
                    foreground_mean_iou
                    > best_foreground_mean_iou
                )

                if improved:
                    best_foreground_mean_iou = (
                        foreground_mean_iou
                    )

                    best_validation_loss = (
                        validation_loss
                    )

                    best_global_epoch = (
                        global_epoch
                    )

                    epochs_without_improvement = 0

                    torch.save(
                        {
                            "experiment": (
                                "v2_deeplabv3_"
                                "data_scale"
                            ),
                            "architecture": (
                                "deeplabv3_"
                                "mobilenet_v3_large"
                            ),
                            "model_state_dict": (
                                model.state_dict()
                            ),
                            "stage": stage["name"],
                            "stage_epoch": stage_epoch,
                            "global_epoch": global_epoch,
                            "best_foreground_miou": (
                                best_foreground_mean_iou
                            ),
                            "validation_loss": (
                                best_validation_loss
                            ),
                            "class_iou": class_iou,
                            "image_size": image_size,
                            "num_classes": NUM_CLASSES,
                            "train_samples": (
                                len(train_dataset)
                            ),
                            "dev_samples": (
                                len(development_dataset)
                            ),
                            "args": vars(args),
                        },
                        model_output_path,
                    )

                    print(
                        "  Saved new best model: "
                        f"{model_output_path}"
                    )

                else:
                    epochs_without_improvement += 1

                    print(
                        "  No foreground-IoU "
                        "improvement for "
                        f"{epochs_without_improvement} "
                        "epoch(s)."
                    )

                if (
                    epochs_without_improvement
                    >= args.patience
                ):
                    print(
                        "\nEarly stopping for "
                        f"stage "
                        f"{stage['name']}."
                    )
                    break

    total_elapsed = (
        time.perf_counter()
        - experiment_start
    )

    print("\n" + "=" * 70)
    print("Training complete.")
    print("=" * 70)

    print(
        "Best foreground mean IoU: "
        f"{best_foreground_mean_iou:.4f}"
    )

    print(
        f"Best global epoch: "
        f"{best_global_epoch}"
    )

    print(
        "Development loss at best checkpoint: "
        f"{best_validation_loss:.4f}"
    )

    print(
        "Total elapsed time: "
        f"{total_elapsed / 60:.2f} minutes"
    )

    print(
        f"Best model: "
        f"{model_output_path}"
    )

    print(
        f"Training history: "
        f"{history_output_path}"
    )


if __name__ == "__main__":
    main()