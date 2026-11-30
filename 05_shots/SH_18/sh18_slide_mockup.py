"""Preview a transparent slide still inside the real slide mockup.

usage: python sh18_slide_mockup.py <render.png> <out.jpg> [x0 y0 x1 y1]

Blacks out the old image panel of 11_reference/qs_slides_mockups/architecture_slide_mockup.jpg
(1724x969) and fits the render (alpha-composited) into the box (default 840,190 -> 1700,830).
Use it to judge size, legibility and edges at real slide scale before sending anything.
"""
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SLIDE = os.path.join(HERE, "..", "..", "11_reference", "qs_slides_mockups", "architecture_slide_mockup.jpg")

slide = Image.open(SLIDE).convert("RGBA")
r = Image.open(sys.argv[1]).convert("RGBA")
box = [int(v) for v in sys.argv[3:7]] if len(sys.argv) > 6 else [840, 190, 1700, 830]

ImageDraw.Draw(slide).rectangle([860, 200, 1640, 815], fill=(0, 0, 0, 255))  # hide old panel
bw, bh = box[2] - box[0], box[3] - box[1]
sc = min(bw / r.width, bh / r.height)
r = r.resize((int(r.width * sc), int(r.height * sc)), Image.LANCZOS)
slide.alpha_composite(r, (box[0] + (bw - r.width) // 2, box[1] + (bh - r.height) // 2))
slide.convert("RGB").save(sys.argv[2], quality=92)
print("wrote", sys.argv[2])
