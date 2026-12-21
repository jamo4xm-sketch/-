"""UTAS emblem keychain for the Original Prusa i3 MK3S+ (one extruder): colour by LAYERS.
  Z 0 .. BASE        base (colour 1)
  top 2 layers       raised logo (colour 2)  -> M600 colour change inserted at the first logo layer
Single solid body (base and logo are one mesh), so nothing can separate.

Usage: python3 make_prusa_logo.py --logo 40 --base 1.2 --copies 6
"""
import argparse, os, re, subprocess, sys
import numpy as np, trimesh
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "keychain"))
import make_keychain as K          # traced UTAS emblem (K.logo_full)
import prusa_profiles as P

BUNDLE = "/usr/share/PrusaSlicer/profiles/PrusaResearch.ini"
PRINTER, FILAMENT = "Original Prusa i3 MK3S & MK3S+", "Prusament PLA"
PROFILES = {0.2: "0.20mm SPEED @MK3", 0.3: "0.30mm DRAFT @MK3"}
FIRST = 0.2                         # first layer height in both profiles
LAYER = 0.2
LOGO_LAYERS = 2
MARGIN, RING_OUT, RING_HOLE, HOLE_CLEAR = 1.8, 8.0, 4.0, 1.0


def outline(logo_h):
    s = logo_h / (K.logo_full.bounds[3] - K.logo_full.bounds[1])
    logo = affinity.scale(K.logo_full, s, s, origin=(0, 0))
    parts = sorted(logo.geoms, key=lambda g: g.bounds[0])
    orange, blue = parts
    ob = orange.bounds
    cx, cy = (ob[0] + ob[2]) / 2, ob[3] + RING_OUT / 2 - 0.6
    while Point(cx, cy).buffer(RING_HOLE / 2).distance(blue) < HOLE_CLEAR:
        cx -= 0.1
    ring = Point(cx, cy).buffer(RING_OUT / 2, resolution=48)
    hole = Point(cx, cy).buffer(RING_HOLE / 2, resolution=48)
    base = unary_union([logo.buffer(MARGIN, resolution=24), ring])
    base = Polygon(base.exterior).buffer(1.0, resolution=24).buffer(-1.0, resolution=24)
    base = Polygon(base.exterior).difference(hole)
    return base, logo


def mesh(logo_h, base_t, three=False):
    base2d, logo = outline(logo_h)
    top = base_t + LOGO_LAYERS * LAYER
    ext = lambda g, z0, z1: trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, z1 - z0).apply_translation([0, 0, z0])
                                                     for p in getattr(g, "geoms", [g])])
    parts = [ext(base2d, 0, base_t + 0.001), ext(logo, base_t, top)]
    if three:   # 3 colours: the orange part goes 2 layers higher (colour 3), the blue part stays at colour 2
        orange = sorted(logo.geoms, key=lambda g: g.bounds[0])[0]
        parts.append(ext(orange, top - 0.001, top + LOGO_LAYERS * LAYER))
    m = trimesh.boolean.union(parts, engine="manifold")
    m.apply_translation([-m.bounds[0][0], -m.bounds[0][1], 0])
    assert m.is_watertight and m.is_volume and m.body_count == 1
    return m, base2d, logo


FAST = {  # tuned for small flat PLA parts on a MK3S+ (Prusa defaults are 20 / 80 / 40 / 35 mm/s)
    "first_layer_speed": "30", "first_layer_extrusion_width": "0.5",
    "solid_infill_speed": "120", "top_solid_infill_speed": "70", "infill_speed": "120",
    "perimeter_speed": "60", "external_perimeter_speed": "45", "small_perimeter_speed": "40", "gap_fill_speed": "60",
    "default_acceleration": "1250", "infill_acceleration": "1250", "perimeter_acceleration": "1000",
}


def slice_(stl, copies, base_t, out_gcode, extra=None, changes=None):
    cfg = P.config(BUNDLE, PRINTER, PROFILES[LAYER], FILAMENT, {**FAST, **(extra or {})})
    ini = out_gcode + ".ini"
    P.write(cfg, ini)
    cmd = ["prusa-slicer", "--export-gcode", "--load", ini, "--duplicate", str(copies), "--center", "125,105",
           "--output", out_gcode, stl]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stdout + r.stderr)
    g = open(out_gcode).read()
    # colour change before the first logo layer (same block PrusaSlicer writes for a GUI colour change)
    # colour changes before the first layer of each colour band (same block PrusaSlicer writes for a GUI colour change)
    for z, colour, note in (changes or [(base_t + LAYER, "#2850B4", "logo layers")]):
        z = round(z, 2)
        pat = re.compile(r"(;LAYER_CHANGE\n;Z:%s\n;HEIGHT:[\d.]+\n)" % re.escape(f"{z:g}"))
        m = pat.search(g)
        if not m:
            raise SystemExit(f"layer Z={z} not found")
        g = g[:m.end()] + f";COLOR_CHANGE,T0,{colour}\nM600 ; change filament: {note}\n" + g[m.end():]
    open(out_gcode, "w").write(g)
    t = re.search(r"; estimated printing time \(normal mode\) = (.+)", g).group(1)
    w = re.search(r"; filament used \[g\] = ([\d.]+)", g).group(1)
    return t, float(w), g.count("\nM600")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--logo", type=float, default=40.0, help="emblem height in mm")
    ap.add_argument("--base", type=float, default=1.2, help="base thickness in mm (first layer 0.2 + whole layers)")
    ap.add_argument("--layer", type=float, default=0.2, choices=[0.2, 0.3])
    ap.add_argument("--copies", type=int, default=6)
    ap.add_argument("--name", default="UTAS_logo_MK3S")
    ap.add_argument("--three", action="store_true", help="3 colours: base / blue (both logo parts) / orange raised")
    a = ap.parse_args()
    LAYER = a.layer
    assert abs(((a.base - FIRST) / LAYER) - round((a.base - FIRST) / LAYER)) < 1e-6, "base must be 0.2 + whole layers"
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    m, base2d, logo = mesh(a.logo, a.base, a.three)
    stl = os.path.join(out, f"{a.name}_single.stl")
    m.export(stl)
    g = os.path.join(out, f"{a.name}_{a.copies}pcs_PLA_{LAYER}mm.gcode")
    changes = [(a.base + LAYER, "#2850B4", "colour 2 (blue)")]
    if a.three:
        changes.append((a.base + (LOGO_LAYERS + 1) * LAYER, "#F7941D", "colour 3 (orange)"))
    t, w, n = slice_(stl, a.copies, a.base, g, changes=changes)
    print(f"size {m.extents[0]:.1f} x {m.extents[1]:.1f} x {m.extents[2]:.1f} mm | {a.copies} pcs | time {t} | {w} g | M600 x{n}")
