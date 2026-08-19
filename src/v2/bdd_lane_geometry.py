#!/usr/bin/env python3
"""Shared BDD100K lane-geometry utilities for DriveScene V2.

Preserve BDD poly2d C/L semantics before adapting lane markings to CLRerNet.

The path interpretation mirrors the BDD/Scalabel visualization convention:
- first point is MOVETO
- L -> LINETO
- C -> CURVE4

This module performs no CLRerNet bottom extrapolation.
"""

from dataclasses import dataclass

import numpy as np
from matplotlib.path import Path as MplPath


@dataclass(frozen=True)
class RowIntersection:
    row_index: int
    y: float
    xs: tuple


def build_bdd_mpl_path(poly2d):
    if len(poly2d) < 2:
        raise ValueError("poly2d must contain at least two points")

    vertices = []
    codes = []
    code_map = {"L": MplPath.LINETO, "C": MplPath.CURVE4}

    for point in poly2d:
        if not isinstance(point, list) or len(point) < 3:
            raise ValueError(f"Malformed poly2d point: {point!r}")

        point_type = str(point[2])
        if point_type not in code_map:
            raise ValueError(f"Unsupported poly2d point type: {point_type!r}")

        vertices.append((float(point[0]), float(point[1])))
        codes.append(code_map[point_type])

    codes[0] = MplPath.MOVETO

    return MplPath(
        np.asarray(vertices, dtype=np.float64),
        np.asarray(codes, dtype=np.uint8),
    )


def _cubic_bezier(p0, p1, p2, p3, steps):
    t = np.linspace(0.0, 1.0, steps, dtype=np.float64)
    omt = 1.0 - t
    return (
        (omt ** 3)[:, None] * p0
        + (3.0 * omt * omt * t)[:, None] * p1
        + (3.0 * omt * t * t)[:, None] * p2
        + (t ** 3)[:, None] * p3
    )


def _line_points(p0, p1, steps):
    t = np.linspace(0.0, 1.0, steps, dtype=np.float64)
    return p0[None, :] * (1.0 - t[:, None]) + p1[None, :] * t[:, None]


def densify_bdd_poly2d(poly2d, curve_steps=201, line_steps=25):
    path = build_bdd_mpl_path(poly2d)

    dense_parts = []
    current = None

    for values, code in path.iter_segments(curves=True, simplify=False):
        if code == MplPath.MOVETO:
            current = np.asarray(values[:2], dtype=np.float64)
            dense_parts.append(current[None, :])

        elif code == MplPath.LINETO:
            if current is None:
                raise RuntimeError("LINETO encountered before MOVETO")
            end = np.asarray(values[:2], dtype=np.float64)
            pts = _line_points(current, end, line_steps)
            dense_parts.append(pts[1:])
            current = end

        elif code == MplPath.CURVE4:
            if current is None:
                raise RuntimeError("CURVE4 encountered before MOVETO")
            vals = np.asarray(values, dtype=np.float64).reshape(3, 2)
            c1, c2, end = vals
            pts = _cubic_bezier(current, c1, c2, end, curve_steps)
            dense_parts.append(pts[1:])
            current = end

        else:
            raise ValueError(f"Unsupported Matplotlib path code: {code}")

    if not dense_parts:
        return np.zeros((0, 2), dtype=np.float64)

    return np.vstack(dense_parts)


def scale_xy(points, sx, sy):
    points = np.asarray(points, dtype=np.float64)
    out = points.copy()
    out[:, 0] *= float(sx)
    out[:, 1] *= float(sy)
    return out


def fixed_rows(num_points, img_h):
    n_strips = num_points - 1
    strip_size = float(img_h) / n_strips
    return np.arange(float(img_h), -1.0, -strip_size, dtype=np.float64)


def horizontal_intersections(polyline, sample_y, dedup_tol=1e-6):
    pts = np.asarray(polyline, dtype=np.float64)
    if len(pts) < 2:
        return []

    hits = []

    for p0, p1 in zip(pts[:-1], pts[1:]):
        x0, y0 = p0
        x1, y1 = p1

        if abs(y1 - y0) < 1e-12:
            if abs(sample_y - y0) <= 1e-9:
                hits.extend([float(x0), float(x1)])
            continue

        lo = min(y0, y1)
        hi = max(y0, y1)
        if not (lo <= sample_y <= hi):
            continue

        t = (sample_y - y0) / (y1 - y0)
        if -1e-9 <= t <= 1.0 + 1e-9:
            hits.append(float(x0 + t * (x1 - x0)))

    if not hits:
        return []

    hits = sorted(hits)
    unique = [hits[0]]

    for x in hits[1:]:
        if abs(x - unique[-1]) > dedup_tol:
            unique.append(x)

    return unique


def sample_rows(polyline, sample_ys):
    return [
        RowIntersection(
            row_index=i,
            y=float(sample_y),
            xs=tuple(horizontal_intersections(polyline, float(sample_y))),
        )
        for i, sample_y in enumerate(sample_ys)
    ]


def contiguous_runs(indices):
    indices = sorted(int(i) for i in indices)
    if not indices:
        return []

    runs = [[indices[0]]]
    for index in indices[1:]:
        if index == runs[-1][-1] + 1:
            runs[-1].append(index)
        else:
            runs.append([index])
    return runs


def y_direction_changes(polyline, tol=1e-6):
    pts = np.asarray(polyline, dtype=np.float64)
    if len(pts) < 3:
        return 0

    dy = np.diff(pts[:, 1])
    signs = np.sign(dy[np.abs(dy) > tol])

    if len(signs) < 2:
        return 0

    return int(np.sum(signs[1:] != signs[:-1]))
