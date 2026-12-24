# 3dmodels

Personal collection of parametric 3D-printable models (primarily designed for **Bambu Lab A1 mini**, 180 × 180 × 180 mm).

Each model lives in its own directory under `models/` with source CAD code (`src/`), ready-to-slice exports (`exports/`), preview images (`images/`), and printing instructions (`README.md`). Ready-to-print `.gcode.3mf` slices are attached to GitHub Releases to keep git history lightweight.

## Models

| Model | Printer Target | Supports | Summary |
| --- | --- | --- | --- |
| [tcg-14slot-stepped-rack-a1m](models/tcg-14slot-stepped-rack-a1m/) | Bambu Lab A1 mini | None | 14-slot (2×7) stepped TCG card inventory rack (`A1`–`B7` labels, zero-groove smooth walls, flat back). |
| [tcg-inspection-scan-tray-a1m](models/tcg-inspection-scan-tray-a1m/) | Bambu Lab A1 mini | None | Dual-purpose single-card Vision scan jig (`68×93 mm`) + order double-check / evidence tray (`89×112 mm`). |
| [tcg-packing-supply-dispenser-a1m](models/tcg-packing-supply-dispenser-a1m/) | Bambu Lab A1 mini | None | 4-compartment stepped open-front dispenser for sleeves (`SLV`), top loaders (`TOP`), OPP/stiffeners, and envelopes. |

## Repository Conventions

```text
models/<model-slug>/
├── README.md     # Dimensions, capacity, slicer settings, rebuild commands
├── src/          # Parametric CAD source (e.g. build123d Python)
├── exports/      # .3mf, .stl, .step
└── images/       # Preview renders / photos
```
