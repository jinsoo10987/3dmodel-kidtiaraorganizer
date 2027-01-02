# Kids' Tiara Organizer — Parametric CadQuery 3D Models

Two generations of **CadQuery** 3D-printable tiara organizers designed for the **Bambu Lab H2D** (`0.4 mm` nozzle, **Bambu Lab PLA Basic Pink `#F4A6B8`**, zero supports) and sized around measured kids' princess tiaras (`124–140 mm` width, `85–101 mm` rear tip opening, crests up to `115 mm` tall):

| Generation & Folder | Mounting Style | Capacity | Key Highlights |
| --- | --- | :---: | --- |
| **Gen 2 — [`floor_stand/`](floor_stand/README.md)** *(Current)* | Self-standing on bedroom floor beside vanity | `4 → 6 → 8` slots | Crown-heart detachable finial, low-filament twin-prong fork cradles (`~57%` less filament), `12`-lobe scalloped catch-all tray base with `Ø137 × 18.2 mm` twist-lock ballast vault tailored to a `76.4 × 53.1 × 4.5 mm` steel monitor arm plate, and twin wooden dowel joinery (`Ø6 × 50 mm` base + `Ø6 × 30 mm` upper seams) |
| **Gen 1 — [`vanity_mount/`](vanity_mount/README.md)** | 3M tape side-mounted to left vanity apron | `4 → 7` slots | Wide `176 × 72 mm` 3M VHB backplate + lower-rail standoff pad, `25°` tilted horseshoe cradles, and downward puzzle-dovetail + locking-pin extension |

---

## Quick Commands (Shared `.venv`)

```bash
# Gen 2 — Floor-Standing Expandable Tiara Organizer
.venv/bin/python -m unittest discover -s floor_stand/tests -v
.venv/bin/python floor_stand/export.py
.venv/bin/python floor_stand/assembly.py 6   # pass 4, 6, or 8 for OCP CAD Viewer

# Gen 1 — Vanity Side-Mounted Tiara Organizer
.venv/bin/python -m unittest discover -s vanity_mount/tests -v
.venv/bin/python vanity_mount/export.py
.venv/bin/python vanity_mount/assembly.py    # default 7 slots, or pass 4
```
