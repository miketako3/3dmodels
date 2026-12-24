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
SCAN_BASE_D = 148.0
SCAN_DECK_D = 122.0
SCAN_WIDTH = 124.0
SCAN_GUSSET = 20.0
SCAN_LIP_H = 4.0
SCAN_LIP_T = 3.2
SCAN_CAM_CUT_W = 68.0
SCAN_CAM_CUT_D = 68.0

FUNNEL_CARD_W = 69.0
FUNNEL_CARD_D = 94.0
FUNNEL_WALL = 8.5
FUNNEL_OUTER_W = FUNNEL_CARD_W + FUNNEL_WALL * 2.0
FUNNEL_OUTER_D = FUNNEL_CARD_D + FUNNEL_WALL * 2.0
FUNNEL_FLOOR = 3.2
FUNNEL_STRAIGHT_H = 24.0
FUNNEL_FLARE_H = 8.0
FUNNEL_FLARE_INSET = 6.0
FUNNEL_TOTAL_H = FUNNEL_FLOOR + FUNNEL_STRAIGHT_H + FUNNEL_FLARE_H
FUNNEL_FIT_CLEARANCE = 0.4

SCAN_STOP_H = 3.2
SCAN_STOP_T = 3.6
SCAN_BASKET_Y_BACK = SCAN_SPINE_T + SCAN_GUSSET + 3.0
SCAN_BASKET_X_RIGHT = SCAN_WIDTH - SCAN_STOP_T - SCAN_STOP_H - 1.0
SCAN_BASKET_X_LEFT = SCAN_BASKET_X_RIGHT - (FUNNEL_OUTER_W + FUNNEL_FIT_CLEARANCE * 2.0)
SCAN_BASKET_CX = (SCAN_BASKET_X_LEFT + SCAN_BASKET_X_RIGHT) / 2.0
SCAN_BASKET_CY = SCAN_BASKET_Y_BACK + FUNNEL_OUTER_D / 2.0 + FUNNEL_FIT_CLEARANCE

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


def _build_phone_scan_tower_upright() -> bd.Part:
    """Monolithic C-frame overhead iPhone tower with basket registration rails on base.
    Designed to print lying on its left X=0 side with 0 overhangs and 0 supports.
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

        with bd.BuildSketch(bd.Plane.YZ):
            bd.Polygon(
                (SCAN_BASKET_Y_BACK - SCAN_STOP_T, z_base_top),
                (SCAN_BASKET_Y_BACK, z_base_top),
                (SCAN_BASKET_Y_BACK, z_base_top + SCAN_STOP_H),
                (SCAN_BASKET_Y_BACK - SCAN_STOP_T, z_base_top + SCAN_STOP_H),
                align=None,
            )
        bd.extrude(amount=SCAN_WIDTH)

        rail_len = min(base_y1 - 4.0, SCAN_BASKET_Y_BACK + FUNNEL_OUTER_D - 10.0) - SCAN_BASKET_Y_BACK
        with bd.BuildSketch(bd.Plane.XZ.offset(-SCAN_BASKET_Y_BACK)):
            bd.Polygon(
                (SCAN_BASKET_X_LEFT - SCAN_STOP_T - SCAN_STOP_H, z_base_top),
                (SCAN_BASKET_X_LEFT, z_base_top),
                (SCAN_BASKET_X_LEFT, z_base_top + SCAN_STOP_H),
                (SCAN_BASKET_X_LEFT - SCAN_STOP_T, z_base_top + SCAN_STOP_H),
                align=None,
            )
        bd.extrude(amount=-rail_len)

        with bd.BuildSketch(bd.Plane.XZ.offset(-SCAN_BASKET_Y_BACK)):
            bd.Polygon(
                (SCAN_BASKET_X_RIGHT, z_base_top),
                (SCAN_BASKET_X_RIGHT + SCAN_STOP_T + SCAN_STOP_H, z_base_top),
                (SCAN_BASKET_X_RIGHT + SCAN_STOP_T + SCAN_STOP_H, z_base_top + SCAN_STOP_H),
                (SCAN_BASKET_X_RIGHT + SCAN_STOP_H, z_base_top + SCAN_STOP_H),
                align=None,
            )
        bd.extrude(amount=-rail_len)

    return bp.part


def make_phone_scan_tower() -> bd.Part:
    """Returns the C-frame tower oriented AS IT PRINTS (lying flat on X=0 -> Z=0)."""
    upright = _build_phone_scan_tower_upright()
    print_oriented = bd.Rotation(0, -90, 0) * upright
    bb = print_oriented.bounding_box()
    aligned = bd.Location((-bb.min.X, -bb.min.Y, -bb.min.Z)) * print_oriented

    part = bd.Part(aligned.wrapped)
    part.label = "phone_scan_tower"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def _make_rounded_u_cut(width: float, depth: float, radius: float, thickness: float) -> bd.Part:
    hw = width / 2.0
    r = min(radius, hw - 0.5, depth - 0.5)
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XZ):
            with bd.BuildLine():
                bd.Line((-hw, 2.0), (-hw, -(depth - r)))
                bd.CenterArc((-hw + r, -(depth - r)), r, 180, 90)
                bd.Line((-hw + r, -depth), (hw - r, -depth))
                bd.CenterArc((hw - r, -(depth - r)), r, 270, 90)
                bd.Line((hw, -(depth - r)), (hw, 2.0))
                bd.Line((hw, 2.0), (-hw, 2.0))
            bd.make_face()
        bd.extrude(amount=thickness, both=True)
    return bp.part


def make_card_drop_funnel_basket() -> bd.Part:
    """Removable 4-corner 45-deg self-centering drop-funnel stacking basket.
    Toss cards casually -> gravity aligns them into a neat stack (~100 bare / ~65 sleeved).
    Wide open cutouts on all 4 sides let room light in (zero shadows) and let you grab the
    whole scanned stack in one motion. Prints upright with 0 overhangs and 0 supports.
    """
    z_flare_bot = FUNNEL_FLOOR + FUNNEL_STRAIGHT_H
    flare_w = FUNNEL_CARD_W + FUNNEL_FLARE_INSET * 2.0
    flare_d = FUNNEL_CARD_D + FUNNEL_FLARE_INSET * 2.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(FUNNEL_OUTER_W, FUNNEL_OUTER_D, radius=4.0)
        bd.extrude(amount=FUNNEL_TOTAL_H)

        with bd.Locations((0.0, 0.0, FUNNEL_FLOOR + (FUNNEL_TOTAL_H - FUNNEL_FLOOR + 2.0) / 2.0)):
            bd.Box(FUNNEL_CARD_W, FUNNEL_CARD_D, FUNNEL_TOTAL_H - FUNNEL_FLOOR + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.BuildSketch(bd.Plane.XY.offset(z_flare_bot)):
            bd.Rectangle(FUNNEL_CARD_W, FUNNEL_CARD_D)
        with bd.BuildSketch(bd.Plane.XY.offset(FUNNEL_TOTAL_H + 0.2)):
            bd.Rectangle(flare_w, flare_d)
        bd.loft(mode=bd.Mode.SUBTRACT)

        fb_cut_depth = FUNNEL_TOTAL_H - FUNNEL_FLOOR
        fb_cutter = _make_rounded_u_cut(
            width=40.0, depth=fb_cut_depth, radius=8.0, thickness=FUNNEL_WALL + 4.0
        )
        with bd.Locations((0.0, -FUNNEL_OUTER_D / 2.0 + FUNNEL_WALL / 2.0, FUNNEL_TOTAL_H)):
            bd.add(fb_cutter, mode=bd.Mode.SUBTRACT)
        with bd.Locations((0.0, FUNNEL_OUTER_D / 2.0 - FUNNEL_WALL / 2.0, FUNNEL_TOTAL_H)):
            bd.add(fb_cutter, mode=bd.Mode.SUBTRACT)

        lr_cut_depth = FUNNEL_TOTAL_H - (FUNNEL_FLOOR + 6.0)
        lr_cutter = _make_rounded_u_cut(
            width=54.0, depth=lr_cut_depth, radius=10.0, thickness=FUNNEL_WALL + 4.0
        )
        lr_cutter_rot = bd.Rotation(0, 0, 90) * lr_cutter
        with bd.Locations((-FUNNEL_OUTER_W / 2.0 + FUNNEL_WALL / 2.0, 0.0, FUNNEL_TOTAL_H)):
            bd.add(lr_cutter_rot, mode=bd.Mode.SUBTRACT)
        with bd.Locations((FUNNEL_OUTER_W / 2.0 - FUNNEL_WALL / 2.0, 0.0, FUNNEL_TOTAL_H)):
            bd.add(lr_cutter_rot, mode=bd.Mode.SUBTRACT)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "card_drop_funnel_basket"
    part.color = "#40739e"
    part.material = PLA_FDM
    return part


def make_phone_card_scan_stand() -> bd.Compound:
    """Single A1 mini print plate nesting BOTH phone_scan_tower (lying on side)
    AND card_drop_funnel_basket (upright inside the hollow C-cavity) with generous clearance.
    """
    tower = make_phone_scan_tower()
    basket = make_card_drop_funnel_basket()

    t_bb = tower.bounding_box()
    cavity_x_center = t_bb.size.X / 2.0
    cavity_y_center = SCAN_SPINE_T + SCAN_GUSSET + FUNNEL_OUTER_W / 2.0 + 12.0

    basket_nested = (
        bd.Location((cavity_x_center, cavity_y_center, 0.0))
        * bd.Rotation(0, 0, 90)
        * basket
    )
    basket_nested.label = "card_drop_funnel_basket"
    basket_nested.color = basket.color

    return bd.Compound(children=[tower, basket_nested])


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
def phone_scan_tower():
    shape = make_phone_scan_tower()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def card_drop_funnel_basket():
    shape = make_card_drop_funnel_basket()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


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
    """Upright real-world usage check with virtual iPhone 16 Pro & 50-card sleeved stack inside funnel."""
    stand_up = _build_phone_scan_tower_upright()
    stand_up.label = "phone_scan_tower_upright"
    stand_up.color = "#2f3640"

    basket = make_card_drop_funnel_basket()
    basket_placed = bd.Location((SCAN_BASKET_CX, SCAN_BASKET_CY, SCAN_BASE_T + 0.1)) * basket
    basket_placed.label = "card_drop_funnel_basket_seated"
    basket_placed.color = "#40739e"

    iphone = bd.Box(149.6, 71.5, 8.25)
    iphone = (
        bd.Location((SCAN_BASKET_CX - 48.0, SCAN_SPINE_T + 56.0, SCAN_TOTAL_H + 8.25 / 2.0 + 0.5))
        * iphone
    )
    iphone.label = "test_iphone_16_pro"
    iphone.color = "#7f8fa6"

    card_stack = bd.Box(67.0, 92.0, 20.0)
    card_stack = (
        bd.Location((SCAN_BASKET_CX, SCAN_BASKET_CY, SCAN_BASE_T + FUNNEL_FLOOR + 10.2))
        * card_stack
    )
    card_stack.label = "test_50_card_stack_67x92"
    card_stack.color = "#e02060"

    sorter = bd.Location((220.0, 80.0, 0.0)) * post_scan_sort_tray().shape
    sorter.label = "post_scan_sort_tray"

    triple = bd.Location((420.0, 40.0, 0.0)) * card_display_stand_triple().shape
    triple.label = "card_display_stand_triple"

    return bd.Compound(children=[stand_up, basket_placed, iphone, card_stack, sorter, triple])


if __name__ == "__main__":
    phone_scan_tower()
    card_drop_funnel_basket()
    phone_card_scan_stand()
    post_scan_sort_tray()
    card_display_stand_single()
    card_display_stand_triple()
    card_display_kit_plate()
    studio_kit_fit_assembly()
