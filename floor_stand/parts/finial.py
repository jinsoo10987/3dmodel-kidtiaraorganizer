"""Detachable Concept C crown-with-heart-cutout top finial sitting flat on Z = 0.

Mounts onto the twin top wooden dowels (`X = +/-14.0 mm`) of either `spine_lower_4`
or any stacked `spine_ext_2` extension module.
"""

from __future__ import annotations

import cadquery as cq

import params
from parts.spine import cut_horizontal_teardrop_dowel


def _make_heart_cutter(cx: float, cy: float, w: float, h: float, thick: float) -> cq.Workplane:
    """Build a smooth parametric heart through-cutout prism extruded through Z."""
    hw = 0.5 * w
    y_bot = cy - 0.52 * h
    y_mid = cy + 0.08 * h
    y_cleft = cy + 0.22 * h
    y_top = cy + 0.48 * h

    heart = (
        cq.Workplane("XY")
        .moveTo(cx, y_bot)
        .lineTo(cx + hw, y_mid)
        .threePointArc((cx + 0.52 * hw, y_top), (cx, y_cleft))
        .threePointArc((cx - 0.52 * hw, y_top), (cx - hw, y_mid))
        .close()
        .extrude(thick)
        .translate((0.0, 0.0, -1.0))
    )
    return heart.edges("|Z").fillet(1.4)


def make_crown_finial(**overrides) -> cq.Workplane:
    """Build the 5-point princess crown finial with center heart cutout flat on Z = 0."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    collar_h = overrides.get("collar_h", params.FINIAL_COLLAR_H)
    pearl_r = overrides.get("pearl_r", params.FINIAL_PEARL_R)
    trim_relief = overrides.get("trim_relief", params.FINIAL_TRIM_RELIEF)

    dowel_dia = overrides.get("dowel_dia", params.DOWEL_DIA)
    dowel_clr = overrides.get("dowel_clr", params.DOWEL_CLEARANCE)
    dowel_depth = overrides.get("dowel_depth", params.DOWEL_HOLE_DEPTH)
    dowel_span = overrides.get("dowel_span", params.DOWEL_PAIR_SPAN_X)

    hw = 0.5 * spine_w  # 26.0 mm

    # 1. Flared 5-point princess crown body above the 52 mm base collar
    peaks = [
        (-48.0, 58.0),
        (-23.0, 72.0),
        (0.0, 80.0),
        (23.0, 72.0),
        (48.0, 58.0),
    ]
    pts = [
        (-hw, 0.0),
        (hw, 0.0),
        (hw, collar_h),
        (48.0, 58.0),
        (30.0, 44.0),
        (23.0, 72.0),
        (11.0, 53.0),
        (0.0, 80.0),
        (-11.0, 53.0),
        (-23.0, 72.0),
        (-30.0, 44.0),
        (-48.0, 58.0),
        (-hw, collar_h),
    ]
    crown = cq.Workplane("XY").polyline(pts).close().extrude(spine_thick)

    # 2. Union smooth child-safe pearl tips on all 5 crown peaks
    for px, py in peaks:
        pearl = (
            cq.Workplane("XY")
            .circle(pearl_r)
            .extrude(spine_thick)
            .translate((px, py, 0.0))
        )
        crown = crown.union(pearl)

    # Round concave crown valleys & neck transitions cleanly
    crown = crown.edges("|Z").fillet(2.0)

    # 3. Subtle raised front headband trim bar strictly inside collar width (0 deg overhang)
    trim = (
        cq.Workplane("XY")
        .rect(spine_w - 4.0, 5.0)
        .extrude(trim_relief)
        .edges("|Z")
        .fillet(2.0)
        .translate((0.0, collar_h + 2.5, spine_thick))
    )
    crown = crown.union(trim)

    # 4. Signature center heart through-cutout + twin circular side jewel cutouts
    heart_cut = _make_heart_cutter(cx=0.0, cy=41.5, w=26.0, h=23.0, thick=spine_thick + trim_relief + 4.0)
    crown = crown.cut(heart_cut)

    for jx in (-27.0, 27.0):
        jewel = (
            cq.Workplane("XY")
            .circle(3.8)
            .extrude(spine_thick + trim_relief + 4.0)
            .translate((jx, 39.0, -1.0))
        )
        crown = crown.cut(jewel)

    # 5. Cut twin 20 mm horizontal teardrop dowel bores into bottom butt face (Y=0)
    for dx in (-0.5 * dowel_span, 0.5 * dowel_span):
        crown = cut_horizontal_teardrop_dowel(
            crown,
            x0=dx,
            y_start=-1.0,
            depth=dowel_depth + 1.0,
            dowel_dia=dowel_dia,
            clr=dowel_clr,
            z0=0.5 * spine_thick,
        )

    return crown.faces("<Z").edges().chamfer(params.BED_CHAMFER)
