"""Render one review JPEG of a closing_slide_still_vNN.blend (user, Dec 2: "only render a simple jpeg").

One GPU frame, 3840x2160, up to 256 samples, 38 s Cycles cap (within the 45 s work budget),
JPEG quality 92 with the file's view transform. Never saves the .blend.

Run:  blender -b --factory-startup closing_slide_still_v03.blend --python closing_still_jpeg_render.py -- [frame]
      frame 1 = no mode, 2 = UC2 mode lit (default 2); optional second arg = resolution % (50 = FHD)
"""
import bpy, os, sys

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
frame = int(args[0]) if args else 2
pct = int(args[1]) if len(args) > 1 else 100      # 50 = FHD
sc = bpy.context.scene
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"
sc.cycles.samples, sc.cycles.time_limit = 256, 38
sc.render.resolution_percentage = pct
ims = sc.render.image_settings
ims.file_format, ims.color_mode, ims.quality = "JPEG", "RGB", 92
name = {1: "no_mode", 2: "mode_UC2"}[frame]
sc.frame_set(frame)
sc.render.filepath = os.path.join(os.path.dirname(bpy.data.filepath), "Render", "closing_still_%s_%s%s.jpg" % (bpy.path.basename(bpy.data.filepath).rsplit("_", 1)[-1].split(".")[0], name, "" if pct == 100 else "_FHD" if pct == 50 else "_%dpct" % pct))
bpy.ops.render.render(write_still=True)
print("[JPEG]", sc.render.filepath)
