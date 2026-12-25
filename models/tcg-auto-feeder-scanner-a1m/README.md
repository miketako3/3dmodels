# 1-Servo Motorized TCG Card Auto-Feeder & Cased iPhone Pro Max Scan Station (`tcg-auto-feeder-scanner-a1m`)

Minimalist, jam-resistant **1-servo motorized TCG card auto-feeder + overhead cased iPhone Pro Max scanning station** engineered for **Bambu Lab A1 mini (`180 × 180 × 180 mm`)** using the minimal subset of **Mault electronics** (`ESP32-S3`, `PCA9685`, **1× `360°` continuous servo**, **1× `3.3V` IR sensor**, `6V 3A` PSU, `9.2 × 14 × 2.4 mm` O-rings, M2/M3 screws). Zero supports on **both** plates, zero linkages, zero DFM errors or warnings, and zero interference across all 10 assembled parts.

![Full 10-Part Assembly Front-Left](images/assembly_front_left.png)
![Full 10-Part Assembly Front-Right](images/assembly_front_right.png)
![Rear MG90S/FS90R Servo Mount & USB-C Cable Notch](images/assembly_back.png)
![Plate 1 Print Orientation (Main Chassis)](images/plate1_print.png)
![Plate 2 Print Orientation (6-Part Mechanical Kit)](images/plate2_print.png)

## How the 1-Servo Anti-Double-Feed Mechanism Works

- **Sideways long-edge feed (`63 mm` stroke)**: Input hopper sits on the right (`X = +11.5 .. +76.3`, ~180 bare cards) and feeds straight left into the open-front scan/catch well (`X = -83.5 .. -13.5`, ~123 bare cards) directly beneath the cased iPhone Pro Max's left corner camera.
- **2-Gear Direct-Mesh Dual Rollers (1 motor, 0 belts, 0 idlers)**:
  - **Bottom Eccentric Cam Feed Roller (`27T`, `1.5 mm` cam offset, 3× `9.2×14×2.4 mm` O-rings)**: Rises `+1.2 mm` above the hopper floor to push 1 card through the **M3-screw-adjustable knife-edge separation gate (`~0.60 mm` gap)** into the exit roller, then retracts `-1.8 mm` cleanly below the floor so card #2 sits completely untouched.
  - **Top Concentric Exit Pull Roller (`15T`, `1.80×` speed ratio, 3× `9.2×14×2.4 mm` O-rings)**: Directly driven by the rear-mounted `MG90S 360° / FS90R` via a molded factory double-arm horn pocket. Pulls `70 mm` (> `63 mm` card width) while the bottom cam is retracted, launching card #1 completely free into the scan well.
- **Upward-Facing `FC-51` IR Sensor (`Z = 45 mm`)**: Watches the exit throat looking straight UP into open air, so stacked cards below (`Z = 4.5 .. 40 mm`) never cause false triggers. Stops the servo immediately on the card's trailing edge and emits `{"event":"card_ready"}` over USB Serial to trigger Mac Continuity Camera / `@niji/vision`.
- **100% On-Deck Cased iPhone Pro Max Cradle**: Full `176 × 143 × 7 mm` closed deck with `6 mm` front/rear bumpers, `0 mm` left/right overhang for `170 × 85 × 13 mm` cased Pro Max, rear-right USB-C cable slot, and auto-aligned `62 × 58 mm` (+45° peak) camera window.

## Print Specs (Bambu Lab A1 mini / 0.4 mm PLA / `0.20 mm` / 4 wall loops / No Supports)

| Plate | File | Size | DFM | Print Time | PLA Weight |
| --- | --- | --- | --- | ---: | ---: |
| **Plate 1** | `plate1_auto_feeder_chassis_A1M_ready.gcode.3mf` | `176.0 × 176.0 × 143.0 mm` (1 solid) | `OK` (0 err, 0 warn, `0 mm²` overhang) | `14h 27m 54s` | `533.03 g` |
| **Plate 2** | `plate2_auto_feeder_mech_kit_A1M_ready.gcode.3mf` | `167.6 × 170.6 × 114.0 mm` (6 parts) | `OK` (0 err, 0 warn, `0 mm²` overhang) | `3h 42m 50s` | `114.73 g` |
| **Total** | 2 plates (ready-to-print `.gcode.3mf` in Release) | — | **10-part Assembly Interference: `OK` (0)** | **`18h 10m 44s`** | **`647.76 g`** |

## Minimal BOM (From Mault Electronics Kit)

- `1×` **ESP32-S3** (`ESP32-S3-WROOM-1`) + Breakout Board
- `1×` **PCA9685** 16ch I2C PWM Servo Driver
- `1×` **DC 6V 3A** External Power Supply (connect ONLY to PCA9685 `V+` / `GND` — **never power servo from ESP32**, and **always tie Common GND** to ESP32!)
- `1×` **360° Continuous Servo** (`MG90S 360°` or `FS90R`) + its included straight plastic double-arm horn (trimmed to `~11 mm` tip-to-tip to drop into the `exit_pull_roller_15t` rear pocket)
- `1×` **IR Obstacle Sensor** (`FC-51` / `TCRT5000` — **VCC to ESP32 `3.3V` ONLY! Never 5V!**)
- `6×` **O-rings** (`9.2 mm ID × 14.0 mm OD × 2.4 mm CS`, 3 per roller)
- `2×` M2 screws (servo mount) + `8×` M3 screws (`M3×10–25`: 4× front plate, 2× roller axle pins, 2× separation gate clamp, 1× IR sensor clip)

## Firmware (`firmware/auto_feeder_esp32s3.ino`)

Flash `firmware/auto_feeder_esp32s3.ino` with Arduino IDE (`Adafruit PWM Servo Driver Library`). Open Serial Monitor at `115200` baud and test with `STATUS`, `NUDGE`, `NEXT`, `REV`, or `AUTO_ON`.
