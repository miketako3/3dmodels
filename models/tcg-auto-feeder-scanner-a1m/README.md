# Ultra-Simple Sensorless 1-Servo TCG Card Auto-Feeder & Cased iPhone Pro Max Scan Station (`tcg-auto-feeder-scanner-a1m`)

Zero-sensor, 3-wire **1-servo motorized TCG card auto-feeder + overhead cased iPhone Pro Max scanning station** engineered for **Bambu Lab A1 mini (`180 × 180 × 180 mm`)** so you can test end-to-end auto-inventory scanning immediately using the smallest subset of Mault parts (**ESP32-S3 + 1× `360°` servo + `6V 3A` PSU — NO IR sensor, NO PCA9685 needed!**). Zero supports on both plates, zero DFM errors or warnings, zero interference across all 10 assembled parts.

![Full 10-Part Assembly Front-Left](images/assembly_front_left.png)
![Rear Open-Light Window & MG90S/FS90R Servo Mount](images/assembly_back.png)
![Plate 1 Print Orientation (Lightweight Open-Back Chassis)](images/plate1_print.png)
![Plate 2 Print Orientation (5-Part Tool-Free Axle Kit)](images/plate2_print.png)

## Why It Needs ZERO Sensors (Mechanical Auto-Pacing + Always-On Camera)

- **Only 3 jumper wires total**:
  - `6V 3A PSU (+)` → `MG90S 360° / FS90R` Red (`VCC`) *(NEVER power servo from ESP32!)*
  - `6V 3A PSU (-)` → Servo Brown (`GND`) **+ ESP32-S3 `GND`** *(Common GND!)*
  - `ESP32-S3 GPIO 4` → Servo Orange (`PWM`) *(uses ESP32-S3 built-in hardware LEDC — zero libraries!)*
- **Built-in mechanical dwell pause**: The `1.5 mm` eccentric bottom cam roller (`27T`) pushes 1 card through the M3-adjustable knife-edge gate (`~0.60 mm` gap) then retracts `-1.8 mm` below the floor while the `1.80×` top exit roller (`15T`) pulls `70 mm` (`> 63 mm` card width) and drops the card cleanly into the left scan well. Simply spinning the servo slowly creates an automatic **`~1.0–1.5 s` completely still window between cards** — leave the iPhone Pro Max camera running continuously (Mac Continuity Camera) and let the app snap whenever the frame stabilizes!
- **Tool-free roller axles & minimal hardware**: Integrated `Ø5.4 mm` axle pins on the front plate and rear of the `27T` roller eliminate axle screws/rods. Only **2× M2 + 5× M3 screws** total (`7` screws for the entire machine).
- **100% On-Deck Cased iPhone Pro Max Cradle**: Full `176 × 143 × 6.5 mm` closed deck with `6 mm` front/rear bumpers, `0 mm` left/right overhang (`170 × 85 × 13 mm` cased Pro Max), rear-right USB-C cable slot, and auto-aligned `62 × 58 mm` (+45° arch) camera window.

## Print Specs (Bambu Lab A1 mini / 0.4 mm PLA / `0.20 mm` / 4 wall loops / No Supports)

| Plate | File | Size | DFM | Print Time | PLA Weight |
| --- | --- | --- | --- | ---: | ---: |
| **Plate 1** | `plate1_auto_feeder_chassis_A1M_ready.gcode.3mf` | `176.0 × 176.0 × 143.0 mm` (1 solid) | `OK` (0 err, 0 warn, `0 mm²` overhang) | `13h 22m 43s` | `491.18 g` |
| **Plate 2** | `plate2_auto_feeder_mech_kit_A1M_ready.gcode.3mf` | `165.0 × 166.6 × 113.5 mm` (5 parts) | `OK` (0 err, 0 warn, `0 mm²` overhang) | `3h 20m 57s` | `99.62 g` |
| **Total** | 2 plates (ready-to-print `.gcode.3mf` in Release) | — | **10-part Assembly Interference: `OK` (0)** | **`16h 43m 40s`** | **`590.80 g`** |

## Firmware (`firmware/auto_feeder_esp32s3.ino` — 0 External Libraries!)

Flash directly with Arduino IDE (ESP32 board package only). Serial Monitor `115200` baud:
- `R`: start slow continuous feed
- `S`: immediate stop (0 PWM)
- `1`: single timed pulse (~1 card)
- `+` / `-`: trim feed speed faster / slower
- `F`: flip rotation direction
