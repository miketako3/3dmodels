"""Automated geometry & cross-section quality gate for niji_studio_kit.py."""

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
sec_mid = bd.section(stand_up, section_by=bd.Plane.YZ.offset(0.0))
print(f"[monolithic chute center YZ] edges={len(sec_mid.edges())}")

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
