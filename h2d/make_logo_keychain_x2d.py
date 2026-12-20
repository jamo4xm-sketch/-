"""The first UTAS emblem keychain, redone: complete logo (the keyring hole no longer bites into the blue part),
sized as large as possible while ~50 still fit on one Bambu Lab X2D plate (9 x 6 grid, prime tower behind).
Colours as make_utas_x2d.py: white ABS base + blue ABS (main head, AMS), orange PLA alone on the aux head (Ext).

Usage: python3 make_logo_keychain_x2d.py --count 50 --bambu <bambu-studio>
"""
import argparse, os, subprocess, sys
import numpy as np, trimesh
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "keychain"))
import make_keychain as K          # traced UTAS emblem (K.logo_full = complete, un-notched)
import make_utas_x2d as X          # X2D filaments, project config, 3MF writer, bed layout

MARGIN, RING_OUT, RING_HOLE, HOLE_CLEAR = 1.6, 7.0, 3.6, 0.9
UNDERCUT = 0.5                      # orange key is this much wider below the white lip on every side
GAP = 2.0                           # space between keychains on the plate
COLS, ROWS = 9, 6                   # 54 places -> 50 pieces
X_MIN, X_MAX, Y_MIN, Y_MAX = 22.0, 254.0, 6.0, 250.0   # X2D: aux head reaches x >= 20.5; front purge line at y ~ 0
AREA_W, AREA_H = X_MAX - X_MIN, Y_MAX - Y_MIN
# the prime tower goes into the free places of the last row (54 places - 50 keychains)


def outline(logo_h):
    parts = sorted(K.logo_full.geoms, key=lambda g: g.bounds[0])
    s = logo_h / (K.logo_full.bounds[3] - K.logo_full.bounds[1])
    orange, blue = (affinity.scale(p, s, s, origin=(0, 0)) for p in parts)
    ob = orange.bounds
    # keyring in the empty corner above the orange part, moved left/down until the hole clears the blue part
    cx, cy = (ob[0] + ob[2]) / 2, ob[3] + RING_OUT / 2 - 0.6
    while Point(cx, cy).buffer(RING_HOLE / 2).distance(blue) < HOLE_CLEAR:
        cx -= 0.1
    ring = Point(cx, cy).buffer(RING_OUT / 2, resolution=48)
    hole = Point(cx, cy).buffer(RING_HOLE / 2, resolution=48)
    base = unary_union([orange.buffer(MARGIN, resolution=24), blue.buffer(MARGIN, resolution=24), ring])
    base = Polygon(base.exterior).buffer(0.8, resolution=24).buffer(-0.8, resolution=24)
    base = Polygon(base.exterior).difference(hole)
    assert orange.intersection(hole.buffer(HOLE_CLEAR - 0.01)).is_empty and blue.intersection(hole.buffer(HOLE_CLEAR - 0.01)).is_empty
    return base, orange, blue


def largest_logo():
    """Biggest emblem height whose keychain still fits COLS x ROWS in the plate area."""
    best = None
    for h in np.arange(24.0, 34.0, 0.25):
        b = outline(h)[0].bounds
        w, d = b[2] - b[0], b[3] - b[1]
        if COLS * w + (COLS - 1) * GAP <= AREA_W and ROWS * d + (ROWS - 1) * GAP <= AREA_H:
            best = h
    return best


def grid(n, w, d):
    """COLS x ROWS grid filling the plate; the prime tower sits in the empty places at the end of the last row."""
    W, D = COLS * w + (COLS - 1) * GAP, ROWS * d + (ROWS - 1) * GAP
    x0 = X_MIN + (AREA_W - W) / 2
    y0 = Y_MIN + (AREA_H - D) / 2
    pos = [(x0 + w / 2 + i * (w + GAP), y0 + d / 2 + j * (d + GAP)) for j in range(ROWS) for i in range(COLS)][:n]
    free = COLS * ROWS - n
    assert free * (w + GAP) >= 34, "no room left for the prime tower"
    X.TOWER[0] = x0 + (COLS - free) * (w + GAP) + 2.0          # lower-left corner of the tower, in the free places
    X.TOWER[1] = y0 + (ROWS - 1) * (d + GAP) + 1.0
    return pos


def meshes(logo_h):
    """Locked-in parts (PLA does not stick to ABS, so the orange is held mechanically):
      white ABS base  z 0.0-1.6  full outline, minus the orange pocket
      orange PLA      z 0.6-1.2  key = orange shape grown by UNDERCUT  (hidden under the white lip)
                      z 1.2-2.4  orange shape (visible top, PLA on its own PLA key)
      blue ABS        z 1.2-2.4  sunk 0.4 mm into the white base (ABS on ABS fuses, and the pocket holds it sideways)
    The white lip (z 1.2-1.6) covers the wider key, so the orange cannot be pulled out upwards."""
    base2d, orange, blue = outline(logo_h)
    key = orange.buffer(UNDERCUT, resolution=24).intersection(base2d.buffer(-(MARGIN - UNDERCUT) / 2 - 0.4))
    ext = lambda g, z0, z1: trimesh.creation.extrude_polygon(g, z1 - z0).apply_translation([0, 0, z0])
    Z_KEY, Z_LIP, Z_BASE, Z_TOP = 0.6, 1.2, X.BASE_T, X.LOGO_TOP
    base = trimesh.boolean.difference([ext(base2d, 0, Z_BASE), ext(key, Z_KEY, Z_LIP + 0.001), ext(orange, Z_LIP, Z_BASE + 0.01),
                                       ext(blue, Z_LIP, Z_BASE + 0.01)], engine="manifold")
    o = trimesh.boolean.union([ext(key, Z_KEY, Z_LIP + 0.001), ext(orange, Z_LIP, Z_TOP)], engine="manifold")
    b = ext(blue, Z_LIP, Z_TOP)
    for m in (base, o, b):
        assert m.is_watertight and m.is_volume
    # parts must touch but not overlap
    assert trimesh.boolean.intersection([base, o], engine="manifold").volume < 0.05
    assert trimesh.boolean.intersection([base, b], engine="manifold").volume < 0.05
    allm = trimesh.util.concatenate([base, o, b])
    c = allm.bounds.mean(axis=0)
    for m in (base, o, b):
        m.apply_translation([-c[0], -c[1], 0])
    return [base, o, b]


def section_preview(ms, path):
    """Side cut through the orange part, to show the lock."""
    from PIL import Image, ImageDraw
    cols = [(235, 235, 235), (247, 148, 29), (40, 80, 180)]
    ys = ms[1].bounds[:, 1].mean()
    S = 40
    x0, x1 = min(m.bounds[0][0] for m in ms) - 1, max(m.bounds[1][0] for m in ms) + 1
    img = Image.new("RGB", (int((x1 - x0) * S), int(4.0 * S)), (60, 62, 66))
    d = ImageDraw.Draw(img)
    for m, c in zip(ms, cols):
        sec = m.section(plane_origin=[0, ys, 0], plane_normal=[0, 1, 0])
        if sec is None:
            continue
        for e in sec.entities:
            pts = sec.vertices[e.points]
            d.polygon([((x - x0) * S, (3.4 - z) * S) for x, _, z in pts], fill=c, outline=(20, 20, 20))
    img.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=50)
    ap.add_argument("--bambu", required=True)
    a = ap.parse_args()
    out = os.path.join(HERE, "out_logo")
    os.makedirs(out, exist_ok=True)
    h = largest_logo()
    ms = meshes(h)
    allm = trimesh.util.concatenate(ms)
    w, d = allm.extents[:2]
    pos = grid(a.count, w, d)
    cfg = X.project_config(a.count)
    cfg["prime_tower_width"] = "30"
    cfg["skirt_loops"] = "0"            # the skirt would run to the very edge of the plate
    name = f"UTAS_logo_keychain_X2D_{a.count}pcs"
    src = os.path.join(out, name + "_project.3mf")
    X.write_3mf(ms, src, pos, cfg)
    section_preview(ms, os.path.join(out, "lock_cross_section.png"))
    trimesh.boolean.union(ms, engine="manifold").export(os.path.join(out, "UTAS_logo_keychain_single.stl"))
    for m, n in zip(ms, ["base_white_ABS", "orange_PLA", "blue_ABS"]):
        m.export(os.path.join(out, f"part_{n}.stl"))
    log = os.path.join(out, name + "_slice.log")
    r = subprocess.run(f'{a.bambu} --debug 2 --allow-mix-temp --slice 0 --outputdir "{out}" --export-3mf "{name}.gcode.3mf" "{src}"',
                       shell=True, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    print(f"slice exit {r.returncode}  logo {h:.2f} mm  keychain {w:.1f} x {d:.1f} x {allm.extents[2]:.1f} mm  copies {len(pos)}  tower {X.TOWER}")
