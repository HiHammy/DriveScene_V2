#!/usr/bin/env python3
"""Patch smoke_test_clrernet_bdd.py for decoded BDD paths + segment packer."""

from pathlib import Path

ROOT = Path.home() / "DriveScene"
TARGET = ROOT / "src/v2/smoke_test_clrernet_bdd.py"
BACKUP = ROOT / "src/v2/smoke_test_clrernet_bdd.py.pre_segment_backup"

text = TARGET.read_text()

if not BACKUP.exists():
    BACKUP.write_text(text)
    print("Created backup:", BACKUP)

old_import = """from clrernet_bdd_linear_pack import (  # noqa: E402
    DriveScenePackCLRNetInputs,
)
"""

new_import = """from clrernet_bdd_segment_pack import (  # noqa: E402
    DriveScenePackCLRNetInputs,
)
from bdd_lane_geometry import (  # noqa: E402
    densify_bdd_poly2d,
    scale_xy,
    y_direction_changes,
)
"""

if old_import in text:
    text = text.replace(old_import, new_import)
elif "from clrernet_bdd_segment_pack import" not in text:
    raise RuntimeError("Could not find expected old packer import.")

old_block = """        points = get_points(obj)

        if len(points) < 2:
            continue

        raw_candidate_count += 1

        scaled = [
            (
                x
                * TARGET_W
                / original_w,
                y
                * TARGET_H
                / original_h,
            )
            for x, y in points
        ]

        ordered = make_descending_y(
            scaled
        )

        if ordered is None:
            non_monotonic_count += 1
            continue

        lanes.append(
            flatten_points(ordered)
        )
"""

new_block = """        poly2d = obj.get("poly2d", [])

        if len(poly2d) < 2:
            continue

        raw_candidate_count += 1

        try:
            decoded = densify_bdd_poly2d(
                poly2d
            )
        except (ValueError, RuntimeError):
            non_monotonic_count += 1
            continue

        decoded = scale_xy(
            decoded,
            sx=TARGET_W / original_w,
            sy=TARGET_H / original_h,
        )

        if y_direction_changes(decoded) > 0:
            non_monotonic_count += 1
            continue

        lanes.append(
            decoded.reshape(-1).tolist()
        )
"""

if old_block in text:
    text = text.replace(old_block, new_block)
elif "decoded = densify_bdd_poly2d(" not in text:
    raise RuntimeError("Could not find expected old BDD geometry block.")

TARGET.write_text(text)

print("Patched:", TARGET)
print("New path: BDD C/L -> decoded visible curve -> segment-aware 72-row targets")
