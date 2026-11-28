"""SH_20 v10 (user, Nov 28): get the original camera "magic" back.

Analysis (motion tables, v05 vs v09):
  * In the user's original (sh_20_05) the subject keeps shrinking the whole
    time (lens+lens_offset 75 -> 38), slowly at first and fastest (~1.3 %/frame)
    around frame 160, while the orbit and crane are already decelerating. All
    four motions (zoom, orbit, crane dolly, room scale) overlap and settle
    together: the move never stops.
  * v09 did the zoom-out alone at up to 4.2 %/frame with the camera still
    169 m away (a flat 2D scale that reached the final width far too early),
    then nothing moved at all from 88 to 108, then the dolly ran with no zoom.

v10 restores the original curves exactly, SHIFT frames later, and adds only
the extra zoom from the full-frame card lock as a log-space factor that fades
out over LOCK_END..BLEND_END, overlapping the start of the orbit and dolly.

Built from the user's last hand-saved v08 (sh_20_08.blend1); writes sh_20_10.blend.
    blender -b sh_20_08.blend1 --python sh20_v10_build.py
"""
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ORIGINAL = "//sh_20_05.blend"          # the user's camera animation lives here, untouched
LOCK_END, BLEND_END, SHIFT = 36, 100, 20
FOLD, SLIDE_IN, DOOR = (60, 96), (96, 110), (110, 124)
CABLE_COLOR = (0.010, 0.010, 0.011, 1.0)
OUT_FILE = "//sh_20_10.blend"

scene = bpy.context.scene
cam = scene.camera; cd = cam.data
rig = bpy.data.objects["Crane_Rig"]
card = bpy.data.objects["architecture-flat"]
emitter = bpy.data.objects["HOLO_Emitter"]
src = bpy.data.objects["hologram_source"]
LO = 'pose.bones["Camera"]["lens_offset"]'

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

def clear(fc):
    while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])

def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- projection origin (as v08c)
scene.frame_set(1); bpy.context.view_layer.update()
delta = src.matrix_world.translation - emitter.matrix_world.translation
if delta.length > 1e-4:
    mw = emitter.matrix_world.copy(); mw.translation = src.matrix_world.translation.copy()
    emitter.matrix_world = mw
    card.location = card.location + delta
bpy.context.view_layer.update()

# ---------------------------------------------------------------- hologram / chamber / door timing
def move_keys(obj, mapping, path=None):
    for fc in fcurves_of(obj.animation_data.action):
        if path and fc.data_path != path: continue
        for k in sorted(fc.keyframe_points, key=lambda k: -k.co[0]):
            f = round(k.co[0])
            if f in mapping:
                d = mapping[f] - k.co[0]; k.co[0] += d; k.handle_left[0] += d; k.handle_right[0] += d
        fc.update()
move_keys(emitter, {28: FOLD[0], 64: FOLD[1]}, '["fold"]')
move_keys(bpy.data.objects["RSG_Bottom_Rail"], {64: SLIDE_IN[0], 82: SLIDE_IN[1]})
move_keys(bpy.data.objects["Fridge Door"], {82: DOOR[0], 100: DOOR[1]})

# ---------------------------------------------------------------- the user's original lens curve
with bpy.data.libraries.load(bpy.path.abspath(ORIGINAL), link=False) as (dsrc, ddst):
    ddst.actions = [a for a in dsrc.actions if a == "Crane_RigAction"]
orig_action = ddst.actions[0]
orig_lo = next(fc for fc in fcurves_of(orig_action) if fc.data_path == LO)
lens_base = rig.pose.bones["Camera"]["lens"]
def F_orig(f): return lens_base + orig_lo.evaluate(f)     # subject-size focal (lens + lens_offset)

# ---------------------------------------------------------------- shift the user's orbit / crane / room keys
def shift_keys(obj, pred, n):
    for fc in fcurves_of(obj.animation_data.action):
        if not pred(fc.data_path): continue
        for k in sorted(fc.keyframe_points, key=lambda k: -k.co[0]):
            k.co[0] += n; k.handle_left[0] += n; k.handle_right[0] += n
        fc.update()
shift_keys(rig, lambda p: p != LO, SHIFT)
shift_keys(bpy.data.objects["Plane"], lambda p: True, SHIFT)
shift_keys(bpy.data.objects["Floor"], lambda p: True, SHIFT)

# ---------------------------------------------------------------- solve the full-frame card lock
lo_fc = next(fc for fc in fcurves_of(rig.animation_data.action) if fc.data_path == LO)
sh_fcs = {}
for p in ("shift_x", "shift_y"):
    cd.keyframe_insert(p, frame=1)
for fc in fcurves_of(cd.animation_data.action):
    if fc.data_path in ("shift_x", "shift_y"): sh_fcs[fc.data_path] = fc
for fc in [lo_fc, *sh_fcs.values()]: clear(fc)

def card_ndc():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = card.evaluated_get(dg)
    pts = [world_to_camera_view(scene, cam, ev.matrix_world @ v.co) for v in ev.data.vertices]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return min(xs), max(xs), min(ys), max(ys)

aspect = scene.render.resolution_y / scene.render.resolution_x
lo, shx, shy = 93.0, 0.0, 0.0
for _ in range(8):
    for fc, val in ((lo_fc, lo), (sh_fcs["shift_x"], shx), (sh_fcs["shift_y"], shy)):
        clear(fc); fc.keyframe_points.insert(1, val).interpolation = 'CONSTANT'
    scene.frame_set(1); bpy.context.view_layer.update()
    x0, x1, y0, y1 = card_ndc()
    lo = (lens_base + lo) / (x1 - x0) - lens_base
    shx += ((x0 + x1) / 2 - 0.5)
    shy += ((y0 + y1) / 2 - 0.5) * aspect
F_lock = lens_base + lo
print("lock: F %.3f (lens_offset %.3f) shift %.5f %.5f" % (F_lock, lo, shx, shy))

# ---------------------------------------------------------------- one continuous move
# F(t) = F_orig(t - SHIFT) * g(t);  g = (F_lock / F_orig(LOCK_END - SHIFT)) ** (1 - smooth(LOCK_END, BLEND_END, t))
ratio = F_lock / F_orig(LOCK_END - SHIFT)
for fc in [lo_fc, *sh_fcs.values()]: clear(fc)
frames = [1] + list(range(LOCK_END, scene.frame_end + 1, 2))
if frames[-1] != scene.frame_end: frames.append(scene.frame_end)
for f in frames:
    w = 1.0 - smooth(LOCK_END, BLEND_END, f) if f >= LOCK_END else 1.0
    F = F_orig(f - SHIFT) * ratio ** w if f >= LOCK_END else F_lock
    if f < LOCK_END: F = F_lock
    for fc, val in ((lo_fc, F - lens_base), (sh_fcs["shift_x"], shx * w), (sh_fcs["shift_y"], shy * w)):
        k = fc.keyframe_points.insert(f, val); k.interpolation = 'LINEAR'
for fc in [lo_fc, *sh_fcs.values()]:
    fc.extrapolation = 'CONSTANT'; fc.update()

for f in (1, LOCK_END):
    scene.frame_set(f); bpy.context.view_layer.update()
    print("check frame", f, [round(v, 4) for v in card_ndc()])

bpy.data.actions.remove(orig_action)

# ---------------------------------------------------------------- dark overhead cables (as v09)
for nm in ("cable", "cable.001"):
    m = next((m for m in bpy.data.materials if m.name == nm and not m.library), None)
    if m:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = CABLE_COLOR
        p.inputs['Roughness'].default_value = 0.45

bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(OUT_FILE), relative_remap=True, copy=True)
print("SAVED", bpy.path.abspath(OUT_FILE))
