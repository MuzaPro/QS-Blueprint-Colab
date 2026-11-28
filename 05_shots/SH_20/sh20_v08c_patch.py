"""SH_20 v08c patch (user, Nov 28).

* The projection's tail now starts at the user's empty `hologram_source`:
  HOLO_Emitter is snapped onto it and the hologram plane moves by the same
  offset, so rays and panel keep their relationship.
* Camera: the full-frame lock holds until LOCK_END (was 16), then a faster
  zoom-out reaches the final subject size by ZOOM_END, giving a flat,
  near-orthographic front view of the room before the orbit starts.
* The user's orbit (Root rotation), crane dolly (Crane_Arm scale), the fake
  dolly zoom of the room (Plane geometry-nodes Scale) and the Floor keys all
  move SHIFT frames later. Less time is spent on the static end.

Reads IN_FILE, writes OUT_FILE (both in the shot folder, relative paths intact).
    blender -b sh_20_08.blend --python sh20_v08c_patch.py
"""
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

LOCK_END, ZOOM_END = 36, 88
# the user's orbit / dolly / room keys (orig. 61-196) are remapped:
#   f' = ORBIT_START + (f - ORBIT_ORIG) * TIME_SCALE
ORBIT_ORIG, ORBIT_START, TIME_SCALE = 61, 105, 1.0   # v09: orbit/dolly no longer wait for the door
def remap(f): return ORBIT_START + (f - ORBIT_ORIG) * TIME_SCALE
# hologram stays up through the frontal room view, then everything tucks away
FOLD, SLIDE_IN, DOOR = (70, 106), (106, 120), (120, 134)   # v09: fade starts before the zoom-out ends (88)
OUT_FILE = "//sh_20_09.blend"
CABLE_COLOR = (0.010, 0.010, 0.011, 1.0)   # v09: overhead cables near-black (were teal)

scene = bpy.context.scene
cam = scene.camera; cd = cam.data
rig = bpy.data.objects["Crane_Rig"]
card = bpy.data.objects["architecture-flat"]
emitter = bpy.data.objects["HOLO_Emitter"]
src = bpy.data.objects["hologram_source"]

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

# ---------------------------------------------------------------- projection origin
scene.frame_set(1); bpy.context.view_layer.update()
delta = src.matrix_world.translation - emitter.matrix_world.translation
mw = emitter.matrix_world.copy(); mw.translation = src.matrix_world.translation.copy()
emitter.matrix_world = mw                       # stays parented to RSG_Bottom_Rail
card.location = card.location + delta
bpy.context.view_layer.update()
print("emitter ->", tuple(round(v, 4) for v in emitter.matrix_world.translation),
      "card ->", tuple(round(v, 4) for v in card.location), "delta", tuple(round(v, 4) for v in delta))

# ---------------------------------------------------------------- shift orbit / dolly / room keys
def remap_keys(obj, pred, fn, scale):
    for fc in fcurves_of(obj.animation_data.action):
        if not pred(fc.data_path): continue
        for k in sorted(fc.keyframe_points, key=lambda k: -k.co[0]):
            x = k.co[0]; nx = fn(x)
            hl, hr = k.handle_left[0] - x, k.handle_right[0] - x
            k.co[0] = nx; k.handle_left[0] = nx + hl * scale; k.handle_right[0] = nx + hr * scale
        fc.update()
LO = 'pose.bones["Camera"]["lens_offset"]'
remap_keys(rig, lambda p: p != LO, remap, TIME_SCALE)
remap_keys(bpy.data.objects["Plane"], lambda p: True, remap, TIME_SCALE)
remap_keys(bpy.data.objects["Floor"], lambda p: True, remap, TIME_SCALE)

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

# ---------------------------------------------------------------- lens_offset: lock, then fast zoom-out
lo_fc = next(fc for fc in fcurves_of(rig.animation_data.action) if fc.data_path == LO)
last_f = max(k.co[0] for k in lo_fc.keyframe_points)                        # user's last key (196)
final_lo = lo_fc.evaluate(last_f)                                           # user's end value (-11.91)
# the curve extrapolates LINEARLY after its last key (a slow drift to the end
# of the shot); sample that tail so it can be reproduced SHIFT frames later
tail_end = scene.frame_end
new_last = remap(last_f)
tail_val = lo_fc.evaluate(last_f + (tail_end - new_last))                  # drift keeps its real-time speed
print("lens_offset tail: %.3f @%.1f -> %.3f @%d" % (final_lo, new_last, tail_val, tail_end))
lens_base = rig.pose.bones["Camera"]["lens"]
while len(lo_fc.keyframe_points): lo_fc.keyframe_points.remove(lo_fc.keyframe_points[0])

def card_ndc():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = card.evaluated_get(dg)
    pts = [world_to_camera_view(scene, cam, ev.matrix_world @ v.co) for v in ev.data.vertices]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return min(xs), max(xs), min(ys), max(ys)

if cd.animation_data and cd.animation_data.action:
    for fc in fcurves_of(cd.animation_data.action):
        if fc.data_path in ("shift_x", "shift_y"):
            while len(fc.keyframe_points): fc.keyframe_points.remove(fc.keyframe_points[0])

aspect = scene.render.resolution_y / scene.render.resolution_x
lo, shx, shy = 93.0, 0.0, 0.0
for _ in range(8):
    k = lo_fc.keyframe_points.insert(1, lo); k.interpolation = 'CONSTANT'
    cd.shift_x, cd.shift_y = shx, shy
    for p in ("shift_x", "shift_y"): cd.keyframe_insert(p, frame=1)
    scene.frame_set(1); bpy.context.view_layer.update()
    x0, x1, y0, y1 = card_ndc()
    lo = (lens_base + lo) / (x1 - x0) - lens_base
    shx += ((x0 + x1) / 2 - 0.5)
    shy += ((y0 + y1) / 2 - 0.5) * aspect
print("lock lens_offset", round(lo, 4), "shift", round(shx, 5), round(shy, 5), "ndc", [round(v, 4) for v in card_ndc()])

while len(lo_fc.keyframe_points): lo_fc.keyframe_points.remove(lo_fc.keyframe_points[0])
for f, val in ((1, lo), (LOCK_END, lo), (ZOOM_END, final_lo), (new_last, final_lo)):
    k = lo_fc.keyframe_points.insert(f, val); k.interpolation = 'BEZIER'
    k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
lo_fc.keyframe_points[-1].interpolation = 'LINEAR'          # 226 -> end: the user's slow drift
k = lo_fc.keyframe_points.insert(tail_end, tail_val); k.interpolation = 'LINEAR'
lo_fc.extrapolation = 'CONSTANT'
lo_fc.update()
cd.shift_x, cd.shift_y = shx, shy
for f in (1, LOCK_END):
    for p in ("shift_x", "shift_y"): cd.keyframe_insert(p, frame=f)
cd.shift_x = cd.shift_y = 0.0
for p in ("shift_x", "shift_y"): cd.keyframe_insert(p, frame=ZOOM_END)
for fc in fcurves_of(cd.animation_data.action):
    for k in fc.keyframe_points:
        k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    fc.update()

for f in (1, LOCK_END):
    scene.frame_set(f); bpy.context.view_layer.update()
    print("check frame", f, [round(v, 4) for v in card_ndc()])

for nm in ("cable", "cable.001"):
    m = next((m for m in bpy.data.materials if m.name == nm and not m.library), None)
    if m:
        p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value = CABLE_COLOR
        p.inputs['Roughness'].default_value = 0.45
        print("cable material darkened:", nm)
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(OUT_FILE), relative_remap=True, copy=True)
print("SAVED", bpy.path.abspath(OUT_FILE))
