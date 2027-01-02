# Gen 2 — Self-Standing Expandable Kids' Tiara Organizer (`4 → 6 → 8` Slots)

Parametric **CadQuery** 3D-printable floor-standing tiara organizer inspired by **Concept C**, printed in **Bambu Lab PLA Basic Pink (`#F4A6B8`)** on a **Bambu Lab H2D** (`0.4 mm` nozzle) with **zero supports**, and designed to reuse your **calipered `Ø6 mm` fluted wooden furniture dowels (`50 mm` base + `30 mm` upper seams)** and **steel monitor-arm grommet plate**.

## Features

- **Modular `4 → 6 → 8` Slot Expansion (Wooden Dowel Joinery):** Print the `4`-slot starter stand (`~394 mm` tall) first, then stack `2`-slot middle extension segments (`spine_ext_2`) anytime to grow to `6` slots (`~514 mm`, right alongside the `540 mm` vanity tabletop) or `8` slots (`~634 mm`) with an unbroken `60.0 mm` vertical slot pitch and flush outer seams.
- **Detachable Crown-with-Heart-Cutout Top Finial (`crown_finial`):** Five-point rounded princess crown with child-safe `Ø11 mm` pearl tips and a center heart through-cutout that plugs snugly onto the top twin wooden dowels of any spine height.
- **Low-Filament Twin-Prong Open Fork Cradles (`tiara_fork_cradle`):** Open dual-arm curved fork holders cut cradle filament usage by **`~56.6%`** compared to Gen 1's solid horseshoe plates (`23.1 cm³` vs `53.2 cm³`) while keeping front crests (`up to 115 mm`) completely unobstructed.
- **Scalloped Catch-All Floor Base + Sealed Monitor-Plate Ballast Vault (`scalloped_base` + `weight_cover`):** `240 × 264 mm` 12-petal scalloped hair-clip/jewelry tray base on a solid `4.0 mm` floor enclosing a `Ø137 × 18.2 mm` internal weight vault with a custom **`79.4 × 56.1 mm` anti-rattle shield cradle + tapered center pin** sized to your calipered `76.39 × 53.13 × 4.52 mm` steel monitor arm plate (`~107 g`, with extra room around/above it for spare washers or coins), sealed flush by a quarter-turn twist-lock sub-floor cover.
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

- **Fluted Wooden Furniture Dowels (calipered `2027-01-02`, `Ø6.0 mm`):**
  - **Base-to-spine joint (`26.0 mm` blind pockets per side):** `2× Ø6.0 × 50.0 mm` (`49.96 × 5.95 mm` calipered) for maximum bending stiffness at the base pedestal.
  - **Upper spine / extension / crown finial joints (`16.0 mm` blind pockets per side, `9` on hand):** `Ø6.0 × 30.0 mm` (`30.01 × 5.99 mm` calipered):
    - **4-slot starter:** `2` × `50 mm` (base) + `2` × `30 mm` (crown)
    - **6-slot stand:** `2` × `50 mm` (base) + `4` × `30 mm` (`2` extension + `2` crown)
    - **8-slot stand:** `2` × `50 mm` (base) + `6` × `30 mm` (`4` extensions + `2` crown — leaves `3` spare `30 mm` dowels!)
- **Steel Monitor-Arm Grommet Plate** (`76.39 × 53.13 × 4.52 mm` calipered, `~107 g`) — nests inside the `79.4 × 56.1 mm` shield cradle with `~13.7 mm` of vertical headroom left inside the `Ø137 × 18.2 mm` vault for optional spare washers, bolts, or coins.

---

## Fine-Tuning Dowel Fit with the Test Coupon

All dowel and steel-plate dimensions in [params.py](file:///Users/jinsoo/Repos/3dmodel-kidtiaraorganizer/floor_stand/params.py) are caliper-verified (`2027-01-02`) with a snug nominal `DOWEL_CLEARANCE = 0.20 mm` (`6.20 mm` bore) across base, spine, extensions, and crown finial. If you want to dial the press-fit tighter or looser after testing your `50 mm` and `30 mm` dowels in `coupon_block` (`+0.05 / +0.20 / +0.35 mm` horizontal teardrop holes + `+0.20 mm` vertical round hole):

1. Adjust `DOWEL_CLEARANCE` in `floor_stand/params.py`.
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
2. **Load ballast weight:** Drop your `76.4 × 53.1 × 4.5 mm` steel monitor arm plate (face-up or face-down) onto the center locating pin inside the shield cradle on `scalloped_base` (optionally add extra coins/washers around or above it). Drop `weight_cover` into the 3 wide bayonet notches and twist `60°` until flush at `Z = 26 mm`.
3. **Assemble starter tower:** Push `2` **`Ø6 × 50 mm`** wooden dowels into the `26 mm`-deep vertical sockets in `scalloped_base`'s rear pedestal, seat `spine_lower_4` flush over them, insert `2` **`Ø6 × 30 mm`** dowels into the `16 mm`-deep top bores of `spine_lower_4`, and press `crown_finial` flush on top.
4. **Install fork cradles:** Slide each `tiara_fork_cradle` horizontally from the right (`+X`) side of the spine until it seats flush against the internal stop wall (centered symmetrically at `X = 0`).
5. **Expand (`4 → 6 → 8` slots):** Lift `crown_finial` off the top `30 mm` dowels, drop `spine_ext_2` onto the dowels, add `2` **`Ø6 × 30 mm`** dowels into its top face, re-seat `crown_finial`, and slide in `2` more cradles.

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
