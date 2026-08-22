import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes


DATAROOT = "/home/michael/datasets/nuscenes"


def global_to_camera(point_global, ego_pose, calibrated_sensor):
    """Transform one XYZ point from nuScenes global frame to camera frame."""

    p_global = np.asarray(point_global, dtype=float)

    # GLOBAL -> EGO
    t_global_ego = np.asarray(ego_pose["translation"], dtype=float)
    R_global_from_ego = Quaternion(
        ego_pose["rotation"]
    ).rotation_matrix

    p_ego = R_global_from_ego.T @ (p_global - t_global_ego)

    # EGO -> CAMERA
    t_ego_cam = np.asarray(
        calibrated_sensor["translation"],
        dtype=float,
    )
    R_ego_from_cam = Quaternion(
        calibrated_sensor["rotation"]
    ).rotation_matrix

    p_cam = R_ego_from_cam.T @ (p_ego - t_ego_cam)

    return p_cam


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=DATAROOT,
        verbose=False,
    )

    sample = nusc.sample[0]

    cam_token = sample["data"]["CAM_FRONT"]
    cam_data = nusc.get("sample_data", cam_token)

    ego_pose = nusc.get(
        "ego_pose",
        cam_data["ego_pose_token"],
    )

    calibrated_sensor = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )

    # Ask the official nuScenes devkit for annotation boxes
    # already transformed into this camera coordinate frame.
    _, official_boxes, _ = nusc.get_sample_data(cam_token)

    errors = []

    print("Comparing our transform against official nuScenes camera coordinates")
    print("=" * 72)

    for box in official_boxes:
        ann = nusc.get("sample_annotation", box.token)

        our_center = global_to_camera(
            ann["translation"],
            ego_pose,
            calibrated_sensor,
        )

        official_center = np.asarray(box.center, dtype=float)

        error = np.linalg.norm(our_center - official_center)
        errors.append(error)

        print()
        print("Category:", ann["category_name"])
        print("Our XYZ:     ", np.round(our_center, 9))
        print("Official XYZ:", np.round(official_center, 9))
        print("Difference [m]:", f"{error:.12f}")

    if not errors:
        raise RuntimeError("No official camera boxes returned.")

    print()
    print("=" * 72)
    print("Objects compared:", len(errors))
    print("Mean XYZ difference [m]:", f"{np.mean(errors):.12f}")
    print("Maximum XYZ difference [m]:", f"{np.max(errors):.12f}")


if __name__ == "__main__":
    main()
