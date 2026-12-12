#!/usr/bin/env python3
"""Génère les icônes PNG de l'app : python3 icons.py <dossier_sortie>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
BG, FG = (31, 42, 68), (244, 194, 91)

def icon(size, maskable=False, radius=True):
    s = size * 4  # dessin en grand puis réduction = antialiasing
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable or not radius:
        d.rectangle([0, 0, s, s], fill=BG)
    else:
        d.rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * 0.22), fill=BG)
    # zone sûre : 80 % pour maskable, 90 % sinon
    scale = 0.52 if maskable else 0.66
    font = ImageFont.truetype(FONT, int(s * scale), index=0)
    bbox = d.textbbox((0, 0), "星", font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((s - w) / 2 - bbox[0], (s - h) / 2 - bbox[1]), "星", font=font, fill=FG)
    return img.resize((size, size), Image.LANCZOS)

os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
icon(192).save(os.path.join(OUT, "icons", "icon-192.png"))
icon(512).save(os.path.join(OUT, "icons", "icon-512.png"))
icon(512, maskable=True).save(os.path.join(OUT, "icons", "maskable-512.png"))
icon(180, radius=False).convert("RGB").save(os.path.join(OUT, "icons", "apple-touch-icon.png"))
icon(32).save(os.path.join(OUT, "icons", "favicon-32.png"))
print("icônes OK")
