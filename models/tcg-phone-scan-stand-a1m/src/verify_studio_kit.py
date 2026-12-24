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
assert len(floor_edges) == m.SORT_SLOTS, f"Expected {m.SORT_SLOTS} flat floors, got {len(floor_edges)}"
for i, e in enumerate(floor_edges):
    assert abs(e.length - m.SORT_SLOT_Y) < 0.05

basket = m.make_card_drop_funnel_basket()
for axis_name, plane in (("YZ", bd.Plane.YZ.offset(0.0)), ("XZ", bd.Plane.XZ.offset(0.0))):
    sec_b = bd.section(basket, section_by=plane)
    sunk = [
        e for e in sec_b.edges()
        if abs(e.start_point().Z - e.end_point().Z) < 0.01
        and 0.1 < e.start_point().Z < m.FUNNEL_FLOOR - 0.05
    ]
    assert not sunk, f"Basket {axis_name} has sunk floor: {sunk}"
print(
    f"[card_drop_funnel_basket] outer={m.FUNNEL_OUTER_W:.1f}x{m.FUNNEL_OUTER_D:.1f}x{m.FUNNEL_TOTAL_H:.1f} mm, "
    f"inner={m.FUNNEL_CARD_W:.1f}x{m.FUNNEL_CARD_D:.1f} mm, mouth={m.FUNNEL_CARD_W+m.FUNNEL_FLARE_INSET*2:.1f}x{m.FUNNEL_CARD_D+m.FUNNEL_FLARE_INSET*2:.1f} mm"
)

plate = m.make_phone_card_scan_stand()
bb = plate.bounding_box().size
print(f"[phone_card_scan_stand 1-plate nested] bounds={bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm")
assert bb.X <= 180.0 and bb.Y <= 180.0 and bb.Z <= 180.0

print("ALL STUDIO KIT CROSS-SECTION QUALITY GATES PASSED!")
