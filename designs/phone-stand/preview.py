"""Render preview.png of phone_stand.stl from two angles (matplotlib, no display)."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

HERE = os.path.dirname(os.path.abspath(__file__))
mesh = trimesh.load(os.path.join(HERE, "phone_stand.stl"))
tri = mesh.vertices[mesh.faces]
light = np.array([-0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
shade = 0.35 + 0.65 * np.clip(mesh.face_normals @ light, 0, 1)
colors = np.c_[0.18 + 0.6 * shade, 0.45 + 0.45 * shade, 0.55 + 0.4 * shade, np.ones(len(shade))].clip(0, 1)

fig = plt.figure(figsize=(12, 6), dpi=130)
for i, (elev, azim, title) in enumerate([(22, -55, "Front 3/4"), (18, 130, "Back 3/4")]):
    ax = fig.add_subplot(1, 2, i + 1, projection="3d")
    ax.add_collection3d(Poly3DCollection(tri, facecolors=colors, edgecolor=(0, 0, 0, 0.15), linewidths=0.2))
    lo, hi = mesh.bounds
    c, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()
    ax.set_title(title)
plt.tight_layout()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "preview.png")
plt.savefig(out)
print(out)
