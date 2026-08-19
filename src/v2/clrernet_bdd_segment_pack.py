#!/usr/bin/env python3
"""BDD segment-aware CLRerNet target packer for DriveScene V2.

Key differences from the earlier adapter:
- NO bottom extrapolation;
- source geometry is already decoded from BDD poly2d C/L semantics;
- genuine samples stay at their actual CLRerNet row indices;
- rows outside the visible, in-image segment remain -1e5;
- only one contiguous run with >=2 valid rows is encoded.

The official third_party/CLRerNet repository remains unchanged.
"""

import math

import numpy as np
from mmcv.transforms import to_tensor
from mmcv.transforms.base import BaseTransform
from mmdet.registry import TRANSFORMS
from mmdet.structures import DetDataSample
from mmengine.structures import InstanceData


INVALID_X = -1e5


def _flat_to_xy(lane):
    lane = np.asarray(lane, dtype=np.float64)

    if lane.ndim != 1 or len(lane) < 4 or len(lane) % 2 != 0:
        raise ValueError("lane must be flat [x0,y0,x1,y1,...]")

    return np.stack((lane[0::2], lane[1::2]), axis=1)


def _strict_monotonic_xy(points, tol=1e-7):
    points = np.asarray(points, dtype=np.float64)

    if len(points) < 2:
        return None

    dy = np.diff(points[:, 1])
    significant = dy[np.abs(dy) > tol]

    if len(significant) == 0:
        return None

    if np.all(significant > 0):
        ordered = points[::-1].copy()
    elif np.all(significant < 0):
        ordered = points.copy()
    else:
        return None

    keep = np.r_[True, np.abs(np.diff(ordered[:, 1])) > tol]
    ordered = ordered[keep]

    if len(ordered) < 2:
        return None

    if not np.all(np.diff(ordered[:, 1]) < 0):
        return None

    return ordered


def _contiguous_runs(indices):
    indices = np.asarray(indices, dtype=np.int64)

    if len(indices) == 0:
        return []

    breaks = np.where(np.diff(indices) > 1)[0]
    starts = np.r_[0, breaks + 1]
    ends = np.r_[breaks, len(indices) - 1]

    return [
        indices[start : end + 1]
        for start, end in zip(starts, ends)
    ]


def sample_visible_segment_rows(lane, sample_ys, img_w):
    """Sample a decoded BDD path only where the visible path genuinely exists."""
    points = _flat_to_xy(lane)
    ordered = _strict_monotonic_xy(points)

    if ordered is None:
        return {"ok": False, "reason": "non_monotonic"}

    y_asc = ordered[::-1, 1]
    x_asc = ordered[::-1, 0]

    domain_min_y = float(y_asc[0])
    domain_max_y = float(y_asc[-1])

    in_domain = (
        (sample_ys >= domain_min_y)
        & (sample_ys <= domain_max_y)
    )

    sampled_xs = np.full(
        len(sample_ys),
        np.nan,
        dtype=np.float64,
    )

    if np.any(in_domain):
        sampled_xs[in_domain] = np.interp(
            sample_ys[in_domain],
            y_asc,
            x_asc,
        )

    valid_mask = (
        np.isfinite(sampled_xs)
        & (sampled_xs >= 0.0)
        & (sampled_xs < float(img_w))
    )

    valid_indices = np.flatnonzero(valid_mask)
    runs = _contiguous_runs(valid_indices)

    if len(runs) == 0:
        return {
            "ok": False,
            "reason": "zero_valid_rows",
            "ordered_points": ordered,
            "sampled_xs": sampled_xs,
            "valid_indices": valid_indices,
        }

    if len(runs) > 1:
        return {
            "ok": False,
            "reason": "multiple_valid_runs",
            "ordered_points": ordered,
            "sampled_xs": sampled_xs,
            "valid_indices": valid_indices,
            "runs": runs,
        }

    run = runs[0]

    if len(run) <= 1:
        return {
            "ok": False,
            "reason": "one_valid_row",
            "ordered_points": ordered,
            "sampled_xs": sampled_xs,
            "valid_indices": valid_indices,
            "run": run,
        }

    return {
        "ok": True,
        "reason": None,
        "ordered_points": ordered,
        "sampled_xs": sampled_xs,
        "valid_indices": valid_indices,
        "run": run,
    }


@TRANSFORMS.register_module()
class DriveScenePackCLRNetInputs(BaseTransform):
    """Pack visible BDD segments into CLRerNet's stock 72-row target layout."""

    def __init__(
        self,
        meta_keys=None,
        max_lanes=32,
        num_points=72,
        img_w=800,
        img_h=320,
    ):
        self.meta_keys = meta_keys or []
        self.max_lanes = max_lanes
        self.n_offsets = num_points
        self.n_strips = num_points - 1
        self.strip_size = img_h / self.n_strips
        self.offsets_ys = np.arange(
            img_h,
            -1,
            -self.strip_size,
            dtype=np.float64,
        )
        self.img_w = img_w

    def convert_targets(self, results):
        old_lanes = [
            lane
            for lane in results["gt_points"]
            if len(lane) > 2
        ]

        lanes = (
            np.ones(
                (
                    self.max_lanes,
                    2 + 1 + 1 + 2 + self.n_offsets,
                ),
                dtype=np.float32,
            )
            * INVALID_X
        )

        lanes[:, 0] = 1
        lanes[:, 1] = 0

        encoded_idx = 0
        encoded_source_indices = []

        skip_counts = {
            "non_monotonic": 0,
            "zero_valid_rows": 0,
            "one_valid_row": 0,
            "multiple_valid_runs": 0,
            "max_lanes": 0,
        }

        for source_idx, lane in enumerate(old_lanes):
            if encoded_idx >= self.max_lanes:
                skip_counts["max_lanes"] += 1
                continue

            sampled = sample_visible_segment_rows(
                lane,
                self.offsets_ys,
                self.img_w,
            )

            if not sampled["ok"]:
                reason = sampled["reason"]
                skip_counts[reason] = skip_counts.get(reason, 0) + 1
                continue

            run = sampled["run"]
            sampled_xs = sampled["sampled_xs"]

            start_idx = int(run[0])
            end_idx = int(run[-1])
            xs_inside = sampled_xs[run]
            length = len(run)

            thetas = []

            for i in range(1, length):
                theta = (
                    math.atan(
                        i
                        * self.strip_size
                        / (
                            xs_inside[i]
                            - xs_inside[0]
                            + 1e-5
                        )
                    )
                    / math.pi
                )

                theta = theta if theta > 0 else 1 - abs(theta)
                thetas.append(theta)

            theta_far = sum(thetas) / len(thetas)

            lanes[encoded_idx, 0] = 0
            lanes[encoded_idx, 1] = 1
            lanes[encoded_idx, 2] = 1.0 - start_idx / self.n_strips
            lanes[encoded_idx, 3] = xs_inside[0]
            lanes[encoded_idx, 4] = theta_far
            lanes[encoded_idx, 5] = length

            lanes[
                encoded_idx,
                6 + start_idx : 6 + end_idx + 1,
            ] = xs_inside

            encoded_source_indices.append(source_idx)
            encoded_idx += 1

        results["lanes"] = to_tensor(lanes)
        results["drivescene_encoded_lane_count"] = encoded_idx
        results["drivescene_encoded_source_indices"] = encoded_source_indices
        results["drivescene_segment_skip_counts"] = skip_counts

        return results

    def transform(self, results):
        data = {}
        img_meta = {}
        data_sample = DetDataSample()
        instance_data = InstanceData()

        if "img" in results:
            img = to_tensor(
                results["img"]
            ).permute(
                2,
                0,
                1,
            ).contiguous()

        if "lanes" in self.meta_keys:
            results = self.convert_targets(results)

        for key in self.meta_keys:
            img_meta[key] = results[key]

        if "drivescene_encoded_source_indices" in results:
            img_meta["drivescene_encoded_source_indices"] = (
                results["drivescene_encoded_source_indices"]
            )

        if "drivescene_segment_skip_counts" in results:
            img_meta["drivescene_segment_skip_counts"] = (
                results["drivescene_segment_skip_counts"]
            )

        data_sample.gt_instances = instance_data
        data_sample.set_metainfo(img_meta)

        data["data_samples"] = data_sample
        data["inputs"] = img
        data["drivescene_encoded_lane_count"] = results.get(
            "drivescene_encoded_lane_count",
            0,
        )

        return data
