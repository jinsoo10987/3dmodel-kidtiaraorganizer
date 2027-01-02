# AGENTS.md — AI Agent & CAD Engineering Rules

Technical rules, geometric constraints, and CadQuery conventions for AI agents working in this repository.

---

## 1. Project Scope

Generate parametric **CadQuery** 3D-printable models (`.step`, `.stl`, `.3mf`) for two generations of a **kids' tiara organizer/holder**:

1. **`vanity_mount/` (Gen 1):** Side-mounted (`3M` VHB tape) modular `4 → 7` slot waterfall organizer attached to the left side of a kids' vanity.
2. **`floor_stand/` (Gen 2, Active):** Self-standing floor modular `4 → 6 → 8` slot waterfall organizer featuring a detachable crown-with-heart-cutout finial, low-filament twin-prong open fork cradles, twin wooden furniture dowel joinery, and a scalloped catch-all tray base with a hidden twist-lock ballast vault sized for a spare steel monitor-arm grommet plate.

All geometry is generated **from code in `<design>/params.py` and `<design>/parts/`**. Never hand-edit files in `out/`; modify source parameters/builders and re-export via `<design>/export.py`.

---

## 2. Target Printer, Material & Environment

- **Printer:** Bambu Lab H2D (`0.4 mm` nozzle)
  - Single-nozzle build volume: `325 × 320 × 325 mm`
  - Dual-nozzle envelope: `300 × 320 × 320 mm` (preferred conservative max envelope)
- **Filament:** **Bambu Lab PLA Basic Pink (`#F4A6B8`)**
- **Slicer:** Bambu Studio (`.3mf` / `.stl` exports)
- **OS & IDE:** macOS, Antigravity with the **OCP CAD Viewer** extension (`ocp_vscode`)
- **Python environment:** Shared root `.venv` (Python `3.12`, `cadquery==2.8.0`, `ocp-vscode==4.4.0`, configured in `.vscode/settings.json`). Never use system `/usr/bin/python3`.

---

## 3. Physical & Design Constraints

### Measured Tiara Envelope (from 7-tiara photo w/ ID-1 card `85.60 × 53.98 mm`, 2026-12-30)
- Kids' costume/princess tiaras (thin wire/plastic headbands plus molded Frozen Elsa snowflake crown and pink-feather tiara) with curved U-shaped headband bases and ornate front crests.
- **Outer headband width:** `124 – 140 mm` (most `~128 – 132 mm`; molded Elsa flange `~140 mm`)
- **Back tip-to-tip opening:** `85 – 101 mm` (most `~85 – 88 mm`; Elsa `~101 mm`)
- **Inner arch width:** `~118 – 126 mm`
- **Front-to-back depth:** `123 – 166 mm` (standard `~123 – 130 mm`; forward-leaning crests up to `~143 – 166 mm`)
- **Crest height:** `~67 – 85 mm` standard; up to `~100 – 115 mm` for the tall dual-heart-gem tiara
- **Band profile:** `2–6 mm` thick × `4–12 mm` tall

### Vanity Context (Member's Mark Children's Vanity Set `#20217261555`)
- Listed dimensions: `26.57" L × 14.53" W × 39.45" H` (`~675 × 369 × 1002 mm`)
- Left side upper flush box: `~93–94 mm` tall (`~17.5 mm` tabletop + `~76 mm` flat apron) × `~284 mm` deep; `~215 mm` clear span between legs; inset lower rail (`~51 mm` tall, recessed `~27 mm`); tabletop-to-carpet drop `~540 mm` (`~520–560 mm`).

### Gen 2 Reused Hardware (`floor_stand/`)
- **Steel monitor-arm grommet plate (calipered 2027-01-02):** `76.39 × 53.13 × 4.52 mm` solid flat tapered shield steel plate (`~107 g`), `~6.15 mm` center square carriage-bolt hole (`+1.9 mm` toward wide top edge), three `Ø8.2 mm` countersunk outer holes. Nested rattle-free inside the `79.39 × 56.13 mm` shield cradle on the solid `4.0 mm` floor of the `Ø137.0 × 18.2 mm` twist-lock ballast vault beneath `weight_cover`.
- **Fluted wooden furniture dowels (calipered 2027-01-02, `DOWEL_DIA = 6.0`):** Twin dowels (`X = ±14.0 mm`) join every horizontal seam — `2× Ø6.0 × 50.0 mm` (`49.96 × 5.95 mm` calipered, `26.0 mm`-deep blind pockets per side = `52.0 mm` combined) at the high-load `scalloped_base ↔ spine_lower_4` base seam, and `Ø6.0 × 30.0 mm` (`30.01 × 5.99 mm` calipered, `9` on hand, `16.0 mm`-deep blind pockets per side = `32.0 mm` combined) across upper `spine_lower_4 ↔ spine_ext_2 ↔ crown_finial` seams.

### Design-for-FDM & PLA Rules
- **Print orientation:** Z-up, sitting continuously flat on `Z = 0` (`bb.zmin == 0.0 ± 1e-3`, zero floating regions) with `≤ 45°` overhangs (use `270°` circular + `45°` teardrop horizontal dowel bores, `45°` bayonet cones, angle-compensated `α + θ = 45°` dovetail slots, and `0.8 mm × 45°` bed chamfers instead of bottom fillets).
- **PLA strength & child safety:** `≥ 2.8–3.2 mm` load-bearing walls/ribs, generous fillets/gussets, rounded exposed corners and crown pearl tips (`R = 4–6 mm`).
- **Tolerances:** Sliding dovetails `0.25 mm` per mating face; fluted wooden dowel bores `0.20 mm` nominal (`coupon_block` provides `+0.05 / +0.20 / +0.35 mm` test holes).

---

## 4. Repository Layout & Coding Conventions

```
README.md                        # Top-level index comparing Gen 2 (floor_stand/) & Gen 1 (vanity_mount/)
AGENTS.md                        # Shared agent rules, CAD constraints & conventions
floor_stand/                     # Gen 2: Self-standing expandable floor stand (4 -> 6 -> 8 slots)
  README.md
  params.py                      # Single source of truth (mm), with `# measured` / `# UNVERIFIED` tags
  parts/                         # base.py, spine.py, finial.py, cradle.py, test_fit_coupon.py
  assembly.py                    # Rigid det=+1 assembly (4, 6, or 8 slots) + ocp_vscode preview
  pack_plates.py                 # 2D MaxRects H2D plate packer & Bambu Studio multi-plate `.3mf`
  export.py                      # Validates & exports STEP / STL / 3MF + plates into floor_stand/out/
  tests/                         # test_floor_stand.py, test_plate_packing.py
  out/                           # Generated deliverables (git-ignored)
vanity_mount/                    # Gen 1: Vanity left-side 3M-tape mount (4 -> 7 slots)
  README.md
  params.py
  parts/                         # spine.py, tiara_cradle.py, test_fit_coupon.py
  assembly.py
  pack_plates.py
  export.py
  tests/                         # test_tiara_organizer.py, test_plate_packing.py
  out/                           # Generated deliverables (git-ignored)
```

### Coding Rules
- **Units & provenance:** Millimetres (`mm`). Never hardcode magic dimensions in `parts/`; read from `params.py` or named overrides. Tag estimated values `# UNVERIFIED` and update to `# measured YYYY-MM-DD` once calipered.
- **No import side effects:** Keep `show(...)` calls under `if __name__ == "__main__":`.
- **Rigid assembly transforms only:** Pure rigid rotations (`det = +1`) + translations.
- **B-rep & bed-fit verification:** Every exported solid must be a single valid B-rep (`wp.val().isValid() and len(wp.solids().vals()) == 1`) sitting on `Z = 0` inside `300 × 320 × 320 mm` with `< 1.0 mm²` of `> 50°` overhang area.

---

## 5. Verification & Export Workflow

```bash
# Gen 2 — Floor-Standing Expandable Stand
.venv/bin/python -m unittest discover -s floor_stand/tests -v
.venv/bin/python floor_stand/export.py
.venv/bin/python floor_stand/assembly.py 6

# Gen 1 — Vanity Side-Mounted Organizer
.venv/bin/python -m unittest discover -s vanity_mount/tests -v
.venv/bin/python vanity_mount/export.py
.venv/bin/python vanity_mount/assembly.py
```
