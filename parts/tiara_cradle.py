"""Front-accessible curved horseshoe tiara cradle with smooth front retention lip.

Print orientation (left-side vanity mount):
- Lies completely flat on a single continuous Z = 0 bed face (`bb.zmin == 0.0`) from the
  dovetail tongue tip (`Y = -4.75`) across the entire horseshoe (`Y = +162`) with zero
  floating regions and zero >45-deg overhangs.
"""

from __future__ import annotations

import math
import cadquery as cq

import params


def make_tiara_cradle(**overrides) -> cq.Workplane:
    """Build one slide-on front-accessible tiara cradle for the vanity left side."""
    cx = overrides.get("cx", -params.CRADLE_CENTER_X)
    cy = overrides.get("cy", params.CRADLE_CENTER_Y)
    r_out = overrides.get("r_out", params.CRADLE_OUTER_R)
    r_in = overrides.get("r_in", params.CRADLE_INNER_R)
    tail_len = overrides.get("tail_len", params.CRADLE_REAR_TAIL_LEN)
    rear_out = overrides.get("rear_out", params.CRADLE_REAR_OUTER_HALF)
    rear_in = overrides.get("rear_in", params.CRADLE_REAR_INNER_HALF)

    plate_thick = overrides.get("plate_thick", params.CRADLE_PLATE_THICK)
    lip_h = overrides.get("lip_h", params.CRADLE_LIP_H)
    lip_thick = overrides.get("lip_thick", params.CRADLE_LIP_THICK)
    lip_arc_deg = overrides.get("lip_arc_deg", params.CRADLE_LIP_ARC_DEG)
    neck_w = overrides.get("neck_w", params.CRADLE_NECK_W)

    dt_open = overrides.get("dt_open", params.CRADLE_DOVETAIL_W)
    dt_depth = overrides.get("dt_depth", params.CRADLE_DOVETAIL_DEPTH)
    dt_len = overrides.get("dt_len", params.CRADLE_DOVETAIL_LEN)
    clr = overrides.get("clr", params.DOVETAIL_CLEARANCE)

    x_rear = cx + tail_len

    # 1. Horseshoe outer & inner boundary in XY (front arc faces -X)
    outer_plate = (
        cq.Workplane("XY")
        .moveTo(x_rear, cy - rear_out)
        .lineTo(cx, cy - r_out)
        .threePointArc((cx - r_out, cy), (cx, cy + r_out))
        .lineTo(x_rear, cy + rear_out)
        .lineTo(x_rear, cy + rear_in)
        .lineTo(cx, cy + r_in)
        .threePointArc((cx - r_in, cy), (cx, cy - r_in))
        .lineTo(x_rear, cy - rear_in)
        .close()
        .extrude(plate_thick)
    )
    outer_plate = outer_plate.edges("|Z").fillet(params.CHILD_EDGE_FILLET)

    # 2. Mounting bridge neck joining spine face (Y=0) to horseshoe rim
    neck_y_end = cy - r_in + 4.0
    neck = (
        cq.Workplane("XY")
        .moveTo(-0.5 * neck_w, 0.0)
        .lineTo(0.5 * neck_w, 0.0)
        .lineTo(0.5 * neck_w, neck_y_end)
        .lineTo(-0.5 * neck_w, neck_y_end)
        .close()
        .extrude(plate_thick)
    )
    tray = outer_plate.union(neck)

    # Re-cut inner horseshoe cavity cleanly (stop well short of rear tip fillets)
    inner_cut = (
        cq.Workplane("XY")
        .moveTo(x_rear - 12.0, cy - rear_in)
        .lineTo(cx, cy - r_in)
        .threePointArc((cx - r_in, cy), (cx, cy + r_in))
        .lineTo(x_rear - 12.0, cy + rear_in)
        .close()
        .extrude(plate_thick + 2.0)
        .translate((0.0, 0.0, -1.0))
    )
    tray = tray.cut(inner_cut)

    # 3. Half-dovetail tongue + 45-deg stiffening gusset sitting 100% flat on Z=0
    # Bottom face stays flush at Z=0 from Y=y_tip to Y=gusset_end (0 floating regions!).
    z_off = clr * math.sqrt(2.0)
    y_tip = -(dt_depth - clr)
    z_neck_top = dt_open - clr - z_off
    z_tip_top = z_neck_top - y_tip  # 45-deg upper dovetail flank
    tongue_len = dt_len - clr
    gusset_run = max(4.0, z_neck_top - plate_thick)

    tongue_and_gusset = (
        cq.Workplane("YZ")
        .moveTo(y_tip, 0.0)
        .lineTo(gusset_run + 3.0, 0.0)
        .lineTo(gusset_run + 3.0, plate_thick)
        .lineTo(2.0, z_neck_top)
        .lineTo(0.0, z_neck_top)
        .lineTo(y_tip, z_tip_top)
        .close()
        .extrude(tongue_len)
        .translate((-0.5 * tongue_len, 0.0, 0.0))
    )
    tray = tray.union(tongue_and_gusset)

    # 4. Smooth rounded front retention lip along front arc (+/- lip_arc_deg/2 around -X)
    half_ang = math.radians(0.5 * lip_arc_deg)
    r_lip_out = r_out - 0.4
    r_lip_in = r_lip_out - lip_thick
    p_s_out = (cx - r_lip_out * math.cos(-half_ang), cy + r_lip_out * math.sin(-half_ang))
    p_m_out = (cx - r_lip_out, cy)
    p_e_out = (cx - r_lip_out * math.cos(half_ang), cy + r_lip_out * math.sin(half_ang))
    p_e_in = (cx - r_lip_in * math.cos(half_ang), cy + r_lip_in * math.sin(half_ang))
    p_m_in = (cx - r_lip_in, cy)
    p_s_in = (cx - r_lip_in * math.cos(-half_ang), cy + r_lip_in * math.sin(-half_ang))

    lip = (
        cq.Workplane("XY")
        .moveTo(*p_s_out)
        .threePointArc(p_m_out, p_e_out)
        .lineTo(*p_e_in)
        .threePointArc(p_m_in, p_s_in)
        .close()
        .extrude(lip_h)
        .translate((0.0, 0.0, plate_thick - 0.5))
    )
    lip = lip.edges("|Z").fillet(1.2)
    tray = tray.union(lip)

    return tray.faces("<Z").edges().chamfer(params.BED_CHAMFER)
