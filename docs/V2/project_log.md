# DriveScene V2 Project Log

## 2026-08-10 — V2 Initialization

### V1 Freeze

Completed the transition from DriveScene V1 to V2.

V1 was frozen on the `main` branch and tagged:

```text
v1.0-final

```

## 2026-08-11 — Phase 1 Start

Started V2 lane/road perception work.

Initial investigation found that V1 collapsed BDD100K structured lane annotations into one semantic `lane` class.

The existing 200-image sample contains:

- 193 images with lane annotations
- 1,625 individual lane objects
- lane category, direction, style, and polyline information

### Next Step

Inventory the full BDD100K data available locally before selecting the V2 lane model or dataset size.