"""Pack Gen 2 Floor Stand printable parts onto Bambu Lab H2D build plates (.3mf).

Writes standalone plate `.3mf` files into `floor_stand/out/plates/` plus a combined
Bambu Studio multi-plate project (`h2d_floor_tiara_stand_multiplate.3mf`) configured
for the Bambu Lab H2D (`0.4 mm` nozzle) and Bambu Lab PLA Basic Pink (`#F4A6B8`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path
from typing import Callable, Iterable
import uuid
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile
import cadquery as cq

import params

PLATES_DIR = Path(__file__).resolve().parent / "out" / "plates"
MULTIPLATE_GRID_COLS = 3
MULTIPLATE_PITCH_X = 420.0
MULTIPLATE_PITCH_Y = -384.0
H2D_BED_CENTER_X = 175.0

TEST_COUPON_QUANTITIES: dict[str, int] = {
    "coupon_block": 1,
    "coupon_tongue": 1,
}

STARTER_4SLOTS_QUANTITIES: dict[str, int] = {
    "scalloped_base": 1,
    "weight_cover": 1,
    "spine_lower_4": 1,
    "crown_finial": 1,
    "tiara_fork_cradle": 4,
}

EXPAND_2SLOTS_QUANTITIES: dict[str, int] = {
    "spine_ext_2": 1,
    "tiara_fork_cradle": 2,
}

FULL_6SLOTS_QUANTITIES: dict[str, int] = {
    "scalloped_base": 1,
    "weight_cover": 1,
    "spine_lower_4": 1,
    "spine_ext_2": 1,
    "crown_finial": 1,
    "tiara_fork_cradle": 6,
}

FULL_8SLOTS_QUANTITIES: dict[str, int] = {
    "scalloped_base": 1,
    "weight_cover": 1,
    "spine_lower_4": 1,
    "spine_ext_2": 2,
    "crown_finial": 1,
    "tiara_fork_cradle": 8,
}


@dataclass(frozen=True)
class PlateGroupSpec:
    """One logical plate group for the combined Bambu Studio multi-plate project."""

    key: str
    title: str
    color_hex: str
    filament_type: str
    quantities: dict[str, int]


MULTIPLATE_GROUPS: tuple[PlateGroupSpec, ...] = (
    PlateGroupSpec(
        key="test_coupon",
        title="Test Fit Coupon (Cradle + Dowels)",
        color_hex=params.PLA_BASIC_PINK_HEX,
        filament_type="PLA",
        quantities=TEST_COUPON_QUANTITIES,
    ),
    PlateGroupSpec(
        key="starter_4slots",
        title="Starter (4-Slot Floor Stand)",
        color_hex=params.PLA_BASIC_PINK_HEX,
        filament_type="PLA",
        quantities=STARTER_4SLOTS_QUANTITIES,
    ),
    PlateGroupSpec(
        key="expand_2slots",
        title="Expansion (+2-Slot Add-On)",
        color_hex=params.PLA_BASIC_PINK_HEX,
        filament_type="PLA",
        quantities=EXPAND_2SLOTS_QUANTITIES,
    ),
)


@dataclass(frozen=True)
class PartMesh:
    """Tessellated single-part mesh centered at XY=(0, 0) and sitting on Z=0."""

    name: str
    xlen: float
    ylen: float
    zlen: float
    vertices: list[tuple[float, float, float]]
    triangles: list[tuple[int, int, int]]


@dataclass(frozen=True)
class PlacedItem:
    """One placed instance of a PartMesh on a build plate (bed coords [0..bed_x, 0..bed_y])."""

    part_name: str
    x0: float
    y0: float
    w: float
    h: float
    rotated_90: bool


class _MaxRectsBin:
    """2D MaxRects rectangle bin packer (Best-Short-Side-Fit with 90-deg rotation)."""

    def __init__(self, width: float, height: float) -> None:
        self.width = width
        self.height = height
        self.free_rects: list[tuple[float, float, float, float]] = [(0.0, 0.0, width, height)]

    def insert(self, w: float, h: float) -> tuple[float, float, bool] | None:
        best_score = (float("inf"), float("inf"))
        best_rect: tuple[float, float, float, float, bool] | None = None

        for fx, fy, fw, fh in self.free_rects:
            for rot, (pw, ph) in ((False, (w, h)), (True, (h, w))):
                if pw <= fw + 1e-6 and ph <= fh + 1e-6:
                    leftover_h = abs(fw - pw)
                    leftover_v = abs(fh - ph)
                    score = (min(leftover_h, leftover_v), max(leftover_h, leftover_v))
                    if score < best_score:
                        best_score = score
                        best_rect = (fx, fy, pw, ph, rot)

        if best_rect is None:
            return None

        px, py, pw, ph, rot = best_rect
        self._split_and_prune((px, py, pw, ph))
        return px, py, rot

    def _split_and_prune(self, used: tuple[float, float, float, float]) -> None:
        ux, uy, uw, uh = used
        ux2, uy2 = ux + uw, uy + uh
        new_free: list[tuple[float, float, float, float]] = []

        for fx, fy, fw, fh in self.free_rects:
            fx2, fy2 = fx + fw, fy + fh
            if ux >= fx2 - 1e-6 or ux2 <= fx + 1e-6 or uy >= fy2 - 1e-6 or uy2 <= fy + 1e-6:
                new_free.append((fx, fy, fw, fh))
                continue
            if ux > fx + 1e-6:
                new_free.append((fx, fy, ux - fx, fh))
            if ux2 < fx2 - 1e-6:
                new_free.append((ux2, fy, fx2 - ux2, fh))
            if uy > fy + 1e-6:
                new_free.append((fx, fy, fw, uy - fy))
            if uy2 < fy2 - 1e-6:
                new_free.append((fx, uy2, fw, fy2 - uy2))

        pruned: list[tuple[float, float, float, float]] = []
        for i, a in enumerate(new_free):
            ax1, ay1, aw, ah = a
            ax2, ay2 = ax1 + aw, ay1 + ah
            if aw <= 1e-4 or ah <= 1e-4:
                continue
            contained = False
            for j, b in enumerate(new_free):
                if i == j:
                    continue
                bx1, by1, bw, bh = b
                if (
                    ax1 >= bx1 - 1e-6
                    and ay1 >= by1 - 1e-6
                    and ax2 <= bx1 + bw + 1e-6
                    and ay2 <= by1 + bh + 1e-6
                ):
                    contained = True
                    break
            if not contained:
                pruned.append(a)
        self.free_rects = pruned


def _tessellate_part(
    name: str,
    builder: Callable[[], cq.Workplane],
    tolerance: float = 0.01,
    angular_tolerance: float = 0.1,
) -> PartMesh:
    """Build and tessellate a single part centered at XY=(0, 0) with Zmin=0."""
    wp = builder()
    solid = wp.val()
    bb = solid.BoundingBox()
    cx = 0.5 * (bb.xmin + bb.xmax)
    cy = 0.5 * (bb.ymin + bb.ymax)
    cz = bb.zmin

    raw_verts, raw_tris = solid.tessellate(tolerance, angular_tolerance)
    vert_map: dict[tuple[int, int, int], int] = {}
    verts: list[tuple[float, float, float]] = []
    remap: list[int] = []
    for v in raw_verts:
        vx, vy, vz = float(v.x - cx), float(v.y - cy), float(v.z - cz)
        key = (round(vx * 100000), round(vy * 100000), round(vz * 100000))
        idx = vert_map.get(key)
        if idx is None:
            idx = len(verts)
            vert_map[key] = idx
            verts.append((vx, vy, vz))
        remap.append(idx)

    tris: list[tuple[int, int, int]] = []
    for t in raw_tris:
        a, b, c = remap[int(t[0])], remap[int(t[1])], remap[int(t[2])]
        if a != b and b != c and a != c:
            tris.append((a, b, c))

    return PartMesh(
        name=name,
        xlen=float(bb.xlen),
        ylen=float(bb.ylen),
        zlen=float(bb.zlen),
        vertices=verts,
        triangles=tris,
    )


def pack_items_to_plates(
    quantities: dict[str, int],
    meshes: dict[str, PartMesh],
    bed_x: float = params.BED_DUAL_X,
    bed_y: float = params.BED_DUAL_Y,
    margin: float = params.PLATE_BED_MARGIN,
    gap: float = params.PLATE_PART_GAP,
) -> list[list[PlacedItem]]:
    """Pack all requested part instances onto the minimum number of H2D plates."""
    items: list[str] = []
    for name, count in quantities.items():
        items.extend([name] * count)

    items.sort(
        key=lambda n: (max(meshes[n].xlen, meshes[n].ylen), meshes[n].xlen * meshes[n].ylen, n),
        reverse=True,
    )

    usable_w = bed_x - 2.0 * margin + gap
    usable_h = bed_y - 2.0 * margin + gap

    bins: list[_MaxRectsBin] = []
    plates: list[list[PlacedItem]] = []

    for name in items:
        m = meshes[name]
        req_w = m.xlen + gap
        req_h = m.ylen + gap
        if (
            min(m.xlen, m.ylen) > min(bed_x - 2.0 * margin, bed_y - 2.0 * margin) + 1e-6
            or max(m.xlen, m.ylen) > max(bed_x - 2.0 * margin, bed_y - 2.0 * margin) + 1e-6
        ):
            raise ValueError(f"Part '{name}' ({m.xlen:.1f}x{m.ylen:.1f} mm) exceeds plate margin envelope")

        placed = False
        for idx, b in enumerate(bins):
            res = b.insert(req_w, req_h)
            if res is not None:
                px, py, rot = res
                pw = m.ylen if rot else m.xlen
                ph = m.xlen if rot else m.ylen
                plates[idx].append(PlacedItem(name, px, py, pw, ph, rot))
                placed = True
                break

        if not placed:
            nb = _MaxRectsBin(usable_w, usable_h)
            res = nb.insert(req_w, req_h)
            if res is None:
                raise RuntimeError(f"Failed to place '{name}' ({req_w:.1f}x{req_h:.1f} mm) on fresh plate")
            px, py, rot = res
            pw = m.ylen if rot else m.xlen
            ph = m.xlen if rot else m.ylen
            bins.append(nb)
            plates.append([PlacedItem(name, px, py, pw, ph, rot)])

    centered_plates: list[list[PlacedItem]] = []
    for plate in plates:
        min_x = min(it.x0 for it in plate)
        max_x = max(it.x0 + it.w for it in plate)
        min_y = min(it.y0 for it in plate)
        max_y = max(it.y0 + it.h for it in plate)
        dx = 0.5 * bed_x - 0.5 * (min_x + max_x)
        dy = 0.5 * bed_y - 0.5 * (min_y + max_y)
        centered_plates.append(
            [PlacedItem(it.part_name, it.x0 + dx, it.y0 + dy, it.w, it.h, it.rotated_90) for it in plate]
        )

    return centered_plates


def write_plate_3mf(
    placed_items: Iterable[PlacedItem],
    meshes: dict[str, PartMesh],
    out_path: Path,
    color_hex: str | None = params.PLA_BASIC_PINK_HEX,
    material_name: str = "PLA Basic Pink",
) -> None:
    """Write a multi-object standard 3MF file where every placed part is a separate named item."""
    items = list(placed_items)
    used_names = sorted({it.part_name for it in items})

    rels_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>'
    )
    types_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '</Types>'
    )

    model = ET.Element(
        "model",
        {
            "xml:lang": "en-US",
            "xmlns": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
            "unit": "millimeter",
        },
    )
    ET.SubElement(model, "metadata", name="Application").text = "FloorTiaraStand Plate Packer"
    ET.SubElement(model, "metadata", name="CreationDate").text = datetime.now().isoformat()

    resources = ET.SubElement(model, "resources")
    has_mat = color_hex is not None
    if has_mat:
        mat_id = "1"
        base_mats = ET.SubElement(resources, "basematerials", id=mat_id)
        disp_color = color_hex if len(color_hex) == 9 else f"{color_hex}FF"
        ET.SubElement(base_mats, "base", name=material_name, displaycolor=disp_color)
        obj_start_id = 2
    else:
        mat_id = ""
        obj_start_id = 1

    name_to_id: dict[str, str] = {}
    for idx, name in enumerate(used_names, start=obj_start_id):
        obj_id = str(idx)
        name_to_id[name] = obj_id
        m = meshes[name]

        obj_attrs = {"id": obj_id, "name": name, "type": "model"}
        if has_mat:
            obj_attrs["pid"] = mat_id
            obj_attrs["pindex"] = "0"
        obj_el = ET.SubElement(resources, "object", obj_attrs)
        mesh_el = ET.SubElement(obj_el, "mesh")
        verts_el = ET.SubElement(mesh_el, "vertices")
        for vx, vy, vz in m.vertices:
            ET.SubElement(verts_el, "vertex", x=f"{vx:.5f}", y=f"{vy:.5f}", z=f"{vz:.5f}")
        tris_el = ET.SubElement(mesh_el, "triangles")
        for v1, v2, v3 in m.triangles:
            ET.SubElement(tris_el, "triangle", v1=str(v1), v2=str(v2), v3=str(v3))

    build = ET.SubElement(model, "build")
    for it in items:
        tx = it.x0 + 0.5 * it.w
        ty = it.y0 + 0.5 * it.h
        if it.rotated_90:
            t_str = f"0 1 0 -1 0 0 0 0 1 {tx:.4f} {ty:.4f} 0"
        else:
            t_str = f"1 0 0 0 1 0 0 0 1 {tx:.4f} {ty:.4f} 0"
        ET.SubElement(build, "item", objectid=name_to_id[it.part_name], transform=t_str)

    model_xml = ET.tostring(model, xml_declaration=True, encoding="utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(out_path, "w", ZIP_DEFLATED) as zf:
        zf.writestr("_rels/.rels", rels_xml)
        zf.writestr("[Content_Types].xml", types_xml)
        zf.writestr("3D/3dmodel.model", model_xml)


def _det_uuid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"floortiarastand.{seed}"))


def write_bambu_multiplate_3mf(
    plate_entries: list[tuple[str, str, list[PlacedItem]]],
    meshes: dict[str, PartMesh],
    out_path: Path,
    bed_x: float = params.BED_DUAL_X,
    color_hex: str = params.PLA_BASIC_PINK_HEX,
) -> None:
    """Write a single Bambu Studio project `.3mf` containing multiple H2D build plates."""
    ns_core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ns_bbl = "http://schemas.bambulab.com/package/2021"
    ns_prod = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"

    root_model = ET.Element(
        "model",
        {
            "unit": "millimeter",
            "xml:lang": "en-US",
            "xmlns": ns_core,
            "xmlns:BambuStudio": ns_bbl,
            "xmlns:p": ns_prod,
            "requiredextensions": "p",
        },
    )
    ET.SubElement(root_model, "metadata", name="Application").text = "BambuStudio-02.09.02.62"
    ET.SubElement(root_model, "metadata", name="BambuStudio:3mfVersion").text = "1"
    ET.SubElement(root_model, "metadata", name="Title").text = "Kids Floor Tiara Stand H2D Plates"
    ET.SubElement(root_model, "metadata", name="CreationDate").text = datetime.now().strftime("%Y-%m-%d")

    resources = ET.SubElement(root_model, "resources")
    build = ET.SubElement(root_model, "build", {"p:UUID": _det_uuid("build")})

    ms_root = ET.Element("config")
    plate_elements: list[ET.Element] = []

    sub_object_files: dict[str, bytes] = {}
    sub_rels: list[tuple[str, str]] = []
    shift_dual_to_h2d = H2D_BED_CENTER_X - 0.5 * bed_x

    next_id = 1
    identify_counter = 100

    for plate_idx, (plate_key, plate_title, items) in enumerate(plate_entries):
        col = plate_idx % MULTIPLATE_GRID_COLS
        row = plate_idx // MULTIPLATE_GRID_COLS
        plate_x_offset = shift_dual_to_h2d + col * MULTIPLATE_PITCH_X
        plate_y_offset = row * MULTIPLATE_PITCH_Y

        plate_el = ET.Element("plate")
        plate_elements.append(plate_el)
        ET.SubElement(plate_el, "metadata", key="plater_id", value=str(plate_idx + 1))
        ET.SubElement(plate_el, "metadata", key="plater_name", value=plate_title)
        ET.SubElement(plate_el, "metadata", key="locked", value="false")
        ET.SubElement(plate_el, "metadata", key="filament_map_mode", value="Auto For Flush")
        ET.SubElement(plate_el, "metadata", key="gcode_file", value="")

        part_order = sorted({it.part_name for it in items})
        part_obj_id: dict[str, str] = {}
        part_inst_count: dict[str, int] = {name: 0 for name in part_order}

        for part_name in part_order:
            m = meshes[part_name]
            mesh_id = str(next_id)
            comp_id = str(next_id + 1)
            next_id += 2
            part_obj_id[part_name] = comp_id

            sub_path = f"/3D/Objects/object_{mesh_id}.model"
            sub_rels.append((f"rel-{mesh_id}", sub_path))

            sub_model = ET.Element(
                "model",
                {
                    "unit": "millimeter",
                    "xml:lang": "en-US",
                    "xmlns": ns_core,
                    "xmlns:BambuStudio": ns_bbl,
                    "xmlns:p": ns_prod,
                    "requiredextensions": "p",
                },
            )
            ET.SubElement(sub_model, "metadata", name="BambuStudio:3mfVersion").text = "1"
            sub_res = ET.SubElement(sub_model, "resources")
            sub_obj = ET.SubElement(
                sub_res, "object", id=mesh_id, type="model", **{"p:UUID": _det_uuid(f"sub.{plate_key}.{part_name}")}
            )
            mesh_el = ET.SubElement(sub_obj, "mesh")
            verts_el = ET.SubElement(mesh_el, "vertices")
            for vx, vy, vz in m.vertices:
                ET.SubElement(verts_el, "vertex", x=f"{vx:.5f}", y=f"{vy:.5f}", z=f"{vz:.5f}")
            tris_el = ET.SubElement(mesh_el, "triangles")
            for v1, v2, v3 in m.triangles:
                ET.SubElement(tris_el, "triangle", v1=str(v1), v2=str(v2), v3=str(v3))
            ET.SubElement(sub_model, "build")
            sub_object_files[sub_path.lstrip("/")] = ET.tostring(sub_model, xml_declaration=True, encoding="utf-8")

            comp_obj = ET.SubElement(
                resources,
                "object",
                id=comp_id,
                type="model",
                **{"p:UUID": _det_uuid(f"comp.{plate_key}.{part_name}")},
            )
            comps = ET.SubElement(comp_obj, "components")
            ET.SubElement(
                comps,
                "component",
                {
                    "p:path": sub_path,
                    "objectid": mesh_id,
                    "p:UUID": _det_uuid(f"cref.{plate_key}.{part_name}"),
                    "transform": "1 0 0 0 1 0 0 0 1 0 0 0",
                },
            )

            ms_obj = ET.SubElement(ms_root, "object", id=comp_id)
            ET.SubElement(ms_obj, "metadata", key="name", value=f"{part_name} ({plate_title})")
            ET.SubElement(ms_obj, "metadata", key="extruder", value="1")
            ET.SubElement(ms_obj, "metadata", face_count=str(len(m.triangles)))
            ms_part = ET.SubElement(
                ms_obj,
                "part",
                id=mesh_id,
                subtype="normal_part",
                uuid=_det_uuid(f"mp.{plate_key}.{part_name}"),
            )
            ET.SubElement(ms_part, "metadata", key="name", value=part_name)
            ET.SubElement(ms_part, "metadata", key="matrix", value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
            ET.SubElement(ms_part, "metadata", key="source_file", value=f"{part_name}.3mf")
            ET.SubElement(ms_part, "metadata", key="source_object_id", value="0")
            ET.SubElement(ms_part, "metadata", key="source_volume_id", value="0")

        for it in items:
            comp_id = part_obj_id[it.part_name]
            inst_idx = part_inst_count[it.part_name]
            part_inst_count[it.part_name] += 1
            identify_counter += 11

            tx = it.x0 + 0.5 * it.w + plate_x_offset
            ty = it.y0 + 0.5 * it.h + plate_y_offset
            if it.rotated_90:
                t_str = f"0 1 0 -1 0 0 0 0 1 {tx:.4f} {ty:.4f} 0"
            else:
                t_str = f"1 0 0 0 1 0 0 0 1 {tx:.4f} {ty:.4f} 0"

            ET.SubElement(
                build,
                "item",
                {
                    "objectid": comp_id,
                    "p:UUID": _det_uuid(f"item.{plate_key}.{it.part_name}.{inst_idx}"),
                    "transform": t_str,
                    "printable": "1",
                },
            )
            mi = ET.SubElement(plate_el, "model_instance")
            ET.SubElement(mi, "metadata", key="object_id", value=comp_id)
            ET.SubElement(mi, "metadata", key="instance_id", value=str(inst_idx))
            ET.SubElement(mi, "metadata", key="identify_id", value=str(identify_counter))

    for plate_el in plate_elements:
        ms_root.append(plate_el)
    ET.SubElement(ms_root, "assemble")

    rels_root = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        '</Relationships>'
    )
    model_rels = ET.Element("Relationships", xmlns="http://schemas.openxmlformats.org/package/2006/relationships")
    for rid, target in sub_rels:
        ET.SubElement(
            model_rels,
            "Relationship",
            Target=target,
            Id=rid,
            Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel",
        )

    types_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
        '<Default Extension="config" ContentType="text/xml"/>'
        '</Types>'
    )

    project_settings = {
        "from": "project",
        "version": "02.09.02.62",
        "printer_model": "Bambu Lab H2D",
        "printer_settings_id": "Bambu Lab H2D 0.4 nozzle",
        "print_settings_id": "0.20mm Standard @BBL H2D",
        "print_compatible_printers": ["Bambu Lab H2D 0.4 nozzle"],
        "printer_variant": "0.4",
        "printer_technology": "FFF",
        "printable_area": ["0x0", "350x0", "350x320", "0x320"],
        "printable_height": "320",
        "nozzle_diameter": ["0.4", "0.4"],
        "bed_exclude_area": ["0x0"],
        "extruder_type": ["Direct Drive", "Direct Drive"],
        "nozzle_volume_type": ["Standard", "Standard"],
        "default_nozzle_volume_type": ["Standard", "Standard"],
        "extruder_nozzle_volume_type": ["Standard", "Standard"],
        "extruder_nozzle_diameter": ["0.4", "0.4"],
        "extruder_nozzle_count": ["1", "1"],
        "extruder_max_nozzle_count": ["1", "1"],
        "extruder_colour": ["#018001", "#018001"],
        "extruder_offset": ["0x0", "0x0"],
        "extruder_printable_height": ["320", "325"],
        "physical_extruder_map": ["1", "0"],
        "master_extruder_id": "2",
        "extruder_printable_area": [
            "0x0,325x0,325x320,0x320",
            "25x0,350x0,350x320,25x320",
        ],
        "extruder_variant_list": [
            "Direct Drive Standard,Direct Drive High Flow,Direct Drive E3D High Flow",
            "Direct Drive Standard,Direct Drive High Flow,Direct Drive TPU High Flow,Direct Drive E3D High Flow",
        ],
        "printer_extruder_id": ["1", "1", "1", "2", "2", "2", "2"],
        "printer_extruder_variant": [
            "Direct Drive Standard",
            "Direct Drive High Flow",
            "Direct Drive E3D High Flow",
            "Direct Drive Standard",
            "Direct Drive High Flow",
            "Direct Drive TPU High Flow",
            "Direct Drive E3D High Flow",
        ],
        "print_extruder_id": ["1", "1", "1", "2", "2", "2", "2"],
        "print_extruder_variant": [
            "Direct Drive Standard",
            "Direct Drive High Flow",
            "Direct Drive E3D High Flow",
            "Direct Drive Standard",
            "Direct Drive High Flow",
            "Direct Drive TPU High Flow",
            "Direct Drive E3D High Flow",
        ],
        "filament_diameter": ["1.75"],
        "filament_diameter_map": ["0.4"],
        "filament_map_mode": "Auto For Flush",
        "filament_map": ["1"],
        "filament_nozzle_map": ["1"],
        "filament_volume_map": ["0"],
        "inherits_group": ["", "", ""],
        "different_settings_to_system": ["wall_loops;sparse_infill_density;sparse_infill_pattern", "", ""],
        "upward_compatible_machine": ["Bambu Lab H2D Pro 0.4 nozzle"],
        "filament_colour": [color_hex],
        "filament_type": ["PLA"],
        "filament_settings_id": ["Bambu PLA Basic @BBL H2D"],
        "filament_extruder_variant": ["Direct Drive Standard"],
        "filament_self_index": ["1"],
        "filament_ids": [""],
        "filament_is_support": ["0"],
        "filament_flow_ratio": ["0.98"],
        "filament_max_volumetric_speed": ["25"],
        "filament_retraction_length": ["0.4"],
        "filament_wipe": ["1"],
        "filament_wipe_distance": ["1"],
        "filament_z_hop_types": ["Spiral Lift"],
        "filament_cooling_before_tower": ["10"],
        "filament_pre_cooling_temperature": ["0"],
        "filament_ramming_travel_time": ["0"],
        "filament_ramming_volumetric_speed": ["-1"],
        "filament_start_gcode": ["; filament start gcode\n"],
        "filament_end_gcode": ["; filament end gcode \n"],
        "nozzle_temperature": ["220"],
        "nozzle_temperature_initial_layer": ["220"],
        "wall_loops": "4",
        "sparse_infill_density": "20%",
        "sparse_infill_pattern": "gyroid",
    }

    slice_info = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<config><header>'
        '<header_item key="X-BBL-Client-Type" value="slicer"/>'
        '<header_item key="X-BBL-Client-Version" value="02.09.02.62"/>'
        '</header></config>'
    )
    cut_info_root = ET.Element("objects")
    for ms_obj in ms_root.findall("./object"):
        obj_el = ET.SubElement(cut_info_root, "object", id=ms_obj.attrib["id"])
        ET.SubElement(obj_el, "cut_id", id="0", check_sum="1", connectors_cnt="0")
    filament_sequence = {
        f"plate_{idx}": {"nozzle_sequence": [], "optimal_assignment": [], "sequence": []}
        for idx in range(1, len(plate_entries) + 1)
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(out_path, "w", ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", types_xml)
        zf.writestr("_rels/.rels", rels_root)
        zf.writestr("3D/_rels/3dmodel.model.rels", ET.tostring(model_rels, xml_declaration=True, encoding="utf-8"))
        zf.writestr("3D/3dmodel.model", ET.tostring(root_model, xml_declaration=True, encoding="utf-8"))
        for path_in_zip, payload in sub_object_files.items():
            zf.writestr(path_in_zip, payload)
        zf.writestr("Metadata/model_settings.config", ET.tostring(ms_root, xml_declaration=True, encoding="utf-8"))
        zf.writestr("Metadata/project_settings.config", json.dumps(project_settings, indent=4))
        zf.writestr("Metadata/slice_info.config", slice_info)
        zf.writestr("Metadata/cut_information.xml", ET.tostring(cut_info_root, xml_declaration=True, encoding="utf-8"))
        zf.writestr("Metadata/filament_sequence.json", json.dumps(filament_sequence))


def pack_all_plates(
    builders: dict[str, Callable[[], cq.Workplane]] | None = None,
    plates_dir: Path = PLATES_DIR,
    bed_x: float = params.BED_DUAL_X,
    bed_y: float = params.BED_DUAL_Y,
) -> dict[str, list[PlacedItem]]:
    """Build and export standalone H2D plate `.3mf` files plus the combined multi-plate project."""
    if builders is None:
        from export import PART_BUILDERS
        builders = PART_BUILDERS

    meshes = {name: _tessellate_part(name, builder) for name, builder in sorted(builders.items())}

    jobs: list[tuple[str, dict[str, int]]] = [
        ("h2d_test_coupon_plate", TEST_COUPON_QUANTITIES),
        ("h2d_starter_4slots_plate", STARTER_4SLOTS_QUANTITIES),
        ("h2d_expand_2slots_plate", EXPAND_2SLOTS_QUANTITIES),
        ("h2d_full_6slots_plate", FULL_6SLOTS_QUANTITIES),
        ("h2d_full_8slots_plate", FULL_8SLOTS_QUANTITIES),
    ]

    plates_dir.mkdir(parents=True, exist_ok=True)
    for old_file in plates_dir.glob("*.3mf"):
        old_file.unlink()

    exported: dict[str, list[PlacedItem]] = {}
    bed_area = bed_x * bed_y

    print()
    print(f"{'H2D Plate (.3mf)':<36} | {'Items':>5} | {'Span X x Y (mm)':>17} | {'Fill %':>6}")
    print("-" * 76)

    for base_name, qty_map in jobs:
        packed_plates = pack_items_to_plates(qty_map, meshes, bed_x=bed_x, bed_y=bed_y)
        for idx, plate_items in enumerate(packed_plates, start=1):
            fname = f"{base_name}.3mf" if len(packed_plates) == 1 else f"{base_name}{idx}.3mf"
            out_file = plates_dir / fname
            write_plate_3mf(plate_items, meshes, out_file)
            exported[fname] = plate_items

            span_x = max(i.x0 + i.w for i in plate_items) - min(i.x0 for i in plate_items)
            span_y = max(i.y0 + i.h for i in plate_items) - min(i.y0 for i in plate_items)
            used_area = sum(i.w * i.h for i in plate_items)
            print(
                f"{fname:<36} | {len(plate_items):>5} | {span_x:7.1f} x {span_y:7.1f} | {100.0 * used_area / bed_area:5.1f}%"
            )

    multi_entries: list[tuple[str, str, list[PlacedItem]]] = []
    for spec in MULTIPLATE_GROUPS:
        packed = pack_items_to_plates(spec.quantities, meshes, bed_x=bed_x, bed_y=bed_y)
        for idx, plate_items in enumerate(packed, start=1):
            suffix = "" if len(packed) == 1 else f" (Plate {idx})"
            key = spec.key if len(packed) == 1 else f"{spec.key}_{idx}"
            multi_entries.append((key, f"{spec.title}{suffix}", plate_items))

    multi_name = "h2d_floor_tiara_stand_multiplate.3mf"
    write_bambu_multiplate_3mf(multi_entries, meshes, plates_dir / multi_name, bed_x=bed_x)
    all_multi_items = [it for _, _, plate_items in multi_entries for it in plate_items]
    exported[multi_name] = all_multi_items
    print(f"{multi_name:<36} | {len(all_multi_items):>5} | {len(multi_entries)} plates in 1 Bambu Studio file")

    return exported


if __name__ == "__main__":
    pack_all_plates()
