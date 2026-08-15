#!/usr/bin/env python3
"""DriveScene BDD100K -> CLRerNet lane-target sampling utilities.

This module intentionally leaves the official third_party/CLRerNet source
unchanged. It mirrors CLRerNet's row-sampled lane target representation, but
uses piecewise-linear interpolation inside the annotated lane domain instead
of cubic spline interpolation.

Rationale:
BDD100K lane polylines can be sparse. In at least one verified case,
CLRerNet's cubic spline deviated 60-82 pixels from the piecewise-linear
interpretation of the same BDD annotation. Linear interpolation preserves the
original polyline geometry between annotated vertices and avoids spline
overshoot.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SampledLanePoint:
    row_index: int
    y: float
    x: float
    inside_image: bool
    source: str


def _to_xy(points):
    """Convert flattened CLRerNet-style [x0,y0,x1,y1,...] input to Nx2."""
    points = np.asarray(points, dtype=np.float64)

    if points.ndim != 1 or len(points) % 2 != 0:
        raise ValueError(
            "points must be a flat sequence: x0,y0,x1,y1,..."
        )

    points = np.array(
        [points[0::2], points[1::2]],
        dtype=np.float64,
    ).T

    if len(points) < 2:
        raise ValueError("lane must contain at least two points")

    # Match CLRerNet's required ordering: bottom -> top, strictly decreasing y.
    if not np.all(points[1:, 1] < points[:-1, 1]):
        raise ValueError(
            "annotation points must be sorted by strictly descending y"
        )

    return points


def sample_lane_linear_with_rows(points, sample_ys, img_w):
    """Sample a lane while preserving the x<->y row correspondence.

    Returns a list of SampledLanePoint objects in the same row order as
    sample_ys. Within the annotated y-domain, x is obtained using
    piecewise-linear interpolation. Below the bottom annotated point, the same
    straight-line extrapolation used by official CLRerNet is retained.
    """
    points = _to_xy(points)

    x = points[:, 0]
    y = points[:, 1]

    y_asc = y[::-1]
    x_asc = x[::-1]

    domain_min_y = float(y.min())
    domain_max_y = float(y.max())

    # Keep CLRerNet's original bottom extrapolation behavior.
    two_bottom_points = points[:2]
    extrap = np.polyfit(
        two_bottom_points[:, 1],
        two_bottom_points[:, 0],
        deg=1,
    )

    sampled = []

    for row_index, sample_y in enumerate(sample_ys):
        sample_y = float(sample_y)

        if sample_y > domain_max_y:
            sample_x = float(
                np.polyval(extrap, sample_y)
            )
            source = "bottom_extrapolation"

        elif sample_y >= domain_min_y:
            sample_x = float(
                np.interp(
                    sample_y,
                    y_asc,
                    x_asc,
                )
            )
            source = "linear_interpolation"

        else:
            # CLRerNet does not extrapolate above the top annotation point.
            continue

        sampled.append(
            SampledLanePoint(
                row_index=row_index,
                y=sample_y,
                x=sample_x,
                inside_image=(
                    0 <= sample_x < img_w
                ),
                source=source,
            )
        )

    return sampled


def sample_lane_linear(points, sample_ys, img_w):
    """CLRerNet-compatible API using DriveScene's linear BDD interpolation.

    Returns:
        xs_outside_image, xs_inside_image

    The returned layout matches CLRerNet's sample_lane() API. This function
    should only be used after validating that outside-image samples form a
    prefix of the sampled row sequence. The validation script checks this
    property before training integration.
    """
    sampled = sample_lane_linear_with_rows(
        points,
        sample_ys,
        img_w,
    )

    xs = np.asarray(
        [point.x for point in sampled],
        dtype=np.float64,
    )

    inside_mask = np.asarray(
        [point.inside_image for point in sampled],
        dtype=bool,
    )

    xs_inside = xs[inside_mask]
    xs_outside = xs[~inside_mask]

    return xs_outside, xs_inside
