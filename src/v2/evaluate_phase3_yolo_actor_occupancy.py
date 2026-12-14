"""Phase 3 Gate 3B: YOLOv8m-driven actor OCCUPIED measurements.

This replaces Gate 3A's exact 2D actor-region scaffolding with the actual
standard V1 YOLOv8m detector while preserving the frozen Phase 2 metric-depth
measurement contract.

Pipeline
--------
CAM_FRONT image
  -> standard YOLOv8m detector (V1 operating point)
  -> detected actor 2D box
  -> frozen Phase 2 robust central-patch metric depth
  -> camera XYZ
  -> camera-to-ego transform
  -> one OCCUPIED-EVIDENCE grid cell

The one-cell representation is deliberate. Phase 2 measures an
object-associated visible surface, not a trustworthy physical center or full
actor extent. Phase 4/5 may later infer persistent center/state/extent.

Evaluation uses exact nuScenes annotations only as scoring truth:
- 2D IoU + class-compatible association for actor coverage,
- continuous predicted ego XY vs matched exact actor ground footprint,
- predicted occupied cell vs union of exact visible actor footprint cells.

No tracker is used. The consumed Phase 2 final holdout is never used.
"""
from pathlib import Path
import csv
import json
import time
from collections import defaultdict

import cv2
import numpy as np
import torch
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.geometry_utils import BoxVisibility
from scipy.optimize import linear_sum_assignment
from shapely.geometry import Point
from ultralytics import YOLO

import evaluate_phase3_depth_only_free_space as base
import evaluate_phase3_actor_occupied_measurements as gate3a


ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(
    "/home/michael/DriveScene/models/v1/yolov8m.pt"
)
OUTDIR = (
    ROOT
    / "results"
    / "v2"
    / "phase3_yolo_actor_occupancy"
)

CONFIDENCE = 0.20
NMS_IOU = 0.50
IMAGE_SIZE = 1280
MIN_BOX_SIDE_PX = 12.0
MATCH_IOU = 0.50

YOLO_CLASS_IDS = [0, 1, 2, 3, 5, 6, 7]

YOLO_NAMES = {
    0: "person",
    1: "bicycle",
    2: "car",
    3: "motorcycle",
    5: "bus",
    6: "train",
    7: "truck",
}


def class_compatible(yolo_class_id, nuscenes_category):
    if yolo_class_id == 0:
        return nuscenes_category.startswith(
            "human.pedestrian."
        )

    if yolo_class_id == 1:
        return nuscenes_category == "vehicle.bicycle"

    if yolo_class_id == 2:
        return nuscenes_category == "vehicle.car"

    if yolo_class_id == 3:
        return nuscenes_category == "vehicle.motorcycle"

    if yolo_class_id == 5:
        return nuscenes_category.startswith("vehicle.bus.")

    if yolo_class_id == 6:
        # nuScenes mini has no train category expected here.
        return False

    if yolo_class_id == 7:
        return nuscenes_category in {
            "vehicle.truck",
            "vehicle.trailer",
            "vehicle.construction",
        }

    return False


def bbox_iou(a, b):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b

    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)

    iw = max(0.0, ix2 - ix1)
    ih = max(0.0, iy2 - iy1)
    inter = iw * ih

    area_a = max(0.0, ax2 - ax1) * max(
        0.0,
        ay2 - ay1,
    )
    area_b = max(0.0, bx2 - bx1) * max(
        0.0,
        by2 - by1,
    )

    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def associate_detections(detections, gt_rows):
    if not detections or not gt_rows:
        return {}, set(), set()

    cost = np.full(
        (len(detections), len(gt_rows)),
        1e6,
        dtype=np.float64,
    )

    for di, det in enumerate(detections):
        for gi, gt in enumerate(gt_rows):
            if not class_compatible(
                det["class_id"],
                gt["category"],
            ):
                continue

            iou = bbox_iou(
                det["bbox"],
                gt["bbox"],
            )
            cost[di, gi] = 1.0 - iou

    det_idx, gt_idx = linear_sum_assignment(cost)

    matches = {}
    matched_dets = set()
    matched_gts = set()

    for di, gi in zip(det_idx, gt_idx):
        if cost[di, gi] > (1.0 - MATCH_IOU):
            continue

        iou = 1.0 - cost[di, gi]
        matches[di] = {
            "gt_index": gi,
            "iou": float(iou),
        }
        matched_dets.add(di)
        matched_gts.add(gi)

    return matches, matched_dets, matched_gts


def safe_div(a, b):
    return float(a / b) if b else float("nan")


def summarize(rows):
    valid = [
        row for row in rows
        if row["measurement_valid"]
    ]
    matched_valid = [
        row for row in valid
        if row["matched_gt"]
    ]
    inside = [
        row for row in matched_valid
        if row["inside_matched_footprint"]
    ]

    distances = np.asarray(
        [
            row["distance_to_matched_footprint_m"]
            for row in matched_valid
        ],
        dtype=np.float64,
    )

    return {
        "detections": len(rows),
        "valid_measurements": len(valid),
        "valid_measurement_rate": safe_div(
            len(valid),
            len(rows),
        ),
        "matched_valid_measurements": len(
            matched_valid
        ),
        "matched_measurement_inside_footprint_count": len(
            inside
        ),
        "matched_measurement_inside_footprint_rate": safe_div(
            len(inside),
            len(matched_valid),
        ),
        "matched_measurement_mean_distance_to_footprint_m": (
            float(np.mean(distances))
            if len(distances)
            else None
        ),
        "matched_measurement_median_distance_to_footprint_m": (
            float(np.median(distances))
            if len(distances)
            else None
        ),
        "matched_measurement_p90_distance_to_footprint_m": (
            float(np.percentile(distances, 90))
            if len(distances)
            else None
        ),
    }


def group_summary(rows, key):
    groups = defaultdict(list)
    for row in rows:
        groups[row[key]].append(row)

    return [
        {
            "group": group,
            **summarize(subset),
        }
        for group, subset in sorted(
            groups.items(),
            key=lambda item: str(item[0]),
        )
    ]


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(MODEL_PATH)

    config = base.load_config()
    spec = base.make_grid_spec(config)

    dev_names = {
        item["name"]
        for item in config["development_scenes"]
    }
    consumed_names = set(
        config["consumed_phase2_holdout_scenes"]
    )
    if dev_names & consumed_names:
        raise AssertionError(
            "Consumed Phase 2 holdout leaked"
        )

    dev_tokens = {
        item["token"]
        for item in config["development_scenes"]
    }

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [
        sample
        for sample in nusc.sample
        if sample["scene_token"] in dev_tokens
    ]

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA expected")

    depth_model, depth_checkpoint = (
        base.make_depth_model(
            Path("/home/michael/DriveScene"),
            "cuda",
        )
    )

    detector = YOLO(str(MODEL_PATH))

    detection_rows = []
    frame_rows = []

    total_gt_measurement_eligible = 0
    total_gt_matched = 0
    total_gt_matched_with_valid_measurement = 0

    print("=" * 96)
    print(
        "PHASE 3 GATE 3B — YOLOv8m ACTOR OCCUPIED MEASUREMENTS"
    )
    print("=" * 96)
    print("Frames:", len(samples))
    print("Detector:", MODEL_PATH)
    print("Confidence:", CONFIDENCE)
    print("NMS IoU:", NMS_IOU)
    print("Image size:", IMAGE_SIZE)
    print("Depth checkpoint:", depth_checkpoint)
    print("Consumed Phase 2 holdout used: NO")
    print()

    t0 = time.perf_counter()

    for frame_index, sample in enumerate(
        samples,
        start=1,
    ):
        cam_token = sample["data"]["CAM_FRONT"]
        cam_data = nusc.get(
            "sample_data",
            cam_token,
        )
        calib = nusc.get(
            "calibrated_sensor",
            cam_data["calibrated_sensor_token"],
        )
        ego_pose = nusc.get(
            "ego_pose",
            cam_data["ego_pose_token"],
        )

        image_path = (
            Path(config["dataroot"])
            / cam_data["filename"]
        )
        image = cv2.imread(str(image_path))
        if image is None:
            raise FileNotFoundError(image_path)

        height, width = image.shape[:2]
        K = np.asarray(
            calib["camera_intrinsic"],
            dtype=np.float64,
        )

        depth = base.predict_depth(
            depth_model,
            image,
        )

        result = detector.predict(
            source=image,
            conf=CONFIDENCE,
            iou=NMS_IOU,
            classes=YOLO_CLASS_IDS,
            device="cuda",
            imgsz=IMAGE_SIZE,
            verbose=False,
        )[0]

        detections = []
        if result.boxes is not None:
            boxes = result.boxes
            xyxy = boxes.xyxy.detach().cpu().numpy()
            confs = boxes.conf.detach().cpu().numpy()
            class_ids = (
                boxes.cls.detach()
                .cpu()
                .numpy()
                .astype(int)
            )

            for bbox, confidence, class_id in zip(
                xyxy,
                confs,
                class_ids,
            ):
                detections.append(
                    {
                        "bbox": tuple(
                            float(x) for x in bbox
                        ),
                        "confidence": float(confidence),
                        "class_id": int(class_id),
                        "class_name": YOLO_NAMES[
                            int(class_id)
                        ],
                    }
                )

        _, camera_boxes, _ = nusc.get_sample_data(
            cam_token,
            box_vis_level=BoxVisibility.ANY,
        )

        gt_rows = []
        exact_occupied = np.zeros(
            spec.shape,
            dtype=bool,
        )

        for camera_box in camera_boxes:
            ann = nusc.get(
                "sample_annotation",
                camera_box.token,
            )
            category = ann["category_name"]

            if not gate3a.eligible_category(category):
                continue

            polygon = gate3a.actor_polygon_ego(
                ann,
                ego_pose,
            )
            exact_occupied |= (
                gate3a.actor_grid_footprint(
                    polygon,
                    spec,
                )
            )

            bbox = gate3a.project_camera_box_to_2d(
                camera_box,
                K,
                width,
                height,
            )
            if bbox is None:
                continue

            x1, y1, x2, y2 = bbox
            measurement_eligible = (
                (x2 - x1) >= MIN_BOX_SIDE_PX
                and (y2 - y1) >= MIN_BOX_SIDE_PX
            )

            center_ego = gate3a.global_to_ego(
                ann["translation"],
                ego_pose,
            )

            gt_rows.append(
                {
                    "annotation_token": ann["token"],
                    "category": category,
                    "bbox": bbox,
                    "polygon": polygon,
                    "true_forward_m": float(
                        center_ego[0]
                    ),
                    "measurement_eligible": (
                        measurement_eligible
                    ),
                }
            )

        measurement_eligible_gt_indices = {
            index
            for index, row in enumerate(gt_rows)
            if row["measurement_eligible"]
        }
        total_gt_measurement_eligible += len(
            measurement_eligible_gt_indices
        )

        matches, _, matched_gts = (
            associate_detections(
                detections,
                gt_rows,
            )
        )

        total_gt_matched += len(
            matched_gts
            & measurement_eligible_gt_indices
        )

        predicted_occupied = np.zeros(
            spec.shape,
            dtype=bool,
        )

        matched_valid_gt_indices = set()

        for detection_index, detection in enumerate(
            detections
        ):
            x1, y1, x2, y2 = detection["bbox"]

            match = matches.get(detection_index)
            matched_gt = match is not None

            gt_row = (
                gt_rows[match["gt_index"]]
                if matched_gt
                else None
            )

            row = {
                "sample_token": sample["token"],
                "detection_index": detection_index,
                "class_id": detection["class_id"],
                "class_name": detection["class_name"],
                "confidence": detection["confidence"],
                "x1": x1,
                "y1": y1,
                "x2": x2,
                "y2": y2,
                "measurement_valid": False,
                "grid_valid": False,
                "pred_forward_m": float("nan"),
                "pred_left_m": float("nan"),
                "pred_up_m": float("nan"),
                "predicted_cell_on_any_exact_actor": False,
                "matched_gt": matched_gt,
                "matched_gt_iou": (
                    match["iou"]
                    if matched_gt
                    else float("nan")
                ),
                "matched_gt_category": (
                    gt_row["category"]
                    if matched_gt
                    else ""
                ),
                "matched_gt_range_bin_m": (
                    gate3a.range_bin(
                        gt_row["true_forward_m"]
                    )
                    if matched_gt
                    else ""
                ),
                "inside_matched_footprint": False,
                "distance_to_matched_footprint_m": float(
                    "nan"
                ),
            }

            if (
                (x2 - x1) < MIN_BOX_SIDE_PX
                or (y2 - y1) < MIN_BOX_SIDE_PX
            ):
                detection_rows.append(row)
                continue

            estimate = gate3a.robust_object_depth(
                depth,
                detection["bbox"],
            )
            if estimate is None:
                detection_rows.append(row)
                continue

            u, v, pred_z, _ = estimate
            p_ego = (
                gate3a.camera_measurement_to_ego(
                    u,
                    v,
                    pred_z,
                    K,
                    calib,
                )
            )

            pred_forward = float(p_ego[0])
            pred_left = float(p_ego[1])
            pred_up = float(p_ego[2])

            rr, cc, valid_grid = (
                spec.ego_xy_to_grid(
                    np.asarray(
                        [pred_forward],
                        dtype=np.float64,
                    ),
                    np.asarray(
                        [pred_left],
                        dtype=np.float64,
                    ),
                )
            )
            grid_valid = bool(valid_grid[0])

            cell_on_actor = False
            if grid_valid:
                predicted_occupied[
                    rr[0],
                    cc[0],
                ] = True
                cell_on_actor = bool(
                    exact_occupied[
                        rr[0],
                        cc[0],
                    ]
                )

            inside = False
            distance = float("nan")

            if matched_gt:
                point = Point(
                    pred_forward,
                    pred_left,
                )
                polygon = gt_row["polygon"]
                inside = bool(
                    polygon.covers(point)
                )
                distance = float(
                    polygon.distance(point)
                )

                if (
                    match["gt_index"]
                    in measurement_eligible_gt_indices
                ):
                    matched_valid_gt_indices.add(
                        match["gt_index"]
                    )

            row.update(
                {
                    "measurement_valid": True,
                    "grid_valid": grid_valid,
                    "pred_forward_m": pred_forward,
                    "pred_left_m": pred_left,
                    "pred_up_m": pred_up,
                    "predicted_cell_on_any_exact_actor": (
                        cell_on_actor
                    ),
                    "inside_matched_footprint": inside,
                    "distance_to_matched_footprint_m": (
                        distance
                    ),
                }
            )

            detection_rows.append(row)

        total_gt_matched_with_valid_measurement += len(
            matched_valid_gt_indices
        )

        pred_cells = int(
            np.count_nonzero(
                predicted_occupied
            )
        )
        true_pred_cells = int(
            np.count_nonzero(
                predicted_occupied
                & exact_occupied
            )
        )

        frame_rows.append(
            {
                "sample_token": sample["token"],
                "detections": len(detections),
                "gt_actor_regions": len(gt_rows),
                "gt_measurement_eligible": len(
                    measurement_eligible_gt_indices
                ),
                "gt_matched": len(matched_gts),
                "gt_matched_with_valid_measurement": len(
                    matched_valid_gt_indices
                ),
                "predicted_occupied_cells": pred_cells,
                "predicted_occupied_cells_on_exact_actor": (
                    true_pred_cells
                ),
                "occupied_measurement_cell_precision": safe_div(
                    true_pred_cells,
                    pred_cells,
                ),
            }
        )

        if (
            frame_index == 1
            or frame_index % 10 == 0
            or frame_index == len(samples)
        ):
            print(
                f"Processed {frame_index}/{len(samples)}"
                f" | det={len(detections)}"
                f" | GT eligible="
                f"{len(measurement_eligible_gt_indices)}"
                f" | matched-valid="
                f"{len(matched_valid_gt_indices)}"
                f" | cell_precision="
                f"{frame_rows[-1]['occupied_measurement_cell_precision']:.3f}",
                flush=True,
            )

    OUTDIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    detection_path = (
        OUTDIR / "per_detection_measurements.csv"
    )
    with detection_path.open(
        "w",
        newline="",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=detection_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(detection_rows)

    frame_path = (
        OUTDIR / "per_frame_actor_occupancy.csv"
    )
    with frame_path.open(
        "w",
        newline="",
    ) as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=frame_rows[0].keys(),
        )
        writer.writeheader()
        writer.writerows(frame_rows)

    frame_precision = np.asarray(
        [
            row["occupied_measurement_cell_precision"]
            for row in frame_rows
            if np.isfinite(
                row["occupied_measurement_cell_precision"]
            )
        ],
        dtype=np.float64,
    )

    overall = summarize(detection_rows)

    summary = {
        "gate": (
            "Phase 3 Gate 3B — YOLOv8m actor OCCUPIED measurements"
        ),
        "dataset": config["dataset"],
        "development_scenes": sorted(dev_names),
        "frames": len(samples),
        "detector": {
            "model": str(MODEL_PATH),
            "ultralytics_version": "8.4.69",
            "confidence": CONFIDENCE,
            "nms_iou": NMS_IOU,
            "imgsz": IMAGE_SIZE,
            "classes": YOLO_CLASS_IDS,
        },
        "metric_depth_checkpoint": str(depth_checkpoint),
        "consumed_phase2_holdout_reused": False,
        "overall_detection_measurements": overall,
        "gt_measurement_eligible_actors": (
            total_gt_measurement_eligible
        ),
        "gt_actors_matched_by_detector": total_gt_matched,
        "gt_actor_detector_match_rate": safe_div(
            total_gt_matched,
            total_gt_measurement_eligible,
        ),
        "gt_actors_matched_with_valid_3d_measurement": (
            total_gt_matched_with_valid_measurement
        ),
        "gt_actor_valid_3d_measurement_coverage": safe_div(
            total_gt_matched_with_valid_measurement,
            total_gt_measurement_eligible,
        ),
        "mean_frame_occupied_measurement_cell_precision": (
            float(np.mean(frame_precision))
            if len(frame_precision)
            else None
        ),
        "median_frame_occupied_measurement_cell_precision": (
            float(np.median(frame_precision))
            if len(frame_precision)
            else None
        ),
        "by_yolo_class": group_summary(
            detection_rows,
            "class_name",
        ),
        "by_matched_gt_range": group_summary(
            [
                row
                for row in detection_rows
                if row["matched_gt"]
            ],
            "matched_gt_range_bin_m",
        ),
        "elapsed_seconds": (
            time.perf_counter() - t0
        ),
        "claim_boundary": (
            "Gate 3B is detector-driven but still represents each actor "
            "as one object-associated occupied-evidence cell. Exact nuScenes "
            "annotations are used only for evaluation/association. It does "
            "not claim a full physical actor footprint or persistent state."
        ),
        "known_coverage_limit": (
            "Standard COCO YOLOv8m has no traffic-cone class, so cones are "
            "not expected to receive detector-driven occupied measurements."
        ),
    }

    summary_path = (
        OUTDIR
        / "yolo_actor_occupancy_summary.json"
    )
    with summary_path.open("w") as handle:
        json.dump(
            summary,
            handle,
            indent=2,
        )

    print()
    print("OVERALL")
    print(
        "GT measurement-eligible actors:",
        total_gt_measurement_eligible,
    )
    print(
        "Detector match rate:",
        summary["gt_actor_detector_match_rate"],
    )
    print(
        "Valid 3D actor coverage:",
        summary[
            "gt_actor_valid_3d_measurement_coverage"
        ],
    )
    print(
        "Matched measurement inside-footprint rate:",
        overall[
            "matched_measurement_inside_footprint_rate"
        ],
    )
    print(
        "Median matched distance to footprint:",
        overall[
            "matched_measurement_median_distance_to_footprint_m"
        ],
    )
    print(
        "Mean frame occupied-cell precision:",
        summary[
            "mean_frame_occupied_measurement_cell_precision"
        ],
    )
    print("Consumed Phase 2 holdout used: NO")
    print("Saved:", summary_path)
    print("Saved:", detection_path)
    print("Saved:", frame_path)


if __name__ == "__main__":
    main()
