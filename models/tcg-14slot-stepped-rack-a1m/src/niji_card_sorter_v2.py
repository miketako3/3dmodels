"""v2 Parametric 3D-printable zero-groove card inventory & picking system
for NIJISANJI 7 Colors Card Game (NJ-BP01), sized for Bambu Lab A1 mini.

Improvements over v1 (based on real NJ-BP01 card layout & picking workflow):
  - ZERO side-wall grooves: completely smooth inner walls prevent corner snagging.
  - Card name / cost / type sit at the top edge (0-10 mm from top).
  - Card SKU (NJ-BP01-xxx) & rarity star sit at the bottom-right footer (0-6 mm from bottom).
  - 22-deg backward lean + low open front keeps top name band and card face visible.
  - Stepless sliding L-shaped bookends hold 1-50+ cards cleanly without grooves.
  - Stepped 10-SKU front-facing rack (2 cols x 5 tiers, 12.5 mm slot = ~25 sleeved cards)
    matches the "max 20 cards per SKU on picking shelf" rule in docs/plan.md.

Card specs:
  - Unsleeved card: 63.0 x 88.0 mm (~0.30 mm thick)
  - Official sleeve: 67.0 x 92.0 mm (~0.45 mm thick)

Printer target:
  - Bambu Lab A1 mini (180 x 180 x 180 mm, 0.4 mm nozzle, PLA/PETG, 0.20 mm layers)

Check:
  cad model dfm "$ID" --process printing --technology fdm --material pla --build-volume 180x180x180 --nozzle 0.4 --layer-height 0.2
"""

import math
import build123d as bd
from bd_materials import plastics
from bd_materials.processes import fdm
from cad import model

PLA_FDM = plastics.pla(process=fdm(layer_height_mm=0.2))

CARD_SLEEVED_W = 67.0
CARD_SLEEVED_H = 92.0

LEAN_DEG = 22.0
TAN_LEAN = math.tan(math.radians(LEAN_DEG))
COS_LEAN = math.cos(math.radians(LEAN_DEG))

TRAY_LANE_W = 70.5
TRAY_OUTER_WALL = 3.2
TRAY_CENTER_WALL = 3.0
TRAY_FLOOR = 3.0
TRAY_WIDTH = TRAY_OUTER_WALL * 2.0 + TRAY_LANE_W * 2.0 + TRAY_CENTER_WALL
TRAY_DEPTH = 172.0
TRAY_BACK_WALL = 3.2
TRAY_WALL_H = 56.0
TRAY_FRONT_LIP_H = 14.0
TRAY_SCOOP_W = 54.0
TRAY_LABEL_W = 60.0
TRAY_LABEL_H = 12.0

BE_WIDTH = TRAY_LANE_W - 1.2
BE_BASE_LEN = 34.0
BE_BASE_T = 1.6
BE_BACK_H = 98.0
BE_BACK_T = 2.0
BE_TAB_W = 28.0
BE_TAB_H = 14.0

RACK_COLS = 2
RACK_ROWS = 7
RACK_LANE_W = 70.5
RACK_OUTER_WALL = 14.9
RACK_CENTER_WALL = 3.2
RACK_WIDTH = RACK_OUTER_WALL * 2.0 + RACK_LANE_W * RACK_COLS + RACK_CENTER_WALL
RACK_FLOOR = 3.0
RACK_DIVIDER_T = 3.0
RACK_DIV_Y = RACK_DIVIDER_T / COS_LEAN
RACK_STEP_Z = 9.0
RACK_BACK_WALL_H = 52.0
RACK_FRONT_LIP_H = 26.0
RACK_FRONT_MARGIN = 1.5
RACK_TARGET_DEPTH = 174.0
RACK_ROW_PITCH = (
    RACK_TARGET_DEPTH - RACK_FRONT_MARGIN - RACK_DIV_Y - RACK_BACK_WALL_H * TAN_LEAN
) / RACK_ROWS
RACK_SLOT_Y = RACK_ROW_PITCH - RACK_DIV_Y - RACK_STEP_Z * TAN_LEAN
RACK_SLOT_THICK = RACK_SLOT_Y * COS_LEAN
RACK_DEPTH = RACK_TARGET_DEPTH
RACK_LABEL_EMBOSS_H = 1.2
RACK_LABEL_FONT_SIZE = 7.0


def _tray_lane_center_x(lane_index: int) -> float:
    left_center = -TRAY_WIDTH / 2.0 + TRAY_OUTER_WALL + TRAY_LANE_W / 2.0
    if lane_index == 0:
        return left_center
    return left_center + TRAY_LANE_W + TRAY_CENTER_WALL


def _rack_col_center_x(col_index: int) -> float:
    left_center = -RACK_WIDTH / 2.0 + RACK_OUTER_WALL + RACK_LANE_W / 2.0
    if col_index == 0:
        return left_center
    return left_center + RACK_LANE_W + RACK_CENTER_WALL


def make_smooth_inventory_tray() -> bd.Part:
    inner_front_y = -TRAY_DEPTH / 2.0 + 3.0
    back_base_y = TRAY_DEPTH / 2.0 - TRAY_BACK_WALL - TRAY_WALL_H * TAN_LEAN
    total_h = TRAY_FLOOR + TRAY_WALL_H

    def wall_profile() -> list[tuple[float, float]]:
        return [
            (-TRAY_DEPTH / 2.0, 0.0),
            (TRAY_DEPTH / 2.0, 0.0),
            (TRAY_DEPTH / 2.0, total_h),
            (back_base_y + TRAY_WALL_H * TAN_LEAN, total_h),
            (back_base_y, TRAY_FLOOR),
            (inner_front_y, TRAY_FLOOR),
            (inner_front_y, TRAY_FLOOR + TRAY_FRONT_LIP_H),
            (-TRAY_DEPTH / 2.0, TRAY_FLOOR + TRAY_FRONT_LIP_H),
        ]

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(TRAY_WIDTH, TRAY_DEPTH, radius=3.0)
        bd.extrude(amount=TRAY_FLOOR)

        wall_xs = [
            (-TRAY_WIDTH / 2.0 + TRAY_OUTER_WALL / 2.0, TRAY_OUTER_WALL),
            (0.0, TRAY_CENTER_WALL),
            (TRAY_WIDTH / 2.0 - TRAY_OUTER_WALL / 2.0, TRAY_OUTER_WALL),
        ]
        for wx, wt in wall_xs:
            with bd.Locations((wx, 0.0, total_h / 2.0)):
                bd.Box(wt, TRAY_DEPTH, total_h)

        with bd.BuildSketch(bd.Plane.YZ.offset(-TRAY_WIDTH / 2.0)):
            bd.Polygon(
                (back_base_y, TRAY_FLOOR),
                (TRAY_DEPTH / 2.0, TRAY_FLOOR),
                (TRAY_DEPTH / 2.0, total_h),
                (back_base_y + TRAY_WALL_H * TAN_LEAN, total_h),
                align=None,
            )
        bd.extrude(amount=TRAY_WIDTH)

        front_wall_h = TRAY_FLOOR + TRAY_FRONT_LIP_H
        with bd.Locations((0.0, -TRAY_DEPTH / 2.0 + 1.5, front_wall_h / 2.0)):
            bd.Box(TRAY_WIDTH, 3.0, front_wall_h)

        for lane_idx in (0, 1):
            cx = _tray_lane_center_x(lane_idx)
            with bd.Locations((cx, -TRAY_DEPTH / 2.0 + 1.5, front_wall_h - 3.5)):
                bd.Box(TRAY_SCOOP_W, 5.0, 9.0, mode=bd.Mode.SUBTRACT)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "smooth_inventory_tray"
    part.color = "#2f3640"
    part.material = PLA_FDM
    return part


def make_sliding_bookend(tab_position: str = "center") -> bd.Part:
    if tab_position == "left":
        tab_cx = -BE_WIDTH / 2.0 + BE_TAB_W / 2.0
    elif tab_position == "right":
        tab_cx = BE_WIDTH / 2.0 - BE_TAB_W / 2.0
    else:
        tab_cx = 0.0

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-BE_WIDTH / 2.0)):
            bd.Polygon(
                (0.0, 0.0),
                (BE_BASE_LEN, 0.0),
                (BE_BASE_LEN - BE_BASE_T * 0.9, BE_BASE_T),
                (BE_BACK_T / COS_LEAN, BE_BASE_T),
                (BE_BACK_T / COS_LEAN + BE_BACK_H * TAN_LEAN, BE_BASE_T + BE_BACK_H),
                (BE_BACK_H * TAN_LEAN, BE_BASE_T + BE_BACK_H),
                (0.0, BE_BASE_T),
                align=None,
            )
        bd.extrude(amount=BE_WIDTH)

        tab_y_start = BE_BACK_H * TAN_LEAN
        tab_z_start = BE_BASE_T + BE_BACK_H - 1.0
        with bd.BuildSketch(
            bd.Plane(
                origin=(tab_cx, tab_y_start, tab_z_start),
                x_dir=(1, 0, 0),
                z_dir=(0, -COS_LEAN, math.sin(math.radians(LEAN_DEG))),
            )
        ):
            with bd.Locations((0.0, BE_TAB_H / 2.0)):
                bd.RectangleRounded(BE_TAB_W, BE_TAB_H, radius=2.5)
        bd.extrude(amount=-BE_BACK_T)

    part = bp.part
    part.label = f"sliding_bookend_{tab_position}"
    part.color = {"left": "#e02060", "center": "#1289db", "right": "#129b5e"}[tab_position]
    part.material = PLA_FDM
    return part


def make_stepped_sku_rack() -> bd.Part:
    start_y = -RACK_DEPTH / 2.0 + RACK_FRONT_MARGIN
    front_y = -RACK_DEPTH / 2.0
    back_y = RACK_DEPTH / 2.0
    max_floor_z = RACK_FLOOR + (RACK_ROWS - 1) * RACK_STEP_Z
    max_top_z = max_floor_z + RACK_BACK_WALL_H
    front_wall_top_z = RACK_FLOOR + RACK_FRONT_LIP_H

    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.YZ.offset(-RACK_WIDTH / 2.0)):
            bd.Polygon(
                (front_y, 0.0),
                (back_y, 0.0),
                (back_y, max_top_z),
                (front_y, front_wall_top_z),
                align=None,
            )
        bd.extrude(amount=RACK_WIDTH)

        for r in range(RACK_ROWS):
            slot_front_bottom_y = start_y + RACK_DIV_Y + r * RACK_ROW_PITCH
            fz = RACK_FLOOR + r * RACK_STEP_Z
            pocket_h = max_top_z - fz + 30.0
            pocket_shift_y = pocket_h * TAN_LEAN
            slot_top_front_y = slot_front_bottom_y + pocket_shift_y

            for c in range(RACK_COLS):
                cx = _rack_col_center_x(c)
                with bd.BuildSketch(bd.Plane.YZ.offset(cx - RACK_LANE_W / 2.0)):
                    bd.Polygon(
                        (slot_front_bottom_y, fz),
                        (slot_front_bottom_y + RACK_SLOT_Y, fz),
                        (slot_top_front_y + RACK_SLOT_Y, fz + pocket_h),
                        (slot_top_front_y, fz + pocket_h),
                        align=None,
                    )
                bd.extrude(amount=RACK_LANE_W, mode=bd.Mode.SUBTRACT)

        slope_dz = max_top_z - front_wall_top_z
        slope_dy = back_y - front_y
        slope_len = math.hypot(slope_dy, slope_dz)
        slope_cos = slope_dy / slope_len
        slope_sin = slope_dz / slope_len
        slope_plane_base = bd.Plane(
            origin=(0.0, front_y, front_wall_top_z),
            x_dir=(1.0, 0.0, 0.0),
            z_dir=(0.0, -slope_sin, slope_cos),
        )

        left_label_x = -RACK_WIDTH / 2.0 + RACK_OUTER_WALL / 2.0
        right_label_x = RACK_WIDTH / 2.0 - RACK_OUTER_WALL / 2.0

        def _pocket_top_mid_y(row_idx: int) -> float:
            sb = start_y + RACK_DIV_Y + row_idx * RACK_ROW_PITCH
            sf = sb + RACK_SLOT_Y / 2.0
            fz_r = RACK_FLOOR + row_idx * RACK_STEP_Z
            m = slope_dz / slope_dy
            b = front_wall_top_z - m * front_y
            t = (m * sf + b - fz_r) / (1.0 - m * TAN_LEAN)
            return sf + t * TAN_LEAN

        for r in range(RACK_ROWS):
            mid_y_world = _pocket_top_mid_y(r)
            s_along = (mid_y_world - front_y) / slope_cos
            for lx, prefix in ((left_label_x, "A"), (right_label_x, "B")):
                label_text = f"{prefix}{r + 1}"
                with bd.BuildSketch(slope_plane_base):
                    with bd.Locations((lx, s_along)):
                        bd.Text(
                            label_text,
                            font_size=RACK_LABEL_FONT_SIZE,
                            font_style=bd.FontStyle.BOLD,
                        )
                bd.extrude(amount=RACK_LABEL_EMBOSS_H)

        bottom_edges = bp.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
        bd.chamfer(bottom_edges, length=0.8)

    part = bp.part
    part.label = "stepped_sku_rack"
    part.color = "#40739e"
    part.material = PLA_FDM
    return part


def _make_card_stack_ghost(thickness: float, label: str, color: str) -> bd.Part:
    with bd.BuildPart() as bp:
        with bd.BuildSketch(bd.Plane.XY):
            bd.RectangleRounded(CARD_SLEEVED_W, CARD_SLEEVED_H, radius=2.0)
        bd.extrude(amount=thickness)
    part = bp.part
    part.label = label
    part.color = color
    return part


@model
def smooth_inventory_tray():
    shape = make_smooth_inventory_tray()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def sliding_bookend_left():
    return make_sliding_bookend("left")


@model
def sliding_bookend_center():
    return make_sliding_bookend("center")


@model
def sliding_bookend_right():
    return make_sliding_bookend("right")


@model
def stepped_sku_rack():
    shape = make_stepped_sku_rack()
    bb = shape.bounding_box().size
    assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0, f"Exceeds A1 mini bed: {bb}"
    return shape


@model
def inventory_v2_assembly():
    tray = smooth_inventory_tray().shape
    be_l = sliding_bookend_left().shape
    be_c = sliding_bookend_center().shape
    be_r = sliding_bookend_right().shape
    rack = stepped_sku_rack().shape

    parts = [tray]

    placements = [
        (0, -52.0, be_l, "be_l0_left"),
        (0, -8.0, be_c, "be_l0_center"),
        (1, -40.0, be_r, "be_l1_right"),
    ]
    for lane_idx, y_pos, src, lbl in placements:
        placed = bd.Location((_tray_lane_center_x(lane_idx), y_pos, TRAY_FLOOR)) * src
        placed.label = lbl
        placed.color = src.color
        parts.append(placed)

    stack = _make_card_stack_ghost(12.0, "sample_sleeved_cards", "#f5f6fa")
    stack = (
        bd.Location(
            (
                _tray_lane_center_x(0),
                -52.0 - 1.0 + CARD_SLEEVED_H / 2.0 * TAN_LEAN * 0.45,
                TRAY_FLOOR + CARD_SLEEVED_H / 2.0 * COS_LEAN + 2.0,
            )
        )
        * bd.Rotation(90.0 - LEAN_DEG, 0.0, 0.0)
        * stack
    )
    parts.append(stack)

    placed_rack = bd.Location((TRAY_WIDTH / 2.0 + 25.0 + RACK_WIDTH / 2.0, 0.0, 0.0)) * rack
    placed_rack.label = "stepped_sku_rack"
    placed_rack.color = rack.color
    parts.append(placed_rack)

    return bd.Compound(children=parts)


if __name__ == "__main__":
    smooth_inventory_tray()
    sliding_bookend_left()
    sliding_bookend_center()
    sliding_bookend_right()
    stepped_sku_rack()
    inventory_v2_assembly()
