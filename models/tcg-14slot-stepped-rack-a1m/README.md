# 14-Slot Stepped TCG Card Inventory Rack (`tcg-14slot-stepped-rack-a1m`)

Single-plate 3D-printable stepped card rack designed for fast inventory picking of standard TCG cards (`63 × 88 mm` unsleeved / `67 × 92 mm` sleeved, e.g., NIJISANJI 7 Colors Card Game, Pokémon, MTG).

![Isometric View](images/iso.png)

## Features

- **Single-plate A1 mini print**: `174.0 × 174.0 × 109.0 mm` (3 mm margin on all four sides of a `180 × 180 mm` bed)
- **Zero-groove, step-free pockets**: Subtractive `22°` backward-leaning pockets with completely smooth walls and flat floors (verified via YZ cross-section) so sleeves never snag
- **14 slots (2 cols × 7 rows)** with `+9.0 mm` vertical step per row so card top name bands remain visible without flipping
- **Embossed slot addresses**: `A1`–`A7` (left) and `B1`–`B7` (right), `1.2 mm` high bold text on widened `14.9 mm` side ledges
- **Reinforced walls & flat back**: `3.0 mm` shared sloped dividers (100% solid at 4 wall loops) and flush rear face

## Gallery

| Top View (`A1`–`B7`) | Side Profile | Flat Back |
| --- | --- | --- |
| ![Top](images/top.png) | ![Side](images/side.png) | ![Back](images/back.png) |

## Dimensions & Capacity

| Parameter | Value |
| --- | --- |
| Outer size (X × Y × Z) | `174.0 × 174.0 × 109.0 mm` |
| Slot inner width | `70.5 mm` (`67 mm` sleeve + `3.5 mm` clearance) |
| Slot clear thickness | `13.3 mm` perpendicular (`~44` unsleeved / `~29` sleeved per slot) |
| Total rack capacity | `~616` unsleeved / `~406` sleeved cards |
| Lean angle | `22°` from vertical (`68°` from horizontal, support-free) |

## Recommended Print Settings (Bambu Lab A1 mini / 0.4 mm nozzle)

- **Filament**: PLA (or PETG)
- **Layer height**: `0.20 mm`
- **Wall loops**: **`4`** (makes `3.0 mm` sloped dividers fully solid)
- **Top shell layers**: **`5`** (1.0 mm)
- **Bottom shell layers**: **`4`** (0.8 mm)
- **Sparse infill**: **`15% Gyroid`**
- **Supports**: **OFF**
- **Estimated print time**: `16h 0m 38s`
- **Estimated filament**: `597.54 g`

## Files

- [exports/stepped_sku_rack_v2.3mf](exports/stepped_sku_rack_v2.3mf) — unsliced 3MF
- [exports/stepped_sku_rack_v2.stl](exports/stepped_sku_rack_v2.stl) — STL mesh
- [exports/stepped_sku_rack_v2.step](exports/stepped_sku_rack_v2.step) — editable STEP solid
- [src/niji_card_sorter_v2.py](src/niji_card_sorter_v2.py) — parametric `build123d` source
- [src/prepare_bambu_project.py](src/prepare_bambu_project.py) — merges official Bambu Studio A1 mini presets
- Ready-to-print `stepped_sku_rack_v2_A1M_ready.gcode.3mf`: see **GitHub Releases**
