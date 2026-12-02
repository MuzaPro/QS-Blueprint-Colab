"""Build website_pentet_loop_beauty_v01.blend from website_pentet_loop_v02.blend (never writes v02).

User, Dec 1: a beauty version of the horizontal (16:9) composition **without the logic card**.
Composition unchanged ("it's kinda cool that it's all in the right third mostly"), but with the
vertical version's focus shift that follows the photon ("it was good").

  - Card_16_v2 and the web_callouts collection (call-out pieces, leaders) are hidden in render
    and viewport (not deleted).
  - Web_focus is keyed exactly as in web_pentet_loop_vertical_v01_build.py (FOCUS_KEYS).
  - Everything else is v02: camera, photon, modes, mode visibility patch, lights, floor.

Run:  blender -b --factory-startup --python web_pentet_loop_beauty_v01_build.py -- [--force]
"""
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "website_pentet_loop_v02.blend")
OUT = os.path.join(HERE, "website_pentet_loop_beauty_v01.blend")

FOCUS_Z = 1.1
F_HOME = (5.0, 9.0)
F_GEN = (2.6, 0.0)
F_UC = [(5.0, 6.0), (5.0, 10.0), (5.0, 14.0), (5.0, 18.0)]
FOCUS_KEYS = [(1, F_HOME), (84, F_HOME), (98, F_GEN), (110, F_GEN),   # generator mode lit 98-109
              (127, F_UC[0]), (137, F_UC[0]),                          # guide .003 110-127, UC1 128-137
              (144, F_UC[1]), (153, F_UC[1]),                          # UC2 145-153
              (160, F_UC[2]), (169, F_UC[2]),                          # UC3 161-169
              (177, F_UC[3]), (200, F_UC[3]),                          # UC4 178-187, exit 188-200
              (272, F_HOME), (280, F_HOME)]                            # back home for the loop seam

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.render.filepath = "//Render/web_loop_beauty_v01/web_loop_beauty_v01_"

card = bpy.data.objects["Card_16_v2"]
card.hide_render = card.hide_viewport = True
coll = bpy.data.collections["web_callouts"]
coll.hide_render = coll.hide_viewport = True
for o in coll.objects:
    o.hide_render = True

foc = sc.camera.data.dof.focus_object
foc.animation_data_clear()
for f, (x, y) in FOCUS_KEYS:
    foc.location = (x, y, FOCUS_Z)
    foc.keyframe_insert("location", frame=f)
for l in foc.animation_data.action.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for c in cb.fcurves:
                for kp in c.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"

sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("[BEAUTY] BUILT OK", OUT)
