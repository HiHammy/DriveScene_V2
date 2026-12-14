"""Phase 3 Gate 1: validate the ego-centric occupancy-grid geometry contract.

This script deliberately uses exact nuScenes annotations and ego pose.  It does
NOT evaluate monocular occupancy accuracy.  Its job is to prove that metric
ego-frame coordinates map into the Phase 3 grid without axis/sign/origin or
off-by-one mistakes before learned measurements are fused.
"""
from pathlib import Path
import csv
import json

import cv2
import numpy as np
from nuscenes.nuscenes import NuScenes
from nuscenes.utils.data_classes import Box
from pyquaternion import Quaternion

from phase3_occupancy_grid import OccupancyGridSpec


ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "configs" / "v2" / "phase3_occupancy.json"
OUTDIR = ROOT / "results" / "v2" / "phase3_grid_geometry"


def load_config():
    with CONFIG_PATH.open() as f:
        return json.load(f)


def make_grid_spec(config):
    g = config["grid"]
    return OccupancyGridSpec(
        x_min_m=g["x_forward_min_m"],
        x_max_m=g["x_forward_max_m"],
        y_min_m=g["y_left_min_m"],
        y_max_m=g["y_left_max_m"],
        resolution_m=g["resolution_m"],
    )


def global_to_ego(points_global, ego_pose):
    """Transform 3xN GLOBAL points into ego coordinates at CAM_FRONT time."""
    points = np.asarray(points_global, dtype=np.float64)
    one_point = points.ndim == 1
    if one_point:
        points = points[:, None]

    if points.shape[0] != 3:
        raise ValueError("points_global must have shape (3,) or (3,N)")

    t_global_ego = np.asarray(ego_pose["translation"], dtype=np.float64)[:, None]
    R_global_from_ego = Quaternion(ego_pose["rotation"]).rotation_matrix
    out = R_global_from_ego.T @ (points - t_global_ego)
    return out[:, 0] if one_point else out


def synthetic_contract_tests(spec):
    cases = [
        ("near_right_boundary", 0.0, -25.0, True, 0, 0),
        ("ten_m_centerline", 10.0, 0.0, True, 20, 50),
        ("far_left_inside", 79.999, 24.999, True, 159, 99),
        ("behind_ego", -0.001, 0.0, False, None, None),
        ("far_boundary_excluded", 80.0, 0.0, False, None, None),
        ("left_boundary_excluded", 10.0, 25.0, False, None, None),
    ]

    rows = []
    for name, x, y, expected_valid, expected_row, expected_col in cases:
        row, col, valid = spec.ego_xy_to_grid(x, y)
        valid = bool(valid)

        if valid != expected_valid:
            raise AssertionError(
                f"{name}: valid={valid}, expected={expected_valid}"
            )

        entry = {
            "name": name,
            "x_forward_m": x,
            "y_left_m": y,
            "valid": valid,
            "row": int(row),
            "col": int(col),
        }

        if valid:
            if int(row) != expected_row or int(col) != expected_col:
                raise AssertionError(
                    f"{name}: got {(int(row), int(col))}, "
                    f"expected {(expected_row, expected_col)}"
                )

            center_x, center_y = spec.grid_to_ego_center(row, col)
            row2, col2, valid2 = spec.ego_xy_to_grid(center_x, center_y)

            if not bool(valid2) or int(row2) != int(row) or int(col2) != int(col):
                raise AssertionError(f"{name}: cell-center round trip failed")

            entry.update(
                {
                    "cell_center_x_m": float(center_x),
                    "cell_center_y_m": float(center_y),
                    "quantization_error_x_m": float(abs(center_x - x)),
                    "quantization_error_y_m": float(abs(center_y - y)),
                }
            )

        rows.append(entry)

    return rows


def category_color(category):
    if category.startswith("vehicle."):
        return (40, 40, 220)
    if category.startswith("human."):
        return (40, 160, 240)
    return (180, 80, 120)


def grid_to_display(spec, row, col, scale):
    """Natural BEV display: forward=up, ego-left=display-left."""
    px = (spec.cols - 1 - int(col)) * scale + scale // 2
    py = (spec.rows - 1 - int(row)) * scale + scale // 2
    return px, py


def draw_first_frame_bev(spec, actor_rows, frame_name):
    scale = 5
    h = spec.rows * scale
    w = spec.cols * scale
    image = np.full((h, w, 3), 245, dtype=np.uint8)

    # 10 m guide lines.
    for x in np.arange(0.0, spec.x_max_m + 1e-9, 10.0):
        if x >= spec.x_max_m:
            continue
        row, _, valid = spec.ego_xy_to_grid(x, 0.0)
        if not bool(valid):
            continue
        _, py = grid_to_display(spec, row, spec.cols // 2, scale)
        cv2.line(image, (0, py), (w - 1, py), (215, 215, 215), 1)
        cv2.putText(
            image,
            f"{int(x)}m",
            (4, max(12, py - 3)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.36,
            (90, 90, 90),
            1,
            cv2.LINE_AA,
        )

    # Ego centerline y=0.
    _, center_col, valid = spec.ego_xy_to_grid(0.0, 0.0)
    if bool(valid):
        px, _ = grid_to_display(spec, 0, center_col, scale)
        cv2.line(image, (px, 0), (px, h - 1), (180, 180, 180), 1)

    for actor in actor_rows:
        color = category_color(actor["category"])
        corners = np.asarray(actor["footprint_grid_rc"], dtype=np.int32)

        if corners.shape == (4, 2) and np.all(corners[:, 0] >= 0):
            pts = np.asarray(
                [
                    grid_to_display(spec, int(r), int(c), scale)
                    for r, c in corners
                ],
                dtype=np.int32,
            )
            cv2.polylines(image, [pts], True, color, 2, cv2.LINE_AA)

        if actor["in_grid"]:
            px, py = grid_to_display(
                spec,
                actor["row"],
                actor["col"],
                scale,
            )
            cv2.circle(image, (px, py), 4, color, -1, cv2.LINE_AA)

    # Ego marker: x=0, y=0 is on the lower boundary; draw just inside.
    ego_x = w // 2
    ego_y = h - 8
    cv2.circle(image, (ego_x, ego_y), 6, (30, 30, 30), -1)
    cv2.arrowedLine(
        image,
        (ego_x, ego_y - 3),
        (ego_x, ego_y - 45),
        (30, 30, 30),
        2,
        tipLength=0.25,
    )

    cv2.putText(
        image,
        "LEFT (+y)",
        (8, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (30, 30, 30),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        image,
        "RIGHT (-y)",
        (w - 95, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (30, 30, 30),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        image,
        "FORWARD +x",
        (w // 2 - 48, 18),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (30, 30, 30),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        image,
        frame_name,
        (8, h - 12),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (70, 70, 70),
        1,
        cv2.LINE_AA,
    )

    return image


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)

    config = load_config()
    spec = make_grid_spec(config)
    synthetic = synthetic_contract_tests(spec)

    dev_tokens = {s["token"] for s in config["development_scenes"]}
    consumed_names = set(config["consumed_phase2_holdout_scenes"])

    if consumed_names & {s["name"] for s in config["development_scenes"]}:
        raise AssertionError("Consumed Phase 2 holdout leaked into Phase 3 development")

    nusc = NuScenes(
        version=config["dataset"].split("nuScenes ")[-1],
        dataroot=config["dataroot"],
        verbose=False,
    )

    samples = [s for s in nusc.sample if s["scene_token"] in dev_tokens]
    if not samples:
        raise RuntimeError("No Phase 3 development samples found")

    mapped_rows = []
    quant_x = []
    quant_y = []
    quant_xy = []
    camera_sign_checks = 0
    camera_sign_agree = 0
    first_frame_actors = None
    first_frame_name = None

    print("=" * 88)
    print("PHASE 3 GATE 1 — EGO-CENTRIC GRID GEOMETRY CONTRACT")
    print("=" * 88)
    print("Grid shape:", spec.shape)
    print("Resolution:", spec.resolution_m, "m/cell")
    print(
        "Bounds: x_forward=[%.1f, %.1f) m, y_left=[%.1f, %.1f) m"
        % (spec.x_min_m, spec.x_max_m, spec.y_min_m, spec.y_max_m)
    )
    print("Development scenes:", [s["name"] for s in config["development_scenes"]])
    print("Consumed Phase 2 holdout used: NO")
    print()

    for frame_index, sample in enumerate(samples):
        cam_token = sample["data"]["CAM_FRONT"]
        cam_data = nusc.get("sample_data", cam_token)
        ego_pose = nusc.get("ego_pose", cam_data["ego_pose_token"])

        _, camera_boxes, _ = nusc.get_sample_data(cam_token)
        camera_box_by_token = {b.token: b for b in camera_boxes}

        actor_rows = []

        for ann_token in sample["anns"]:
            ann = nusc.get("sample_annotation", ann_token)
            center_ego = global_to_ego(ann["translation"], ego_pose)
            x_forward = float(center_ego[0])
            y_left = float(center_ego[1])

            row, col, valid = spec.ego_xy_to_grid(x_forward, y_left)
            valid = bool(valid)

            footprint_grid = np.full((4, 2), -1, dtype=np.int64)
            box_global = Box(
                ann["translation"],
                ann["size"],
                Quaternion(ann["rotation"]),
                name=ann["category_name"],
                token=ann_token,
            )
            footprint_ego = global_to_ego(box_global.bottom_corners(), ego_pose)
            frow, fcol, fvalid = spec.ego_xy_to_grid(
                footprint_ego[0],
                footprint_ego[1],
            )
            if np.all(fvalid):
                footprint_grid[:, 0] = frow
                footprint_grid[:, 1] = fcol

            if valid:
                center_x, center_y = spec.grid_to_ego_center(row, col)
                ex = abs(float(center_x) - x_forward)
                ey = abs(float(center_y) - y_left)
                exy = float(np.hypot(ex, ey))

                if ex > spec.resolution_m / 2 + 1e-12:
                    raise AssertionError("x quantization exceeded half-cell bound")
                if ey > spec.resolution_m / 2 + 1e-12:
                    raise AssertionError("y quantization exceeded half-cell bound")

                row2, col2, valid2 = spec.ego_xy_to_grid(center_x, center_y)
                if (
                    not bool(valid2)
                    or int(row2) != int(row)
                    or int(col2) != int(col)
                ):
                    raise AssertionError("real point cell-center round trip failed")

                quant_x.append(ex)
                quant_y.append(ey)
                quant_xy.append(exy)

                mapped_rows.append(
                    {
                        "sample_token": sample["token"],
                        "annotation_token": ann_token,
                        "category": ann["category_name"],
                        "x_forward_m": x_forward,
                        "y_left_m": y_left,
                        "row": int(row),
                        "col": int(col),
                        "cell_center_x_m": float(center_x),
                        "cell_center_y_m": float(center_y),
                        "quantization_error_m": exy,
                    }
                )

            cam_box = camera_box_by_token.get(ann_token)
            if cam_box is not None:
                cam_x_right = float(cam_box.center[0])
                cam_z_forward = float(cam_box.center[2])

                if (
                    cam_z_forward > 1.0
                    and abs(cam_x_right) > 0.25
                    and abs(y_left) > 0.25
                ):
                    camera_sign_checks += 1
                    # Camera +X is image-right; ego +Y is vehicle-left.
                    if np.sign(cam_x_right) == np.sign(-y_left):
                        camera_sign_agree += 1

            actor_rows.append(
                {
                    "category": ann["category_name"],
                    "in_grid": valid,
                    "row": int(row),
                    "col": int(col),
                    "footprint_grid_rc": footprint_grid.tolist(),
                }
            )

        if first_frame_actors is None:
            first_frame_actors = actor_rows
            first_frame_name = sample["token"]

        if (frame_index + 1) % 25 == 0 or frame_index + 1 == len(samples):
            print(
                f"Processed {frame_index + 1}/{len(samples)} CAM_FRONT frames "
                f"| mapped centers={len(mapped_rows)}"
            )

    if not quant_xy:
        raise RuntimeError("No annotation centers landed inside the Phase 3 grid")

    sign_rate = (
        camera_sign_agree / camera_sign_checks
        if camera_sign_checks
        else float("nan")
    )

    # Exact left/right convention should agree for essentially every non-center
    # object visible in CAM_FRONT.  A failure here would imply an axis/sign bug.
    if camera_sign_checks == 0 or sign_rate < 0.995:
        raise AssertionError(
            f"camera/ego left-right sign agreement too low: "
            f"{camera_sign_agree}/{camera_sign_checks}"
        )

    summary = {
        "gate": "Phase 3 Gate 1 — grid geometry contract",
        "dataset": config["dataset"],
        "development_scenes": [s["name"] for s in config["development_scenes"]],
        "consumed_phase2_holdout_reused": False,
        "grid": {
            "shape_rows_cols": list(spec.shape),
            "x_forward_bounds_m": [spec.x_min_m, spec.x_max_m],
            "y_left_bounds_m": [spec.y_min_m, spec.y_max_m],
            "resolution_m": spec.resolution_m,
            "row_semantics": "near-to-far +x",
            "col_semantics": "right-to-left +y",
        },
        "synthetic_tests": synthetic,
        "real_data": {
            "cam_front_frames": len(samples),
            "mapped_annotation_centers": len(mapped_rows),
            "max_abs_quantization_x_m": float(np.max(quant_x)),
            "max_abs_quantization_y_m": float(np.max(quant_y)),
            "max_planar_quantization_error_m": float(np.max(quant_xy)),
            "mean_planar_quantization_error_m": float(np.mean(quant_xy)),
            "theoretical_half_cell_axis_bound_m": spec.resolution_m / 2,
            "theoretical_half_cell_diagonal_bound_m": float(
                np.sqrt(2) * spec.resolution_m / 2
            ),
            "camera_ego_left_right_sign_checks": camera_sign_checks,
            "camera_ego_left_right_sign_agree": camera_sign_agree,
            "camera_ego_left_right_sign_agreement": sign_rate,
        },
        "claim_boundary": (
            "This gate validates only coordinate/grid bookkeeping using exact "
            "nuScenes geometry. It is not an occupancy-accuracy result and does "
            "not use monocular predictions."
        ),
    }

    summary_path = OUTDIR / "grid_geometry_summary.json"
    with summary_path.open("w") as f:
        json.dump(summary, f, indent=2)

    csv_path = OUTDIR / "mapped_annotation_centers.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=mapped_rows[0].keys())
        writer.writeheader()
        writer.writerows(mapped_rows)

    bev = draw_first_frame_bev(spec, first_frame_actors, first_frame_name)
    bev_path = OUTDIR / "first_frame_exact_geometry_bev.png"
    if not cv2.imwrite(str(bev_path), bev):
        raise RuntimeError(f"Failed to save {bev_path}")

    print()
    print("SYNTHETIC CONTRACT TESTS: PASS")
    print("Real mapped annotation centers:", len(mapped_rows))
    print(
        "Max axis quantization error:",
        f"x={np.max(quant_x):.6f} m",
        f"y={np.max(quant_y):.6f} m",
    )
    print(
        "Max planar quantization error:",
        f"{np.max(quant_xy):.6f} m",
    )
    print(
        "Camera/ego left-right sign agreement:",
        f"{camera_sign_agree}/{camera_sign_checks}",
        f"({100.0 * sign_rate:.3f}%)",
    )
    print("Consumed Phase 2 holdout used: NO")
    print()
    print("Saved:", summary_path)
    print("Saved:", csv_path)
    print("Saved:", bev_path)
    print()
    print("PHASE 3 GATE 1: PASS")


if __name__ == "__main__":
    main()
