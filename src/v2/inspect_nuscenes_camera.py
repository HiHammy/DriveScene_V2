from pathlib import Path

from PIL import Image, ImageDraw
from nuscenes.nuscenes import NuScenes


DATAROOT = Path("/home/michael/datasets/nuscenes")
OUTPUT_DIR = Path("results/v2/phase2_camera_calibration")


def draw_cross(draw, x, y, size, color, width=4):
    draw.line((x - size, y, x + size, y), fill=color, width=width)
    draw.line((x, y - size, x, y + size), fill=color, width=width)


def main():
    nusc = NuScenes(
        version="v1.0-mini",
        dataroot=str(DATAROOT),
        verbose=False,
    )

    # Use the first synchronized keyframe in nuScenes mini.
    sample = nusc.sample[0]

    # Find its front-camera image.
    cam_token = sample["data"]["CAM_FRONT"]
    cam_data = nusc.get("sample_data", cam_token)

    # Get the physical calibration for that camera.
    calib = nusc.get(
        "calibrated_sensor",
        cam_data["calibrated_sensor_token"],
    )

    image_path = DATAROOT / cam_data["filename"]
    image = Image.open(image_path).convert("RGB")

    width, height = image.size
    image_center = (width / 2.0, height / 2.0)

    K = calib["camera_intrinsic"]
    principal_point = (K[0][2], K[1][2])

    draw = ImageDraw.Draw(image)

    # Image center.
    draw_cross(
        draw,
        int(round(image_center[0])),
        int(round(image_center[1])),
        size=20,
        color="lime",
    )

    # Calibrated optical principal point.
    draw_cross(
        draw,
        int(round(principal_point[0])),
        int(round(principal_point[1])),
        size=20,
        color="red",
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "cam_front_principal_point.jpg"
    image.save(output_path, quality=95)

    print("Input image:", image_path)
    print("Image size:", image.size)
    print("Image center:", image_center)
    print("Principal point:", principal_point)
    print("Offset from image center:",
          (principal_point[0] - image_center[0],
           principal_point[1] - image_center[1]))
    print("Saved overlay:", output_path)


if __name__ == "__main__":
    main()
