# DriveScene V2 — Phase 3 Reference Sensitivity Audit

## Purpose

This bounded audit stress-tests two assumptions in the conservative Phase 3
development reference:

1. the near-ground LiDAR height threshold used to support **FREE** cells, and
2. the occupancy-grid resolution.

It does **not** evaluate learned occupancy accuracy. The consumed Phase 2 final
holdout was not used.

Dataset: nuScenes v1.0-mini, internal-development scenes
`scene-0655` and `scene-0796`, 81 CAM_FRONT frames.

## Reference semantics

- FREE support: a CAM_FRONT-visible LiDAR return whose ego-frame height satisfies
  `|z_ego| <= threshold`.
- OCCUPIED support: exact CAM_FRONT-visible nuScenes 3D annotation footprint.
- Unsupported cells remain UNKNOWN.
- Grid bounds: forward [0, 80) m, lateral [-25, +25) m.

The overlap between FREE-supported cells and exact occupied footprints is used
only as a warning signal for an overly permissive FREE-support rule.

## Aggregate sensitivity

| Resolution | Ground threshold | Mean FREE-supported fraction | Mean supported area | Mean conflict / FREE support |
|---:|---:|---:|---:|---:|
| 0.25 m | 0.10 m | 0.0062 | 24.72 m² | 0.0291 |
| 0.25 m | 0.25 m | 0.0090 | 36.03 m² | 0.0370 |
| 0.25 m | 0.50 m | 0.0106 | 42.37 m² | 0.0513 |
| 0.25 m | 1.00 m | 0.0118 | 47.34 m² | 0.0681 |
| 0.50 m | 0.10 m | 0.0132 | 52.95 m² | 0.0392 |
| **0.50 m** | **0.25 m** | **0.0196** | **78.47 m²** | **0.0479** |
| 0.50 m | 0.50 m | 0.0236 | 94.44 m² | 0.0613 |
| 0.50 m | 1.00 m | 0.0270 | 108.12 m² | 0.0748 |
| 1.00 m | 0.10 m | 0.0253 | 101.38 m² | 0.0634 |
| 1.00 m | 0.25 m | 0.0387 | 154.86 m² | 0.0696 |
| 1.00 m | 0.50 m | 0.0480 | 191.98 m² | 0.0811 |
| 1.00 m | 1.00 m | 0.0568 | 227.31 m² | 0.0920 |

## Range sensitivity for the current candidate

For a 0.5 m grid and `|z_ego| <= 0.25 m`:

| Forward range | Mean FREE-supported fraction |
|---:|---:|
| 0–10 m | 0.0492 |
| 10–20 m | 0.0664 |
| 20–40 m | 0.0189 |
| 40–60 m | 0.0011 |
| 60–80 m | 0.0006 |

## Interpretation

The sparse LiDAR reference is intentionally conservative and extremely sparse.
At the current 0.5 m / ±0.25 m setting, only about 1.96% of the full grid is
FREE-supported per frame on average. Coverage collapses beyond 40 m.

Relaxing the height threshold increases FREE support, but it also increases
overlap with exact occupied footprints. At 0.5 m resolution, moving from
±0.25 m to ±1.0 m raises mean supported fraction from 1.96% to 2.70%, while
the conflict fraction rises from 4.79% to 7.48%.

Coarsening the grid also increases apparent supported area because one sparse
LiDAR return claims a larger cell. Therefore grid resolution changes the
reference density mechanically; it must not be interpreted as improved
physical knowledge.

## Decision / claim boundary

The current 0.5 m grid and ±0.25 m near-ground threshold remain defensible as a
conservative **development reference**, not because they maximize coverage but
because they avoid aggressively converting uncertain space into FREE space.

This audit does **not** prove that ±0.25 m is an optimal ground classifier and
does not make the sparse nuScenes reference dense occupancy ground truth.
UNKNOWN must remain a first-class state. Dense exact occupancy validation is
still reserved for CARLA.

Reproduction:

```bash
/home/michael/DriveScene/.venv-phase2/bin/python -B \
  src/v2/audit_phase3_reference_sensitivity.py
```
