#!/usr/bin/env python3
"""One-step CLRerNet training smoke test on a real DriveScene BDD sample.

Goal:
BDD image -> BDD lane polylines -> DriveScene linear CLRerNet targets ->
CLRerNet forward loss -> backward -> AdamW optimizer step.

This is NOT an accuracy experiment. It is only an integration test.

For this smoke test, CLRerNet's optional 5-class auxiliary segmentation loss
is disabled. BDD can contain more than four painted lane instances, while the
official CULane auxiliary segmentation head assumes four lane classes plus
background. The structured lane detection losses remain enabled.
"""

import argparse
import csv
import importlib
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import torch
from mmengine.config import Config
from mmengine.registry import init_default_scope
from mmdet.registry import MODELS


ROOT = Path(__file__).resolve().parents[2]
THIRD_PARTY = ROOT / "third_party/CLRerNet"

# Make CLRerNet and DriveScene V2 modules importable.
sys.path.insert(
    0,
    str(THIRD_PARTY),
)
sys.path.insert(
    0,
    str(ROOT / "src/v2"),
)


def install_nms_import_shim_if_needed():
    """Allow training imports when CLRerNet's CUDA-only NMS is unavailable.

    The upstream custom NMS is only used by test-time prediction/post-processing.
    This smoke test exercises training loss/backward only. If a real `nms`
    package is installed (for example on CUDA), it is used unchanged.
    """
    try:
        import nms  # noqa: F401
        return
    except ModuleNotFoundError:
        import types

        module = types.ModuleType("nms")

        def unavailable_nms(*args, **kwargs):
            raise RuntimeError(
                "CLRerNet's CUDA-only custom NMS was called, but this training "
                "smoke test only provides an import shim on systems where that "
                "extension is unavailable."
            )

        module.nms = unavailable_nms
        sys.modules["nms"] = module


install_nms_import_shim_if_needed()


from clrernet_bdd_segment_pack import (  # noqa: E402
    DriveScenePackCLRNetInputs,
)
from bdd_lane_geometry import (  # noqa: E402
    densify_bdd_poly2d,
    scale_xy,
    y_direction_changes,
)


MANIFEST = (
    ROOT
    / "data/manifests/v2/bdd100k_lane_split.csv"
)

BASE_MODEL_CONFIG = (
    THIRD_PARTY
    / "configs/clrernet/base_clrernet.py"
)

DEFAULT_SAMPLE_ID = (
    "bb9071ac-9f4af9b1"
)

TARGET_W = 800
TARGET_H = 320
MAX_LANES = 32


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--sample-id",
        default=DEFAULT_SAMPLE_ID,
    )

    parser.add_argument(
        "--device",
        choices=[
            "cpu",
            "mps",
            "cuda",
        ],
        default="cpu",
        help=(
            "CPU is the compatibility-first "
            "default for this one-step smoke test."
        ),
    )

    return parser.parse_args()


def register_clrernet_modules():
    modules = [
        "libs.models",
        "libs.datasets",
        "libs.core.bbox",
        "libs.core.anchor",
        "libs.core.hook",
    ]

    for module_name in modules:
        importlib.import_module(
            module_name
        )


def get_objects(data):
    frames = data.get(
        "frames",
        [],
    )

    if frames:
        return frames[0].get(
            "objects",
            [],
        )

    return data.get(
        "objects",
        [],
    )


def is_painted_lane(obj):
    category = obj.get(
        "category",
        "",
    )

    attrs = obj.get(
        "attributes",
        {},
    )

    return (
        category.startswith("lane/")
        and category
        != "lane/crosswalk"
        and category
        != "lane/road curb"
        and attrs.get("direction")
        == "parallel"
    )


def get_points(obj):
    points = []

    for p in obj.get(
        "poly2d",
        [],
    ):
        if (
            isinstance(p, list)
            and len(p) >= 2
        ):
            points.append(
                (
                    float(p[0]),
                    float(p[1]),
                )
            )

    return points


def make_descending_y(points):
    ys = np.asarray(
        [
            point[1]
            for point in points
        ],
        dtype=np.float64,
    )

    dy = np.diff(ys)

    if np.all(dy < 0):
        return points

    if np.all(dy > 0):
        return list(
            reversed(points)
        )

    return None


def flatten_points(points):
    flat = []

    for x, y in points:
        flat.extend(
            [
                float(x),
                float(y),
            ]
        )

    return flat


def resolve_path(path_text):
    path = Path(path_text)

    if not path.is_absolute():
        path = ROOT / path

    return path


def load_manifest_row(sample_id):
    with MANIFEST.open(
        newline=""
    ) as handle:
        rows = list(
            csv.DictReader(handle)
        )

    row = next(
        (
            item
            for item in rows
            if item["sample_id"]
            == sample_id
        ),
        None,
    )

    if row is None:
        raise RuntimeError(
            f"Sample not found: {sample_id}"
        )

    if row["split"] == "holdout":
        raise RuntimeError(
            "Refusing to use sealed holdout "
            f"sample: {sample_id}"
        )

    return row


def build_packed_sample(row):
    image_path = resolve_path(
        row["image_path"]
    )

    label_path = resolve_path(
        row["label_path"]
    )

    image = cv2.imread(
        str(image_path)
    )

    if image is None:
        raise RuntimeError(
            f"Could not read image: "
            f"{image_path}"
        )

    original_h, original_w = (
        image.shape[:2]
    )

    resized = cv2.resize(
        image,
        (
            TARGET_W,
            TARGET_H,
        ),
        interpolation=cv2.INTER_LINEAR,
    )

    with label_path.open() as handle:
        data = json.load(handle)

    lanes = []
    raw_candidate_count = 0
    non_monotonic_count = 0

    for obj in get_objects(data):
        if not is_painted_lane(obj):
            continue

        poly2d = obj.get("poly2d", [])

        if len(poly2d) < 2:
            continue

        raw_candidate_count += 1

        try:
            decoded = densify_bdd_poly2d(
                poly2d
            )
        except (ValueError, RuntimeError):
            non_monotonic_count += 1
            continue

        decoded = scale_xy(
            decoded,
            sx=TARGET_W / original_w,
            sy=TARGET_H / original_h,
        )

        if y_direction_changes(decoded) > 0:
            non_monotonic_count += 1
            continue

        lanes.append(
            decoded.reshape(-1).tolist()
        )

    results = dict(
        filename=str(
            image_path
        ),
        sub_img_name=row[
            "sample_id"
        ],
        img=resized,
        gt_points=lanes,
        id_classes=[
            1
            for _ in lanes
        ],
        id_instances=[
            index + 1
            for index
            in range(len(lanes))
        ],
        img_shape=resized.shape,
        ori_shape=image.shape,
        gt_masks=None,
    )

    packer = (
        DriveScenePackCLRNetInputs(
            meta_keys=[
                "filename",
                "sub_img_name",
                "ori_shape",
                "img_shape",
                "gt_points",
                "lanes",
            ],
            max_lanes=MAX_LANES,
            num_points=72,
            img_w=TARGET_W,
            img_h=TARGET_H,
        )
    )

    packed = packer.transform(
        results
    )

    return (
        packed,
        raw_candidate_count,
        non_monotonic_count,
    )


def build_model(device):
    register_clrernet_modules()
    init_default_scope("mmdet")

    cfg = Config.fromfile(
        str(BASE_MODEL_CONFIG)
    )

    model_cfg = cfg.model

    # No external pretrained download is needed
    # for an integration smoke test.
    model_cfg.backbone.pretrained = False

    # Official CLRerNet uses a 5-class
    # auxiliary segmentation loss designed
    # around four CULane lane instances.
    # Disable only that auxiliary term here.
    model_cfg.bbox_head.loss_seg.loss_weight = 0.0

    model = MODELS.build(
        model_cfg
    )

    model.to(device)
    model.train()

    return model


def main():
    args = parse_args()

    if (
        args.device == "mps"
        and not torch.backends.mps.is_available()
    ):
        raise RuntimeError(
            "MPS requested but unavailable."
        )

    device = torch.device(
        args.device
    )

    torch.manual_seed(42)

    print("=" * 72)
    print(
        "DriveScene CLRerNet one-step "
        "BDD training smoke test"
    )
    print("=" * 72)
    print(
        "Device:",
        device,
    )
    print(
        "Sample:",
        args.sample_id,
    )

    row = load_manifest_row(
        args.sample_id
    )

    (
        packed,
        raw_candidates,
        non_monotonic,
    ) = build_packed_sample(
        row
    )

    encoded = packed[
        "drivescene_encoded_lane_count"
    ]

    print(
        "Raw painted-lane candidates:",
        raw_candidates,
    )
    print(
        "Skipped non-monotonic:",
        non_monotonic,
    )
    print(
        "Encoded CLRerNet lanes:",
        encoded,
    )

    if encoded == 0:
        raise RuntimeError(
            "Smoke sample produced zero "
            "encoded lane targets."
        )

    print(
        "Packed image tensor:",
        tuple(
            packed["inputs"].shape
        ),
        packed["inputs"].dtype,
    )

    lane_tensor = (
        packed["data_samples"]
        .metainfo["lanes"]
    )

    print(
        "Lane target tensor:",
        tuple(
            lane_tensor.shape
        ),
    )

    print(
        "Building CLRerNet..."
    )

    model = build_model(
        device
    )

    trainable = sum(
        parameter.numel()
        for parameter
        in model.parameters()
        if parameter.requires_grad
    )

    print(
        "Trainable parameters:",
        f"{trainable:,}",
    )

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=6e-4,
    )

    raw_batch = dict(
        inputs=[
            packed["inputs"]
        ],
        data_samples=[
            packed[
                "data_samples"
            ]
        ],
    )

    batch = (
        model.data_preprocessor(
            raw_batch,
            training=True,
        )
    )

    print(
        "Preprocessed batch:",
        tuple(
            batch["inputs"].shape
        ),
        batch["inputs"].dtype,
        batch["inputs"].device,
    )

    optimizer.zero_grad(
        set_to_none=True
    )

    print(
        "Running forward loss..."
    )

    start = time.perf_counter()

    losses = model(
        **batch,
        mode="loss",
    )

    total_loss, log_vars = (
        model.parse_losses(
            losses
        )
    )

    forward_seconds = (
        time.perf_counter()
        - start
    )

    print(
        "Loss components:"
    )

    for name, value in log_vars.items():
        print(
            f"  {name}: "
            f"{float(value):.6f}"
        )

    if not torch.isfinite(
        total_loss
    ):
        raise RuntimeError(
            "Total loss is not finite."
        )

    print(
        "Running backward + "
        "optimizer step..."
    )

    backward_start = (
        time.perf_counter()
    )

    total_loss.backward()

    finite_grad_parameters = 0
    nonfinite_grad_parameters = 0

    for parameter in model.parameters():
        if parameter.grad is None:
            continue

        if torch.isfinite(
            parameter.grad
        ).all():
            finite_grad_parameters += 1
        else:
            nonfinite_grad_parameters += 1

    if nonfinite_grad_parameters:
        raise RuntimeError(
            "Found non-finite gradients in "
            f"{nonfinite_grad_parameters} "
            "parameters."
        )

    if finite_grad_parameters == 0:
        raise RuntimeError(
            "No parameter received a gradient."
        )

    optimizer.step()

    backward_seconds = (
        time.perf_counter()
        - backward_start
    )

    total_seconds = (
        time.perf_counter()
        - start
    )

    print()
    print("=" * 72)
    print("SMOKE TEST PASSED")
    print("=" * 72)
    print(
        "Forward:",
        f"{forward_seconds:.2f} s",
    )
    print(
        "Backward + optimizer:",
        f"{backward_seconds:.2f} s",
    )
    print(
        "Total model step:",
        f"{total_seconds:.2f} s",
    )
    print(
        "Parameters with finite gradients:",
        finite_grad_parameters,
    )
    print(
        "Pipeline proven:"
    )
    print(
        "BDD -> linear target adapter -> "
        "CLRerNet loss -> backward -> "
        "optimizer step"
    )
    print("=" * 72)


if __name__ == "__main__":
    main()
