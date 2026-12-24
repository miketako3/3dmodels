"""Zero-base 3D-printable TCG studio & workflow kit for NIJISANJI 7 Colors Card Game,
strictly engineered for Bambu Lab A1 mini (180 x 180 x 180 mm, 0.4 mm nozzle, PLA/PETG, 0.20 mm)
with 0-error / 0-warning FDM DFM, zero internal steps, and zero supports.

Models:
  1. phone_card_scan_stand (1-Piece Monolithic Gravity-Slide Scan Station):
     Completely unified single-piece overhead iPhone stand + large 45-deg gravity slide chute
     + wide 4-sided self-centering funnel + bottom card stacking well (~70 bare / ~48 sleeved).
     Prints lying flat on its back spine (0 overhangs, 0 supports, 0 assembly):
     - Toss cards casually onto the huge 116 mm wide front slide -> cards glide down into the
       69.5 x 94.5 mm well, squared cleanly against the back stop by a 5-deg gravity floor.
     - Large 45-deg-arched side finger windows let bright desk light reach card #1 and let
       you grab the whole neat stack in one hand.
     - Overhead U-shaped phone deck (158 mm clearance) supports iPhone symmetrically with a
       64 x 70 mm open camera window centered directly over the card stack.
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

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

SCAN_WIDTH = 124.0
SCAN_BASE_T = 6.0
SCAN_DECK_T = 6.0
SCAN_CLEAR_H = 158.5
SCAN_TOTAL_H = SCAN_BASE_T + SCAN_CLEAR_H + SCAN_DECK_T
SCAN_SPINE_T = 10.0
SCAN_DECK_D = 122.0
SCAN_CAM_WIN_W = 64.0
SCAN_CAM_WIN_D = 72.0
SCAN_TOP_GUSSET = 22.0
SCAN_DECK_RAIL_H = 3.5
SCAN_DECK_RAIL_T = 3.2

CHUTE_CARD_W = 69.5
CHUTE_CARD_D = 94.5
CHUTE_SIDE_WALL_MIN = 4.0
CHUTE_WELL_Y0 = SCAN_SPINE_T + 22.0
CHUTE_WELL_Y1 = CHUTE_WELL_Y0 + CHUTE_CARD_D
CHUTE_FRONT_SLIDE_LEN = 45.5
CHUTE_TOTAL_D = CHUTE_WELL_Y1 + CHUTE_FRONT_SLIDE_LEN
CHUTE_BACK_RAMP_Z = 32.0
CHUTE_FRONT_SLIDE_TOP_Z = 50.0
CHUTE_SIDE_FUNNEL_BOT_Z = 22.0
CHUTE_SIDE_FUNNEL_TOP_Z = CHUTE_FRONT_SLIDE_TOP_Z
CHUTE_FLOOR_TILT_Z = 4.5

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
    in desktop upright coordinates (X centered around 0, Y=0 back spine to front, Z=0 base up).
    Every surface is designed >= 45 deg when rotated +90 deg around X (lying on Y=0 back spine).
    """
    hw = SCAN_WIDTH / 2.0
    z_deck_bot = SCAN_BASE_T + SCAN_CLEAR_H
    z_deck_top = SCAN_TOTAL_H
    z_floor_back = SCAN_BASE_T
    z_floor_front = SCAN_BASE_T + CHUTE_FLOOR_TILT_Z

    cframe_yz = [
        (0.0, 0.0),
        (CHUTE_TOTAL_D, 0.0),
        (CHUTE_TOTAL_D, CHUTE_FRONT_SLIDE_TOP_Z),
        (CHUTE_WELL_Y1, z_floor_front),
        (CHUTE_WELL_Y0, z_floor_back),
        (SCAN_SPINE_T, CHUTE_BACK_RAMP_Z),
        (SCAN_SPINE_T, z_deck_bot - SCAN_TOP_GUSSET),
        (SCAN_SPINE_T + SCAN_TOP_GUSSET, z_deck_bot),
        (SCAN_DECK_D, z_deck_bot),
        (SCAN_DECK_D, z_deck_top),
        (0.0, z_deck_top),
    ]

    inner_hw = CHUTE_CARD_W / 2.0
    outer_mouth_hw = hw - CHUTE_SIDE_WALL_MIN
    funnel_dx = outer_mouth_hw - inner_hw
    side_wall_h = CHUTE_FRONT_SLIDE_TOP_Z

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-hw)):
            bd.Polygon(*cframe_yz, align=None)
        bd.extrude(amount=SCAN_WIDTH)

        for sign in (-1.0, 1.0):
            x_outer = sign * hw
            x_lip = sign * outer_mouth_hw
            x_inner = sign * inner_hw
            z_flare_bot = CHUTE_SIDE_FUNNEL_TOP_Z - funnel_dx
            pts_xz = [
                (x_outer, 0.0),
                (x_inner, 0.0),
                (x_inner, z_flare_bot),
                (x_lip, CHUTE_SIDE_FUNNEL_TOP_Z),
                (x_outer, CHUTE_SIDE_FUNNEL_TOP_Z),
            ]
            if sign < 0.0:
                pts_xz = list(reversed(pts_xz))
            with bd.BuildSketch(bd.Plane.XZ.offset(-SCAN_SPINE_T)):
                bd.Polygon(*pts_xz, align=None)
            bd.extrude(amount=-(CHUTE_TOTAL_D - SCAN_SPINE_T))

        win_y0 = SCAN_DECK_D - SCAN_CAM_WIN_D
        with bd.Locations((0.0, win_y0 + (SCAN_CAM_WIN_D + 4.0) / 2.0, z_deck_bot + SCAN_DECK_T / 2.0)):
            bd.Box(SCAN_CAM_WIN_W, SCAN_CAM_WIN_D + 4.0, SCAN_DECK_T + 6.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, SCAN_DECK_RAIL_T / 2.0, z_deck_top + SCAN_DECK_RAIL_H / 2.0)):
            bd.Box(SCAN_WIDTH, SCAN_DECK_RAIL_T, SCAN_DECK_RAIL_H)

        grab_y_bot = CHUTE_WELL_Y0 + 18.0
        grab_z_bot = z_floor_front + 2.0
        grab_flat_y = 22.0
        grab_diag = CHUTE_FRONT_SLIDE_TOP_Z + 4.0 - grab_z_bot
        with bd.BuildSketch(bd.Plane.YZ.offset(-hw - 2.0)):
            bd.Polygon(
                (grab_y_bot, grab_z_bot),
                (grab_y_bot + grab_flat_y, grab_z_bot),
                (grab_y_bot + grab_flat_y + grab_diag, grab_z_bot + grab_diag),
                (grab_y_bot, grab_z_bot + grab_diag),
                align=None,
            )
        bd.extrude(amount=SCAN_WIDTH + 4.0, mode=bd.Mode.SUBTRACT)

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
    """Upright real-world usage check with virtual iPhone 16 Pro & 40-card sleeved stack inside chute."""
    stand_up = _build_monolithic_chute_stand_upright()
    stand_up.label = "phone_card_scan_stand_upright"
    stand_up.color = "#2f3640"

    iphone = bd.Box(149.6, 71.5, 8.25)
    iphone = (
        bd.Location((32.0, SCAN_SPINE_T + 56.0, SCAN_TOTAL_H + 8.25 / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "test_iphone_16_pro"
    iphone.color = "#7f8fa6"

    well_cy = (CHUTE_WELL_Y0 + CHUTE_WELL_Y1) / 2.0
    tilt_deg = math.degrees(math.atan2(CHUTE_FLOOR_TILT_Z, CHUTE_CARD_D))
    card_stack = bd.Box(67.0, 92.0, 14.0)
    card_stack = (
        bd.Location((0.0, well_cy, SCAN_BASE_T + CHUTE_FLOOR_TILT_Z / 2.0 + 7.6))
        * bd.Rotation(tilt_deg, 0.0, 0.0)
        * card_stack
    )
    card_stack.label = "test_card_stack_67x92"
    card_stack.color = "#e02060"

    return bd.Compound(children=[stand_up, iphone, card_stack])


if __name__ == "__main__":
    phone_card_scan_stand()
    phone_card_scan_stand_upright()
    post_scan_sort_tray()
    card_display_stand_single()
    card_display_stand_triple()
    card_display_kit_plate()
    studio_kit_fit_assembly()
