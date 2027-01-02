"""Validate and export STEP, STL, and 3MF deliverables into `floor_stand/out/`."""

from __future__ import annotations

from pathlib import Path
from typing import Callable
import cadquery as cq

import params
from parts.base import make_scalloped_base, make_weight_cover
from parts.cradle import make_tiara_fork_cradle
from parts.finial import make_crown_finial
from parts.spine import make_spine_ext, make_spine_lower
from parts.test_fit_coupon import make_coupon_block, make_coupon_tongue

OUT_DIR = Path(__file__).resolve().parent / "out"
MESH_TOLERANCE = 0.01
MESH_ANGULAR_TOLERANCE = 0.1

PART_BUILDERS: dict[str, Callable[[], cq.Workplane]] = {
    "scalloped_base": make_scalloped_base,
    "weight_cover": make_weight_cover,
    "spine_lower_4": make_spine_lower,
    "spine_ext_2": lambda: make_spine_ext(num_slots=params.EXT_SLOTS),
    "crown_finial": make_crown_finial,
    "tiara_fork_cradle": make_tiara_fork_cradle,
    "coupon_block": make_coupon_block,
    "coupon_tongue": make_coupon_tongue,
}


def export_all(
    out_dir: Path = OUT_DIR,
    include_plates: bool = True,
) -> dict[str, tuple[float, float, float]]:
    """Validate single-solid B-rep, Z=0 bed contact, H2D bed fit, and export STEP/STL/3MF."""
    step_dir = out_dir / "step"
    stl_dir = out_dir / "stl"
    threemf_dir = out_dir / "3mf"
    for d in (step_dir, stl_dir, threemf_dir):
        d.mkdir(parents=True, exist_ok=True)

    bboxes: dict[str, tuple[float, float, float]] = {}

    print(
        f"{'Part':<18} | {'Valid':<5} | {'X (mm)':>8} | {'Y (mm)':>8} | {'Z (mm)':>8} | {'Zmin':>6}"
    )
    print("-" * 68)

    for name, builder in PART_BUILDERS.items():
        wp = builder()
        solid = wp.val()
        solids = wp.solids().vals()
        valid = solid.isValid() and len(solids) == 1
        bb = solid.BoundingBox()

        print(
            f"{name:<18} | {str(valid):<5} | {bb.xlen:8.2f} | {bb.ylen:8.2f} | {bb.zlen:8.2f} | {bb.zmin:6.2f}"
        )

        if not valid:
            raise RuntimeError(
                f"Part '{name}' failed B-rep validity check (solids={len(solids)})"
            )
        if abs(bb.zmin) > 1e-3:
            raise RuntimeError(
                f"Part '{name}' does not sit on Z=0 bed plane (zmin={bb.zmin:.4f})"
            )

        xy_sorted = sorted((bb.xlen, bb.ylen))
        bed_sorted = sorted((params.BED_DUAL_X, params.BED_DUAL_Y))
        if (
            xy_sorted[0] > bed_sorted[0]
            or xy_sorted[1] > bed_sorted[1]
            or bb.zlen > params.BED_DUAL_Z
        ):
            raise RuntimeError(
                f"Part '{name}' exceeds Bambu Lab H2D envelope: {bb.xlen:.2f}x{bb.ylen:.2f}x{bb.zlen:.2f}"
            )

        cq.exporters.export(wp, str(step_dir / f"{name}.step"))
        cq.exporters.export(
            wp,
            str(stl_dir / f"{name}.stl"),
            tolerance=MESH_TOLERANCE,
            angularTolerance=MESH_ANGULAR_TOLERANCE,
        )
        cq.exporters.export(
            wp,
            str(threemf_dir / f"{name}.3mf"),
            tolerance=MESH_TOLERANCE,
            angularTolerance=MESH_ANGULAR_TOLERANCE,
        )
        bboxes[name] = (bb.xlen, bb.ylen, bb.zlen)

    if include_plates:
        from pack_plates import pack_all_plates

        pack_all_plates(builders=PART_BUILDERS, plates_dir=out_dir / "plates")

    return bboxes


if __name__ == "__main__":
    import sys

    export_all(include_plates="--no-plates" not in sys.argv[1:])
