"""SH_15 v23: the opening dive starts exactly where SH_12 v15 ends.

Builds v23 from v22 (never writes v22). Run from this folder:

  "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" -b --factory-startup ^
      sh_15_positioning_and_first_cluster_tile_22.blend --python sh15_v23_dive_match_build.py

Optional: -- <output path> [--force] [--dry]

What it does
- The edit cuts SH_12 v15 at frame 460 (SH12_FRAME), looking at the pentet that
  lifted out of the chip. The pentet's layout is the same as SH_15's five cells
  (hero at local (2.6, 0), the other four at (5, 6/10/14/18)), so the SH_12
  camera is expressed relative to the pentet origin and re-placed relative to
  SH_15's cells (origin 0,0,0).
- The SH_15 rig (Armature: PIVOT -> CAM_offset -> CAM, Camera.001 on CAM) is
  solved so Camera.001 sits in that pose at frame 50: PIVOT rotation x/y,
  CAM_offset x/z (SH_12's view axis doesn't pass exactly through SH_15's pivot)
  and CAM y (distance).
- The old hold (50-56) and 16-frame dive (56-72) become one dive 50-72, baked
  as one key per frame: every channel follows ease = 1 - (1 - t)^3, distance
  and lens in log space, so the zoom starts at SH_12's pace (~1.45x per frame)
  and settles with zero speed into the untouched pose at 72. Every curve is
  split at 72 with de Casteljau, so frames >= 72 are unchanged (checked).
- Lens 50 mm (SH_12) -> 85 mm (SH_15) over the dive.
- Depth of field: SH_12 is focused on its TrackTo at f/0.05; Camera.001 gets
  DOF on the same point (empty SH15_dive_focus), fading out by DOF_OFF_BY;
  use_dof is off again after that, as in v22.
"""
import bpy, sys, os, math
from mathutils import Matrix, Vector, Euler, Quaternion

HERE = os.path.dirname(bpy.data.filepath)
SRC = "sh_15_positioning_and_first_cluster_tile_22.blend"
OUT = "sh_15_positioning_and_first_cluster_tile_23.blend"

# ---- parameters -----------------------------------------------------------
F0 = 50          # first frame of SH_15 = matches SH_12 frame SH12_FRAME
FA = 72          # arrival: frames >= FA are untouched v22
EASE_POWER = 3.0 # ease = 1 - (1 - t)^p: first-frame zoom step ~1.45x, like SH_12's 460->461 (1.41x)
LENS_END = 85.0
DOF_OFF_BY = 62  # SH_12's depth of field has faded out by this frame
HIDE_EARLY = ("Card_16_v2", "Card_16_v2_BG", "LaserTweezers", "Icosphere.001")  # in view only at the start (Icosphere.001 = hero atom, waiting to fly in)
SHOW_AT = 56     # they're off screen from ~54; back to their v22 state here

# SH_12 v15, frame 460 = the user's cut point (ref/sh_12_transition-last-frame.jpg
# matches render 0460 with correlation 0.998). Read from sh_12_The_Turn_and_the_Reveal_15.blend.
SH12_FRAME = 460
SH12_CAM = Matrix((
    (0.5505772233009338, -0.26119789481163025, 0.792868435382843, 143.11129760742188),
    (0.834784209728241, 0.17227160930633545, -0.5229319334030151, -96.91742706298828),
    (0.0, 0.9497884511947632, 0.31289270520210266, 45.49352264404297),
    (0.0, 0.0, 0.0, 1.0)))
# frame 462 (if the cut moves to SH_12's last frame):
# ((0.5502339005470276, -0.2613770663738251, 0.7930477261543274, 115.34870910644531),
#  (0.8350105881690979, 0.17223556339740753, -0.5225822925567627, -77.84125518798828),
#  (0.0, 0.9497457146644592, 0.3130224645137787, 33.806373596191406), (0, 0, 0, 1))
SH12_LENS = 50.0
SH12_FSTOP = 0.05
SH12_PENTET = Vector((99.0999984741211, -67.69999694824219, 26.833730697631836))  # Unit_Anim
SH12_FOCUS = Vector((101.67, -67.626, 27.404))   # TrackTo (focus object), 458-462
SH15_PENTET = Vector((0.0, 0.0, 0.0))            # hero cell is at (2.6, 0, 0) in both layouts

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FORCE = "--force" in argv
DRY = "--dry" in argv
paths = [a for a in argv if not a.startswith("--")]
out_path = paths[0] if paths else os.path.join(HERE, OUT)
if os.path.abspath(out_path) == os.path.abspath(os.path.join(HERE, SRC)):
    raise SystemExit("refusing to overwrite v22")
if os.path.exists(out_path) and not FORCE and not DRY:
    raise SystemExit(f"{out_path} exists; pass --force to rebuild (it would lose hand edits)")

scene = bpy.context.scene
arm = bpy.data.objects["Armature"]
cam = bpy.data.objects["Camera.001"]
camdata = cam.data
PB = arm.pose.bones

def action_fcurves(idblock):
    a = idblock.animation_data.action
    try:
        return list(a.fcurves)
    except Exception:
        return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]

def fcurve(idblock, path, index):
    for fc in action_fcurves(idblock):
        if fc.data_path == path and fc.array_index == index:
            return fc
    return None

# ---- forward kinematics of the rig (independent of the depsgraph) -----------
def bone_basis(pb, loc, rot):
    if pb.rotation_mode == 'QUATERNION':
        R = Quaternion(rot).to_matrix().to_4x4()
    else:
        R = Euler(rot, pb.rotation_mode).to_matrix().to_4x4()
    return Matrix.Translation(Vector(loc)) @ R

def cam_world(params):
    """params: dict bone -> (loc, rot)."""
    mats = {}
    for name in ("PIVOT", "CAM_offset", "CAM"):
        pb = PB[name]; b = pb.bone
        loc, rot = params[name]
        basis = bone_basis(pb, loc, rot)
        if b.parent:
            M = mats[b.parent.name] @ (b.parent.matrix_local.inverted() @ b.matrix_local) @ basis
        else:
            M = b.matrix_local @ basis
        mats[name] = M
    tail = Matrix.Translation((0, PB["CAM"].bone.length, 0))
    return arm.matrix_world @ mats["CAM"] @ tail @ cam.matrix_parent_inverse @ cam.matrix_basis

def current_params():
    return {n: (tuple(PB[n].location), tuple(PB[n].rotation_quaternion if PB[n].rotation_mode == 'QUATERNION' else PB[n].rotation_euler)) for n in ("PIVOT", "CAM_offset", "CAM")}

# check the FK against Blender's own evaluation
for f in (F0, 60, FA, 300):
    scene.frame_set(f)
    err = max(abs(a - b) for ra, rb in zip(cam_world(current_params()), cam.matrix_world) for a, b in zip(ra, rb))
    print(f"FK check frame {f}: max diff {err:.2e}")
    assert err < 1e-4, "rig FK doesn't match Blender"

# ---- target pose -------------------------------------------------------------
shift = Matrix.Translation(SH15_PENTET - SH12_PENTET)
target = shift @ SH12_CAM
focus15 = SH12_FOCUS - SH12_PENTET + SH15_PENTET
print("target cam location", tuple(round(v, 4) for v in target.translation),
      "euler", tuple(round(v, 4) for v in target.to_euler()))

scene.frame_set(F0)
base = current_params()

def params_from(x):
    rx, ry, ox, oz, cy = x
    p = dict(base)
    p["PIVOT"] = (base["PIVOT"][0], (rx, ry, base["PIVOT"][1][2]))
    p["CAM_offset"] = ((ox, base["CAM_offset"][0][1], oz), base["CAM_offset"][1])
    p["CAM"] = ((base["CAM"][0][0], cy, base["CAM"][0][2]), base["CAM"][1])
    return p

def residual(x):
    M = cam_world(params_from(x))
    r = list(M.translation - target.translation)
    # orientation: compare the view (-Z) and up (Y) axes, scaled to be comparable to units
    for ax in (2, 1):
        a = M.to_3x3().col[ax]; b = target.to_3x3().col[ax]
        r += [10.0 * (a[i] - b[i]) for i in range(3)]
    return r

x = [base["PIVOT"][1][0], base["PIVOT"][1][1], base["CAM_offset"][0][0], base["CAM_offset"][0][2], base["CAM"][0][1]]
for it in range(40):
    r0 = residual(x)
    J = []
    for j in range(len(x)):
        xp = list(x); xp[j] += 1e-5
        rp = residual(xp)
        J.append([(a - b) / 1e-5 for a, b in zip(rp, r0)])
    # normal equations (5x5)
    n = len(x)
    JTJ = [[sum(J[i][k] * J[j][k] for k in range(len(r0))) for j in range(n)] for i in range(n)]
    JTr = [sum(J[i][k] * r0[k] for k in range(len(r0))) for i in range(n)]
    dx = list(Matrix(JTJ).inverted() @ Vector(JTr)) if n <= 4 else None
    if dx is None:
        # mathutils only inverts up to 4x4: solve 5x5 with Gaussian elimination
        A = [row[:] + [JTr[i]] for i, row in enumerate(JTJ)]
        for c in range(n):
            p = max(range(c, n), key=lambda r: abs(A[r][c])); A[c], A[p] = A[p], A[c]
            for r in range(n):
                if r != c:
                    fct = A[r][c] / A[c][c]
                    A[r] = [a - fct * b for a, b in zip(A[r], A[c])]
        dx = [A[i][n] / A[i][i] for i in range(n)]
    x = [a - b for a, b in zip(x, dx)]
    if max(abs(d) for d in dx) < 1e-9:
        break
res = residual(x)
M = cam_world(params_from(x))
print("solve: PIVOT rot x %.5f y %.5f | CAM_offset x %.5f z %.5f | CAM y %.5f" % tuple(x))
print("  position error %.2e, axis error %.2e" % (max(abs(v) for v in res[:3]), max(abs(v) for v in res[3:]) / 10))
print("  solved cam euler", tuple(round(v, 4) for v in M.to_euler()), "target", tuple(round(v, 4) for v in target.to_euler()))
RX, RY, OX, OZ, CY = x

if DRY:
    raise SystemExit(0)

# ---- record v22 camera for frames >= FA (to prove they don't change) -------
CHECK = list(range(FA, 140)) + list(range(140, scene.frame_end + 1, 7))
before = {}
for f in CHECK:
    scene.frame_set(f)
    before[f] = (cam.matrix_world.copy(), camdata.lens, camdata.dof.use_dof)

curve_before = {(fc.data_path, fc.array_index): [fc.evaluate(f) for f in range(FA, scene.frame_end + 1)] for fc in action_fcurves(arm)}

# ---- curve editing helpers -------------------------------------------------
def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def split_at(fc, frame):
    """Insert a key at `frame` without changing the curve's shape (de Casteljau)."""
    kps = fc.keyframe_points
    for k in kps:
        if abs(k.co[0] - frame) < 1e-6:
            k.handle_left_type = k.handle_right_type = 'FREE'
            return k
    prev = max((k for k in kps if k.co[0] < frame), key=lambda k: k.co[0], default=None)
    nxt = min((k for k in kps if k.co[0] > frame), key=lambda k: k.co[0], default=None)
    v = fc.evaluate(frame)
    if prev is None or nxt is None or prev.interpolation != 'BEZIER':
        k = kps.insert(frame, v, options={'FAST'})
        k.interpolation = prev.interpolation if prev else 'BEZIER'
        return k
    P0, P1, P2, P3 = tuple(prev.co), tuple(prev.handle_right), tuple(nxt.handle_left), tuple(nxt.co)
    lo, hi = 0.0, 1.0
    for _ in range(80):
        t = (lo + hi) / 2
        a = lerp(P0, P1, t); b = lerp(P1, P2, t); c = lerp(P2, P3, t)
        d = lerp(a, b, t); e = lerp(b, c, t); p = lerp(d, e, t)
        if p[0] < frame: lo = t
        else: hi = t
    f_prev, f_next = prev.co[0], nxt.co[0]
    # remember every other key's handles: inserting may recalculate neighbours
    # and reallocates the key array (old references go stale)
    saved = {round(k.co[0], 4): (tuple(k.handle_left), tuple(k.handle_right), k.handle_left_type, k.handle_right_type)
             for k in kps}
    kps.insert(frame, p[1], options={'FAST'})
    by_frame = lambda fr: [k for k in fc.keyframe_points if abs(k.co[0] - fr) < 1e-6][0]
    for kk in fc.keyframe_points:
        kk.handle_left_type = kk.handle_right_type = 'FREE'
        sv = saved.get(round(kk.co[0], 4))
        if sv:
            kk.handle_left, kk.handle_right = sv[0], sv[1]
    by_frame(f_prev).handle_right = a
    by_frame(f_next).handle_left = c
    k = by_frame(frame)
    k.interpolation = 'BEZIER'
    k.co = p
    k.handle_left = d
    k.handle_right = e
    return k

def ensure_fc(idblock, path, index=0):
    if idblock.animation_data is None:
        idblock.animation_data_create()
    if idblock.animation_data.action is None:
        idblock.animation_data.action = bpy.data.actions.new(idblock.name + "Action")
    fc = fcurve(idblock, path, index)
    if fc is None:
        idblock.keyframe_insert(path, frame=F0)
        fc = fcurve(idblock, path, index)
    return fc

def ease(f):
    """0 at F0 -> 1 at FA. Fast start (SH_12 is mid-move), zero speed at FA."""
    n = (f - F0) / (FA - F0)
    return 1 - (1 - n) ** EASE_POWER

def bake(fc, values):
    """values: {frame: value} for F0..FA-1. Keeps the curve from FA on untouched."""
    split_at(fc, FA)
    for k in [k for k in fc.keyframe_points if F0 <= k.co[0] < FA]:
        fc.keyframe_points.remove(k)
    for f, v in values.items():
        fc.keyframe_points.insert(f, v, options={'FAST'})
    for k in fc.keyframe_points:
        if F0 <= k.co[0] < FA:
            k.interpolation = 'LINEAR'
            k.handle_left_type = k.handle_right_type = 'FREE'
    fc.update()

# ---- rig: every channel follows the same ease ----------------------------------
# distance and lens move in log space, so the apparent zoom (lens / distance)
# changes by the same factor per unit of ease: an even, decelerating push-in.
CAM_HEAD = PB["CAM"].bone.head_local.z      # pivot distance = CAM_HEAD + CAM.location.y
chans = [('pose.bones["PIVOT"].rotation_euler', 0, RX, 'lin'),
         ('pose.bones["PIVOT"].rotation_euler', 1, RY, 'lin'),
         ('pose.bones["CAM_offset"].location', 0, OX, 'lin'),
         ('pose.bones["CAM_offset"].location', 2, OZ, 'lin'),
         ('pose.bones["CAM"].location', 1, CY, 'dist')]
log = []
for path, idx, v0, mode in chans:
    fc = fcurve(arm, path, idx)
    if fc is None:
        raise SystemExit(f"missing curve {path}[{idx}]")
    vA = fc.evaluate(FA)
    vals = {}
    for f in range(F0, FA):
        e = ease(f)
        if mode == 'dist':
            d0, dA = CAM_HEAD + v0, CAM_HEAD + vA
            vals[f] = math.exp(math.log(d0) + (math.log(dA) - math.log(d0)) * e) - CAM_HEAD
        else:
            vals[f] = v0 + (vA - v0) * e
    bake(fc, vals)
    log.append(f"{path}[{idx}]: {v0:.5f} at {F0} -> {vA:.5f} at {FA}")

# ---- lens ------------------------------------------------------------------------
camdata.lens = SH12_LENS
fc = ensure_fc(camdata, "lens")
for k in list(fc.keyframe_points):
    fc.keyframe_points.remove(k)
for f in range(F0, FA + 1):
    v = math.exp(math.log(SH12_LENS) + (math.log(LENS_END) - math.log(SH12_LENS)) * ease(f))
    fc.keyframe_points.insert(f, v, options={'FAST'}).interpolation = 'LINEAR'
fc.update()

# ---- depth of field for the dive ----------------------------------------------
# SH_12 focuses on TrackTo at f/0.05. Blur (circle of confusion) grows with
# lens^2 / (N * distance^2), so N is raised with the push-in to keep the blur at
# SH_12's level, times a fade that reaches zero at DOF_OFF_BY; then DOF is off.
focus = bpy.data.objects.get("SH15_dive_focus") or bpy.data.objects.new("SH15_dive_focus", None)
if focus.name not in scene.collection.objects:
    scene.collection.objects.link(focus)
focus.location = focus15
focus.empty_display_size = 0.2
focus.hide_render = True
camdata.dof.focus_object = focus
fc_n = ensure_fc(camdata, "dof.aperture_fstop")
for k in list(fc_n.keyframe_points):
    fc_n.keyframe_points.remove(k)
scene.frame_set(F0)
d_ref = (cam.matrix_world.translation - focus15).length
for f in range(F0, DOF_OFF_BY + 1):
    scene.frame_set(f)
    d = (cam.matrix_world.translation - focus15).length
    g = (1 - (f - F0) / (DOF_OFF_BY - F0)) ** 2          # remaining blur, eases out
    keep = SH12_FSTOP * (camdata.lens / SH12_LENS) ** 2 * (d_ref / d) ** 2
    n = min(keep / g, 1000.0) if g > 0 else 1000.0
    fc_n.keyframe_points.insert(f, n, options={'FAST'}).interpolation = 'LINEAR'
fc_n.update()
fc = ensure_fc(camdata, "dof.use_dof")
for k in list(fc.keyframe_points):
    fc.keyframe_points.remove(k)
for f, v in ((F0, 1.0), (DOF_OFF_BY + 1, 0.0)):
    fc.keyframe_points.insert(f, v, options={'FAST'}).interpolation = 'CONSTANT'
fc.update()

# ---- objects only the wider start of the dive sees ------------------------------
# v22's close framing at 50 never showed them; from SH_12's distance they would
# (a dark card panel behind the cells, the tweezer beam waiting for the atom).
# Hidden from render for F0..SHOW_AT-1, then back to exactly their v22 state.
for name in HIDE_EARLY:
    ob = bpy.data.objects[name]
    scene.frame_set(SHOW_AT)
    restore = float(ob.hide_render)
    fc = ensure_fc(ob, "hide_render")
    for f, v in ((F0, 1.0), (SHOW_AT, restore)):
        fc.keyframe_points.insert(f, v, options={'FAST'})
    for k in fc.keyframe_points:
        k.interpolation = 'CONSTANT'
    fc.update()
    log.append(f"{name}: hide_render on {F0}-{SHOW_AT - 1}, then {bool(restore)} (keys {[(k.co[0], k.co[1]) for k in fc.keyframe_points]})")

# ---- verify ---------------------------------------------------------------------
scene.frame_set(F0)
M = cam.matrix_world
pe = (M.translation - target.translation).length
ae = math.degrees(max(M.to_3x3().col[i].angle(target.to_3x3().col[i]) for i in range(3)))
print(f"frame {F0}: position error {pe:.2e}, angle error {ae:.4f} deg, lens {camdata.lens:.3f}, fstop {camdata.dof.aperture_fstop:.3f}, dof {camdata.dof.use_dof}")
worst = 0.0
for f in CHECK:
    scene.frame_set(f)
    Mb, lb, db = before[f]
    d = max(abs(a - b) for ra, rb in zip(cam.matrix_world, Mb) for a, b in zip(ra, rb))
    worst = max(worst, d, abs(camdata.lens - lb))
    if db != camdata.dof.use_dof:
        raise SystemExit(f"dof changed at {f}")
for fc in action_fcurves(arm):
    old = curve_before[(fc.data_path, fc.array_index)]
    dd = [abs(fc.evaluate(FA + i) - v) for i, v in enumerate(old)]
    if max(dd) > 1e-6:
        i = dd.index(max(dd))
        print(f"  CURVE CHANGED {fc.data_path}[{fc.array_index}] max {max(dd):.3e} at frame {FA + i}", [(round(k.co[0],1), k.handle_left_type, k.handle_right_type, tuple(round(v,3) for v in k.handle_left), tuple(round(v,3) for v in k.handle_right)) for k in fc.keyframe_points][:6])
print(f"frames >= {FA}: worst camera change vs v22 {worst:.2e}")
assert worst < 1e-4

pivot = arm.matrix_world @ PB["PIVOT"].head
prev = None
print("frame  dist  lens  size(x F0)  step  fstop")
for f in range(F0, FA + 3):
    scene.frame_set(f)
    dist = (cam.matrix_world.translation - focus.matrix_world.translation).length
    size = camdata.lens / dist
    s0 = size if f == F0 else s0
    print(f"{f:4d} {dist:7.3f} {camdata.lens:6.2f} {size / s0:7.3f} {'' if prev is None else f'{size / prev:6.3f}'} {camdata.dof.aperture_fstop if camdata.dof.use_dof else 0:8.3f}")
    prev = size
for line in log:
    print(line)

# SH_12's motion into its last frame, for reference
print("SH_12 apparent size steps: 459->460 ~1.2, 460->461 1.41, 461->462 2.11")

scene.frame_set(F0)
bpy.ops.wm.save_as_mainfile(filepath=out_path, copy=False)
print("saved", out_path)
