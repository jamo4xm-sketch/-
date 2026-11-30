"""Draw a top-view plate preview (no OpenGL needed) and add it to a sliced Bambu .gcode.3mf.
The G-code itself is not touched, so its MD5 stays valid."""
import sys, zipfile, shutil, io, re, numpy as np, trimesh
from PIL import Image, ImageDraw

def render(meshes_colours, positions, bed=256, size=512):
    s = size / bed
    img = Image.new("RGB", (size, size), (52, 54, 58))
    d = ImageDraw.Draw(img)
    for x in range(0, bed, 32):
        d.line([(x * s, 0), (x * s, size)], fill=(62, 64, 68))
        d.line([(0, x * s), (size, x * s)], fill=(62, 64, 68))
    for px, py in positions:
        for m, col in meshes_colours:                       # draw lower parts first
            tri = m.triangles[m.face_normals[:, 2] > 0.9]
            for t in tri:
                d.polygon([((px + x) * s, (bed - (py + y)) * s) for x, y, _ in t], fill=col)
    return img

def inject(gcode3mf, img):
    tmp = gcode3mf + ".tmp"
    with zipfile.ZipFile(gcode3mf) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "Metadata/model_settings.config":
                txt = data.decode()
                if "thumbnail_file" not in txt:
                    txt = txt.replace('<metadata key="gcode_file"', '<metadata key="thumbnail_file" value="Metadata/plate_1.png"/>\n    <metadata key="thumbnail_no_light_file" value="Metadata/plate_no_light_1.png"/>\n    <metadata key="top_file" value="Metadata/top_1.png"/>\n    <metadata key="pick_file" value="Metadata/pick_1.png"/>\n    <metadata key="gcode_file"', 1)
                data = txt.encode()
            zout.writestr(item, data)
        for name, im in [("plate_1.png", img), ("plate_no_light_1.png", img), ("top_1.png", img), ("pick_1.png", img),
                         ("plate_1_small.png", img.resize((128, 128)))]:
            b = io.BytesIO(); im.save(b, "PNG"); zout.writestr("Metadata/" + name, b.getvalue())
    shutil.move(tmp, gcode3mf)
