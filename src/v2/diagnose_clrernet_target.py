#!/usr/bin/env python3
import csv, json, sys
from pathlib import Path
import cv2
import numpy as np
from scipy.interpolate import InterpolatedUnivariateSpline

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "third_party/CLRerNet"))
from libs.utils.lane_utils import sample_lane

MANIFEST = ROOT / "data/manifests/v2/bdd100k_lane_split.csv"
SAMPLE_ID = "bb9071ac-9f4af9b1"
TARGET_W, TARGET_H, NUM_POINTS = 800, 320, 72
N_STRIPS = NUM_POINTS - 1
STRIP_SIZE = TARGET_H / N_STRIPS
SAMPLE_YS = np.arange(TARGET_H, -1, -STRIP_SIZE)

def get_objects(data):
    frames = data.get("frames", [])
    return frames[0].get("objects", []) if frames else data.get("objects", [])

def is_painted_lane(obj):
    c = obj.get("category", "")
    a = obj.get("attributes", {})
    return (
        c.startswith("lane/")
        and c not in ("lane/crosswalk", "lane/road curb")
        and a.get("direction") == "parallel"
    )

def get_points(obj):
    pts = []
    for p in obj.get("poly2d", []):
        if isinstance(p, list) and len(p) >= 2:
            pts.append((float(p[0]), float(p[1])))
    return pts

def make_descending_y(points):
    ys = np.array([p[1] for p in points])
    dy = np.diff(ys)
    if np.all(dy < 0):
        return points
    if np.all(dy > 0):
        return list(reversed(points))
    return None

def reproduce_preserving_rows(points):
    points = np.asarray(points, dtype=np.float64)
    x, y = points[:, 0], points[:, 1]
    interp = InterpolatedUnivariateSpline(
        y[::-1], x[::-1], k=min(3, len(points) - 1)
    )
    domain_min_y, domain_max_y = y.min(), y.max()
    extrap = np.polyfit(points[:2, 1], points[:2, 0], deg=1)

    values = []
    for row_index, sy in enumerate(SAMPLE_YS):
        if sy > domain_max_y:
            sx = float(np.polyval(extrap, sy))
            source = "bottom_extrap"
        elif sy >= domain_min_y:
            sx = float(interp(sy))
            source = "cubic_interp"
        else:
            continue
        values.append(
            dict(
                row_index=row_index,
                y=float(sy),
                x=sx,
                inside=(0 <= sx < TARGET_W),
                source=source,
            )
        )
    return values

def main():
    with MANIFEST.open() as f:
        rows = {r["sample_id"]: r for r in csv.DictReader(f)}

    row = rows[SAMPLE_ID]
    image_path = Path(row["image_path"])
    label_path = Path(row["label_path"])
    if not image_path.is_absolute():
        image_path = ROOT / image_path
    if not label_path.is_absolute():
        label_path = ROOT / label_path

    image = cv2.imread(str(image_path))
    if image is None:
        raise RuntimeError(f"Could not read image: {image_path}")
    h, w = image.shape[:2]

    with label_path.open() as f:
        data = json.load(f)

    print("=" * 72)
    print("CLRerNet target diagnostic:", SAMPLE_ID)
    print("Original image:", f"{w}x{h}", "| target:", f"{TARGET_W}x{TARGET_H}")
    print("=" * 72)

    lane_num = 0
    for obj in get_objects(data):
        if not is_painted_lane(obj):
            continue
        lane_num += 1
        points = get_points(obj)
        scaled = [(x * TARGET_W / w, y * TARGET_H / h) for x, y in points]
        ordered = make_descending_y(scaled)

        print()
        print("-" * 72)
        print(f"Lane {lane_num}: {obj.get('category')} | points={len(points)}")
        if ordered is None:
            print("SKIPPED: y is not monotonic")
            print("Scaled points:", [(round(x,2), round(y,2)) for x,y in scaled])
            continue

        print("Ordered points:", [(round(x,2), round(y,2)) for x,y in ordered])

        flat = []
        for x, y in ordered:
            flat.extend([x, y])

        try:
            xs_outside, xs_inside = sample_lane(flat, SAMPLE_YS, TARGET_W)
        except Exception as exc:
            print("sample_lane failed:", repr(exc))
            continue

        preserved = reproduce_preserving_rows(ordered)
        out = [v for v in preserved if not v["inside"]]

        print("Official counts: outside =", len(xs_outside), "| inside =", len(xs_inside))
        print("Preserved-row out-of-bounds count:", len(out))

        for v in out:
            print(
                f"  OUT row={v['row_index']:02d} "
                f"y={v['y']:.2f} x={v['x']:.2f} "
                f"source={v['source']}"
            )

        if out:
            positions = [i for i,v in enumerate(preserved) if not v["inside"]]
            if min(positions) > 0 and max(positions) < len(preserved) - 1:
                print("  >>> OUT-OF-BOUNDS SAMPLES OCCUR IN THE MIDDLE OF THE LANE")
                print("  >>> official outside+inside concatenation can reorder row correspondence")
            else:
                print("  Outside samples occur only at one end of the sampled lane.")
        else:
            print("  No out-of-bounds sampled x values.")

    print()
    print("Diagnostic complete.")

if __name__ == "__main__":
    main()
