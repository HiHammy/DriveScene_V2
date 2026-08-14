import argparse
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


DEFAULT_MANIFEST = (
    ROOT
    / "data/manifests/v2/bdd100k_lane_split.csv"
)


class V2LaneSegmentationDataset(Dataset):
    def __init__(
        self,
        manifest_path=DEFAULT_MANIFEST,
        split="train",
        image_size=(288, 512),
        lane_width=6,
        limit=None,
    ):
        self.image_size = image_size
        self.lane_width = lane_width
        self.samples = []

        manifest_path = Path(manifest_path)

        with manifest_path.open(newline="") as f:
            reader = csv.DictReader(f)

            for row in reader:
                if row["split"] == split:
                    self.samples.append(row)

        if limit is not None:
            self.samples = self.samples[:limit]

        if not self.samples:
            raise ValueError(
                f"No samples found for split: {split}"
            )

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        row = self.samples[index]

        image_path = ROOT / row["image_path"]
        label_path = ROOT / row["label_path"]

        image = Image.open(
            image_path
        ).convert("RGB")

        # Reproduce the original V1 four-class target:
        #
        # 0 = background
        # 1 = drivable
        # 2 = alternative
        # 3 = lane
        mask, _ = build_mask_for_sample(
            image_path=image_path,
            label_path=label_path,
            lane_width=self.lane_width,
        )

        height, width = self.image_size

        # Match V1 preprocessing exactly.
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


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
    )

    parser.add_argument(
        "--split",
        choices=[
            "train",
            "dev",
            "holdout",
        ],
        default="train",
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=4,
    )

    parser.add_argument(
        "--height",
        type=int,
        default=288,
    )

    parser.add_argument(
        "--width",
        type=int,
        default=512,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=32,
    )

    args = parser.parse_args()

    dataset = V2LaneSegmentationDataset(
        manifest_path=args.manifest,
        split=args.split,
        image_size=(
            args.height,
            args.width,
        ),
        limit=args.limit,
    )

    loader = DataLoader(
        dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
    )

    print("Split:", args.split)
    print("Samples:", len(dataset))
    print(
        "Image size:",
        (args.height, args.width),
    )
    print(
        "Batch size:",
        args.batch_size,
    )

    batches_seen = 0

    for batch in loader:
        batches_seen += 1

        print(
            f"Batch {batches_seen}:",
            batch["image"].shape,
            batch["mask"].shape,
        )

        print(
            "  Mask classes:",
            torch.unique(
                batch["mask"]
            ).tolist(),
        )

    print()
    print("Smoke test complete.")
    print(
        "Batches processed:",
        batches_seen,
    )


if __name__ == "__main__":
    main()