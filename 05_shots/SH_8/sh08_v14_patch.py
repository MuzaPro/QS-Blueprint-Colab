"""SH_8 v14 patch: calmer photons and a wipe chip that floats in from the depth of the card.

  blender -b --factory-startup SH_8_Why_Neither_Platform_Gets_There_Alone_13.blend --python sh08_v14_patch.py -- [out.blend] [knob=value ...]

Opens v13 (never re-run over a hand-edited v14) and saves v14. Two steps:

1. photons (user, Nov 29: "moving way too fast", "blasting the viewers' eyes", "very dominant";
   "a very subtle aspect of the shot"):
   - slow, constant speed: the 'movement progression' input of both photon modifiers becomes a linear
     ramp of PHOTON_RATE curve-lengths per frame (v13 peaked at 0.10 / 0.17: 165-370 px per frame)
   - fewer: each photon is kept with probability PHOTON_KEEP (random but fixed per photon), on top of
     v13's spacing and jitter
   - photons are now removed by their actual (jittered) position, so they enter at a guide's start and
     leave at its end instead of piling up on the end points
   - dimmer: emission and size multipliers (v13: x3.5 and x1.5 of v12)
2. wipe (user, Nov 29: the chip "comes out of nowhere"; it should float in "from inside the screen",
   from a depth where "it almost intersects the logical card but doesn't", then gently cover the screen):
   - it enters from the right side of the frame around 380 (user: "around frame 380 or 390 at the
     latest") at the card's depth and follows one gentle arc toward the camera: through the user's pose
     (ref/distant_placement.jpg; location and quaternion below) just in front of the card at WIPE_K1,
     then into the lens, ending in exactly v13's pose at 424 (= SH_9 v06 frame 275, unchanged)
   - focus follows the chip; the reflection backdrop shows from the chip's first frame
"""
import bpy, json, math, os, sys
from mathutils import Vector, Matrix, Quaternion

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(bpy.data.filepath)
OUT = next((a for a in ARGS if a.endswith('.blend')),
           os.path.join(HERE, 'SH_8_Why_Neither_Platform_Gets_There_Alone_14.blend'))


def knob(name, default, cast=float):
    for a in ARGS:
        if a.startswith(name + '='):
            return cast(a.split('=', 1)[1])
    return default


# ---------------------------------------------------------------- 1. photons
PHOTON_RATE = knob('rate', 0.0058)     # curve lengths per frame (guides ~2.6 m: ~0.015 m/frame, ~15 px/frame)
PHOTON_KEEP = knob('keep', 0.15)       # fraction of photons kept
PHOTON_EMIT_MULT = knob('emit', 1.75)  # x v12's ICO PHOTON emission (v13: 3.5)
PHOTON_SCALE_MULT = knob('pscale', 1.25)  # x v12's photon size (v13: 1.5)
RIM_START = 214                        # first rim photons enter their guides (v13: 220), after the fast draw-on
MID_END_PROG = 1.15                    # middle guides stay full of photons the whole shot
PHOTON_SPACING = 0.16                  # unchanged from v13 (spacing between photon slots, curve lengths)
PHOTON_JITTER = 0.09                   # unchanged from v13
F_FIRST, F_LAST = 188, 424

# ---------------------------------------------------------------- 2. wipe
CUT = 424
REF_LOC = Vector((15.13, 83.549, 1.4613))                     # the user's placement (screen grab, Nov 29)
REF_QUAT = Quaternion((0.872, 0.481, -0.091, 0.030)).normalized()
WIPE_K0 = int(knob('k0', 366))         # chip starts just off the right edge; first in view at 380
WIPE_K1 = int(knob('k1', 398))         # passes through the user's pose, in front of the card
K0_OFFSET = Vector((knob('k0x', 2.4), knob('k0y', -0.15), knob('k0z', 0.05)))  # world, from the user's pose
K0_YAW = math.radians(knob('k0yaw', -10.0))   # about world Z: turned a little toward the camera as it enters
V0_SCALE = knob('v0', 1.0)             # entry speed, fraction of the first chord's average speed
V1_SCALE = knob('v1', 1.4)             # speed through the user's pose (1.4: same 0.075 m/frame glide as the entry)
FOCUS_BLEND = (377, 395)               # focus moves from the card to the chip
CARD_MARGIN = 0.03                     # minimum distance to the logic card (m)
HERO_TOP_Z = 0.789


def fcurves_of(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
        return out


def remove_fcurves(action, pred):
    try:
        for fc in [f for f in action.fcurves if pred(f)]:
            action.fcurves.remove(fc)
        return
    except AttributeError:
        pass
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in [f for f in cb.fcurves if pred(f)]:
                    cb.fcurves.remove(fc)


def cam_matrix(cam):
    loc, rot, _ = cam.matrix_world.decompose()
    return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()


# ======================================================================
# 1. photons
# ======================================================================
def photon_nodes(gname):
    """Delete photons by their jittered factor (stored as qs_f) and drop a random share of them."""
    ng = bpy.data.node_groups[gname]
    if 'QS_StoreFactor' in ng.nodes:
        ng.nodes['QS_Drop'].inputs['Probability'].default_value = 1.0 - PHOTON_KEEP
        return
    sna3, iop, grp = ng.nodes['Store Named Attribute.003'], ng.nodes['Instance on Points'], ng.nodes['Group']
    st = ng.nodes.new('GeometryNodeStoreNamedAttribute')
    st.name = st.label = 'QS_StoreFactor'
    st.data_type, st.domain = 'FLOAT', 'POINT'
    st.inputs['Name'].default_value = 'qs_f'
    st.location = (sna3.location.x + 180, sna3.location.y - 160)
    ng.links.new(sna3.outputs['Geometry'], st.inputs['Geometry'])
    ng.links.new(grp.outputs['Value'], st.inputs['Value'])
    ng.links.new(st.outputs['Geometry'], iop.inputs['Points'])
    # the delete compares read 'progression' (the un-jittered slot): switch them to the real factor
    ng.nodes['Named Attribute.003'].inputs['Name'].default_value = 'qs_f'
    # random drop, fixed per photon (instance index before the delete is curve * count + slot)
    bm, dl = ng.nodes['Boolean Math'], ng.nodes['Delete Geometry']
    rnd = ng.nodes.new('FunctionNodeRandomValue')
    rnd.name = rnd.label = 'QS_Drop'
    rnd.data_type = 'BOOLEAN'
    rnd.inputs['Probability'].default_value = 1.0 - PHOTON_KEEP
    rnd.inputs['Seed'].default_value = 8
    rnd.location = (bm.location.x, bm.location.y - 200)
    idx = ng.nodes.new('GeometryNodeInputIndex')
    idx.name = 'QS_DropIndex'
    idx.location = (rnd.location.x - 180, rnd.location.y)
    ng.links.new(idx.outputs['Index'], rnd.inputs['ID'])
    orr = ng.nodes.new('FunctionNodeBooleanMath')
    orr.name = orr.label = 'QS_DropOr'
    orr.operation = 'OR'
    orr.location = (bm.location.x + 160, bm.location.y - 100)
    ng.links.new(bm.outputs['Boolean'], orr.inputs[0])
    rb = next((so for so in rnd.outputs if so.type == "BOOLEAN"), rnd.outputs[0])
    ng.links.new(rb, orr.inputs[1])
    ng.links.new(orr.outputs['Boolean'], dl.inputs['Selection'])


def set_linear_progression(o, p_first, p_last):
    ad = o.animation_data
    remove_fcurves(ad.action, lambda f: 'Socket_6' in f.data_path)
    inp = o.modifiers['GeometryNodes.001'].properties.inputs
    for f, v in ((F_FIRST, p_first), (F_LAST, p_last)):
        inp.Socket_6.value = v
        o.keyframe_insert('modifiers["GeometryNodes.001"].properties.inputs.Socket_6.value', frame=f)
    for fc in fcurves_of(ad.action):
        if 'Socket_6' in fc.data_path:
            fc.extrapolation = 'LINEAR'
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'


def photons():
    span = PHOTON_RATE * (F_LAST - F_FIRST)
    # rim: increasing progression; slot i sits at prog - i*spacing; first photon enters at RIM_START
    rim = bpy.data.objects['Assamble_waveguides_rim.001']
    p0 = PHOTON_RATE * (F_FIRST - RIM_START)
    p1 = p0 + span
    n_rim = int(math.ceil((p1 + PHOTON_JITTER) / PHOTON_SPACING)) + 3
    set_linear_progression(rim, p0, p1)
    # middle: decreasing progression (as in v12), guides full of photons all shot long
    mid = bpy.data.objects['Assamble_waveguides_middle.001']
    q1 = MID_END_PROG
    q0 = q1 + span
    n_mid = int(math.ceil((q0 + PHOTON_JITTER) / PHOTON_SPACING)) + 3
    set_linear_progression(mid, q0, q1)
    for o, n in ((rim, n_rim), (mid, n_mid)):
        inp = o.modifiers['GeometryNodes.001'].properties.inputs
        inp.Socket_5.value = n
        inp.Socket_7.value = -PHOTON_SPACING
        inp.Socket_18.value = PHOTON_JITTER
    for g in ('Line_Trim.001', 'Line_Trim.002'):
        photon_nodes(g)
    pm = bpy.data.materials['ICO PHOTON']
    base = pm.get('_qs_base_emit', 1000.0)
    pm.node_tree.nodes['Math.001'].inputs[1].default_value = base * PHOTON_EMIT_MULT
    ico = bpy.data.objects['Icosphere']
    ico.scale = [ico.get('_qs_base_scale', 0.08) * PHOTON_SCALE_MULT] * 3
    print(f"[photons] rate {PHOTON_RATE}/frame, keep {PHOTON_KEEP}; rim prog {p0:.3f}->{p1:.3f} count {n_rim}; "
          f"middle prog {q0:.3f}->{q1:.3f} count {n_mid}; emission x{PHOTON_EMIT_MULT}, size x{PHOTON_SCALE_MULT}")


def photon_stats(frames=(200, 260, 330, 400)):
    """Photons on screen and their screen speed (px/frame at FHD)."""
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils.kdtree import KDTree
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']

    def grab():
        dg = bpy.context.evaluated_depsgraph_get()
        return [i.matrix_world.translation.copy() for i in dg.object_instances
                if i.is_instance and i.parent and i.parent.original.name.startswith('Assamble_waveguides_')]

    def px(p):
        v = world_to_camera_view(s, cam, p)
        return Vector((v.x * 1920, v.y * 1080, v.z))
    for f in frames:
        s.frame_set(f, subframe=0.0)
        A = grab()
        s.frame_set(f, subframe=0.5)
        B = grab()
        s.frame_set(f)
        if not A or not B:
            print(f"[photons] f{f}: none")
            continue
        kd = KDTree(len(B))
        for i, v in enumerate(B):
            kd.insert(v, i)
        kd.balance()
        on, sp = 0, []
        for v in A:
            p = px(v)
            if 0 <= p.x <= 1920 and 0 <= p.y <= 1080 and p.z > 0:
                on += 1
                co, _, _ = kd.find(v)
                q = px(co)
                sp.append((q.xy - p.xy).length / 0.5)
        sp.sort()
        med = sp[len(sp) // 2] if sp else 0
        print(f"[photons] f{f}: {len(A)} photons, {on} on screen, median {med:.1f} px/frame")


# ======================================================================
# 2. wipe
# ======================================================================
def qlog(q):
    """log of a unit quaternion as a 3-vector (half the rotation vector)."""
    q = q.normalized()
    v = Vector((q.x, q.y, q.z))
    s = v.length
    if s < 1e-9:
        return Vector((0, 0, 0))
    return v / s * math.atan2(s, q.w)


def qexp(v):
    a = v.length
    if a < 1e-9:
        return Quaternion((1, 0, 0, 0))
    n = v / a
    return Quaternion((math.cos(a), *(n * math.sin(a))))


def squad_ctrl(qm, q, qp):
    qi = q.inverted()
    return q @ qexp(-(qlog(qi @ qp) + qlog(qi @ qm)) / 4)


def squad(q1, q2, a1, a2, t):
    return q1.slerp(q2, t).slerp(a1.slerp(a2, t), 2 * t * (1 - t))


def hermite(p0, p1, m0, m1, t):
    t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0
            + (-2 * t3 + 3 * t2) * p1 + (t3 - t2) * m1)


def handoff_cam(o, cam):
    """v13's end pose in camera space (= SH_9 v06 frame 275)."""
    s = bpy.context.scene
    s.frame_set(CUT)
    return cam_matrix(cam).inverted() @ o.matrix_world


def card_clearance(o, card, frames):
    """Smallest distance between the chip slab and the card rectangle (negative = intersects)."""
    s = bpy.context.scene
    ci = card.matrix_world.inverted()
    hx = card.dimensions.x / 2
    hy = card.dimensions.y / 2
    me = o.data
    lo = Vector([min(v.co[i] for v in me.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in me.vertices) for i in range(3)])
    pts = [Vector((lo.x + (hi.x - lo.x) * a / 12, lo.y + (hi.y - lo.y) * b / 12, z))
           for a in range(13) for b in range(13) for z in (lo.z, hi.z)]
    worst, wf = 9.0, None
    for f in frames:
        s.frame_set(f)
        M = o.matrix_world
        lps = [ci @ (M @ p) for p in pts]
        # card local: x, y in the plane (scaled), z along its normal
        sx, sy = card.scale.x, card.scale.y
        signs = set()
        for lp in lps:
            inside = abs(lp.x * sx) <= hx + 0.02 and abs(lp.y * sy) <= hy + 0.02
            if inside:
                d = lp.z * card.scale.z if card.scale.z else lp.z
                signs.add(d > 0)
                if abs(d) < worst:
                    worst, wf = abs(d), f
        if len(signs) > 1:
            return -1.0, f
    return worst, wf


def wipe():
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']
    o = bpy.data.objects['QS8_Chip_Wipe']
    card = bpy.data.objects['Card_08_A']
    H = handoff_cam(o, cam)
    H_rot = H.to_quaternion()

    K0 = REF_LOC + K0_OFFSET
    q0 = (Quaternion((0, 0, 1), K0_YAW) @ REF_QUAT).normalized()
    q1 = REF_QUAT.copy()

    def end_pose(f):
        s.frame_set(f)
        W = cam_matrix(cam) @ H
        loc, rot, _ = W.decompose()
        return loc, rot

    K2_at_K1, _ = end_pose(WIPE_K1)
    tA, tB = WIPE_K1 - WIPE_K0, CUT - WIPE_K1
    v0 = (REF_LOC - K0) / tA * V0_SCALE
    v1 = (K2_at_K1 - K0) / (CUT - WIPE_K0) * V1_SCALE
    # the user's pose is the deepest point of the arc: there the chip moves parallel to the card
    # (any motion toward the camera at that point means it came from behind the card's plane)
    v1.y *= knob('v1y', 0.0)
    v2 = Vector((0, 0, 0))

    # positions (Hermite through K0, the user's pose, the lens; the lens end moves with the camera)
    ends = {f: end_pose(f) for f in range(WIPE_K0, CUT + 1)}
    pos = {}
    for f in range(WIPE_K0, CUT + 1):
        if f <= WIPE_K1:
            pos[f] = hermite(K0, REF_LOC, v0 * tA, v1 * tA, (f - WIPE_K0) / tA)
        else:
            pos[f] = hermite(REF_LOC, ends[f][0], v1 * tB, v2 * tB, (f - WIPE_K1) / tB)
    pos[CUT] = ends[CUT][0]
    # rotation follows the distance travelled: q0 -> the user's q1 -> the lens q2, eased at each pose
    # (plain slerps: squad's control points tipped the chip further back, through the card)
    arc = {WIPE_K0: 0.0}
    for f in range(WIPE_K0 + 1, CUT + 1):
        arc[f] = arc[f - 1] + (pos[f] - pos[f - 1]).length
    u1 = arc[WIPE_K1] / arc[CUT]
    poses = {}
    for f in range(WIPE_K0, CUT + 1):
        q2 = ends[f][1].copy()
        if q1.dot(q2) < 0:
            q2.negate()
        q0_ = q0 if q0.dot(q1) > 0 else -q0
        u = arc[f] / arc[CUT]
        if u <= u1:
            x = u / u1
            q = q0_.slerp(q1, x * x * (3 - 2 * x))
        else:
            x = (u - u1) / (1 - u1)
            q = q1.slerp(q2, x * x * (3 - 2 * x))
        poses[f] = (pos[f].copy(), q.normalized())
    poses[CUT] = (ends[CUT][0].copy(), ends[CUT][1].copy())
    prev = None
    for f in sorted(poses):                    # same quaternion hemisphere frame to frame (motion blur)
        p, q = poses[f]
        if prev is not None and q.dot(prev) < 0:
            q.negate()
        prev = q
    # replace v13's keys (and the old floating noise); hidden until its first frame, off the right edge
    ad = o.animation_data
    remove_fcurves(ad.action, lambda f: f.data_path in ('location', 'rotation_quaternion', 'rotation_euler',
                                                         'hide_render', 'hide_viewport'))
    o.rotation_mode = 'QUATERNION'
    o.location, o.rotation_quaternion = poses[WIPE_K0]
    o.keyframe_insert('location', frame=F_FIRST)
    o.keyframe_insert('rotation_quaternion', frame=F_FIRST)
    for f, (p, q) in poses.items():
        o.location, o.rotation_quaternion = p, q
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_quaternion', frame=f)
    for fc in fcurves_of(ad.action):
        if fc.data_path in ('location', 'rotation_quaternion'):
            fc.modifiers.clear() if hasattr(fc.modifiers, 'clear') else [fc.modifiers.remove(m) for m in list(fc.modifiers)]
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
    for attr in ('hide_render', 'hide_viewport'):
        setattr(o, attr, True)
        o.keyframe_insert(attr, frame=WIPE_K0 - 1)
        setattr(o, attr, False)
        o.keyframe_insert(attr, frame=WIPE_K0)
    # backdrop (reflections only, light-linked to the chip) from the chip's first frame
    bd = bpy.data.objects['QS8_Wipe_Backdrop']
    if bd.animation_data:
        bd.animation_data_clear()
    bd.hide_render = True
    bd.keyframe_insert('hide_render', frame=WIPE_K0 - 1)
    bd.hide_render = False
    bd.keyframe_insert('hide_render', frame=WIPE_K0)
    # focus: from the card to the chip, then with the chip into the lens
    rig = bpy.data.objects['Dolly_Rig']
    pb = rig.pose.bones['Camera']
    s.frame_set(FOCUS_BLEND[0])
    base = pb['focus_distance']
    fc_focus = next((fc for fc in fcurves_of(rig.animation_data.action) if 'focus_distance' in fc.data_path), None)
    if fc_focus:
        while True:                     # remove one at a time: references go stale after a removal
            ks = [k for k in fc_focus.keyframe_points if k.co[0] >= FOCUS_BLEND[0]]
            if not ks:
                break
            fc_focus.keyframe_points.remove(ks[-1])
    pb['focus_distance'] = base
    pb.keyframe_insert('["focus_distance"]', frame=FOCUS_BLEND[0])
    for f in range(FOCUS_BLEND[0] + 1, CUT + 1):
        s.frame_set(f)
        depth = -(cam_matrix(cam).inverted() @ o.matrix_world.translation).z
        w = min(1.0, max(0.0, (f - FOCUS_BLEND[0]) / (FOCUS_BLEND[1] - FOCUS_BLEND[0])))
        w = w * w * (3 - 2 * w)
        pb['focus_distance'] = base * (1 - w) + depth * w
        pb.keyframe_insert('["focus_distance"]', frame=f)
    print(f"[wipe] chip {WIPE_K0}-{CUT}: from user's pose + {tuple(round(c, 2) for c in K0_OFFSET)} "
          f"(yaw {math.degrees(K0_YAW):.0f} deg) -> user's pose at {WIPE_K1} -> lens at {CUT}; focus {base:.2f} -> chip")

    # checks
    s.frame_set(CUT)
    Hn = cam_matrix(cam).inverted() @ o.matrix_world
    err = max(abs(a - b) for ra, rb in zip(Hn, H) for a, b in zip(ra, rb))
    print(f"[wipe] end pose vs v13 (camera space): max matrix difference {err:.2e}")
    s.frame_set(WIPE_K1)
    print(f"[wipe] at {WIPE_K1}: location error vs user's pose {(o.matrix_world.translation - REF_LOC).length:.2e} m")
    gap, gf = card_clearance(o, card, range(WIPE_K0, CUT + 1))
    print(f"[wipe] closest approach to the card: {gap:.3f} m at frame {gf}" + ("  <-- INTERSECTS" if gap < CARD_MARGIN else ""))
    hero = bpy.data.objects['Chip-Tile1']
    hb = [hero.matrix_world @ Vector(c) for c in hero.bound_box]
    hx = (min(v.x for v in hb), max(v.x for v in hb))
    hy = (min(v.y for v in hb), max(v.y for v in hb))
    low = 9.0
    for f in range(WIPE_K0, CUT + 1):
        s.frame_set(f)
        for c in o.bound_box:
            wv = o.matrix_world @ Vector(c)
            if hx[0] <= wv.x <= hx[1] and hy[0] <= wv.y <= hy[1]:
                low = min(low, wv.z - HERO_TOP_Z)
    print(f"[wipe] lowest point above the hero tile: {low:.3f} m")
    from bpy_extras.object_utils import world_to_camera_view
    first_in = None
    for f in range(WIPE_K0, CUT + 1):
        s.frame_set(f)
        for c in o.bound_box:
            v = world_to_camera_view(s, cam, o.matrix_world @ Vector(c))
            if v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1:
                first_in = f
                break
        if first_in:
            break
    print(f"[wipe] first frame the chip is in view: {first_in}")
    sp = []
    for f in range(WIPE_K0, CUT + 1):
        s.frame_set(f)
        a = o.matrix_world.translation.copy()
        s.frame_set(f + 1 if f < CUT else f)
        sp.append((f, (o.matrix_world.translation - a).length))
    print("[wipe] speed m/frame:", " ".join(f"{f}:{v:.3f}" for f, v in sp[::3]))


if __name__ == '__main__':
    steps = next((a.split('=', 1)[1].split(',') for a in ARGS if a.startswith('steps=')), ['photons', 'wipe'])
    if 'photons' in steps:
        photons()
        photon_stats()
    if 'wipe' in steps:
        wipe()
    bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
    print("[sh08_v14] saved", OUT)
