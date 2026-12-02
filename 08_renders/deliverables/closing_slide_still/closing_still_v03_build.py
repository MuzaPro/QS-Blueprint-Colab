"""Build closing_slide_still_v03.blend from closing_slide_still_v02.blend (never writes v02).

User, Dec 2 (on v02: "Much better"):
  - Thicker plates (glass and base) for the stills version.
  - More room for the closing text, logo, QR code and paper link: chip smaller, lower right.
  - Camera rotated away from the long side, towards the chip's corner, maybe a longer lens.
    "Don't worry too much about it, I'll adjust it in the file and find the angle myself."
  - The metal has nothing to reflect: add things or lights out of frame, in a collection
    "reflection_elements" so it's easy to turn off.

Plates: the top glass grows upwards (its underside stays at 1.704, where the cavities meet it;
the cavity tops reach 2.334, so +0.25 keeps them just proud of the surface; the waveguides end up
embedded in the glass). The base grows downwards (the mirrors sit on its top face at 0.352).

Reflection elements surround the chip on all sides (not tied to the camera), so they keep working
when the user changes the angle. They are emissive cards, invisible to the camera, to diffuse rays
and to shadows, and the floor is excluded from them: they only show up in glass and metal.

Run:  blender -b --factory-startup --python closing_still_v03_build.py -- [--force]
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "closing_slide_still_v02.blend")
OUT = os.path.join(HERE, "closing_slide_still_v03.blend")

TOP_EXTRA = 0.25            # top glass 0.27 -> 0.52 thick (grows up)
BASE_EXTRA = 0.33           # base 0.27 -> 0.60 thick (grows down)

TARGET = Vector((3.0, 14.6, 1.0))
AZIMUTH, ELEVATION, LENS = 42.0, 22.0, 135.0     # towards the corner (user adjusts it after)
FRAME_CHIP = (0.47, 0.96)   # text area on the left ~45 %
CHIP_Y = 0.33               # lower right

REFL_STRENGTH = {"ceiling": 0.8, "strip": 5.0, "post": 3.5}

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")


def log(*a):
    print("[STILL3]", *a)


bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.render.filepath = "//Render/closing_still_v03_"

# ---------------------------------------------------------------- thicker plates
for name, extra, up in (("top_panel", TOP_EXTRA, True), ("buttom_panel", BASE_EXTRA, False)):
    ob = bpy.data.objects[name]
    zs = [v.co.z for v in ob.data.vertices]
    mid = (min(zs) + max(zs)) / 2
    for v in ob.data.vertices:
        if up and v.co.z > mid:
            v.co.z += extra
        if not up and v.co.z < mid:
            v.co.z -= extra
    ob.data.update()
    zs = [(ob.matrix_world @ v.co).z for v in ob.data.vertices]
    log(name, "z %.3f-%.3f" % (min(zs), max(zs)))
# embedded in the thicker glass the waveguides vanished (test render): they ride up with its top
# surface, as in the film, and still meet the cavity tops (2.334)
for o in sc.objects:
    if o.name.startswith("Curve_Waveguide"):
        o.location.z += TOP_EXTRA

# ---------------------------------------------------------------- camera: towards the corner, smaller, lower right
cam = sc.camera
cd = cam.data
cd.lens = LENS
cd.shift_x = cd.shift_y = 0.0
az, el = math.radians(AZIMUTH), math.radians(ELEVATION)
dirv = Vector((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el)))
from bpy_extras.object_utils import world_to_camera_view as w2c
corners = [Vector((x, y, z)) for x in (0, 6.01) for y in (-1.06, 30.18) for z in (0.35 - 0.27 - BASE_EXTRA, 1.974 + TOP_EXTRA)]
dist = 150.0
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

# ---------------------------------------------------------------- reflection_elements
coll = bpy.data.collections.get("reflection_elements")
if coll:
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
else:
    coll = bpy.data.collections.new("reflection_elements")
    sc.collection.children.link(coll)


def emit_mat(name, strength, color=(0.92, 0.97, 1.0)):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def card(name, size, loc, mat, along=Vector((0, 0, 1))):
    """Plane of size (w, h) at loc, facing TARGET; its width runs perpendicular to `along`."""
    me = bpy.data.meshes.new(name)
    w, h = size
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    zax = (TARGET - ob.location).normalized()          # +Z (front face) towards the chip
    yax = (along - zax * along.dot(zax))
    if yax.length < 1e-4:
        yax = Vector((0, 1, 0)) - zax * zax.y
    yax.normalize()
    ob.rotation_euler = Matrix((yax.cross(zax), yax, zax)).transposed().to_euler()
    ob.visible_camera = ob.visible_diffuse = ob.visible_shadow = False
    ob.visible_volume_scatter = False
    ob.light_linking.receiver_collection = bpy.data.collections["web_floor_exclude"]
    return ob


m_ceil = emit_mat("Refl_Ceiling", REFL_STRENGTH["ceiling"])
m_strip = emit_mat("Refl_Strip", REFL_STRENGTH["strip"])
m_post = emit_mat("Refl_Post", REFL_STRENGTH["post"])
card("refl_ceiling", (70, 40), TARGET + Vector((0, 0, 45)), m_ceil, along=Vector((0, 1, 0)))
R = 38.0
for k, a in enumerate((0, 90, 180, 270)):              # long horizontal strips on four sides
    d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    card("refl_strip_%d" % k, (60, 2.5), TARGET + d * R + Vector((0, 0, 7 + 3 * (k % 2))), m_strip)
for k, a in enumerate((45, 135, 225, 315)):            # tall posts on the diagonals: highlights on the mirror cylinders
    d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    card("refl_post_%d" % k, (3.0, 24), TARGET + d * (R - 6) + Vector((0, 0, 10)), m_post)
log("reflection_elements", [o.name for o in coll.objects])

sc.frame_set(1)
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
