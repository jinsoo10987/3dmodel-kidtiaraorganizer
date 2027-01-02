# Gen 2 — Self-Standing Expandable Kids' Tiara Organizer (`4 → 6 → 8` Slots)

Parametric **CadQuery** 3D-printable floor-standing tiara organizer inspired by **Concept C**, printed in **Bambu Lab PLA Basic Pink (`#F4A6B8`)** on a **Bambu Lab H2D** (`0.4 mm` nozzle) with **zero supports**, and designed to reuse your **7 fluted wooden furniture dowels** and **steel monitor-arm grommet plate**.

## Features

- **Modular `4 → 6 → 8` Slot Expansion (Wooden Dowel Joinery):** Print the `4`-slot starter stand (`~394 mm` tall) first, then stack `2`-slot middle extension segments (`spine_ext_2`) anytime to grow to `6` slots (`~514 mm`, right alongside the `540 mm` vanity tabletop) or `8` slots (`~634 mm`) with an unbroken `60.0 mm` vertical slot pitch and flush outer seams.
- **Detachable Crown-with-Heart-Cutout Top Finial (`crown_finial`):** Five-point rounded princess crown with child-safe `Ø11 mm` pearl tips and a center heart through-cutout that plugs onto the top twin wooden dowels of any spine height.
- **Low-Filament Twin-Prong Open Fork Cradles (`tiara_fork_cradle`):** Open dual-arm curved fork holders cut cradle filament usage by **`~56.6%`** compared to Gen 1's solid horseshoe plates (`23.1 cm³` vs `53.2 cm³`) while keeping front crests (`up to 115 mm`) completely unobstructed.
- **Scalloped Catch-All Floor Base + Sealed Monitor-Plate Ballast Vault (`scalloped_base` + `weight_cover`):** `240 × 264 mm` 12-petal scalloped hair-clip/jewelry tray base on a solid `4.0 mm` floor enclosing a `Ø137 × 18.2 mm` internal weight vault with a custom **`83.0 × 58.2 mm` anti-rattle shield cradle + tapered center pin** sized to your `80.0 × 55.2 mm` steel monitor arm plate (with extra room around/above it for spare washers or coins), sealed flush by a quarter-turn twist-lock sub-floor cover.
- **100% Support-Free FDM Geometry:** Every part prints flat on `Z = 0` with `≤ 45°` overhangs (`270°` teardrop horizontal dowel bores, `25°` angle-compensated cradle dovetails yielding exact `45°` spine slots, and `45°` bayonet lid lugs).

---

## Bill of Materials (BOM)

### Printed Parts (Bambu Lab PLA Basic Pink)

| Part (`floor_stand/out/stl/*.stl` or `3mf/*.3mf`) | Starter (4 Slots) | +2-Slot Add-On | Full 6 Slots | Full 8 Slots | Notes |
| --- | :---: | :---: | :---: | :---: | --- |
| `coupon_block` + `coupon_tongue` | 1 pair | — | 1 pair | 1 pair | ~15-min cradle + 3-clearance dowel gauge |
| `scalloped_base` | 1 | — | 1 | 1 | `240 × 264 × 58 mm` scalloped tray + ballast vault |
| `weight_cover` | 1 | — | 1 | 1 | Flush quarter-turn twist-lock sub-floor lid |
| `spine_lower_4` | 1 | — | 1 | 1 | `4`-slot primary spine (`52 × 250 × 18 mm`) |
| `spine_ext_2` | — | 1 | 1 | 2 | Stackable `+2`-slot module (`52 × 120 × 18 mm`) |
| `crown_finial` | 1 | — | 1 | 1 | Detachable crown-heart top cap (`107 × 86 × 18 mm`) |
| `tiara_fork_cradle` | 4 | +2 | 6 | 8 | Low-filament twin-prong curved fork holder |

### Reused Hardware

- **Fluted Wooden Furniture Dowels** (`~1.25"–1.50"` / `32–38 mm` long, estimated `Ø8.0 × 35.0 mm` in `params.py`):
  - **4-slot starter:** `4` dowels (`2` base + `2` crown)
  - **6-slot stand:** `6` dowels (`2` base + `2` extension + `2` crown — leaves `1` spare dowel out of `7` for the test coupon!)
  - **8-slot stand:** `8` dowels (`4` seams × `2`; or `7` dowels using `1` dowel in the lightweight top finial)
- **Steel Monitor-Arm Grommet Plate** (`80.0 × 55.2 mm` measured, clears up to `18.0 mm` stamped height) — plus optional spare washers, bolts, or coins in the surrounding `Ø137 × 18.2 mm` vault space.

---

## Updating Exact Dowel Measurements Later

`DOWEL_DIA` and `DOWEL_LEN` in [params.py](file:///Users/jinsoo/Repos/3dmodel-kidtiaraorganizer/floor_stand/params.py) are tagged `# UNVERIFIED`. Once you caliper your dowels:

1. Update `DOWEL_DIA` (and `DOWEL_LEN` / `DOWEL_CLEARANCE` after testing `coupon_block`) in `floor_stand/params.py`.
2. Re-run tests and re-export every part and H2D plate in one command:
   ```bash
   .venv/bin/python -m unittest discover -s floor_stand/tests -v && .venv/bin/python floor_stand/export.py
   ```

---

## Bambu Lab H2D Print Settings

- **Filament:** Bambu Lab PLA Basic Pink (`#F4A6B8`)
- **Nozzle / Layer Height:** `0.4 mm` nozzle, `0.20 mm` layer height
- **Walls / Infill:** `4` wall loops, `20%` Gyroid infill (preconfigured in `h2d_floor_tiara_stand_multiplate.3mf`)
- **Supports:** **None** (all `8` parts sit flat on `Z = 0` with `0.00 mm²` `> 50°` overhangs)
- **Ready-to-slice H2D plates (`floor_stand/out/plates/`):**
  - Open **`floor_stand/out/plates/h2d_floor_tiara_stand_multiplate.3mf`** directly in Bambu Studio (Test Coupon + Starter 4-Slot Stand + `+2`-Slot Add-On Pack), or import individual plate `.3mf` files (`h2d_test_coupon_plate.3mf`, `h2d_starter_4slots_plate*.3mf`, `h2d_expand_2slots_plate.3mf`, `h2d_full_6slots_plate*.3mf`, `h2d_full_8slots_plate*.3mf`).

---

## Assembly & Expansion

1. **Test fit (`coupon_block` + `coupon_tongue`):** Slide `coupon_tongue` into the stopped `20°` slot and test one wooden dowel in the three horizontal teardrop test holes (`+0.05` press, `+0.20` nominal, `+0.35` slip) and the top vertical round hole.
2. **Load ballast weight:** Drop your `80 × 55 mm` steel monitor arm plate (face-up or face-down) onto the center locating pin inside the shield cradle on `scalloped_base` (optionally add extra coins/washers around it). Drop `weight_cover` into the 3 wide bayonet notches and twist `60°` until flush at `Z = 26 mm`.
3. **Assemble starter tower:** Push `2` wooden dowels into the top of `scalloped_base`'s rear pedestal, seat `spine_lower_4` flush over them, insert `2` dowels into the top of `spine_lower_4`, and press `crown_finial` flush on top.
4. **Install fork cradles:** Slide each `tiara_fork_cradle` horizontally from the right (`+X`) side of the spine until it seats flush against the internal stop wall (centered symmetrically at `X = 0`).
5. **Expand (`4 → 6 → 8` slots):** Lift `crown_finial` off the top dowels, drop `spine_ext_2` onto the dowels, add `2` dowels into its top face, re-seat `crown_finial`, and slide in `2` more cradles.

---

## Regenerating CAD, Running Tests & Live Preview

Run from the repository root using the shared `.venv`:

```bash
# 1. Automated B-rep, overhang, monitor-plate nest, dowel range, 4->6->8 & plate tests
.venv/bin/python -m unittest discover -s floor_stand/tests -v

# 2. Validate and export STEP / STL / 3MF deliverables and H2D plates into floor_stand/out/
.venv/bin/python floor_stand/export.py

# 3. Live 3D assembly preview in Antigravity OCP CAD Viewer (pass 4, 6 [default], or 8)
.venv/bin/python floor_stand/assembly.py 6
```
