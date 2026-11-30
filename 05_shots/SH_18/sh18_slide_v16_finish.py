"""Finish the v16 slide stills after sh18_slide_v15_build.py ... bg ver=v16 has rendered them.

usage: python sh18_slide_v16_finish.py

In 08_renders/stills/slide_v16/, for each view (angled, topdown), dark-background version only
(the client doesn't need transparency this round):
  - renames Blender's 16-bit render to *_16bit.png and writes the plain-named 8-bit PNG
  - writes mockups/on_slide_<view>.jpg (the still placed in the slide mockup), for checking
  - writes README.txt
Needs opencv-python (PIL truncates 16-bit PNGs) and Pillow.
"""
import os
import subprocess
import sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "08_renders", "stills", "slide_v16"))
MOCK = os.path.join(OUT, "mockups")
os.makedirs(MOCK, exist_ok=True)

for view in ("angled", "topdown"):
    base = f"QS_architecture_{view}_background"
    src, hi = os.path.join(OUT, base + ".png"), os.path.join(OUT, base + "_16bit.png")
    if os.path.exists(src) and cv2.imread(src, cv2.IMREAD_UNCHANGED).dtype == np.uint16:
        os.replace(src, hi)
    im = cv2.imread(hi, cv2.IMREAD_UNCHANGED)
    assert im is not None and im.dtype == np.uint16, hi
    cv2.imwrite(src, np.round(im.astype(np.float32) / 257.0).astype(np.uint8),
                [cv2.IMWRITE_PNG_COMPRESSION, 9])
    subprocess.run([sys.executable, os.path.join(HERE, "sh18_slide_mockup.py"), src,
                    os.path.join(MOCK, f"on_slide_{view}.jpg")], check=True)
    print("wrote", base, im.shape[1], "x", im.shape[0])

open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8").write("""Quantum Source - architecture stills (v16, Nov 30)

QS_architecture_angled_background.png    three-quarter view from the front, dark background
QS_architecture_topdown_background.png   flat plan view from above, dark background
*_16bit.png                              same images at 16 bits per channel (for grading)

Rendered from SH_18 (sh_18_architecture_intro_16.blend, frame 3146) without the logic card.
Floor drawing: card 08b v6 (processor lines meet its pins; the classical readout is dashed,
so solid lines are photonic waveguides). Photons sit on the white waveguide lines.
Station numbers are brand cyan #4DDDEC. The small labels are part of the image; set them as
live text in the slide if they need to be readable at slide size.
mockups/ holds previews of each still in the slide; they are not deliverables.
""")
print("done")
