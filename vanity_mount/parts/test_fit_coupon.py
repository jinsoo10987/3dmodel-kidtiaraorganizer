"""Quick test-fit coupon parts for verifying H2D PLA Basic Pink dovetail tolerances.

Both parts sit completely flat on a single continuous Z = 0 bed face with zero
floating regions and <= 45-deg overhangs.
"""

from __future__ import annotations

import math
import cadquery as cq

import params
from parts.spine import _cut_tilted_half_dovetail_slot


def make_coupon_block(**overrides) -> cq.Workplane:
    """Build a compact 1-slot half-dovetail receiver block sitting flat on Z=0."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    dt_open = overrides.get("dt_open", params.CRADLE_DOVETAIL_W)
    dt_depth = overrides.get("dt_depth", params.CRADLE_DOVETAIL_DEPTH)
    dt_len = overrides.get("dt_len", params.CRADLE_DOVETAIL_LEN)

    block_h = 40.0
    block = (
        cq.Workplane("XY")
        .rect(spine_w, block_h)
        .extrude(spine_thick)
        .edges("|Z")
        .fillet(params.SPINE_EDGE_R)
    )
    block = _cut_tilted_half_dovetail_slot(
        block,
        cx=0.0,
        cy=0.0,
        spine_w=spine_w,
        spine_thick=spine_thick,
        tilt_deg=0.0,
        open_w=dt_open,
        depth=dt_depth,
        engage_len=dt_len,
    )
    return block.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_coupon_tongue(**overrides) -> cq.Workplane:
    """Build a compact mating flat-bottom half-dovetail tongue stub with finger grip."""
    dt_open = overrides.get("dt_open", params.CRADLE_DOVETAIL_W)
    dt_depth = overrides.get("dt_depth", params.CRADLE_DOVETAIL_DEPTH)
    dt_len = overrides.get("dt_len", params.CRADLE_DOVETAIL_LEN)
    clr = overrides.get("clr", params.DOVETAIL_CLEARANCE)

    z_off = clr * math.sqrt(2.0)
    y_tip = -(dt_depth - clr)
    z_neck_top = dt_open - clr - z_off
    z_tip_top = z_neck_top - y_tip
    tongue_len = dt_len - clr

    # Single unified profile sitting continuously on Z=0 from y_tip to Y=20
    handle = (
        cq.Workplane("YZ")
        .moveTo(y_tip, 0.0)
        .lineTo(20.0, 0.0)
        .lineTo(20.0, params.CRADLE_PLATE_THICK)
        .lineTo(10.0, params.CRADLE_PLATE_THICK)
        .lineTo(2.0, z_neck_top)
        .lineTo(0.0, z_neck_top)
        .lineTo(y_tip, z_tip_top)
        .close()
        .extrude(tongue_len)
        .translate((-0.5 * tongue_len, 0.0, 0.0))
    )
    return handle.faces("<Z").edges().chamfer(params.BED_CHAMFER)
