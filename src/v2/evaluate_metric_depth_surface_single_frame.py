from pathlib import Path

import cv2
import numpy as np
from nuscenes.nuscenes import NuScenes


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

DEPTH_PATH = (
    ROOT
    / "results"
    / "v2"
    / "phase2_metric_depth_single"
    / "n015-2018-07-24-11-22-45+0800__CAM_FRONT__1532402927612460_raw_depth_meter.npy"
)


def patch_median(depth, u, v, radius=6):
    h, w = depth.shape

    cx = int(round(u))
    cy = int(round(v))

    x0 = max(0, cx - radius)
    x1 = min(w, cx + radius + 1)
    y0 = max(0, cy - radius)
    y1 = min(h, cy + radius + 1)

    patch = depth[y0:y1, x0:x1]

    if patch.size == 0:
        return None

    return float(np.median(patch))


def ray_box_entry_z(box):
    """
    Find where the camera ray through the projected 3D box center
    first intersects the oriented nuScenes box.

    The ray is parameterized so that:

        p_camera(t) = t * [X/Z, Y/Z, 1]

    Therefore t itself is camera-frame Z depth in meters.
    """

    center = np.asarray(box.center, dtype=float)

    if center[2] <= 0:
        return None

    # Ray through the 3D box center.
    # d_z = 1, so ray parameter t equals camera Z.
    ray_origin_cam = np.zeros(3, dtype=float)

    ray_direction_cam = np.array(
        [
            center[0] / center[2],
            center[1] / center[2],
            1.0,
        ],
        dtype=float,
    )

    # nuScenes Box rotation maps box-local coordinates -> camera.
    # Invert with transpose to move camera -> box-local.
    R_cam_from_box = box.rotation_matrix

    ray_origin_local = (
        R_cam_from_box.T
        @ (ray_origin_cam - center)
    )

    ray_direction_local = (
        R_cam_from_box.T
        @ ray_direction_cam
    )

    # nuScenes box size order is width, length, height.
    width, length, height = box.wlh

    # Box local convention:
    # x = length direction
    # y = width direction
    # z = height direction
    half_extent = np.array(
        [
            length / 2.0,
            width / 2.0,
            height / 2.0,
        ],
        dtype=float,
    )

    t_near = -np.inf
    t_far = np.inf

    eps = 1e-12

    # Standard ray / axis-aligned-box slab intersection,
    # performed after transforming the ray into box-local space.
    for axis in range(3):
        origin = ray_origin_local[axis]
        direction = ray_direction_local[axis]
        extent = half_extent[axis]

        if abs(direction) < eps:
            if origin < -extent or origin > extent:
                return None
            continue

        t1 = (-extent - origin) / direction
        t2 = ( extent - origin) / direction

        axis_near = min(t1, t2)
        axis_far = max(t1, t2)

        t_near = max(t_near, axis_near)
        t_far = min(t_far, axis_far)

        if t_near > t_far:
            return None

    if t_far <= 0:
        return None

    entry_t = t_near if t_near > 0 else t_far

    # Because ray_direction_cam[2] == 1,
    # entry_t is directly camera-frame Z.
    return float(entry_t)


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    sample = nusc.sample[0]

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
        dtype=float,
    )

    image_path = DATAROOT / cam_data["filename"]
    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(image_path)

    depth = np.load(DEPTH_PATH)

    if depth.shape != image.shape[:2]:
        raise RuntimeError(
            f"Depth/image shape mismatch: "
            f"{depth.shape} vs {image.shape[:2]}"
        )

    _, boxes, _ = nusc.get_sample_data(cam_token)

    rows = []

    for box in boxes:
        ann = nusc.get(
            "sample_annotation",
            box.token,
        )

        if not ann["category_name"].startswith("vehicle."):
            continue

        # Start with reasonably visible vehicles.
        if int(ann["visibility_token"]) < 3:
            continue

        X, Y, center_z = np.asarray(
            box.center,
            dtype=float,
        )

        if center_z <= 0 or center_z >= 80:
            continue

        pixel = K @ np.array(
            [X, Y, center_z],
            dtype=float,
        )

        u = float(pixel[0] / pixel[2])
        v = float(pixel[1] / pixel[2])

        if not (
            0 <= u < image.shape[1]
            and 0 <= v < image.shape[0]
        ):
            continue

        predicted_z = patch_median(
            depth,
            u,
            v,
            radius=6,
        )

        if predicted_z is None:
            continue

        surface_z = ray_box_entry_z(box)

        if surface_z is None:
            continue

        center_error = abs(
            predicted_z - center_z
        )

        surface_error = abs(
            predicted_z - surface_z
        )

        rows.append(
            {
                "category": ann["category_name"],
                "visibility": int(ann["visibility_token"]),
                "center_z": float(center_z),
                "surface_z": float(surface_z),
                "predicted_z": predicted_z,
                "center_error": center_error,
                "surface_error": surface_error,
            }
        )

    if not rows:
        raise RuntimeError("No usable vehicles found.")

    rows.sort(
        key=lambda r: r["surface_z"]
    )

    center_errors = np.asarray(
        [r["center_error"] for r in rows],
        dtype=float,
    )

    surface_errors = np.asarray(
        [r["surface_error"] for r in rows],
        dtype=float,
    )

    surface_relative_errors = np.asarray(
        [
            r["surface_error"] / r["surface_z"]
            for r in rows
        ],
        dtype=float,
    )

    print("=" * 102)
    print("METRIC DEPTH — BOX CENTER VS TRUE RAY/BOX SURFACE")
    print("=" * 102)

    print()
    print(
        f"{'#':>2}  "
        f"{'Category':<20} "
        f"{'Vis':>3} "
        f"{'Center Z':>9} "
        f"{'Surface Z':>10} "
        f"{'Pred Z':>9} "
        f"{'Center err':>11} "
        f"{'Surface err':>12}"
    )

    print("-" * 102)

    for idx, r in enumerate(rows, start=1):
        print(
            f"{idx:>2}  "
            f"{r['category']:<20} "
            f"{r['visibility']:>3} "
            f"{r['center_z']:>9.2f} "
            f"{r['surface_z']:>10.2f} "
            f"{r['predicted_z']:>9.2f} "
            f"{r['center_error']:>11.2f} "
            f"{r['surface_error']:>12.2f}"
        )

    print()
    print("Vehicles evaluated:", len(rows))

    print()
    print("OLD BOX-CENTER COMPARISON")
    print(
        "  MAE [m]:",
        f"{center_errors.mean():.3f}",
    )
    print(
        "  Median AE [m]:",
        f"{np.median(center_errors):.3f}",
    )

    print()
    print("RAY-TO-BOX-SURFACE COMPARISON")
    print(
        "  MAE [m]:",
        f"{surface_errors.mean():.3f}",
    )
    print(
        "  Median AE [m]:",
        f"{np.median(surface_errors):.3f}",
    )
    print(
        "  Mean relative error:",
        f"{100 * surface_relative_errors.mean():.2f}%",
    )

    print()
    print("Interpretation:")
    print(
        "Surface Z is the first intersection of the camera ray "
        "with the true oriented 3D nuScenes box."
    )
    print(
        "This is geometrically fairer than comparing a visible-surface "
        "depth estimate against the object's 3D box center."
    )
    print()
    print(
        "Caveat: the 3D annotation is still a cuboid approximation, "
        "and partial occlusion can cause the image pixel to see an "
        "occluder rather than the target object's surface."
    )


if __name__ == "__main__":
    main()
