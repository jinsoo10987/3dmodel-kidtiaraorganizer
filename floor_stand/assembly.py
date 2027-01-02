"""Assembled 3D model of the Gen 2 Self-Standing Expandable Kids' Tiara Organizer.

World coordinate frame:
- Z = 0: Floor / bedroom carpet plane (`+Z` upward).
- X = 0: Left-right symmetry plane (`-X` left, `+X` right).
- Y: Front-to-back (`-Y` = FRONT toward child; `+Y` = REAR toward spine/wall).

Supports modular `4`, `6` (default), and `8` slot builds (`ext_count = 0, 1, 2`)
joined with twin internal fluted wooden furniture dowels (`Ø6.0 x 50.0 mm` at the
base joint and `Ø6.0 x 30.0 mm` at upper seams) and weighted by the calipered
`76.39 x 53.13 x 4.52 mm` steel monitor-arm grommet plate nested inside the base vault.
"""

from __future__ import annotations

import math
import cadquery as cq

import params
from parts.base import make_scalloped_base, make_shield_prism, make_weight_cover
from parts.cradle import make_tiara_fork_cradle
from parts.finial import make_crown_finial
from parts.spine import make_spine_ext, make_spine_lower


def slot_z_positions(ext_count: int = 1) -> list[float]:
    """Return world-frame Z centers for all active slots (4 + 2 * ext_count)."""
    total_slots = params.STARTER_SLOTS + ext_count * params.EXT_SLOTS
    return [params.SLOT_1_Z + i * params.SLOT_PITCH_Z for i in range(total_slots)]


def seam_z_positions(ext_count: int = 1) -> list[float]:
    """Return world-frame Z coordinates of all horizontal dowel butt seams."""
    seams = [params.BASE_PEDESTAL_TOP_Z]  # Z = 58.0 (base <-> spine_lower_4)
    lower_len = (
        (params.SLOT_1_Z - params.BASE_PEDESTAL_TOP_Z)
        + (params.STARTER_SLOTS - 1) * params.SLOT_PITCH_Z
        + params.SPINE_SEAM_OFFSET_Z
    )  # 250.0 mm
    top_z = params.BASE_PEDESTAL_TOP_Z + lower_len  # 308.0 mm
    seams.append(top_z)
    ext_len = params.EXT_SLOTS * params.SLOT_PITCH_Z  # 120.0 mm
    for _ in range(ext_count):
        top_z += ext_len
        seams.append(top_z)
    return seams


def _place_spine(wp: cq.Workplane, z_bottom: float) -> cq.Workplane:
    """Rigidly transform a flat-printed spine/finial (Z=0 back) onto world Z=z_bottom."""
    return (
        wp.rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), 90.0)
        .translate((0.0, params.SPINE_FRONT_Y + params.SPINE_THICK, z_bottom))
    )


def place_cradle(cradle_wp: cq.Workplane, slot_z: float) -> cq.Workplane:
    """Rigidly transform a flat-printed tiara_fork_cradle into the front spine slot at `slot_z`."""
    return (
        cradle_wp.translate((0.0, 0.0, params.DOVETAIL_CLEARANCE))
        .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 180.0)
        .rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), params.SLOT_TILT_DEG)
        .translate((0.0, params.SPINE_FRONT_Y, slot_z))
    )


def make_dowel_reference(
    dowel_dia: float = params.DOWEL_DIA,
    dowel_len: float = params.DOWEL_LEN,
) -> cq.Workplane:
    """Build a non-exported vertical fluted-dowel reference cylinder centered at Z=0."""
    return (
        cq.Workplane("XY")
        .circle(0.5 * dowel_dia)
        .extrude(dowel_len)
        .translate((0.0, 0.0, -0.5 * dowel_len))
    )


def make_monitor_plate_reference(
    thick: float = params.MONITOR_PLATE_THICK,
) -> cq.Workplane:
    """Build a non-exported reference solid of the calipered 76.39 x 53.13 x 4.52 mm steel monitor plate."""
    plate = make_shield_prism(
        params.MONITOR_PLATE_W,
        params.MONITOR_PLATE_D,
        thick,
        corner_r=5.0,
    )
    # Center square carriage-bolt hole (+1.9 mm toward wide top arch)
    sq_cut = (
        cq.Workplane("XY")
        .rect(params.MONITOR_PLATE_SQ_HOLE, params.MONITOR_PLATE_SQ_HOLE)
        .extrude(thick + 2.0)
        .translate((0.0, params.MONITOR_PLATE_SQ_OFFSET_Y, -1.0))
    )
    plate = plate.cut(sq_cut)

    # Three Ø8.2 mm outer mounting holes (scaled to calipered 76.39 x 53.13 mm footprint)
    hd = 0.5 * params.MONITOR_PLATE_D
    for hx, hy in (
        (-27.1, hd - 13.2),
        (27.1, hd - 13.2),
        (0.0, hd - 45.7),
    ):
        hcut = (
            cq.Workplane("XY")
            .circle(4.1)
            .extrude(thick + 2.0)
            .translate((hx, hy, -1.0))
        )
        plate = plate.cut(hcut)

    return plate.translate(
        (0.0, params.WEIGHT_POCKET_CENTER_Y, params.BASE_FLOOR_THICK + 0.1)
    )


def make_tiara_envelope(
    slot_z: float,
    outer_w: float = params.TIARA_MAX_OUTER_W,
    depth: float = params.TIARA_STD_DEPTH,
    crest_h: float = params.TIARA_STD_CREST_H,
) -> cq.Workplane:
    """Build a representative U-shaped kids' tiara envelope seated on a twin-prong cradle."""
    r_outer = 0.5 * outer_w
    r_inner = r_outer - params.TIARA_BAND_THICK_MAX
    tail = max(12.0, depth - r_outer)
    # Position front curved headband arch behind the front retention hooks (Y_c ~ 82 mm)
    # so the curved side arms rest across X = +/-48..60 mm while open rear tips straddle the 52 mm spine.
    front_apex_y = params.FORK_FORWARD_REACH - 14.0  # 82.0 mm (just behind hook post at Y=90)
    cy = front_apex_y - r_outer                       # arch center Y_c

    band = (
        cq.Workplane("XY")
        .moveTo(-r_outer, cy - tail)
        .lineTo(-r_outer, cy)
        .threePointArc((0.0, cy + r_outer), (r_outer, cy))
        .lineTo(r_outer, cy - tail)
        .lineTo(r_inner, cy - tail)
        .lineTo(r_inner, cy)
        .threePointArc((0.0, cy + r_inner), (-r_inner, cy))
        .lineTo(-r_inner, cy - tail)
        .close()
        .extrude(params.TIARA_BAND_HEIGHT_MAX)
        .translate((0.0, 0.0, params.FORK_ARM_THICK + 0.2))
    )

    ang = math.radians(35.0)
    ca, sa = math.cos(ang), math.sin(ang)
    crest = (
        cq.Workplane("XY")
        .moveTo(-r_outer * sa, cy + r_outer * ca)
        .threePointArc((0.0, cy + r_outer), (r_outer * sa, cy + r_outer * ca))
        .lineTo(r_inner * sa, cy + r_inner * ca)
        .threePointArc((0.0, cy + r_inner), (-r_inner * sa, cy + r_inner * ca))
        .close()
        .extrude(crest_h)
        .translate((0.0, 0.0, params.FORK_ARM_THICK + 0.2))
    )
    return place_cradle(band.union(crest), slot_z)


def make_vanity_scale_reference() -> dict[str, cq.Workplane]:
    """Build simplified left-side vanity silhouette beside the floor stand for visual scale."""
    vanity_x0 = 0.5 * params.BASE_OUTER_W + 45.0  # placed neatly to the right (+X) of floor stand
    vanity_w = 240.0
    depth = params.VANITY_SIDE_DEPTH
    top_z = params.VANITY_CARPET_DROP

    upper_box = (
        cq.Workplane("XY")
        .rect(vanity_w, depth)
        .extrude(params.VANITY_UPPER_BOX_H)
        .translate((vanity_x0 + 0.5 * vanity_w, 0.0, top_z - params.VANITY_UPPER_BOX_H))
    )
    leg_h = top_z - params.VANITY_UPPER_BOX_H
    front_leg = (
        cq.Workplane("XY")
        .rect(34.0, 34.0)
        .extrude(leg_h)
        .translate((vanity_x0 + 17.0, -0.5 * depth + 17.0, 0.0))
    )
    rear_leg = (
        cq.Workplane("XY")
        .rect(34.0, 34.0)
        .extrude(leg_h)
        .translate((vanity_x0 + 17.0, 0.5 * depth - 17.0, 0.0))
    )
    carpet = (
        cq.Workplane("XY")
        .rect(720.0, 460.0)
        .extrude(6.0)
        .translate((110.0, 0.0, -6.0))
    )
    return {
        "vanity_upper_box": upper_box,
        "vanity_front_leg": front_leg,
        "vanity_rear_leg": rear_leg,
        "carpet": carpet,
    }


def make_assembly(
    ext_count: int = 1,
    include_hardware: bool = False,
    include_tiaras: bool = False,
    include_vanity: bool = False,
) -> dict[str, cq.Workplane]:
    """Assemble the complete modular floor-standing tiara organizer on Z = 0."""
    parts: dict[str, cq.Workplane] = {}

    # 1. Scalloped catch-all floor base + locked flush weight cover
    parts["scalloped_base"] = make_scalloped_base()
    cover_z = params.BASE_FLOOR_THICK + params.WEIGHT_POCKET_CLEAR_H  # 22.2 mm
    parts["weight_cover"] = make_weight_cover().translate(
        (0.0, params.WEIGHT_POCKET_CENTER_Y, cover_z)
    )

    # 2. Modular dowel-joined vertical spine stack (4 + 2*ext_count slots) + crown finial
    seams = seam_z_positions(ext_count=ext_count)
    parts["spine_lower_4"] = _place_spine(make_spine_lower(), seams[0])

    ext_proto = make_spine_ext()
    for idx in range(ext_count):
        parts[f"spine_ext_{idx + 1}"] = _place_spine(ext_proto, seams[1 + idx])

    parts["crown_finial"] = _place_spine(make_crown_finial(), seams[-1])

    # 3. Low-filament twin-prong fork cradles
    cradle_proto = make_tiara_fork_cradle()
    zs = slot_z_positions(ext_count=ext_count)
    for idx, sz in enumerate(zs, start=1):
        parts[f"cradle_{idx}"] = place_cradle(cradle_proto, sz)
        if include_tiaras:
            # Place tallest tiara (115 mm) in highest slot; 80 mm standard tiaras below
            crest = params.TIARA_MAX_CREST_H if idx == len(zs) else params.TIARA_STD_CREST_H
            parts[f"tiara_env_{idx}"] = make_tiara_envelope(sz, crest_h=crest)

    # 4. Non-exported hardware references (steel monitor arm plate + twin wooden dowels)
    if include_hardware:
        parts["monitor_plate_ref"] = make_monitor_plate_reference()
        base_dowel_proto = make_dowel_reference(dowel_len=params.DOWEL_BASE_LEN)
        upper_dowel_proto = make_dowel_reference(dowel_len=params.DOWEL_LEN)
        d_idx = 1
        for seam_idx, seam_z in enumerate(seams):
            dowel_proto = base_dowel_proto if seam_idx == 0 else upper_dowel_proto
            for dx in (-0.5 * params.DOWEL_PAIR_SPAN_X, 0.5 * params.DOWEL_PAIR_SPAN_X):
                parts[f"wood_dowel_{d_idx}"] = dowel_proto.translate(
                    (dx, params.SPINE_CENTER_Y, seam_z)
                )
                d_idx += 1

    if include_vanity:
        parts.update(make_vanity_scale_reference())

    return parts


if __name__ == "__main__":
    import sys
    from ocp_vscode import show

    arg = sys.argv[1] if len(sys.argv) > 1 else "6"
    ext_map = {"4": 0, "6": 1, "8": 2}
    ext_count = ext_map.get(arg, 1)

    assy = make_assembly(
        ext_count=ext_count,
        include_hardware=True,
        include_tiaras=True,
        include_vanity=True,
    )
    objs, names, colors, alphas = [], [], [], []
    for k, wp in assy.items():
        objs.append(wp)
        names.append(k)
        if k.startswith("vanity") or k == "carpet":
            colors.append("#d8cfd0")
            alphas.append(0.30)
        elif k.startswith("tiara_env"):
            colors.append("#6ec6ff")
            alphas.append(0.45)
        elif k == "monitor_plate_ref":
            colors.append("#8a929a")
            alphas.append(1.0)
        elif k.startswith("wood_dowel"):
            colors.append("#c89d6c")
            alphas.append(1.0)
        elif k == "weight_cover":
            colors.append("#f4a6b8")
            alphas.append(0.65)  # semi-transparent in preview so monitor plate nest is visible
        else:
            colors.append(params.PLA_BASIC_PINK_HEX)
            alphas.append(1.0)
    show(*objs, names=names, colors=colors, alphas=alphas)
