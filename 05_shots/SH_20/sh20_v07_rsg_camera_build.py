"""SH_20 v07: RSG vacuum-chamber units in the hero server, hologram anchored
to the bottom unit, hologram look from frame 1, camera locked on the card for
frames 1-16 before the user's dolly-zoom pull-back.

Run once on sh_20_06.blend -> saves sh_20_07.blend.
    blender -b sh_20_06.blend --python sh20_v07_rsg_camera_build.py
Don't re-run over a hand-edited v07.
"""
import bpy, mathutils
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

DETAILED = "//../../04_assets/props/ORIGIN_model_DETAILED.blend"
HERO_SERVER = "ORIGIN-Detailed-LINKING"     # collection-instance empty of the hero server
SLIDE_OUT = 0.45          # m the bottom unit is slid out (toward the camera, -Y)
SLIDE_IN = (195, 225)     # chamber slides back in after the fold
LOCK_END = 16             # camera holds the full-frame card until here
BLEND_END = 90            # ...and has rejoined the user's pull-back by here
RAY_RISE = 0.27           # gap between the emitter and the hologram's bottom edge
HOLO_X, HOLO_Y = -0.10, -0.80

scene = bpy.context.scene
card = bpy.data.objects["architecture-flat"]
emitter = bpy.data.objects["HOLO_Emitter"]
hero = bpy.data.objects[HERO_SERVER]
coll = bpy.data.collections["HOLO"]

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

def lib_obj(name, libfile):
    for o in bpy.data.objects:
        if o.name == name and o.library and libfile in o.library.filepath.replace('\\', '/'):
            return o
    raise KeyError(name, libfile)

# ---------------------------------------------------------------- link RSG
rsg = next((c for c in bpy.data.collections if c.name == "RSG" and c.library), None)
if rsg is None:
    with bpy.data.libraries.load(DETAILED, link=True, relative=True) as (src, dst):
        dst.collections = ["RSG"]
    rsg = dst.collections[0]

link_lib = hero.instance_collection
off_link = Matrix.Translation(-link_lib.instance_offset)
off_rsg = Matrix.Translation(rsg.instance_offset)
rsg_tray = lib_obj("Main-Tray", "ORIGIN_model_DETAILED")
srv_tray_bot = lib_obj("Main-Tray", "ORIGIN_model-for_interactive_Linking")
srv_tray_top = lib_obj("Main-Tray.002", "ORIGIN_model-for_interactive_Linking")

def seat_on(server_tray):
    """World matrix for an RSG instance whose tray lands on the server's tray."""
    # both trays share rotation/scale (mm-scaled mesh), so seat by translation only.
    # rsg_tray.matrix_world is only valid once an RSG instance has been evaluated.
    d = server_tray.matrix_world.translation - rsg_tray.matrix_world.translation
    return hero.matrix_world @ off_link @ Matrix.Translation(d) @ off_rsg

def fresh(name, data=None):
    o = bpy.data.objects.get(name)
    if o and not o.library: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, data); coll.objects.link(o); return o

def parent_keep(child, parent):
    mw = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    child.matrix_world = mw

# rail empty: slides the bottom unit (and the emitter) along -Y
rail = fresh("RSG_Bottom_Rail"); rail.empty_display_type = 'ARROWS'; rail.empty_display_size = 0.15
rail.matrix_world = hero.matrix_world.copy()
parent_keep(rail, hero)
rest = rail.location.copy()

bottom = fresh("RSG_Bottom"); bottom.instance_type = 'COLLECTION'; bottom.instance_collection = rsg
bottom.matrix_world = hero.matrix_world.copy(); bpy.context.view_layer.update()   # evaluates rsg_tray
assert abs(rsg_tray.matrix_world.to_scale()[0] - srv_tray_bot.matrix_world.to_scale()[0]) < 1e-6
bottom.matrix_world = seat_on(srv_tray_bot); parent_keep(bottom, rail)
top = fresh("RSG_Top"); top.instance_type = 'COLLECTION'; top.instance_collection = rsg
top.matrix_world = seat_on(srv_tray_top); parent_keep(top, hero)

# slide keys (rail is in the server's space; server is unrotated so -Y = out)
rail.location = rest + Vector((0, -SLIDE_OUT, 0)); rail.keyframe_insert("location", index=1, frame=1)
rail.keyframe_insert("location", index=1, frame=SLIDE_IN[0])
rail.location = rest; rail.keyframe_insert("location", index=1, frame=SLIDE_IN[1])
scene.frame_set(1)
bpy.context.view_layer.update()

# ---------------------------------------------------------------- emitter on top of the bottom unit
body = lib_obj("RSG-or-something", "ORIGIN_model_DETAILED")
# the linked body is never evaluated in this file, so its bound_box is empty:
# use its world bbox measured in ORIGIN_model_DETAILED.blend (Nov 28)
BODY_MIN, BODY_MAX = (0.723, -0.582, 0.491), (1.074, -0.206, 1.004)
M = bottom.matrix_world @ Matrix.Translation(-rsg.instance_offset)
pts = [M @ Vector((x, y, z)) for x in (BODY_MIN[0], BODY_MAX[0]) for y in (BODY_MIN[1], BODY_MAX[1]) for z in (BODY_MIN[2], BODY_MAX[2])]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
emit_world = Vector(((mn.x + mx.x) / 2, mn.y + (mx.y - mn.y) * 0.35, mx.z + 0.005))
emitter.parent = None
emitter.matrix_world = Matrix.Translation(emit_world)
parent_keep(emitter, rail)
print("RSG body bbox", tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx), "emitter", tuple(round(v, 3) for v in emit_world))

# ---------------------------------------------------------------- hologram position
H = max(v.co.y for v in card.data.vertices) - min(v.co.y for v in card.data.vertices)
H *= card.scale.y
card.location = (HOLO_X, HOLO_Y, emit_world.z + RAY_RISE + H / 2)
print("hologram centre", tuple(round(v, 3) for v in card.location))

# ---------------------------------------------------------------- hologram look from frame 1
ad = emitter.animation_data
for fc in [fc for fc in fcurves_of(ad.action) if fc.data_path == '["holo"]']:
    try: ad.action.fcurves.remove(fc)
    except Exception:
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    if fc in list(cb.fcurves): cb.fcurves.remove(fc)
emitter["holo"] = 1.0

# ---------------------------------------------------------------- camera: lock on the card, frames 1-16
rig = bpy.data.objects["Crane_Rig"]; cam = scene.camera; cd = cam.data
lo_path = 'pose.bones["Camera"]["lens_offset"]'
lo_fc = next(fc for fc in fcurves_of(rig.animation_data.action) if fc.data_path == lo_path)
orig_keys = [(k.co[0], k.co[1]) for k in lo_fc.keyframe_points]
v_blend = lo_fc.evaluate(BLEND_END)
slope = (lo_fc.evaluate(BLEND_END + 0.5) - lo_fc.evaluate(BLEND_END - 0.5))
print("lens_offset keys before", orig_keys, "value@blend", round(v_blend, 3), "slope", round(slope, 4))

pb = rig.pose.bones["Camera"]
lens_base = pb["lens"]
for k in [k for k in lo_fc.keyframe_points if k.co[0] < BLEND_END]:
    lo_fc.keyframe_points.remove(k)

def card_ndc():
    dg = bpy.context.evaluated_depsgraph_get()
    ev = card.evaluated_get(dg)
    cs = [ev.matrix_world @ v.co for v in ev.data.vertices]
    ndc = [world_to_camera_view(scene, cam, c) for c in cs]
    xs = [p.x for p in ndc]; ys = [p.y for p in ndc]
    return min(xs), max(xs), min(ys), max(ys)

# solve lens_offset (size) and shift (centre) at frame 1 with the rig's own maths
shx, shy = 0.0, 0.0
lo = lo_fc.evaluate(1)
aspect = scene.render.resolution_y / scene.render.resolution_x
for _ in range(6):
    lo_fc.keyframe_points.insert(1, lo).interpolation = 'CONSTANT'
    cd.shift_x, cd.shift_y = shx, shy
    scene.frame_set(1); bpy.context.view_layer.update()
    x0, x1, y0, y1 = card_ndc()
    wfrac = x1 - x0
    lo = (lens_base + lo) / wfrac - lens_base          # frame width ~ 1/(lens+offset)
    shx += ((x0 + x1) / 2 - 0.5) * 1.0
    shy += ((y0 + y1) / 2 - 0.5) * aspect
scene.frame_set(1); bpy.context.view_layer.update()
print("lock: lens_offset", round(lo, 4), "shift", round(shx, 5), round(shy, 5), "card ndc", [round(v, 4) for v in card_ndc()])

# final lens_offset keys: hold 1-16, ease into the user's curve by BLEND_END
for k in [k for k in lo_fc.keyframe_points if k.co[0] < BLEND_END]:
    lo_fc.keyframe_points.remove(k)
k1 = lo_fc.keyframe_points.insert(1, lo); k1.interpolation = 'BEZIER'
k16 = lo_fc.keyframe_points.insert(LOCK_END, lo); k16.interpolation = 'BEZIER'
kb = lo_fc.keyframe_points.insert(BLEND_END, v_blend); kb.interpolation = 'BEZIER'
for k in (k1, k16):
    k.handle_left_type = k.handle_right_type = 'FREE'
    k.handle_left = (k.co[0] - 3, lo); k.handle_right = (k.co[0] + 3, lo)
kb.handle_left_type = kb.handle_right_type = 'FREE'
dl = (BLEND_END - LOCK_END) / 3
k196 = next(k for k in lo_fc.keyframe_points if k.co[0] > BLEND_END)
dr = (k196.co[0] - BLEND_END) / 3
kb.handle_left = (BLEND_END - dl, v_blend - slope * dl)
kb.handle_right = (BLEND_END + dr, v_blend + slope * dr)
k16.handle_right = (LOCK_END + dl, lo)            # ease out of the hold
lo_fc.update()

# camera shift: hold 1-16, back to 0 by BLEND_END
cd.shift_x, cd.shift_y = shx, shy
for f in (1, LOCK_END):
    cd.keyframe_insert("shift_x", frame=f); cd.keyframe_insert("shift_y", frame=f)
cd.shift_x = cd.shift_y = 0.0
cd.keyframe_insert("shift_x", frame=BLEND_END); cd.keyframe_insert("shift_y", frame=BLEND_END)

for f in (1, LOCK_END):
    scene.frame_set(f); bpy.context.view_layer.update()
    print("check frame", f, "card ndc", [round(v, 4) for v in card_ndc()])

out_path = bpy.path.abspath("//sh_20_07.blend")
bpy.ops.wm.save_as_mainfile(filepath=out_path, relative_remap=True)
print("SAVED", out_path)
