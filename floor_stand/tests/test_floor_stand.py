"""Automated B-rep, overhang, monitor-plate nest, wooden-dowel, modular 4->6->8, and stability checks."""

from __future__ import annotations

import itertools
import math
from pathlib import Path
import sys
import unittest
import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

_DIR = Path(__file__).resolve().parents[1]
if str(_DIR) not in sys.path:
    sys.path.insert(0, str(_DIR))

import params
from export import PART_BUILDERS
from assembly import (
    make_assembly,
    make_dowel_reference,
    make_monitor_plate_reference,
    make_tiara_envelope,
    seam_z_positions,
    slot_z_positions,
)
from parts.cradle import make_tiara_fork_cradle
from parts.finial import make_crown_finial
from parts.spine import (
    _rounded_spine_blank,
    cut_front_cradle_slot,
    cut_horizontal_teardrop_dowel,
)


def _intersection_volume(a: cq.Workplane, b: cq.Workplane) -> float:
    """Return Boolean intersection volume (mm^3) between two solids."""
    inter = a.intersect(b)
    return sum(s.Volume() for s in inter.solids().vals())


class TestFloorStand(unittest.TestCase):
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

    def test_no_floating_regions_or_steep_overhangs(self) -> None:
        """Every printable part must sit solidly on Z=0 with zero >50-deg overhangs above the bed."""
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

    def test_monitor_plate_nest_and_flush_weight_cover(self) -> None:
        """Calipered 76.39 x 53.13 x 4.52 mm monitor plate must nest rattle-free beneath flush weight_cover."""
        assy = make_assembly(ext_count=0, include_hardware=False)
        base = assy["scalloped_base"]
        cover = assy["weight_cover"]
        plate = make_monitor_plate_reference()

        # Zero collision when nested properly
        self.assertLess(_intersection_volume(plate, base), 1e-3, "Monitor plate collides with base nest")
        self.assertLess(_intersection_volume(plate, cover), 1e-3, "Monitor plate collides with weight_cover")
        self.assertLess(_intersection_volume(base, cover), 1e-3, "weight_cover collides with scalloped_base")

        # Verify cover main flush deck sits at BASE_TRAY_FLOOR_Z (26.0 mm) and grip stays below rim (32.0 mm)
        cover_bb = cover.val().BoundingBox()
        self.assertAlmostEqual(
            cover_bb.zmin + params.WEIGHT_COVER_THICK,
            params.BASE_TRAY_FLOOR_Z,
            delta=0.2,
        )
        self.assertLessEqual(cover_bb.zmax, params.BASE_RIM_H)

        # Positive anti-rattle capture: shifting plate by 3.0 mm laterally MUST contact shield rim / center pin
        self.assertGreater(
            _intersection_volume(plate.translate((3.0, 0.0, 0.0)), base),
            1.0,
            "Monitor plate lacks positive X anti-rattle capture",
        )
        self.assertGreater(
            _intersection_volume(plate.translate((0.0, 3.0, 0.0)), base),
            1.0,
            "Monitor plate lacks positive Y anti-rattle capture",
        )

    def test_wooden_dowel_joints_base_50mm_and_upper_30mm(self) -> None:
        """Ø6.0 x 50 mm base dowels and Ø6.0 x 30 mm upper dowels must seat cleanly with >= 3.2 mm slot wall."""
        assy = make_assembly(ext_count=2, include_hardware=False)
        base_dowel = make_dowel_reference(
            dowel_dia=params.DOWEL_DIA, dowel_len=params.DOWEL_BASE_LEN + 1.0
        )
        upper_dowel = make_dowel_reference(
            dowel_dia=params.DOWEL_DIA, dowel_len=params.DOWEL_LEN + 1.0
        )
        seams = seam_z_positions(ext_count=2)

        for seam_idx, seam_z in enumerate(seams):
            proto = base_dowel if seam_idx == 0 else upper_dowel
            dlen = params.DOWEL_BASE_LEN + 1.0 if seam_idx == 0 else params.DOWEL_LEN + 1.0
            for dx in (-0.5 * params.DOWEL_PAIR_SPAN_X, 0.5 * params.DOWEL_PAIR_SPAN_X):
                dowel = proto.translate((dx, params.SPINE_CENTER_Y, seam_z))
                for p_name, p_wp in assy.items():
                    vol = _intersection_volume(dowel, p_wp)
                    self.assertLess(
                        vol,
                        1e-3,
                        f"{dlen:.1f} mm dowel at (x={dx}, z={seam_z}) collides with {p_name} (vol={vol:.2f})",
                    )

        # Verify >= 3.2 mm solid PLA wall in spine_ext_2 between upper 16 mm bore and Y=90 tilted cradle slot
        ext_len = params.EXT_SLOTS * params.SLOT_PITCH_Z
        blank = _rounded_spine_blank(params.SPINE_W, ext_len, params.SPINE_THICK, params.SPINE_EDGE_R)
        slot_removed = blank.cut(cut_front_cradle_slot(blank, slot_y_s=90.0))
        bore_removed = blank.cut(
            cut_horizontal_teardrop_dowel(
                blank,
                x0=0.5 * params.DOWEL_PAIR_SPAN_X,
                y_start=ext_len - params.DOWEL_HOLE_DEPTH,
                depth=params.DOWEL_HOLE_DEPTH + 1.0,
                dowel_dia=params.DOWEL_DIA,
                clr=params.DOWEL_CLEARANCE,
                z0=0.5 * params.SPINE_THICK,
            )
        )
        wall_dist = BRepExtrema_DistShapeShape(
            slot_removed.val().wrapped, bore_removed.val().wrapped
        ).Value()
        self.assertGreaterEqual(
            wall_dist,
            3.2,
            f"Upper spine bore-to-cradle-slot wall too thin: {wall_dist:.2f} mm (< 3.2 mm)",
        )

    def test_modular_stack_clearances_4_6_8_slots(self) -> None:
        """4, 6, and 8 slot stacks must assemble cleanly with uniform 60 mm pitch and crown heart cutout."""
        # Verify heart through-cutout in crown_finial (empty air at center of heart (0, 41.5, 9.0))
        finial = make_crown_finial()
        probe = cq.Workplane("XY").box(6.0, 6.0, 24.0).translate((0.0, 41.5, 9.0))
        self.assertLess(_intersection_volume(finial, probe), 1e-3, "crown_finial missing heart through-cutout")

        for ext_count, expected_slots in ((0, 4), (1, 6), (2, 8)):
            with self.subTest(slots=expected_slots):
                zs = slot_z_positions(ext_count=ext_count)
                self.assertEqual(len(zs), expected_slots)
                for a, b in zip(zs, zs[1:]):
                    self.assertAlmostEqual(b - a, params.SLOT_PITCH_Z, delta=1e-6)

                assy = make_assembly(ext_count=ext_count, include_hardware=False)
                # Base rests on floor Z = 0
                self.assertAlmostEqual(assy["scalloped_base"].val().BoundingBox().zmin, 0.0, delta=1e-3)

                # Zero Boolean interference between any pair of printed parts
                for (n1, w1), (n2, w2) in itertools.combinations(assy.items(), 2):
                    vol = _intersection_volume(w1, w2)
                    self.assertLess(
                        vol,
                        1e-3,
                        f"{expected_slots}-slot build: {n1} collides with {n2} (vol={vol:.2f})",
                    )

    def test_tiara_support_crest_clearance_filament_savings_and_stability(self) -> None:
        """Verify tiara fit, crest clearance, >50% cradle filament savings, and loaded 8-slot stability."""
        # 1. Spine width clears minimum tiara rear tip opening with >15 mm margin per side
        self.assertLess(params.SPINE_W, params.TIARA_TIP_OPENING_MIN - 30.0)
        # 2. Fork cradle outer span supports 124-140 mm tiaras along curved side arms
        self.assertGreaterEqual(params.FORK_MAX_OUTER_SPAN, params.TIARA_MIN_OUTER_W)
        self.assertLess(params.FORK_TIP_OUTER_SPAN, params.TIARA_MAX_OUTER_W)

        # 3. Low-filament check: fork cradle volume < 45% of Gen 1 solid horseshoe plate (53,220 mm^3)
        fork_vol = make_tiara_fork_cradle().val().Volume()
        self.assertLess(fork_vol, 0.45 * 53220.4, f"Fork cradle volume too high ({fork_vol:.0f} mm^3)")

        # 4. Tiara crest & headband clearances in full 8-slot build
        assy = make_assembly(ext_count=2, include_hardware=False)
        zs = slot_z_positions(ext_count=2)
        printed_obstacles = {k: v for k, v in assy.items()}
        for idx, sz in enumerate(zs, start=1):
            crest = params.TIARA_MAX_CREST_H if idx == len(zs) else params.TIARA_STD_CREST_H
            tiara = make_tiara_envelope(sz, crest_h=crest)
            for p_name, p_wp in printed_obstacles.items():
                vol = _intersection_volume(tiara, p_wp)
                self.assertLess(
                    vol,
                    1e-3,
                    f"Tiara in slot {idx} (crest={crest}) collides with {p_name} (vol={vol:.2f})",
                )

        # 5. Static tip-over stability of fully loaded 8-slot tower + 106 g steel monitor arm plate
        pla_eff_density = 0.45 * 1.24e-3  # g/mm^3 (~20% gyroid + 4 walls effective bulk density)
        total_m = 0.0
        mx, my, mz = 0.0, 0.0, 0.0

        for wp in assy.values():
            s = wp.val()
            m = s.Volume() * pla_eff_density
            c = cq.Shape.centerOfMass(s)
            total_m += m
            mx += m * c.x
            my += m * c.y
            mz += m * c.z

        # Add 106 g steel monitor arm plate (calipered 76.39 x 53.13 x 4.52 mm) at vault floor
        plate_m = 106.0
        total_m += plate_m
        my += plate_m * params.WEIGHT_POCKET_CENTER_Y
        mz += plate_m * (params.BASE_FLOOR_THICK + 0.5 * params.MONITOR_PLATE_THICK)

        # Add 8 kids' tiaras (40 g each) at each tiara envelope center of mass
        for idx, sz in enumerate(zs, start=1):
            crest = params.TIARA_MAX_CREST_H if idx == len(zs) else params.TIARA_STD_CREST_H
            t_com = cq.Shape.centerOfMass(make_tiara_envelope(sz, crest_h=crest).val())
            t_m = 40.0
            total_m += t_m
            mx += t_m * t_com.x
            my += t_m * t_com.y
            mz += t_m * t_com.z

        cg_x, cg_y, cg_z = mx / total_m, my / total_m, mz / total_m
        # Effective support radius along scalloped valley contour (~109 mm in X, ~120 mm in Y)
        rx_supp = 0.5 * params.BASE_OUTER_W - params.BASE_SCALLOP_DEPTH
        ry_supp = 0.5 * params.BASE_OUTER_D - params.BASE_SCALLOP_DEPTH
        min_margin_x = rx_supp - abs(cg_x)
        min_margin_y = ry_supp - abs(cg_y)
        tip_deg_x = math.degrees(math.atan2(min_margin_x, cg_z))
        tip_deg_y = math.degrees(math.atan2(min_margin_y, cg_z))

        self.assertGreater(tip_deg_x, 22.0, f"8-slot X tip angle too low: {tip_deg_x:.1f} deg")
        self.assertGreater(tip_deg_y, 22.0, f"8-slot Y tip angle too low: {tip_deg_y:.1f} deg (cg_y={cg_y:.1f})")


if __name__ == "__main__":
    unittest.main()
