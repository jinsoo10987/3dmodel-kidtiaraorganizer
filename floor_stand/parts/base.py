"""Flower-scalloped catch-all floor base, monitor-plate anti-rattle nest, and twist-lock cover.

Print orientation for both parts:
- Flat on Z = 0 (`bb.zmin == 0.0`) with zero floating regions and <= 45 deg overhangs.
- `scalloped_base` prints upright on a continuous solid 4.0 mm bottom floor enclosing the
  Ø137 x 18.2 mm ballast vault + custom 79.4 x 56.1 mm monitor-arm shield cradle; `weight_cover`
  twist-locks flush at Z = 26.0 mm under 45-deg bayonet lugs to form the smooth tray floor.
"""

from __future__ import annotations

import math
import cadquery as cq

import params


def _scalloped_prism(
    rx_out: float,
    ry_out: float,
    scallop_depth: float,
    lobes: int,
    height: float,
    valley_fillet: float = 4.0,
) -> cq.Workplane:
    """Build a smooth N-lobe flower-scalloped oval prism from Z=0 to Z=height."""
    rx_in = rx_out - scallop_depth
    ry_in = ry_out - scallop_depth
    step = 2.0 * math.pi / lobes

    phi0 = -0.5 * step
    wp = cq.Workplane("XY").moveTo(rx_in * math.cos(phi0), ry_in * math.sin(phi0))
    for k in range(lobes):
        theta_mid = k * step
        phi_next = (k + 0.5) * step
        wp = wp.threePointArc(
            (rx_out * math.cos(theta_mid), ry_out * math.sin(theta_mid)),
            (rx_in * math.cos(phi_next), ry_in * math.sin(phi_next)),
        )
    solid = wp.close().extrude(height)
    if valley_fillet > 0.0:
        solid = solid.edges("|Z").fillet(valley_fillet)
    return solid


def make_shield_prism(w: float, d: float, h: float, corner_r: float = 5.0) -> cq.Workplane:
    """Build a symmetric tapered shield prism matching the measured monitor-arm plate.

    Centered at (0, 0) in XY with the wide gentle top arch at +Y (`+0.5*d`) and the
    tapered rounded lower apex at -Y (`-0.5*d`). Extruded from Z=0 to Z=h.
    """
    hw = 0.5 * w
    hd = 0.5 * d
    p_tl = (-0.96 * hw, 0.68 * hd)
    p_top = (0.0, hd)
    p_tr = (0.96 * hw, 0.68 * hd)
    p_mr = (hw, -0.18 * hd)
    p_br = (0.38 * hw, -0.92 * hd)
    p_bot = (0.0, -hd)
    p_bl = (-0.38 * hw, -0.92 * hd)
    p_ml = (-hw, -0.18 * hd)

    prism = (
        cq.Workplane("XY")
        .moveTo(*p_tl)
        .threePointArc(p_top, p_tr)
        .lineTo(*p_mr)
        .lineTo(*p_br)
        .threePointArc(p_bot, p_bl)
        .lineTo(*p_ml)
        .close()
        .extrude(h)
    )
    if corner_r > 0.0:
        prism = prism.edges("|Z").fillet(corner_r)
    return prism


def _sector_wedges(
    centers_deg: tuple[float, ...],
    half_span_deg: float,
    radius: float,
    z_start: float,
    height: float,
) -> cq.Workplane:
    """Build union of circular pie wedges centered at the given angles."""
    result: cq.Workplane | None = None
    for c_deg in centers_deg:
        a0 = math.radians(c_deg - half_span_deg)
        am = math.radians(c_deg)
        a1 = math.radians(c_deg + half_span_deg)
        wedge = (
            cq.Workplane("XY")
            .moveTo(0.0, 0.0)
            .lineTo(radius * math.cos(a0), radius * math.sin(a0))
            .threePointArc(
                (radius * math.cos(am), radius * math.sin(am)),
                (radius * math.cos(a1), radius * math.sin(a1)),
            )
            .close()
            .extrude(height)
            .translate((0.0, 0.0, z_start))
        )
        result = wedge if result is None else result.union(wedge)
    assert result is not None
    return result


def make_scalloped_base(**overrides) -> cq.Workplane:
    """Build the flower-scalloped catch-all floor base with hidden ballast vault & dowel pedestal."""
    outer_w = overrides.get("outer_w", params.BASE_OUTER_W)
    outer_d = overrides.get("outer_d", params.BASE_OUTER_D)
    lobes = overrides.get("lobes", params.BASE_SCALLOP_LOBES)
    scallop_depth = overrides.get("scallop_depth", params.BASE_SCALLOP_DEPTH)
    rim_h = overrides.get("rim_h", params.BASE_RIM_H)
    rim_wall = overrides.get("rim_wall", params.BASE_RIM_WALL)
    tray_z = overrides.get("tray_z", params.BASE_TRAY_FLOOR_Z)
    floor_thick = overrides.get("floor_thick", params.BASE_FLOOR_THICK)

    vault_r = 0.5 * overrides.get("vault_dia", params.WEIGHT_POCKET_CLEAR_DIA)
    vault_h = overrides.get("vault_h", params.WEIGHT_POCKET_CLEAR_H)
    vault_cy = overrides.get("vault_cy", params.WEIGHT_POCKET_CENTER_Y)
    lip_r = overrides.get("lip_r", params.WEIGHT_COVER_LIP_R)
    seat_r = overrides.get("seat_r", params.WEIGHT_COVER_SEAT_R)
    lug_clear_z = overrides.get("lug_clear_z", params.WEIGHT_COVER_LUG_CLEAR_Z)

    spine_w = overrides.get("spine_w", params.SPINE_W)
    spine_thick = overrides.get("spine_thick", params.SPINE_THICK)
    spine_front_y = overrides.get("spine_front_y", params.SPINE_FRONT_Y)
    spine_cy = spine_front_y + 0.5 * spine_thick
    pedestal_top_z = overrides.get("pedestal_top_z", params.BASE_PEDESTAL_TOP_Z)

    dowel_dia = overrides.get("dowel_dia", params.DOWEL_DIA)
    dowel_clr = overrides.get("dowel_clr", params.DOWEL_CLEARANCE)
    dowel_depth = overrides.get("dowel_depth", params.DOWEL_BASE_HOLE_DEPTH)
    dowel_span = overrides.get("dowel_span", params.DOWEL_PAIR_SPAN_X)

    # 1. Outer 12-lobe flower-scalloped solid body
    base = _scalloped_prism(
        rx_out=0.5 * outer_w,
        ry_out=0.5 * outer_d,
        scallop_depth=scallop_depth,
        lobes=lobes,
        height=rim_h,
        valley_fillet=params.CHILD_EDGE_FILLET,
    )

    # 2. Cut 6 mm deep catch-all dish following outer scallop contour
    dish_cut = _scalloped_prism(
        rx_out=0.5 * outer_w - rim_wall,
        ry_out=0.5 * outer_d - rim_wall,
        scallop_depth=max(4.0, scallop_depth - 1.0),
        lobes=lobes,
        height=rim_h - tray_z + 2.0,
        valley_fillet=3.5,
    ).translate((0.0, 0.0, tray_z))
    base = base.cut(dish_cut)

    # 3. Rear spine pedestal column + swept side, rear, and twin forward gusset fins
    ped_h = pedestal_top_z - tray_z + 2.0
    pedestal = (
        cq.Workplane("XY")
        .rect(spine_w, spine_thick)
        .extrude(ped_h)
        .edges("|Z")
        .fillet(params.SPINE_EDGE_R)
        .translate((0.0, spine_cy, tray_z - 2.0))
    )
    base = base.union(pedestal)

    # Side swept gussets (left & right along Y = spine_cy, 14 mm thick in Y)
    gusset_side_y = 14.0
    for sign in (-1.0, 1.0):
        x_in = sign * (0.5 * spine_w - 2.0)
        x_out = sign * (0.5 * spine_w + 30.0)
        # Workplane("XZ") extrudes along -Y, so translate by +0.5*gusset_side_y
        g_side = (
            cq.Workplane("XZ")
            .moveTo(x_in, tray_z - 2.0)
            .lineTo(x_out, tray_z - 2.0)
            .lineTo(x_out, tray_z + 2.0)
            .lineTo(x_in, pedestal_top_z - 2.0)
            .close()
            .extrude(gusset_side_y)
            .translate((0.0, spine_cy + 0.5 * gusset_side_y, 0.0))
        )
        base = base.union(g_side)

    # Rear heel gusset (18 mm wide in X, flaring from spine rear to Y = +112 mm)
    rear_y_in = spine_front_y + spine_thick - 2.0
    rear_y_out = 0.5 * outer_d - rim_wall - 12.0  # ~113 mm (well inside rear dish)
    g_rear = (
        cq.Workplane("YZ")
        .moveTo(rear_y_in, tray_z - 2.0)
        .lineTo(rear_y_out, tray_z - 2.0)
        .lineTo(rear_y_out, tray_z + 2.0)
        .lineTo(rear_y_in, pedestal_top_z - 2.0)
        .close()
        .extrude(18.0)
        .translate((-9.0, 0.0, 0.0))
    )
    base = base.union(g_rear)

    # Twin forward-swept gusset fins (X = +/-15 mm, ending at Y = +50 mm > +47 mm cover seat)
    front_y_in = spine_front_y + 2.0
    front_y_out = 50.0
    for fx in (-15.0, 15.0):
        g_front = (
            cq.Workplane("YZ")
            .moveTo(front_y_in, tray_z - 2.0)
            .lineTo(front_y_out, tray_z - 2.0)
            .lineTo(front_y_out, tray_z + 2.0)
            .lineTo(front_y_in, pedestal_top_z - 4.0)
            .close()
            .extrude(8.0)
            .translate((fx - 4.0, 0.0, 0.0))
        )
        base = base.union(g_front)

    # 4. Cut twin vertical blind dowel sockets in pedestal top (Z = 32..58 mm) + 45-deg entry chamfer
    bore_r = 0.5 * (dowel_dia + dowel_clr)
    chamf = params.DOWEL_CHAMFER
    for dx in (-0.5 * dowel_span, 0.5 * dowel_span):
        hole = (
            cq.Workplane("XY")
            .circle(bore_r)
            .extrude(dowel_depth + 1.0)
            .translate((dx, spine_cy, pedestal_top_z - dowel_depth))
        )
        entry_cone = cq.Workplane(
            cq.Solid.makeCone(bore_r, bore_r + chamf, chamf)
        ).translate((dx, spine_cy, pedestal_top_z - chamf))
        base = base.cut(hole).cut(entry_cone)

    # 5. Cut Ø137 x 18.2 mm internal ballast vault + 45-deg quarter-turn bayonet seat
    shelf_z = floor_thick + vault_h  # 22.2 mm
    cone_z0 = shelf_z + lug_clear_z  # 23.45 mm
    cone_h = seat_r - lip_r          # 2.55 mm -> exact 45.0 deg self-supporting roof (to Z=26.00)

    vault_cyl = (
        cq.Workplane("XY")
        .circle(vault_r)
        .extrude(vault_h + 1.0)
        .translate((0.0, vault_cy, floor_thick))
    )
    upper_open = (
        cq.Workplane("XY")
        .circle(lip_r)
        .extrude(rim_h - shelf_z + 2.0)
        .translate((0.0, vault_cy, shelf_z))
    )
    lug_groove = (
        cq.Workplane("XY")
        .circle(seat_r)
        .extrude(lug_clear_z)
        .translate((0.0, vault_cy, shelf_z))
    )
    lug_cone = cq.Workplane(
        cq.Solid.makeCone(seat_r + 0.02, lip_r, cone_h + 0.02)
    ).translate((0.0, vault_cy, cone_z0 - 0.02))

    # 3 open 88-deg drop-in sectors centered at 90, 210, 330 deg (leaving 32-deg lugs at 30, 150, 270)
    drop_sectors = _sector_wedges(
        centers_deg=(90.0, 210.0, 330.0),
        half_span_deg=44.0,
        radius=seat_r + 0.05,
        z_start=cone_z0 - 0.05,
        height=tray_z - cone_z0 + 1.5,
    ).translate((0.0, vault_cy, 0.0))

    base = base.cut(vault_cyl).cut(upper_open).cut(lug_groove).cut(lug_cone).cut(drop_sectors)

    # 6. Union custom anti-rattle monitor-arm shield cradle + tapered center locating pin on Z=4 floor
    inner_w = params.MONITOR_PLATE_W + 2.0 * params.MONITOR_NEST_CLEARANCE  # 79.39 mm
    inner_d = params.MONITOR_PLATE_D + 2.0 * params.MONITOR_NEST_CLEARANCE  # 56.13 mm
    rim_w = params.MONITOR_NEST_RIM_WALL
    rim_nest_h = params.MONITOR_NEST_RIM_H

    nest_outer = make_shield_prism(inner_w + 2.0 * rim_w, inner_d + 2.0 * rim_w, rim_nest_h, corner_r=6.0)
    nest_inner = make_shield_prism(inner_w, inner_d, rim_nest_h + 2.0, corner_r=5.0).translate((0.0, 0.0, -0.5))
    nest_rim = nest_outer.cut(nest_inner).translate((0.0, vault_cy, floor_thick - 0.2))
    base = base.union(nest_rim)

    center_pin = cq.Workplane(
        cq.Solid.makeCone(
            0.5 * params.MONITOR_NEST_PIN_BASE_DIA,
            0.5 * params.MONITOR_NEST_PIN_TOP_DIA,
            params.MONITOR_NEST_PIN_H + 0.2,
        )
    ).translate((0.0, vault_cy + params.MONITOR_PLATE_SQ_OFFSET_Y, floor_thick - 0.2))
    base = base.union(center_pin)

    return base.faces("<Z").edges().chamfer(params.BED_CHAMFER)


def make_weight_cover(**overrides) -> cq.Workplane:
    """Build the flat-printed flush quarter-turn twist-lock cover sealing the ballast vault."""
    disc_r = overrides.get("disc_r", params.WEIGHT_COVER_DISC_R)
    ear_r = overrides.get("ear_r", params.WEIGHT_COVER_EAR_R)
    thick = overrides.get("thick", params.WEIGHT_COVER_THICK)
    ear_base_h = overrides.get("ear_base_h", params.WEIGHT_COVER_EAR_BASE_H)

    # Main flush circular sub-floor disc (Z = 0 .. 3.8 mm)
    disc = cq.Workplane("XY").circle(disc_r).extrude(thick)

    # 3 outer 26-deg bayonet ears with 45-deg upper taper (centered at 30, 150, 270 deg)
    ear_cone_h = ear_r - (disc_r - 0.05)  # 72.45 - 70.00 = 2.45 mm -> Z = 1.10 .. 3.55 mm
    full_ear_ring = (
        cq.Workplane("XY")
        .circle(ear_r)
        .extrude(ear_base_h)
        .union(
            cq.Workplane(
                cq.Solid.makeCone(ear_r, disc_r - 0.05, ear_cone_h)
            ).translate((0.0, 0.0, ear_base_h))
        )
    )
    ear_mask = _sector_wedges(
        centers_deg=(30.0, 150.0, 270.0),
        half_span_deg=13.0,
        radius=ear_r + 2.0,
        z_start=-0.5,
        height=thick + 2.0,
    )
    ears = full_ear_ring.intersect(ear_mask)
    cover = disc.union(ears)

    # Low-profile smooth rounded center twist-grip bar (Z = 3.8 .. 7.2 mm)
    grip = (
        cq.Workplane("XY")
        .rect(32.0, 10.0)
        .extrude(3.6)
        .edges("|Z")
        .fillet(4.8)
        .translate((0.0, 0.0, thick - 0.2))
    )
    cover = cover.union(grip)

    return cover.faces("<Z").edges().chamfer(params.BED_CHAMFER)
