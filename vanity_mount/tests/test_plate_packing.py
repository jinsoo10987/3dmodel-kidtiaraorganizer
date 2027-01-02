"""Automated XML, bounding-box, Z=0, bed-fit, and non-overlap tests for H2D packed .3mf plates."""

from __future__ import annotations

from collections import Counter
import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

_DIR = Path(__file__).resolve().parents[1]
if str(_DIR) not in sys.path:
    sys.path.insert(0, str(_DIR))

import params
from export import PART_BUILDERS
from pack_plates import (
    EXPAND_3SLOTS_QUANTITIES,
    FULL_7SLOTS_QUANTITIES,
    H2D_BED_CENTER_X,
    MULTIPLATE_GRID_COLS,
    MULTIPLATE_PITCH_X,
    MULTIPLATE_PITCH_Y,
    PHASE1_4SLOTS_QUANTITIES,
    TEST_COUPON_QUANTITIES,
    pack_all_plates,
)

NS_3MF = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}


def _parse_plate_bboxes(
    path_3mf: Path,
) -> list[tuple[str, float, float, float, float, float, float]]:
    """Parse a 3MF plate and return transformed (name, xmin, xmax, ymin, ymax, zmin, zmax) per item."""
    with ZipFile(path_3mf) as zf:
        root = ET.fromstring(zf.read("3D/3dmodel.model"))

    objects: dict[str, tuple[str, list[tuple[float, float, float]]]] = {}
    for obj in root.findall("./m:resources/m:object", NS_3MF):
        oid = obj.attrib["id"]
        name = obj.attrib["name"]
        verts = [
            (float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"]))
            for v in obj.findall("./m:mesh/m:vertices/m:vertex", NS_3MF)
        ]
        objects[oid] = (name, verts)

    placed_boxes: list[tuple[str, float, float, float, float, float, float]] = []
    for item in root.findall("./m:build/m:item", NS_3MF):
        oid = item.attrib["objectid"]
        name, verts = objects[oid]
        m = [float(x) for x in item.attrib["transform"].split()]
        assert len(m) == 12
        m00, m01, m02, m10, m11, m12, m20, m21, m22, tx, ty, tz = m

        xs, ys, zs = [], [], []
        for vx, vy, vz in verts:
            xs.append(m00 * vx + m10 * vy + m20 * vz + tx)
            ys.append(m01 * vx + m11 * vy + m21 * vz + ty)
            zs.append(m02 * vx + m12 * vy + m22 * vz + tz)
        placed_boxes.append((name, min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))

    return placed_boxes


class TestPlatePacking(unittest.TestCase):
    def test_packed_h2d_plates_valid_non_overlapping_and_complete(self) -> None:
        """All standalone H2D .3mf plates must have exact counts, sit on Z=0, fit 300x320, and never overlap."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plates_dir = Path(tmpdir)
            exported = pack_all_plates(builders=PART_BUILDERS, plates_dir=plates_dir)

            # Verify test coupon fits on 1 plate
            self.assertIn("h2d_test_coupon_plate.3mf", exported)
            coupon_boxes = _parse_plate_bboxes(plates_dir / "h2d_test_coupon_plate.3mf")
            self.assertEqual(dict(Counter(b[0] for b in coupon_boxes)), TEST_COUPON_QUANTITIES)

            # Verify multi-plate groups sum cleanly to their expected BOM quantities
            groups = [
                ("h2d_phase1_4slots_plate", PHASE1_4SLOTS_QUANTITIES),
                ("h2d_expand_3slots_plate", EXPAND_3SLOTS_QUANTITIES),
                ("h2d_full_7slots_plate", FULL_7SLOTS_QUANTITIES),
            ]
            for prefix, expected_qty in groups:
                matching = sorted(f for f in exported if f.startswith(prefix))
                self.assertGreaterEqual(len(matching), 1, f"Missing plates for {prefix}")
                combined: Counter[str] = Counter()
                for fname in matching:
                    combined.update(b[0] for b in _parse_plate_bboxes(plates_dir / fname))
                self.assertEqual(dict(combined), expected_qty, f"BOM mismatch for {prefix}")

            # Validate bed limits, Z=0 seating, and >= PLATE_PART_GAP spacing on every standalone plate
            for fname in sorted(exported):
                if fname == "h2d_tiara_organizer_multiplate.3mf":
                    continue
                with self.subTest(plate=fname):
                    boxes = _parse_plate_bboxes(plates_dir / fname)
                    for name, x0, x1, y0, y1, z0, z1 in boxes:
                        self.assertGreaterEqual(x0, 0.0, f"{fname}:{name} xmin={x0:.2f} < 0")
                        self.assertLessEqual(x1, params.BED_DUAL_X, f"{fname}:{name} xmax={x1:.2f} > 300")
                        self.assertGreaterEqual(y0, 0.0, f"{fname}:{name} ymin={y0:.2f} < 0")
                        self.assertLessEqual(y1, params.BED_DUAL_Y, f"{fname}:{name} ymax={y1:.2f} > 320")
                        self.assertAlmostEqual(z0, 0.0, delta=1e-2, msg=f"{fname}:{name} zmin={z0:.3f}")
                        self.assertLessEqual(z1, params.BED_DUAL_Z)

                    for (n1, ax0, ax1, ay0, ay1, _, _), (n2, bx0, bx1, by0, by1, _, _) in itertools.combinations(boxes, 2):
                        gap_x = max(ax0 - bx1, bx0 - ax1)
                        gap_y = max(ay0 - by1, by0 - ay1)
                        sep = max(gap_x, gap_y)
                        self.assertGreaterEqual(
                            sep,
                            params.PLATE_PART_GAP - 0.25,
                            f"{fname}: '{n1}' and '{n2}' too close/overlapping (gap={sep:.2f} mm)",
                        )

    def test_bambu_multiplate_3mf_valid_and_watertight(self) -> None:
        """Combined Bambu Studio multi-plate .3mf must be H2D-configured, watertight, and cleanly gridded."""
        with tempfile.TemporaryDirectory() as tmpdir:
            plates_dir = Path(tmpdir)
            pack_all_plates(builders=PART_BUILDERS, plates_dir=plates_dir)
            multi_path = plates_dir / "h2d_tiara_organizer_multiplate.3mf"
            self.assertTrue(multi_path.is_file())

            with ZipFile(multi_path) as zf:
                names = set(zf.namelist())
                for req in (
                    "3D/3dmodel.model",
                    "3D/_rels/3dmodel.model.rels",
                    "Metadata/model_settings.config",
                    "Metadata/project_settings.config",
                    "Metadata/slice_info.config",
                ):
                    self.assertIn(req, names)

                model_root = ET.fromstring(zf.read("3D/3dmodel.model"))
                settings_root = ET.fromstring(zf.read("Metadata/model_settings.config"))
                project_cfg = json.loads(zf.read("Metadata/project_settings.config"))

                # Verify every sub-object mesh is watertight (welded vertices, 0 open edges)
                for obj_path in sorted(n for n in names if n.startswith("3D/Objects/")):
                    obj_root = ET.fromstring(zf.read(obj_path))
                    dir_edges: Counter[tuple[int, int]] = Counter()
                    for tri in obj_root.findall(".//m:triangle", NS_3MF):
                        v1, v2, v3 = int(tri.attrib["v1"]), int(tri.attrib["v2"]), int(tri.attrib["v3"])
                        dir_edges[(v1, v2)] += 1
                        dir_edges[(v2, v3)] += 1
                        dir_edges[(v3, v1)] += 1
                    open_edges = sum(
                        abs(cnt - dir_edges[(b, a)]) for (a, b), cnt in dir_edges.items() if cnt > dir_edges[(b, a)]
                    )
                    self.assertEqual(open_edges, 0, f"{obj_path} has {open_edges} open boundary edges")

            self.assertEqual(project_cfg.get("printer_model"), "Bambu Lab H2D")
            self.assertEqual(project_cfg.get("filament_colour"), [params.PLA_BASIC_PINK_HEX])
            self.assertEqual(project_cfg.get("filament_type"), ["PLA"])

            plates = settings_root.findall("./plate")
            self.assertGreaterEqual(len(plates), 4)

            expected_total = (
                sum(TEST_COUPON_QUANTITIES.values())
                + sum(PHASE1_4SLOTS_QUANTITIES.values())
                + sum(EXPAND_3SLOTS_QUANTITIES.values())
            )
            total_instances = sum(len(p.findall("./model_instance")) for p in plates)
            self.assertEqual(total_instances, expected_total)

            build_items = model_root.findall("./m:build/m:item", NS_3MF)
            self.assertEqual(len(build_items), expected_total)

            cursor = 0
            for p_idx, plate_el in enumerate(plates):
                count = len(plate_el.findall("./model_instance"))
                col = p_idx % MULTIPLATE_GRID_COLS
                row = p_idx // MULTIPLATE_GRID_COLS
                bed_center_x = H2D_BED_CENTER_X + col * MULTIPLATE_PITCH_X
                bed_origin_y = row * MULTIPLATE_PITCH_Y
                for item in build_items[cursor : cursor + count]:
                    parts = item.attrib["transform"].split()
                    tx, ty = float(parts[9]), float(parts[10])
                    self.assertGreater(tx, bed_center_x - 160.0)
                    self.assertLess(tx, bed_center_x + 160.0)
                    self.assertGreater(ty, bed_origin_y - 10.0)
                    self.assertLess(ty, bed_origin_y + 330.0)
                cursor += count


if __name__ == "__main__":
    unittest.main()
