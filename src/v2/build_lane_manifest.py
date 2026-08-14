import csv
import json
from collections import Counter
from pathlib import Path


IMAGE_DIR = Path("data/bdd100k_source/images/100k/val")
LABEL_DIR = Path("data/bdd100k_source/labels/100k/val")
OUTPUT_PATH = Path("data/manifests/v2/bdd100k_lane_manifest.csv")


def main():
    label_paths = sorted(LABEL_DIR.glob("*.json"))

    rows = []

    for index, label_path in enumerate(label_paths, start=1):
        sample_id = label_path.stem
        image_path = IMAGE_DIR / f"{sample_id}.jpg"

        if not image_path.exists():
            raise FileNotFoundError(
                f"Missing image for {sample_id}: {image_path}"
            )

        with label_path.open() as f:
            data = json.load(f)

        attributes = data.get("attributes") or {}

        scene = attributes.get("scene", "undefined")
        time_of_day = attributes.get("timeofday", "undefined")
        weather = attributes.get("weather", "undefined")

        lane_categories = Counter()
        lane_directions = Counter()
        lane_styles = Counter()

        lane_object_count = 0

        for obj in data["frames"][0]["objects"]:
            category = obj.get("category", "")

            if not category.startswith("lane/"):
                continue

            lane_object_count += 1
            lane_categories[category] += 1

            obj_attributes = obj.get("attributes") or {}

            lane_directions[
                obj_attributes.get("direction", "undefined")
            ] += 1

            lane_styles[
                obj_attributes.get("style", "undefined")
            ] += 1

        rows.append(
            {
                "sample_id": sample_id,
                "image_path": str(image_path),
                "label_path": str(label_path),
                "scene": scene,
                "timeofday": time_of_day,
                "weather": weather,
                "has_lane": int(lane_object_count > 0),
                "lane_object_count": lane_object_count,
                "single_white_count": lane_categories[
                    "lane/single white"
                ],
                "crosswalk_count": lane_categories[
                    "lane/crosswalk"
                ],
                "road_curb_count": lane_categories[
                    "lane/road curb"
                ],
                "double_yellow_count": lane_categories[
                    "lane/double yellow"
                ],
                "single_yellow_count": lane_categories[
                    "lane/single yellow"
                ],
                "double_white_count": lane_categories[
                    "lane/double white"
                ],
                "parallel_count": lane_directions["parallel"],
                "vertical_count": lane_directions["vertical"],
                "solid_count": lane_styles["solid"],
                "dashed_count": lane_styles["dashed"],
            }
        )

        if index % 1000 == 0:
            print(f"Processed {index}/{len(label_paths)} labels")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(rows[0].keys())

    with OUTPUT_PATH.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(rows)

    print()
    print("Manifest complete.")
    print("Samples:", len(rows))
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()