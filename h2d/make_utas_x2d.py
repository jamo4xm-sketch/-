"""UTAS logo keychains in the university colours for the Bambu Lab X2D (AMS Pro + aux extruder), sliced and ready to print.

Filaments (project order):
  1 = white ABS   - base of the keychain                  -> main head (extruder 1, direct drive, fed by the AMS Pro)
  2 = orange PLA  - orange part of the logo (sunk 0.4 mm) -> aux head (extruder 2, Bowden, fed by the external spool)
  3 = blue ABS    - blue part of the logo                 -> main head (extruder 1, AMS Pro)
PLA never goes through the ABS head, so it never sees ABS temperatures.
Chamber heating is off for every filament (a heated chamber softens PLA and can clog its nozzle).

Steps: geometry -> Bambu project 3MF (one object, 3 coloured parts, N copies) -> Bambu Studio CLI slice -> checks.
Usage: python3 make_utas_color.py --count 20 --bambu /path/to/bambu-studio-wrapper
"""
import argparse, json, os, subprocess, sys, uuid, zipfile, datetime, re, hashlib
import numpy as np, trimesh
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "keychain"))
sys.path.insert(0, os.path.join(HERE, "..", "uae-national-day"))
import make_keychain as K                                    # outline + logo polygons (writes keychain/out too)
from make_bambu_3mf import load_profiles, flatten, flatten_raw_key, mesh_xml

PROFILES = "/app/share/BambuStudio/profiles/BBL"
TEMPLATE = os.path.join(HERE, "x2d_template.json")   # full X2D project config written by Bambu Studio 2.9.2
FILAMENTS = [  # (preset, colour, extruder)
    ("Bambu ABS @BBL X2D 0.4 nozzle", "#FFFFFF", 1),
    ("Bambu PLA Basic @BBL X2D 0.4 nozzle", "#F7941D", 2),
    ("Bambu ABS @BBL X2D 0.4 nozzle", "#2850B4", 1),
]
VARIANTS = ["Direct Drive Standard", "Bowden Standard"]   # X2D: extruder 1 direct drive, extruder 2 Bowden
BASE_T, LOGO_TOP, SINK = 1.6, 2.4, 0.4


def geometry():
    parts = sorted(getattr(K.logo, "geoms", [K.logo]), key=lambda g: g.bounds[0])
    orange, blue = parts[0], parts[1]
    dx, dy = -K.bx0, -K.by0
    base2d, orange, blue = (affinity.translate(g, dx, dy) for g in (K.base, orange, blue))
    ext = lambda g, h, z0=0: trimesh.creation.extrude_polygon(g, h).apply_translation([0, 0, z0])
    pocket = ext(orange, SINK + 0.01, BASE_T - SINK)
    base = trimesh.boolean.difference([ext(base2d, BASE_T), pocket], engine="manifold")
    o = ext(orange, LOGO_TOP - (BASE_T - SINK), BASE_T - SINK)
    b = ext(blue, LOGO_TOP - BASE_T, BASE_T)
    allm = trimesh.util.concatenate([base, o, b])
    c = allm.bounds.mean(axis=0)
    for m in (base, o, b):
        m.apply_translation([-c[0], -c[1], -allm.bounds[0][2]])   # centred on XY, sitting on z=0
    return [base, o, b]


def project_config(n_copies):
    cfg = json.load(open(TEMPLATE))
    pr = load_profiles(PROFILES)
    flats = [flatten(n, pr) for n, _, _ in FILAMENTS]
    keys = set().union(*[f.keys() for f in flats])
    # a project keeps one value per filament: for per-nozzle-variant lists take the "Direct Drive Standard" entry
    # per-nozzle-variant lists keep one entry for each X2D head (direct drive + Bowden)
    def pick(f, v):
        var = f.get("filament_extruder_variant", [])
        if isinstance(v, list) and len(var) > 1 and len(v) == len(var):
            return [v[var.index(x)] for x in VARIANTS]
        return v
    for k in keys:
        vals = [pick(f, f.get(k)) for f in flats]
        if all(isinstance(v, list) for v in vals):
            cfg[k] = sum(vals, [])
        elif all(v is not None and not isinstance(v, list) for v in vals) and k not in cfg:
            cfg[k] = vals[0]
    cfg["filament_colour"] = [c for _, c, _ in FILAMENTS]
    cfg["filament_settings_id"] = [n for n, _, _ in FILAMENTS]
    cfg["filament_ids"] = [flatten_raw_key(n, pr, "filament_id") for n, _, _ in FILAMENTS]
    cfg["filament_self_index"] = [str(i + 1) for i in range(len(FILAMENTS)) for _ in VARIANTS]
    cfg["filament_extruder_variant"] = VARIANTS * len(FILAMENTS)
    cfg["filament_map_mode"] = "Manual"
    cfg["filament_map"] = [str(e) for _, _, e in FILAMENTS]
    cfg["chamber_temperatures"] = ["0"] * len(FILAMENTS)
    cfg["curr_bed_type"] = "Textured PEI Plate"
    cfg["sparse_infill_density"] = "15%"
    cfg["wall_loops"] = "2"
    cfg["top_shell_layers"] = "4"
    cfg["bottom_shell_layers"] = "3"
    cfg["enable_support"] = "0"
    cfg["brim_type"] = "no_brim"
    cfg["enable_prime_tower"] = "1"          # cleans the nozzle at every H2D nozzle switch -> clean colour edges
    cfg["prime_tower_width"] = "35"
    cfg["wipe_tower_x"] = [f"{TOWER[0]:.1f}"]   # inside the area both heads reach, behind the keychains
    cfg["wipe_tower_y"] = [f"{TOWER[1]:.1f}"]
    # purge volumes (mm3), per extruder, rows = from filament, cols = to filament
    one = ["0", "500", "650", "150", "0", "200", "150", "600", "0"]
    cfg["flush_volumes_matrix"] = one * 2
    cfg["flush_multiplier"] = ["1", "1"]
    for k in ("different_settings_to_system", "inherits_group"):
        cfg[k] = [""] * (len(FILAMENTS) + 2)
    return cfg


TOWER = [0.0, 0.0]


def positions(n, w, d, gap=4.0):
    """Grid inside the area both X2D heads reach (x 20.5..256), keychains at the front, prime tower behind."""
    x0, x1, y0 = 26.0, 250.0, 8.0
    cols = int((x1 - x0 + gap) // (w + gap))
    rows = int(np.ceil(n / cols))
    W = cols * w + (cols - 1) * gap
    out = []
    for j in range(rows):
        for i in range(cols):
            if len(out) < n:
                out.append(((x0 + x1) / 2 - W / 2 + w / 2 + i * (w + gap), y0 + d / 2 + j * (d + gap)))
    top = max(y for _, y in out) + d / 2
    TOWER[0], TOWER[1] = 110.0, top + 8.0          # prime tower lower-left corner
    return out


def write_3mf(meshes, path, pos, cfg):
    U = lambda: str(uuid.uuid4())
    hz = 0.0
    ns = ('unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
          'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
          'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p"')
    objs = "".join(f'  <object id="{i + 1}" p:UUID="{U()}" type="model">\n{mesh_xml(m)}  </object>\n' for i, m in enumerate(meshes))
    obj_model = f'<?xml version="1.0" encoding="UTF-8"?>\n<model {ns}>\n <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n{objs} </resources>\n <build/>\n</model>\n'
    oid = len(meshes) + 1
    comps = "".join(f'    <component p:path="/3D/Objects/object_1.model" objectid="{i + 1}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n' for i in range(len(meshes)))
    items = "".join(f'  <item objectid="{oid}" p:UUID="{U()}" transform="1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} {hz}" printable="1"/>\n' for x, y in pos)
    now = datetime.date.today().isoformat()
    main = (f'<?xml version="1.0" encoding="UTF-8"?>\n<model {ns}>\n <metadata name="Application">BambuStudio-02.09.02.62</metadata>\n'
            f' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <metadata name="Title">UTAS keychain</metadata>\n'
            f' <metadata name="CreationDate">{now}</metadata>\n <metadata name="ModificationDate">{now}</metadata>\n <resources>\n'
            f'  <object id="{oid}" p:UUID="{U()}" type="model">\n   <components>\n{comps}   </components>\n  </object>\n </resources>\n'
            f' <build p:UUID="{U()}">\n{items} </build>\n</model>\n')
    names = ["base (white ABS)", "orange (PLA)", "blue (ABS)"]
    ext = [2, 3]  # filament index per part: base=1, orange=2, blue=3
    parts = ""
    for i, m in enumerate(meshes):
        parts += (f'    <part id="{i + 1}" subtype="normal_part">\n      <metadata key="name" value="{names[i]}"/>\n'
                  f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                  f'      <metadata key="extruder" value="{i + 1}"/>\n'
                  f'      <mesh_stat face_count="{len(m.faces)}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n    </part>\n')
    inst = "".join(f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n      <metadata key="instance_id" value="{i}"/>\n'
                   f'      <metadata key="identify_id" value="{100 + i}"/>\n    </model_instance>\n' for i in range(len(pos)))
    fmap = " ".join(cfg["filament_map"])
    settings = (f'<?xml version="1.0" encoding="UTF-8"?>\n<config>\n  <object id="{oid}">\n    <metadata key="name" value="UTAS keychain"/>\n'
                f'    <metadata key="extruder" value="1"/>\n    <metadata face_count="{sum(len(m.faces) for m in meshes)}"/>\n{parts}  </object>\n'
                f'  <plate>\n    <metadata key="plater_id" value="1"/>\n    <metadata key="plater_name" value=""/>\n    <metadata key="locked" value="false"/>\n'
                f'    <metadata key="filament_map_mode" value="Manual"/>\n    <metadata key="filament_maps" value="{fmap}"/>\n{inst}  </plate>\n</config>\n')
    rel = lambda t: ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                     f' <Relationship Target="{t}" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
    ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
          ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
          ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
          ' <Default Extension="png" ContentType="image/png"/>\n <Default Extension="gcode" ContentType="text/x.gcode"/>\n</Types>\n')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rel("/3D/3dmodel.model"))
        z.writestr("3D/3dmodel.model", main)
        z.writestr("3D/_rels/3dmodel.model.rels", rel("/3D/Objects/object_1.model"))
        z.writestr("3D/Objects/object_1.model", obj_model)
        z.writestr("Metadata/model_settings.config", settings)
        z.writestr("Metadata/project_settings.config", json.dumps(cfg, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=20)
    ap.add_argument("--bambu", required=True, help="command that runs bambu-studio")
    a = ap.parse_args()
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    meshes = geometry()
    allm = trimesh.util.concatenate(meshes)
    w, d = allm.extents[:2]
    pos = positions(a.count, w, d)
    cfg = project_config(a.count)
    print("tower at", TOWER, "rows end y", max(y for _, y in pos) + d / 2)
    name = f"UTAS_keychain_X2D_{a.count}pcs"
    src = os.path.join(out, name + "_project.3mf")
    write_3mf(meshes, src, pos, cfg)
    for m, n in zip(meshes, ["base_white_ABS", "orange_PLA", "blue_ABS"]):
        m.export(os.path.join(out, f"utas_part_{n}.stl"))
    log = os.path.join(out, name + "_slice.log")
    cmd = f'{a.bambu} --debug 2 --allow-mix-temp --slice 0 --outputdir "{out}" --export-3mf "{name}.gcode.3mf" "{src}"'
    r = subprocess.run(cmd, shell=True, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    print("slice exit", r.returncode, "size", allm.extents.round(1), "copies", len(pos))
