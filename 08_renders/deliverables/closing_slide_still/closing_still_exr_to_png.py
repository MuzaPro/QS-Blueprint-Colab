"""Make display PNGs (and JPEGs) from the closing still EXRs (no GPU, never saves the .blend).

The EXRs are scene-linear ACEScg (for grading). The PNGs get the .blend's own view transform
(AgX, Medium High Contrast), sRGB, 16-bit to avoid banding in the dark gradients. The JPEGs
(quality 95) get the same transform.

Run:  blender -b --factory-startup closing_slide_still_v05.blend --python closing_still_exr_to_png.py -- [version] [--jpg]
      version defaults to the .blend's own (v05 from closing_slide_still_v05.blend)
"""
import bpy, os, sys

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
pos = [a for a in args if not a.startswith("--")]
ver = pos[0] if pos else bpy.path.basename(bpy.data.filepath).rsplit("_", 1)[-1].split(".")[0]
sc = bpy.context.scene
HERE = os.path.dirname(bpy.data.filepath)
NAMES = {1: "closing_still_%s_no_mode" % ver, 2: "closing_still_%s_mode_UC2" % ver}
formats = [("PNG", ".png")] + ([("JPEG", ".jpg")] if "--jpg" in args else [])
ims = sc.render.image_settings
for f, name in NAMES.items():
    src = os.path.join(HERE, "Render", "closing_still_%s_%04d.exr" % (ver, f))
    img = bpy.data.images.load(src)
    img.colorspace_settings.name = "ACEScg"
    for fmt, ext in formats:
        ims.file_format = fmt
        ims.color_mode = "RGB"
        if fmt == "PNG":
            ims.color_depth = "16"
        else:
            ims.quality = 95
        dst = os.path.join(HERE, "Render", name + ext)
        img.save_render(dst, scene=sc)
        print("[OUT]", dst, img.size[:])
