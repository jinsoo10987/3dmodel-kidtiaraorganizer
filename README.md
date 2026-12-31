# Kids' Side-Mounted Tiara Organizer (Modular 4 → 7/8 Slots)

Parametric **CadQuery** 3D-printable tiara organizer designed for the **left side** of the **Member's Mark Children's Vanity Set with Light** (Sam's Club `#20217261555`) and printed on a **Bambu Lab H2D** in **Bambu Lab PLA Basic Pink**.

## Features

- **Front-accessible waterfall layout:** Cradles tilt forward `25°` on a single centered vertical column so a child sitting at the front of the vanity sees every crest and can slide any tiara forward with one hand.
- **Modular & expandable (`4 → 7` or `8` slots):** Print and mount the `4`-slot primary spine (`spine_base`) first. Expand downward later by sliding in either the `3`-slot (`spine_ext_3`, `7` total with generous carpet clearance) or `4`-slot (`spine_ext_4`, `8` total) extension rail and locking it with the tool-free `lock_pin` — no unmounting required.
- **Non-destructive 3M tape mount:** Wide `176 × 72 mm` flat backplate bonds cleanly to the flush lower side apron using **3M heavy-duty double-sided tape** (VHB / mounting tape), paired with a lower-rail `standoff_pad` that rests against the recessed lower rail to resist pull-out leverage.
- **Support-free FDM geometry:** Every part prints flat on `Z = 0` with `≤ 45°` overhangs and `0.8 mm` bed chamfers.

---

## Bill of Materials (BOM)

### Printed Parts (Bambu Lab PLA Basic Pink)

| Part (`out/stl/*.stl` or `out/3mf/*.3mf`) | Phase 1 (4 Slots) | Expand to 7 Slots | Expand to 8 Slots | Notes |
| --- | :---: | :---: | :---: | --- |
| `coupon_block` + `coupon_tongue` | 1 pair | — | — | Optional ~15-min tolerance check before full print |
| `spine_base` | 1 | — | — | 4-slot primary spine + `176 × 72 mm` 3M tape plate |
| `standoff_pad` | 1 | — | — | Anti-peel spacer for recessed lower vanity rail |
| `tiara_cradle` | 4 | +3 (7 total) | +4 (8 total) | Slide-on front-accessible horseshoe cradle |
| `spine_ext_3` | — | 1 | — | 3-slot downward extension (recommended carpet margin) |
| `spine_ext_4` | — | — | 1 | 4-slot downward extension (tighter carpet clearance) |
| `lock_pin` | — | 1 | 1 | Tool-free coupler pin |

### Hardware / Adhesives

- **3M VHB / Heavy-Duty Double-Sided Mounting Tape** (`~19–25 mm` wide strips covering the `176 × 72 mm` backplate + optional strip on the rear face of `standoff_pad`).
- Isopropyl alcohol wipe to degrease the vanity side panel before taping.

---

## Bambu Lab H2D Print Settings

- **Filament:** Bambu Lab PLA Basic Pink
- **Nozzle / Layer Height:** `0.4 mm` nozzle, `0.20 mm` layer height
- **Walls / Infill:** `3–4` wall loops, `20%` Gyroid infill (`spine_base`, `spine_ext_*`, `tiara_cradle`)
- **Supports:** **None** (all parts sit flat on `Z = 0` with `45°` dovetails and chamfers)
- **Bed Fit:** All parts fit within the `300 × 320 × 320 mm` H2D dual-nozzle envelope.
- **Ready-to-slice H2D plates (`out/plates/`):**
  - Open **`out/plates/h2d_tiara_organizer_multiplate.3mf`** directly in Bambu Studio for a complete multi-plate H2D project (`0.4 mm` nozzle, `Bambu PLA Basic` Pink, Test Coupon + Phase 1 Base + Phase 2 Extension), or import individual plate `.3mf` files (`h2d_test_coupon_plate.3mf`, `h2d_phase1_4slots_plate*.3mf`, `h2d_expand_3slots_plate*.3mf`, `h2d_expand_4slots_plate*.3mf`, `h2d_full_7slots_plate*.3mf`).

---

## Assembly & Mounting

1. **Test fit (recommended):** Print `coupon_block` and `coupon_tongue` first. The tongue should slide smoothly into the `45°` dovetail pocket by hand with light friction (`0.25 mm` nominal clearance).
2. **Prep & mount `spine_base`:** Clean the **center** of the left vanity side apron (between the front and rear legs, just below the tabletop seam) with alcohol and let dry. Plug `standoff_pad` into the two rear alignment pockets on `spine_base`, apply 3M tape strips across the flat backplate (and optionally `standoff_pad`), and press firmly for `30 s`.
3. **Install cradles:** Slide each `tiara_cradle` forward-and-downward from the rear (`-X`) entry of each `25°` spine slot until it seats flush against the front stop wall.
4. **Expand to 7 or 8 slots later:** Push `spine_ext_3` (or `spine_ext_4`) straight into the bottom `X-Y` puzzle-dovetail pocket of `spine_base` until flush, slide `lock_pin` horizontally from the rear (`+Y`) through the self-supporting bore until the finger tab seats flush, and slide on the remaining cradles.

---

## Regenerating CAD, Running Tests & Live Preview

```bash
# 1. Automated B-rep, H2D bed-fit & collision tests
.venv/bin/python -m unittest discover -s tests -v

# 2. Validate and export STEP / STL / 3MF files into out/
.venv/bin/python export.py

# 3. Live 3D assembly preview in Antigravity OCP CAD Viewer (7 slots default, or pass `4` / `8`)
.venv/bin/python assembly.py
```
