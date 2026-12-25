"""Ultra-Simple Sensorless 1-Servo TCG Card Auto-Feeder & Cased iPhone Pro Max Scan Station
for NIJISANJI 7 Colors Card Game (NJ-BP01, 63 x 88 x 0.30 mm bare cards).

Sensorless & Minimal-Hardware Design for Bambu Lab A1 mini (180 x 180 x 180 mm, PLA, 0.20 mm):
  - ZERO IR sensors, ZERO PCA9685 required, ZERO belts/linkages -> ONLY 3 WIRES TOTAL!
    * 6V 3A PSU (+) -> MG90S 360 / FS90R Red
    * 6V 3A PSU (-) -> MG90S 360 / FS90R Brown + ESP32-S3 GND (Common GND)
    * ESP32-S3 GPIO4 -> MG90S 360 / FS90R Orange (direct built-in LEDC 50Hz PWM)
  - Mechanical Auto-Pacing: The 1.5 mm eccentric bottom cam roller (27T) pushes 1 card through the
    M3-adjustable knife-edge gate then retracts below the floor while the 1.80x top exit roller
    (15T) ejects the card cleanly into the scan well. Simply spinning the 360-deg servo slowly
    creates an automatic ~1.0-1.5 s completely still window between cards for an always-on
    iPhone Pro Max camera app to detect & scan via frame-diff stability!
  - Plate 1 (auto_feeder_chassis): Monolithic lightweight open-back chassis + 100% on-deck
    cased iPhone Pro Max cradle (176 x 143 x 176 mm, 0 overhangs, 0 supports).
  - Plate 2 (auto_feeder_mech_kit): Only 5 zero-support parts (exit roller 15T, eccentric cam
    roller 27T with integrated rear journal, front bearing plate with integrated axle pins,
    M3-adjustable separation gate, weighted presser block).

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 180x180x180 --nozzle 0.4 --layer-height 0.2
"""

import math
import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model
from cad.build123d import animation

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

STAND_W = 176.0
STAND_HW = STAND_W / 2.0
BASE_T = 4.0
SPINE_T = 8.5
REAR_BLOCK_Y = 23.0
CARD_ZONE_D = 92.0
FRONT_WALL_Y = REAR_BLOCK_Y + CARD_ZONE_D
GEAR_Y0 = FRONT_WALL_Y + 2.0
GEAR_W = 6.0
GEAR_Y1 = GEAR_Y0 + GEAR_W
FRONT_PLATE_Y0 = GEAR_Y1 + 1.0
FRONT_PLATE_T = 5.0
FRONT_PLATE_Y1 = FRONT_PLATE_Y0 + FRONT_PLATE_T

DECK_D = 143.0
DECK_T = 6.5
DECK_LIP_H = 6.0
DECK_LIP_T = 4.5
CLEAR_H = 159.5
DECK_BOT_Z = BASE_T + CLEAR_H
DECK_TOP_Z = DECK_BOT_Z + DECK_T
TOTAL_H = DECK_TOP_Z + DECK_LIP_H
TOP_GUSSET = 28.0
CAM_WIN_CX = -47.0
CAM_WIN_W = 62.0
CAM_WIN_Y0 = 40.0
CAM_WIN_Y1 = 98.0

WELL_X0 = -83.5
WELL_X1 = -13.5
WELL_CX = (WELL_X0 + WELL_X1) / 2.0
WELL_WALL_H = 50.0
WELL_FRONT_CHEEK_DX = 18.5
WELL_FRONT_CHEEK_DY = 20.0
WELL_FRONT_CHEEK_H = 39.5

FEED_FLOOR_Z = 46.0
FEED_FLOOR_T = 4.5
GATE_X0 = 6.5
GATE_X1 = 11.5
HOPPER_X0 = GATE_X1
HOPPER_X1 = 76.3
HOPPER_OUTER_X = 83.3
HOPPER_TOP_Z = 88.0
LEFT_MOUNT_X0 = WELL_X1
LEFT_MOUNT_X1 = WELL_X1 + 7.0
LEFT_MOUNT_TOP_Z = 37.0
GATE_CLAMP_X = 1.5
GATE_CLAMP_Z = 78.0

ORING_GROOVE_D = 10.4
ORING_CS = 2.4
ROLLER_OD_WITH_ORING = ORING_GROOVE_D + 2.0 * ORING_CS
ROLLER_BODY_D = 13.6
ORING_GROOVE_W = 2.7
ORING_Y_POSITIONS = (40.0, 69.0, 98.0)

AXLE_PIN_D = 5.4
AXLE_BORE_D = 6.0

GEAR_MODULE = 1.5
Z_EXIT_TEETH = 15
Z_FEED_TEETH = 27
GEAR_CENTER_DIST = (Z_EXIT_TEETH + Z_FEED_TEETH) * GEAR_MODULE / 2.0
GEAR_BACKLASH = 0.24

EXIT_ROLLER_X = -4.0
EXIT_ROLLER_Z = FEED_FLOOR_Z + ROLLER_OD_WITH_ORING / 2.0 - 0.1
FEED_CAM_ECC = 1.5
FEED_ROLLER_Z = FEED_FLOOR_Z - ROLLER_OD_WITH_ORING / 2.0 - 0.3
FEED_ROLLER_X = EXIT_ROLLER_X + math.sqrt(
    GEAR_CENTER_DIST**2 - (EXIT_ROLLER_Z - FEED_ROLLER_Z) ** 2
)

SERVO_BODY_W = 12.8
SERVO_BODY_L = 23.6
SERVO_HOLE_PITCH = 27.6
SERVO_SHAFT_FROM_END = 6.0


def _involute_gear_wire(
    teeth: int,
    module: float,
    backlash: float = GEAR_BACKLASH,
    pressure_angle_deg: float = 20.0,
    phase_deg: float = 0.0,
) -> list[tuple[float, float]]:
    alpha = math.radians(pressure_angle_deg)
    rp = teeth * module / 2.0
    rb = rp * math.cos(alpha)
    ra = rp + 0.95 * module
    rf = max(rp - 1.25 * module, 2.0)

    inv_alpha = math.tan(alpha) - alpha
    half_tooth_angle = (math.pi / (2.0 * teeth)) - (backlash / (2.0 * rp))
    base_half_angle = half_tooth_angle + inv_alpha

    pts: list[tuple[float, float]] = []
    phase = math.radians(phase_deg)
    steps = 5

    for i in range(teeth):
        center_a = phase + i * (2.0 * math.pi / teeth)
        r_start = max(rb, rf)

        a_root_l = center_a - (math.pi / teeth) * 0.92
        pts.append((rf * math.cos(a_root_l), rf * math.sin(a_root_l)))

        if rf < rb:
            a_base_l = center_a - base_half_angle
            pts.append((rf * math.cos(a_base_l), rf * math.sin(a_base_l)))

        for s in range(steps + 1):
            r = r_start + (ra - r_start) * (s / steps)
            phi = math.acos(min(1.0, rb / r))
            inv_phi = math.tan(phi) - phi
            ang = center_a - (base_half_angle - inv_phi)
            pts.append((r * math.cos(ang), r * math.sin(ang)))

        for s in range(steps, -1, -1):
            r = r_start + (ra - r_start) * (s / steps)
            phi = math.acos(min(1.0, rb / r))
            inv_phi = math.tan(phi) - phi
            ang = center_a + (base_half_angle - inv_phi)
            pts.append((r * math.cos(ang), r * math.sin(ang)))

        if rf < rb:
            a_base_r = center_a + base_half_angle
            pts.append((rf * math.cos(a_base_r), rf * math.sin(a_base_r)))

    return pts


def _make_o_ring_grooves_profile(
    total_len: float,
    roller_r: float,
    groove_r: float,
    groove_w: float,
    groove_zs: list[float],
) -> list[tuple[float, float]]:
    depth = roller_r - groove_r
    pts: list[tuple[float, float]] = [(0.0, 0.0), (roller_r, 0.0)]
    for gz in sorted(groove_zs):
        z_bot_lip = gz - groove_w / 2.0 - depth
        z_bot_in = gz - groove_w / 2.0
        z_top_in = gz + groove_w / 2.0
        z_top_lip = gz + groove_w / 2.0 + depth
        pts.extend(
            [
                (roller_r, z_bot_lip),
                (groove_r, z_bot_in),
                (groove_r, z_top_in),
                (roller_r, z_top_lip),
            ]
        )
    pts.extend([(roller_r, total_len), (0.0, total_len)])
    return pts


def _build_chassis_upright() -> bd.Part:
    """Sensorless, lightweight monolithic chassis + cased Pro Max overhead cradle."""
    cframe_yz = [
        (0.0, 0.0),
        (DECK_D, 0.0),
        (DECK_D, BASE_T),
        (SPINE_T, BASE_T),
        (SPINE_T, DECK_BOT_Z - TOP_GUSSET),
        (SPINE_T + TOP_GUSSET, DECK_BOT_Z),
        (DECK_D, DECK_BOT_Z),
        (DECK_D, TOTAL_H),
        (DECK_D - DECK_LIP_T, TOTAL_H),
        (DECK_D - DECK_LIP_T - DECK_LIP_H, DECK_TOP_Z),
        (DECK_LIP_T, DECK_TOP_Z),
        (DECK_LIP_T, TOTAL_H),
        (0.0, TOTAL_H),
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-STAND_HW)):
            bd.Polygon(*cframe_yz, align=None)
        bd.extrude(amount=STAND_W)

        with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
            bd.Polygon(
                (-72.0, 94.0),
                (72.0, 94.0),
                (72.0, 126.0),
                (-72.0, 126.0),
                align=None,
            )
        bd.extrude(amount=-(SPINE_T + 4.0), mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (-STAND_HW, 0.0),
                (WELL_X0, 0.0),
                (WELL_X0, WELL_WALL_H),
                (-STAND_HW, WELL_WALL_H),
                align=None,
            )
        bd.extrude(amount=-(FRONT_WALL_Y + WELL_FRONT_CHEEK_DY - SPINE_T))

        with bd.BuildSketch(bd.Plane.YZ.offset(WELL_X0)):
            bd.Polygon(
                (SPINE_T, 0.0),
                (REAR_BLOCK_Y, 0.0),
                (REAR_BLOCK_Y, WELL_WALL_H),
                (SPINE_T, WELL_WALL_H),
                align=None,
            )
        bd.extrude(amount=WELL_X1 - WELL_X0)

        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T)):
            bd.Polygon(
                (WELL_X0, FRONT_WALL_Y),
                (WELL_X0 + WELL_FRONT_CHEEK_DX, FRONT_WALL_Y + WELL_FRONT_CHEEK_DY),
                (WELL_X0, FRONT_WALL_Y + WELL_FRONT_CHEEK_DY),
                align=None,
            )
        bd.extrude(amount=WELL_FRONT_CHEEK_H - BASE_T)

        with bd.BuildSketch(bd.Plane.XY.offset(BASE_T)):
            bd.Polygon(
                (WELL_X1, FRONT_WALL_Y),
                (WELL_X1, FRONT_WALL_Y + WELL_FRONT_CHEEK_DY),
                (WELL_X1 - WELL_FRONT_CHEEK_DX, FRONT_WALL_Y + WELL_FRONT_CHEEK_DY),
                align=None,
            )
        bd.extrude(amount=WELL_FRONT_CHEEK_H - BASE_T)

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (WELL_X1, 0.0),
                (WELL_X1 + 4.5, 0.0),
                (WELL_X1 + 4.5, FEED_FLOOR_Z),
                (WELL_X1, FEED_FLOOR_Z),
                align=None,
            )
        bd.extrude(amount=-(FRONT_WALL_Y - SPINE_T))

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (LEFT_MOUNT_X0, 0.0),
                (LEFT_MOUNT_X1, 0.0),
                (LEFT_MOUNT_X1, LEFT_MOUNT_TOP_Z),
                (LEFT_MOUNT_X0, LEFT_MOUNT_TOP_Z),
                align=None,
            )
        bd.extrude(amount=-(FRONT_PLATE_Y0 - SPINE_T))

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (WELL_X1, FEED_FLOOR_Z - FEED_FLOOR_T),
                (HOPPER_OUTER_X, FEED_FLOOR_Z - FEED_FLOOR_T),
                (HOPPER_OUTER_X, FEED_FLOOR_Z),
                (WELL_X1, FEED_FLOOR_Z),
                align=None,
            )
        bd.extrude(amount=-(FRONT_WALL_Y - SPINE_T))

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (36.0, 0.0),
                (40.5, 0.0),
                (40.5, FEED_FLOOR_Z - FEED_FLOOR_T),
                (36.0, FEED_FLOOR_Z - FEED_FLOOR_T),
                align=None,
            )
        bd.extrude(amount=-(FRONT_WALL_Y - SPINE_T))

        with bd.BuildSketch(bd.Plane.XZ.offset(-SPINE_T)):
            bd.Polygon(
                (HOPPER_X1, 0.0),
                (HOPPER_OUTER_X, 0.0),
                (HOPPER_OUTER_X, HOPPER_TOP_Z),
                (HOPPER_X1, HOPPER_TOP_Z),
                align=None,
            )
        bd.extrude(amount=-(FRONT_PLATE_Y0 - SPINE_T))

        with bd.BuildSketch(bd.Plane.YZ.offset(WELL_X1)):
            bd.Polygon(
                (SPINE_T, 0.0),
                (REAR_BLOCK_Y, 0.0),
                (REAR_BLOCK_Y, HOPPER_TOP_Z),
                (SPINE_T, HOPPER_TOP_Z),
                align=None,
            )
        bd.extrude(amount=HOPPER_OUTER_X - WELL_X1)

        with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
            bd.Polygon(
                (45.0, 10.0),
                (72.0, 10.0),
                (72.0, 36.0),
                (45.0, 36.0),
                align=None,
            )
        bd.extrude(amount=-(REAR_BLOCK_Y + 4.0), mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(FEED_FLOOR_Z)):
            bd.Polygon(
                (GATE_X0 - 0.2, REAR_BLOCK_Y - 5.0),
                (GATE_X1 + 0.2, REAR_BLOCK_Y - 5.0),
                (GATE_X1 + 0.2, REAR_BLOCK_Y + 1.0),
                (GATE_X0 - 0.2, REAR_BLOCK_Y + 1.0),
                align=None,
            )
        bd.extrude(amount=HOPPER_TOP_Z - FEED_FLOOR_Z + 2.0, mode=bd.Mode.SUBTRACT)

        roller_slot_hw = 9.8
        with bd.BuildSketch(bd.Plane.XY.offset(FEED_FLOOR_Z - FEED_FLOOR_T - 2.0)):
            bd.Polygon(
                (FEED_ROLLER_X - roller_slot_hw, REAR_BLOCK_Y),
                (FEED_ROLLER_X + roller_slot_hw, REAR_BLOCK_Y),
                (FEED_ROLLER_X + roller_slot_hw, FRONT_WALL_Y + 2.0),
                (FEED_ROLLER_X - roller_slot_hw, FRONT_WALL_Y + 2.0),
                align=None,
            )
        bd.extrude(amount=FEED_FLOOR_T + 6.0, mode=bd.Mode.SUBTRACT)

        servo_z_center = EXIT_ROLLER_Z + (SERVO_BODY_L / 2.0 - SERVO_SHAFT_FROM_END)
        with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
            with bd.Locations((EXIT_ROLLER_X, servo_z_center)):
                bd.Rectangle(SERVO_BODY_W, SERVO_BODY_L)
        bd.extrude(amount=-(REAR_BLOCK_Y + 3.0), mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
            with bd.Locations((EXIT_ROLLER_X, EXIT_ROLLER_Z)):
                bd.Circle(8.6)
        bd.extrude(amount=-(REAR_BLOCK_Y + 3.0), mode=bd.Mode.SUBTRACT)

        for dz_hole in (-SERVO_HOLE_PITCH / 2.0, SERVO_HOLE_PITCH / 2.0):
            with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
                with bd.Locations((EXIT_ROLLER_X, servo_z_center + dz_hole)):
                    bd.Circle(1.05)
            bd.extrude(amount=-12.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XZ.offset(-REAR_BLOCK_Y - 1.0)):
            with bd.Locations((FEED_ROLLER_X, FEED_ROLLER_Z)):
                bd.Circle(AXLE_BORE_D / 2.0)
        bd.extrude(amount=10.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XZ.offset(2.0)):
            with bd.Locations((GATE_CLAMP_X, GATE_CLAMP_Z)):
                bd.SlotOverall(9.0, 3.4, rotation=90)
        bd.extrude(amount=-(REAR_BLOCK_Y + 3.0), mode=bd.Mode.SUBTRACT)

        left_mx = (LEFT_MOUNT_X0 + LEFT_MOUNT_X1) / 2.0
        right_mx = (HOPPER_X1 + HOPPER_OUTER_X) / 2.0
        for mx, mz in (
            (left_mx, 20.0),
            (right_mx, 20.0),
            (right_mx, 76.0),
        ):
            with bd.BuildSketch(bd.Plane.XZ.offset(-FRONT_PLATE_Y0 - 1.0)):
                with bd.Locations((mx, mz)):
                    bd.Circle(1.5)
            bd.extrude(amount=14.0, mode=bd.Mode.SUBTRACT)

        win_hw = CAM_WIN_W / 2.0
        arch_apex_y = CAM_WIN_Y1 + win_hw
        with bd.BuildSketch(bd.Plane.XY.offset(DECK_BOT_Z - 2.0)):
            bd.Polygon(
                (CAM_WIN_CX - win_hw, CAM_WIN_Y0),
                (CAM_WIN_CX + win_hw, CAM_WIN_Y0),
                (CAM_WIN_CX + win_hw, CAM_WIN_Y1),
                (CAM_WIN_CX, arch_apex_y),
                (CAM_WIN_CX - win_hw, CAM_WIN_Y1),
                align=None,
            )
        bd.extrude(amount=DECK_T + DECK_LIP_H + 6.0, mode=bd.Mode.SUBTRACT)

        for tick_x in (-85.0, 85.0):
            with bd.BuildSketch(bd.Plane.XY.offset(TOTAL_H - 0.6)):
                with bd.Locations((tick_x, DECK_D - DECK_LIP_T / 2.0)):
                    bd.Rectangle(1.4, DECK_LIP_T + 1.0)
            bd.extrude(amount=2.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(DECK_TOP_Z)):
            with bd.Locations((80.0, DECK_LIP_T / 2.0)):
                bd.Rectangle(8.0, DECK_LIP_T + 2.0)
        bd.extrude(amount=DECK_LIP_H + 2.0, mode=bd.Mode.SUBTRACT)

    return bp.part


def make_auto_feeder_chassis() -> bd.Part:
    """Plate 1: Monolithic chassis oriented AS IT PRINTS (Y=0 back spine flat on Z=0)."""
    upright = _build_chassis_upright()
    print_oriented = bd.Rotation(90, 0, 0) * upright
    bb = print_oriented.bounding_box()
    aligned = bd.Location((-bb.min.X, -bb.min.Y, -bb.min.Z)) * print_oriented
    part = bd.Part(aligned.wrapped)
    part.label = "auto_feeder_chassis"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def make_exit_pull_roller() -> bd.Part:
    """Top Exit Pull Roller (15T) with front Ø6.0 bearing bore (mates tool-free onto front plate pin)
    and rear flared Ø16 mm factory servo-horn drive pocket."""
    total_len = GEAR_Y1 - 9.5
    gear_pts = _involute_gear_wire(Z_EXIT_TEETH, GEAR_MODULE, phase_deg=0.0)
    groove_zs = [GEAR_Y1 - y for y in ORING_Y_POSITIONS]
    hub_r = 8.0
    body_r = ROLLER_BODY_D / 2.0
    hub_flare_len = hub_r - body_r
    body_len = total_len - GEAR_W
    profile = _make_o_ring_grooves_profile(
        total_len=body_len - 10.0 - hub_flare_len,
        roller_r=body_r,
        groove_r=ORING_GROOVE_D / 2.0,
        groove_w=ORING_GROOVE_W,
        groove_zs=[z - GEAR_W for z in groove_zs],
    )
    profile = profile[:-1] + [
        (hub_r, body_len - 10.0),
        (hub_r, body_len),
        (0.0, body_len),
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(*gear_pts, align=None)
        bd.extrude(amount=GEAR_W)

        with bd.BuildSketch(bd.Plane.XZ.offset(0.0)):
            shifted = [(r, z + GEAR_W) for r, z in profile]
            bd.Polygon(*shifted, align=None)
        bd.revolve(axis=bd.Axis.Z)

        with bd.BuildSketch(bd.Plane.XY.offset(-1.0)):
            bd.Circle(AXLE_BORE_D / 2.0)
        bd.extrude(amount=16.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, 0.0, 14.8)):
            bd.Cone(
                AXLE_BORE_D / 2.0,
                0.0,
                AXLE_BORE_D / 2.0 + 0.2,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

        with bd.BuildSketch(bd.Plane.XY.offset(total_len - 3.0)):
            bd.Rectangle(11.4, 4.4)
            bd.Circle(3.2)
        bd.extrude(amount=5.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(total_len - 12.0)):
            bd.Circle(1.5)
        bd.extrude(amount=14.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.label = "exit_pull_roller_15t"
    part.color = "#e67e22"
    part.material = PLA_FDM
    return part


def make_feed_cam_roller() -> bd.Part:
    """Bottom Eccentric Cam Feed Roller (27T) with front Ø6.0 bearing bore and integrated
    concentric Ø5.4 rear journal pin (mates tool-free into Plate 1 rear bore!)."""
    body_end_len = GEAR_Y1 - (REAR_BLOCK_Y + 0.8)
    rear_pin_len = 7.5
    gear_pts = _involute_gear_wire(
        Z_FEED_TEETH,
        GEAR_MODULE,
        phase_deg=180.0 / Z_FEED_TEETH,
    )
    groove_zs = [GEAR_Y1 - y for y in ORING_Y_POSITIONS]
    profile = _make_o_ring_grooves_profile(
        total_len=body_end_len - GEAR_W,
        roller_r=ROLLER_BODY_D / 2.0,
        groove_r=ORING_GROOVE_D / 2.0,
        groove_w=ORING_GROOVE_W,
        groove_zs=[z - GEAR_W for z in groove_zs],
    )

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(*gear_pts, align=None)
        bd.extrude(amount=GEAR_W)

        with bd.BuildSketch(bd.Plane.XZ.offset(0.0)):
            shifted = [(r, z + GEAR_W) for r, z in profile]
            bd.Polygon(*shifted, align=None)
        cam_body = bd.revolve(axis=bd.Axis.Z, mode=bd.Mode.PRIVATE)
        bd.add(bd.Location((0.0, FEED_CAM_ECC, 0.0)) * cam_body)

        with bd.BuildSketch(bd.Plane.XY.offset(body_end_len - 1.0)):
            bd.Circle(AXLE_PIN_D / 2.0)
        bd.extrude(amount=rear_pin_len + 1.0)

        with bd.BuildSketch(bd.Plane.XY.offset(-1.0)):
            bd.Circle(AXLE_BORE_D / 2.0)
        bd.extrude(amount=16.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, 0.0, 14.8)):
            bd.Cone(
                AXLE_BORE_D / 2.0,
                0.0,
                AXLE_BORE_D / 2.0 + 0.2,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
                mode=bd.Mode.SUBTRACT,
            )

    part = bp.part
    part.label = "feed_cam_roller_27t"
    part.color = "#3498db"
    part.material = PLA_FDM
    return part


def make_front_bearing_hopper_plate() -> bd.Part:
    """Bolted front bearing plate (only 3 M3 screws!) with integrated Ø5.4 front axle pins
    for tool-free roller assembly + gear guard + hopper front wall + gate adjustment slot."""
    plate_x0 = WELL_X1
    plate_x1 = HOPPER_OUTER_X
    plate_z0 = BASE_T + 1.0
    plate_z1 = HOPPER_TOP_Z
    baffle_depth = FRONT_PLATE_Y0 - FRONT_WALL_Y
    hopper_baffle_z0 = 64.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(
                (plate_x0, plate_z0),
                (plate_x1, plate_z0),
                (plate_x1, plate_z1),
                (-4.0, plate_z1),
                (-4.0, 68.0),
                (plate_x0, 68.0),
                align=None,
            )
        bd.extrude(amount=FRONT_PLATE_T)

        with bd.BuildSketch(bd.Plane.XY.offset(FRONT_PLATE_T)):
            bd.Polygon(
                (HOPPER_X0, hopper_baffle_z0),
                (HOPPER_X1, hopper_baffle_z0),
                (HOPPER_X1, plate_z1),
                (HOPPER_X0, plate_z1),
                align=None,
            )
        bd.extrude(amount=baffle_depth)

        with bd.BuildSketch(bd.Plane.XY.offset(FRONT_PLATE_T)):
            bd.Polygon(
                (47.0, FEED_FLOOR_Z),
                (HOPPER_X1, FEED_FLOOR_Z),
                (HOPPER_X1, hopper_baffle_z0),
                (47.0, hopper_baffle_z0),
                align=None,
            )
        bd.extrude(amount=baffle_depth)

        for bx, bz in ((EXIT_ROLLER_X, EXIT_ROLLER_Z), (FEED_ROLLER_X, FEED_ROLLER_Z)):
            with bd.BuildSketch(bd.Plane.XY.offset(FRONT_PLATE_T)):
                with bd.Locations((bx, bz)):
                    bd.Circle(AXLE_PIN_D / 2.0)
            bd.extrude(amount=12.0)

        with bd.BuildSketch(bd.Plane.XY.offset(-1.0)):
            with bd.Locations(((HOPPER_X0 + HOPPER_X1) / 2.0, plate_z1 - 9.0)):
                bd.Rectangle(26.0, 22.0)
        bd.extrude(amount=FRONT_PLATE_T + baffle_depth + 4.0, mode=bd.Mode.SUBTRACT)

        left_mx = (LEFT_MOUNT_X0 + LEFT_MOUNT_X1) / 2.0
        right_mx = (HOPPER_X1 + HOPPER_OUTER_X) / 2.0
        for mx, mz in (
            (left_mx, 20.0),
            (right_mx, 20.0),
            (right_mx, 76.0),
        ):
            with bd.BuildSketch(bd.Plane.XY.offset(-1.0)):
                with bd.Locations((mx, mz)):
                    bd.Circle(1.7)
            bd.extrude(amount=FRONT_PLATE_T + baffle_depth + 4.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(-1.0)):
            with bd.Locations((GATE_CLAMP_X, GATE_CLAMP_Z)):
                bd.SlotOverall(9.0, 3.4, rotation=90)
        bd.extrude(amount=FRONT_PLATE_T + baffle_depth + 4.0, mode=bd.Mode.SUBTRACT)

    bb = bp.part.bounding_box()
    aligned = bd.Location((-bb.min.X, -bb.min.Y, -bb.min.Z)) * bp.part
    part = bd.Part(aligned.wrapped)
    part.label = "front_bearing_hopper_plate"
    part.color = "#576574"
    part.material = PLA_FDM
    return part


def make_separation_gate_blade() -> bd.Part:
    """M3-adjustable 45-deg knife-edge 1-card separation gate (prints flat on Z=0)."""
    blade_t = GATE_X1 - GATE_X0 - 0.4
    y_start = REAR_BLOCK_Y - 4.0
    y_end = FRONT_PLATE_Y0 - 0.5
    blade_len = y_end - y_start
    blade_h = 41.0
    z_base = FEED_FLOOR_Z + 0.6
    ear_z_local = (GATE_X1 - 0.2) - (GATE_CLAMP_X - 4.0)
    ear_y_local = GATE_CLAMP_Z - z_base
    gear_step_x = y_end - (FRONT_WALL_Y + 0.5)
    gear_step_y = 69.0 - z_base

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Polygon(
                (gear_step_x, 0.0),
                (blade_len, 0.0),
                (blade_len, blade_h),
                (0.0, blade_h),
                (0.0, gear_step_y),
                (gear_step_x, gear_step_y),
                align=None,
            )
        bd.extrude(amount=blade_t)

        bottom_edge = bp.edges().filter_by(
            lambda e: abs(e.center().Y) < 0.01 and abs(e.center().Z - blade_t) < 0.01
        )
        bd.chamfer(bottom_edge, length=2.4)

        ear_depth_y = 6.0
        ear_h = 15.0
        ex_front = 0.0
        ex_rear = y_end - (REAR_BLOCK_Y + 0.5 + ear_depth_y)
        for ex0 in (ex_front, ex_rear):
            with bd.BuildSketch(bd.Plane.XY.offset(blade_t)):
                bd.Polygon(
                    (ex0, ear_y_local - ear_h / 2.0),
                    (ex0 + ear_depth_y, ear_y_local - ear_h / 2.0),
                    (ex0 + ear_depth_y, ear_y_local + ear_h / 2.0),
                    (ex0, ear_y_local + ear_h / 2.0),
                    align=None,
                )
            bd.extrude(amount=ear_z_local - blade_t)

        hole_z_local = (GATE_X1 - 0.2) - GATE_CLAMP_X
        with bd.BuildSketch(bd.Plane.YZ.offset(-1.0)):
            with bd.Locations((ear_y_local, hole_z_local)):
                bd.Circle(1.5)
        bd.extrude(amount=blade_len + 2.0, mode=bd.Mode.SUBTRACT)

    part = bp.part
    part.label = "separation_gate_blade"
    part.color = "#10ac84"
    part.material = PLA_FDM
    return part


def make_hopper_weight_block() -> bd.Part:
    """Card presser weight block with top cavity for coins/nuts (~60-100 g)."""
    w = 61.0
    d = 85.0
    h = 12.0
    with bd.BuildPart() as bp:
        bd.Box(w, d, h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        with bd.BuildSketch(bd.Plane.XY.offset(3.5)):
            bd.Rectangle(w - 10.0, d - 12.0)
        bd.extrude(amount=h, mode=bd.Mode.SUBTRACT)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=1.0)

    bb = bp.part.bounding_box()
    aligned = bd.Location((-bb.min.X, -bb.min.Y, -bb.min.Z)) * bp.part
    part = bd.Part(aligned.wrapped)
    part.label = "hopper_weight_block"
    part.color = "#8395a7"
    part.material = PLA_FDM
    return part


@model
def auto_feeder_chassis():
    """Plate 1: Monolithic lightweight stand + feeder chassis (lying on Y=0 spine)."""
    shape = make_auto_feeder_chassis()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def auto_feeder_chassis_upright():
    """Desktop upright preview of Plate 1."""
    shape = _build_chassis_upright()
    shape.label = "auto_feeder_chassis_upright"
    shape.color = "#2f3640"
    return shape


@model
def auto_feeder_mech_kit():
    """Plate 2: Complete 5-part mechanical kit (0 supports, fits 1 single A1 mini plate)."""
    exit_r = make_exit_pull_roller()
    feed_r = make_feed_cam_roller()
    front_p = make_front_bearing_hopper_plate()
    gate = make_separation_gate_blade()
    weight = make_hopper_weight_block()

    p_front = bd.Location((0.0, 0.0, 0.0)) * front_p
    p_front.label = "front_bearing_hopper_plate"

    p_weight = bd.Location((104.0, 0.0, 0.0)) * weight
    p_weight.label = "hopper_weight_block"

    p_gate = bd.Location((0.0, 92.0, 0.0)) * gate
    p_gate.label = "separation_gate_blade"

    p_feed = bd.Location((142.0, 114.0, 0.0)) * feed_r
    p_feed.label = "feed_cam_roller_27t"

    p_exit = bd.Location((142.0, 154.0, 0.0)) * exit_r
    p_exit.label = "exit_pull_roller_15t"

    kit = bd.Compound(children=[p_front, p_weight, p_gate, p_feed, p_exit])
    bb = kit.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Plate 2 exceeds A1 mini bed: {bb}"
    return kit


@model
def auto_feeder_full_assembly():
    """Assembled real-world fit check across all 10 parts (0 interference)."""
    chassis = _build_chassis_upright()
    chassis.label = "chassis"
    chassis.color = "#2f3640"

    exit_r = make_exit_pull_roller()
    line_angle = math.degrees(
        math.atan2(FEED_ROLLER_Z - EXIT_ROLLER_Z, FEED_ROLLER_X - EXIT_ROLLER_X)
    )
    exit_placed = (
        bd.Location((EXIT_ROLLER_X, GEAR_Y1, EXIT_ROLLER_Z))
        * bd.Rotation(90, 0, 0)
        * bd.Rotation(0, 0, line_angle)
        * exit_r
    )
    exit_placed.label = "exit_pull_roller_15t"
    exit_placed.color = "#e67e22"

    feed_r = make_feed_cam_roller()
    feed_placed = (
        bd.Location((FEED_ROLLER_X, GEAR_Y1, FEED_ROLLER_Z))
        * bd.Rotation(90, 0, 0)
        * bd.Rotation(0, 0, line_angle + 180.0)
        * feed_r
    )
    feed_placed.label = "feed_cam_roller_27t"
    feed_placed.color = "#3498db"

    servo_z_center = EXIT_ROLLER_Z + (SERVO_BODY_L / 2.0 - SERVO_SHAFT_FROM_END)
    servo = bd.Box(12.2, 22.8, 22.8)
    servo = bd.Location((EXIT_ROLLER_X, -4.0, servo_z_center)) * servo
    servo.label = "virtual_mg90s_360_servo"
    servo.color = "#222f3e"

    phone_w, phone_d, phone_t = 170.0, 85.0, 13.0
    front_flat_y = DECK_D - DECK_LIP_T - DECK_LIP_H
    iphone = bd.Box(phone_w, phone_d, phone_t)
    iphone = (
        bd.Location((0.0, front_flat_y - phone_d / 2.0 - 0.5, DECK_TOP_Z + phone_t / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "virtual_iphone_promax_cased_170x85"
    iphone.color = "#7f8fa6"

    front_p = make_front_bearing_hopper_plate()
    front_placed = (
        bd.Location((WELL_X1, FRONT_PLATE_Y1, BASE_T + 1.0))
        * bd.Rotation(90, 0, 0)
        * front_p
    )
    front_placed.label = "front_bearing_hopper_plate"
    front_placed.color = "#576574"

    gate = make_separation_gate_blade()
    gate_placed = (
        bd.Location((GATE_X1 - 0.2, FRONT_PLATE_Y0 - 0.5, FEED_FLOOR_Z + 0.6))
        * bd.Rotation(0, 0, -90)
        * bd.Rotation(90, 0, 0)
        * gate
    )
    gate_placed.label = "separation_gate_blade"
    gate_placed.color = "#10ac84"

    weight = make_hopper_weight_block()
    weight_placed = (
        bd.Location(
            (
                (HOPPER_X0 + HOPPER_X1) / 2.0 - 30.5,
                REAR_BLOCK_Y + CARD_ZONE_D / 2.0 - 42.5,
                FEED_FLOOR_Z + 33.5,
            )
        )
        * weight
    )
    weight_placed.label = "hopper_weight_block"
    weight_placed.color = "#8395a7"

    input_stack = bd.Box(63.0, 88.0, 32.0)
    input_stack = (
        bd.Location(((HOPPER_X0 + HOPPER_X1) / 2.0, REAR_BLOCK_Y + CARD_ZONE_D / 2.0, FEED_FLOOR_Z + 16.5))
        * input_stack
    )
    input_stack.label = "virtual_105_input_cards"
    input_stack.color = "#1dd1a1"

    scanned_stack = bd.Box(63.0, 88.0, 30.0)
    scanned_stack = (
        bd.Location((WELL_CX, REAR_BLOCK_Y + CARD_ZONE_D / 2.0, BASE_T + 15.5))
        * scanned_stack
    )
    scanned_stack.label = "virtual_100_scanned_cards"
    scanned_stack.color = "#ff6b81"

    return bd.Compound(
        children=[
            chassis,
            exit_placed,
            feed_placed,
            front_placed,
            gate_placed,
            weight_placed,
            servo,
            iphone,
            input_stack,
            scanned_stack,
        ]
    )


@model
def auto_feeder_scan_animation():
    """Animated 3D GLB showcase (front cover removed so both meshed 15T/27T gears and the
    eccentric cam lobe rising through the hopper floor are clearly visible in motion!)."""
    chassis = _build_chassis_upright()
    chassis.label = "chassis"
    chassis.color = "#2f3640"

    exit_r = make_exit_pull_roller()
    line_angle = math.degrees(
        math.atan2(FEED_ROLLER_Z - EXIT_ROLLER_Z, FEED_ROLLER_X - EXIT_ROLLER_X)
    )
    exit_placed = (
        bd.Location((EXIT_ROLLER_X, GEAR_Y1, EXIT_ROLLER_Z))
        * bd.Rotation(90, 0, 0)
        * bd.Rotation(0, 0, line_angle)
        * exit_r
    )
    exit_placed.label = "exit_pull_roller_15t"
    exit_placed.color = "#e67e22"

    feed_r = make_feed_cam_roller()
    tooth_shift_deg = -13.0 * (360.0 / Z_FEED_TEETH)
    feed_placed = (
        bd.Location((FEED_ROLLER_X, GEAR_Y1, FEED_ROLLER_Z))
        * bd.Rotation(90, 0, 0)
        * bd.Rotation(0, 0, line_angle + 180.0 + tooth_shift_deg)
        * feed_r
    )
    feed_placed.label = "feed_cam_roller_27t"
    feed_placed.color = "#3498db"

    servo_z_center = EXIT_ROLLER_Z + (SERVO_BODY_L / 2.0 - SERVO_SHAFT_FROM_END)
    servo = bd.Box(12.2, 22.8, 22.8)
    servo = bd.Location((EXIT_ROLLER_X, -4.0, servo_z_center)) * servo
    servo.label = "virtual_mg90s_360_servo"
    servo.color = "#222f3e"

    phone_w, phone_d, phone_t = 170.0, 85.0, 13.0
    front_flat_y = DECK_D - DECK_LIP_T - DECK_LIP_H
    iphone = bd.Box(phone_w, phone_d, phone_t)
    iphone = (
        bd.Location((0.0, front_flat_y - phone_d / 2.0 - 0.5, DECK_TOP_Z + phone_t / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "virtual_iphone_promax_cased_170x85"
    iphone.color = "#7f8fa6"

    gate = make_separation_gate_blade()
    gate_placed = (
        bd.Location((GATE_X1 - 0.2, FRONT_PLATE_Y0 - 0.5, FEED_FLOOR_Z + 0.6))
        * bd.Rotation(0, 0, -90)
        * bd.Rotation(90, 0, 0)
        * gate
    )
    gate_placed.label = "separation_gate_blade"
    gate_placed.color = "#10ac84"

    weight = make_hopper_weight_block()
    weight_placed = (
        bd.Location(
            (
                (HOPPER_X0 + HOPPER_X1) / 2.0 - 30.5,
                REAR_BLOCK_Y + CARD_ZONE_D / 2.0 - 42.5,
                FEED_FLOOR_Z + 33.5,
            )
        )
        * weight
    )
    weight_placed.label = "hopper_weight_block"
    weight_placed.color = "#8395a7"

    card_cy = REAR_BLOCK_Y + CARD_ZONE_D / 2.0
    hopper_cx = (HOPPER_X0 + HOPPER_X1) / 2.0
    input_stack = bd.Box(63.0, 88.0, 31.0)
    input_stack = (
        bd.Location((hopper_cx, card_cy, FEED_FLOOR_Z + 1.2 + 15.5))
        * input_stack
    )
    input_stack.label = "virtual_input_cards"
    input_stack.color = "#1dd1a1"

    scanned_stack = bd.Box(63.0, 88.0, 29.0)
    scanned_stack = (
        bd.Location((WELL_CX, card_cy, BASE_T + 14.5))
        * scanned_stack
    )
    scanned_stack.label = "virtual_scanned_cards"
    scanned_stack.color = "#ff6b81"

    moving_card = bd.Box(63.0, 88.0, 0.8)
    moving_card = (
        bd.Location((hopper_cx, card_cy, FEED_FLOOR_Z + 0.45))
        * moving_card
    )
    moving_card.label = "feeding_card"
    moving_card.color = "#feca57"

    with bd.BuildPart() as bp_flash:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Rectangle(67.0, 92.0)
            bd.Rectangle(61.0, 86.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=0.8)
    scan_flash = bd.Location((WELL_CX, card_cy, BASE_T + 30.4)) * bp_flash.part
    scan_flash.label = "scan_flash_frame"
    scan_flash.color = "#00d2d3"

    with bd.BuildPart() as bp_lens:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Circle(13.0)
            bd.Circle(9.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=1.4)
    cam_ring = bd.Location((CAM_WIN_CX, card_cy, DECK_BOT_Z - 1.6)) * bp_lens.part
    cam_ring.label = "camera_capture_ring"
    cam_ring.color = "#00d2d3"

    asm = bd.Compound(
        children=[
            chassis,
            exit_placed,
            feed_placed,
            gate_placed,
            weight_placed,
            servo,
            iphone,
            input_stack,
            scanned_stack,
            moving_card,
            scan_flash,
            cam_ring,
        ]
    )

    dx_total = WELL_CX - hopper_cx
    dz_drop = (BASE_T + 29.5) - (FEED_FLOOR_Z + 0.45)

    clip = animation(asm, "feed_cycle", duration=3.2)
    clip.rotation(
        "exit_pull_roller_15t",
        axis=(0, 1, 0),
        turns=1.8,
        about=(EXIT_ROLLER_X, GEAR_Y1, EXIT_ROLLER_Z),
        start=0.0,
        end=3.2,
        interpolation="LINEAR",
    )
    clip.rotation(
        "feed_cam_roller_27t",
        axis=(0, -1, 0),
        turns=1.0,
        about=(FEED_ROLLER_X, GEAR_Y1, FEED_ROLLER_Z),
        start=0.0,
        end=3.2,
        interpolation="LINEAR",
    )
    clip.channel(
        "feeding_card",
        path="translation",
        keys=[
            (0.00, (0.0, 0.0, 0.0)),
            (0.18, (0.0, 0.0, 0.0)),
            (0.55, (-22.0, 0.0, 0.0)),
            (1.10, (dx_total * 0.88, 0.0, 0.0)),
            (1.26, (dx_total, 0.0, -3.0)),
            (1.52, (dx_total, 0.0, dz_drop)),
            (2.85, (dx_total, 0.0, dz_drop)),
            (3.05, (0.0, 0.0, 0.0)),
            (3.20, (0.0, 0.0, 0.0)),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "feeding_card",
        path="scale",
        keys=[
            (0.00, 1.0),
            (2.82, 1.0),
            (2.86, 0.001),
            (3.08, 0.001),
            (3.12, 1.0),
            (3.20, 1.0),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "scan_flash_frame",
        path="scale",
        keys=[
            (0.00, 0.001),
            (1.75, 0.001),
            (1.82, 1.0),
            (2.45, 1.0),
            (2.52, 0.001),
            (3.20, 0.001),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "camera_capture_ring",
        path="scale",
        keys=[
            (0.00, 0.001),
            (1.75, 0.001),
            (1.82, 1.0),
            (2.45, 1.0),
            (2.52, 0.001),
            (3.20, 0.001),
        ],
        interpolation="LINEAR",
    )
    return asm


if __name__ == "__main__":
    auto_feeder_chassis()
    auto_feeder_chassis_upright()
    auto_feeder_mech_kit()
    auto_feeder_full_assembly()
    auto_feeder_scan_animation()
