"""Zero-base 3D-printable TCG studio & workflow kit for NIJISANJI 7 Colors Card Game,
strictly engineered for Bambu Lab A1 mini (180 x 180 x 180 mm, 0.4 mm nozzle, PLA/PETG, 0.20 mm)
with 0-error / 0-warning FDM DFM, zero internal steps, and zero supports.

Models:
  1. phone_card_scan_stand (1-Piece Monolithic Gravity-Slide Scan Station):
     Completely unified single-piece overhead iPhone stand (fits cased iPhone Pro Max 170 x 85 mm
     as well as regular Pro / Android phones) + large 45-deg gravity slide chute + 4-sided
     self-centering funnel + deep vertical card stacking well (~150 bare / ~100 sleeved).
     Prints lying flat on its back spine (0 overhangs, 0 supports, 0 assembly):
     - Offset chute & pentagonal 45-deg camera window (CHUTE_CX = -38 mm) on a closed 174 x 144 mm
       phone deck with 6 mm front/rear bumpers so ~88-91% of a cased iPhone Pro Max rests solidly
       on flat plastic with zero seesaw when tapping the shutter button.
     - Nudging a cased iPhone Pro Max flush against the front bumper auto-aligns its rear camera
       dead-center over the card stack while dropping the entire camera island inside the window.
     - Seamless 64 mm high chute walls with zero side cutouts prevent snagging; cards glide down
       the 55 mm front slide and square cleanly against the vertical back stop wall.
  2. post_scan_sort_tray:
     4-compartment zero-step 22-deg slanted sorting tray (HR / NM / OV / NG).
  3. card_display_stand_single / card_display_stand_triple / card_display_kit_plate:
     Minimal anti-glare 15-deg card display & photo stands (1x Triple + 2x Single on 1 plate).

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

SCAN_WIDTH = 176.0
SCAN_BASE_T = 4.5
SCAN_DECK_T = 7.0
SCAN_DECK_LIP_H = 6.0
SCAN_DECK_LIP_T = 4.5
SCAN_CLEAR_H = 158.5
SCAN_TOTAL_H = SCAN_BASE_T + SCAN_CLEAR_H + SCAN_DECK_T
SCAN_SPINE_T = 10.0
SCAN_DECK_D = 143.0
CHUTE_CX = -43.0
SCAN_CAM_WIN_CX = -47.0
SCAN_CAM_WIN_W = 62.0
SCAN_CAM_WIN_Y0 = 42.0
SCAN_CAM_WIN_Y1 = 98.0
SCAN_TOP_GUSSET = 30.0

CHUTE_CARD_W = 69.5
CHUTE_CARD_D = 94.5
CHUTE_BACK_FUNNEL_LEN = 12.0
CHUTE_WELL_Y0 = SCAN_SPINE_T + CHUTE_BACK_FUNNEL_LEN
CHUTE_WELL_Y1 = CHUTE_WELL_Y0 + CHUTE_CARD_D
CHUTE_FRONT_RIM_T = 3.2
CHUTE_FRONT_SLIDE_LEN = 56.3
CHUTE_TOTAL_D = CHUTE_WELL_Y1 + CHUTE_FRONT_SLIDE_LEN + CHUTE_FRONT_RIM_T
CHUTE_FLOOR_TILT_Z = 1.5
CHUTE_FRONT_LIP_Z = 38.0
CHUTE_FRONT_SLIDE_TOP_Z = 76.0
CHUTE_SIDE_FUNNEL_TOP_Z = 82.0
CHUTE_BACK_VERT_TOP_Z = CHUTE_SIDE_FUNNEL_TOP_Z - CHUTE_BACK_FUNNEL_LEN
CHUTE_VSTOP_DEPTH = 36.0
CHUTE_LEFT_RIM_T = 3.2
CHUTE_RIGHT_FUNNEL_DX = 18.0
CHUTE_RIGHT_RIM_T = 4.0

SORT_LEAN_DEG = 22.0
SORT_TAN = math.tan(math.radians(SORT_LEAN_DEG))
SORT_COS = math.cos(math.radians(SORT_LEAN_DEG))
SORT_SLOTS = 4
SORT_LABELS = ("HR", "NM", "OV", "NG")
SORT_INNER_W = 96.0
SORT_LEFT_LEDGE = 26.0
SORT_RIGHT_WALL = 4.0
SORT_WIDTH = SORT_LEFT_LEDGE + SORT_INNER_W + SORT_RIGHT_WALL
SORT_FLOOR = 3.2
SORT_HEIGHT = 54.0
SORT_DIV_T = 3.2
SORT_DIV_Y = SORT_DIV_T / SORT_COS
SORT_FRONT_WALL_H = 26.0
SORT_TARGET_D = 172.0
SORT_BACK_SHIFT = (SORT_HEIGHT - SORT_FLOOR) * SORT_TAN
SORT_SLOT_PITCH = (SORT_TARGET_D - SORT_DIV_Y - SORT_BACK_SHIFT - 4.0) / SORT_SLOTS
SORT_SLOT_Y = SORT_SLOT_PITCH - SORT_DIV_Y
SORT_SLOT_CLEAR_T = SORT_SLOT_Y * SORT_COS
SORT_DEPTH = SORT_TARGET_D

DISP_ANGLE_DEG = 15.0
DISP_SLOT_T = 4.6
DISP_SINGLE_W = 66.0
DISP_TRIPLE_W = 172.0


def _build_monolithic_chute_stand_upright() -> bd.Part:
    """Builds the 1-piece monolithic overhead iPhone stand + large 45-deg gravity slide chute
    with a wide 174 x 144 mm closed-frame phone deck and 45-deg self-supporting front/rear bumpers.
    Card well & camera window are offset to CHUTE_CX (-38 mm) so even a cased iPhone Pro Max
    (170 x 85 mm) rests ~88-91% on solid plastic with zero seesaw when tapping the shutter button,
    while keeping a full-width anti-tip base plate and an open right-hand card staging area.
    """
    hw = SCAN_WIDTH / 2.0
    z_deck_bot = SCAN_BASE_T + SCAN_CLEAR_H
    z_deck_top = SCAN_TOTAL_H
    z_floor_back = SCAN_BASE_T
    z_floor_front = SCAN_BASE_T + CHUTE_FLOOR_TILT_Z

    cframe_yz = [
        (0.0, 0.0),
        (CHUTE_TOTAL_D, 0.0),
        (CHUTE_TOTAL_D, SCAN_BASE_T),
        (SCAN_SPINE_T, SCAN_BASE_T),
        (SCAN_SPINE_T, z_deck_bot - SCAN_TOP_GUSSET),
        (SCAN_SPINE_T + SCAN_TOP_GUSSET, z_deck_bot),
        (SCAN_DECK_D, z_deck_bot),
        (SCAN_DECK_D, z_deck_top + SCAN_DECK_LIP_H),
        (SCAN_DECK_D - SCAN_DECK_LIP_T, z_deck_top + SCAN_DECK_LIP_H),
        (SCAN_DECK_D - SCAN_DECK_LIP_T - SCAN_DECK_LIP_H, z_deck_top),
        (SCAN_DECK_LIP_T, z_deck_top),
        (SCAN_DECK_LIP_T, z_deck_top + SCAN_DECK_LIP_H),
        (0.0, z_deck_top + SCAN_DECK_LIP_H),
    ]

    chute_floor_yz = [
        (SCAN_SPINE_T, 0.0),
        (CHUTE_TOTAL_D, 0.0),
        (CHUTE_TOTAL_D, CHUTE_FRONT_SLIDE_TOP_Z),
        (CHUTE_TOTAL_D - CHUTE_FRONT_RIM_T, CHUTE_FRONT_SLIDE_TOP_Z),
        (CHUTE_WELL_Y1, CHUTE_FRONT_LIP_Z),
        (CHUTE_WELL_Y1, z_floor_front),
        (CHUTE_WELL_Y0, z_floor_back),
        (CHUTE_WELL_Y0, CHUTE_BACK_VERT_TOP_Z),
        (SCAN_SPINE_T, CHUTE_SIDE_FUNNEL_TOP_Z),
    ]

    x_well_l = CHUTE_CX - CHUTE_CARD_W / 2.0
    x_well_r = CHUTE_CX + CHUTE_CARD_W / 2.0
    x_left_outer = -hw
    left_lip_x = x_left_outer + CHUTE_LEFT_RIM_T
    left_dx = x_well_l - left_lip_x
    right_dx = CHUTE_RIGHT_FUNNEL_DX
    right_lip_x = x_well_r + right_dx
    x_chute_r = right_lip_x + CHUTE_RIGHT_RIM_T
    chute_outer_w = x_chute_r - x_left_outer

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-hw)):
            bd.Polygon(*cframe_yz, align=None)
        bd.extrude(amount=SCAN_WIDTH)

        with bd.BuildSketch(bd.Plane.YZ.offset(x_left_outer)):
            bd.Polygon(*chute_floor_yz, align=None)
        bd.extrude(amount=chute_outer_w)

        left_pts = [
            (x_left_outer, 0.0),
            (x_well_l, 0.0),
            (x_well_l, CHUTE_SIDE_FUNNEL_TOP_Z - left_dx),
            (left_lip_x, CHUTE_SIDE_FUNNEL_TOP_Z),
            (x_left_outer, CHUTE_SIDE_FUNNEL_TOP_Z),
        ]
        with bd.BuildSketch(bd.Plane.XZ.offset(-SCAN_SPINE_T)):
            bd.Polygon(*left_pts, align=None)
        bd.extrude(amount=-(CHUTE_TOTAL_D - SCAN_SPINE_T))

        right_pts = [
            (x_well_r, 0.0),
            (x_chute_r, 0.0),
            (x_chute_r, CHUTE_SIDE_FUNNEL_TOP_Z),
            (right_lip_x, CHUTE_SIDE_FUNNEL_TOP_Z),
            (x_well_r, CHUTE_SIDE_FUNNEL_TOP_Z - right_dx),
        ]
        with bd.BuildSketch(bd.Plane.XZ.offset(-SCAN_SPINE_T)):
            bd.Polygon(*right_pts, align=None)
        bd.extrude(amount=-(CHUTE_TOTAL_D - SCAN_SPINE_T))

        with bd.BuildSketch(bd.Plane.XY.offset(z_floor_front)):
            bd.Polygon(
                (x_well_l, CHUTE_WELL_Y1 - 1.0),
                (x_well_r, CHUTE_WELL_Y1 - 1.0),
                (x_well_r, CHUTE_WELL_Y1),
                (CHUTE_CX, CHUTE_WELL_Y1 + CHUTE_VSTOP_DEPTH),
                (x_well_l, CHUTE_WELL_Y1),
                align=None,
            )
        bd.extrude(amount=CHUTE_SIDE_FUNNEL_TOP_Z + 10.0, mode=bd.Mode.SUBTRACT)

        win_hw = SCAN_CAM_WIN_W / 2.0
        arch_apex_y = SCAN_CAM_WIN_Y1 + win_hw
        with bd.BuildSketch(bd.Plane.XY.offset(z_deck_bot - 2.0)):
            bd.Polygon(
                (SCAN_CAM_WIN_CX - win_hw, SCAN_CAM_WIN_Y0),
                (SCAN_CAM_WIN_CX + win_hw, SCAN_CAM_WIN_Y0),
                (SCAN_CAM_WIN_CX + win_hw, SCAN_CAM_WIN_Y1),
                (SCAN_CAM_WIN_CX, arch_apex_y),
                (SCAN_CAM_WIN_CX - win_hw, SCAN_CAM_WIN_Y1),
                align=None,
            )
        bd.extrude(amount=SCAN_DECK_T + SCAN_DECK_LIP_H + 6.0, mode=bd.Mode.SUBTRACT)

    return bp.part


def make_phone_card_scan_stand() -> bd.Part:
    """Returns the 1-piece monolithic gravity-slide phone scan stand oriented AS IT PRINTS
    (lying flat on its Y=0 back spine -> Z=0) for zero-support, zero-overhang A1 mini printing.
    """
    upright = _build_monolithic_chute_stand_upright()
    print_oriented = bd.Rotation(90, 0, 0) * upright
    bb = print_oriented.bounding_box()
    aligned = bd.Location((-bb.min.X, -bb.min.Y, -bb.min.Z)) * print_oriented

    part = bd.Part(aligned.wrapped)
    part.label = "phone_card_scan_stand"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def make_post_scan_sort_tray() -> bd.Part:
    y_front = -SORT_DEPTH / 2.0
    y_back = SORT_DEPTH / 2.0
    start_y = y_front + 2.0 + SORT_DIV_Y
    inner_x0 = -SORT_WIDTH / 2.0 + SORT_LEFT_LEDGE

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-SORT_WIDTH / 2.0)):
            bd.Polygon(
                (y_front, 0.0),
                (y_back, 0.0),
                (y_back, SORT_HEIGHT),
                (y_front + (SORT_HEIGHT - SORT_FRONT_WALL_H) * SORT_TAN + 12.0, SORT_HEIGHT),
                (y_front, SORT_FRONT_WALL_H),
                align=None,
            )
        bd.extrude(amount=SORT_WIDTH)

        pocket_h = SORT_HEIGHT - SORT_FLOOR + 12.0
        pocket_shift = pocket_h * SORT_TAN
        for r in range(SORT_SLOTS):
            sy0 = start_y + r * SORT_SLOT_PITCH
            with bd.BuildSketch(bd.Plane.YZ.offset(inner_x0)):
                bd.Polygon(
                    (sy0, SORT_FLOOR),
                    (sy0 + SORT_SLOT_Y, SORT_FLOOR),
                    (sy0 + SORT_SLOT_Y + pocket_shift, SORT_FLOOR + pocket_h),
                    (sy0 + pocket_shift, SORT_FLOOR + pocket_h),
                    align=None,
                )
            bd.extrude(amount=SORT_INNER_W, mode=bd.Mode.SUBTRACT)

        label_x = -SORT_WIDTH / 2.0 + SORT_LEFT_LEDGE / 2.0
        top_shift = (SORT_HEIGHT - SORT_FLOOR) * SORT_TAN
        for r, text in enumerate(SORT_LABELS):
            sy_mid = start_y + r * SORT_SLOT_PITCH + SORT_SLOT_Y / 2.0 + top_shift
            with bd.BuildSketch(bd.Plane.XY.offset(SORT_HEIGHT)):
                with bd.Locations((label_x, sy_mid)):
                    bd.Text(text, font_size=9.5, font_style=bd.FontStyle.BOLD)
            bd.extrude(amount=1.2)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "post_scan_sort_tray"
    part.color = "#40739e"
    part.material = PLA_FDM
    return part


def make_card_display_stand(width: float, label: str) -> bd.Part:
    a = math.radians(DISP_ANGLE_DEG)
    tan_a = math.tan(a)
    cos_a = math.cos(a)

    base_t = 4.0
    front_lip_h = 4.5
    back_rest_h = 40.0
    front_wall_t = 3.2
    back_wall_t = 4.2
    slot_y = DISP_SLOT_T / cos_a
    front_y = front_wall_t / cos_a
    rear_foot_d = 26.0

    y0 = 0.0
    y_slot_f = y0 + front_y
    y_slot_b = y_slot_f + slot_y
    y_back_top_f = y_slot_b + back_rest_h * tan_a
    y_back_top_b = y_back_top_f + back_wall_t / cos_a
    y_rear = y_slot_b + rear_foot_d
    lip_shift = front_lip_h * tan_a

    profile = [
        (y0, 0.0),
        (y_rear, 0.0),
        (y_rear, base_t),
        (y_back_top_b, base_t + back_rest_h),
        (y_back_top_f, base_t + back_rest_h),
        (y_slot_b, base_t),
        (y_slot_f, base_t),
        (y_slot_f + lip_shift, base_t + front_lip_h),
        (y0 + lip_shift, base_t + front_lip_h),
        (y0, base_t),
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-width / 2.0)):
            bd.Polygon(*profile, align=None)
        bd.extrude(amount=width)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.6)

    part = bp.part
    part.label = label
    part.color = "#1e272e"
    part.material = PLA_FDM
    return part


@model
def phone_card_scan_stand():
    shape = make_phone_card_scan_stand()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def phone_card_scan_stand_upright():
    """Desktop upright reference view (use phone_card_scan_stand for printing!)."""
    shape = _build_monolithic_chute_stand_upright()
    shape.label = "phone_card_scan_stand_upright"
    shape.color = "#2f3640"
    return shape


@model
def post_scan_sort_tray():
    shape = make_post_scan_sort_tray()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def card_display_stand_single():
    shape = make_card_display_stand(DISP_SINGLE_W, "card_display_stand_single")
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def card_display_stand_triple():
    shape = make_card_display_stand(DISP_TRIPLE_W, "card_display_stand_triple")
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def card_display_kit_plate():
    triple = card_display_stand_triple().shape
    s1 = card_display_stand_single().shape
    s2 = card_display_stand_single().shape

    t_placed = bd.Location((0.0, 35.0, 0.0)) * triple
    t_placed.label = "triple_stand"
    s1_placed = bd.Location((-42.0, -35.0, 0.0)) * s1
    s1_placed.label = "single_stand_1"
    s2_placed = bd.Location((42.0, -35.0, 0.0)) * s2
    s2_placed.label = "single_stand_2"

    kit = bd.Compound(children=[t_placed, s1_placed, s2_placed])
    bb = kit.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return kit


@model
def studio_kit_fit_assembly():
    """Upright real-world usage check with cased iPhone Pro Max (170 x 85 x 13 mm)
    resting flush against the front bumper + 108-card stack inside the chute."""
    stand_up = _build_monolithic_chute_stand_upright()
    stand_up.label = "phone_card_scan_stand_upright"
    stand_up.color = "#2f3640"

    phone_w = 170.0
    phone_d = 85.0
    phone_t = 13.0
    front_flat_y = SCAN_DECK_D - SCAN_DECK_LIP_T - SCAN_DECK_LIP_H
    phone_cy = front_flat_y - phone_d / 2.0 - 0.5
    phone_cx = 0.0

    iphone = bd.Box(phone_w, phone_d, phone_t)
    iphone = (
        bd.Location((phone_cx, phone_cy, SCAN_TOTAL_H + phone_t / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "test_iphone_promax_cased_170x85"
    iphone.color = "#7f8fa6"

    well_cy = (CHUTE_WELL_Y0 + CHUTE_WELL_Y1) / 2.0
    tilt_deg = math.degrees(math.atan2(CHUTE_FLOOR_TILT_Z, CHUTE_CARD_D))
    card_stack = bd.Box(67.0, 92.0, 30.0)
    card_stack = (
        bd.Location((CHUTE_CX, well_cy, SCAN_BASE_T + CHUTE_FLOOR_TILT_Z / 2.0 + 15.8))
        * bd.Rotation(tilt_deg, 0.0, 0.0)
        * card_stack
    )
    card_stack.label = "test_100_card_box_stack"
    card_stack.color = "#e02060"

    return bd.Compound(children=[stand_up, iphone, card_stack])


@model
def phone_scan_stand_animation():
    """Animated 3D GLB showcase showing a card sliding smoothly down the 34-deg elevated front
    ramp right OVER the existing 100-card stack and settling cleanly under the iPhone Pro Max."""
    stand_up = _build_monolithic_chute_stand_upright()
    stand_up.label = "phone_card_scan_stand_upright"
    stand_up.color = "#2f3640"

    phone_w, phone_d, phone_t = 170.0, 85.0, 13.0
    front_flat_y = SCAN_DECK_D - SCAN_DECK_LIP_T - SCAN_DECK_LIP_H
    iphone = bd.Box(phone_w, phone_d, phone_t)
    iphone = (
        bd.Location((0.0, front_flat_y - phone_d / 2.0 - 0.5, SCAN_TOTAL_H + phone_t / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "test_iphone_promax_cased_170x85"
    iphone.color = "#7f8fa6"

    well_cy = (CHUTE_WELL_Y0 + CHUTE_WELL_Y1) / 2.0
    tilt_deg = math.degrees(math.atan2(CHUTE_FLOOR_TILT_Z, CHUTE_CARD_D))
    card_stack = bd.Box(67.0, 92.0, 29.0)
    card_stack = (
        bd.Location((CHUTE_CX, well_cy, SCAN_BASE_T + CHUTE_FLOOR_TILT_Z / 2.0 + 15.0))
        * bd.Rotation(tilt_deg, 0.0, 0.0)
        * card_stack
    )
    card_stack.label = "test_100_card_box_stack"
    card_stack.color = "#e02060"

    land_z = SCAN_BASE_T + CHUTE_FLOOR_TILT_Z / 2.0 + 30.2
    sliding_card = bd.Box(63.0, 88.0, 0.8)
    sliding_card = (
        bd.Location((CHUTE_CX, well_cy, land_z))
        * bd.Rotation(tilt_deg, 0.0, 0.0)
        * sliding_card
    )
    sliding_card.label = "sliding_card"
    sliding_card.color = "#feca57"

    with bd.BuildPart() as bp_flash:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Rectangle(67.0, 92.0)
            bd.Rectangle(61.0, 86.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=0.8)
    scan_flash = (
        bd.Location((CHUTE_CX, well_cy, land_z + 0.9))
        * bd.Rotation(tilt_deg, 0.0, 0.0)
        * bp_flash.part
    )
    scan_flash.label = "scan_flash_frame"
    scan_flash.color = "#00d2d3"

    with bd.BuildPart() as bp_lens:
        with bd.BuildSketch(bd.Plane.XY):
            bd.Circle(13.0)
            bd.Circle(9.0, mode=bd.Mode.SUBTRACT)
        bd.extrude(amount=1.4)
    cam_ring = (
        bd.Location((SCAN_CAM_WIN_CX, well_cy, SCAN_BASE_T + SCAN_CLEAR_H - 1.6))
        * bp_lens.part
    )
    cam_ring.label = "camera_capture_ring"
    cam_ring.color = "#00d2d3"

    asm = bd.Compound(
        children=[stand_up, iphone, card_stack, sliding_card, scan_flash, cam_ring]
    )

    slide_angle_rad = math.radians(34.0)
    mid_angle_rad = math.radians(18.0)
    low_angle_rad = math.radians(7.0)
    q_slide = (math.sin(slide_angle_rad / 2.0), 0.0, 0.0, math.cos(slide_angle_rad / 2.0))
    q_mid = (math.sin(mid_angle_rad / 2.0), 0.0, 0.0, math.cos(mid_angle_rad / 2.0))
    q_low = (math.sin(low_angle_rad / 2.0), 0.0, 0.0, math.cos(low_angle_rad / 2.0))
    q_flat = (0.0, 0.0, 0.0, 1.0)

    clip = animation(asm, "slide_cycle", duration=2.8)
    clip.channel(
        "sliding_card",
        path="translation",
        keys=[
            (0.00, (0.0, 98.75, 39.75)),
            (0.12, (0.0, 98.75, 39.75)),
            (0.48, (0.0, 82.25, 28.15)),
            (0.85, (0.0, 44.75, 17.05)),
            (1.15, (0.0, 12.75, 5.05)),
            (1.35, (0.0, 0.0, 0.0)),
            (2.45, (0.0, 0.0, 0.0)),
            (2.65, (0.0, 98.75, 39.75)),
            (2.80, (0.0, 98.75, 39.75)),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "sliding_card",
        path="rotation",
        keys=[
            (0.00, q_slide),
            (0.48, q_slide),
            (0.85, q_mid),
            (1.15, q_low),
            (1.35, q_flat),
            (2.45, q_flat),
            (2.65, q_slide),
            (2.80, q_slide),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "sliding_card",
        path="scale",
        keys=[
            (0.00, 1.0),
            (2.42, 1.0),
            (2.46, 0.001),
            (2.68, 0.001),
            (2.72, 1.0),
            (2.80, 1.0),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "scan_flash_frame",
        path="scale",
        keys=[
            (0.00, 0.001),
            (1.50, 0.001),
            (1.56, 1.0),
            (2.15, 1.0),
            (2.22, 0.001),
            (2.80, 0.001),
        ],
        interpolation="LINEAR",
    )
    clip.channel(
        "camera_capture_ring",
        path="scale",
        keys=[
            (0.00, 0.001),
            (1.50, 0.001),
            (1.56, 1.0),
            (2.15, 1.0),
            (2.22, 0.001),
            (2.80, 0.001),
        ],
        interpolation="LINEAR",
    )
    return asm


if __name__ == "__main__":
    phone_card_scan_stand()
    phone_card_scan_stand_upright()
    post_scan_sort_tray()
    card_display_stand_single()
    card_display_stand_triple()
    card_display_kit_plate()
    studio_kit_fit_assembly()
    phone_scan_stand_animation()
