from pathlib import Path
import csv
import json
import sys

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import LidarPointCloud


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

METRIC_REPO = (
    ROOT
    / "third_party"
    / "Depth-Anything-V2"
    / "metric_depth"
)

ADAPTED_CHECKPOINT = (
    ROOT
    / "models"
    / "v2"
    / "phase2_metric_depth_head_finetune_run2"
    / "epoch1_range_balanced.pth"
)

SPLIT_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_splits"
    / "nuscenes_metric_calibration_split.json"
)

OBJECT_CSV = (
    ROOT
    / "results"
    / "v2"
    / "phase2_object_metric_xyz"
    / "object_metric_xyz_samples.csv"
)

OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase2_visual_validation"
)

INPUT_SIZE = 518
MAX_DEPTH = 80.0

sys.path.insert(0, str(ROOT / "src" / "v2"))
sys.path.insert(0, str(METRIC_REPO))

import train_metric_depth_head_nuscenes as base
from depth_anything_v2.dpt import DepthAnythingV2


def add_title(image, title):
    canvas = image.copy()

    cv2.rectangle(
        canvas,
        (0, 0),
        (canvas.shape[1], 48),
        (0, 0, 0),
        -1,
    )

    cv2.putText(
        canvas,
        title,
        (14, 32),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    return canvas


def depth_to_color(depth):
    normalized = np.clip(
        depth / MAX_DEPTH,
        0.0,
        1.0,
    )

    image = (
        normalized * 255.0
    ).astype(np.uint8)

    return cv2.applyColorMap(
        image,
        cv2.COLORMAP_TURBO,
    )


@torch.no_grad()
def predict_depth(model, image):
    tensor, (h, w) = model.image2tensor(
        image,
        INPUT_SIZE,
    )

    pred = model(tensor)

    pred = F.interpolate(
        pred[:, None],
        size=(h, w),
        mode="bilinear",
        align_corners=True,
    )[0, 0]

    return pred.cpu().numpy()


def lidar_to_camera(
    nusc,
    lidar_token,
    cam_token,
    points,
):
    lidar_sd = nusc.get(
        "sample_data",
        lidar_token,
    )

    cam_sd = nusc.get(
        "sample_data",
        cam_token,
    )

    lidar_calib = nusc.get(
        "calibrated_sensor",
        lidar_sd["calibrated_sensor_token"],
    )

    lidar_pose = nusc.get(
        "ego_pose",
        lidar_sd["ego_pose_token"],
    )

    cam_calib = nusc.get(
        "calibrated_sensor",
        cam_sd["calibrated_sensor_token"],
    )

    cam_pose = nusc.get(
        "ego_pose",
        cam_sd["ego_pose_token"],
    )

    p = points.astype(
        np.float64
    ).copy()

    # LiDAR sensor -> ego @ LiDAR time.
    p = (
        Quaternion(
            lidar_calib["rotation"]
        ).rotation_matrix
        @ p
    )

    p += np.asarray(
        lidar_calib["translation"]
    )[:, None]

    # Ego @ LiDAR time -> global.
    p = (
        Quaternion(
            lidar_pose["rotation"]
        ).rotation_matrix
        @ p
    )

    p += np.asarray(
        lidar_pose["translation"]
    )[:, None]

    # Global -> ego @ camera time.
    p -= np.asarray(
        cam_pose["translation"]
    )[:, None]

    p = (
        Quaternion(
            cam_pose["rotation"]
        ).rotation_matrix.T
        @ p
    )

    # Ego -> camera.
    p -= np.asarray(
        cam_calib["translation"]
    )[:, None]

    p = (
        Quaternion(
            cam_calib["rotation"]
        ).rotation_matrix.T
        @ p
    )

    return p


def create_lidar_overlay(
    nusc,
    sample,
    image,
):
    cam_token = sample["data"][
        "CAM_FRONT"
    ]

    lidar_token = sample["data"][
        "LIDAR_TOP"
    ]

    lidar_sd = nusc.get(
        "sample_data",
        lidar_token,
    )

    pc = LidarPointCloud.from_file(
        str(
            DATAROOT
            / lidar_sd["filename"]
        )
    )

    points = lidar_to_camera(
        nusc,
        lidar_token,
        cam_token,
        pc.points[:3],
    )

    cam_sd = nusc.get(
        "sample_data",
        cam_token,
    )

    calib = nusc.get(
        "calibrated_sensor",
        cam_sd["calibrated_sensor_token"],
    )

    K = np.asarray(
        calib["camera_intrinsic"],
        dtype=np.float64,
    )

    z = points[2]

    valid = (
        np.isfinite(points).all(axis=0)
        & (z > 1.0)
        & (z <= MAX_DEPTH)
    )

    points = points[:, valid]
    z = points[2]

    projected = K @ points

    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    h, w = image.shape[:2]

    valid = (
        (u >= 0)
        & (u < w)
        & (v >= 0)
        & (v < h)
    )

    u = u[valid]
    v = v[valid]
    z = z[valid]

    overlay = image.copy()

    depth_index = (
        np.clip(
            z / MAX_DEPTH,
            0,
            1,
        )
        * 255
    ).astype(np.uint8)

    colors = cv2.applyColorMap(
        depth_index.reshape(-1, 1),
        cv2.COLORMAP_TURBO,
    ).reshape(-1, 3)

    for px, py, color in zip(
        u,
        v,
        colors,
    ):
        cv2.circle(
            overlay,
            (
                int(round(px)),
                int(round(py)),
            ),
            2,
            tuple(
                int(c)
                for c in color
            ),
            -1,
            cv2.LINE_AA,
        )

    return overlay


def project_xyz(K, x, y, z):
    if z <= 0:
        return None

    u = (
        K[0, 0] * x / z
        + K[0, 2]
    )

    v = (
        K[1, 1] * y / z
        + K[1, 2]
    )

    return (
        int(round(u)),
        int(round(v)),
    )


def create_object_overlay(
    nusc,
    sample,
    image,
    object_rows,
):
    overlay = image.copy()

    cam_token = sample["data"][
        "CAM_FRONT"
    ]

    cam_sd = nusc.get(
        "sample_data",
        cam_token,
    )

    calib = nusc.get(
        "calibrated_sensor",
        cam_sd["calibrated_sensor_token"],
    )

    K = np.asarray(
        calib["camera_intrinsic"],
        dtype=np.float64,
    )

    for row in object_rows:
        x1 = int(
            round(float(row["bbox_x1"]))
        )

        y1 = int(
            round(float(row["bbox_y1"]))
        )

        x2 = int(
            round(float(row["bbox_x2"]))
        )

        y2 = int(
            round(float(row["bbox_y2"]))
        )

        true_x = float(
            row["true_x_m"]
        )

        true_y = float(
            row["true_y_m"]
        )

        true_z = float(
            row["true_z_m"]
        )

        pred_x = float(
            row["pred_x_m"]
        )

        pred_y = float(
            row["pred_y_m"]
        )

        pred_z = float(
            row["pred_z_m"]
        )

        true_pixel = project_xyz(
            K,
            true_x,
            true_y,
            true_z,
        )

        pred_pixel = project_xyz(
            K,
            pred_x,
            pred_y,
            pred_z,
        )

        cv2.rectangle(
            overlay,
            (x1, y1),
            (x2, y2),
            (220, 220, 220),
            1,
        )

        if true_pixel is not None:
            cv2.circle(
                overlay,
                true_pixel,
                6,
                (0, 255, 0),
                -1,
            )

        if pred_pixel is not None:
            cv2.drawMarker(
                overlay,
                pred_pixel,
                (255, 0, 255),
                markerType=cv2.MARKER_TILTED_CROSS,
                markerSize=14,
                thickness=3,
            )

        if (
            true_pixel is not None
            and pred_pixel is not None
        ):
            cv2.line(
                overlay,
                true_pixel,
                pred_pixel,
                (255, 255, 255),
                1,
            )

        error = abs(
            pred_z - true_z
        )

        text = (
            f"GT {true_z:.1f}m  "
            f"Pred {pred_z:.1f}m  "
            f"|e| {error:.1f}m"
        )

        text_y = max(
            58,
            y1 - 6,
        )

        cv2.putText(
            overlay,
            text,
            (x1, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            overlay,
            text,
            (x1, text_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (0, 0, 0),
            1,
            cv2.LINE_AA,
        )

    cv2.putText(
        overlay,
        "GT center",
        (20, image.shape[0] - 48),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (0, 255, 0),
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        overlay,
        "Predicted metric anchor",
        (20, image.shape[0] - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 0, 255),
        2,
        cv2.LINE_AA,
    )

    return overlay


def create_top_down(
    object_rows,
    width,
    height,
):
    panel = np.full(
        (height, width, 3),
        245,
        dtype=np.uint8,
    )

    margin_left = 70
    margin_right = 30
    margin_top = 60
    margin_bottom = 55

    x_min = -25.0
    x_max = 25.0
    z_min = 0.0
    z_max = 80.0

    plot_w = (
        width
        - margin_left
        - margin_right
    )

    plot_h = (
        height
        - margin_top
        - margin_bottom
    )

    def to_pixel(x, z):
        px = (
            margin_left
            + (x - x_min)
            / (x_max - x_min)
            * plot_w
        )

        py = (
            margin_top
            + (
                1.0
                - (z - z_min)
                / (z_max - z_min)
            )
            * plot_h
        )

        return (
            int(round(px)),
            int(round(py)),
        )

    for z_grid in range(
        0,
        81,
        10,
    ):
        p1 = to_pixel(
            x_min,
            z_grid,
        )

        p2 = to_pixel(
            x_max,
            z_grid,
        )

        cv2.line(
            panel,
            p1,
            p2,
            (210, 210, 210),
            1,
        )

        cv2.putText(
            panel,
            f"{z_grid}m",
            (8, p1[1] + 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            (80, 80, 80),
            1,
            cv2.LINE_AA,
        )

    for x_grid in range(
        -20,
        21,
        10,
    ):
        p1 = to_pixel(
            x_grid,
            z_min,
        )

        p2 = to_pixel(
            x_grid,
            z_max,
        )

        cv2.line(
            panel,
            p1,
            p2,
            (220, 220, 220),
            1,
        )

    camera = to_pixel(
        0.0,
        0.0,
    )

    triangle = np.asarray(
        [
            (
                camera[0],
                camera[1] - 14,
            ),
            (
                camera[0] - 9,
                camera[1] + 8,
            ),
            (
                camera[0] + 9,
                camera[1] + 8,
            ),
        ],
        dtype=np.int32,
    )

    cv2.fillPoly(
        panel,
        [triangle],
        (0, 0, 0),
    )

    for row in object_rows:
        true_x = float(
            row["true_x_m"]
        )

        true_z = float(
            row["true_z_m"]
        )

        pred_x = float(
            row["pred_x_m"]
        )

        pred_z = float(
            row["pred_z_m"]
        )

        if not (
            x_min <= true_x <= x_max
            and z_min <= true_z <= z_max
        ):
            continue

        true_p = to_pixel(
            true_x,
            true_z,
        )

        pred_p = to_pixel(
            np.clip(
                pred_x,
                x_min,
                x_max,
            ),
            np.clip(
                pred_z,
                z_min,
                z_max,
            ),
        )

        cv2.line(
            panel,
            true_p,
            pred_p,
            (140, 140, 140),
            1,
        )

        cv2.circle(
            panel,
            true_p,
            6,
            (0, 180, 0),
            -1,
        )

        cv2.drawMarker(
            panel,
            pred_p,
            (180, 0, 180),
            markerType=cv2.MARKER_TILTED_CROSS,
            markerSize=14,
            thickness=3,
        )

    cv2.putText(
        panel,
        "Top-down camera frame: X lateral / Z forward",
        (20, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 0, 0),
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        panel,
        "GT",
        (width - 170, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 180, 0),
        2,
        cv2.LINE_AA,
    )

    cv2.putText(
        panel,
        "Pred",
        (width - 100, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (180, 0, 180),
        2,
        cv2.LINE_AA,
    )

    return panel


def choose_frames(rows):
    grouped = {}

    for row in rows:
        grouped.setdefault(
            row["sample_token"],
            [],
        ).append(row)

    frame_stats = []

    for token, frame_rows in grouped.items():
        if len(frame_rows) < 2:
            continue

        true_z = np.asarray(
            [
                float(r["true_z_m"])
                for r in frame_rows
            ]
        )

        errors = np.asarray(
            [
                abs(
                    float(r["pred_z_m"])
                    - float(r["true_z_m"])
                )
                for r in frame_rows
            ]
        )

        frame_stats.append(
            {
                "sample_token": token,
                "rows": frame_rows,
                "object_count": len(
                    frame_rows
                ),
                "median_true_z_m": float(
                    np.median(true_z)
                ),
                "mean_abs_z_error_m": float(
                    np.mean(errors)
                ),
            }
        )

    selected = []
    used = set()

    # Deterministic range coverage.
    targets = [
        ("near", 10.0),
        ("near_mid", 20.0),
        ("mid", 30.0),
        ("mid_far", 45.0),
        ("far", 65.0),
    ]

    for label, target in targets:
        candidates = [
            s
            for s in frame_stats
            if s["sample_token"]
            not in used
        ]

        best = min(
            candidates,
            key=lambda s: abs(
                s["median_true_z_m"]
                - target
            ),
        )

        best = dict(best)
        best["selection_reason"] = (
            f"{label}: frame median closest to {target:.0f} m"
        )

        selected.append(best)
        used.add(
            best["sample_token"]
        )

    remaining = [
        s
        for s in frame_stats
        if s["sample_token"]
        not in used
    ]

    worst = max(
        remaining,
        key=lambda s: s[
            "mean_abs_z_error_m"
        ],
    )

    worst = dict(worst)
    worst["selection_reason"] = (
        "difficult case: highest frame mean object Z error"
    )

    selected.append(worst)

    return selected


def main():
    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(SPLIT_PATH) as f:
        split = json.load(f)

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

    assert validation_tokens.isdisjoint(
        holdout_tokens
    )

    with open(OBJECT_CSV) as f:
        object_rows = list(
            csv.DictReader(f)
        )

    selected = choose_frames(
        object_rows
    )

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    for item in selected:
        sample = nusc.get(
            "sample",
            item["sample_token"],
        )

        assert (
            sample["scene_token"]
            in validation_tokens
        )

        assert (
            sample["scene_token"]
            not in holdout_tokens
        )

    device = (
        "cuda"
        if torch.cuda.is_available()
        else "cpu"
    )

    if device != "cuda":
        raise RuntimeError(
            "CUDA expected."
        )

    print("=" * 96)
    print("PHASE 2 — VISUAL VALIDATION PACKET")
    print("=" * 96)
    print("Device:", device)
    print("Selected examples:", len(selected))
    print("Consumed final holdout reused: NO")
    print()

    print("SELECTED FRAMES")

    for i, item in enumerate(
        selected,
        start=1,
    ):
        print(
            f"  {i}. "
            f"median object Z="
            f"{item['median_true_z_m']:.1f} m "
            f"| mean |Z error|="
            f"{item['mean_abs_z_error_m']:.1f} m "
            f"| objects={item['object_count']} "
            f"| {item['selection_reason']}"
        )

    print()
    print("Loading raw VKITTI model...")

    raw_model = base.make_model(
        device
    )

    print("Loading frozen adapted model...")

    adapted_model = DepthAnythingV2(
        encoder="vits",
        features=64,
        out_channels=[
            48,
            96,
            192,
            384,
        ],
        max_depth=MAX_DEPTH,
    )

    state = torch.load(
        ADAPTED_CHECKPOINT,
        map_location="cpu",
        weights_only=True,
    )

    adapted_model.load_state_dict(
        state
    )

    adapted_model = (
        adapted_model
        .to(device)
        .eval()
    )

    full_composites = []
    selection_output = []

    for index, item in enumerate(
        selected,
        start=1,
    ):
        sample = nusc.get(
            "sample",
            item["sample_token"],
        )

        cam_token = sample["data"][
            "CAM_FRONT"
        ]

        cam_sd = nusc.get(
            "sample_data",
            cam_token,
        )

        image_path = (
            DATAROOT
            / cam_sd["filename"]
        )

        image = cv2.imread(
            str(image_path)
        )

        if image is None:
            raise FileNotFoundError(
                image_path
            )

        raw_depth = predict_depth(
            raw_model,
            image,
        )

        adapted_depth = predict_depth(
            adapted_model,
            image,
        )

        rgb_panel = add_title(
            image,
            "A. CAM_FRONT RGB",
        )

        raw_panel = add_title(
            depth_to_color(
                raw_depth
            ),
            "B. Raw VKITTI depth — fixed 0-80 m scale",
        )

        adapted_panel = add_title(
            depth_to_color(
                adapted_depth
            ),
            "C. Adapted DriveScene depth — fixed 0-80 m scale",
        )

        lidar_panel = add_title(
            create_lidar_overlay(
                nusc,
                sample,
                image,
            ),
            "D. Projected LiDAR metric ground truth",
        )

        object_panel = add_title(
            create_object_overlay(
                nusc,
                sample,
                image,
                item["rows"],
            ),
            "E. Object metric geometry: GT vs predicted",
        )

        topdown_panel = create_top_down(
            item["rows"],
            image.shape[1],
            image.shape[0],
        )

        panels = [
            rgb_panel,
            raw_panel,
            adapted_panel,
            lidar_panel,
            object_panel,
            topdown_panel,
        ]

        target_w = 800
        target_h = 450

        panels = [
            cv2.resize(
                panel,
                (
                    target_w,
                    target_h,
                ),
                interpolation=cv2.INTER_AREA,
            )
            for panel in panels
        ]

        row1 = cv2.hconcat(
            panels[:3]
        )

        row2 = cv2.hconcat(
            panels[3:]
        )

        composite = cv2.vconcat(
            [
                row1,
                row2,
            ]
        )

        header = np.zeros(
            (
                85,
                composite.shape[1],
                3,
            ),
            dtype=np.uint8,
        )

        scene = nusc.get(
            "scene",
            sample["scene_token"],
        )

        line1 = (
            f"Example {index}/6 | "
            f"{scene['name']} | "
            f"{item['selection_reason']}"
        )

        line2 = (
            f"Vehicles={item['object_count']} | "
            f"median GT Z={item['median_true_z_m']:.1f} m | "
            f"mean object |Z error|="
            f"{item['mean_abs_z_error_m']:.1f} m"
        )

        cv2.putText(
            header,
            line1,
            (20, 34),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.putText(
            header,
            line2,
            (20, 68),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (220, 220, 220),
            2,
            cv2.LINE_AA,
        )

        composite = cv2.vconcat(
            [
                header,
                composite,
            ]
        )

        filename = (
            OUTDIR
            / f"example_{index:02d}.jpg"
        )

        cv2.imwrite(
            str(filename),
            composite,
            [
                cv2.IMWRITE_JPEG_QUALITY,
                94,
            ],
        )

        full_composites.append(
            composite
        )

        selection_output.append(
            {
                "example": index,
                "scene": scene["name"],
                "sample_token": (
                    item[
                        "sample_token"
                    ]
                ),
                "selection_reason": (
                    item[
                        "selection_reason"
                    ]
                ),
                "object_count": (
                    item[
                        "object_count"
                    ]
                ),
                "median_true_z_m": (
                    item[
                        "median_true_z_m"
                    ]
                ),
                "mean_abs_z_error_m": (
                    item[
                        "mean_abs_z_error_m"
                    ]
                ),
                "file": str(
                    filename
                ),
            }
        )

        print(
            f"Created {index}/6: "
            f"{filename}"
        )

    # ---------------------------------------------------------
    # Contact sheet
    # ---------------------------------------------------------

    thumbs = []

    for image in full_composites:
        scale = 0.42

        thumb = cv2.resize(
            image,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_AREA,
        )

        thumbs.append(
            thumb
        )

    # Ensure identical dimensions.
    thumb_h = min(
        x.shape[0]
        for x in thumbs
    )

    thumb_w = min(
        x.shape[1]
        for x in thumbs
    )

    thumbs = [
        cv2.resize(
            x,
            (
                thumb_w,
                thumb_h,
            ),
            interpolation=cv2.INTER_AREA,
        )
        for x in thumbs
    ]

    contact_rows = []

    for i in range(
        0,
        6,
        2,
    ):
        contact_rows.append(
            cv2.hconcat(
                [
                    thumbs[i],
                    thumbs[i + 1],
                ]
            )
        )

    contact = cv2.vconcat(
        contact_rows
    )

    contact_path = (
        OUTDIR
        / "phase2_visual_validation_contact_sheet.jpg"
    )

    cv2.imwrite(
        str(contact_path),
        contact,
        [
            cv2.IMWRITE_JPEG_QUALITY,
            94,
        ],
    )

    selection_path = (
        OUTDIR
        / "visual_validation_selection.json"
    )

    with open(
        selection_path,
        "w",
    ) as f:
        json.dump(
            {
                "selection_policy": (
                    "five deterministic frame-median "
                    "distance targets plus one highest-error "
                    "internal-validation frame"
                ),
                "fixed_depth_visualization_range_m": [
                    0,
                    80,
                ],
                "consumed_final_holdout_reused": False,
                "examples": (
                    selection_output
                ),
            },
            f,
            indent=2,
        )

    print()
    print("=" * 96)
    print("VISUAL VALIDATION PACKET COMPLETE")
    print("=" * 96)

    print()
    print(
        "CONTACT SHEET:",
        contact_path,
    )

    print()
    print("Full-resolution examples:")

    for i in range(
        1,
        7,
    ):
        print(
            f"  {OUTDIR / f'example_{i:02d}.jpg'}"
        )

    print()
    print(
        "Selection metadata:",
        selection_path,
    )

    print()
    print(
        "FINAL CONSUMED HOLDOUT WAS NOT REUSED."
    )

    print()
    print(
        "NEXT: visually inspect these images "
        "before running another metric diagnostic."
    )


if __name__ == "__main__":
    main()
