"""Build closing_slide_still_v02.blend from closing_slide_still_v01.blend (never writes v01).

User feedback on v01 (Dec 2): "you didn't hit the aesthetics in the reference."
  - Decorations: incomplete dashed lines, not a boring grid: entropy, not order. The reference has
    an almost sketched outline around the pentet, "kinda meaningful".
  - Camera too high: we need to see the cavities better.
  - Lighting too dark, source not soft enough. More separation and contrast between pentet and floor.
  - Floor less reflective, maybe a grainy texture (as another source of contrast; apply art theory).
  - Only a simple JPEG this time.

Art choices (agent):
  - Value separation (figure/ground): the floor gets a soft light pool *behind* the chip, so the
    chip's dark edge and bright glass read against a mid-dark ground; the floor in front falls to black.
  - Texture contrast: a fine matte grain on the floor against the smooth glass and satin metal makes
    the chip the only smooth, precious object. Fine enough (~3-4 px at 4K) to read as material,
    low amplitude so it never reads as render noise.
  - The base plate becomes satin steel (as in the reference) instead of black metal: a light
    value under the glass, which separates the chip from the floor. Material only; not science.
  - Lines: a sketched construction outline of the chip's footprint, its lines overshooting the
    corners by different amounts and breaking off, plus two stray lines. Ends fade like pencil.

Run:  blender -b --factory-startup --python closing_still_v02_build.py -- [--force]
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "closing_slide_still_v01.blend")
OUT = os.path.join(HERE, "closing_slide_still_v02.blend")

# camera
TARGET = Vector((3.0, 14.6, 1.0))
AZIMUTH, ELEVATION, LENS = 26.0, 22.0, 85.0
FRAME_CHIP = (0.33, 0.97)
CHIP_Y = 0.42
EXPOSURE = 0.45

# floor
FLOOR_BASE = 0.010
FLOOR_ROUGH = 0.42
GRAIN_SCALE = 11.0          # noise features per unit (chip is 6 x 31 units)
GRAIN_AMOUNT = 0.85         # albedo varies by +-this fraction
GRAIN_ROUGH = 0.22          # roughness varies by +-this

# base plate (buttom_panel, single-user Material.006)
BASE_COLOR = 0.42
BASE_ROUGH = 0.32

# lights
KEY_SIZE = (46.0, 26.0)     # big soft source above, slightly behind the chip
KEY_ENERGY = 18000.0
KEY_BACK, KEY_HEIGHT = 6.0, 30.0
RIM_ENERGY = 20000.0
RIM_BACK, RIM_HEIGHT, RIM_SIZE = 34.0, 13.5, (80.0, 16.0)   # in the glass's mirror direction: a sheet of light on the plate
POOL_BACK, POOL_HEIGHT, POOL_SIZE, POOL_ENERGY = 12.0, 20.0, 22.0, 18000.0

# sketched lines: chip footprint x 0-6.01 (x = 6 is the cavity side, facing the camera),
# y -1.06-30.18. (axis, fixed coordinate, from, to, fade_in, fade_out) in chip coordinates.
OFF = 0.7
LINES = [
    ("y", 6.01 + OFF, -9.0, 13.0, 0.35, 0.15),     # front edge, breaks off before the middle
    ("y", 6.01 + OFF, 23.0, 41.0, 0.10, 0.45),     # ... and picks up again past UC4, overshooting
    ("y", -OFF, 3.0, 52.0, 0.20, 0.50),            # back edge, running far off to the right
    ("x", -1.06 - OFF, -16.0, 9.5, 0.55, 0.12),    # left end, long tail behind
    ("x", 30.18 + OFF, -3.5, 17.0, 0.12, 0.50),    # right end, running towards the camera
    ("y", -8.5, -22.0, 6.0, 0.40, 0.40),           # stray parallel, far back left
    ("x", 19.0, 9.0, 21.0, 0.45, 0.45),            # stray tick across the front
]
LINE_W = 0.04
DASH = (0.38, 0.30)
LINE_EMIT = 0.28

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")


def log(*a):
    print("[STILL2]", *a)


bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.render.filepath = "//Render/closing_still_v02_"
sc.view_settings.exposure = EXPOSURE

# ---------------------------------------------------------------- camera (lower)
cam = sc.camera
cd = cam.data
cd.lens = LENS
cd.shift_x = cd.shift_y = 0.0
az, el = math.radians(AZIMUTH), math.radians(ELEVATION)
dirv = Vector((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el)))
from bpy_extras.object_utils import world_to_camera_view as w2c
corners = [Vector((x, y, z)) for x in (0, 6.01) for y in (-1.06, 30.18) for z in (0.08, 1.97)]
dist = 200.0
for it in range(12):
    cam.location = TARGET + dirv * dist
    cam.rotation_euler = (-dirv).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    pts = [w2c(sc, cam, c) for c in corners]
    x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
    y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    dist *= (x1 - x0) / (FRAME_CHIP[1] - FRAME_CHIP[0])
    cd.shift_x += (x0 + x1) / 2 - sum(FRAME_CHIP) / 2
    cd.shift_y += ((y0 + y1) / 2 - CHIP_Y) * sc.render.resolution_y / sc.render.resolution_x
log("camera dist %.1f chip x %.3f-%.3f y %.3f-%.3f" % (dist, x0, x1, y0, y1))

# ---------------------------------------------------------------- floor: matte, fine grain, no grid
fm = bpy.data.materials["Still_Floor"]
nt = fm.node_tree
nt.nodes.clear()
def N(t, x, y, **kw):
    n = nt.nodes.new(t); n.location = (x, y)
    for k, v in kw.items():
        setattr(n, k, v)
    return n
L = nt.links.new
out = N("ShaderNodeOutputMaterial", 900, 0)
bsdf = N("ShaderNodeBsdfPrincipled", 600, 0)
bsdf.inputs["Specular IOR Level"].default_value = 0.35
tc = N("ShaderNodeTexCoord", -900, 0)
noise = N("ShaderNodeTexNoise", -700, 0)
noise.inputs["Scale"].default_value = GRAIN_SCALE
noise.inputs["Detail"].default_value = 3.0
noise.inputs["Roughness"].default_value = 0.7
L(tc.outputs["Object"], noise.inputs["Vector"])
# centre the grain on 0: g in [-1, 1]
g = N("ShaderNodeMapRange", -500, 0)
g.inputs["From Min"].default_value, g.inputs["From Max"].default_value = 0.3, 0.7
g.inputs["To Min"].default_value, g.inputs["To Max"].default_value = -1.0, 1.0
L(noise.outputs["Fac"], g.inputs["Value"])
alb = N("ShaderNodeMath", -250, 100, operation="MULTIPLY_ADD")
alb.inputs[1].default_value = GRAIN_AMOUNT * FLOOR_BASE
alb.inputs[2].default_value = FLOOR_BASE
L(g.outputs["Result"], alb.inputs[0])
rgh = N("ShaderNodeMath", -250, -100, operation="MULTIPLY_ADD")
rgh.inputs[1].default_value = GRAIN_ROUGH
rgh.inputs[2].default_value = FLOOR_ROUGH
L(g.outputs["Result"], rgh.inputs[0])
crgb = N("ShaderNodeCombineColor", 0, 100)
for s in ("Red", "Green", "Blue"):
    L(alb.outputs[0], crgb.inputs[s])
L(crgb.outputs[0], bsdf.inputs["Base Color"])
L(rgh.outputs[0], bsdf.inputs["Roughness"])
L(bsdf.outputs[0], out.inputs["Surface"])

# ---------------------------------------------------------------- sketched outline lines (geometry)
lm = bpy.data.materials.new("Still_SketchLine")
lm.use_nodes = True
lt = lm.node_tree
lt.nodes.clear()
def M(t, x, y, **kw):
    n = lt.nodes.new(t); n.location = (x, y)
    for k, v in kw.items():
        setattr(n, k, v)
    return n
Lk = lt.links.new
lo = M("ShaderNodeOutputMaterial", 1000, 0)
mix = M("ShaderNodeMixShader", 800, 0)
tr = M("ShaderNodeBsdfTransparent", 600, 100)
em = M("ShaderNodeEmission", 600, -100)
em.inputs["Strength"].default_value = LINE_EMIT
em.inputs["Color"].default_value = (0.8, 0.9, 1.0, 1)
uv = M("ShaderNodeUVMap", -900, 0); uv.uv_map = "dist"
sp = M("ShaderNodeSeparateXYZ", -700, 0)
Lk(uv.outputs["UV"], sp.inputs[0])
wr = M("ShaderNodeMath", -500, 100, operation="WRAP")
wr.inputs[1].default_value = DASH[0] + DASH[1]; wr.inputs[2].default_value = 0.0
Lk(sp.outputs["X"], wr.inputs[0])
dl = M("ShaderNodeMath", -300, 100, operation="LESS_THAN"); dl.inputs[1].default_value = DASH[0]
Lk(wr.outputs[0], dl.inputs[0])
# fade: second UV = (t along 0..1, fade_in, ) ; third UV = (fade_out, -)
uvf = M("ShaderNodeUVMap", -900, -300); uvf.uv_map = "fade"
spf = M("ShaderNodeSeparateXYZ", -700, -300)
Lk(uvf.outputs["UV"], spf.inputs[0])
# fade value per line is stored in vertex colour-free way: fade UV x = 0 at both ends, 1 in the body
Lk(dl.outputs[0], M("ShaderNodeMath", -100, 0, operation="MULTIPLY").inputs[0])
mul = lt.nodes[-1]
Lk(spf.outputs["X"], mul.inputs[1])
Lk(mul.outputs[0], mix.inputs["Fac"])
Lk(tr.outputs[0], mix.inputs[1]); Lk(em.outputs[0], mix.inputs[2])
Lk(mix.outputs[0], lo.inputs["Surface"])

old = bpy.data.objects.get("Still_SketchLines")
if old:
    bpy.data.objects.remove(old, do_unlink=True)
verts, faces, uvd, uvf_vals = [], [], [], []
SEG = 0.25                                   # subdivide so the fade can be per-vertex
Z = -0.995
for axis, c, a, b, fi, fo in LINES:
    n = max(2, int(abs(b - a) / SEG) + 1)
    base = len(verts)
    for i in range(n):
        t = i / (n - 1)
        s = a + (b - a) * t
        fade = min(1.0, t / fi if fi > 0 else 1.0, (1 - t) / fo if fo > 0 else 1.0)
        fade = fade * fade * (3 - 2 * fade)
        if axis == "y":       # line runs along y at x = c
            p0, p1 = (c - LINE_W / 2, s, Z), (c + LINE_W / 2, s, Z)
        else:                 # runs along x at y = c
            p0, p1 = (s, c - LINE_W / 2, Z), (s, c + LINE_W / 2, Z)
        verts += [p0, p1]
        uvd += [(abs(s - a), 0.0)] * 2
        uvf_vals += [(fade, 0.0)] * 2
    for i in range(n - 1):
        k = base + 2 * i
        faces.append((k, k + 1, k + 3, k + 2))
me = bpy.data.meshes.new("Still_SketchLines")
me.from_pydata(verts, [], faces)
ud = me.uv_layers.new(name="dist"); uf = me.uv_layers.new(name="fade")
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index
        ud.data[li].uv = uvd[vi]; uf.data[li].uv = uvf_vals[vi]
me.materials.append(lm)
lines = bpy.data.objects.new("Still_SketchLines", me)
sc.collection.objects.link(lines)
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(lines, attr, False)
log("sketch lines", len(LINES), "verts", len(verts))

# ---------------------------------------------------------------- base plate: satin steel
bm = bpy.data.objects["buttom_panel"].active_material
bp = [n for n in bm.node_tree.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"][0]
bp.inputs["Base Color"].default_value = (BASE_COLOR, BASE_COLOR, BASE_COLOR * 1.03, 1)
bp.inputs["Roughness"].default_value = BASE_ROUGH

# ---------------------------------------------------------------- lights: soft key above, floor pool behind
back = Vector((-math.cos(az), math.sin(az), 0.0))
# the stills' emissive dome (Icosphere.002, radius ~27 around the chip) and the light card (Plane)
# would block the new lights, which sit outside the dome, and shadow the floor
for n in ("Icosphere.002", "Plane"):
    bpy.data.objects[n].visible_shadow = False
# the stills' light card (Plane, child of Area) drew a curved bright edge across the floor's
# lower-right corner: hidden in render (the chip looks the same without it)
bpy.data.objects["Plane"].hide_render = True
bpy.data.objects["Icosphere.002"].light_linking.receiver_collection = bpy.data.collections["web_floor_exclude"]
def aim(obj, along=Vector((0, 1, 0))):
    zax = (obj.location - TARGET).normalized()
    xax = (along - zax * along.dot(zax)).normalized()
    obj.rotation_euler = Matrix((xax, zax.cross(xax), zax)).transposed().to_euler()
kd = bpy.data.lights.get("Still_key") or bpy.data.lights.new("Still_key", "AREA")
kd.shape, kd.size, kd.size_y, kd.energy, kd.color = "RECTANGLE", KEY_SIZE[0], KEY_SIZE[1], KEY_ENERGY, (0.9, 0.96, 1.0)
key = bpy.data.objects.get("Still_key") or bpy.data.objects.new("Still_key", kd)
if key.name not in sc.collection.objects:
    sc.collection.objects.link(key)
key.location = TARGET + back * KEY_BACK + Vector((0, 0, KEY_HEIGHT))
aim(key)
key.light_linking.receiver_collection = bpy.data.collections["web_floor_exclude"]
rim = bpy.data.objects["Still_rim"]
rim.data.energy = RIM_ENERGY
rim.data.size, rim.data.size_y = RIM_SIZE
rim.location = TARGET + back * RIM_BACK + Vector((0, 0, RIM_HEIGHT))
aim(rim)
pool = bpy.data.objects["Web_floor_pool"]
pool.data.size = POOL_SIZE
pool.data.energy = POOL_ENERGY
pool.location = TARGET + back * POOL_BACK + Vector((0, 0, POOL_HEIGHT))
pool.rotation_euler = (TARGET + back * POOL_BACK - pool.location).to_track_quat("-Z", "Y").to_euler()
log("key", tuple(round(v, 1) for v in key.location), "pool", tuple(round(v, 1) for v in pool.location))

sc.frame_set(1)
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
