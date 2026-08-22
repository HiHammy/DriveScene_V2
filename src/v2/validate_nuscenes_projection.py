from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes


DATAROOT = Path("/home/michael/datasets/nuscenes")
OUTPUT_DIR = Path("results/v2/phase2_camera_calibration")


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    sample = nusc.sample[0]

    # Get the front-camera record.
    cam_token = sample["data"]["CAM_FRONT"]
    cam_data = nusc.get("sample_data", cam_token)

    # Camera calibration: CAMERA relative to EGO.
    calib = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )

    # Vehicle pose: EGO relative to GLOBAL/WORLD.
    ego = nusc.get(
        "ego_pose",
        cam_data["ego_pose_token"],
    )

    K = np.array(calib["camera_intrinsic"], dtype=float)

    image_path = DATAROOT / cam_data["filename"]
    image = Image.open(image_path).convert("RGB")
    width, height = image.size

    candidates = []

    for ann_token in sample["anns"]:
        ann = nusc.get("sample_annotation", ann_token)

        # ---------------------------------------------------------
        # 1. Ground-truth object center in GLOBAL coordinates.
        # ---------------------------------------------------------
        p_global = np.array(ann["translation"], dtype=float)

        # ---------------------------------------------------------
        # 2. GLOBAL -> EGO
        #
        # ego["translation"] tells us where the car is globally.
        # ego["rotation"] tells us how the car is rotated globally.
        #
        # To go the opposite direction (global -> ego), subtract
        # the translation and apply the inverse rotation.
        # ---------------------------------------------------------
        R_global_from_ego = Quaternion(
            ego["rotation"]
        ).rotation_matrix

        p_ego = (
            R_global_from_ego.T
            @ (p_global - np.array(ego["translation"]))
        )

        # ---------------------------------------------------------
        # 3. EGO -> CAMERA
        #
        # calibrated_sensor gives CAMERA pose relative to EGO.
        # Again, we invert that transform.
        # ---------------------------------------------------------
        R_ego_from_cam = Quaternion(
            calib["rotation"]
        ).rotation_matrix

        p_cam = (
            R_ego_from_cam.T
            @ (p_ego - np.array(calib["translation"]))
        )

        # nuScenes camera coordinates:
        # x = right
        # y = down
        # z = forward
        #
        # Anything with z <= 0 is behind the camera.
        if p_cam[2] <= 0:
            continue

        # ---------------------------------------------------------
        # 4. CAMERA -> IMAGE
        #
        # [u']   [fx  0 cx] [X]
        # [v'] = [ 0 fy cy] [Y]
        # [w ]   [ 0  0  1] [Z]
        #
        # Then:
        # u = u'/w
        # v = v'/w
        # ---------------------------------------------------------
        pixel_h = K @ p_cam

        u = pixel_h[0] / pixel_h[2]
        v = pixel_h[1] / pixel_h[2]

        if 0 <= u < width and 0 <= v < height:
            candidates.append(
                {
                    "category": ann["category_name"],
                    "u": float(u),
                    "v": float(v),
                    "camera_xyz": p_cam,
                    "global_xyz": p_global,
                }
            )

    if not candidates:
        raise RuntimeError("No visible annotation centers found.")

    # Choose the nearest visible object center.
    target = min(candidates, key=lambda x: x["camera_xyz"][2])

    draw = ImageDraw.Draw(image)

    u = int(round(target["u"]))
    v = int(round(target["v"]))

    radius = 10

    draw.ellipse(
        (u - radius, v - radius, u + radius, v + radius),
        outline="magenta",
        width=5,
    )

    draw.line((u - 18, v, u + 18, v), fill="magenta", width=4)
    draw.line((u, v - 18, u, v + 18), fill="magenta", width=4)

    label = (
        f'{target["category"]} '
        f'Z={target["camera_xyz"][2]:.2f} m'
    )

    draw.text(
        (u + 15, v - 25),
        label,
        fill="magenta",
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "cam_front_manual_projection.jpg"
    image.save(output_path, quality=95)

    print("Visible annotation centers:", len(candidates))
    print()
    print("Selected object:", target["category"])
    print("Global XYZ [m]:", target["global_xyz"])
    print("Camera XYZ [m]:", target["camera_xyz"])
    print()
    print("Projected pixel (u, v):")
    print((target["u"], target["v"]))
    print()
    print("Forward camera depth Z [m]:")
    print(target["camera_xyz"][2])
    print()
    print("Saved:", output_path)


if __name__ == "__main__":
    main()
