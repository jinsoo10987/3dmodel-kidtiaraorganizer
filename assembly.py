"""Mounted 3D assembly of the Kids' Tiara Organizer on the Vanity Left Side Panel.

Vanity coordinate frame (facing the vanity mirror from the front):
- X: left-to-right across the vanity (`X = 0` = left side panel outer face;
  `+X` = right into vanity body; `-X` = outward to the left into the room).
- Y: front-to-back (`Y = 0` = center of left side panel; `-Y` = FRONT toward child;
  `+Y` = REAR toward back wall).
- Z: vertical up (`Z = 0` = tabletop top surface; `-Z` = downward toward carpet).

All printed parts are placed from their flat `Z=0` print orientation using pure rigid
rotations (`det = +1`) and translations.
"""

from __future__ import annotations

import math
import cadquery as cq

import params
from parts.spine import (
    make_spine_base,
    make_spine_ext,
    make_lock_pin,
    make_standoff_pad,
)
from parts.tiara_cradle import make_tiara_cradle


def slot_z_positions(ext_slots: int = params.EXT_SLOTS) -> list[float]:
    """Return vanity-frame Z centers for all active slots (base + optional extension)."""
    zs = [params.SLOT_1_Z - i * params.SLOT_PITCH_Z for i in range(params.BASE_SLOTS)]
    if ext_slots > 0:
        last_base_z = zs[-1]
        joint_seam_z = last_base_z - params.COUPLER_TOP_MARGIN - params.COUPLER_H
        first_ext_z = joint_seam_z - params.COUPLER_BOT_MARGIN
        for j in range(ext_slots):
            zs.append(first_ext_z - j * params.SLOT_PITCH_Z)
    return zs


def place_cradle(cradle_wp: cq.Workplane, slot_z: float) -> cq.Workplane:
    """Rigidly transform a flat-printed tiara_cradle onto the left-side spine at `slot_z`."""
    # Spine slot bottom wall sits at +0.5*CRADLE_DOVETAIL_W below slot center;
    # shift cradle Z=0 up by (0.5*CRADLE_DOVETAIL_W - clr) to seat cleanly inside slot.
    z_shift = 0.5 * params.CRADLE_DOVETAIL_W - params.DOVETAIL_CLEARANCE
    return (
        cradle_wp.translate((0.0, 0.0, -z_shift))
        .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 90.0)
        .rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), params.SLOT_TILT_DEG)
        .translate((-params.SPINE_THICK, 0.0, slot_z))
    )


def make_vanity_reference() -> dict[str, cq.Workplane]:
    """Build non-exported reference geometry for the Member's Mark vanity left half."""
    depth = params.VANITY_SIDE_DEPTH
    vanity_w_preview = 260.0  # partial vanity width (+X) showing front drawer side clearly

    # Upper flush side box (tabletop + apron, left face at X=0, front at Y=-depth/2)
    upper_box = (
        cq.Workplane("XY")
        .rect(vanity_w_preview, depth)
        .extrude(params.VANITY_UPPER_BOX_H)
        .translate((0.5 * vanity_w_preview, 0.0, -params.VANITY_UPPER_BOX_H))
    )
    # Front drawer face outline on -Y face so front direction is unmistakable
    drawer_face = (
        cq.Workplane("XY")
        .rect(vanity_w_preview - 44.0, 6.0)
        .extrude(params.VANITY_APRON_H - 16.0)
        .translate((0.5 * vanity_w_preview + 10.0, -0.5 * depth - 3.0, -params.VANITY_UPPER_BOX_H + 8.0))
    )
    # Inset lower side rail between left legs (recessed +X = +27 mm inward)
    lower_rail = (
        cq.Workplane("XY")
        .rect(20.0, params.VANITY_LEG_CLEAR_SPAN)
        .extrude(params.VANITY_LOWER_RAIL_H)
        .translate((
            params.VANITY_LOWER_RAIL_SETBACK + 10.0,
            0.0,
            -params.VANITY_UPPER_BOX_H - params.VANITY_LOWER_RAIL_H,
        ))
    )
    # Front-left (-Y) and rear-left (+Y) corner legs
    leg_len = params.VANITY_CARPET_DROP - params.VANITY_UPPER_BOX_H
    leg_d = 0.5 * (depth - params.VANITY_LEG_CLEAR_SPAN)
    front_leg = (
        cq.Workplane("XY")
        .rect(34.0, leg_d)
        .extrude(leg_len)
        .translate((17.0, -0.5 * params.VANITY_LEG_CLEAR_SPAN - 0.5 * leg_d, -params.VANITY_CARPET_DROP))
    )
    rear_leg = (
        cq.Workplane("XY")
        .rect(34.0, leg_d)
        .extrude(leg_len)
        .translate((17.0, 0.5 * params.VANITY_LEG_CLEAR_SPAN + 0.5 * leg_d, -params.VANITY_CARPET_DROP))
    )
    carpet = (
        cq.Workplane("XY")
        .rect(480.0, depth + 160.0)
        .extrude(6.0)
        .translate((20.0, 0.0, -params.VANITY_CARPET_DROP - 6.0))
    )
    rear_wall = (
        cq.Workplane("XY")
        .rect(500.0, 12.0)
        .extrude(params.VANITY_CARPET_DROP + 100.0)
        .translate((10.0, 0.5 * depth + params.VANITY_REAR_WALL_GAP + 6.0, -params.VANITY_CARPET_DROP))
    )
    return {
        "vanity_upper_box": upper_box,
        "vanity_drawer_face": drawer_face,
        "vanity_lower_rail": lower_rail,
        "vanity_front_leg": front_leg,
        "vanity_rear_leg": rear_leg,
        "carpet": carpet,
        "rear_wall": rear_wall,
    }


def make_tiara_envelope(
    slot_z: float,
    outer_w: float = params.TIARA_MAX_OUTER_W,
    depth: float = params.TIARA_STD_DEPTH,
    crest_h: float = params.TIARA_STD_CREST_H,
) -> cq.Workplane:
    """Build a representative tiara bounding envelope seated on a cradle at `slot_z`."""
    r_outer = 0.5 * outer_w
    r_inner = r_outer - params.TIARA_BAND_THICK_MAX
    tail = max(10.0, depth - r_outer)
    cx = -params.CRADLE_CENTER_X - 0.5 * (depth - params.TIARA_STD_DEPTH)
    cy = params.CRADLE_CENTER_Y

    band = (
        cq.Workplane("XY")
        .moveTo(cx + tail, cy - r_outer)
        .lineTo(cx, cy - r_outer)
        .threePointArc((cx - r_outer, cy), (cx, cy + r_outer))
        .lineTo(cx + tail, cy + r_outer)
        .lineTo(cx + tail, cy + r_inner)
        .lineTo(cx, cy + r_inner)
        .threePointArc((cx - r_inner, cy), (cx, cy - r_inner))
        .lineTo(cx + tail, cy - r_inner)
        .close()
        .extrude(params.TIARA_BAND_HEIGHT_MAX)
        .translate((0.0, 0.0, params.CRADLE_PLATE_THICK))
    )
    ang = math.radians(35.0)
    ca, sa = math.cos(ang), math.sin(ang)
    crest = (
        cq.Workplane("XY")
        .moveTo(cx - r_outer * ca, cy - r_outer * sa)
        .threePointArc((cx - r_outer, cy), (cx - r_outer * ca, cy + r_outer * sa))
        .lineTo(cx - r_inner * ca, cy + r_inner * sa)
        .threePointArc((cx - r_inner, cy), (cx - r_inner * ca, cy - r_inner * sa))
        .close()
        .extrude(crest_h)
        .translate((0.0, 0.0, params.CRADLE_PLATE_THICK))
    )
    return place_cradle(band.union(crest), slot_z)


def _place_spine(wp: cq.Workplane) -> cq.Workplane:
    """Rigidly transform spine_base / spine_ext onto the left side panel (X=0, outward -X)."""
    return (
        wp.rotate((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), -90.0)
        .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 90.0)
    )


def make_assembly(
    ext_slots: int = params.EXT_SLOTS,
    include_tiaras: bool = False,
    include_vanity: bool = False,
) -> dict[str, cq.Workplane]:
    """Assemble the complete modular tiara organizer on the vanity left side panel."""
    parts: dict[str, cq.Workplane] = {}

    parts["spine_base"] = _place_spine(make_spine_base())
    parts["standoff_pad"] = _place_spine(make_standoff_pad()).translate(
        (params.VANITY_LOWER_RAIL_SETBACK, 0.0, params.STANDOFF_Z_CENTER)
    )

    if ext_slots > 0:
        parts["spine_ext"] = _place_spine(make_spine_ext(num_slots=ext_slots))
        last_base_y = -params.SLOT_1_Z + (params.BASE_SLOTS - 1) * params.SLOT_PITCH_Z
        joint_seam_y = last_base_y + params.COUPLER_TOP_MARGIN + params.COUPLER_H
        pin_y = joint_seam_y - 0.5 * params.COUPLER_H
        pin_z = 0.5 * params.SPINE_THICK - params.COUPLER_PIN_W
        # Place pentagon pin inside the X_p bore (shaft pointing frontward -X_p from rear +X_p)
        pin_local = (
            make_lock_pin()
            .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), 180.0)
            .translate((0.5 * params.SPINE_W + 0.1, pin_y, pin_z))
        )
        parts["lock_pin"] = _place_spine(pin_local)

    cradle_proto = make_tiara_cradle()
    zs = slot_z_positions(ext_slots=ext_slots)
    for idx, sz in enumerate(zs, start=1):
        parts[f"cradle_{idx}"] = place_cradle(cradle_proto, sz)
        if include_tiaras:
            crest = params.TIARA_MAX_CREST_H if idx == 1 else params.TIARA_STD_CREST_H
            parts[f"tiara_env_{idx}"] = make_tiara_envelope(sz, crest_h=crest)

    if include_vanity:
        parts.update(make_vanity_reference())

    return parts


if __name__ == "__main__":
    import sys
    from ocp_vscode import show

    ext = 0 if "4" in sys.argv[1:] else params.EXT_SLOTS
    assy = make_assembly(ext_slots=ext, include_tiaras=True, include_vanity=True)
    objs, names, colors, alphas = [], [], [], []
    for k, wp in assy.items():
        objs.append(wp)
        names.append(k)
        if k.startswith("vanity") or k in ("carpet", "rear_wall"):
            colors.append("#d8cfd0")
            alphas.append(0.35)
        elif k.startswith("tiara_env"):
            colors.append("#6ec6ff")
            alphas.append(0.45)
        else:
            colors.append("#f4a6b8")
            alphas.append(1.0)
    show(*objs, names=names, colors=colors, alphas=alphas)
