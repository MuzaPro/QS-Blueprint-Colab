"""Build website_pentet_loop_v01.blend from 05_shots/assets/pentet_stills.blend.

Website loop for the Quantum Source interactive page (state 4, "The Science"):
one photon leaves the generator cell and makes a CZ gate with each of the four
atoms in turn (UC 1-4), while Card 16 counts the gates and draws the simplest
cluster: four atoms entangled with the same photon. Look = the slide stills
(pentet_E_side30), camera lower, dark floor with a soft pool of light.

Never writes the source file. Refuses to overwrite an existing v01 unless --force.
Run:
  blender -b --factory-startup --python web_pentet_loop_v01_build.py -- [--force]
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(REPO, "05_shots", "assets", "pentet_stills.blend")
OUT = os.path.join(HERE, "website_pentet_loop_v01.blend")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ---------------------------------------------------------------- timing (scene frames)
FRAME_START, FRAME_END = 1, 275          # 11 s at 25 fps; frame 276 == frame 1
CARD_FRAMES = 257                        # Card_16_v2.mp4 length; card frame n = scene frame n
CARD_FADE = (257, 272)                   # card opacity 1 -> 0 (holds its last frame meanwhile)
# Card 16 counter ticks 1/4..4/4 at clip index 96/114/129/146 -> scene 97/115/130/147.
# The photon arrives in each cell on its tick.
ARRIVE = [97, 115, 130, 147]             # UC1..UC4
HOP = 8                                  # frames per waveguide segment (as in SH_15)
GEN_GLOW = (78, 86)                      # generator mode lights up (photon being made)
EXIT_LEN = 14                            # last segment UC4 -> off the chip
GLOW_RISE, GLOW_DECAY = 3, 7             # mode envelope around the photon's stay

# ---------------------------------------------------------------- framing
LENS, FSTOP = 800.0, 0.02                # the stills' telephoto look (tiny cells)
ELEV_DEG = 18.0                          # stills E = 30, D = 16
AZIM_DEG = -17.8                         # same side as stills E/D
FOCUS = Vector((5.0, 9.0, 1.1))
PENTET_X = (0.36, 0.93)                  # hero cell -> UC4, fraction of frame width
PENTET_Y = 0.30                          # cells' mean height, fraction from bottom
CARD_CENTER = (0.652, 0.713)             # card plane centre in the frame (x, y from bottom)
CARD_WIDTH = 0.875                       # card plane width / frame width (content 345-2054 of 2400 px)
CARD_STRENGTH = 4.0

FLOOR_Z = -1.0


def log(*a):
    print("[WEBLOOP]", *a)


if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)   # never touch SRC again

# ---------------------------------------------------------------- self-contained assets
for lib in bpy.data.libraries:
    if "unit_cell_v7" in lib.filepath:
        lib.filepath = "//assets/unit_cell_v7.blend"
        lib.reload()
        log("library ->", lib.filepath)

def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    out = []
    try:
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
    except Exception:
        out = list(getattr(ad.action, "fcurves", []))
    return out

def set_interp(idb, path_sub, kind):
    for c in fcurves(idb):
        if path_sub in c.data_path:
            for k in c.keyframe_points:
                k.interpolation = kind

# ---------------------------------------------------------------- freeze inherited SH_15 animation
# The stills were rendered at frame 850 of SH_15's timeline. Keys left over from SH_15
# (light_control/Plane.001 grey until 588, hero atom flying in 124-152, dome rotation
# 560-607, ...) would be wrong at frames 1-275, so every key is baked to its 850 value.
STILL_FRAME = 850
sc.frame_set(STILL_FRAME)
def anim_ids():
    for coll in (bpy.data.objects, bpy.data.materials, bpy.data.lights, bpy.data.cameras,
                 bpy.data.worlds, bpy.data.node_groups, bpy.data.shape_keys, bpy.data.curves):
        for idb in coll:
            if idb.library:
                continue
            yield idb
            if getattr(idb, "node_tree", None):
                yield idb.node_tree
frozen = []
for idb in list(anim_ids()):
    fcs = fcurves(idb) if idb.animation_data else []
    vals = []
    for c in fcs:
        vals.append((c.data_path, c.array_index, c.evaluate(STILL_FRAME)))
    if not fcs:
        continue
    idb.animation_data.action = None
    for path, idx, v in vals:
        try:
            prop = idb.path_resolve(path, False)
            owner_path, _, attr = path.rpartition(".")
            if attr.startswith("[") or not owner_path:
                owner = idb
                if path.startswith('["'):
                    idb[path[2:-2]] = v
                    continue
            else:
                owner = idb.path_resolve(owner_path)
            cur = getattr(owner, attr)
            if hasattr(cur, "__len__") and not isinstance(cur, str):
                cur[idx] = type(cur[idx])(v)
            else:
                setattr(owner, attr, type(cur)(v) if not isinstance(cur, bool) else bool(v > 0.5))
        except Exception as e:
            log("freeze skip", idb.name, path, e)
    frozen.append(idb.name)
log("froze animation on", len(frozen), "ids:", frozen)

# ---------------------------------------------------------------- scene settings
sc.frame_start, sc.frame_end = FRAME_START, FRAME_END
sc.frame_current = 120
sc.render.fps = 25
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.render.film_transparent = False
sc.render.use_motion_blur = False
sc.cycles.device = "GPU"
sc.cycles.samples = 256
sc.cycles.adaptive_threshold = 0.01
sc.cycles.time_limit = 45.0
sc.cycles.use_denoising = True
im = sc.render.image_settings
im.file_format = "OPEN_EXR"
im.color_depth = "16"
im.exr_codec = "DWAB"
im.color_mode = "RGBA"
sc.render.filepath = "//Render/web_loop_v01/web_loop_v01_"
sc.render.use_overwrite = True
if sc.world:
    for n in sc.world.node_tree.nodes:
        if n.bl_idname == "ShaderNodeBackground":
            n.inputs[0].default_value = (0.0008, 0.0009, 0.001, 1)
            n.inputs[1].default_value = 1.0

# hide every leftover card / placeholder from the stills
for o in sc.objects:
    if o.name.startswith(("Card_", "Card_13")):
        o.hide_render = True

# ---------------------------------------------------------------- camera
cam_data = bpy.data.cameras.get("Web_cam") or bpy.data.cameras.new("Web_cam")
cam = bpy.data.objects.get("Web_cam") or bpy.data.objects.new("Web_cam", cam_data)
if cam.name not in sc.collection.objects:
    sc.collection.objects.link(cam)
cam_data.lens = LENS
cam_data.sensor_width = 36.0
cam_data.sensor_fit = "AUTO"
cam_data.clip_start, cam_data.clip_end = 10.0, 2000.0
focus = bpy.data.objects.get("Web_focus") or bpy.data.objects.new("Web_focus", None)
if focus.name not in sc.collection.objects:
    sc.collection.objects.link(focus)
focus.location = FOCUS
focus.empty_display_size = 0.5
cam_data.dof.use_dof = True
cam_data.dof.focus_object = focus
cam_data.dof.aperture_fstop = FSTOP
sc.camera = cam

el, az = math.radians(ELEV_DEG), math.radians(AZIM_DEG)
dir_to_cam = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
CELLS = [Vector((2.6, 0, 1.1)), Vector((5, 6, 1.1)), Vector((5, 10, 1.1)),
         Vector((5, 14, 1.1)), Vector((5, 18, 1.1))]

def place(dist, sx, sy):
    cam.location = FOCUS + dir_to_cam * dist
    cam.rotation_euler = (-dir_to_cam).to_track_quat("-Z", "Y").to_euler()
    cam_data.shift_x, cam_data.shift_y = sx, sy
    bpy.context.view_layer.update()

from bpy_extras.object_utils import world_to_camera_view as w2c
dist, sx, sy = 500.0, 0.0, 0.0
aspect = 1080 / 1920
for _ in range(6):
    place(dist, sx, sy)
    p = [w2c(sc, cam, c) for c in CELLS]
    span = p[-1].x - p[0].x
    dist *= span / (PENTET_X[1] - PENTET_X[0])
    place(dist, sx, sy)
    p = [w2c(sc, cam, c) for c in CELLS]
    sx += (p[0].x - PENTET_X[0])                      # content moves left by shift_x
    sy += (sum(q.y for q in p) / len(p) - PENTET_Y) * aspect
place(dist, sx, sy)
p = [w2c(sc, cam, c) for c in CELLS]
log("camera dist %.1f shift %.4f %.4f cells x %s y %s" % (
    dist, sx, sy, [round(q.x, 3) for q in p], [round(q.y, 3) for q in p]))

# ---------------------------------------------------------------- floor + light pool
fl_me = bpy.data.meshes.get("Web_floor") or bpy.data.meshes.new("Web_floor")
fl_me.clear_geometry()
S = 400.0
fl_me.from_pydata([(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)], [], [(0, 1, 2, 3)])
floor = bpy.data.objects.get("Web_floor") or bpy.data.objects.new("Web_floor", fl_me)
coll = bpy.data.collections.get("web_loop") or bpy.data.collections.new("web_loop")
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
for o in (floor,):
    if o.name not in coll.objects:
        coll.objects.link(o)
floor.location = (FOCUS.x, FOCUS.y, FLOOR_Z)
fm = bpy.data.materials.get("Web_floor") or bpy.data.materials.new("Web_floor")
fm.use_nodes = True
bsdf = fm.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.0035, 0.004, 0.0045, 1)
bsdf.inputs["Roughness"].default_value = 0.42
bsdf.inputs["Specular IOR Level"].default_value = 0.35
floor.data.materials.clear()
floor.data.materials.append(fm)

recv = bpy.data.collections.get("web_floor_receivers") or bpy.data.collections.new("web_floor_receivers")
if floor.name not in recv.objects:
    recv.objects.link(floor)
pool_d = bpy.data.lights.get("Web_floor_pool") or bpy.data.lights.new("Web_floor_pool", "AREA")
pool_d.shape = "DISK"
pool_d.size = 16.0
pool_d.energy = 12000.0
pool_d.color = (0.85, 0.95, 1.0)
pool = bpy.data.objects.get("Web_floor_pool") or bpy.data.objects.new("Web_floor_pool", pool_d)
if pool.name not in coll.objects:
    coll.objects.link(pool)
pool.location = (FOCUS.x - 2, FOCUS.y + 1, 14.0)
pool.rotation_euler = (0, 0, 0)
pool.light_linking.receiver_collection = recv
pool.visible_camera = False

# The stills' key lights and the emissive dome (Icosphere.002) would wash the floor grey:
# they light everything except the floor (exclusion-only receiver collection).
excl = bpy.data.collections.get("web_floor_exclude") or bpy.data.collections.new("web_floor_exclude")
if floor.name not in excl.objects:
    excl.objects.link(floor)
for co in excl.collection_objects:
    co.light_linking.link_state = "EXCLUDE"
FLOOR_EXCLUDED = ["Area", "Area.001", "Icosphere.002"]
for n in FLOOR_EXCLUDED:
    o = bpy.data.objects[n]
    if o.light_linking.receiver_collection is None:
        o.light_linking.receiver_collection = excl
    log("floor excluded from", n, "->", o.light_linking.receiver_collection.name)

# ---------------------------------------------------------------- photon along the guides
# Curve_Waveguide.003 gen->UC1, .004 UC1->UC2, .005 UC2->UC3, .006 UC3->UC4, .007 UC4->out (flipped)
SEG = ["Curve_Waveguide.003", "Curve_Waveguide.004", "Curve_Waveguide.005",
       "Curve_Waveguide.006", "Curve_Waveguide.007"]
seg_times = [(a - HOP, a) for a in ARRIVE]
seg_times.append((ARRIVE[-1] + (ARRIVE[1] - ARRIVE[0]) - HOP, ARRIVE[-1] + (ARRIVE[1] - ARRIVE[0]) - HOP + EXIT_LEN))
departs = [t[0] for t in seg_times]          # departure from gen, UC1..UC4
for name, (t0, t1) in zip(SEG, seg_times):
    o = bpy.data.objects[name]
    mod = [m for m in o.modifiers if m.type == "NODES"][0]
    if o.animation_data:
        o.animation_data_clear()
    prog = mod.properties.inputs.Socket_6
    cnt = mod.properties.inputs.Socket_5
    dp_prog = 'modifiers["%s"].properties.inputs.Socket_6.value' % mod.name
    dp_cnt = 'modifiers["%s"].properties.inputs.Socket_5.value' % mod.name
    for f, c, v in ((FRAME_START, 0, 0.0), (t0, 1, 0.0), (t1, 1, 1.0), (t1 + 1, 0, 1.0)):
        cnt.value = c
        o.keyframe_insert(dp_cnt, frame=f)
        prog.value = v
        o.keyframe_insert(dp_prog, frame=f)
    set_interp(o, "Socket_5", "CONSTANT")
    set_interp(o, "Socket_6", "LINEAR")
    log("photon", name, t0, "->", t1)

# ---------------------------------------------------------------- photonic modes light up per visit
src_vm = bpy.data.materials["Photon_Volume"]
vm = bpy.data.materials.get("Web_Photon_Volume") or src_vm.copy()
vm.name = "Web_Photon_Volume"
nt = vm.node_tree
if "web_glow" not in nt.nodes:
    att = nt.nodes.new("ShaderNodeAttribute"); att.name = "web_glow"
    att.attribute_type = "OBJECT"; att.attribute_name = "glow"; att.location = (-400, -300)
    mul = nt.nodes.new("ShaderNodeMath"); mul.name = "web_glow_mul"; mul.operation = "MULTIPLY"
    mul.location = (-100, -200)
    scat = nt.nodes["Volume Scatter"]
    old = scat.inputs["Density"].links[0].from_socket
    nt.links.new(old, mul.inputs[0])
    nt.links.new(att.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs[0], scat.inputs["Density"])

# PM_clone_0..3 = UC1..UC4, PM_clone_4 = generator (hero cell)
stays = {4: (GEN_GLOW[0], GEN_GLOW[1], departs[0])}
for k in range(4):
    stays[k] = (ARRIVE[k] - GLOW_RISE, ARRIVE[k], departs[k + 1])
for k, (r0, r1, dep) in stays.items():
    vol = bpy.data.objects["PM_clone_%d_vol" % k]
    light = bpy.data.objects["PM_clone_%d_light" % k]
    vol.data.materials.clear()
    vol.data.materials.append(vm)
    for slot in vol.material_slots:
        slot.link = "OBJECT"; slot.material = vm
    if vol.animation_data:
        vol.animation_data_clear()
    for f, v in ((FRAME_START, 0.0), (r0, 0.0), (r1, 1.0), (dep, 1.0), (dep + GLOW_DECAY, 0.0)):
        vol["glow"] = v
        vol.keyframe_insert('["glow"]', frame=f)
    light.data = light.data.copy() if light.data.users > 1 else light.data
    base = 250.0
    light.data["web_base_energy"] = base
    fc = light.data.driver_add("energy")
    fc.driver.type = "SCRIPTED"
    var = fc.driver.variables.new(); var.name = "g"; var.type = "SINGLE_PROP"
    var.targets[0].id_type = "OBJECT"; var.targets[0].id = vol; var.targets[0].data_path = '["glow"]'
    var2 = fc.driver.variables.new(); var2.name = "b"; var2.type = "SINGLE_PROP"
    var2.targets[0].id_type = "LIGHT"; var2.targets[0].id = light.data
    var2.targets[0].data_path = '["web_base_energy"]'
    fc.driver.expression = "b * g"
    log("mode", vol.name, (r0, r1, dep, dep + GLOW_DECAY))

# ---------------------------------------------------------------- card 16 in front of the camera
card = bpy.data.objects["Card_16_v2"]
card.hide_render = False
card.hide_viewport = False
card.parent = None
cm_src = card.material_slots[0].material
cm = bpy.data.materials.get("Web_Card_16") or cm_src.copy()
cm.name = "Web_Card_16"
card.data = card.data.copy()
card.data.materials.clear()
card.data.materials.append(cm)
ctn = cm.node_tree
img_node = [n for n in ctn.nodes if n.bl_idname == "ShaderNodeTexImage"][0]
img = bpy.data.images.get("Web_Card_16_v2.mp4") or bpy.data.images.load(os.path.join(HERE, "assets", "Card_16_v2.mp4"))
img.name = "Web_Card_16_v2.mp4"
img.filepath = "//assets/Card_16_v2.mp4"
img_node.image = img
iu = img_node.image_user
iu.frame_start, iu.frame_offset, iu.frame_duration = FRAME_START, 0, CARD_FRAMES
iu.use_cyclic, iu.use_auto_refresh = False, True
ctn.nodes["Emission"].inputs["Strength"].default_value = CARD_STRENGTH
mix = ctn.nodes["Mix Shader"]
ramp = ctn.nodes["Color Ramp"]
if "web_opacity" not in ctn.nodes:
    att = ctn.nodes.new("ShaderNodeAttribute"); att.name = "web_opacity"
    att.attribute_type = "OBJECT"; att.attribute_name = "card_opacity"
    mul = ctn.nodes.new("ShaderNodeMath"); mul.name = "web_opacity_mul"; mul.operation = "MULTIPLY"
    nt_l = ctn.links
    nt_l.new(ramp.outputs["Color"], mul.inputs[0])
    nt_l.new(att.outputs["Fac"], mul.inputs[1])
    nt_l.new(mul.outputs[0], mix.inputs["Fac"])
log("card mix inputs", [(i.name, i.links[0].from_node.name if i.links else None) for i in mix.inputs])
if card.animation_data:
    card.animation_data_clear()
for f, v in ((FRAME_START, 1.0), (CARD_FADE[0], 1.0), (CARD_FADE[1], 0.0)):
    card["card_opacity"] = v
    card.keyframe_insert('["card_opacity"]', frame=f)
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(card, attr, False)

# place: plane faces the camera, centre at CARD_CENTER, at the focus depth (sharp)
bpy.context.view_layer.update()
cam_rot = cam.matrix_world.to_3x3().normalized()
depth = (FOCUS - cam.location).dot(cam_rot @ Vector((0, 0, -1)))
frame_w = depth * cam_data.sensor_width / cam_data.lens
frame_h = frame_w * aspect
ox = (CARD_CENTER[0] - 0.5 + cam_data.shift_x) * frame_w
oy = (CARD_CENTER[1] - 0.5) * frame_h + cam_data.shift_y * frame_w
local = Vector((ox, oy, -depth))
mesh_w = max(v.co.x for v in card.data.vertices) - min(v.co.x for v in card.data.vertices)
s = CARD_WIDTH * frame_w / mesh_w
card.matrix_world = Matrix.Translation(cam.matrix_world @ local) @ cam_rot.to_4x4() @ Matrix.Scale(s, 4)
log("card at", tuple(round(v, 2) for v in card.location), "scale %.3f" % s, "depth %.1f" % depth)

# ---------------------------------------------------------------- done
bpy.ops.wm.save_mainfile()
missing = [i.name for i in bpy.data.images if i.filepath and i.source in {"FILE", "MOVIE", "SEQUENCE"}
           and not os.path.exists(bpy.path.abspath(i.filepath)) and i.users]
log("images missing on disk:", missing)
log("BUILT OK", OUT)
