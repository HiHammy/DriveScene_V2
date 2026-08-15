#!/usr/bin/env python3

import argparse
import csv
import math
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw
from torch.utils.data import DataLoader

from lane_segmentation_dataset import DEFAULT_MANIFEST, V2LaneSegmentationDataset
from train_segformer_b2 import DriveSceneSegFormerB2


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHECKPOINT = ROOT / "models/v2/segformer_b2_256_best.pt"
DEFAULT_OUTPUT_DIR = ROOT / "results/v2/segformer_b2_256_full_dev"

NUM_CLASSES = 4
CLASS_COLORS = np.array(
    [
        [0, 0, 0],
        [0, 180, 0],
        [255, 140, 0],
        [255, 255, 255],
    ],
    dtype=np.uint8,
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, default=DEFAULT_CHECKPOINT)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--num-visualizations-per-group", type=int, default=4)
    return parser.parse_args()


def get_device():
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def update_confusion_matrix(confusion_matrix, targets, predictions):
    targets = targets.detach().to("cpu").long()
    predictions = predictions.detach().to("cpu").long()
    valid = (targets >= 0) & (targets < NUM_CLASSES)
    encoded = NUM_CLASSES * targets[valid] + predictions[valid]
    counts = torch.bincount(
        encoded,
        minlength=NUM_CLASSES * NUM_CLASSES,
    ).reshape(NUM_CLASSES, NUM_CLASSES)
    confusion_matrix += counts


def calculate_metrics(confusion_matrix):
    confusion = confusion_matrix.to(torch.float64)
    tp = torch.diag(confusion)
    gt = confusion.sum(dim=1)
    pred = confusion.sum(dim=0)
    union = gt + pred - tp

    class_iou = torch.full(
        (NUM_CLASSES,),
        float("nan"),
        dtype=torch.float64,
    )
    valid = union > 0
    class_iou[valid] = tp[valid] / union[valid]

    total = confusion.sum()
    pixel_accuracy = (tp.sum() / total).item() if total > 0 else float("nan")
    mean_iou = torch.nanmean(class_iou).item()
    foreground_mean_iou = torch.nanmean(class_iou[1:]).item()

    return pixel_accuracy, mean_iou, foreground_mean_iou, class_iou.tolist()


def lane_iou_for_image(target, prediction):
    target_lane = target == 3
    prediction_lane = prediction == 3

    intersection = torch.logical_and(target_lane, prediction_lane).sum().item()
    union = torch.logical_or(target_lane, prediction_lane).sum().item()
    target_pixels = target_lane.sum().item()
    prediction_pixels = prediction_lane.sum().item()

    lane_iou = float("nan") if union == 0 else intersection / union

    return {
        "lane_iou": lane_iou,
        "lane_intersection_pixels": intersection,
        "lane_union_pixels": union,
        "ground_truth_lane_pixels": target_pixels,
        "predicted_lane_pixels": prediction_pixels,
    }


def tensor_to_image(image_tensor):
    image = (
        image_tensor.detach().cpu().permute(1, 2, 0).numpy()
    )
    image = np.clip(image * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(image)


def colorize_mask(mask):
    mask_array = mask.detach().cpu().numpy().astype(np.int64)
    return Image.fromarray(CLASS_COLORS[mask_array])


def prediction_overlay(image, prediction):
    image_array = np.array(image, dtype=np.float32)
    prediction_array = prediction.detach().cpu().numpy().astype(np.int64)
    color_mask = CLASS_COLORS[prediction_array].astype(np.float32)

    foreground = prediction_array != 0
    output = image_array.copy()
    alpha = 0.45
    output[foreground] = (
        (1.0 - alpha) * output[foreground]
        + alpha * color_mask[foreground]
    )

    return Image.fromarray(np.clip(output, 0, 255).astype(np.uint8))


def lane_overlap_overlay(image, target, prediction):
    output = (np.array(image, dtype=np.float32) * 0.45).astype(np.uint8)

    target_lane = target.detach().cpu().numpy() == 3
    prediction_lane = prediction.detach().cpu().numpy() == 3

    true_positive = target_lane & prediction_lane
    missed_ground_truth = target_lane & ~prediction_lane
    false_positive = ~target_lane & prediction_lane

    output[true_positive] = [255, 255, 0]
    output[missed_ground_truth] = [255, 0, 0]
    output[false_positive] = [0, 255, 255]

    return Image.fromarray(output)


def add_title(panel, title):
    title_height = 28
    output = Image.new(
        "RGB",
        (panel.width, panel.height + title_height),
        "white",
    )
    output.paste(panel, (0, title_height))
    draw = ImageDraw.Draw(output)
    draw.text((8, 7), title, fill="black")
    return output


def build_comparison_image(sample_id, image_tensor, target, prediction, lane_iou):
    image = tensor_to_image(image_tensor)

    gt_panel = colorize_mask(target)
    pred_panel = colorize_mask(prediction)
    pred_overlay_panel = prediction_overlay(image, prediction)
    overlap_panel = lane_overlap_overlay(image, target, prediction)

    lane_iou_text = "N/A" if math.isnan(lane_iou) else f"{lane_iou:.3f}"

    panels = [
        add_title(image, f"Original | {sample_id}"),
        add_title(gt_panel, "Ground truth"),
        add_title(pred_panel, "Prediction"),
        add_title(pred_overlay_panel, "Prediction overlay"),
        add_title(
            overlap_panel,
            f"Lane overlap IoU={lane_iou_text} | yellow=TP red=miss cyan=FP",
        ),
    ]

    total_width = sum(panel.width for panel in panels)
    total_height = max(panel.height for panel in panels)
    output = Image.new("RGB", (total_width, total_height), "white")

    x = 0
    for panel in panels:
        output.paste(panel, (x, 0))
        x += panel.width

    return output


def choose_representative_rows(rows, count_per_group):
    valid = [row for row in rows if not math.isnan(row["lane_iou"])]
    valid.sort(key=lambda row: row["lane_iou"])

    if not valid:
        return []

    count = min(count_per_group, len(valid))

    worst = valid[:count]
    best = list(reversed(valid[-count:]))

    center = len(valid) // 2
    half = count // 2
    start = max(0, center - half)
    end = min(len(valid), start + count)
    start = max(0, end - count)
    middle = valid[start:end]

    selected = []
    for group_name, group_rows in [
        ("worst", worst),
        ("middle", middle),
        ("best", best),
    ]:
        for rank, row in enumerate(group_rows, start=1):
            selected.append((group_name, rank, row))

    return selected


def write_per_image_csv(path, rows):
    fieldnames = [
        "dataset_index",
        "sample_id",
        "lane_iou",
        "lane_intersection_pixels",
        "lane_union_pixels",
        "ground_truth_lane_pixels",
        "predicted_lane_pixels",
    ]

    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_summary_csv(
    path,
    checkpoint,
    num_samples,
    pixel_accuracy,
    mean_iou,
    foreground_mean_iou,
    class_iou,
):
    fieldnames = [
        "checkpoint",
        "development_samples",
        "pixel_accuracy",
        "mean_iou",
        "foreground_mean_iou",
        "background_iou",
        "drivable_iou",
        "alternative_iou",
        "lane_iou",
    ]

    row = {
        "checkpoint": str(checkpoint),
        "development_samples": num_samples,
        "pixel_accuracy": pixel_accuracy,
        "mean_iou": mean_iou,
        "foreground_mean_iou": foreground_mean_iou,
        "background_iou": class_iou[0],
        "drivable_iou": class_iou[1],
        "alternative_iou": class_iou[2],
        "lane_iou": class_iou[3],
    }

    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow(row)


def main():
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    visualization_dir = args.output_dir / "visualizations"
    visualization_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_path = args.checkpoint.resolve()
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    print("Loading checkpoint:", checkpoint_path)
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=False)

    image_size = tuple(checkpoint.get("image_size", (288, 512)))

    dataset = V2LaneSegmentationDataset(
        manifest_path=args.manifest,
        split="dev",
        image_size=image_size,
        lane_width=6,
        limit=None,
    )

    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    device = get_device()

    print("Device:", device)
    print("Development samples:", len(dataset))
    print("Image size:", image_size)
    print("Checkpoint global epoch:", checkpoint.get("global_epoch", "unknown"))
    print(
        "Checkpoint saved foreground mIoU:",
        checkpoint.get("best_foreground_miou", "unknown"),
    )
    print()

    print("Loading SegFormer-B2 architecture...")
    model = DriveSceneSegFormerB2()
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model = model.to(device)
    model.eval()

    confusion_matrix = torch.zeros(
        (NUM_CLASSES, NUM_CLASSES),
        dtype=torch.int64,
    )
    per_image_rows = []
    dataset_index = 0

    with torch.inference_mode():
        for batch in loader:
            images = batch["image"].to(device)
            targets = batch["mask"]

            logits = model(images)
            predictions = torch.argmax(logits, dim=1).to("cpu")

            update_confusion_matrix(
                confusion_matrix,
                targets,
                predictions,
            )

            batch_size = targets.shape[0]

            for local_index in range(batch_size):
                lane_metrics = lane_iou_for_image(
                    targets[local_index],
                    predictions[local_index],
                )

                per_image_rows.append(
                    {
                        "dataset_index": dataset_index,
                        "sample_id": batch["sample_id"][local_index],
                        **lane_metrics,
                    }
                )
                dataset_index += 1

            if dataset_index % 100 == 0 or dataset_index == len(dataset):
                print(f"Evaluated {dataset_index}/{len(dataset)}")

    (
        pixel_accuracy,
        mean_iou,
        foreground_mean_iou,
        class_iou,
    ) = calculate_metrics(confusion_matrix)

    summary_path = args.output_dir / "summary.csv"
    per_image_path = args.output_dir / "per_image_lane_iou.csv"

    write_summary_csv(
        summary_path,
        checkpoint_path,
        len(dataset),
        pixel_accuracy,
        mean_iou,
        foreground_mean_iou,
        class_iou,
    )
    write_per_image_csv(per_image_path, per_image_rows)

    print()
    print("=" * 70)
    print("Full-development evaluation")
    print("=" * 70)
    print(f"pixel_acc={pixel_accuracy:.4f}")
    print(f"mIoU={mean_iou:.4f}")
    print(f"foreground_mIoU={foreground_mean_iou:.4f}")
    print(
        "Class IoU [background, drivable, alternative, lane]:",
        [
            "nan" if math.isnan(value) else f"{value:.4f}"
            for value in class_iou
        ],
    )
    print("=" * 70)

    selected = choose_representative_rows(
        per_image_rows,
        args.num_visualizations_per_group,
    )

    print()
    print("Saving representative prediction comparisons...")

    with torch.inference_mode():
        for group_name, rank, row in selected:
            sample = dataset[row["dataset_index"]]
            image_tensor = sample["image"]
            target = sample["mask"]

            logits = model(image_tensor.unsqueeze(0).to(device))
            prediction = torch.argmax(logits, dim=1)[0].to("cpu")

            comparison = build_comparison_image(
                sample["sample_id"],
                image_tensor,
                target,
                prediction,
                row["lane_iou"],
            )

            output_path = visualization_dir / (
                f"{group_name}_{rank:02d}_{sample['sample_id']}.png"
            )
            comparison.save(output_path)
            print("  Saved:", output_path)

    print()
    print("Summary CSV:", summary_path)
    print("Per-image lane IoU CSV:", per_image_path)
    print("Visualizations:", visualization_dir)


if __name__ == "__main__":
    main()
