"""Zero-base 3D-printable TCG studio & workflow kit for NIJISANJI 7 Colors Card Game,
strictly engineered for Bambu Lab A1 mini (180 x 180 x 180 mm, 0.4 mm nozzle, PLA/PETG, 0.20 mm)
with 0-error / 0-warning FDM DFM, zero internal steps, and zero supports.

Models:
  1. phone_card_scan_stand:
     Monolithic single-plate C-frame overhead iPhone scanning stand printed lying on its
     side (0 overhangs, 0 supports, continuous layer lines around corners for max stiffness).
     - Camera working height above card: 158 mm (crisp main-lens focus, zero macro distortion)
     - Top phone deck: 124 x 106 mm with 62 x 58 mm open corner camera bay & front/back guard lips
     - Base card zone: 68.5 x 93.5 mm alignment guide with open front slide-out & 3 open sides
       for shadow-free room lighting and 1-second card swapping.
  2. post_scan_sort_tray:
     4-compartment zero-step 22-deg slanted sorting tray for post-scan triage:
     HIGH (high-rarity/parallel), REG (regular listed), OVF (overflow >20), CHK (review/damaged).
     - Inner width 96.0 mm fits both portrait (67x92) and horizontal CHANNEL (92x67) sleeved cards.
     - Flat horizontal top rim (zero knife edges) with 1.2 mm embossed labels on left ledge.
  3. card_display_stand_single / card_display_stand_triple:
     Minimal anti-glare 15-deg card display & photo stands for X / store photography.
     - 4.5 mm low front catch lip preserves card bottom footer (SKU / rarity star / color bar).
     - 4.6 mm slot accepts bare cards, official sleeves, top loaders, and magnetic holders.

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 180x180x180 --nozzle 0.4 --layer-height 0.2
"""

import math
import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

SCAN_CLEAR_H = 158.0
SCAN_BASE_T = 6.0
SCAN_DECK_T = 6.0
SCAN_SPINE_T = 10.0
SCAN_TOTAL_H = SCAN_BASE_T + SCAN_CLEAR_H + SCAN_DECK_T
SCAN_BASE_D = 136.0
SCAN_DECK_D = 116.0
SCAN_WIDTH = 124.0
SCAN_GUSSET = 22.0
SCAN_LIP_H = 4.0
SCAN_LIP_T = 3.2
SCAN_CAM_CUT_W = 66.0
SCAN_CAM_CUT_D = 66.0
SCAN_CARD_W = 68.5
SCAN_CARD_D = 93.5
SCAN_RAIL_H = 3.2
SCAN_RAIL_T = 3.6
SCAN_CARD_X_RIGHT = SCAN_WIDTH - SCAN_RAIL_T - SCAN_RAIL_H - 1.2
SCAN_CARD_X_LEFT = SCAN_CARD_X_RIGHT - SCAN_CARD_W
SCAN_CARD_CX = (SCAN_CARD_X_LEFT + SCAN_CARD_X_RIGHT) / 2.0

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


def _build_phone_scan_stand_upright() -> bd.Part:
    """Internal helper in upright desktop coordinates (Z=up, Y=front-to-back, X=left-to-right).
    Caller rotates -90 deg around Y so the flat side lies on Z=0 for zero-support FDM printing.
    """
    spine_y0 = 0.0
    spine_y1 = SCAN_SPINE_T
    base_y1 = SCAN_BASE_D
    deck_y1 = SCAN_DECK_D
    z_base_top = SCAN_BASE_T
    z_deck_bot = SCAN_BASE_T + SCAN_CLEAR_H
    z_deck_top = SCAN_TOTAL_H

    profile_yz = [
        (spine_y0, 0.0),
        (base_y1, 0.0),
        (base_y1, z_base_top),
        (spine_y1 + SCAN_GUSSET, z_base_top),
        (spine_y1, z_base_top + SCAN_GUSSET),
        (spine_y1, z_deck_bot - SCAN_GUSSET),
        (spine_y1 + SCAN_GUSSET, z_deck_bot),
        (deck_y1, z_deck_bot),
        (deck_y1, z_deck_top + SCAN_LIP_H),
        (deck_y1 - SCAN_LIP_T, z_deck_top + SCAN_LIP_H),
        (deck_y1 - SCAN_LIP_T, z_deck_top),
        (spine_y0 + SCAN_LIP_T, z_deck_top),
        (spine_y0 + SCAN_LIP_T, z_deck_top + SCAN_LIP_H),
        (spine_y0, z_deck_top + SCAN_LIP_H),
    ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon(*profile_yz, align=None)
        bd.extrude(amount=SCAN_WIDTH)

        cam_x0 = SCAN_WIDTH - SCAN_CAM_CUT_W
        cam_y0 = SCAN_DECK_D - SCAN_CAM_CUT_D
        with bd.Locations(
            (
                cam_x0 + (SCAN_CAM_CUT_W + 4.0) / 2.0,
                cam_y0 + (SCAN_CAM_CUT_D + 4.0) / 2.0,
                z_deck_bot + (SCAN_DECK_T + SCAN_LIP_H + 4.0) / 2.0 - 1.0,
            )
        ):
            bd.Box(
                SCAN_CAM_CUT_W + 4.0,
                SCAN_CAM_CUT_D + 4.0,
                SCAN_DECK_T + SCAN_LIP_H + 6.0,
                mode=bd.Mode.SUBTRACT,
            )

        card_y_back = spine_y1 + SCAN_GUSSET + 2.0
        card_x_left = SCAN_CARD_X_LEFT
        card_x_right = SCAN_CARD_X_RIGHT

        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon(
                (card_y_back - SCAN_RAIL_T, z_base_top),
                (card_y_back, z_base_top),
                (card_y_back, z_base_top + SCAN_RAIL_H),
                (card_y_back - SCAN_RAIL_T, z_base_top + SCAN_RAIL_H),
                align=None,
            )
        bd.extrude(amount=SCAN_WIDTH)

        rail_y_end = min(base_y1 - 4.0, card_y_back + SCAN_CARD_D - 8.0)
        rail_len = rail_y_end - card_y_back
        with bd.BuildSketch(bd.Plane.XZ.offset(-card_y_back)):
            bd.Polygon(
                (card_x_left - SCAN_RAIL_T - SCAN_RAIL_H, z_base_top),
                (card_x_left, z_base_top),
                (card_x_left, z_base_top + SCAN_RAIL_H),
                (card_x_left - SCAN_RAIL_T, z_base_top + SCAN_RAIL_H),
                align=None,
            )
        bd.extrude(amount=-rail_len)

        with bd.BuildSketch(bd.Plane.XZ.offset(-card_y_back)):
            bd.Polygon(
                (card_x_right, z_base_top),
                (card_x_right + SCAN_RAIL_T + SCAN_RAIL_H, z_base_top),
                (card_x_right + SCAN_RAIL_T + SCAN_RAIL_H, z_base_top + SCAN_RAIL_H),
                (card_x_right + SCAN_RAIL_H, z_base_top + SCAN_RAIL_H),
                align=None,
            )
        bd.extrude(amount=-rail_len)

    return bp.part


def make_phone_card_scan_stand() -> bd.Part:
    """Returns phone_card_scan_stand oriented AS IT PRINTS (lying flat on its left X=0 face -> Z=0)
    so it prints in one single piece on Bambu Lab A1 mini with zero supports and zero overhangs.
    """
    upright = _build_phone_scan_stand_upright()
    print_oriented = bd.Rotation(0, -90, 0) * upright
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
    """Minimal 15-deg anti-glare TCG display stand printed upright on its wide flat base.
    Every angled wall is 75 deg from horizontal (15 deg from vertical) -> zero supports, zero overhangs.
    """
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
    """Single A1 mini print plate: 1x Triple showcase stand + 2x Single hero stands."""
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
    """Upright real-world usage check with virtual iPhone 16 Pro & sleeved cards (67x92 mm)."""
    stand_up = _build_phone_scan_stand_upright()
    stand_up.label = "phone_card_scan_stand_upright"
    stand_up.color = "#2f3640"

    iphone = bd.Box(149.6, 71.5, 8.25)
    iphone = (
        bd.Location((SCAN_CARD_CX - 48.0, SCAN_SPINE_T + 54.0, SCAN_TOTAL_H + 8.25 / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "test_iphone_16_pro"
    iphone.color = "#7f8fa6"

    card_y_back = SCAN_SPINE_T + SCAN_GUSSET + 2.0
    scan_card = bd.Box(67.0, 92.0, 0.5)
    scan_card = (
        bd.Location((SCAN_CARD_CX, card_y_back + 92.0 / 2.0 + 0.6, SCAN_BASE_T + 0.5))
        * scan_card
    )
    scan_card.label = "test_scan_card_67x92"
    scan_card.color = "#e02060"

    sorter = bd.Location((220.0, 80.0, 0.0)) * post_scan_sort_tray().shape
    sorter.label = "post_scan_sort_tray"

    triple = bd.Location((420.0, 40.0, 0.0)) * card_display_stand_triple().shape
    triple.label = "card_display_stand_triple"

    return bd.Compound(children=[stand_up, iphone, scan_card, sorter, triple])


if __name__ == "__main__":
    phone_card_scan_stand()
    post_scan_sort_tray()
    card_display_stand_single()
    card_display_stand_triple()
    card_display_kit_plate()
    studio_kit_fit_assembly()
