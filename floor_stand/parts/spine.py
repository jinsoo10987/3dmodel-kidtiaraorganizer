"""Modular wooden-dowel spine segments (4-slot starter + stackable 2-slot extension).

Print orientation (flat on smooth rear face at Z = 0):
- X_print = +X_world (left-to-right across 52 mm spine width)
- Y_print = +Z_world (bottom-to-top along tower height)
- Z_print = -Y_world (Z=0 is rear face on bed; Z=SPINE_THICK is front face facing UP)

Rigid placement to world frame: rotate +90 deg around X, then translate
`(0, SPINE_FRONT_Y + SPINE_THICK, z_bottom_world)`.
"""

from __future__ import annotations

import math
import cadquery as cq

import params


def cut_horizontal_teardrop_dowel(
    wp: cq.Workplane,
    x0: float,
    y_start: float,
    depth: float,
    dowel_dia: float = params.DOWEL_DIA,
    clr: float = params.DOWEL_CLEARANCE,
    z0: float = 0.5 * params.SPINE_THICK,
) -> cq.Workplane:
    """Cut a self-supporting 270-deg circle + 45-deg roof teardrop bore along +Y_print.

    Cuts across Y in `[y_start, y_start + depth]`. Every bore triangle normal satisfies
    `nz >= -0.7071` (<= 45 deg overhang) while capturing 270 deg of the cylindrical dowel.
    """
    r = 0.5 * (dowel_dia + clr)
    s = r / math.sqrt(2.0)
    peak_z = z0 + r * math.sqrt(2.0)

    # Note: Workplane("XZ") normal is (0, -1, 0), so extrude(-depth) goes from Y=0 to Y=+depth.
    bore = (
        cq.Workplane("XZ")
        .moveTo(x0 + s, z0 + s)
        .threePointArc((x0, z0 - r), (x0 - s, z0 + s))
        .lineTo(x0, peak_z)
        .close()
        .extrude(-depth)
        .translate((0.0, y_start, 0.0))
    )
    return wp.cut(bore)


def cut_front_cradle_slot(
    wp: cq.Workplane,
    slot_y_s: float,
    spine_w: float = params.SPINE_W,
    spine_thick: float = params.SPINE_THICK,
    tilt_deg: float = params.SLOT_TILT_DEG,
    open_h: float = params.CRADLE_DOVETAIL_OPEN_H,
    depth: float = params.CRADLE_DOVETAIL_DEPTH,
    wedge_deg: float = params.CRADLE_DOVETAIL_ANGLE_DEG,
    engage_w: float = params.CRADLE_DOVETAIL_W,
) -> cq.Workplane:
    """Cut a stopped horizontal angle-compensated front cradle dovetail slot.

    The cutter profile is defined in cradle print coords `(X_c, Y_c, Z_c)` and mapped
    into spine print coords using the exact inverse rigid transform of `place_cradle`:
    `rotate Z 180 deg` then `rotate X (tilt_deg - 90 deg)` then translate `(0, slot_y_s, spine_thick)`.
    Because `wedge_deg + tilt_deg == 45.0 deg`, the upper undercut wall prints at exact 45 deg.
    """
    alpha = math.radians(wedge_deg)
    y_tip = -depth
    y_open = 10.0
    z_tip_top = open_h + depth * math.tan(alpha)

    # Open on +X_s (= -X_c <= +26+4), stopped inside at X_s = -0.5*engage_w (X_c = +0.5*engage_w)
    x_c_min = -(0.5 * spine_w + 4.0)
    x_c_max = 0.5 * engage_w
    cutter_len = x_c_max - x_c_min

    cutter = (
        cq.Workplane("YZ")
        .moveTo(y_tip, 0.0)
        .lineTo(y_open, 0.0)
        .lineTo(y_open, open_h)
        .lineTo(0.0, open_h)
        .lineTo(y_tip, z_tip_top)
        .close()
        .extrude(cutter_len)
        .translate((x_c_min, 0.0, 0.0))
        .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 180.0)
        .rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), tilt_deg - 90.0)
        .translate((0.0, slot_y_s, spine_thick))
    )
    return wp.cut(cutter)


def _rounded_spine_blank(w: float, length: float, thick: float, r: float) -> cq.Workplane:
    """Build a spine rectangular prism from Y=0..length, Z=0..thick with rounded vertical sides."""
    body = (
        cq.Workplane("XY")
        .rect(w, length)
        .extrude(thick)
        .translate((0.0, 0.5 * length, 0.0))
    )
    # Round long left/right front vertical edges only (keep bottom/top butt faces flat and full-width!)
    # Use small edge fillets on the two Y-running top front edges (|Y and >Z) so butt joints stay crisp
    return body.edges("|Y and >Z").fillet(min(r, 2.5))


def make_spine_lower(**overrides) -> cq.Workplane:
    """Build the 4-slot starter floor spine (Z_world = 58..308 mm) sitting flat on Z=0."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    num_slots = overrides.get("num_slots", params.STARTER_SLOTS)
    pitch_z = overrides.get("pitch_z", params.SLOT_PITCH_Z)
    slot_1_y = overrides.get("slot_1_y", params.SLOT_1_Z - params.BASE_PEDESTAL_TOP_Z)  # 40.0 mm
    seam_off = overrides.get("seam_off", params.SPINE_SEAM_OFFSET_Z)                   # 30.0 mm

    dowel_dia = overrides.get("dowel_dia", params.DOWEL_DIA)
    dowel_clr = overrides.get("dowel_clr", params.DOWEL_CLEARANCE)
    base_dowel_depth = overrides.get("base_dowel_depth", params.DOWEL_BASE_HOLE_DEPTH)
    dowel_depth = overrides.get("dowel_depth", params.DOWEL_HOLE_DEPTH)
    dowel_span = overrides.get("dowel_span", params.DOWEL_PAIR_SPAN_X)

    spine_len = slot_1_y + (num_slots - 1) * pitch_z + seam_off  # 40 + 180 + 30 = 250.0 mm
    spine = _rounded_spine_blank(spine_w, spine_len, spine_thick, params.SPINE_EDGE_R)

    for i in range(num_slots):
        sy = slot_1_y + i * pitch_z
        spine = cut_front_cradle_slot(spine, slot_y_s=sy, spine_w=spine_w, spine_thick=spine_thick)

    for dx in (-0.5 * dowel_span, 0.5 * dowel_span):
        # Bottom dowel bores (Y in [-1.0, base_dowel_depth], 26 mm for 50 mm base dowels)
        spine = cut_horizontal_teardrop_dowel(
            spine,
            x0=dx,
            y_start=-1.0,
            depth=base_dowel_depth + 1.0,
            dowel_dia=dowel_dia,
            clr=dowel_clr,
            z0=0.5 * spine_thick,
        )
        # Top dowel bores (Y in [spine_len - dowel_depth, spine_len + 1.0], 16 mm for 30 mm upper dowels)
        spine = cut_horizontal_teardrop_dowel(
            spine,
            x0=dx,
            y_start=spine_len - dowel_depth,
            depth=dowel_depth + 1.0,
            dowel_dia=dowel_dia,
            clr=dowel_clr,
            z0=0.5 * spine_thick,
        )

    return spine.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_spine_ext(num_slots: int = params.EXT_SLOTS, **overrides) -> cq.Workplane:
    """Build a stackable 2-slot middle spine extension sitting flat on Z=0."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    pitch_z = overrides.get("pitch_z", params.SLOT_PITCH_Z)
    seam_off = overrides.get("seam_off", params.SPINE_SEAM_OFFSET_Z)  # 30.0 mm

    dowel_dia = overrides.get("dowel_dia", params.DOWEL_DIA)
    dowel_clr = overrides.get("dowel_clr", params.DOWEL_CLEARANCE)
    dowel_depth = overrides.get("dowel_depth", params.DOWEL_HOLE_DEPTH)
    dowel_span = overrides.get("dowel_span", params.DOWEL_PAIR_SPAN_X)

    spine_len = num_slots * pitch_z  # 2 * 60 = 120.0 mm exact
    ext = _rounded_spine_blank(spine_w, spine_len, spine_thick, params.SPINE_EDGE_R)

    for i in range(num_slots):
        sy = seam_off + i * pitch_z  # 30.0, 90.0 mm -> unbroken 60.0 mm pitch across seams
        ext = cut_front_cradle_slot(ext, slot_y_s=sy, spine_w=spine_w, spine_thick=spine_thick)

    for dx in (-0.5 * dowel_span, 0.5 * dowel_span):
        ext = cut_horizontal_teardrop_dowel(
            ext, x0=dx, y_start=-1.0, depth=dowel_depth + 1.0, dowel_dia=dowel_dia, clr=dowel_clr, z0=0.5 * spine_thick
        )
        ext = cut_horizontal_teardrop_dowel(
            ext,
            x0=dx,
            y_start=spine_len - dowel_depth,
            depth=dowel_depth + 1.0,
            dowel_dia=dowel_dia,
            clr=dowel_clr,
            z0=0.5 * spine_thick,
        )

    return ext.faces("<Z").edges().chamfer(params.BED_CHAMFER)
