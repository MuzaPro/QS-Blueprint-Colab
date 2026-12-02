"""Build website_pentet_loop_vertical_v01.blend (Instagram Reel, 9:16) from website_pentet_loop_v02.blend.

User, Dec 1: vertical version for Instagram. Answers: 9:16 Reel 1080x1920; focus follows the
photon along the pentet (some viewers took the shallow focus for a render defect: a moving focus
reads as a lens choice); card above, pentet below; keep the blur amount (f-stop unchanged).

How: runs web_pentet_loop_v02_build.py with a few substitutions (source = v02, vertical frame,
card placement from the camera's real view frame), so photon, modes, card retime, call-out pieces
and leaders are exactly v02's logic. Then:
  - keys Web_focus along the row, following the photon;
  - keys the card (with its pieces and leaders) along the camera rays so it always sits at the
    focus distance: same size on screen, always sharp;
  - keys the mode volumes' camera visibility (the v02 patch, which section 1 would otherwise lose).
Never writes v02.

Run:  blender -b --factory-startup --python web_pentet_loop_vertical_v01_build.py -- [--force]
"""
import bpy, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
V02_BUILD = os.path.join(HERE, "web_pentet_loop_v02_build.py")
SRC = os.path.join(HERE, "website_pentet_loop_v02.blend")
OUT = os.path.join(HERE, "website_pentet_loop_vertical_v01.blend")

# ------------------------------------------------------------------ framing (normalised frame, y up)
RES = (1080, 1920)
SENSOR_W = 23.0            # mm, horizontal fit; pentet ~0.88x its size in the website frame
PENTET_MID = Vector((3.8, 9.0, 1.1))       # midway generator -> UC4
PENTET_MID_AT = (0.5, 0.27)                # Reels UI: keep content between y 0.18 and 0.87
CARD_CENTER_V = (0.5, 0.60)
CARD_WIDTH_V = 1.725       # x frame width: the ring row (card px 643-1756) spans 0.8 of the width

# ------------------------------------------------------------------ focus follows the photon
FOCUS_Z = 1.1
F_HOME = (5.0, 9.0)        # v02's focus point (frames 1-84 and the loop seam)
F_GEN = (2.6, 0.0)
F_UC = [(5.0, 6.0), (5.0, 10.0), (5.0, 14.0), (5.0, 18.0)]
# (frame, point): pairs of equal points are holds; auto-clamped Bezier eases in and out
FOCUS_KEYS = [(1, F_HOME), (84, F_HOME), (98, F_GEN), (110, F_GEN),   # generator mode lit 98-109
              (127, F_UC[0]), (137, F_UC[0]),                          # guide .003 110-127, UC1 128-137
              (144, F_UC[1]), (153, F_UC[1]),                          # UC2 145-153
              (160, F_UC[2]), (169, F_UC[2]),                          # UC3 161-169
              (177, F_UC[3]), (200, F_UC[3]),                          # UC4 178-187, exit 188-200
              (272, F_HOME), (280, F_HOME)]                            # back home for the loop seam


def log(*a):
    print("[VERT]", *a)


ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")

src = open(V02_BUILD, encoding="utf-8").read()


def sub(old, new):
    global src
    assert src.count(old) == 1, old
    src = src.replace(old, new)


sub('SRC = os.path.join(HERE, "website_pentet_loop_v01.blend")', 'SRC = %r' % SRC)
sub('OUT = os.path.join(HERE, "website_pentet_loop_v02.blend")', 'OUT = %r' % OUT)
sub('if os.path.exists(OUT) and "--force" not in ARGS:', 'if False:')
sub('CARD_CENTER = (0.652, 0.713)', 'CARD_CENTER = %r' % (CARD_CENTER_V,))
sub('CARD_WIDTH = 0.875', 'CARD_WIDTH = %r' % CARD_WIDTH_V)
sub('sc.render.filepath = "//Render/web_loop_v02/web_loop_v02_"',
    'sc.render.filepath = "//Render/web_loop_vertical_v01/web_loop_vertical_v01_"\n'
    'exec(open(%r, encoding="utf-8").read())' % os.path.join(HERE, "_vertical_setup.py"))
# card placement: from the camera's real view frame (handles the vertical fit and lens shift)
old_start = "aspect = sc.render.resolution_y / sc.render.resolution_x"
old_end = "                (CARD_CENTER[1] - 0.5) * frame_h + cam_d.shift_y * frame_w, -depth))"
i0, i1 = src.index(old_start), src.index(old_end) + len(old_end)
src = src[:i0] + '''cam_rot = cam.matrix_world.to_3x3().normalized()
fwd = cam_rot @ Vector((0, 0, -1))
depth = (focus - cam.location).dot(fwd)
vf = cam_d.view_frame(scene=sc)                # camera-local corners at z = vf[0].z
xs = [v.x for v in vf]; ys = [v.y for v in vf]; zf = -vf[0].z
k_ = depth / zf
frame_w, frame_h = (max(xs) - min(xs)) * k_, (max(ys) - min(ys)) * k_
local = Vector(((min(xs) + CARD_CENTER[0] * (max(xs) - min(xs))) * k_,
                (min(ys) + CARD_CENTER[1] * (max(ys) - min(ys))) * k_, -depth))''' + src[i1:]
sub("bpy.ops.wm.save_mainfile()\nlog(\"BUILT OK\", OUT)", "log(\"v02 logic done\")")

# setup snippet executed right after the file is opened and saved as OUT
setup = '''
_cam = sc.camera
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = %d, %d, 100
_cam.data.sensor_fit = "HORIZONTAL"
_cam.data.sensor_width = %r
# old call-out meshes would otherwise leave the new ones with .001 names
for _o in list(bpy.data.collections["web_callouts"].objects):
    bpy.data.objects.remove(_o, do_unlink=True)
for _m in list(bpy.data.meshes):
    if _m.users == 0 and _m.name.startswith(("Web_callout_", "Web_leader_")):
        bpy.data.meshes.remove(_m)
from bpy_extras.object_utils import world_to_camera_view as _w2c
_tgt = Vector(%r); _want = %r
for _it in range(6):                           # solve the lens shift that puts the pentet there
    bpy.context.view_layer.update()
    _p = _w2c(sc, _cam, _tgt)
    _ex, _ey = _p.x - _want[0], _p.y - _want[1]
    _cam.data.shift_x += _ex * sc.render.resolution_x / max(sc.render.resolution_x, sc.render.resolution_y)
    _cam.data.shift_y += _ey * sc.render.resolution_y / max(sc.render.resolution_x, sc.render.resolution_y)
bpy.context.view_layer.update()
print("[VERT] shift", round(_cam.data.shift_x, 4), round(_cam.data.shift_y, 4), "pentet mid at",
      tuple(round(c, 3) for c in _w2c(sc, _cam, _tgt)[:2]))
''' % (RES[0], RES[1], SENSOR_W, tuple(PENTET_MID), PENTET_MID_AT)
open(os.path.join(HERE, "_vertical_setup.py"), "w", encoding="utf-8").write(setup)
try:
    exec(compile(src, V02_BUILD + " (vertical)", "exec"))
finally:
    os.remove(os.path.join(HERE, "_vertical_setup.py"))

sc = bpy.context.scene
cam = sc.camera

# ------------------------------------------------------------------ focus follows the photon
foc = cam.data.dof.focus_object
foc.animation_data_clear()
for f, (x, y) in FOCUS_KEYS:
    foc.location = (x, y, FOCUS_Z)
    foc.keyframe_insert("location", frame=f)
for c in fcurves(foc):
    for kp in c.keyframe_points:
        kp.interpolation = "BEZIER"
        kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
log("focus keys", [(f, p) for f, p in FOCUS_KEYS])

# ------------------------------------------------------------------ card rides the focus distance
# scaling about the camera keeps every projection (card, pieces, leaders -> cells) unchanged on screen
card = bpy.data.objects["Card_16_v2"]
sc.frame_set(FRAME_START)
fwd = cam.matrix_world.to_3x3().normalized() @ Vector((0, 0, -1))
d0 = (foc.matrix_world.translation - cam.location).dot(fwd)
M0 = card.matrix_world.copy()
for f in range(FRAME_START, FRAME_END + 1):
    sc.frame_set(f)
    k = (foc.matrix_world.translation - cam.location).dot(fwd) / d0
    card.matrix_world = Matrix.Translation(cam.location + (M0.translation - cam.location) * k) @ \
        M0.to_3x3().to_4x4() @ Matrix.Scale(k, 4)
    card.keyframe_insert("location", frame=f)
    card.keyframe_insert("scale", frame=f)
for c in fcurves(card):
    if c.data_path in ("location", "scale"):
        for kp in c.keyframe_points:
            kp.interpolation = "LINEAR"
log("card depth factor range", round(min(c.evaluate(f) for c in fcurves(card) if c.data_path == "scale" for f in range(1, 281)), 4),
    round(max(c.evaluate(f) for c in fcurves(card) if c.data_path == "scale" for f in range(1, 281)), 4), "x scale", round(M0.to_scale().x, 4))

# ------------------------------------------------------------------ mode volumes: camera visibility (v02 patch)
for k in range(5):
    vol = bpy.data.objects["PM_clone_%d_vol" % k]
    glow = [c for c in fcurves(vol) if c.data_path == '["glow"]'][0]
    lit = [f for f in range(sc.frame_start, sc.frame_end + 1) if glow.evaluate(f) > 1e-4]
    on, off = lit[0], lit[-1] + 1
    for f, v in ((sc.frame_start, False), (on, True), (off, False)):
        vol.visible_camera = v
        vol.keyframe_insert("visible_camera", frame=f)
    for c in fcurves(vol):
        if c.data_path == "visible_camera":
            for kp in c.keyframe_points:
                kp.interpolation = "CONSTANT"
    log(vol.name, "visible", on, "-", off - 1)

sc.frame_set(FRAME_START)
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
