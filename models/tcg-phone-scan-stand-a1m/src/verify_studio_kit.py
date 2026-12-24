"""Automated geometry & cross-section quality gate for niji_studio_kit.py."""

import math
import sys
import build123d as bd

sys.path.insert(0, "/Users/kaito/niji/tools/card-sorter-cad/src")
import niji_studio_kit as m

stand_print = m.make_phone_card_scan_stand()
bb = stand_print.bounding_box().size
print(f"[phone_card_scan_stand 1-piece monolithic print] bounds={bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")
assert len(stand_print.solids()) == 1, f"Expected 1 monolithic solid, got {len(stand_print.solids())}"
assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0

stand_up = m._build_monolithic_chute_stand_upright()
sec_mid = bd.section(stand_up, section_by=bd.Plane.YZ.offset(m.CHUTE_CX))
print(f"[monolithic chute center YZ @ X={m.CHUTE_CX}] edges={len(sec_mid.edges())}")
assert len(sec_mid.edges()) > 0

hw = m.SCAN_WIDTH / 2.0
x_well_l = m.CHUTE_CX - m.CHUTE_CARD_W / 2.0
x_well_r = m.CHUTE_CX + m.CHUTE_CARD_W / 2.0
left_dx = x_well_l - (-hw + m.CHUTE_LEFT_RIM_T)
right_lip_x = x_well_r + m.CHUTE_RIGHT_FUNNEL_DX
x_chute_r = right_lip_x + m.CHUTE_RIGHT_RIM_T
mouth_w = m.CHUTE_CARD_W + left_dx + m.CHUTE_RIGHT_FUNNEL_DX
well_cy = (m.CHUTE_WELL_Y0 + m.CHUTE_WELL_Y1) / 2.0
front_flat_y = m.SCAN_DECK_D - m.SCAN_DECK_LIP_T - m.SCAN_DECK_LIP_H
front_bridge = m.SCAN_DECK_D - (m.SCAN_CAM_WIN_Y1 + m.SCAN_CAM_WIN_W / 2.0)
slide_dy = (m.CHUTE_TOTAL_D - m.CHUTE_FRONT_RIM_T) - m.CHUTE_WELL_Y1
slide_dz = m.CHUTE_FRONT_SLIDE_TOP_Z - m.CHUTE_FRONT_LIP_Z
slide_overhang_angle = math.degrees(math.atan2(slide_dy, slide_dz))
slide_desktop_angle = math.degrees(math.atan2(slide_dz, slide_dy))
vstop_print_angle = math.degrees(math.atan2(m.CHUTE_VSTOP_DEPTH, m.CHUTE_CARD_W / 2.0))
stack_clear_h = m.CHUTE_FRONT_LIP_Z - (m.SCAN_BASE_T + m.CHUTE_FLOOR_TILT_Z)

gusset_end_y = m.SCAN_SPINE_T + m.SCAN_TOP_GUSSET
win_x0 = m.SCAN_CAM_WIN_CX - m.SCAN_CAM_WIN_W / 2.0
win_x1 = m.SCAN_CAM_WIN_CX + m.SCAN_CAM_WIN_W / 2.0
left_beam_w = win_x0 - (-hw)
print(
    f"[chute audit] mouth_w={mouth_w:.1f}mm (left_dx={left_dx:.2f}, right_dx={m.CHUTE_RIGHT_FUNNEL_DX:.1f}), "
    f"x_chute_r={x_chute_r:.2f}, well_cy={well_cy:.2f}, front_flat_y={front_flat_y:.1f}, "
    f"front_bridge={front_bridge:.1f}mm, left_beam={left_beam_w:.1f}mm, gusset_end_y={gusset_end_y:.1f}mm, "
    f"stack_clear_h={stack_clear_h:.1f}mm (lip_z={m.CHUTE_FRONT_LIP_Z:.1f}), "
    f"slide_desktop={slide_desktop_angle:.1f}deg, slide_print={slide_overhang_angle:.1f}deg, "
    f"vstop_print={vstop_print_angle:.1f}deg"
)
assert left_dx >= 6.5, f"Left funnel bevel too narrow: {left_dx}"
assert left_beam_w >= 9.0, f"Left deck beam too narrow: {left_beam_w}"
assert gusset_end_y <= m.SCAN_CAM_WIN_Y0, f"Gusset protrudes into camera window: {gusset_end_y} > {m.SCAN_CAM_WIN_Y0}"
assert front_bridge >= 12.0, f"Front deck bridge too narrow: {front_bridge}"
assert stack_clear_h >= 30.0, f"Stack clearance below elevated slide lip too low: {stack_clear_h}"
assert slide_desktop_angle >= 30.0, f"Slide too shallow for smooth card glide: {slide_desktop_angle}"
assert slide_overhang_angle >= 45.0, f"Front slide overhang below 45 deg: {slide_overhang_angle}"
assert vstop_print_angle >= 45.0, f"V-stop front wall print angle below 45 deg: {vstop_print_angle}"

promax_w, promax_d = 170.0, 85.0
promax_x0 = -promax_w / 2.0
promax_x1 = promax_w / 2.0
supported_x = min(promax_x1, hw) - max(promax_x0, -hw)
promax_lens_x = promax_x0 + 23.0
promax_lens_y = (front_flat_y - promax_d) + 23.0
print(
    f"[cased Pro Max 170x85 centered] x=[{promax_x0:.1f}..{promax_x1:.1f}] inside [{-hw:.1f}..{hw:.1f}], "
    f"supported={supported_x:.1f}mm ({100.0 * supported_x / promax_w:.1f}%), "
    f"lens=({promax_lens_x:.1f}, {promax_lens_y:.2f}) inside win_x=[{win_x0:.1f}..{win_x1:.1f}], well_cy={well_cy:.2f}"
)
assert supported_x == promax_w, f"Expected 100% support on deck, got {supported_x}/{promax_w}"
assert win_x0 + 10.0 <= promax_lens_x <= win_x1 - 10.0, "Pro Max lens too close to window edge"
assert abs(promax_lens_y - well_cy) <= 3.0, "Auto-aligned lens Y off from card center"

sorter = m.make_post_scan_sort_tray()
sec = bd.section(sorter, section_by=bd.Plane.YZ.offset(10.0))
floor_edges = [
    e
    for e in sec.edges()
    if abs(e.start_point().Z - e.end_point().Z) < 0.01
    and abs(e.start_point().Z - m.SORT_FLOOR) < 0.01
]
assert len(floor_edges) == m.SORT_SLOTS

print("ALL STUDIO KIT CROSS-SECTION QUALITY GATES PASSED!")
