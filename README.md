# 3dmodels

Personal collection of parametric 3D-printable models (primarily designed for **Bambu Lab A1 mini**, 180 × 180 × 180 mm).

Each model lives in its own directory under `models/` with source CAD code (`src/`), ready-to-slice exports (`exports/`), preview images (`images/`), and printing instructions (`README.md`). Ready-to-print `.gcode.3mf` slices are attached to GitHub Releases to keep git history lightweight.

## Models

| Model | Printer Target | Supports | Summary |
| --- | --- | --- | --- |
| [tcg-14slot-stepped-rack-a1m](models/tcg-14slot-stepped-rack-a1m/) | Bambu Lab A1 mini | None | 14-slot (2×7) stepped TCG card inventory rack for standard 63×88 mm / sleeved 67×92 mm cards. Zero-groove smooth walls, flat back, embossed `A1`–`A7` / `B1`–`B7` labels. |

## Repository Conventions

```text
models/<model-slug>/
├── README.md     # Dimensions, capacity, slicer settings, rebuild commands
├── src/          # Parametric CAD source (e.g. build123d Python)
├── exports/      # .3mf, .stl, .step
└── images/       # Preview renders / photos
```
