# 3dmodels

Personal collection of parametric 3D-printable models (primarily designed for **Bambu Lab A1 mini**, 180 × 180 × 180 mm).

- **Interactive 3D Viewer (GitHub Pages)**: https://miketako3.github.io/3dmodels/
- **Web Auto-Scanner (Browser Motion-Burst + ESP32 Web Serial)**: https://miketako3.github.io/3dmodels/scanner.html *(generic local capture / pluggable local webhook — no proprietary recognition code included)*

Every model is verified with automated cross-section audits, **0-error / 0-warning** FDM DFM checks (unless explicitly noted), and virtual real-item fit interference checks. Ready-to-print `.gcode.3mf` slices are attached to GitHub Releases.

## Models

| Model | Printer Target | Supports | Summary |
| --- | --- | --- | --- |
| [tcg-14slot-stepped-rack-a1m](models/tcg-14slot-stepped-rack-a1m/) | Bambu Lab A1 mini | None | 14-slot (2×7) stepped TCG inventory rack (`A1`–`B7` labels, zero-groove smooth walls, flat back). |
| [tcg-phone-scan-stand-a1m](models/tcg-phone-scan-stand-a1m/) | Bambu Lab A1 mini | None | Monolithic 1-piece overhead phone card scan stand (`176 × 143 mm` closed deck fits cased iPhone Pro Max 100% on-deck, seamless 4-sided 45° funnel & slide, ~150 bare / ~100 sleeved). |
| [tcg-post-scan-sort-tray-a1m](models/tcg-post-scan-sort-tray-a1m/) | Bambu Lab A1 mini | None | 4-slot (`HR` / `NM` / `OV` / `NG`) zero-step 22° slanted sorting tray (`96 mm` wide, fits portrait & horizontal cards). |
| [tcg-photo-display-stands-a1m](models/tcg-photo-display-stands-a1m/) | Bambu Lab A1 mini | None | Single-plate photo/X display kit: 1× Triple showcase bar + 2× Single stands (15° anti-glare, low 4.5 mm lip, fits bare/sleeved/top loaders). |
| [tcg-auto-feeder-scanner-a1m](models/tcg-auto-feeder-scanner-a1m/) | Bambu Lab A1 mini | None | Ultra-simple sensorless 3-wire 1-servo TCG card auto-feeder & cased iPhone Pro Max scan station (ESP32-S3 GPIO4 + 1× 360° servo + 6V PSU, no IR/PCA9685, 2-plate zero-support print). |

## Repository Conventions

```text
models/<model-slug>/
├── README.md     # Dimensions, capacity, slicer settings, verification summary
├── src/          # Parametric CAD source (build123d Python) + verification script
├── exports/      # .3mf, .stl, .step
└── images/       # Multi-angle renders / photos
```
