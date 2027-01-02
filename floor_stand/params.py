"""Single source of truth for Gen 2 Self-Standing Expandable Floor Stand (mm).

Provenance tags:
- `# measured YYYY-MM-DD`: Derived from calibrated reference photos (ID-1 card or mat ruler).
- `# UNVERIFIED`: Estimated or assumed value pending direct caliper check.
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
# Vanity Context (Member's Mark Kids' Vanity #20217261555, for scale reference)
# ---------------------------------------------------------------------------
VANITY_UPPER_BOX_H = 93.5        # measured 2026-12-30
VANITY_SIDE_DEPTH = 284.0        # measured 2026-12-30
VANITY_CARPET_DROP = 540.0       # UNVERIFIED (~520-560 mm tabletop top to carpet)

# ---------------------------------------------------------------------------
# Measured Tiara Envelope (7 tiaras + tall heart-gem tiara, 2026-12-30)
# ---------------------------------------------------------------------------
TIARA_MAX_OUTER_W = 140.0        # measured 2026-12-30 (Elsa molded flange widest; most 128-132)
TIARA_MIN_OUTER_W = 124.0        # measured 2026-12-30
TIARA_TIP_OPENING_MIN = 85.0     # measured 2026-12-30 (most 85-88; Elsa 101)
TIARA_INNER_ARCH_W = 122.0       # measured 2026-12-30
TIARA_STD_DEPTH = 128.0          # measured 2026-12-30 (123-130 mm standard hoops)
TIARA_MAX_DEPTH = 166.0          # measured 2026-12-30 (forward-leaning Elsa crest)
TIARA_STD_CREST_H = 80.0         # measured 2026-12-30 (~67-85 mm)
TIARA_MAX_CREST_H = 115.0        # UNVERIFIED (~100-115 mm tall heart-gem tiara)
TIARA_BAND_THICK_MAX = 6.0       # measured 2026-12-30
TIARA_BAND_HEIGHT_MAX = 12.0     # measured 2026-12-30

# ---------------------------------------------------------------------------
# Tolerances & FDM Design Rules (PLA Basic Pink, 0.4 mm nozzle)
# ---------------------------------------------------------------------------
DOVETAIL_CLEARANCE = 0.25        # per mating face (0.20-0.30 mm target)
SLIP_CLEARANCE = 0.35            # loose slip fit
BED_CHAMFER = 0.8                # 45-deg bottom bed chamfer against elephant's foot
CHILD_EDGE_FILLET = 4.0          # smooth rounded exposed edges

# ---------------------------------------------------------------------------
# Fluted Wooden Furniture Dowel Joinery (calipered 2027-01-02)
# ---------------------------------------------------------------------------
DOWEL_DIA = 6.0                  # measured 2027-01-02 (calipered 5.95-5.99 mm fluted furniture dowels)
DOWEL_BASE_LEN = 50.0            # measured 2027-01-02 (calipered 49.96 mm; 2x at base <-> spine_lower_4)
DOWEL_LEN = 30.0                 # measured 2027-01-02 (calipered 30.01 mm; 9 on hand for upper seams)
DOWEL_CLEARANCE = 0.20           # snug hand-press fit on fluted wood ribs (6.20 mm bore)
DOWEL_BASE_HOLE_DEPTH = 26.0     # 52.0 mm combined depth at base seam (25 mm/side + 1 mm relief)
DOWEL_HOLE_DEPTH = 16.0          # 32.0 mm combined depth at upper seams (15 mm/side + 1 mm relief)
DOWEL_PAIR_SPAN_X = 28.0         # twin dowels at X = -14.0 and +14.0 mm inside 52x18 mm spine
DOWEL_CHAMFER = 0.9              # 45-deg entry lead-in chamfer on vertical base sockets

# ---------------------------------------------------------------------------
# Measured Monitor-Arm Steel Grommet Plate (calipered 2027-01-02)
# ---------------------------------------------------------------------------
MONITOR_PLATE_W = 76.39          # measured 2027-01-02 (calipered width)
MONITOR_PLATE_D = 53.13          # measured 2027-01-02 (calipered front-to-back depth)
MONITOR_PLATE_THICK = 4.52       # measured 2027-01-02 (calipered solid steel thickness; ~107 g)
MONITOR_PLATE_SQ_HOLE = 6.15     # measured 2027-01-02 (~6.15 mm center square carriage hole)
MONITOR_PLATE_SQ_OFFSET_Y = 1.9  # measured 2027-01-02 (+1.9 mm toward wide top edge)
MONITOR_NEST_CLEARANCE = 1.5     # per-side anti-rattle drop-in clearance (79.39 x 56.13 mm pocket)
MONITOR_NEST_RIM_H = 6.0         # retaining shield rib height on Z=4.0 vault floor
MONITOR_NEST_RIM_WALL = 2.8      # retaining shield wall thickness
MONITOR_NEST_PIN_BASE_DIA = 4.6  # tapered center pin base diameter (< 6.15 mm square hole)
MONITOR_NEST_PIN_TOP_DIA = 3.8   # tapered center pin tip diameter
MONITOR_NEST_PIN_H = 8.0         # center pin height above vault floor (Z = 4..12 mm)

# ---------------------------------------------------------------------------
# Flower-Scalloped Catch-All Base & Sealed Twist-Lock Ballast Vault
# ---------------------------------------------------------------------------
BASE_OUTER_W = 240.0             # X in [-120, +120] mm (fits 300x320 mm H2D bed cleanly)
BASE_OUTER_D = 264.0             # Y in [-132, +132] mm
BASE_SCALLOP_LOBES = 12          # 12-petal flower scallop contour
BASE_SCALLOP_DEPTH = 9.0         # valley indentation depth from outer crest
BASE_FLOOR_THICK = 4.0           # continuous solid Z=0 bottom floor on carpet
WEIGHT_POCKET_CLEAR_DIA = 137.0  # accepts Ø136 mm discs or monitor plate + spare washers
WEIGHT_POCKET_CLEAR_H = 18.2     # Z = 4.0 .. 22.2 mm (>= 18.0 mm vertical clearance)
WEIGHT_POCKET_CENTER_Y = -26.0   # centered in front dish ahead of spine gussets
WEIGHT_COVER_THICK = 3.8         # flush top at Z = 26.0 mm tray deck (22.2 + 3.8 = 26.0)
WEIGHT_COVER_DISC_R = 70.05      # main flush disc radius inside 70.45 mm upper bore
WEIGHT_COVER_LIP_R = 70.45       # inner bayonet lip radius on base at Z=26.0
WEIGHT_COVER_SEAT_R = 73.0       # outer bayonet seat radius on base at Z=22.2..23.45
WEIGHT_COVER_EAR_R = 72.45       # cover bayonet ear outer radius
WEIGHT_COVER_LUG_CLEAR_Z = 1.25  # vertical lug groove height Z = 22.2 .. 23.45 mm
WEIGHT_COVER_EAR_BASE_H = 1.10   # vertical ear skirt Z_cover = 0 .. 1.10 mm
BASE_TRAY_FLOOR_Z = 26.0         # smooth catch-all jewelry/hair-clip floor
BASE_RIM_H = 32.0                # 6.0 mm deep catch-all dish rim
BASE_RIM_WALL = 7.0              # outer scalloped rim wall thickness
BASE_PEDESTAL_TOP_Z = 58.0       # flush butt seam with spine_lower_4 (dowel bores Z=32..58)

# ---------------------------------------------------------------------------
# Modular Spine Stack (4 -> 6 -> 8 slots via stackable 2-slot extensions)
# ---------------------------------------------------------------------------
SPINE_W = 52.0                   # X in [-26, +26] (< 85 mm min tiara rear tip opening)
SPINE_THICK = 18.0               # Y in [SPINE_FRONT_Y, SPINE_FRONT_Y + 18.0]
SPINE_FRONT_Y = 66.0             # leaves 48 mm rear heel (+84..+132) and 198 mm front deck
SPINE_CENTER_Y = SPINE_FRONT_Y + 0.5 * SPINE_THICK  # +75.0 mm
SPINE_EDGE_R = 4.0

STARTER_SLOTS = 4                # initial 4-slot floor tower (~394 mm tall w/ crown finial)
EXT_SLOTS = 2                    # stackable +2 module (4 -> 6 -> 8 slots)
SLOT_1_Z = 98.0                  # lowest slot center (40 mm above base seam at Z=58)
SLOT_PITCH_Z = 60.0              # uniform 60.0 mm across all seams
SLOT_TILT_DEG = 20.0             # forward-downward waterfall tilt
SPINE_SEAM_OFFSET_Z = 30.0       # top seam sits +30 mm above highest slot (mid-pitch)

# Angle-compensated front cradle slide-in dovetail (alpha + tilt = 45.0 deg exact)
CRADLE_DOVETAIL_OPEN_H = 14.0
CRADLE_DOVETAIL_DEPTH = 5.5
CRADLE_DOVETAIL_ANGLE_DEG = 45.0 - SLOT_TILT_DEG  # 25.0 deg -> 45.0 deg exact in spine frame
CRADLE_DOVETAIL_W = 38.0         # stopped horizontal slide-in engagement width

# ---------------------------------------------------------------------------
# Low-Filament Twin-Prong Curved Open Fork Cradle
# ---------------------------------------------------------------------------
FORK_ARM_THICK = 5.6             # flat bed-printed arm thickness
FORK_ARM_WIDTH = 11.0            # slender, creep-free PLA twin-prong arm width
FORK_MAX_OUTER_SPAN = 128.0      # supports 124-140 mm tiaras along curved side arms
FORK_TIP_OUTER_SPAN = 112.0      # outer span at front tips (Y = 96 mm)
FORK_FORWARD_REACH = 96.0        # forward projection from spine front face
FORK_TIP_HOOK_H = 10.0           # smooth upturned front retention post height above arm top

# ---------------------------------------------------------------------------
# Detachable Crown-with-Heart-Cutout Top Finial
# ---------------------------------------------------------------------------
FINIAL_BODY_H = 85.5             # height above top spine seam (~394 / ~514 / ~634 mm total)
FINIAL_COLLAR_H = 22.0           # straight 52 mm base collar housing 20 mm dowel bores
FINIAL_PEARL_R = 5.5             # child-safe rounded pearl tips on all 5 crown peaks
FINIAL_TRIM_RELIEF = 1.5         # subtle raised front headband bar (0-deg bed overhang)
