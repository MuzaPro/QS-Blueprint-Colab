"""Build closing_slide_loop_v02.blend: the v06 closing still as an animated loop (never writes v06).

User, Dec 2: "Yes, use v06" (v05 with a darker base). Same as closing_loop_v01_build.py, built
from v06 instead of v05; v01 (frames 1-38 rendered, light base) is kept as reference.

User, Dec 2: "the bokeh ruined this shot. let's revert to v05 ... Then render an animated loop like
we did for the beauty shot."

Everything is the still (camera, lights, floor, sketch lines, plates, reflection_elements, f/2 = no
visible blur). Only the photon cycle comes back, copied from
../website_pentet_loop/website_pentet_loop_beauty_v01.blend (280 frames, seamless loop):
  - Curve_Waveguide.003-.007: guide photon keys (Socket_5 / Socket_6)
  - PM_clone_0-4_vol: mode glow + visible_camera keys (the point lights follow by driver)
The mode glow keys are scaled by MODE_GLOW (2.0, the still's value: seen from above through the
top plate the film's 1.0 reads weak). No focus pull (the user rejected the shallow DOF of the first v06).

Run:  blender -b --factory-startup --python closing_loop_v02_build.py -- [--force]
"""
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "closing_slide_still_v06.blend")
ANIM_SRC = os.path.normpath(os.path.join(HERE, "..", "website_pentet_loop", "website_pentet_loop_beauty_v01.blend"))
OUT = os.path.join(HERE, "closing_slide_loop_v02.blend")
FRAMES = (1, 280)
MODE_GLOW = 2.0
# The guide photon is the point light in the `photon` collection (320 W in the beauty file). Under
# the still's brighter, softer light and through the thicker glass it vanished (x3 and x6 barely
# showed); x25 reads as a soft cyan light travelling in the guide (64-sample crops of frame 141).
PHOTON_GAIN = 25.0

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")

TARGETS = ["Curve_Waveguide.%03d" % i for i in range(3, 8)] + ["PM_clone_%d_vol" % k for k in range(5)]


def log(*a):
    print("[LOOP2]", *a)


# which action each target uses in the beauty file
bpy.ops.wm.open_mainfile(filepath=ANIM_SRC)
src_actions = {n: bpy.data.objects[n].animation_data.action.name for n in TARGETS}
log("source actions", src_actions)

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.frame_start, sc.frame_end = FRAMES
sc.render.filepath = "//Render/closing_loop_v02/closing_loop_v02_"

names = sorted(set(src_actions.values()))
with bpy.data.libraries.load(ANIM_SRC, link=False) as (data_from, data_to):
    data_to.actions = list(names)       # a copy: the loader replaces the list's items with the IDs
loaded = dict(zip(names, data_to.actions))

for n in TARGETS:
    ob = bpy.data.objects[n]
    act = loaded[src_actions[n]]
    ob.animation_data_clear()
    ad = ob.animation_data_create()
    ad.action = act
    if ad.action_slot is None and act.slots:
        ad.action_slot = act.slots[0]
    if n.startswith("PM_clone"):
        for l in act.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for c in cb.fcurves:
                        if c.data_path == '["glow"]':
                            for kp in c.keyframe_points:
                                kp.co.y *= MODE_GLOW
                                kp.handle_left.y *= MODE_GLOW
                                kp.handle_right.y *= MODE_GLOW
    log(n, "<-", act.name, "slot", ad.action_slot.identifier if ad.action_slot else None)

ph = bpy.data.collections["photon"].objects["Point"].data
ph.energy *= PHOTON_GAIN
log("photon light", ph.name, "%.0f W" % ph.energy)

for f in (1, 110, 150, 200, 280):
    sc.frame_set(f)
    log("frame", f, [round(bpy.data.objects["PM_clone_%d_vol" % k].get("glow", 0), 2) for k in range(5)])

sc.frame_set(1)
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
