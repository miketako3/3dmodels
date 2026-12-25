"""Automated geometry, gear-mesh, kinematics, and clearance quality gate
for niji_auto_feeder_scanner.py."""

import math
import sys
import build123d as bd

sys.path.insert(0, "/Users/kaito/niji/tools/card-sorter-cad/src")
import niji_auto_feeder_scanner as m

chassis = m.make_auto_feeder_chassis()
bb1 = chassis.bounding_box().size
print(f"[Plate 1: auto_feeder_chassis] solids={len(chassis.solids())}, bounds={bb1.X:.1f} x {bb1.Y:.1f} x {bb1.Z:.1f} mm")
assert len(chassis.solids()) == 1, f"Expected 1 monolithic solid, got {len(chassis.solids())}"
assert bb1.X <= 180.0 and bb1.Y <= 180.0 and bb1.Z <= 180.0

kit = m.auto_feeder_mech_kit().shape
bb2 = kit.bounding_box().size
print(f"[Plate 2: auto_feeder_mech_kit] bounds={bb2.X:.1f} x {bb2.Y:.1f} x {bb2.Z:.1f} mm")
assert bb2.X <= 180.0 and bb2.Y <= 180.0 and bb2.Z <= 180.0

actual_cd = math.hypot(
    m.FEED_ROLLER_X - m.EXIT_ROLLER_X, m.FEED_ROLLER_Z - m.EXIT_ROLLER_Z
)
print(
    f"[Gear mesh] 15T+27T m={m.GEAR_MODULE}, exact_CD={actual_cd:.4f}mm vs target={m.GEAR_CENTER_DIST:.4f}mm, "
    f"speed_ratio={m.Z_FEED_TEETH / m.Z_EXIT_TEETH:.2f}x"
)
assert abs(actual_cd - m.GEAR_CENTER_DIST) < 0.01

r_oring = m.ROLLER_OD_WITH_ORING / 2.0
cam_peak_z = m.FEED_ROLLER_Z + m.FEED_CAM_ECC + r_oring
cam_trough_z = m.FEED_ROLLER_Z - m.FEED_CAM_ECC + r_oring
cam_protrude = cam_peak_z - m.FEED_FLOOR_Z
cam_retract = m.FEED_FLOOR_Z - cam_trough_z
circ = math.pi * m.ROLLER_OD_WITH_ORING
phase1_stroke = circ * (150.0 / 360.0)
phase2_stroke = circ * (210.0 / 360.0) * (m.Z_FEED_TEETH / m.Z_EXIT_TEETH)
total_stroke = phase1_stroke + phase2_stroke
gate_to_exit = m.GATE_X1 - m.EXIT_ROLLER_X

print(
    f"[Feeder kinematics] cam_protrude=+{cam_protrude:.2f}mm, cam_retract=-{cam_retract:.2f}mm, "
    f"gate_to_exit={gate_to_exit:.1f}mm < phase1={phase1_stroke:.1f}mm, "
    f"total_stroke={total_stroke:.1f}mm > card_63mm"
)
assert 0.8 <= cam_protrude <= 2.0
assert cam_retract >= 1.2
assert phase1_stroke > gate_to_exit + 3.0
assert total_stroke > 66.0

stack_clear = m.FEED_FLOOR_Z - m.FEED_FLOOR_T - m.BASE_T
print(f"[Scan well] width={m.WELL_X1 - m.WELL_X0:.1f}mm, depth={m.CARD_ZONE_D:.1f}mm, stack_clear={stack_clear:.1f}mm (~{int(stack_clear / 0.30)} bare cards)")
assert (m.WELL_X1 - m.WELL_X0) >= 69.0
assert stack_clear >= 35.0

lens_x, lens_y, lens_z = -62.0, 70.5, m.DECK_TOP_Z + 1.0
ray_left = lens_x + (m.WELL_X0 - lens_x) * (lens_z - m.WELL_WALL_H) / (lens_z - m.BASE_T)
ray_right = lens_x + (m.WELL_X1 - lens_x) * (lens_z - m.FEED_FLOOR_Z) / (lens_z - m.BASE_T)
ray_back = lens_y + (m.REAR_BLOCK_Y - lens_y) * (lens_z - m.WELL_WALL_H) / (lens_z - m.BASE_T)
ray_front = lens_y + (m.FRONT_WALL_Y - lens_y) * (lens_z - m.WELL_WALL_H) / (lens_z - m.BASE_T)
print(
    f"[Camera ray clearance @ Card #1] left={ray_left - m.WELL_X0:.1f}mm, "
    f"right={m.WELL_X1 - ray_right:.1f}mm, back={ray_back - m.REAR_BLOCK_Y:.1f}mm, "
    f"front={m.FRONT_WALL_Y - ray_front:.1f}mm"
)
assert ray_left > m.WELL_X0 + 4.0
assert ray_right < m.WELL_X1 - 8.0
assert ray_back > m.REAR_BLOCK_Y + 8.0
assert ray_front < m.FRONT_WALL_Y - 8.0

print("ALL AUTO-FEEDER QUALITY GATES PASSED!")
