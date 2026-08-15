#!/usr/bin/env python3
"""DriveScene CLRerNet packing transform for BDD100K lane polylines.

This mirrors CLRerNet's official PackCLRNetInputs target layout, but replaces
the official cubic-spline lane sampler with DriveScene's validated
piecewise-linear BDD adapter.

The official third_party/CLRerNet repository is intentionally left unchanged.
"""

import math

import numpy as np
from mmcv.transforms import to_tensor
from mmcv.transforms.base import BaseTransform
from mmdet.registry import TRANSFORMS
from mmdet.structures import DetDataSample
from mmengine.structures import InstanceData

from clrernet_bdd_adapter import sample_lane_linear


@TRANSFORMS.register_module()
class DriveScenePackCLRNetInputs(BaseTransform):
    """Pack BDD lane targets into CLRerNet's 72-row target representation."""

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
            * -1e5
        )

        # Default all rows to "not a lane".
        lanes[:, 0] = 1
        lanes[:, 1] = 0

        encoded_idx = 0

        for lane in old_lanes:
            if encoded_idx >= self.max_lanes:
                break

            try:
                (
                    xs_outside_image,
                    xs_inside_image,
                ) = sample_lane_linear(
                    lane,
                    self.offsets_ys,
                    self.img_w,
                )
            except (AssertionError, ValueError):
                continue

            if len(xs_inside_image) <= 1:
                continue

            thetas = []

            for i in range(
                1,
                len(xs_inside_image),
            ):
                theta = (
                    math.atan(
                        i
                        * self.strip_size
                        / (
                            xs_inside_image[i]
                            - xs_inside_image[0]
                            + 1e-5
                        )
                    )
                    / math.pi
                )

                theta = (
                    theta
                    if theta > 0
                    else 1 - abs(theta)
                )

                thetas.append(theta)

            theta_far = (
                sum(thetas)
                / len(thetas)
            )

            all_xs = np.hstack(
                (
                    xs_outside_image,
                    xs_inside_image,
                )
            )

            lanes[encoded_idx, 0] = 0
            lanes[encoded_idx, 1] = 1

            lanes[encoded_idx, 2] = (
                1
                - len(xs_outside_image)
                / self.n_strips
            )

            lanes[
                encoded_idx,
                3,
            ] = xs_inside_image[0]

            lanes[
                encoded_idx,
                4,
            ] = theta_far

            lanes[
                encoded_idx,
                5,
            ] = len(xs_inside_image)

            lanes[
                encoded_idx,
                6 : 6 + len(all_xs),
            ] = all_xs

            encoded_idx += 1

        results["lanes"] = to_tensor(
            lanes
        )
        results[
            "drivescene_encoded_lane_count"
        ] = encoded_idx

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
            results = self.convert_targets(
                results
            )

        for key in self.meta_keys:
            img_meta[key] = results[key]

        data_sample.gt_instances = (
            instance_data
        )
        data_sample.set_metainfo(
            img_meta
        )

        data["data_samples"] = (
            data_sample
        )
        data["inputs"] = img
        data[
            "drivescene_encoded_lane_count"
        ] = results.get(
            "drivescene_encoded_lane_count",
            0,
        )

        return data
