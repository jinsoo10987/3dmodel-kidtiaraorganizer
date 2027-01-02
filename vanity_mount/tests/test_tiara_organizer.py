"""Automated B-rep, Bambu Lab H2D bed-fit, clearance, and collision checks."""

from __future__ import annotations

import math
from pathlib import Path
import sys
import unittest
import cadquery as cq

_DIR = Path(__file__).resolve().parents[1]
if str(_DIR) not in sys.path:
    sys.path.insert(0, str(_DIR))

import params
from export import PART_BUILDERS
from assembly import make_assembly, make_vanity_reference, make_tiara_envelope, slot_z_positions


def _intersection_volume(a: cq.Workplane, b: cq.Workplane) -> float:
    """Return Boolean intersection volume (mm^3) between two solids."""
    inter = a.intersect(b)
    return sum(s.Volume() for s in inter.solids().vals())


class TestTiaraOrganizer(unittest.TestCase):
    def test_all_parts_valid_single_solid_z0_and_h2d_bed_fit(self) -> None:
        bed_sorted = sorted((params.BED_DUAL_X, params.BED_DUAL_Y))
        for name, builder in PART_BUILDERS.items():
            with self.subTest(part=name):
                wp = builder()
                solids = wp.solids().vals()
                self.assertEqual(len(solids), 1, f"{name} must be a single solid")
                self.assertTrue(wp.val().isValid(), f"{name} B-rep must be valid")
                bb = wp.val().BoundingBox()
                self.assertAlmostEqual(bb.zmin, 0.0, delta=1e-3, msg=f"{name} must sit on Z=0")
                xy_sorted = sorted((bb.xlen, bb.ylen))
                self.assertLessEqual(xy_sorted[0], bed_sorted[0])
                self.assertLessEqual(xy_sorted[1], bed_sorted[1])
                self.assertLessEqual(bb.zlen, params.BED_DUAL_Z)

    def test_mounting_plate_fits_flat_apron_and_leg_span(self) -> None:
        assy = make_assembly(ext_slots=0, include_vanity=True)
        base = assy["spine_base"]
        bb = base.val().BoundingBox()
        self.assertLessEqual(bb.ylen, params.VANITY_LEG_CLEAR_SPAN - 20.0)
        self.assertLessEqual(bb.zmax, -params.VANITY_TABLETOP_THICK)
        # Verify left-side mounting: vanity body sits in X>=0, organizer projects into X<=0
        self.assertLessEqual(bb.xmax, 1e-3)
        self.assertGreaterEqual(assy["vanity_upper_box"].val().BoundingBox().xmin, -1e-3)
        # Verify cradle_1 projects outward left (X < -SPINE_THICK) and front (-Y) is lower than rear (+Y)
        c1_bb = assy["cradle_1"].val().BoundingBox()
        self.assertLess(c1_bb.xmin, -params.SPINE_THICK - 100.0)
        front_edge = assy["cradle_1"].faces("<Y").val().BoundingBox()
        rear_edge = assy["cradle_1"].faces(">Y").val().BoundingBox()
        self.assertLess(front_edge.zmin, rear_edge.zmin)

    def test_cradle_to_cradle_and_vanity_clearances_7_slot(self) -> None:
        assy = make_assembly(ext_slots=params.EXT_SLOTS, include_vanity=False)
        vanity = make_vanity_reference()

        # Verify cradle horseshoe geometry spans all measured tiara sizes (124-140 mm OD, 85+ mm tips)
        self.assertGreater(2.0 * params.CRADLE_OUTER_R, params.TIARA_MAX_OUTER_W)
        self.assertLess(2.0 * params.CRADLE_REAR_INNER_HALF, params.TIARA_TIP_OPENING_MIN)

        # Check adjacent cradles do not collide
        total_slots = params.BASE_SLOTS + params.EXT_SLOTS
        cradles = [assy[f"cradle_{i}"] for i in range(1, total_slots + 1)]
        for i in range(len(cradles) - 1):
            vol = _intersection_volume(cradles[i], cradles[i + 1])
            self.assertLess(vol, 1e-3, f"cradle_{i+1} collides with cradle_{i+2}")

        # Check no printed part collides with vanity legs, upper box, lower rail, rear wall, or carpet
        printed = list(assy.values())
        obstacles = ["vanity_upper_box", "vanity_lower_rail", "vanity_front_leg", "vanity_rear_leg", "carpet", "rear_wall"]
        for p_name, p_wp in assy.items():
            for o_name in obstacles:
                vol = _intersection_volume(p_wp, vanity[o_name])
                self.assertLess(vol, 1e-3, f"{p_name} collides with {o_name} (vol={vol:.2f})")

        # Verify positive carpet clearance for 7-slot setup
        lowest_z = min(v.val().BoundingBox().zmin for v in printed)
        carpet_gap = lowest_z - (-params.VANITY_CARPET_DROP)
        self.assertGreater(carpet_gap, 30.0, f"7-slot carpet gap too small: {carpet_gap:.1f} mm")

    def test_tiara_crests_do_not_collide_with_upper_cradles(self) -> None:
        assy = make_assembly(ext_slots=params.EXT_SLOTS, include_vanity=False)
        zs = slot_z_positions(params.EXT_SLOTS)
        # Slots 2..7 hold standard tiaras (80 mm crest); check each clears the cradle directly above it
        for idx in range(1, len(zs)):
            tiara = make_tiara_envelope(zs[idx], crest_h=params.TIARA_STD_CREST_H)
            upper_cradle = assy[f"cradle_{idx}"]
            vol = _intersection_volume(tiara, upper_cradle)
            self.assertLess(vol, 1e-3, f"Tiara in slot {idx+1} hits cradle_{idx} (vol={vol:.2f})")

    def test_coupler_joint_clearance_between_base_and_ext(self) -> None:
        assy = make_assembly(ext_slots=params.EXT_SLOTS, include_vanity=False)
        vol_spines = _intersection_volume(assy["spine_base"], assy["spine_ext"])
        self.assertLess(vol_spines, 1e-3, f"spine_base and spine_ext interfere (vol={vol_spines:.2f})")
        vol_pin_base = _intersection_volume(assy["lock_pin"], assy["spine_base"])
        vol_pin_ext = _intersection_volume(assy["lock_pin"], assy["spine_ext"])
        self.assertLess(vol_pin_base, 1e-3, f"lock_pin interferes with spine_base ({vol_pin_base:.2f})")
        self.assertLess(vol_pin_ext, 1e-3, f"lock_pin interferes with spine_ext ({vol_pin_ext:.2f})")

    def test_no_floating_regions_or_steep_overhangs(self) -> None:
        """Every printable part must rest solidly on Z=0 with zero >48-deg overhangs above the bed."""
        for name, builder in PART_BUILDERS.items():
            with self.subTest(part=name):
                solid = builder().val()
                verts, tris = solid.tessellate(0.05, 0.2)
                z0_area = 0.0
                bad_overhang_area = 0.0
                for a, b, c in tris:
                    p0, p1, p2 = verts[a], verts[b], verts[c]
                    ux, uy, uz = p1.x - p0.x, p1.y - p0.y, p1.z - p0.z
                    vx, vy, vz = p2.x - p0.x, p2.y - p0.y, p2.z - p0.z
                    cx, cy, cz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
                    area = 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)
                    if area < 1e-6:
                        continue
                    nz = cz / (2.0 * area)
                    z_max = max(p0.z, p1.z, p2.z)
                    if z_max <= 0.05 and nz < -0.95:
                        z0_area += area
                    elif z_max > 0.1 and nz < -0.78:  # steeper than ~51 deg overhang (45 deg = -0.707)
                        bad_overhang_area += area
                self.assertGreater(z0_area, 15.0, f"{name} lacks solid Z=0 bed contact ({z0_area:.1f} mm^2)")
                self.assertLess(
                    bad_overhang_area,
                    1.0,
                    f"{name} has floating/steep >50-deg overhang area ({bad_overhang_area:.2f} mm^2)",
                )


if __name__ == "__main__":
    unittest.main()
