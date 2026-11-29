"""SH_8 v15 patch: the wipe chip arrives from deep left, around the logic card's left edge.

  blender -b --factory-startup SH_8_Why_Neither_Platform_Gets_There_Alone_14.blend --python sh08_v15_patch.py -- [out.blend] [knob=value ...]

Opens v14 (never re-run over a hand-edited v15) and saves v15. Only the wipe changes; v14's photons
stay. Reuses helpers from sh08_v14_patch.py (same folder).

User, Nov 29 (after v14): the entrance was still too sudden and sharp: give it another half second and
a deeper arc. The transition must not rely on motion blur (it's like a Texas switch of the scene behind
the chip). v14's chip also hid the logic card's conclusion (the cyan cluster at the right end of the
funnel, settled by ~374) from frame 385. Chosen option A: from deep left, around the card's left edge.

Geometry found while building it: the card's left edge is only ~15 % in from the frame's left edge
and the floating die BG.001 lies at floor height 4-6 m deep on the left. A path from deep left that
rounds the card's edge keeps the chip mostly outside the frame (a strip of it creeping along the edge,
shrinking as it nears), so v15 instead enters from the left just in front of the card's left end,
glides along the card's angled face (~0.12 m in front, drifting slightly deeper as the card recedes)
over its input side, then arcs forward into the lens. The conclusion on the right is covered last.
The end pose at 424 is v13/v14's exactly (= SH_9 v06 frame 275).
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(bpy.data.filepath)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import sh08_v14_patch as v14   # helpers only (its main block doesn't run on import)

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = next((a for a in ARGS if a.endswith('.blend')),
           os.path.join(HERE, 'SH_8_Why_Neither_Platform_Gets_There_Alone_15.blend'))


def knob(name, default, cast=float):
    for a in ARGS:
        if a.startswith(name + '='):
            return cast(a.split('=', 1)[1])
    return default


CUT = 424
F_FIRST = 188
REF_FRAME = 396                         # the start and passing points are placed in this frame's camera space
# waypoints in camera space (x right, y up, z toward the viewer; the card stands ~2.6-3.3 m away,
# its left end at x -0.68; the floating die BG.001 lies at floor height 4.1-6 m deep on the left)
def _wp(tag, f, x, y, z, lean):
    return (int(knob(tag + 'f', f)), Vector((knob(tag + 'x', x), knob(tag + 'y', y), knob(tag + 'z', z))),
            math.radians(knob(tag + 'lean', lean)))


WAYPOINTS = [
    _wp('w0', 362, -1.45, 0.50, -2.15, 45.0),   # just off the left edge, in front of the card's left end (in view from 365)
    _wp('wm', 386, -0.85, 0.50, -2.36, 40.0),   # gliding along the card's angled face, ~0.11 m in front of it
    _wp('w1', 403, -0.40, 0.48, -2.05, 22.0),   # over the card's input side; the conclusion (right) still clear
]
# leans: tipped back like the user's reference pose (~58 deg), so the chip is seen from above at an angle
# (its top passes above the card's top edge); it straightens to face the lens on the way in
FACE = knob('face', 0.55)               # 1 = face turned fully toward the camera at each waypoint, 0 = as at the end
                                        # (fully turned, its right edge swung back into the card)
V0_SCALE = knob('v0', 0.35)             # start speed, fraction of the first chord's average (eases in)
VW_SCALE = knob('vw', 1.0)              # speed through the inner waypoints, fraction of Catmull-Rom
FOCUS_BLEND = (int(knob('fb0', 396)), int(knob('fb1', 408)))   # the card stays sharp while its conclusion shows, then the chip
MARGIN = 0.03
CARD_FOCUS = knob('cardfocus', 2.84)   # the logic card's focus distance (v13/v14)


def cam_pose_quat(H_rot, p_cam, lean, face):
    """Chip orientation in camera space: the end orientation, tipped back by `lean`, then turned so its
    face points at the camera from p_cam."""
    q_lean = Quaternion((1, 0, 0), -lean)
    n_end = (H_rot @ Vector((0, 0, 1))).normalized()
    to_cam = (-p_cam).normalized()
    q_look = n_end.rotation_difference(to_cam)
    q_look = Quaternion((1, 0, 0, 0)).slerp(q_look, face)
    return (q_look @ q_lean @ H_rot).normalized()


def obb_hits(o, others, frames, margin=MARGIN):
    """First frame where a sample point of the chip lies inside another object's (expanded) bounding box."""
    s = bpy.context.scene
    me = o.data
    lo = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
    pts = [Vector((lo.x + (hi.x - lo.x) * a / 10, lo.y + (hi.y - lo.y) * b / 10, z))
           for a in range(11) for b in range(11) for z in (lo.z, hi.z)]
    boxes = []
    for ob in others:
        bb = [Vector(c) for c in ob.bound_box]
        boxes.append((ob, Vector([min(c[i] for c in bb) for i in range(3)]), Vector([max(c[i] for c in bb) for i in range(3)])))
    for f in frames:
        s.frame_set(f)
        M = o.matrix_world
        for ob, blo, bhi in boxes:
            Mi = ob.matrix_world.inverted()
            sc = ob.matrix_world.to_scale()
            m = Vector((margin / sc.x, margin / sc.y, margin / sc.z))
            for p in pts:
                lp = Mi @ (M @ p)
                if all(blo[i] - m[i] <= lp[i] <= bhi[i] + m[i] for i in range(3)):
                    return f, ob.name
    return None, None


def icon_hidden_from(o, frames):
    """First frame the chip covers the card's conclusion icon (video x 0.854, y 0.5)."""
    from bpy_extras.object_utils import world_to_camera_view
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']
    card = bpy.data.objects['Card_08_A']
    xs = [v.co.x for v in card.data.vertices]
    ys = [v.co.y for v in card.data.vertices]
    icon = card.matrix_world @ Vector((min(xs) + 0.854 * (max(xs) - min(xs)), min(ys) + 0.5 * (max(ys) - min(ys)), 0))

    def px(p):
        v = world_to_camera_view(s, cam, p)
        return Vector((v.x * 1920, (1 - v.y) * 1080, v.z))
    for f in frames:
        s.frame_set(f)
        if o.hide_render:
            continue
        ip = px(icon)
        cs = [px(o.matrix_world @ Vector((x, y, 0.02))) for x in (-0.55, 0.55) for y in (-0.55, 0.55)]
        if any(c.z <= 0 for c in cs):
            continue
        c0 = sum((c.xy for c in cs), Vector((0, 0))) / 4
        cs2 = sorted([c.xy for c in cs], key=lambda c: math.atan2(c.y - c0.y, c.x - c0.x))
        sg = None
        inside = True
        for a, b in zip(cs2, cs2[1:] + cs2[:1]):
            cr = (b.x - a.x) * (ip.y - a.y) - (b.y - a.y) * (ip.x - a.x)
            if sg is None:
                sg = cr > 0
            elif (cr > 0) != sg:
                inside = False
                break
        if inside:
            return f
    return None


def wipe_a():
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']
    o = bpy.data.objects['QS8_Chip_Wipe']
    card = bpy.data.objects['Card_08_A']
    H = v14.handoff_cam(o, cam)                  # v14's end pose, camera space
    H_rot = H.to_quaternion()
    s.frame_set(REF_FRAME)
    Cref = v14.cam_matrix(cam)
    Cref_rot = Cref.to_quaternion()
    frames = [w[0] for w in WAYPOINTS] + [CUT]
    K0f = frames[0]

    def end_pose(f):
        s.frame_set(f)
        loc, rot, _ = (v14.cam_matrix(cam) @ H).decompose()
        return loc, rot

    ends = {f: end_pose(f) for f in range(K0f, CUT + 1)}
    pts = [Cref @ w[1] for w in WAYPOINTS] + [ends[CUT][0]]
    quats = [(Cref_rot @ cam_pose_quat(H_rot, w[1], w[2], FACE)).normalized() for w in WAYPOINTS]
    n = len(pts)
    vel = [None] * n
    vel[0] = (pts[1] - pts[0]) / (frames[1] - frames[0]) * V0_SCALE
    for i in range(1, n - 1):
        vel[i] = (pts[i + 1] - pts[i - 1]) / (frames[i + 1] - frames[i - 1]) * VW_SCALE
    vel[-1] = Vector((0, 0, 0))
    pos = {}
    for f in range(K0f, CUT + 1):
        i = max(j for j in range(n - 1) if frames[j] <= f) if f < CUT else n - 2
        dt = frames[i + 1] - frames[i]
        end_pt = ends[f][0] if i + 1 == n - 1 else pts[i + 1]
        pos[f] = v14.hermite(pts[i], end_pt, vel[i] * dt, vel[i + 1] * dt, (f - frames[i]) / dt)
    pos[CUT] = ends[CUT][0]
    arc = {K0f: 0.0}
    for f in range(K0f + 1, CUT + 1):
        arc[f] = arc[f - 1] + (pos[f] - pos[f - 1]).length
    poses = {}
    prev = None
    for f in range(K0f, CUT + 1):
        qs = [q.copy() for q in quats] + [ends[f][1].copy()]
        for j in range(1, len(qs)):
            if qs[j].dot(qs[j - 1]) < 0:
                qs[j].negate()
        i = max(j for j in range(n - 1) if frames[j] <= f) if f < CUT else n - 2
        a0, a1 = arc[frames[i]], arc[frames[i + 1]]
        x = (arc[f] - a0) / (a1 - a0) if a1 > a0 else 1.0
        q = qs[i].slerp(qs[i + 1], x * x * (3 - 2 * x))
        if f == CUT:
            q = qs[-1]
        q = q.normalized()
        if prev is not None and q.dot(prev) < 0:
            q.negate()
        prev = q
        poses[f] = (pos[f].copy(), q)
    A_K0 = K0f

    ad = o.animation_data
    v14.remove_fcurves(ad.action, lambda fc: fc.data_path in ('location', 'rotation_quaternion', 'rotation_euler',
                                                              'hide_render', 'hide_viewport'))
    o.rotation_mode = 'QUATERNION'
    o.location, o.rotation_quaternion = poses[A_K0]
    o.keyframe_insert('location', frame=F_FIRST)
    o.keyframe_insert('rotation_quaternion', frame=F_FIRST)
    for f, (p, q) in poses.items():
        o.location, o.rotation_quaternion = p, q
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_quaternion', frame=f)
    for fc in v14.fcurves_of(ad.action):
        if fc.data_path in ('location', 'rotation_quaternion'):
            for m in list(fc.modifiers):
                fc.modifiers.remove(m)
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    o.hide_render = True
    o.keyframe_insert('hide_render', frame=A_K0 - 1)
    o.hide_render = False
    o.keyframe_insert('hide_render', frame=A_K0)
    o.hide_viewport = False            # v14 keyed viewport visibility too; v15 leaves it visible (easier to edit)

    bd = bpy.data.objects['QS8_Wipe_Backdrop']
    if bd.animation_data:
        bd.animation_data_clear()
    bd.hide_render = True
    bd.keyframe_insert('hide_render', frame=A_K0 - 1)
    bd.hide_render = False
    bd.keyframe_insert('hide_render', frame=A_K0)

    rig = bpy.data.objects['Dolly_Rig']
    pb = rig.pose.bones['Camera']
    fc_focus = next((fc for fc in v14.fcurves_of(rig.animation_data.action) if 'focus_distance' in fc.data_path), None)
    if fc_focus:
        while True:
            ks = [k for k in fc_focus.keyframe_points if k.co[0] >= 377]
            if not ks:
                break
            fc_focus.keyframe_points.remove(ks[-1])
    # the card focus is set explicitly: the original curve has no keys before the transition (v13/v14's
    # keys alone held 2.84), so after clearing them the property would fall back to whatever was stored
    base = CARD_FOCUS
    pb['focus_distance'] = base
    pb.keyframe_insert('["focus_distance"]', frame=FOCUS_BLEND[0])   # constant before: the whole shot sits on the card
    for f in range(FOCUS_BLEND[0] + 1, CUT + 1):
        s.frame_set(f)
        depth = -(v14.cam_matrix(cam).inverted() @ o.matrix_world.translation).z
        w = min(1.0, max(0.0, (f - FOCUS_BLEND[0]) / (FOCUS_BLEND[1] - FOCUS_BLEND[0])))
        w = w * w * (3 - 2 * w)
        pb['focus_distance'] = base * (1 - w) + depth * w
        pb.keyframe_insert('["focus_distance"]', frame=f)

    # ---------------------------------------------------------------- checks
    s.frame_set(CUT)
    Hn = v14.cam_matrix(cam).inverted() @ o.matrix_world
    err = max(abs(a - b) for ra, rb in zip(Hn, H) for a, b in zip(ra, rb))
    print(f"[v15] chip {A_K0}-{CUT}: waypoints " + " -> ".join(f"{w[0]}:{tuple(round(c, 2) for c in w[1])}" for w in WAYPOINTS) + " -> lens")
    print(f"[v15] end pose vs v14 (camera space): max difference {err:.2e}")
    gap, gf = v14.card_clearance(o, card, range(A_K0, CUT + 1))
    fv = []
    for f in (200, 372, 396, 404, 412, 424):
        s.frame_set(f)
        fv.append(f"{f}:{pb['focus_distance']:.2f}")
    print("[v15] focus distance:", " ".join(fv))
    print(f"[v15] closest approach to the card: {gap:.3f} m at frame {gf}" + ("  <-- INTERSECTS" if gap < MARGIN else ""))
    others = [bpy.data.objects[n] for n in ('QS8_Chip_BG.000', 'QS8_Chip_BG.001', 'QS8_Chip_BG.002', 'QS8_Chip_BG.004', 'Chip-Tile1')]
    hf, hn = obb_hits(o, others, range(A_K0, CUT + 1))
    hf0, hn0 = obb_hits(o, others, range(A_K0, CUT + 1), margin=0.0)
    print(f"[v15] within {MARGIN} m of dies/hero tile from: " + (f"frame {hf}, {hn}" if hf else "never")
          + "; touching from: " + (f"frame {hf0}, {hn0}  <-- HITS" if hf0 else "never"))
    from bpy_extras.object_utils import world_to_camera_view
    first_in = None
    vis = []
    for f in range(A_K0, CUT + 1):
        s.frame_set(f)
        xs, ys, zs = [], [], []
        for x in (-0.55, 0.55):
            for y in (-0.55, 0.55):
                v = world_to_camera_view(s, cam, o.matrix_world @ Vector((x, y, 0)))
                xs.append(v.x); ys.append(v.y); zs.append(v.z)
        inview = max(xs) > 0 and min(xs) < 1 and max(ys) > 0 and min(ys) < 1 and min(zs) > 0
        if inview and first_in is None:
            first_in = f
        if f % 4 == 2 or f == CUT:
            p = v14.cam_matrix(cam).inverted() @ o.matrix_world.translation
            vis.append(f"{f}: x {min(xs) * 1920:.0f}..{max(xs) * 1920:.0f} y {(1 - max(ys)) * 1080:.0f}..{(1 - min(ys)) * 1080:.0f}px d {-p.z:.2f}")
    print(f"[v15] first frame in view: {first_in}")
    print(f"[v15] conclusion icon hidden from frame: {icon_hidden_from(o, range(A_K0, CUT + 1))}")
    print("[v15] screen span:", " | ".join(vis))
    sp = []
    for f in range(A_K0, CUT, 3):
        s.frame_set(f)
        a = o.matrix_world.translation.copy()
        pa = world_to_camera_view(s, cam, a)
        s.frame_set(f + 1)
        b = o.matrix_world.translation.copy()
        pb_ = world_to_camera_view(s, cam, b)
        sp.append(f"{f}:{(b - a).length:.3f}m/{math.hypot((pb_.x - pa.x) * 1920, (pb_.y - pa.y) * 1080):.0f}px")
    print("[v15] speed per frame (centre):", " ".join(sp))


if __name__ == '__main__':
    wipe_a()
    bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
    print("[v15] saved", OUT)
