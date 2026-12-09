"""Workshop giveaway keychain for the Bambu Lab X2D (AMS Pro + aux head), sliced and ready to print.

Tag: UTAS logo on the right (orange PLA + blue ABS), title + date in blue ABS on the left, white ABS base,
keyring hole on the left. Same filament setup as ../h2d/make_utas_x2d.py:
  1 white ABS (main head, AMS) - 2 orange PLA (aux head alone, external spool) - 3 blue ABS (main head, AMS)

Usage: python3 make_workshop.py --title "ورشة عمل" --sub "٩ ديسمبر ٢٠٢٦" --count 0 (0 = full bed) --bambu <bambu-studio>
"""
import argparse, os, sys, subprocess
import trimesh
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "h2d"))
sys.path.insert(0, os.path.join(HERE, "..", "uae-national-day"))
import make_utas_x2d as X          # filament setup, project config, 3MF writer, X2D bed layout
import make_keychain as K          # UTAS logo polygons
import make_uae as U               # text_shape, rounded_rect, preview

FONT = os.path.join(HERE, "IBMPlexSansArabic-Bold.ttf")   # brand font of the UAE Eid Al Etihad identity, OFL
BASE_T, LOGO_TOP, SINK = X.BASE_T, X.LOGO_TOP, X.SINK


POPPINS_XB = os.path.join(HERE, "Poppins-ExtraBold.ttf")
POPPINS_B = os.path.join(HERE, "Poppins-Bold.ttf")


def spaced(t):
    return "\u2009".join(t)       # thin spaces = letter spacing


def hair(t):
    return "\u200a".join(t)       # hair spaces: keeps every gap between letters >= 0.6 mm


def shapes(title, sub):
    """Compact tag ~59 x 19 mm sized for a 0.4 mm nozzle: every text stroke >= 0.8 mm (two lines),
    gaps >= 0.6 mm (checked with check_printable). Full UTAS emblem 14 mm tall on the left,
    TITLE (blue) over SUB (orange) over a thick blue bar on the right, keyring hole on the left end."""
    parts = sorted(getattr(K.logo_full, "geoms", [K.logo_full]), key=lambda g: g.bounds[0])
    s = 14.0 / (K.logo_full.bounds[3] - K.logo_full.bounds[1])
    orange, blue = (affinity.scale(p, s, s, origin=(0, 0)).buffer(-0.1) for p in parts)   # 0.9 mm white gap
    t1 = U.text_shape(hair(title), POPPINS_XB, 4.5, 0, 0)
    t2 = U.text_shape(hair(sub), POPPINS_XB, 4.5, 0, 0)
    tw = max(t1.bounds[2] - t1.bounds[0], t2.bounds[2] - t2.bounds[0])
    lb = unary_union([orange, blue]).bounds
    lw = lb[2] - lb[0]
    M_, GAP = 2.5, 3.0
    W, H = M_ + lw + GAP + tw + M_, 14.0 + 2 * M_
    lx = -W / 2 + M_ + lw / 2
    orange, blue = (affinity.translate(p, lx - (lb[0] + lb[2]) / 2, -(lb[1] + lb[3]) / 2) for p in (orange, blue))
    tx = W / 2 - M_ - tw / 2
    # text block (top -> bottom): TITLE 4.5 | 2.0 gap | SUB 4.5 | 0.9 gap | thick blue bar 1.6  = 13.5 mm, centred
    t1 = affinity.translate(t1, tx, 4.5)
    t2 = affinity.translate(t2, tx, -2.0)
    bar = U.rounded_rect(tw, 1.6, 0.5, tx, -5.95)
    body = U.rounded_rect(W, H, 4.0)
    ring, hole = U.ring_tab(-W / 2 - 1.4, 0)
    base = unary_union([body, ring]).difference(hole)
    return base, unary_union([orange, t2]), unary_union([blue, t1, bar])


def check_printable(g, stroke=0.8, gap=0.6):
    """(share of the shape kept by an opening of stroke/2, share added by a closing of gap/2)."""
    keep = g.buffer(-stroke / 2).buffer(stroke / 2).area / g.area
    fill = (g.buffer(gap / 2).buffer(-gap / 2).area - g.area) / g.area
    return round(keep, 3), round(fill, 3)


def meshes(title, sub):
    base2d, orange, blue = shapes(title, sub)
    ext = lambda g, h, z0=0: trimesh.creation.extrude_polygon(g, h).apply_translation([0, 0, z0]) \
        if g.geom_type == "Polygon" else trimesh.util.concatenate([trimesh.creation.extrude_polygon(p, h).apply_translation([0, 0, z0]) for p in g.geoms])
    pocket = ext(orange, SINK + 0.01, BASE_T - SINK)
    base = trimesh.boolean.difference([ext(base2d, BASE_T), pocket], engine="manifold")
    o = ext(orange, LOGO_TOP - (BASE_T - SINK), BASE_T - SINK)
    b = trimesh.boolean.union([ext(p, LOGO_TOP - BASE_T, BASE_T) for p in getattr(blue, "geoms", [blue])], engine="manifold")
    allm = trimesh.util.concatenate([base, o, b])
    c = allm.bounds.mean(axis=0)
    for m in (base, o, b):
        m.apply_translation([-c[0], -c[1], 0])
    return [base, o, b], (base2d, orange, blue)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", default="3D PRINTING")
    ap.add_argument("--sub", default="WORKSHOP")
    ap.add_argument("--count", type=int, default=0)
    ap.add_argument("--bambu", required=True)
    a = ap.parse_args()
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    ms, (b2, o2, bl2) = meshes(a.title, a.sub)
    print("printability blue", check_printable(bl2), "orange", check_printable(o2))
    U.preview(b2, bl2.union(o2), o2, os.path.join(out, "workshop_preview_raw.png"), ("white", "black", "red"))
    allm = trimesh.util.concatenate(ms)
    w, d = allm.extents[:2]
    n = a.count or 999
    full = X.positions(999, w, d)
    full = [p for p in full if p[1] + d / 2 <= 256 - 8 - 35 - 4]      # leave room behind for the prime tower
    pos = full[:n] if a.count else full
    X.positions(len(pos), w, d)                                          # recompute tower position for this count
    cfg = X.project_config(len(pos))
    name = f"Workshop_keychain_X2D_{len(pos)}pcs"
    src = os.path.join(out, name + "_project.3mf")
    X.write_3mf(ms, src, pos, cfg)
    trimesh.boolean.union(ms, engine="manifold").export(os.path.join(out, "workshop_keychain_single.stl"))
    log = os.path.join(out, name + "_slice.log")
    cmd = f'{a.bambu} --debug 2 --allow-mix-temp --slice 0 --outputdir "{out}" --export-3mf "{name}.gcode.3mf" "{src}"'
    r = subprocess.run(cmd, shell=True, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    print("slice exit", r.returncode, "piece", allm.extents.round(1), "copies", len(pos), "tower", X.TOWER)
