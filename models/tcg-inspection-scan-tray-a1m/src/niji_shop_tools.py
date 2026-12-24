"""Parametric 3D-printable shop tools for NIJISANJI 7 Colors Card Game EC operations,
sized for Bambu Lab A1 mini (180 x 180 x 180 mm, 0.4 mm nozzle, PLA/PETG, 0.20 mm).

Models:
  1. inspection_scan_tray:
     Dual-purpose single-card Vision scan alignment jig (67.5 x 92.5 mm) +
     order double-check & shipping evidence tray (78 x 110 mm).
     Flat zero-groove interior with deep finger scoops for effortless card pickup.
  2. packing_supply_dispenser:
     4-compartment open-front dispenser for sleeves (67x92), top loaders (76x101),
     OPP bags / cardboard stiffeners, and mini-letter / envelopes.

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 180x180x180 --nozzle 0.4 --layer-height 0.2
"""

import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

TRAY_W = 168.0
TRAY_D = 124.0
TRAY_FLOOR = 3.2
TRAY_WALL_H = 12.8
TRAY_H = TRAY_FLOOR + TRAY_WALL_H
TRAY_OUTER_WALL = 3.6
TRAY_CENTER_WALL = 3.6

SCAN_W = 68.0
SCAN_D = 93.0
ORDER_W = TRAY_W - TRAY_OUTER_WALL * 2.0 - TRAY_CENTER_WALL - SCAN_W
ORDER_D = 112.0

DISP_OUTER_W = 166.0
DISP_WALL = 3.2
DISP_FLOOR = 3.0
DISP_H = 96.0
DISP_FRONT_WALL_H = 30.0
DISP_INNER_W = DISP_OUTER_W - DISP_WALL * 2.0
DISP_COL_GAP = DISP_WALL
DISP_SLV_W = 72.0
DISP_TOP_W = DISP_INNER_W - DISP_SLV_W - DISP_COL_GAP
DISP_ROW_DEPTHS = (28.0, 30.0, 38.0)
DISP_TOTAL_D = sum(DISP_ROW_DEPTHS) + DISP_WALL * 4.0


def make_inspection_scan_tray() -> bd.Part:
    scan_cx = -TRAY_W / 2.0 + TRAY_OUTER_WALL + SCAN_W / 2.0
    order_cx = scan_cx + SCAN_W / 2.0 + TRAY_CENTER_WALL + ORDER_W / 2.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(TRAY_W, TRAY_D, radius=4.0)
        bd.extrude(amount=TRAY_H)

        with bd.Locations((scan_cx, 0.0, TRAY_FLOOR + TRAY_WALL_H / 2.0 + 1.0)):
            bd.Box(SCAN_W, SCAN_D, TRAY_WALL_H + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((order_cx, 0.0, TRAY_FLOOR + TRAY_WALL_H / 2.0 + 1.0)):
            bd.Box(ORDER_W, ORDER_D, TRAY_WALL_H + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((scan_cx, -SCAN_D / 2.0, TRAY_FLOOR + TRAY_WALL_H / 2.0 + 1.0)):
            bd.Cylinder(11.0, TRAY_WALL_H + 4.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((scan_cx, SCAN_D / 2.0, TRAY_FLOOR + TRAY_WALL_H / 2.0 + 1.0)):
            bd.Cylinder(11.0, TRAY_WALL_H + 4.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((order_cx, -ORDER_D / 2.0, TRAY_FLOOR + TRAY_WALL_H / 2.0 + 1.0)):
            bd.Cylinder(14.0, TRAY_WALL_H + 4.0, mode=bd.Mode.SUBTRACT)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "inspection_scan_tray"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def make_packing_supply_dispenser() -> bd.Part:
    y_front = -DISP_TOTAL_D / 2.0
    y_row0 = y_front + DISP_WALL
    y_div1 = y_row0 + DISP_ROW_DEPTHS[0]
    y_row1 = y_div1 + DISP_WALL
    y_div2 = y_row1 + DISP_ROW_DEPTHS[1]
    y_row2 = y_div2 + DISP_WALL

    slv_cx = -DISP_OUTER_W / 2.0 + DISP_WALL + DISP_SLV_W / 2.0
    top_cx = slv_cx + DISP_SLV_W / 2.0 + DISP_COL_GAP + DISP_TOP_W / 2.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(DISP_OUTER_W, DISP_TOTAL_D, radius=3.5)
        bd.extrude(amount=DISP_H)

        row0_h = 56.0
        row1_h = 76.0
        with bd.Locations((0.0, y_front + (DISP_WALL + DISP_ROW_DEPTHS[0]) / 2.0, row0_h + (DISP_H - row0_h) / 2.0 + 1.0)):
            bd.Box(DISP_OUTER_W + 2.0, DISP_WALL + DISP_ROW_DEPTHS[0] + 1.0, DISP_H - row0_h + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_div1 + (DISP_WALL + DISP_ROW_DEPTHS[1]) / 2.0, row1_h + (DISP_H - row1_h) / 2.0 + 1.0)):
            bd.Box(DISP_OUTER_W + 2.0, DISP_WALL + DISP_ROW_DEPTHS[1] + 1.0, DISP_H - row1_h + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((slv_cx, y_row0 + DISP_ROW_DEPTHS[0] / 2.0, DISP_FLOOR + row0_h / 2.0 + 1.0)):
            bd.Box(DISP_SLV_W, DISP_ROW_DEPTHS[0], row0_h + 2.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((top_cx, y_row0 + DISP_ROW_DEPTHS[0] / 2.0, DISP_FLOOR + row0_h / 2.0 + 1.0)):
            bd.Box(DISP_TOP_W, DISP_ROW_DEPTHS[0], row0_h + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_row1 + DISP_ROW_DEPTHS[1] / 2.0, DISP_FLOOR + row1_h / 2.0 + 1.0)):
            bd.Box(DISP_INNER_W, DISP_ROW_DEPTHS[1], row1_h + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_row2 + DISP_ROW_DEPTHS[2] / 2.0, DISP_FLOOR + DISP_H / 2.0 + 1.0)):
            bd.Box(DISP_INNER_W, DISP_ROW_DEPTHS[2], DISP_H + 2.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((slv_cx, y_front + DISP_WALL / 2.0, row0_h - 14.0)):
            bd.Box(38.0, DISP_WALL + 2.0, 32.0, mode=bd.Mode.SUBTRACT)
        with bd.Locations((top_cx, y_front + DISP_WALL / 2.0, row0_h - 14.0)):
            bd.Box(42.0, DISP_WALL + 2.0, 32.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_div1 + DISP_WALL / 2.0, row1_h - 18.0)):
            bd.Box(72.0, DISP_WALL + 2.0, 38.0, mode=bd.Mode.SUBTRACT)

        with bd.Locations((0.0, y_div2 + DISP_WALL / 2.0, DISP_H - 18.0)):
            bd.Box(76.0, DISP_WALL + 2.0, 38.0, mode=bd.Mode.SUBTRACT)

        front_plane = bd.Plane(
            origin=(0.0, y_front, 14.0),
            x_dir=(1.0, 0.0, 0.0),
            z_dir=(0.0, -1.0, 0.0),
        )
        with bd.BuildSketch(front_plane):
            with bd.Locations((slv_cx, 0.0)):
                bd.Text("SLV", font_size=8.0, font_style=bd.FontStyle.BOLD)
            with bd.Locations((top_cx, 0.0)):
                bd.Text("TOP", font_size=8.0, font_style=bd.FontStyle.BOLD)
        bd.extrude(amount=1.0)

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


if __name__ == "__main__":
    inspection_scan_tray()
    packing_supply_dispenser()
