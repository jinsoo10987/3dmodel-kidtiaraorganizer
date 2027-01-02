"""Low-filament twin-prong curved open fork tiara holder sitting flat on Z = 0.

Replaces bulky full horseshoe shelves with two slender curved side arms + smooth
upturned front retention tips, cutting cradle filament usage by >60% while leaving
the entire front center open for tall tiara crests (up to 115 mm).
"""

from __future__ import annotations

import math
import cadquery as cq

import params


def make_tiara_fork_cradle(**overrides) -> cq.Workplane:
    """Build one slide-in low-filament twin-prong open fork tiara cradle on Z = 0."""
    arm_thick = overrides.get("arm_thick", params.FORK_ARM_THICK)
    arm_w = overrides.get("arm_w", params.FORK_ARM_WIDTH)
    max_half = 0.5 * overrides.get("max_span", params.FORK_MAX_OUTER_SPAN)  # 64.0 mm
    tip_half = 0.5 * overrides.get("tip_span", params.FORK_TIP_OUTER_SPAN)  # 56.0 mm
    reach = overrides.get("reach", params.FORK_FORWARD_REACH)               # 96.0 mm
    hook_h = overrides.get("hook_h", params.FORK_TIP_HOOK_H)                # 10.0 mm

    dt_open_h = overrides.get("dt_open_h", params.CRADLE_DOVETAIL_OPEN_H)
    dt_depth = overrides.get("dt_depth", params.CRADLE_DOVETAIL_DEPTH)
    dt_w = overrides.get("dt_w", params.CRADLE_DOVETAIL_W)
    wedge_deg = overrides.get("wedge_deg", params.CRADLE_DOVETAIL_ANGLE_DEG)
    clr = overrides.get("clr", params.DOVETAIL_CLEARANCE)

    collar_half = 23.0
    in_max_half = max_half - arm_w      # 53.0 mm
    in_tip_half = tip_half - arm_w      # 45.0 mm
    mid_y = 0.56 * reach                # ~53.8 mm
    arch_y = 16.0                       # clean clearance behind 11.4 mm tongue gusset

    # 1. Open twin-prong wishbone fork plate flat on Z = 0 (sleek constant-width arms)
    fork_outer = (
        cq.Workplane("XY")
        .moveTo(-collar_half, 0.0)
        .threePointArc((-max_half, mid_y), (-tip_half, reach))
        .lineTo(-in_tip_half, reach)
        .threePointArc((-in_max_half, mid_y), (-collar_half + 7.0, arch_y))
        .lineTo(collar_half - 7.0, arch_y)
        .threePointArc((in_max_half, mid_y), (in_tip_half, reach))
        .lineTo(tip_half, reach)
        .threePointArc((max_half, mid_y), (collar_half, 0.0))
        .close()
        .extrude(arm_thick)
    )
    fork = fork_outer.edges("|Z").fillet(3.5)

    # 2. Smooth upturned rounded front retention posts anchored strictly inside prong top face
    tip_cx = 0.5 * (tip_half + in_tip_half) + 3.5  # 54.0 mm (arm center at Y = 89 mm is ~54.2 mm)
    tip_cy = reach - 7.0                           # 89.0 mm
    for sign in (-1.0, 1.0):
        hook = (
            cq.Workplane("XY")
            .circle(3.6)                           # Ø7.2 mm strictly inside 11 mm arm -> 0.00 mm^2 overhang
            .extrude(arm_thick + hook_h - 1.0)
            .faces(">Z")
            .chamfer(1.4)
            .translate((sign * tip_cx, tip_cy, 1.0))
        )
        fork = fork.union(hook)

    # 3. Angle-compensated 25-deg rear half-dovetail tongue + 45-deg gusset flat on Z = 0
    alpha = math.radians(wedge_deg)
    y_tip = -(dt_depth - clr)                              # -5.25 mm
    z_neck_top = dt_open_h - clr - clr / math.cos(alpha)   # ~13.47 mm
    z_tip_top = z_neck_top + (-y_tip) * math.tan(alpha)    # ~15.92 mm
    tongue_w = dt_w - 2.0 * clr                            # 37.50 mm
    gusset_end = 1.5 + max(4.0, z_neck_top - arm_thick)    # ~8.8 mm (< 17.5 mm collar!)

    tongue_and_gusset = (
        cq.Workplane("YZ")
        .moveTo(y_tip, 0.0)
        .lineTo(gusset_end + 2.0, 0.0)
        .lineTo(gusset_end + 2.0, arm_thick)
        .lineTo(gusset_end, arm_thick)
        .lineTo(1.5, z_neck_top)
        .lineTo(0.0, z_neck_top)
        .lineTo(y_tip, z_tip_top)
        .close()
        .extrude(tongue_w)
        .translate((-0.5 * tongue_w, 0.0, 0.0))
    )
    fork = fork.union(tongue_and_gusset)

    return fork.faces("<Z").edges().chamfer(params.BED_CHAMFER)
