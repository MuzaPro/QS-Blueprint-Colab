"""Finish the v15 slide stills after sh18_slide_v15_build.py has rendered them.

usage: python sh18_slide_v15_finish.py

In 08_renders/stills/slide_v15/:
  - renames each Blender render (16-bit RGBA) to *_16bit.png
  - writes the plain-named 8-bit RGBA PNG next to it (opens in every tool)
  - writes mockups/on_slide_<view>.jpg (hardware only, then with the shadow layer on mid-grey)
    for checking; these are not for the designers
Needs opencv-python (PIL truncates 16-bit RGBA) and Pillow.
"""
import os
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "08_renders", "stills", "slide_v15"))
MOCK = os.path.join(OUT, "mockups")
os.makedirs(MOCK, exist_ok=True)

for view in ("topdown", "angled"):
    for layer in ("", "_shadow"):
        base = f"QS_architecture_{view}_transparent{layer}"
        src = os.path.join(OUT, base + ".png")
        hi = os.path.join(OUT, base + "_16bit.png")
        if os.path.exists(src):
            im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
            if im.dtype == np.uint16:
                os.replace(src, hi)
        im = cv2.imread(hi, cv2.IMREAD_UNCHANGED)
        assert im is not None and im.dtype == np.uint16 and im.shape[2] == 4, hi
        lo = np.round(im.astype(np.float32) / 257.0).astype(np.uint8)
        cv2.imwrite(os.path.join(OUT, base + ".png"), lo, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        print("wrote", base, im.shape[1], "x", im.shape[0])

    main = os.path.join(OUT, f"QS_architecture_{view}_transparent.png")
    subprocess.run([sys.executable, os.path.join(HERE, "sh18_slide_mockup.py"), main,
                    os.path.join(MOCK, f"on_slide_{view}.jpg")], check=True)
    # Shadow check: the shadow layer under the image, on mid-grey and on black, side by side.
    sh = Image.open(os.path.join(OUT, f"QS_architecture_{view}_transparent_shadow.png")).convert("RGBA")
    hw = Image.open(main).convert("RGBA")
    w, h = hw.size
    sheet = Image.new("RGB", (w, h * 2))
    for i, g in enumerate((128, 0)):
        bg = Image.new("RGBA", (w, h), (g, g, g, 255))
        bg.alpha_composite(sh)
        bg.alpha_composite(hw)
        sheet.paste(bg.convert("RGB"), (0, i * h))
    sheet.thumbnail((2400, 2400))
    sheet.save(os.path.join(MOCK, f"shadow_check_{view}.jpg"), quality=90)
# Opaque background version (angled only, RGB): same 16/8-bit treatment, plus a slide mockup.
base = "QS_architecture_angled_background"
src, hi = os.path.join(OUT, base + ".png"), os.path.join(OUT, base + "_16bit.png")
if os.path.exists(src) or os.path.exists(hi):
    if os.path.exists(src) and cv2.imread(src, cv2.IMREAD_UNCHANGED).dtype == np.uint16:
        os.replace(src, hi)
    im = cv2.imread(hi, cv2.IMREAD_UNCHANGED)
    cv2.imwrite(src, np.round(im.astype(np.float32) / 257.0).astype(np.uint8),
                [cv2.IMWRITE_PNG_COMPRESSION, 9])
    subprocess.run([sys.executable, os.path.join(HERE, "sh18_slide_mockup.py"), src,
                    os.path.join(MOCK, "on_slide_angled_background.jpg")], check=True)
    print("wrote", base)
print("done")
