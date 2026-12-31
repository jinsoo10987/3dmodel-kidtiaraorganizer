# AGENTS.md — AI Agent & CAD Engineering Rules

Technical rules, geometric constraints, and CadQuery conventions for AI agents working in this repository.

---

## 1. Project Scope

Generate parametric **CadQuery** 3D-printable models (`.step`, `.stl`, `.3mf`) for a **kids' tiara organizer/holder** that mounts to the **side of a kids' vanity** and keeps tiaras **accessible from the front**.

All geometry is generated **from code in `params.py` and `parts/`**. Never hand-edit files in `out/`; modify source parameters/builders and re-export via `export.py`.

---

## 2. Target Printer, Material & Environment

- **Printer:** Bambu Lab H2D (`0.4 mm` nozzle)
  - Single-nozzle build volume: `325 × 320 × 325 mm`
  - Dual-nozzle envelope: `300 × 320 × 320 mm` (preferred conservative max envelope)
- **Filament:** **Bambu Lab PLA Basic Pink** (single-color primary build to match the pink vanity; optional white/silver accent if dual-nozzle is used later)
- **Slicer:** Bambu Studio (`.3mf` / `.stl` exports)
- **OS & IDE:** macOS, Antigravity with the **OCP CAD Viewer** extension (`ocp_vscode`)
- **Python environment:** Project-local `.venv` (Python `3.12`, `cadquery==2.8.0`, `ocp-vscode==4.4.0`, configured in `.vscode/settings.json`). Never use system `/usr/bin/python3`.

---

## 3. Physical & Design Constraints

### Vanity & Mounting Context
- **Vanity Model:** Member's Mark Children's Vanity Set with Light (Sam's Club item `#20217261555`)
  - Listed overall dimensions: `26.57" L × 14.53" W × 39.45" H` (`~675 × 369 × 1002 mm`)
- **Observed Vanity Geometry & Measured Left Side Envelope (from ID-1 card `85.60 × 53.98 mm` photos, 2026-12-30):**
  - **Flush upper side box (no side overhang):** The tabletop slab (`~17–18 mm` thick) sits **flush** with the flat vertical side apron panel (`~76 mm` tall) across a shallow chamfered seam, giving a flat vertical mounting face **`~93–94 mm` tall × `~278–291 mm` deep** front-to-back.
  - **Front drawer & leg clearance:** Front pull-out drawer opens straight forward; tapered front/rear corner legs sit beneath the upper box with **`~210–220 mm`** clear horizontal span between them and an inset lower rail (`~51 mm` tall, recessed `~25–30 mm` inward).
  - **Vertical drop to carpet:** Tabletop-to-carpet height is **`~520–560 mm`** (`~425–465 mm` below the `~93–94 mm` upper side box; confirmed `2026-12-30`), so the downward extension supports `3` additional slots (`7` total) or `4` (`8` total) depending on chosen slot pitch and floor margin.
  - **Wall & room clearance:** Rear wall sits **`~68–75 mm`** behind the back edge of the vanity; the left side faces openly into the room.
  - Upper tabletop holds a side drawer box with a round knob in front of the tri-fold lighted mirror wing.
- **Mounting Requirements:**
  - **Location:** **Left side panel** (as photographed), **horizontally centered ("in the middle")** within the `~210–220 mm` leg opening / `~278–291 mm` side depth, clear of the front drawer travel, tabletop surface, corner legs, and rear wall.
  - **Access direction:** **Front-accessible** — a child sitting or standing at the front of the vanity must be able to slide or lift a tiara out toward the front and put it back easily with one hand.
  - **Mounting method (3M strong double-sided tape):** Wide, flat, smooth backplate sized for **3M heavy-duty double-sided tape** (e.g., 3M VHB / strong mounting tape) on the `~76 mm` flat lower side apron (or full `~93–94 mm` flush side face), paired with an optional lower stand-off pad/brace resting against the inset lower rail (`~25–30 mm` setback) so downward `4 → 8` extensions resist pull-out leverage without peeling the tape.

### Tiara Geometry & Storage Requirements
- **Target capacity & layout:** **Single-column tilted "waterfall" stack, modular & expandable (`4` initial slots, expandable downward to `7–8` slots)** — start with a centered 4-slot primary mounting rail + 4 cradles, then extend downward via an interlocking extension segment (`3` or `4` additional slots, keeping `7` total if `8` approaches the carpet) without unmounting the first segment.
- **Observed Tiara Style & Measured Envelope (from 7-tiara photo w/ ID-1 card `85.60 × 53.98 mm`, 2026-12-30):**
  - Kids' costume/princess tiaras (thin wire/plastic headbands plus molded Frozen Elsa snowflake crown and pink-feather tiara) with curved U-shaped headband bases, no long side combs visible, and ornate front crests.
  - **Outer headband width (side-to-side):** `124 – 140 mm` (most `~128 – 132 mm`; molded Elsa flange `~140 mm`)
  - **Back tip-to-tip opening:** `85 – 101 mm` (most `~85 – 88 mm`; Elsa `~101 mm`)
  - **Inner arch width (widest span):** `~118 – 126 mm`
  - **Front-to-back depth:** `123 – 166 mm` (standard `~123 – 130 mm`; forward-leaning crests up to `~143 – 166 mm`)
  - **Crest height:** `~67 – 85 mm` measured on Elsa/standard tiaras (up to `~100 – 115 mm` for the tall dual-heart-gem tiara; confirmed `2026-12-30` that no tiaras exceed `140 mm` width or `~115 mm` height)
  - **Band profile:** Thin metal/plastic bands (`~2–4 mm` thick × `~4–7 mm` tall); molded Elsa band (`~4–6 mm` thick × `~8–12 mm` tall); pink feather trim (`~25–30 mm` front flare)
- **Functional Guidelines:**
  - Support the tiara evenly along its curved band/arms (or inner arch) rather than hanging by fragile decorative peaks.
  - Include a `25°` forward-downward waterfall tilt paired with a `9.0 mm` rounded front retention lip so tiaras stay seated when the front drawer opens/closes, tall crests lean forward clear of the cradle above, and one-handed front removal stays effortless.
  - Leave enough vertical/horizontal spacing between slots (if multi-tiara) so tall front crests do not collide or snag gems.

### Design-for-FDM & PLA Rules
- **Print orientation:** Z-up, sitting continuously flat on `Z = 0` (`bb.zmin == 0.0 ± 1e-3`, zero floating regions/cantilevers) with `≤ 45°` overhangs (use `45°` self-supporting pentagon/teardrop horizontal holes, `45°` conical blind-pocket roofs, and `0.8 mm × 45°` bed chamfers instead of bottom fillets).
- **Modular / split-part architecture:** Use a full-thickness (`15 mm`) **modular mounting spine** (`4` slots on `spine_base` ≤ `300 mm`, extended downward via `spine_ext_3` or `spine_ext_4` using a `30°` `X-Y` puzzle-dovetail + tool-free horizontal `45°` pentagon `lock_pin`) and **slide-on half-dovetail tiara cradles** (`0°` flat bed bottom + `45°` upper flank) so every part prints flat without supports, tolerances can be tuned independently, and the user can print **4 slots first** and later expand to **7–8 slots** without removing the mounted base rail.
- **PLA strength & creep:** Avoid thin cantilevered snap tabs under sustained load. Use `≥ 2.8–3.2 mm` wall/rib thickness on load-bearing brackets and generous fillets/gussets at inside corners.
- **Clearances & tolerances:**
  - Sliding / dovetail interlocking joints: `0.25 mm` nominal clearance per mating face (`0.20–0.30 mm` range)
  - Loose slip / drop-in fits: `0.40 mm` clearance
  - Include **test-fit coupon parts** (`parts/test_fit_coupon.py`: `coupon_block` + `coupon_tongue`) for joint verification before full prints.
- **Child-safe ergonomics:** Round exposed corners and edges (`4–8 mm` corner radii on plates/arms, `1.2 mm` fillets on the `3.8 mm` front lip). Avoid sharp points or pinch hazards.

---

## 4. Repository Layout & Coding Conventions

Target repository structure (mirroring the `3dmodel-slidercamerarail` CadQuery workflow):

```
README.md              # User-facing overview, BOM, printing & assembly guide
AGENTS.md              # Agent rules, CAD constraints & conventions (this file)
params.py              # Single source of truth for dimensions, tolerances & clearances (mm)
parts/                 # Printable part builders exposing make_<part>(**overrides) -> cq.Workplane
  __init__.py
  spine.py             # `make_spine_base`, `make_spine_ext`, `make_lock_pin`, `make_standoff_pad`
  tiara_cradle.py      # `make_tiara_cradle` open-center horseshoe cradle
  test_fit_coupon.py   # `make_coupon_block` + `make_coupon_tongue` calibration parts
assembly.py            # `make_assembly()`, live `ocp_vscode` preview
pack_plates.py         # 2D MaxRects H2D plate packer & Bambu Studio multi-plate `.3mf` writer
export.py              # Validates & exports STEP / STL / 3MF + packed plates into `out/`
tests/
  test_tiara_organizer.py # B-rep, H2D bed-fit, zero-floating-region, crest & vanity clearances
  test_plate_packing.py   # Packed .3mf XML, watertightness, Z=0 & non-overlap checks
out/                   # Generated `step/`, `stl/`, `3mf/`, and `plates/` files (git-ignored)
```

### Coding Rules
- **Units & provenance:** Millimetres (`IN = 25.4`). Never hardcode magic dimensions in `parts/` — read from `params.py` or a named override. Tag any estimated values in `params.py` with `# UNVERIFIED` and replace with `# measured YYYY-MM-DD` once physically calipered.
- **No import side effects:** Keep `show(...)` calls under `if __name__ == "__main__":`.
- **Rigid assembly transforms only:** Keep `assembly.py` placement transforms as pure rigid rotations (`det = +1`) + translations.
- **B-rep & bed-fit verification:** Every exported solid must be a single valid B-rep (`wp.val().isValid() and len(wp.solids().vals()) == 1`) sitting on `Z = 0` and fitting inside the Bambu Lab H2D envelope (`300 × 320 × 320 mm` conservative / `325 × 320 × 325 mm` single-nozzle).

---

## 5. Verification & Export Workflow

Once `params.py`, `parts/`, `assembly.py`, `export.py`, and `tests/` are scaffolded:

```bash
# 1. Automated B-rep, H2D bed-fit & clearance tests
.venv/bin/python -m unittest discover -s tests -v

# 2. Validate and export STEP / STL / 3MF deliverables into out/
.venv/bin/python export.py

# 3. Live preview in Antigravity OCP CAD Viewer
.venv/bin/python assembly.py
```
