"""Single source of truth for all Kids' Tiara Organizer dimensions and tolerances (mm).

Provenance tags:
- `# measured YYYY-MM-DD`: Derived from ID-1 card (85.60 x 53.98 mm) reference photos.
- `# UNVERIFIED`: Estimated or assumed value pending direct caliper/tape check.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Bambu Lab H2D Build Volume & Nozzle Constraints
# ---------------------------------------------------------------------------
NOZZLE_DIA = 0.4
BED_SINGLE_X = 325.0
BED_SINGLE_Y = 320.0
BED_SINGLE_Z = 325.0
BED_DUAL_X = 300.0
BED_DUAL_Y = 320.0
BED_DUAL_Z = 320.0
PLATE_BED_MARGIN = 6.0           # perimeter keep-out margin on 300x320 mm dual-nozzle bed
PLATE_PART_GAP = 4.0             # minimum XY spacing between packed parts
PLA_BASIC_PINK_HEX = "#F4A6B8"   # Bambu Lab PLA Basic Pink display color

# ---------------------------------------------------------------------------
# Vanity Left-Side Envelope (Member's Mark Kids' Vanity #20217261555)
# ---------------------------------------------------------------------------
VANITY_UPPER_BOX_H = 93.5        # measured 2026-12-30 (~93-94 mm flush side face)
VANITY_TABLETOP_THICK = 17.5     # measured 2026-12-30 (~17-18 mm slab above seam)
VANITY_APRON_H = 76.0            # measured 2026-12-30 (flat lower side apron below seam)
VANITY_SIDE_DEPTH = 284.0        # measured 2026-12-30 (~278-291 mm front-to-back)
VANITY_LEG_CLEAR_SPAN = 215.0    # measured 2026-12-30 (~210-220 mm between front & rear legs)
VANITY_LOWER_RAIL_H = 51.0       # measured 2026-12-30
VANITY_LOWER_RAIL_SETBACK = 27.0 # UNVERIFIED (~25-30 mm inset behind outer side face)
VANITY_CARPET_DROP = 540.0       # UNVERIFIED (~520-560 mm tabletop top to carpet)
VANITY_REAR_WALL_GAP = 70.0      # measured 2026-12-30 (~68-75 mm vanity back to rear wall)

# ---------------------------------------------------------------------------
# Measured Tiara Envelope (7 tiaras + tall heart-gem tiara, 2026-12-30)
# ---------------------------------------------------------------------------
TIARA_MAX_OUTER_W = 140.0        # measured 2026-12-30 (Elsa molded flange widest; most 128-132)
TIARA_MIN_OUTER_W = 124.0        # measured 2026-12-30
TIARA_TIP_OPENING_MIN = 85.0     # measured 2026-12-30 (most 85-88; Elsa 101)
TIARA_INNER_ARCH_W = 122.0       # measured 2026-12-30 (~118-126 mm widest inner span)
TIARA_STD_DEPTH = 128.0          # measured 2026-12-30 (123-130 mm standard hoops)
TIARA_MAX_DEPTH = 166.0          # measured 2026-12-30 (including forward-leaning Elsa crest)
TIARA_STD_CREST_H = 80.0         # measured 2026-12-30 (~67-85 mm)
TIARA_MAX_CREST_H = 115.0        # UNVERIFIED (~100-115 mm tall heart-gem tiara)
TIARA_BAND_THICK_MAX = 6.0       # measured 2026-12-30 (2-4 mm wire, 4-6 mm molded)
TIARA_BAND_HEIGHT_MAX = 12.0     # measured 2026-12-30 (4-7 mm wire, 8-12 mm molded)

# ---------------------------------------------------------------------------
# Tolerances & FDM Design Rules (PLA Basic Pink, 0.4 mm nozzle)
# ---------------------------------------------------------------------------
DOVETAIL_CLEARANCE = 0.25        # per mating face (0.20-0.30 mm target)
SLIP_CLEARANCE = 0.40            # loose slip / pin fit
BED_CHAMFER = 0.8                # 45 deg bottom chamfer against elephant's foot
CHILD_EDGE_FILLET = 2.0          # exposed corner/edge rounding
MIN_WALL = 3.2                   # structural rib / wall thickness (>= 2.8-3.2 mm)

# ---------------------------------------------------------------------------
# Spine & 3M Double-Sided Tape Mounting Plate
# ---------------------------------------------------------------------------
MOUNT_PLATE_W = 176.0            # along X_vanity (fits comfortably in 215 mm leg opening)
MOUNT_PLATE_H = 72.0             # along Z_vanity (fits on 76 mm flat apron below seam)
MOUNT_PLATE_TOP_Z = -20.0        # 2.5 mm below tabletop V-groove seam (-17.5 mm)
MOUNT_PLATE_THICK = 7.5          # rigid backing thickness
MOUNT_CORNER_R = 8.0             # smooth outer corner radius

SPINE_W = 54.0                   # central vertical spine width (along X_vanity)
SPINE_THICK = 15.0               # total spine Y projection (7.5 mm base + 7.5 mm boss)
SPINE_EDGE_R = 4.0

# Waterfall slot stack parameters
BASE_SLOTS = 4                   # initial print-first module
EXT_SLOTS_DEFAULT = 3            # 4 + 3 = 7 total (high carpet margin)
EXT_SLOTS_MAX = 4                # 4 + 4 = 8 total
SLOT_PITCH_Z = 60.0              # vertical spacing between tilted cradle centers
SLOT_TILT_DEG = 25.0             # cradle tilts forward (+X) & downward (-Z) for crest clearance
SLOT_1_Z = -54.0                 # center Z of top slot (centered inside mounting plate)
EXT_JOINT_EXTRA_Z = 42.0         # extra clearance across modular coupler so Slot 5 clears bridge

# Spine <-> Cradle 45-deg dovetail interface (slides along tilted slot axis)
CRADLE_DOVETAIL_W = 14.0         # groove opening width at spine front face (24 mm bottom)
CRADLE_DOVETAIL_DEPTH = 5.0      # pocket depth into spine (leaves 10.0 mm solid back wall)
CRADLE_DOVETAIL_ANGLE = 45.0
CRADLE_DOVETAIL_LEN = 36.0       # engagement length along tilted axis

# Base <-> Extension Modular Coupler (full-thickness X-Y puzzle dovetail + teardrop pin)
COUPLER_H = 20.0                 # vertical engagement height of X-Y puzzle dovetail
COUPLER_NECK_W = 16.0            # neck width at bottom seam (flares 30 deg -> 39 mm head)
COUPLER_PIN_W = 6.0              # 45-deg teardrop locking pin width (mm)
COUPLER_PIN_LEN = 53.0           # spans full 54 mm spine width through coupler neck

# Lower-rail Anti-Peel Standoff Pad
STANDOFF_W = 48.0
STANDOFF_H = 44.0                # fits within 51 mm inset lower rail
STANDOFF_Z_CENTER = -120.0       # aligns with middle of inset lower rail (-94..-145 mm)
STANDOFF_BOSS_DIA = 8.0          # dual alignment pins into blind back pockets of spine_base
STANDOFF_BOSS_DEPTH = 4.5
STANDOFF_BOSS_DX = 14.0

# ---------------------------------------------------------------------------
# Front-Accessible Tiara Cradle Geometry
# ---------------------------------------------------------------------------
# Cradle sits on spine face (Y = SPINE_THICK = 15.0 mm) and projects to +Y.
CRADLE_Y_START = SPINE_THICK     # inner mounting face against spine
CRADLE_HORSESHOE_MID_R = 65.0    # 130 mm mean diameter matches 124-140 mm tiaras
CRADLE_LEDGE_W = 28.0            # 102 mm ID .. 158 mm OD horseshoe rim
CRADLE_OUTER_R = CRADLE_HORSESHOE_MID_R + 0.5 * CRADLE_LEDGE_W  # 79.0 mm (158 mm OD)
CRADLE_INNER_R = CRADLE_HORSESHOE_MID_R - 0.5 * CRADLE_LEDGE_W  # 51.0 mm (102 mm ID)
CRADLE_CENTER_X = 10.0           # front arc center X relative to dovetail center
CRADLE_CENTER_Y = 83.0           # horseshoe center Y relative to spine face (83 - 79 = 4 mm neck)
CRADLE_REAR_TAIL_LEN = 50.0      # straight/tapered side arms behind arch center (to X = -40 mm)
CRADLE_REAR_OUTER_HALF = 72.0    # outer half-width at rear tips (144 mm OD)
CRADLE_REAR_INNER_HALF = 39.0    # inner half-width at rear tips (78 mm ID, catches 85 mm tips)
CRADLE_PLATE_THICK = 4.8         # flat bed-printed cradle floor thickness
CRADLE_LIP_H = 9.0               # smooth front retention lip height (above plate top)
CRADLE_LIP_THICK = 3.8           # front retention lip radial thickness
CRADLE_LIP_ARC_DEG = 130.0       # spans front +/-65 deg around +X crest arc
CRADLE_NECK_W = 38.0             # bridge width from spine tongue into outer horseshoe rim
