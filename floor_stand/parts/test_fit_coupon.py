"""Quick ~15-min H2D calibration coupon testing cradle dovetail AND wooden dowel fit.

`coupon_block` combines:
1. One stopped 20-deg tilted / 25-deg wedge front cradle dovetail slot,
2. Three horizontal teardrop dowel test holes (+0.05 press, +0.20 nominal, +0.35 slip), and
3. One vertical round dowel test hole (+0.20 nominal) matching `scalloped_base`.
"""

from __future__ import annotations

import math
import cadquery as cq

import params
from parts.spine import cut_front_cradle_slot, cut_horizontal_teardrop_dowel


def make_coupon_block(**overrides) -> cq.Workplane:
    """Build the multi-fit calibration receiver block sitting flat on Z = 0."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    dowel_dia = overrides.get("dowel_dia", params.DOWEL_DIA)

    block_len = 56.0
    block = (
        cq.Workplane("XY")
        .rect(spine_w, block_len)
        .extrude(spine_thick)
        .translate((0.0, 0.5 * block_len, 0.0))
        .edges("|Y and >Z")
        .fillet(2.5)
    )

    # 1. Stopped 20-deg tilted / 25-deg wedge front cradle slot at Y = 26 mm (clears Y=0..18 and Y=48)
    block = cut_front_cradle_slot(
        block, slot_y_s=26.0, spine_w=spine_w, spine_thick=spine_thick
    )

    # 2. Three horizontal teardrop dowel test holes at Y = 0..18 mm (press / nominal / slip)
    for x0, clr in ((-16.0, 0.05), (0.0, params.DOWEL_CLEARANCE), (16.0, 0.35)):
        block = cut_horizontal_teardrop_dowel(
            block,
            x0=x0,
            y_start=-1.0,
            depth=19.0,
            dowel_dia=dowel_dia,
            clr=clr,
            z0=0.5 * spine_thick,
        )

    # 3. One vertical round nominal dowel test hole on top face (Y = 48 mm, 14 mm deep)
    bore_r = 0.5 * (dowel_dia + params.DOWEL_CLEARANCE)
    vert_hole = (
        cq.Workplane("XY")
        .circle(bore_r)
        .extrude(15.0)
        .translate((0.0, 48.0, spine_thick - 14.0))
    )
    entry_cone = cq.Workplane(
        cq.Solid.makeCone(bore_r, bore_r + params.DOWEL_CHAMFER, params.DOWEL_CHAMFER)
    ).translate((0.0, 48.0, spine_thick - params.DOWEL_CHAMFER))
    block = block.cut(vert_hole).cut(entry_cone)

    return block.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_coupon_tongue(**overrides) -> cq.Workplane:
    """Build the mating 25-deg cradle dovetail tongue stub with finger grip on Z = 0."""
    dt_open_h = overrides.get("dt_open_h", params.CRADLE_DOVETAIL_OPEN_H)
    dt_depth = overrides.get("dt_depth", params.CRADLE_DOVETAIL_DEPTH)
    dt_w = overrides.get("dt_w", params.CRADLE_DOVETAIL_W)
    wedge_deg = overrides.get("wedge_deg", params.CRADLE_DOVETAIL_ANGLE_DEG)
    clr = overrides.get("clr", params.DOVETAIL_CLEARANCE)

    alpha = math.radians(wedge_deg)
    y_tip = -(dt_depth - clr)
    z_neck_top = dt_open_h - clr - clr / math.cos(alpha)
    z_tip_top = z_neck_top + (-y_tip) * math.tan(alpha)
    tongue_w = dt_w - 2.0 * clr

    handle = (
        cq.Workplane("YZ")
        .moveTo(y_tip, 0.0)
        .lineTo(22.0, 0.0)
        .lineTo(22.0, params.FORK_ARM_THICK)
        .lineTo(10.0, params.FORK_ARM_THICK)
        .lineTo(1.5, z_neck_top)
        .lineTo(0.0, z_neck_top)
        .lineTo(y_tip, z_tip_top)
        .close()
        .extrude(tongue_w)
        .translate((-0.5 * tongue_w, 0.0, 0.0))
    )
    return handle.faces("<Z").edges().chamfer(params.BED_CHAMFER)
