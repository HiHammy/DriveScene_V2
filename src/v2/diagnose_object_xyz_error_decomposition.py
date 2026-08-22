from pathlib import Path
import csv
import json

import numpy as np
from nuscenes.nuscenes import NuScenes


ROOT = Path(__file__).resolve().parents[2]
DATAROOT = Path("/home/michael/datasets/nuscenes")

INPUT_CSV = (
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
    / "phase2_object_metric_xyz"
)


def mae(values):
    return float(
        np.mean(
            np.abs(
                np.asarray(values, dtype=np.float64)
            )
        )
    )


def mean_norm(vectors):
    arr = np.asarray(
        vectors,
        dtype=np.float64,
    )

    return float(
        np.mean(
            np.linalg.norm(
                arr,
                axis=1,
            )
        )
    )


def median_norm(vectors):
    arr = np.asarray(
        vectors,
        dtype=np.float64,
    )

    return float(
        np.median(
            np.linalg.norm(
                arr,
                axis=1,
            )
        )
    )


def main():
    with open(INPUT_CSV) as f:
        rows = list(
            csv.DictReader(f)
        )

    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    sample_cache = {}

    pixel_offsets = []

    angular_errors = []
    depth_only_errors = []
    combined_errors = []

    angular_x_errors = []
    angular_y_errors = []

    depth_only_z_errors = []

    output_rows = []

    for row in rows:
        sample_token = row["sample_token"]

        if sample_token not in sample_cache:
            sample = nusc.get(
                "sample",
                sample_token,
            )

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
                dtype=np.float64,
            )

            sample_cache[sample_token] = K

        K = sample_cache[sample_token]

        fx = float(K[0, 0])
        fy = float(K[1, 1])
        cx = float(K[0, 2])
        cy = float(K[1, 2])

        true_x = float(row["true_x_m"])
        true_y = float(row["true_y_m"])
        true_z = float(row["true_z_m"])

        pred_z = float(row["pred_z_m"])

        anchor_u = float(row["anchor_u"])
        anchor_v = float(row["anchor_v"])

        # --------------------------------------------------
        # Projection of the TRUE 3D box center.
        # --------------------------------------------------

        true_u = (
            fx * true_x / true_z
            + cx
        )

        true_v = (
            fy * true_y / true_z
            + cy
        )

        pixel_offset = float(
            np.hypot(
                anchor_u - true_u,
                anchor_v - true_v,
            )
        )

        pixel_offsets.append(
            pixel_offset
        )

        # --------------------------------------------------
        # A. ANGULAR / PIXEL-ANCHOR ERROR ONLY
        #
        # Use our current 2D anchor, but give it the
        # PERFECT true object-center Z.
        # --------------------------------------------------

        oracle_x = (
            (anchor_u - cx)
            * true_z
            / fx
        )

        oracle_y = (
            (anchor_v - cy)
            * true_z
            / fy
        )

        angular_dx = (
            oracle_x - true_x
        )

        angular_dy = (
            oracle_y - true_y
        )

        angular_error = np.array(
            [
                angular_dx,
                angular_dy,
                0.0,
            ],
            dtype=np.float64,
        )

        angular_errors.append(
            angular_error
        )

        angular_x_errors.append(
            angular_dx
        )

        angular_y_errors.append(
            angular_dy
        )

        # --------------------------------------------------
        # B. DEPTH ERROR ONLY
        #
        # Use the PERFECT projected 3D-center pixel,
        # but retain our predicted depth.
        # --------------------------------------------------

        depth_x = (
            (true_u - cx)
            * pred_z
            / fx
        )

        depth_y = (
            (true_v - cy)
            * pred_z
            / fy
        )

        depth_dx = (
            depth_x - true_x
        )

        depth_dy = (
            depth_y - true_y
        )

        depth_dz = (
            pred_z - true_z
        )

        depth_error = np.array(
            [
                depth_dx,
                depth_dy,
                depth_dz,
            ],
            dtype=np.float64,
        )

        depth_only_errors.append(
            depth_error
        )

        depth_only_z_errors.append(
            depth_dz
        )

        # --------------------------------------------------
        # C. CURRENT COMBINED METHOD
        # --------------------------------------------------

        pred_x = float(
            row["pred_x_m"]
        )

        pred_y = float(
            row["pred_y_m"]
        )

        combined_error = np.array(
            [
                pred_x - true_x,
                pred_y - true_y,
                pred_z - true_z,
            ],
            dtype=np.float64,
        )

        combined_errors.append(
            combined_error
        )

        output_rows.append(
            {
                "sample_token": sample_token,
                "annotation_token": row[
                    "annotation_token"
                ],
                "category": row["category"],

                "bbox_center_u": anchor_u,
                "bbox_center_v": anchor_v,

                "true_center_u": true_u,
                "true_center_v": true_v,

                "pixel_anchor_offset_px": (
                    pixel_offset
                ),

                "angular_only_x_error_m": (
                    angular_dx
                ),

                "angular_only_y_error_m": (
                    angular_dy
                ),

                "depth_only_z_error_m": (
                    depth_dz
                ),

                "depth_only_xyz_error_m": float(
                    np.linalg.norm(
                        depth_error
                    )
                ),

                "combined_xyz_error_m": float(
                    np.linalg.norm(
                        combined_error
                    )
                ),
            }
        )

    angular_arr = np.asarray(
        angular_errors,
        dtype=np.float64,
    )

    depth_arr = np.asarray(
        depth_only_errors,
        dtype=np.float64,
    )

    combined_arr = np.asarray(
        combined_errors,
        dtype=np.float64,
    )

    summary = {
        "object_count": len(rows),

        "pixel_anchor": {
            "mean_offset_px": float(
                np.mean(pixel_offsets)
            ),
            "median_offset_px": float(
                np.median(pixel_offsets)
            ),
        },

        "angular_only_with_true_z": {
            "x_mae_m": mae(
                angular_x_errors
            ),
            "y_mae_m": mae(
                angular_y_errors
            ),
            "mean_xyz_error_m": mean_norm(
                angular_arr
            ),
            "median_xyz_error_m": median_norm(
                angular_arr
            ),
        },

        "depth_only_with_true_center_ray": {
            "z_mae_m": mae(
                depth_only_z_errors
            ),
            "mean_xyz_error_m": mean_norm(
                depth_arr
            ),
            "median_xyz_error_m": median_norm(
                depth_arr
            ),
        },

        "current_combined_method": {
            "mean_xyz_error_m": mean_norm(
                combined_arr
            ),
            "median_xyz_error_m": median_norm(
                combined_arr
            ),
        },

        "consumed_final_holdout_reused": False,
    }

    print("=" * 88)
    print("OBJECT-LEVEL XYZ ERROR DECOMPOSITION")
    print("=" * 88)

    print(
        "Objects:",
        summary["object_count"],
    )

    print()
    print("2D ANCHOR OFFSET")

    print(
        "  Mean bbox-center -> true-center offset:",
        f"{summary['pixel_anchor']['mean_offset_px']:.2f} px",
    )

    print(
        "  Median offset:",
        f"{summary['pixel_anchor']['median_offset_px']:.2f} px",
    )

    print()
    print("A. PIXEL/ANGULAR ERROR ONLY")
    print("   Current 2D anchor + PERFECT true Z")

    print(
        "  X MAE:",
        f"{summary['angular_only_with_true_z']['x_mae_m']:.3f} m",
    )

    print(
        "  Y MAE:",
        f"{summary['angular_only_with_true_z']['y_mae_m']:.3f} m",
    )

    print(
        "  Mean XYZ error:",
        f"{summary['angular_only_with_true_z']['mean_xyz_error_m']:.3f} m",
    )

    print()
    print("B. DEPTH ERROR ONLY")
    print("   PERFECT true-center ray + predicted Z")

    print(
        "  Z MAE:",
        f"{summary['depth_only_with_true_center_ray']['z_mae_m']:.3f} m",
    )

    print(
        "  Mean XYZ error:",
        f"{summary['depth_only_with_true_center_ray']['mean_xyz_error_m']:.3f} m",
    )

    print()
    print("C. CURRENT COMBINED METHOD")

    print(
        "  Mean XYZ error:",
        f"{summary['current_combined_method']['mean_xyz_error_m']:.3f} m",
    )

    print(
        "  Median XYZ error:",
        f"{summary['current_combined_method']['median_xyz_error_m']:.3f} m",
    )

    csv_path = (
        OUTDIR
        / "object_xyz_error_decomposition_samples.csv"
    )

    with open(
        csv_path,
        "w",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=output_rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(
            output_rows
        )

    summary_path = (
        OUTDIR
        / "object_xyz_error_decomposition_summary.json"
    )

    with open(
        summary_path,
        "w",
    ) as f:
        json.dump(
            summary,
            f,
            indent=2,
        )

    print()
    print("Saved:", csv_path)
    print("Saved:", summary_path)

    print()
    print(
        "FINAL CONSUMED HOLDOUT WAS NOT REUSED."
    )


if __name__ == "__main__":
    main()
