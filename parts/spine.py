"""Modular spine rails, lower-rail anti-peel standoff pad, and coupler lock pin.

Print orientation for all parts in this module:
- Flat on Z = 0 (`bb.zmin == 0.0`) with zero floating regions and <= 45 deg overhangs.
- Right-handed mapping for `spine_base` and `spine_ext` (mounted on LEFT side panel via `-90 deg` X then `+90 deg` Z):
  - X_print = +Y_vanity (+X toward vanity rear wall, -X toward vanity front)
  - Y_print = -Z_vanity (+Y downward toward carpet, -Y upward toward tabletop)
  - Z_print = -X_vanity (Z=0 rests against vanity left side panel; +Z projects left into room)
"""

from __future__ import annotations

import math
import cadquery as cq

import params


def _rounded_rect_plate(w: float, h: float, thick: float, r: float) -> cq.Workplane:
    """Extrude a rounded-corner plate from Z=0 to Z=thick centered at X=0, Y=0."""
    return (
        cq.Workplane("XY")
        .rect(w, h)
        .extrude(thick)
        .edges("|Z")
        .fillet(r)
    )


def _cut_tilted_half_dovetail_slot(
    wp: cq.Workplane,
    cx: float,
    cy: float,
    spine_w: float,
    spine_thick: float,
    tilt_deg: float,
    open_w: float,
    depth: float,
    engage_len: float,
) -> cq.Workplane:
    """Cut a 25-deg tilted half-dovetail slot open at the rear (+X) spine edge.

    Cross-section in slot-normal/Z_print plane:
    - +Y_print (bottom / tray-base side) wall is perpendicular (0-deg vertical ledge).
    - -Y_print (top) wall flares at 45 deg into the spine to retain the cradle.
    """
    theta = math.radians(tilt_deg)
    ux = math.cos(theta)
    dist_to_rear = (0.5 * spine_w - cx) / ux + 6.0
    front_end = 0.5 * engage_len
    total_len = dist_to_rear + front_end

    half_open = 0.5 * open_w
    z_top = spine_thick + 0.1
    z_bot = spine_thick - depth
    y_bot_wall = half_open              # +Y_print vertical wall
    y_top_open = -half_open             # -Y_print neck opening
    y_top_floor = -half_open - depth    # -Y_print 45-deg flared floor

    cutter = (
        cq.Workplane("YZ")
        .moveTo(y_bot_wall, z_top)
        .lineTo(y_bot_wall, z_bot)
        .lineTo(y_top_floor, z_bot)
        .lineTo(y_top_open, z_top)
        .close()
        .extrude(total_len)
        .translate((-front_end, 0.0, 0.0))
        .rotate((0.0, 0.0, 0.0), (0.0, 0.0, 1.0), -tilt_deg)
        .translate((cx, cy, 0.0))
    )
    return wp.cut(cutter)


def _pin_profile(
    wp: cq.Workplane,
    half_w: float,
    z_base: float,
    extra_r: float = 0.0,
) -> cq.Workplane:
    """Draw a self-supporting 45-deg pentagon pin profile (flat bottom + 45-deg roof)."""
    r = half_w + extra_r
    flat_half = 0.5 * r
    z_mid = z_base + r
    z_peak = z_mid + r  # exact 45-deg roof slopes
    return (
        wp.moveTo(-flat_half, z_base)
        .lineTo(flat_half, z_base)
        .lineTo(r, z_mid)
        .lineTo(0.0, z_peak)
        .lineTo(-r, z_mid)
        .close()
    )


def _puzzle_dovetail_prism(
    y_bottom: float,
    coupler_h: float,
    neck_w: float,
    thick: float,
    clr: float = 0.0,
    z_start: float = 0.0,
) -> cq.Workplane:
    """Build a full-thickness 30-deg X-Y puzzle-dovetail tongue pointing upward (-Y_print)."""
    slope = math.tan(math.radians(30.0))
    dx_off = clr / math.cos(math.radians(30.0))
    half_neck = 0.5 * neck_w - dx_off
    y_top = y_bottom - coupler_h + clr
    y_start = y_bottom + (2.0 if clr == 0.0 else 0.0)
    half_head = half_neck + (y_bottom - y_top) * slope

    return (
        cq.Workplane("XY")
        .moveTo(-half_neck, y_start)
        .lineTo(half_neck, y_start)
        .lineTo(half_head, y_top)
        .lineTo(-half_head, y_top)
        .close()
        .extrude(thick)
        .translate((0.0, 0.0, z_start))
    )


def make_spine_base(**overrides) -> cq.Workplane:
    """Build the 4-slot primary mounting spine + 3M tape backplate on Z=0."""
    plate_w = overrides.get("plate_w", params.MOUNT_PLATE_W)
    plate_h = overrides.get("plate_h", params.MOUNT_PLATE_H)
    plate_top_y = overrides.get("plate_top_y", -params.MOUNT_PLATE_TOP_Z)
    plate_thick = overrides.get("plate_thick", params.MOUNT_PLATE_THICK)
    plate_r = overrides.get("plate_r", params.MOUNT_CORNER_R)

    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    spine_r = overrides.get("spine_r", params.SPINE_EDGE_R)

    num_slots = overrides.get("num_slots", params.BASE_SLOTS)
    pitch_z = overrides.get("pitch_z", params.SLOT_PITCH_Z)
    slot_1_y = overrides.get("slot_1_y", -params.SLOT_1_Z)
    tilt_deg = overrides.get("tilt_deg", params.SLOT_TILT_DEG)

    coupler_h = overrides.get("coupler_h", params.COUPLER_H)
    coupler_neck_w = overrides.get("coupler_neck_w", params.COUPLER_NECK_W)
    pin_w = overrides.get("pin_w", params.COUPLER_PIN_W)
    pin_clr = overrides.get("pin_clr", params.DOVETAIL_CLEARANCE)

    last_slot_y = slot_1_y + (num_slots - 1) * pitch_z
    spine_top_y = plate_top_y
    spine_bot_y = last_slot_y + params.COUPLER_TOP_MARGIN + coupler_h
    spine_len = spine_bot_y - spine_top_y
    spine_mid_y = 0.5 * (spine_top_y + spine_bot_y)

    # 1. Central vertical spine body
    spine = _rounded_rect_plate(spine_w, spine_len, spine_thick, spine_r).translate(
        (0.0, spine_mid_y, 0.0)
    )

    # 2. Wide upper 3M double-sided tape mounting plate
    plate_mid_y = plate_top_y + 0.5 * plate_h
    plate = _rounded_rect_plate(plate_w, plate_h, plate_thick, plate_r).translate(
        (0.0, plate_mid_y, 0.0)
    )
    spine = spine.union(plate)

    # 3. Cut 4 tilted half-dovetail cradle slots
    for i in range(num_slots):
        sy = slot_1_y + i * pitch_z
        spine = _cut_tilted_half_dovetail_slot(
            spine,
            cx=0.0,
            cy=sy,
            spine_w=spine_w,
            spine_thick=spine_thick,
            tilt_deg=tilt_deg,
            open_w=params.CRADLE_DOVETAIL_W,
            depth=params.CRADLE_DOVETAIL_DEPTH,
            engage_len=params.CRADLE_DOVETAIL_LEN,
        )

    # 4. Bottom full-thickness X-Y puzzle-dovetail socket + 45-deg pentagon lock-pin bore
    socket = _puzzle_dovetail_prism(
        y_bottom=spine_bot_y,
        coupler_h=coupler_h,
        neck_w=coupler_neck_w,
        thick=spine_thick + 2.0,
        clr=0.0,
        z_start=-1.0,
    )
    spine = spine.cut(socket)

    pin_y = spine_bot_y - 0.5 * coupler_h
    pin_z_base = 0.5 * spine_thick - pin_w
    pin_bore = (
        _pin_profile(cq.Workplane("YZ"), 0.5 * pin_w, pin_z_base - pin_clr, extra_r=pin_clr)
        .extrude(spine_w + 4.0)
        .translate((-0.5 * spine_w - 2.0, pin_y, 0.0))
    )
    spine = spine.cut(pin_bore)

    # 5. Dual self-supporting 45-deg conical alignment pockets on back face (Z=0)
    standoff_y = -params.STANDOFF_Z_CENTER
    boss_r = 0.5 * (params.STANDOFF_BOSS_DIA + params.SLIP_CLEARANCE)
    for dx in (-params.STANDOFF_BOSS_DX, params.STANDOFF_BOSS_DX):
        pocket_cyl = (
            cq.Workplane("XY")
            .circle(boss_r)
            .extrude(params.STANDOFF_BOSS_DEPTH)
        )
        # 45-deg cone roof above pocket ceiling so there is zero flat horizontal overhang
        cone_roof = cq.Workplane(
            cq.Solid.makeCone(boss_r, 0.2, boss_r)
        ).translate((0.0, 0.0, params.STANDOFF_BOSS_DEPTH))
        pocket = pocket_cyl.union(cone_roof).translate((dx, standoff_y, 0.0))
        spine = spine.cut(pocket)

    return spine.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_spine_ext(num_slots: int = params.EXT_SLOTS, **overrides) -> cq.Workplane:
    """Build the downward modular extension spine sitting 100% flat on Z=0 (0 cantilevers)."""
    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    spine_r = overrides.get("spine_r", params.SPINE_EDGE_R)

    base_slots = overrides.get("base_slots", params.BASE_SLOTS)
    pitch_z = overrides.get("pitch_z", params.SLOT_PITCH_Z)
    slot_1_y = overrides.get("slot_1_y", -params.SLOT_1_Z)
    tilt_deg = overrides.get("tilt_deg", params.SLOT_TILT_DEG)

    coupler_h = overrides.get("coupler_h", params.COUPLER_H)
    coupler_neck_w = overrides.get("coupler_neck_w", params.COUPLER_NECK_W)
    clr = overrides.get("clr", params.DOVETAIL_CLEARANCE)
    pin_w = overrides.get("pin_w", params.COUPLER_PIN_W)

    last_base_y = slot_1_y + (base_slots - 1) * pitch_z
    joint_seam_y = last_base_y + params.COUPLER_TOP_MARGIN + coupler_h
    first_ext_y = joint_seam_y + params.COUPLER_BOT_MARGIN  # Slot 5 sits cleanly below coupler seam
    last_ext_y = first_ext_y + (num_slots - 1) * pitch_z

    ext_top_y = joint_seam_y + clr
    ext_bot_y = last_ext_y + 0.5 * pitch_z
    ext_len = ext_bot_y - ext_top_y
    ext_mid_y = 0.5 * (ext_top_y + ext_bot_y)

    ext = _rounded_rect_plate(spine_w, ext_len, spine_thick, spine_r).translate(
        (0.0, ext_mid_y, 0.0)
    )

    # Full-thickness puzzle-dovetail tongue using same y_bottom=joint_seam_y as socket,
    # joined cleanly to ext body via a straight neck bridging the `clr` seam gap.
    tongue = _puzzle_dovetail_prism(
        y_bottom=joint_seam_y,
        coupler_h=coupler_h,
        neck_w=coupler_neck_w,
        thick=spine_thick,
        clr=clr,
        z_start=0.0,
    )
    neck_w_clr = coupler_neck_w - 2.0 * clr / math.cos(math.radians(30.0))
    neck_bridge = (
        cq.Workplane("XY")
        .rect(neck_w_clr, clr + 4.0)
        .extrude(spine_thick)
        .translate((0.0, joint_seam_y + 0.5 * (clr + 2.0), 0.0))
    )
    ext = ext.union(tongue).union(neck_bridge)

    # Matching 45-deg pentagon lock-pin bore through coupler tongue
    pin_y = joint_seam_y - 0.5 * coupler_h
    pin_z_base = 0.5 * spine_thick - pin_w
    pin_bore = (
        _pin_profile(cq.Workplane("YZ"), 0.5 * pin_w, pin_z_base - clr, extra_r=clr)
        .extrude(spine_w + 4.0)
        .translate((-0.5 * spine_w - 2.0, pin_y, 0.0))
    )
    ext = ext.cut(pin_bore)

    for i in range(num_slots):
        sy = first_ext_y + i * pitch_z
        ext = _cut_tilted_half_dovetail_slot(
            ext,
            cx=0.0,
            cy=sy,
            spine_w=spine_w,
            spine_thick=spine_thick,
            tilt_deg=tilt_deg,
            open_w=params.CRADLE_DOVETAIL_W,
            depth=params.CRADLE_DOVETAIL_DEPTH,
            engage_len=params.CRADLE_DOVETAIL_LEN,
        )

    return ext.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_lock_pin(**overrides) -> cq.Workplane:
    """Build the tool-free 45-deg pentagon locking pin sitting solidly flat on Z=0."""
    pin_w = overrides.get("pin_w", params.COUPLER_PIN_W)
    pin_len = overrides.get("pin_len", params.COUPLER_PIN_LEN)
    r = 0.5 * pin_w
    z_peak = 2.0 * r
    tab_w = pin_w + 6.0
    tab_thick = 4.0

    shaft = (
        _pin_profile(cq.Workplane("YZ"), r, 0.0)
        .extrude(pin_len + 1.0)
        .translate((-1.0, 0.0, 0.0))
    )
    flange = (
        cq.Workplane("XY")
        .rect(tab_thick, tab_w)
        .extrude(z_peak)
        .edges("|Z")
        .fillet(1.2)
        .translate((-0.5 * tab_thick, 0.0, 0.0))
    )
    return shaft.union(flange)


def make_standoff_pad(**overrides) -> cq.Workplane:
    """Build the lower-rail anti-peel standoff spacer block on Z=0."""
    w = overrides.get("w", params.STANDOFF_W)
    h = overrides.get("h", params.STANDOFF_H)
    setback = overrides.get("setback", params.VANITY_LOWER_RAIL_SETBACK)
    boss_dia = overrides.get("boss_dia", params.STANDOFF_BOSS_DIA)
    boss_depth = overrides.get("boss_depth", params.STANDOFF_BOSS_DEPTH)
    boss_dx = overrides.get("boss_dx", params.STANDOFF_BOSS_DX)

    body = _rounded_rect_plate(w, h, setback, 4.0)
    for dx in (-boss_dx, boss_dx):
        pin = (
            cq.Workplane("XY")
            .circle(0.5 * boss_dia)
            .extrude(boss_depth)
            .faces(">Z")
            .chamfer(0.8)
            .translate((dx, 0.0, setback))
        )
        body = body.union(pin)
    return body.faces("<Z").edges().chamfer(params.BED_CHAMFER)
