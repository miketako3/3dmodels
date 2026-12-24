"""v2 Parametric 3D-printable shop tools for NIJISANJI 7 Colors Card Game EC operations,
built with strict zero-step internal walls, zero-shadow scanning, smooth rounded U-cutouts,
flush rounded outer corners, and 0-warning FDM DFM compliance for Bambu Lab A1 mini.

Models:
  1. inspection_scan_tray:
     - Uniform 4.5 mm low rim on a 3.0 mm flat base (total 7.5 mm) -> zero camera shadow.
     - Left zone: 3-sided open-front Vision scan jig (68.5 x 93.5 mm) with flush slide-out
       landing pad so cards slide smoothly off the front without lifting corners.
     - Right zone: order double-check & shipping evidence tray (92.7 x 112.0 mm) with
       smooth rounded open-front pass-through completely flush with the floor.
     - Crisp embossed "SCAN" on the flat rear rim (0 deg overhang, 0 warnings).
  2. packing_supply_dispenser:
     - 4 step-free compartments carved cleanly inside a single rounded-corner block:
       * Front-Left:  74.0 x 30.0 x 58.0 mm (standard sleeves 67x92 mm)
       * Front-Right: 90.4 x 30.0 x 58.0 mm (hard sleeves / top loaders 76x101 mm)
       * Middle:      167.6 x 32.0 x 78.0 mm (OPP bags / cardboard stiffeners)
       * Back:        167.6 x 46.0 x 98.0 mm (mini-letters 92x165 mm horizontal or vertical / envelopes)
     - Exact-coordinate tier trim stops flush with each divider's front face (zero wall scars).
     - Smooth rounded U-cutouts on all 4 compartments for one-handed pulling & stock visibility.

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 180x180x180 --nozzle 0.4 --layer-height 0.2
"""

import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

TRAY_W = 174.0
TRAY_D = 126.0
TRAY_FLOOR = 3.0
TRAY_WALL = 3.6
TRAY_RIM_H = 4.5
TRAY_SCAN_W = 68.5
TRAY_SCAN_D = 93.5
TRAY_ORDER_W = TRAY_W - TRAY_WALL * 3.0 - TRAY_SCAN_W
TRAY_ORDER_D = 112.0

DISP_W = 174.0
DISP_WALL = 3.2
DISP_FLOOR = 3.2
DISP_INNER_W = DISP_W - DISP_WALL * 2.0
DISP_SLV_W = 74.0
DISP_TOP_W = DISP_INNER_W - DISP_SLV_W - DISP_WALL
DISP_D0 = 30.0
DISP_D1 = 32.0
DISP_D2 = 46.0
DISP_TOTAL_D = DISP_D0 + DISP_D1 + DISP_D2 + DISP_WALL * 4.0
DISP_H0 = 54.0
DISP_H1 = 76.0
DISP_H2 = 98.0


def _make_rounded_u_cutter(width: float, depth: float, radius: float, y_thick: float) -> bd.Part:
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
        bd.extrude(amount=y_thick, both=True)
    return bp.part


def make_inspection_scan_tray() -> bd.Part:
    scan_x0 = -TRAY_W / 2.0 + TRAY_WALL
    scan_cx = scan_x0 + TRAY_SCAN_W / 2.0
    order_x0 = scan_x0 + TRAY_SCAN_W + TRAY_WALL
    order_cx = order_x0 + TRAY_ORDER_W / 2.0

    y_front = -TRAY_D / 2.0
    y_back = TRAY_D / 2.0
    scan_back_y = y_back - 16.0
    order_back_y = y_back - 7.0
    order_front_y = order_back_y - TRAY_ORDER_D

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(TRAY_W, TRAY_D, radius=5.0)
        bd.extrude(amount=TRAY_FLOOR)

        with bd.BuildSketch(bd.Plane.XY.offset(TRAY_FLOOR)):
            bd.RectangleRounded(TRAY_W, TRAY_D, radius=5.0)

            scan_open_len = scan_back_y - y_front + 2.0
            with bd.Locations((scan_cx, scan_back_y - scan_open_len / 2.0)):
                bd.Rectangle(TRAY_SCAN_W, scan_open_len, mode=bd.Mode.SUBTRACT)

            with bd.Locations((-TRAY_W / 2.0 + TRAY_WALL / 2.0, y_front + 3.0)):
                bd.Rectangle(TRAY_WALL + 4.0, 12.0, mode=bd.Mode.SUBTRACT)

            with bd.Locations((order_cx, (order_front_y + order_back_y) / 2.0)):
                bd.RectangleRounded(TRAY_ORDER_W, TRAY_ORDER_D, radius=3.5, mode=bd.Mode.SUBTRACT)

            order_cut_len = order_front_y - y_front + 8.0
            with bd.Locations((order_cx, y_front - 2.0 + order_cut_len / 2.0)):
                bd.RectangleRounded(56.0, order_cut_len, radius=3.0, mode=bd.Mode.SUBTRACT)

        bd.extrude(amount=TRAY_RIM_H)

        with bd.BuildSketch(bd.Plane.XY.offset(TRAY_FLOOR + TRAY_RIM_H)):
            with bd.Locations((scan_cx, (scan_back_y + y_back) / 2.0)):
                bd.Text("SCAN", font_size=10.0, font_style=bd.FontStyle.BOLD)
        bd.extrude(amount=1.0)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "inspection_scan_tray"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def make_packing_supply_dispenser() -> bd.Part:
    y0 = -DISP_TOTAL_D / 2.0
    y_slot0_f = y0 + DISP_WALL
    y_slot0_b = y_slot0_f + DISP_D0
    y_div1_b = y_slot0_b + DISP_WALL
    y_slot1_b = y_div1_b + DISP_D1
    y_div2_b = y_slot1_b + DISP_WALL
    y_slot2_b = y_div2_b + DISP_D2

    x_left = -DISP_W / 2.0
    slv_x0 = x_left + DISP_WALL
    slv_cx = slv_x0 + DISP_SLV_W / 2.0
    top_x0 = slv_x0 + DISP_SLV_W + DISP_WALL
    top_cx = top_x0 + DISP_TOP_W / 2.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(DISP_W, DISP_TOTAL_D, radius=4.0)
        bd.extrude(amount=DISP_H2)

        tier0_len = y_slot0_b - y0 + 2.0
        with bd.Locations((0.0, y_slot0_b - tier0_len / 2.0, DISP_H0 + (DISP_H2 - DISP_H0 + 2.0) / 2.0)):
            bd.Box(DISP_W + 4.0, tier0_len, DISP_H2 - DISP_H0 + 2.0, mode=bd.Mode.SUBTRACT)

        tier1_len = y_slot1_b - y_slot0_b
        with bd.Locations((0.0, y_slot0_b + tier1_len / 2.0, DISP_H1 + (DISP_H2 - DISP_H1 + 2.0) / 2.0)):
            bd.Box(DISP_W + 4.0, tier1_len, DISP_H2 - DISP_H1 + 2.0, mode=bd.Mode.SUBTRACT)

        pocket_h = DISP_H2 - DISP_FLOOR + 2.0
        pocket_zc = DISP_FLOOR + pocket_h / 2.0

        with bd.Locations((slv_cx, y_slot0_f + DISP_D0 / 2.0, pocket_zc)):
            bd.Box(DISP_SLV_W, DISP_D0, pocket_h, mode=bd.Mode.SUBTRACT)

        with bd.Locations((top_cx, y_slot0_f + DISP_D0 / 2.0, pocket_zc)):
            bd.Box(DISP_TOP_W, DISP_D0, pocket_h, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_div1_b + DISP_D1 / 2.0, pocket_zc)):
            bd.Box(DISP_INNER_W, DISP_D1, pocket_h, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_div2_b + DISP_D2 / 2.0, pocket_zc)):
            bd.Box(DISP_INNER_W, DISP_D2, pocket_h, mode=bd.Mode.SUBTRACT)

        cut_slv = _make_rounded_u_cutter(width=42.0, depth=30.0, radius=14.0, y_thick=DISP_WALL + 0.4)
        with bd.Locations((slv_cx, y0 + DISP_WALL / 2.0, DISP_H0)):
            bd.add(cut_slv, mode=bd.Mode.SUBTRACT)

        cut_top = _make_rounded_u_cutter(width=52.0, depth=30.0, radius=14.0, y_thick=DISP_WALL + 0.4)
        with bd.Locations((top_cx, y0 + DISP_WALL / 2.0, DISP_H0)):
            bd.add(cut_top, mode=bd.Mode.SUBTRACT)

        cut_mid = _make_rounded_u_cutter(width=88.0, depth=20.0, radius=12.0, y_thick=DISP_WALL + 0.4)
        with bd.Locations((0.0, y_slot0_b + DISP_WALL / 2.0, DISP_H1)):
            bd.add(cut_mid, mode=bd.Mode.SUBTRACT)

        cut_back = _make_rounded_u_cutter(width=96.0, depth=20.0, radius=12.0, y_thick=DISP_WALL + 0.4)
        with bd.Locations((0.0, y_slot1_b + DISP_WALL / 2.0, DISP_H2)):
            bd.add(cut_back, mode=bd.Mode.SUBTRACT)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "packing_supply_dispenser"
    part.color = "#40739e"
    part.material = PLA_FDM
    return part


@model
def inspection_scan_tray():
    shape = make_inspection_scan_tray()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def packing_supply_dispenser():
    shape = make_packing_supply_dispenser()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def shop_tools_fit_assembly():
    tray = inspection_scan_tray().shape
    disp = packing_supply_dispenser().shape

    scan_x0 = -TRAY_W / 2.0 + TRAY_WALL
    scan_cx = scan_x0 + TRAY_SCAN_W / 2.0
    y_back = TRAY_D / 2.0
    scan_back_y = y_back - 16.0

    card = bd.Box(67.0, 92.0, 0.5)
    card = bd.Location((scan_cx, scan_back_y - 92.0 / 2.0 - 0.5, TRAY_FLOOR + 0.35)) * card
    card.label = "test_sleeved_card_67x92"
    card.color = "#e02060"

    disp_placed = bd.Location((TRAY_W / 2.0 + 30.0 + DISP_W / 2.0, 0.0, 0.0)) * disp
    disp_placed.label = "packing_supply_dispenser"
    disp_placed.color = disp.color

    y0 = -DISP_TOTAL_D / 2.0
    y_div2_b = y0 + DISP_WALL + DISP_D0 + DISP_WALL + DISP_D1 + DISP_WALL
    miniletter = bd.Box(165.0, 12.0, 92.0)
    miniletter = (
        bd.Location((TRAY_W / 2.0 + 30.0 + DISP_W / 2.0, y_div2_b + DISP_D2 / 2.0, DISP_FLOOR + 92.0 / 2.0 + 0.5))
        * miniletter
    )
    miniletter.label = "test_miniletter_pack_165x92"
    miniletter.color = "#f5f6fa"

    return bd.Compound(children=[tray, card, disp_placed, miniletter])


if __name__ == "__main__":
    inspection_scan_tray()
    packing_supply_dispenser()
    shop_tools_fit_assembly()
