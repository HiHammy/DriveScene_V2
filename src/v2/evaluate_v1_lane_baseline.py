import csv
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset


ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = ROOT / "src"

sys.path.insert(0, str(SRC_DIR))

from build_road_masks import build_mask_for_sample
from road_segmentation_model import get_device
from road_segmentation_pretrained_model import PretrainedDeepLabV3


MANIFEST_PATH = Path(
    "data/manifests/v2/bdd100k_lane_split.csv"
)

CHECKPOINT_PATH = Path(
    "models/road_segmentation_deeplabv3_best.pt"
)

IMAGE_SIZE = (288, 512)
NUM_CLASSES = 4

CLASS_NAMES = [
    "background",
    "drivable",
    "alternative",
    "lane",
]


class V1BaselineDataset(Dataset):
    def __init__(
        self,
        manifest_path,
        split="dev",
        image_size=IMAGE_SIZE,
        lane_width=6,
    ):
        self.image_size = image_size
        self.lane_width = lane_width
        self.samples = []

        with manifest_path.open() as f:
            reader = csv.DictReader(f)

            for row in reader:
                if row["split"] == split:
                    self.samples.append(row)

        if not self.samples:
            raise ValueError(
                f"No samples found for split: {split}"
            )

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        row = self.samples[index]

        image_path = Path(row["image_path"])
        label_path = Path(row["label_path"])

        image = Image.open(
            image_path
        ).convert("RGB")

        mask, _ = build_mask_for_sample(
            image_path=image_path,
            label_path=label_path,
            lane_width=self.lane_width,
        )

        height, width = self.image_size

        image = image.resize(
            (width, height),
            Image.Resampling.BILINEAR,
        )

        mask = mask.resize(
            (width, height),
            Image.Resampling.NEAREST,
        )

        image_array = (
            np.array(
                image,
                dtype=np.float32,
            )
            / 255.0
        )

        mask_array = np.array(
            mask,
            dtype=np.int64,
        )

        image_tensor = torch.from_numpy(
            image_array
        ).permute(2, 0, 1)

        mask_tensor = torch.from_numpy(
            mask_array
        ).long()

        return {
            "sample_id": row["sample_id"],
            "image": image_tensor,
            "mask": mask_tensor,
        }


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

    confusion_matrix += batch_matrix.cpu()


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
        "foreground_mean_iou": (
            foreground_mean_iou
        ),
        "class_iou": class_iou.tolist(),
    }


def main():
    device = get_device()

    dataset = V1BaselineDataset(
        manifest_path=MANIFEST_PATH,
        split="dev",
        image_size=IMAGE_SIZE,
        lane_width=6,
    )

    loader = DataLoader(
        dataset,
        batch_size=8,
        shuffle=False,
        num_workers=0,
    )

    checkpoint = torch.load(
        CHECKPOINT_PATH,
        map_location="cpu",
        weights_only=False,
    )

    model = PretrainedDeepLabV3(
        num_classes=NUM_CLASSES,
    )

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model = model.to(device)
    model.eval()

    confusion_matrix = torch.zeros(
        NUM_CLASSES,
        NUM_CLASSES,
        dtype=torch.long,
    )

    processed = 0

    print("Device:", device)
    print("Samples:", len(dataset))
    print("Image size:", IMAGE_SIZE)
    print("Batch size:", loader.batch_size)
    print(
        "Checkpoint epoch:",
        checkpoint.get("global_epoch"),
    )

    with torch.inference_mode():
        for batch in loader:
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)

            logits = model(images)

            predictions = logits.argmax(
                dim=1
            )

            update_confusion_matrix(
                confusion_matrix,
                predictions,
                masks,
            )

            processed += images.shape[0]

            if (
                processed % 100 == 0
                or processed == len(dataset)
            ):
                print(
                    f"Processed "
                    f"{processed}/{len(dataset)}"
                )

    metrics = calculate_metrics(
        confusion_matrix
    )

    print("\nV1 DeepLabV3 baseline")
    print("--------------------")

    print(
        "Pixel accuracy:",
        f"{metrics['pixel_accuracy']:.4f}",
    )

    print(
        "Mean IoU:",
        f"{metrics['mean_iou']:.4f}",
    )

    print(
        "Foreground mean IoU:",
        f"{metrics['foreground_mean_iou']:.4f}",
    )

    print("\nClass IoU")

    for class_name, iou in zip(
        CLASS_NAMES,
        metrics["class_iou"],
    ):
        print(
            f"{class_name:12s}: "
            f"{iou:.4f}"
        )


if __name__ == "__main__":
    main()