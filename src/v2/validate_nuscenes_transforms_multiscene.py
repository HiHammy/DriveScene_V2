import numpy as np
from pyquaternion import Quaternion
from nuscenes.nuscenes import NuScenes

DATAROOT = "/home/michael/datasets/nuscenes"


def global_to_camera(point_global, ego_pose, calibrated_sensor):
    p_global = np.asarray(point_global, dtype=float)

    # GLOBAL -> EGO
    ego_translation = np.asarray(ego_pose["translation"], dtype=float)
    R_global_from_ego = Quaternion(
        ego_pose["rotation"]
    ).rotation_matrix

    p_ego = R_global_from_ego.T @ (
        p_global - ego_translation
    )

    # EGO -> CAMERA
    camera_translation = np.asarray(
        calibrated_sensor["translation"],
        dtype=float,
    )
    R_ego_from_camera = Quaternion(
        calibrated_sensor["rotation"]
    ).rotation_matrix

    p_camera = R_ego_from_camera.T @ (
        p_ego - camera_translation
    )

    return p_camera


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=DATAROOT,
        verbose=False,
    )

    errors = []
    samples_checked = 0
    scenes_seen = set()

    for sample in nusc.sample:
        cam_token = sample["data"]["CAM_FRONT"]

        cam_data = nusc.get(
            "sample_data",
            cam_token,
        )

        ego_pose = nusc.get(
            "ego_pose",
            cam_data["ego_pose_token"],
        )

        calibrated_sensor = nusc.get(
            "calibrated_sensor",
            cam_data["calibrated_sensor_token"],
        )

        # Official nuScenes boxes already transformed
        # into this camera coordinate frame.
        _, official_boxes, _ = nusc.get_sample_data(cam_token)

        for box in official_boxes:
            ann = nusc.get(
                "sample_annotation",
                box.token,
            )

            ours = global_to_camera(
                ann["translation"],
                ego_pose,
                calibrated_sensor,
            )

            official = np.asarray(
                box.center,
                dtype=float,
            )

            error = np.linalg.norm(
                ours - official
            )

            errors.append(error)

        samples_checked += 1
        scenes_seen.add(sample["scene_token"])

        if (
            samples_checked == 1
            or samples_checked % 50 == 0
            or samples_checked == len(nusc.sample)
        ):
            print(
                f"Processed {samples_checked}/{len(nusc.sample)} "
                f"CAM_FRONT keyframes"
            )

    if not errors:
        raise RuntimeError("No boxes were compared.")

    errors = np.asarray(errors)

    print()
    print("=" * 72)
    print("MULTI-SCENE TRANSFORM VALIDATION")
    print("=" * 72)
    print("Scenes checked:", len(scenes_seen))
    print("CAM_FRONT keyframes checked:", samples_checked)
    print("3D box centers compared:", len(errors))
    print()
    print("Mean XYZ difference [m]:",
          f"{errors.mean():.15f}")
    print("Median XYZ difference [m]:",
          f"{np.median(errors):.15f}")
    print("Maximum XYZ difference [m]:",
          f"{errors.max():.15f}")
    print()

    tolerance = 1e-9

    if errors.max() < tolerance:
        print("RESULT: PASS")
        print(
            f"All transforms agree with nuScenes "
            f"within {tolerance:.1e} m."
        )
    else:
        print("RESULT: FAIL")
        print(
            f"At least one transform exceeded "
            f"{tolerance:.1e} m."
        )


if __name__ == "__main__":
    main()
