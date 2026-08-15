import argparse
import csv
import random
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader
from transformers import SegformerForSemanticSegmentation


ROOT = Path(__file__).resolve().parents[2]
V2_SRC_DIR = ROOT / "src" / "v2"

sys.path.insert(0, str(V2_SRC_DIR))

from lane_segmentation_dataset import V2LaneSegmentationDataset


NUM_CLASSES = 4

CLASS_NAMES = [
    "background",
    "drivable",
    "alternative",
    "lane",
]

MODEL_NAME = "nvidia/segformer-b2-finetuned-ade-512-512"


def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "DriveScene V2 controlled SegFormer-B2 "
            "semantic-segmentation experiment."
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
    )

    parser.add_argument(
        "--dev-limit",
        type=int,
        default=None,
    )

    parser.add_argument(
        "--model-out",
        type=Path,
        default=ROOT / "models/v2/segformer_b2_best.pt",
    )

    parser.add_argument(
        "--history-out",
        type=Path,
        default=ROOT / "results/v2/segformer_b2_history.csv",
    )

    return parser.parse_args()


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def get_device():
    if torch.backends.mps.is_available():
        return torch.device("mps")

    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


class DriveSceneSegFormerB2(nn.Module):
    def __init__(self):
        super().__init__()

        id2label = {
            0: "background",
            1: "drivable",
            2: "alternative",
            3: "lane",
        }

        label2id = {
            value: key
            for key, value in id2label.items()
        }

        self.model = (
            SegformerForSemanticSegmentation
            .from_pretrained(
                MODEL_NAME,
                num_labels=NUM_CLASSES,
                id2label=id2label,
                label2id=label2id,
                ignore_mismatched_sizes=True,
            )
        )

        self.register_buffer(
            "image_mean",
            torch.tensor(
                [0.485, 0.456, 0.406],
                dtype=torch.float32,
            ).view(1, 3, 1, 1),
        )

        self.register_buffer(
            "image_std",
            torch.tensor(
                [0.229, 0.224, 0.225],
                dtype=torch.float32,
            ).view(1, 3, 1, 1),
        )

    def forward(self, images):
        height, width = images.shape[-2:]

        images = (
            images - self.image_mean
        ) / self.image_std

        outputs = self.model(
            pixel_values=images
        )

        logits = outputs.logits

        logits = F.interpolate(
            logits,
            size=(height, width),
            mode="bilinear",
            align_corners=False,
        ).contiguous()

        return logits


def configure_training_stage(
    model,
    freeze_backbone,
):
    for parameter in model.parameters():
        parameter.requires_grad = True

    if freeze_backbone:
        for parameter in (
            model.model.segformer.parameters()
        ):
            parameter.requires_grad = False


def count_class_pixels(dataset):
    counts = torch.zeros(
        NUM_CLASSES,
        dtype=torch.long,
    )

    print("\nCounting training-mask pixels...")

    for index, sample in enumerate(
        dataset,
        start=1,
    ):
        mask = sample["mask"]

        counts += torch.bincount(
            mask.reshape(-1),
            minlength=NUM_CLASSES,
        )

        if (
            index % 1000 == 0
            or index == len(dataset)
        ):
            print(
                f"  Processed "
                f"{index}/{len(dataset)} masks"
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
    logits = logits.contiguous()
    targets = targets.contiguous()

    probabilities = torch.softmax(
        logits,
        dim=1,
    ).contiguous()

    # Build foreground class masks directly instead of
    # one_hot -> permute -> slice. This avoids strided
    # non-contiguous tensors in the MPS backward path.
    foreground_targets = torch.stack(
        [
            (targets == class_index).float()
            for class_index in range(1, NUM_CLASSES)
        ],
        dim=1,
    ).contiguous()

    foreground_probabilities = (
        probabilities[:, 1:, :, :]
        .contiguous()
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
    ).reshape(
        NUM_CLASSES,
        NUM_CLASSES,
    )

    confusion_matrix += batch_matrix


def calculate_metrics(confusion_matrix):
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

    foreground_mean_iou = torch.nanmean(
        class_iou[1:]
    ).item()

    return {
        "pixel_accuracy": pixel_accuracy,
        "mean_iou": mean_iou,
        "foreground_mean_iou": foreground_mean_iou,
        "class_iou": class_iou.tolist(),
    }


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


def train_one_epoch(
    model,
    data_loader,
    optimizer,
    cross_entropy,
    device,
    dice_weight,
    gradient_clip,
):
    model.train()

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
            logits.contiguous(),
            masks.contiguous(),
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

        progress_percent = int(100 * batch_index / len(data_loader))
        previous_progress_percent = int(
            100 * (batch_index - 1) / len(data_loader)
        )

        for milestone in (20, 40, 60, 80, 100):
            if previous_progress_percent < milestone <= progress_percent:
                print(
                    f"    train: {milestone}% "
                    f"({total_samples}/{len(data_loader.dataset)})",
                    flush=True,
                )

    return (
        total_loss / total_samples,
        time.perf_counter() - start_time,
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

        masks_cpu = batch["mask"]
        masks_device = masks_cpu.to(device)

        logits = model(images)

        cross_entropy_loss = cross_entropy(
            logits.contiguous(),
            masks_device.contiguous(),
        )

        dice_loss = foreground_dice_loss(
            logits,
            masks_device,
        )

        loss = (
            cross_entropy_loss
            + dice_weight * dice_loss
        )

        predictions_cpu = (
            logits.argmax(dim=1).cpu()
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

        progress_percent = int(100 * batch_index / len(data_loader))
        previous_progress_percent = int(
            100 * (batch_index - 1) / len(data_loader)
        )

        for milestone in (20, 40, 60, 80, 100):
            if previous_progress_percent < milestone <= progress_percent:
                print(
                    f"    dev: {milestone}% "
                    f"({total_samples}/{len(data_loader.dataset)})",
                    flush=True,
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

    print("\nTraining pixel distribution:")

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

    print(
        "\nLoading pretrained SegFormer-B2..."
    )

    model = DriveSceneSegFormerB2().to(
        device
    )

    cross_entropy = nn.CrossEntropyLoss(
        weight=class_weights.to(device)
    )

    args.model_out.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.history_out.parent.mkdir(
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
            "name": "decode_head",
            "epochs": args.head_epochs,
            "learning_rate": (
                args.head_learning_rate
            ),
            "freeze_backbone": True,
        },
        {
            "name": "full_finetuning",
            "epochs": args.finetune_epochs,
            "learning_rate": (
                args.finetune_learning_rate
            ),
            "freeze_backbone": False,
        },
    ]

    best_foreground_mean_iou = -1.0
    best_lane_iou = -1.0
    best_validation_loss = float("inf")
    best_global_epoch = 0
    global_epoch = 0

    lane_model_stem = args.model_out.stem
    if lane_model_stem.endswith("_best"):
        lane_model_stem = lane_model_stem[:-5]

    lane_model_out = args.model_out.with_name(
        f"{lane_model_stem}_best_lane{args.model_out.suffix}"
    )

    print("\n" + "=" * 70)
    print(
        "DriveScene V2 "
        "SegFormer-B2 Experiment"
    )
    print("=" * 70)
    print("Device:", device)
    print(
        "Training samples:",
        len(train_dataset),
    )
    print(
        "Development samples:",
        len(development_dataset),
    )
    print("Batch size:", args.batch_size)
    print("Image size:", image_size)
    print("Dice weight:", args.dice_weight)
    print("Model:", MODEL_NAME)
    print("Best foreground model output:", args.model_out)
    print("Best lane model output:", lane_model_out)
    print("History output:", args.history_out)
    print("=" * 70)

    with args.history_out.open(
        "w",
        newline="",
    ) as history_file:

        history_writer = csv.DictWriter(
            history_file,
            fieldnames=history_fields,
        )

        history_writer.writeheader()

        for stage in stages:
            if stage["epochs"] <= 0:
                continue

            configure_training_stage(
                model,
                stage["freeze_backbone"],
            )

            (
                total_parameters,
                trainable_parameters,
            ) = count_parameters(model)

            optimizer = torch.optim.Adam(
                [
                    parameter
                    for parameter
                    in model.parameters()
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
            print("Stage:", stage["name"])
            print(
                "Freeze backbone:",
                stage["freeze_backbone"],
            )
            print(
                "Starting learning rate:",
                stage["learning_rate"],
            )
            print(
                "Total parameters:",
                f"{total_parameters:,}",
            )
            print(
                "Trainable parameters:",
                f"{trainable_parameters:,}",
            )
            print("=" * 70)

            for stage_epoch in range(
                1,
                stage["epochs"] + 1,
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
                    f"{stage['epochs']} | "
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

                class_iou = (
                    validation_metrics[
                        "class_iou"
                    ]
                )

                scheduler.step(
                    validation_loss
                )

                lane_iou = class_iou[3]

                formatted_class_iou = [
                    f"{value:.3f}"
                    for value in class_iou
                ]

                print(
                    f"\nStage "
                    f"{stage['name']} | "
                    f"Epoch "
                    f"{stage_epoch}/"
                    f"{stage['epochs']} | "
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
                    f"{validation_metrics['elapsed_seconds'] / 60:.2f} min"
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
                        "background_iou": (
                            class_iou[0]
                        ),
                        "drivable_iou": (
                            class_iou[1]
                        ),
                        "alternative_iou": (
                            class_iou[2]
                        ),
                        "lane_iou": (
                            class_iou[3]
                        ),
                        "train_seconds": (
                            train_seconds
                        ),
                        "validation_seconds": (
                            validation_metrics[
                                "elapsed_seconds"
                            ]
                        ),
                    }
                )

                history_file.flush()

                if lane_iou > best_lane_iou:
                    best_lane_iou = lane_iou

                    torch.save(
                        {
                            "experiment": "v2_segformer_b2",
                            "architecture": "segformer_b2",
                            "pretrained_model": MODEL_NAME,
                            "model_state_dict": model.state_dict(),
                            "stage": stage["name"],
                            "stage_epoch": stage_epoch,
                            "global_epoch": global_epoch,
                            "selection_metric": "lane_iou",
                            "best_lane_iou": best_lane_iou,
                            "foreground_miou": foreground_mean_iou,
                            "validation_loss": validation_loss,
                            "class_iou": class_iou,
                            "image_size": image_size,
                            "num_classes": NUM_CLASSES,
                            "train_samples": len(train_dataset),
                            "dev_samples": len(development_dataset),
                            "args": vars(args),
                        },
                        lane_model_out,
                    )

                    print(
                        "  Saved new best lane model: "
                        f"{lane_model_out}"
                    )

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
                                "v2_segformer_b2"
                            ),
                            "architecture": (
                                "segformer_b2"
                            ),
                            "pretrained_model": (
                                MODEL_NAME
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
                                len(
                                    development_dataset
                                )
                            ),
                            "args": vars(args),
                        },
                        args.model_out,
                    )

                    print(
                        "  Saved new best model: "
                        f"{args.model_out}"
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
                        f"stage {stage['name']}."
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
        "Best global epoch:",
        best_global_epoch,
    )

    print(
        "Development loss at best checkpoint: "
        f"{best_validation_loss:.4f}"
    )

    print(
        "Total elapsed time: "
        f"{total_elapsed / 60:.2f} minutes"
    )

    print("Best model:", args.model_out)
    print("Training history:", args.history_out)


if __name__ == "__main__":
    main()
