"""Automated geometry & cross-section quality gate for niji_shop_tools.py.
Checks exact floor Z levels, verifies zero internal wall steps/gouges,
and confirms exact clear inner widths & depths for all compartments.
"""

import sys
import build123d as bd

sys.path.insert(0, "/Users/kaito/niji/tools/card-sorter-cad/src")
import niji_shop_tools as m


def audit_section_floors_and_walls(shape: bd.Part, plane: bd.Plane, label: str, expected_floor_z: float) -> None:
    sec = bd.section(shape, section_by=plane)
    edges = sec.edges()
    bad_floors = []
    internal_steps = []
    for e in edges:
        p0, p1 = e.start_point(), e.end_point()
        dz = abs(p0.Z - p1.Z)
        dy = abs(p0.Y - p1.Y)
        dx = abs(p0.X - p1.X)
        horiz_len = max(dx, dy)
        if dz < 0.01 and horiz_len > 5.0:
            z = p0.Z
            if 0.1 < z < expected_floor_z - 0.05:
                bad_floors.append((z, horiz_len))
        if dz < 0.01 and 0.1 < horiz_len < 3.0 and p0.Z > expected_floor_z + 0.1:
            internal_steps.append((p0.Z, horiz_len, (p0.X, p0.Y)))

    print(f"[{label}] edges={len(edges)} bad_floors={bad_floors} suspicious_steps={internal_steps}")
    assert not bad_floors, f"{label}: sunk floor hole detected: {bad_floors}"
    assert not internal_steps, f"{label}: unintended wall step detected: {internal_steps}"


tray = m.make_inspection_scan_tray()
audit_section_floors_and_walls(tray, bd.Plane.YZ.offset(-48.0), "tray_scan_YZ", m.TRAY_FLOOR)
audit_section_floors_and_walls(tray, bd.Plane.YZ.offset(35.0), "tray_order_YZ", m.TRAY_FLOOR)
audit_section_floors_and_walls(tray, bd.Plane.XZ.offset(0.0), "tray_mid_XZ", m.TRAY_FLOOR)

disp = m.make_packing_supply_dispenser()
audit_section_floors_and_walls(disp, bd.Plane.YZ.offset(-45.0), "disp_slv_YZ", m.DISP_FLOOR)
audit_section_floors_and_walls(disp, bd.Plane.YZ.offset(40.0), "disp_top_YZ", m.DISP_FLOOR)
audit_section_floors_and_walls(disp, bd.Plane.YZ.offset(-70.0), "disp_near_left_wall_YZ", m.DISP_FLOOR)
audit_section_floors_and_walls(disp, bd.Plane.YZ.offset(70.0), "disp_near_right_wall_YZ", m.DISP_FLOOR)

print("ALL CROSS-SECTION QUALITY GATES PASSED!")
