"""UTAS logo keychain, 3 colours as LAYERS (not painted multicolour):
  Z 0.0-1.6 black base, Z 1.6-2.4 white logo, Z 2.4-3.0 red on the orange part of the logo.
Reuses the outline from make_keychain.py. Writes out/utas_3layer.stl and a preview.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "uae-national-day"))
import make_keychain as K        # builds the base outline + logo polygons
import make_uae as U
from shapely import affinity

parts = sorted(getattr(K.logo, "geoms", [K.logo]), key=lambda g: g.bounds[0])
orange = parts[0]                # left "U" piece = orange in the original logo
base, white, red = K.base, K.logo, orange
dx, dy = -K.bx0, -K.by0
base, white, red = (affinity.translate(g, dx, dy) for g in (base, white, red))
mesh, white, red = U.build_mesh(base, white, red)
mesh.export(os.path.join(HERE, "out", "utas_3layer.stl"))
U.preview(base, white, red, os.path.join(HERE, "out", "utas_3layer_preview.png"), ("black", "white", "red"))
print("size", mesh.extents.round(2), "watertight", mesh.is_watertight, "volume", round(mesh.volume, 1))
