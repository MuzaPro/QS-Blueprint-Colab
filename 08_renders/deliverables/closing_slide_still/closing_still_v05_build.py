"""Build closing_slide_still_v05.blend from the user's closing_slide_still_v04.blend (never writes v04).

User, Dec 2 (v04, by hand): camera adjusted, glass plate lifted (+0.086), chip shortened ("too
elongated to look cute"): base plate now ends at y 25.43 (was 30.18), waveguides trimmed to 25.13.
The user couldn't edit the top plate (its Geometry Nodes modifier, a boolean cutter + bevel, is
shown in edit mode on cage). Asked:
  - fix the top plate to match the base plate;
  - make the decorative lines more snug around the chip's new shape;
  - render a FHD JPEG.

Top plate: the base mesh's last vertex row moved from local y 21.714 to 16.964 (-4.75); the same
row of the glass mesh is moved by the same amount, so both plates end together.
Lines: Still_SketchLines rebuilt with the same material and logic as v02, closer to the footprint
(x 0-6.01, y -1.06-25.43) with shorter overshoots. Everything else is the user's v04.

Run:  blender -b --factory-startup --python closing_still_v05_build.py -- [--force]
"""
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "closing_slide_still_v04.blend")
OUT = os.path.join(HERE, "closing_slide_still_v05.blend")

CHIP_X = (0.0, 6.01)
CHIP_Y = (-1.06, 25.43)
OFF = 0.45                  # outline distance from the footprint (v02: 0.7)
# (axis, fixed coordinate, from, to, fade_in, fade_out); "y" lines run along y at x = c
LINES = [
    ("y", CHIP_X[1] + OFF, -4.0, 11.0, 0.30, 0.15),    # front edge, breaks off before the middle
    ("y", CHIP_X[1] + OFF, 16.5, 29.0, 0.10, 0.40),    # ... picks up again, overshooting the end
    ("y", CHIP_X[0] - OFF, 1.5, 31.5, 0.20, 0.45),     # back edge
    ("x", CHIP_Y[0] - OFF, -5.5, 8.5, 0.45, 0.12),     # left end
    ("x", CHIP_Y[1] + OFF, -2.0, 10.5, 0.12, 0.45),    # right end, towards the camera
    ("y", -3.2, -6.0, 9.0, 0.40, 0.40),                # stray parallel, close behind
    ("x", 28.6, 4.5, 11.5, 0.45, 0.45),                # stray tick past the right end
]
LINE_W = 0.04
SEG = 0.25
Z = -0.995

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")


def log(*a):
    print("[STILL5]", *a)


bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.render.filepath = "//Render/closing_still_v05_"

# ---------------------------------------------------------------- top plate = base plate length
top = bpy.data.objects["top_panel"].data
base = bpy.data.objects["buttom_panel"].data
ty = max(v.co.y for v in top.vertices)
by = max(v.co.y for v in base.vertices)
for v in top.vertices:
    if abs(v.co.y - ty) < 1e-4:
        v.co.y = by
top.update()
log("top plate end row local y %.3f -> %.3f (base %.3f)" % (ty, by, by))

# ---------------------------------------------------------------- snug sketch lines
lines = bpy.data.objects["Still_SketchLines"]
mat = lines.data.materials[0]
verts, faces, uvd, uvf = [], [], [], []
for axis, c, a, b, fi, fo in LINES:
    n = max(2, int(abs(b - a) / SEG) + 1)
    base_i = len(verts)
    for i in range(n):
        t = i / (n - 1)
        s = a + (b - a) * t
        f = min(1.0, t / fi if fi > 0 else 1.0, (1 - t) / fo if fo > 0 else 1.0)
        f = f * f * (3 - 2 * f)
        if axis == "y":
            verts += [(c - LINE_W / 2, s, Z), (c + LINE_W / 2, s, Z)]
        else:
            verts += [(s, c - LINE_W / 2, Z), (s, c + LINE_W / 2, Z)]
        uvd += [(abs(s - a), 0.0)] * 2
        uvf += [(f, 0.0)] * 2
    for i in range(n - 1):
        k = base_i + 2 * i
        faces.append((k, k + 1, k + 3, k + 2))
old = lines.data
me = bpy.data.meshes.new("Still_SketchLines")
me.from_pydata(verts, [], faces)
ud = me.uv_layers.new(name="dist")
uf = me.uv_layers.new(name="fade")
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index
        ud.data[li].uv = uvd[vi]
        uf.data[li].uv = uvf[vi]
me.materials.append(mat)
lines.data = me
bpy.data.meshes.remove(old)
me.name = "Still_SketchLines"
log("sketch lines", len(LINES))

bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
