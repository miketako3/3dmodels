"""Automated geometry & cross-section quality gate for niji_studio_kit.py."""

import sys
import build123d as bd

sys.path.insert(0, "/Users/kaito/niji/tools/card-sorter-cad/src")
import niji_studio_kit as m

sorter = m.make_post_scan_sort_tray()
sec = bd.section(sorter, section_by=bd.Plane.YZ.offset(10.0))
floor_edges = [
    e
    for e in sec.edges()
    if abs(e.start_point().Z - e.end_point().Z) < 0.01
    and abs(e.start_point().Z - m.SORT_FLOOR) < 0.01
]
print(f"[post_scan_sort_tray YZ] total_edges={len(sec.edges())}, flat_floors_at_3.2mm={len(floor_edges)}")
assert len(floor_edges) == m.SORT_SLOTS, f"Expected {m.SORT_SLOTS} flat floors, got {len(floor_edges)}"
for i, e in enumerate(floor_edges):
    assert abs(e.length - m.SORT_SLOT_Y) < 0.05, f"Floor {i} len {e.length} != {m.SORT_SLOT_Y}"
print(f"  Verified all 4 pocket floors exactly {m.SORT_SLOT_Y:.2f} mm along Y ({m.SORT_SLOT_CLEAR_T:.2f} mm clear thick)")

stand = m.make_phone_card_scan_stand()
bb = stand.bounding_box().size
print(f"[phone_card_scan_stand print-oriented] bounds={bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")
assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0

single = m.make_card_display_stand(m.DISP_SINGLE_W, "single")
sec_d = bd.section(single, section_by=bd.Plane.YZ.offset(0.0))
print(f"[card_display_stand_single YZ] edges={len(sec_d.edges())}")
assert len(sec_d.edges()) <= 14

print("ALL STUDIO KIT CROSS-SECTION QUALITY GATES PASSED!")
