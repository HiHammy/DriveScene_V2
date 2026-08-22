from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes


DATAROOT = Path("/home/michael/datasets/nuscenes")
OUTPUT_DIR = Path("results/v2/phase2_camera_calibration")


def global_to_camera(points_global, ego_pose, calib):
    """
    points_global: shape (3, N)
    """

    R_global_from_ego = Quaternion(
        ego_pose["rotation"]
    ).rotation_matrix

    points_ego = (
        R_global_from_ego.T
        @ (
            points_global
            - np.asarray(ego_pose["translation"])[:, None]
        )
    )

    R_ego_from_cam = Quaternion(
        calib["rotation"]
    ).rotation_matrix

    points_cam = (
        R_ego_from_cam.T
        @ (
            points_ego
            - np.asarray(calib["translation"])[:, None]
        )
    )

    return points_cam


def make_box_corners(annotation):
    """
    Construct the 8 corners of one nuScenes box in GLOBAL coordinates.

    nuScenes size order:
        width, length, height
    """

    width, length, height = annotation["size"]

    # Box corners centered at origin.
    # x = length direction
    # y = width direction
    # z = height direction
    x = length / 2.0 * np.array([
         1,  1,  1,  1,
        -1, -1, -1, -1,
    ])

    y = width / 2.0 * np.array([
         1, -1, -1,  1,
         1, -1, -1,  1,
    ])

    z = height / 2.0 * np.array([
         1,  1, -1, -1,
         1,  1, -1, -1,
    ])

    corners_local = np.vstack((x, y, z))

    # Rotate box into GLOBAL orientation.
    R_global_from_box = Quaternion(
        annotation["rotation"]
    ).rotation_matrix

    corners_global = R_global_from_box @ corners_local

    # Translate to GLOBAL box center.
    corners_global += np.asarray(
        annotation["translation"]
    )[:, None]

    return corners_global


def project_camera_points(points_cam, K):
    projected = K @ points_cam

    u = projected[0] / projected[2]
    v = projected[1] / projected[2]

    return np.vstack((u, v))


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    sample = nusc.sample[0]

    cam_token = sample["data"]["CAM_FRONT"]
    cam_data = nusc.get("sample_data", cam_token)

    ego_pose = nusc.get(
        "ego_pose",
        cam_data["ego_pose_token"],
    )

    calib = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )

    K = np.asarray(calib["camera_intrinsic"])

    image_path = DATAROOT / cam_data["filename"]
    image = Image.open(image_path).convert("RGB")

    # Find visible objects and choose nearest vehicle.
    candidates = []

    for ann_token in sample["anns"]:
        ann = nusc.get("sample_annotation", ann_token)

        if not ann["category_name"].startswith("vehicle."):
            continue

        center_global = np.asarray(
            ann["translation"],
            dtype=float,
        )[:, None]

        center_cam = global_to_camera(
            center_global,
            ego_pose,
            calib,
        )[:, 0]

        if center_cam[2] <= 0:
            continue

        p = K @ center_cam
        u = p[0] / p[2]
        v = p[1] / p[2]

        if 0 <= u < image.width and 0 <= v < image.height:
            candidates.append((center_cam[2], ann))

    if not candidates:
        raise RuntimeError("No visible vehicles found.")

    candidates.sort(key=lambda x: x[0])
    depth, ann = candidates[0]

    corners_global = make_box_corners(ann)

    corners_cam = global_to_camera(
        corners_global,
        ego_pose,
        calib,
    )

    if np.any(corners_cam[2] <= 0):
        raise RuntimeError(
            "Selected box crosses behind camera."
        )

    pixels = project_camera_points(
        corners_cam,
        K,
    )

    draw = ImageDraw.Draw(image)

    # Edge pairs between the 8 corners.
    edges = [
        # first face
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 0),

        # second face
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 4),

        # connections between faces
        (0, 4),
        (1, 5),
        (2, 6),
        (3, 7),
    ]

    for a, b in edges:
        xy = (
            float(pixels[0, a]),
            float(pixels[1, a]),
            float(pixels[0, b]),
            float(pixels[1, b]),
        )

        draw.line(
            xy,
            fill="magenta",
            width=5,
        )

    print("Selected:", ann["category_name"])
    print("Ground-truth box size [w,l,h] m:")
    print(np.round(ann["size"], 3))

    print()
    print("Center forward depth Z [m]:")
    print(f"{depth:.3f}")

    print()
    print("Projected corner pixels:")
    for i in range(8):
        print(
            i,
            f"({pixels[0, i]:.2f}, {pixels[1, i]:.2f})"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        OUTPUT_DIR
        / "cam_front_manual_3d_box.jpg"
    )

    image.save(
        output_path,
        quality=95,
    )

    print()
    print("Saved:", output_path)


if __name__ == "__main__":
    main()
