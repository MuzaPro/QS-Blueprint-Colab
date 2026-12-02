"""Build closing_slide_still_v01.blend from website_pentet_loop_beauty_v01.blend (never writes it).

User, Dec 2: a still for the end of the client's presentation, used as a slide background. The
client's reference (11_reference/QS-closing_slide-ref.png, made with generative AI) gives the
lighting, the decorative dashed lines on the floor and the camera angle. Use our pentet model;
no text, no extra cavities; nothing that hurts the science. Two versions: with and without a
photonic mode shining in one cavity.

  frame 1 = no mode lit, frame 2 = one mode lit (MODE_CELL). No photon in the waveguides.
  Science: the reference glows under every cavity; a lit mode means a photon in that cavity, so
  the "off" version only has specular highlights on the mirrors, and the "on" version lights one.

Run:  blender -b --factory-startup --python closing_still_v01_build.py -- [--force]
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "website_pentet_loop", "website_pentet_loop_beauty_v01.blend")
OUT = os.path.join(HERE, "closing_slide_still_v01.blend")

RES = (3840, 2160)
# camera: three-quarter view from above, like the reference
TARGET = Vector((3.0, 14.6, 1.0))      # chip centre (panels x 0-6, y -1.06-30.18)
AZIMUTH = 24.0                          # deg from +X towards -Y (generator end near/left)
ELEVATION = 34.0
LENS = 135.0
FRAME_CHIP = (0.36, 0.95)               # chip spans this x range of the frame
CHIP_Y = 0.40                           # chip centre height in frame
FSTOP = 2.0
FOCUS = Vector((5.0, 10.0, 1.0))        # UC2, mid-row
MODE_CELL = 1                           # PM_clone_1 = UC2 lit in version 2
MODE_GLOW = 2.0                         # glow of the lit mode in version 2 (film value 1.0; seen from above it reads weaker)

# floor
FLOOR_BASE = 0.004
FLOOR_ROUGH = 0.16
LINE_SPACING = 19.0                     # dashed lines every N units, aligned with the chip
LINE_OFFSET = (-4.5, -9.0)              # x, y offset of the line grid (lines frame the chip)
LINE_W = 0.045
DASH = (0.9, 0.55)                      # dash, gap
LINE_EMIT = 0.045                        # line brightness (emission, linear)
LINE_FADE = (14.0, 60.0)                # full near the chip, gone by this distance

# lights
POOL_ENERGY = 12000.0                   # v02's floor pool (diffuse only now)
RIM_SIZE = (40.0, 6.0)                  # long softbox behind the chip
RIM_DIST, RIM_HEIGHT = 18.0, 14.0
RIM_ENERGY = 3000.0

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")


def log(*a):
    print("[STILL]", *a)


bpy.ops.wm.open_mainfile(filepath=os.path.normpath(SRC))
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.frame_start, sc.frame_end = 1, 2
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = RES[0], RES[1], 100
sc.render.filepath = "//Render/closing_still_v01_"


def chans(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    return [cb for l in ad.action.layers for st in l.strips for cb in st.channelbags]


# ---------------------------------------------------------------- freeze: no photon in guides, modes keyed per frame
for o in sc.objects:
    if o.name.startswith("Curve_Waveguide"):
        mods = [m for m in o.modifiers if m.type == "NODES"]
        if mods and hasattr(mods[0].properties.inputs, "Socket_5"):
            o.animation_data_clear()
            mods[0].properties.inputs.Socket_5.value = 0
for k in range(5):
    vol = bpy.data.objects["PM_clone_%d_vol" % k]
    vol.animation_data_clear()
    on = (k == MODE_CELL)
    for f, g in ((1, 0.0), (2, MODE_GLOW if on else 0.0)):
        vol["glow"] = g
        vol.keyframe_insert('["glow"]', frame=f)
        vol.visible_camera = g > 0
        vol.keyframe_insert("visible_camera", frame=f)
    for cb in chans(vol):
        for c in cb.fcurves:
            for kp in c.keyframe_points:
                kp.interpolation = "CONSTANT"

# ---------------------------------------------------------------- camera
cam = sc.camera
cd = cam.data
foc = cd.dof.focus_object
foc.animation_data_clear()
foc.location = FOCUS
cd.lens, cd.sensor_fit, cd.sensor_width = LENS, "HORIZONTAL", 36.0
cd.dof.use_dof, cd.dof.aperture_fstop = True, FSTOP
cd.shift_x = cd.shift_y = 0.0
az, el = math.radians(AZIMUTH), math.radians(ELEVATION)
dirv = Vector((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el)))
from bpy_extras.object_utils import world_to_camera_view as w2c
corners = [Vector((x, y, z)) for x in (0, 6.01) for y in (-1.06, 30.18) for z in (0.08, 1.97)]
dist = 300.0
for it in range(12):
    cam.location = TARGET + dirv * dist
    cam.rotation_euler = (-dirv).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    pts = [w2c(sc, cam, c) for c in corners]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    want_w = FRAME_CHIP[1] - FRAME_CHIP[0]
    dist *= (x1 - x0) / want_w
    cd.shift_x += ((x0 + x1) / 2 - (FRAME_CHIP[0] + FRAME_CHIP[1]) / 2)
    cd.shift_y += ((y0 + y1) / 2 - CHIP_Y) * RES[1] / RES[0]
log("camera dist %.1f" % dist, "chip x %.3f-%.3f y %.3f-%.3f" % (x0, x1, y0, y1),
    "shift %.3f %.3f" % (cd.shift_x, cd.shift_y))

# ---------------------------------------------------------------- floor: dark gloss + dashed guide lines
floor = bpy.data.objects["Web_floor"]
fm = bpy.data.materials.new("Still_Floor")
fm.use_nodes = True
nt = fm.node_tree
nt.nodes.clear()
def N(t, x, y, **kw):
    n = nt.nodes.new(t); n.location = (x, y)
    for k, v in kw.items():
        setattr(n, k, v)
    return n
L = nt.links.new
out = N("ShaderNodeOutputMaterial", 1400, 0)
bsdf = N("ShaderNodeBsdfPrincipled", 900, 200)
bsdf.inputs["Base Color"].default_value = (FLOOR_BASE, FLOOR_BASE, FLOOR_BASE, 1)
bsdf.inputs["Roughness"].default_value = FLOOR_ROUGH
em = N("ShaderNodeEmission", 900, -200)
em.inputs["Color"].default_value = (1, 1, 1, 1)
add = N("ShaderNodeAddShader", 1200, 0)
geo = N("ShaderNodeNewGeometry", -1200, 0)
sep = N("ShaderNodeSeparateXYZ", -1000, 0)
L(geo.outputs["Position"], sep.inputs[0])


def line_mask(coord_out, along_out, offset, x, y):
    """1 on a dashed line every LINE_SPACING along `coord`, dashes running along `along`."""
    a = N("ShaderNodeMath", x, y, operation="SUBTRACT"); a.inputs[1].default_value = offset
    L(coord_out, a.inputs[0])
    w = N("ShaderNodeMath", x + 150, y, operation="PINGPONG"); w.inputs[1].default_value = LINE_SPACING / 2
    L(a.outputs[0], w.inputs[0])
    on = N("ShaderNodeMath", x + 300, y, operation="LESS_THAN"); on.inputs[1].default_value = LINE_W / 2
    L(w.outputs[0], on.inputs[0])
    d = N("ShaderNodeMath", x, y - 160, operation="WRAP")
    d.inputs[1].default_value = DASH[0] + DASH[1]; d.inputs[2].default_value = 0.0
    L(along_out, d.inputs[0])
    dl = N("ShaderNodeMath", x + 150, y - 160, operation="LESS_THAN"); dl.inputs[1].default_value = DASH[0]
    L(d.outputs[0], dl.inputs[0])
    m = N("ShaderNodeMath", x + 450, y - 80, operation="MULTIPLY")
    L(on.outputs[0], m.inputs[0]); L(dl.outputs[0], m.inputs[1])
    return m.outputs[0]


mx = line_mask(sep.outputs["X"], sep.outputs["Y"], LINE_OFFSET[0], -800, 300)
my = line_mask(sep.outputs["Y"], sep.outputs["X"], LINE_OFFSET[1], -800, -200)
mxy = N("ShaderNodeMath", -200, 50, operation="MAXIMUM")
L(mx, mxy.inputs[0]); L(my, mxy.inputs[1])
# radial fade around the chip
vec = N("ShaderNodeVectorMath", -1000, -500, operation="DISTANCE")
vec.inputs[1].default_value = (TARGET.x, TARGET.y, -1.0)
L(geo.outputs["Position"], vec.inputs[0])
mr = N("ShaderNodeMapRange", -800, -600)
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = LINE_FADE
mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 1.0, 0.0
mr.interpolation_type = "SMOOTHSTEP"
L(vec.outputs["Value"], mr.inputs["Value"])
fade = N("ShaderNodeMath", 0, -100, operation="MULTIPLY")
L(mxy.outputs[0], fade.inputs[0]); L(mr.outputs["Result"], fade.inputs[1])
st = N("ShaderNodeMath", 300, -200, operation="MULTIPLY"); st.inputs[1].default_value = LINE_EMIT
L(fade.outputs[0], st.inputs[0])
L(st.outputs[0], em.inputs["Strength"])
L(bsdf.outputs[0], add.inputs[0]); L(em.outputs[0], add.inputs[1])
L(add.outputs[0], out.inputs["Surface"])
floor.data.materials.clear()
floor.data.materials.append(fm)

# ---------------------------------------------------------------- lights
# the floor pool's big softbox showed as a hot spot in the glossy floor
pool = bpy.data.objects["Web_floor_pool"]
pool.visible_glossy = False
pool.data.energy = POOL_ENERGY
# rim: a long softbox behind and above the chip (seen from the camera) to draw the glass edges,
# like the reference's bright plate edges. The floor doesn't receive it (shared exclude collection).
ld = bpy.data.lights.new("Still_rim", "AREA")
ld.shape, ld.size, ld.size_y = "RECTANGLE", RIM_SIZE[0], RIM_SIZE[1]
ld.energy, ld.color = RIM_ENERGY, (0.85, 0.95, 1.0)
rim = bpy.data.objects.new("Still_rim", ld)
sc.collection.objects.link(rim)
back = Vector((-math.cos(az), math.sin(az), 0.0))
rim.location = TARGET + back * RIM_DIST + Vector((0, 0, RIM_HEIGHT))
zax = (rim.location - TARGET).normalized()          # light emits along -Z
xax = Vector((0, 1, 0)); xax = (xax - zax * xax.dot(zax)).normalized()   # long side along the chip
yax = zax.cross(xax)
rim.rotation_euler = Matrix((xax, yax, zax)).transposed().to_euler()
rim.visible_glossy = True
rim.light_linking.receiver_collection = bpy.data.collections["web_floor_exclude"]
log("rim at", tuple(round(v, 1) for v in rim.location))

sc.frame_set(1)
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
