"""Shared ego-centric occupancy-grid geometry for DriveScene V2 Phase 3.

Coordinate contract
-------------------
nuScenes ego frame:
  +x = forward
  +y = left
  +z = up

Grid array semantics:
  row = forward index (near -> far)
  col = lateral index (right -> left because +y is left)

Bounds are half-open: [min, max).  A cell stores a spatial state; display
orientation is handled separately so visualization cannot silently redefine
the coordinate system.
"""
from dataclasses import dataclass
from enum import IntEnum

import numpy as np


class OccupancyState(IntEnum):
    UNKNOWN = 0
    FREE = 1
    OCCUPIED = 2


@dataclass(frozen=True)
class OccupancyGridSpec:
    x_min_m: float = 0.0
    x_max_m: float = 80.0
    y_min_m: float = -25.0
    y_max_m: float = 25.0
    resolution_m: float = 0.5

    def __post_init__(self):
        if self.x_max_m <= self.x_min_m:
            raise ValueError("x_max_m must exceed x_min_m")
        if self.y_max_m <= self.y_min_m:
            raise ValueError("y_max_m must exceed y_min_m")
        if self.resolution_m <= 0:
            raise ValueError("resolution_m must be positive")

        x_cells = (self.x_max_m - self.x_min_m) / self.resolution_m
        y_cells = (self.y_max_m - self.y_min_m) / self.resolution_m

        if not np.isclose(x_cells, round(x_cells)):
            raise ValueError("x extent must be divisible by resolution")
        if not np.isclose(y_cells, round(y_cells)):
            raise ValueError("y extent must be divisible by resolution")

    @property
    def rows(self) -> int:
        return int(round((self.x_max_m - self.x_min_m) / self.resolution_m))

    @property
    def cols(self) -> int:
        return int(round((self.y_max_m - self.y_min_m) / self.resolution_m))

    @property
    def shape(self):
        return self.rows, self.cols

    def contains_xy(self, x_forward_m, y_left_m):
        x = np.asarray(x_forward_m)
        y = np.asarray(y_left_m)
        return (
            (x >= self.x_min_m)
            & (x < self.x_max_m)
            & (y >= self.y_min_m)
            & (y < self.y_max_m)
        )

    def ego_xy_to_grid(self, x_forward_m, y_left_m):
        """Convert ego-frame ground-plane coordinates to integer grid indices.

        Returns
        -------
        row, col, valid
            Arrays/scalars with the same broadcasted shape as the inputs.
            Invalid points still receive integer indices but must not be used
            unless valid is True.
        """
        x, y = np.broadcast_arrays(
            np.asarray(x_forward_m, dtype=np.float64),
            np.asarray(y_left_m, dtype=np.float64),
        )

        row = np.floor((x - self.x_min_m) / self.resolution_m).astype(np.int64)
        col = np.floor((y - self.y_min_m) / self.resolution_m).astype(np.int64)
        valid = self.contains_xy(x, y)
        return row, col, valid

    def grid_to_ego_center(self, row, col):
        """Return the ego-frame center coordinate of one or more grid cells."""
        row, col = np.broadcast_arrays(
            np.asarray(row, dtype=np.int64),
            np.asarray(col, dtype=np.int64),
        )

        if np.any(row < 0) or np.any(row >= self.rows):
            raise IndexError("row outside occupancy grid")
        if np.any(col < 0) or np.any(col >= self.cols):
            raise IndexError("col outside occupancy grid")

        x = self.x_min_m + (row.astype(np.float64) + 0.5) * self.resolution_m
        y = self.y_min_m + (col.astype(np.float64) + 0.5) * self.resolution_m
        return x, y

    def empty_grid(self):
        return np.full(self.shape, OccupancyState.UNKNOWN, dtype=np.uint8)


DEFAULT_PHASE3_GRID = OccupancyGridSpec()
