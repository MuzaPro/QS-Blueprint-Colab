"""SH_8 v13 build: lighter waveguides, fewer photons, level camera tail, wafer-look chip tiles
and the wipe-chip transition into SH_9.

Run (background, from this folder):
  blender -b SH_8_Why_Neither_Platform_Gets_There_Alone_12.blend --python sh08_v13_build.py -- [out.blend] [--steps a,b,c]

Opens v12. Never re-run this over a hand-edited v13: it always starts from v12 and overwrites v13.
Steps (in order): lighten, camera, die, hero_tile, tiles, wipe. Tuning knobs are the constants below.
Needs sh09_handoff.json (written by sh09_handoff_dump.py from SH_9) for the wipe step.
"""
import bpy, bmesh, math, sys, os, json, random
from mathutils import Vector, Matrix, Euler, Quaternion

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(bpy.data.filepath)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT = next((a for a in ARGS if a.endswith('.blend')),
           os.path.join(HERE, 'SH_8_Why_Neither_Platform_Gets_There_Alone_13.blend'))
STEPS = ARGS[ARGS.index('--steps') + 1].split(',') if '--steps' in ARGS else None

# ---------------------------------------------------------------- 1. lighter waveguides
PATH_RES = 4             # samples per Bezier segment of the waveguide paths (was 12)
PROFILE_RES = 2          # samples per segment of the waveguide cross-section (was 52 points in total)
RING_RENDER_LEVELS = 1   # subsurf render level of the ring elements (was 2; viewport was already 1)
# photons: spacing along each waveguide (fraction of its length), jitter, glow
PHOTON_SPACING = 0.16    # was 0.015 (about 67 photons per guide); 0.16 = about 6
PHOTON_JITTER = 0.09     # random +/- offset per photon (was 0.003-0.005): irregular, single photons
PHOTON_EMIT_MULT = 3.5   # x the ICO PHOTON emission (1000): isolated photons need more glow each
PHOTON_SCALE_MULT = 1.5  # x the photon instance size (Icosphere 0.08)
def _over(name, cast=float):
    for a in ARGS:
        if a.startswith(name + '='):
            return cast(a.split('=', 1)[1])
    return None


for _a in ARGS:          # quick overrides for tests: spacing=0.1 emit=2 pscale=1.5
    if _a.startswith('spacing='): PHOTON_SPACING = float(_a[8:])
    if _a.startswith('emit='): PHOTON_EMIT_MULT = float(_a[5:])
    if _a.startswith('pscale='): PHOTON_SCALE_MULT = float(_a[7:])

# ---------------------------------------------------------------- 2. camera
CAM_HOLD_FROM = 376      # from here the Camera bone stops dollying toward the aim (that dolly tilted the
                         # view down from -14 deg to -47 deg); the rig's drift, crane-down and yaw continue
CAM_KEEP_UNTIL = 460     # other rig keys after this frame (the old top-down ending) are removed

# ---------------------------------------------------------------- 3. chip die
NETWORK_OBJS = ['Assamble_waveguides_rim.001', 'Assamble_waveguides_middle.001',
                'Connector.003', 'Connector.004', 'Connector.005']
NETWORK_FRAME = 424      # waveguides fully drawn
DIE_SIZE = 1.83          # square die (world units); network height is about 1.69
DIE_THICK = 0.07         # same thickness/size ratio as SH_9's chip (3.8 %)
DIE_LEADIN = 0.22        # how much of the straight lead-in waveguides to keep left of the MZI mesh
WIPE_DIE_SIZE = 1.10     # the die that flies into the lens is smaller, same waveguide scale: at full frame
WIPE_DIE_THICK = 0.042   # it sits about 1.1 m from the lens, clear of the hero chip below
DIE_PATH_RES = 3         # the die's frozen copy of the network is built lighter than the hero
DIE_PROFILE_RES = 1
SI_COLOR = (0.110, 0.120, 0.150)        # linear Rec.709 (this file's working space); silicon is a fair mirror
TF_RANGE = (130.0, 330.0)              # thin-film (oxide) thickness range in nm: gold / violet / blue shifts
DIFF_WEIGHT = 0.45                     # strength of the rainbow "diffraction" lobes
DIFF_OFFSETS = (0.07, 0.10, 0.13)      # normal tilt per colour lobe (B, G, R): rainbow fringes

# ---------------------------------------------------------------- 4. transition
CUT = 424                # last frame of SH_8; the edit cuts to SH_9 frame 275 here
SH9_MATCH_FRAME = 275


def step_enabled(name):
    return STEPS is None or name in STEPS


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


def remove_fcurves(action, data_path):
    try:
        for fc in [f for f in action.fcurves if f.data_path == data_path]:
            action.fcurves.remove(fc)
        return
    except AttributeError:
        pass
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in [f for f in cb.fcurves if f.data_path == data_path]:
                    cb.fcurves.remove(fc)


def get_coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c


# ======================================================================
# 1. Lighten: tube resolution, ring subdivision, photon count
# ======================================================================
def lighten():
    for gname in ('Line_Trim.001', 'Line_Trim.002'):
        ng = bpy.data.node_groups[gname]
        if 'QS_PathRes' in ng.nodes:
            continue
        fil, trim = ng.nodes['Fillet Curve'], ng.nodes['Trim Curve']
        ssr = ng.nodes.new('GeometryNodeSetSplineResolution')
        ssr.name = ssr.label = 'QS_PathRes'
        ssr.location = (fil.location.x + 120, fil.location.y - 180)
        ssr.inputs['Resolution'].default_value = PATH_RES
        ng.links.new(fil.outputs['Curve'], ssr.inputs['Geometry'])
        ng.links.new(ssr.outputs['Geometry'], trim.inputs['Curve'])
        # cross-section: the profile is a filleted Bezier rectangle; lower its resolution too
        oi, c2m = ng.nodes['Object Info'], ng.nodes['Curve to Mesh']
        psr = ng.nodes.new('GeometryNodeSetSplineResolution')
        psr.name = psr.label = 'QS_ProfileRes'
        psr.location = (oi.location.x + 160, oi.location.y - 120)
        psr.inputs['Resolution'].default_value = PROFILE_RES
        ng.links.new(oi.outputs['Geometry'], psr.inputs['Geometry'])
        ng.links.new(psr.outputs['Geometry'], c2m.inputs['Profile Curve'])
    for m in bpy.data.objects['Cylinder'].modifiers:
        if m.type == 'SUBSURF':
            m.render_levels = RING_RENDER_LEVELS
    for oname in ('Assamble_waveguides_rim.001', 'Assamble_waveguides_middle.001'):
        o = bpy.data.objects[oname]
        inp = o.modifiers['GeometryNodes.001'].properties.inputs
        prog_max = abs(inp.Socket_6.value)
        if o.animation_data and o.animation_data.action:
            for fc in fcurves_of(o.animation_data.action):
                if 'Socket_6' in fc.data_path:
                    prog_max = max(abs(k.co[1]) for k in fc.keyframe_points)
        count = int(math.ceil((prog_max + 1.0 + 2 * PHOTON_JITTER) / PHOTON_SPACING)) + 4
        inp.Socket_7.value = -PHOTON_SPACING
        inp.Socket_5.value = count
        inp.Socket_18.value = PHOTON_JITTER
        print(f"[lighten] {oname}: spacing {PHOTON_SPACING}, count {count} (progression up to {prog_max:.1f})")
    pm = bpy.data.materials['ICO PHOTON']
    mul = pm.node_tree.nodes['Math.001']
    if '_qs_base_emit' not in pm:
        pm['_qs_base_emit'] = mul.inputs[1].default_value
    mul.inputs[1].default_value = pm['_qs_base_emit'] * PHOTON_EMIT_MULT
    ico = bpy.data.objects['Icosphere']
    if '_qs_base_scale' not in ico:
        ico['_qs_base_scale'] = ico.scale[0]
    ico.scale = [ico['_qs_base_scale'] * PHOTON_SCALE_MULT] * 3
    print(f"[lighten] photon emission {mul.inputs[1].default_value:.0f}, scale {ico.scale[0]:.3f}")


# ======================================================================
# 2. Camera: remove the tilt-down keys after the shot, keep 188-460 exactly
# ======================================================================
def cam_samples(frames):
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']
    out = []
    for f in frames:
        s.frame_set(f)
        out.append(cam.matrix_world.copy())
    return out


def split_hold(fc, frame):
    """From `frame` on, hold the value. The curve before `frame` keeps its exact shape (the Bezier
    segment is split with de Casteljau, later keys are removed)."""
    kps = fc.keyframe_points
    for k in kps:
        k.handle_left_type = 'FREE'
        k.handle_right_type = 'FREE'
    seg = None
    for i in range(len(kps) - 1):
        if kps[i].co[0] <= frame < kps[i + 1].co[0]:
            seg = i
            break
    if seg is None:
        return
    a, b = kps[seg], kps[seg + 1]
    if abs(a.co[0] - frame) < 1e-6:
        held = a
    else:
        P0, P1, P2, P3 = (Vector(a.co), Vector(a.handle_right), Vector(b.handle_left), Vector(b.co))
        # Blender shortens handles that overlap in time before evaluating (BKE_fcurve_correct_bezpart)
        h1, h2 = P0 - P1, P3 - P2
        span, l1, l2 = P3.x - P0.x, abs(h1.x), abs(h2.x)
        if l1 > span > 0:
            P1 = P0 - (span / l1) * h1
        if l2 > span > 0:
            P2 = P3 - (span / l2) * h2
        lo, hi = 0.0, 1.0
        for _ in range(60):
            t = (lo + hi) / 2
            x = ((1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t ** 2 * P2 + t ** 3 * P3).x
            lo, hi = (t, hi) if x < frame else (lo, t)
        t = (lo + hi) / 2
        Q0, Q1, Q2 = P0.lerp(P1, t), P1.lerp(P2, t), P2.lerp(P3, t)
        R0, R1 = Q0.lerp(Q1, t), Q1.lerp(Q2, t)
        S = R0.lerp(R1, t)
        # move the next key onto the split point instead of inserting one (insert re-evaluates handles)
        a.handle_right = Q0
        held = b
        held.co = S
        held.handle_left = R0
    held.handle_right = (held.co[0] + 5, held.co[1])
    for k in reversed(list(kps)):
        if k.co[0] > held.co[0] + 1e-6:
            kps.remove(k)


def camera():
    rig = bpy.data.objects['Dolly_Rig']
    act = rig.animation_data.action
    frames = list(range(188, CUT + 1, 2))
    before = cam_samples(frames)
    for fc in fcurves_of(act):
        if fc.data_path == 'pose.bones["Camera"].location':
            split_hold(fc, CAM_HOLD_FROM)
            continue
        keep_yaw = fc.data_path == 'pose.bones["Root"].rotation_euler' and fc.array_index == 2
        if keep_yaw:
            continue  # yaw-only orbit; no tilt, keep it running
        for k in fc.keyframe_points:  # freeze handles so the kept segments keep their shape
            k.handle_left_type = 'FREE'
            k.handle_right_type = 'FREE'
        kps = list(fc.keyframe_points)
        if not any(k.co[0] <= CAM_KEEP_UNTIL for k in kps):
            kps = kps[1:]  # e.g. Root scale (keys 474, 569): keep the first key, it holds 0.0878
        for k in reversed(kps):
            if k.co[0] > CAM_KEEP_UNTIL:
                fc.keyframe_points.remove(k)
    after = cam_samples(frames)
    pre = [i for i, f in enumerate(frames) if f <= CAM_HOLD_FROM]
    dev = max((before[i].translation - after[i].translation).length for i in pre)
    rdev = max(before[i].to_quaternion().rotation_difference(after[i].to_quaternion()).angle for i in pre)
    print(f"[camera] Camera bone held from {CAM_HOLD_FROM}, other keys after {CAM_KEEP_UNTIL} removed; "
          f"change 188-{CAM_HOLD_FROM}: {dev:.2e} m, {math.degrees(rdev):.2e} deg")


def camera_pitch(f):
    s = bpy.context.scene
    s.frame_set(f)
    m = bpy.data.objects['Dolly_Camera'].matrix_world
    fwd = -(m.to_3x3().col[2]).normalized()
    return math.degrees(math.asin(max(-1, min(1, fwd.z))))


# ======================================================================
# 3. Chip die: the hero's own waveguide network, frozen, on a wafer-look die
# ======================================================================
def _n(nt, kind, loc, **inputs):
    nd = nt.nodes.new(kind)
    nd.location = loc
    for k, v in inputs.items():
        nd.inputs[k].default_value = v
    return nd


def mat_die_silicon(name='QS8_Die_Silicon', diff_weight=None, size=None):
    """Silicon die face: dark metallic silicon with a varying oxide thin film (colour shifts with
    angle) plus three pairs of tinted metallic lobes whose normals are tilted across the waveguide
    direction. Like a diffraction grating, a highlight splits into rainbow fringes that slide as the
    chip turns."""
    diff_weight = DIFF_WEIGHT if diff_weight is None else diff_weight
    size = DIE_SIZE if size is None else size
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (1400, 0))
    tc = _n(nt, 'ShaderNodeTexCoord', (-1200, 200))
    # Generated coords (0-1 over the object's bounds): the same film pattern on any scaled copy of a die,
    # e.g. SH_9's chip-copy, which is a 0.019x mesh on a 19x object
    noise = _n(nt, 'ShaderNodeTexNoise', (-1000, 200), Scale=1.1, Detail=2.0, Roughness=0.45)
    nt.links.new(tc.outputs['Generated'], noise.inputs['Vector'])
    mr = _n(nt, 'ShaderNodeMapRange', (-800, 200))
    mr.inputs['From Min'].default_value = 0.32
    mr.inputs['From Max'].default_value = 0.68
    mr.inputs['To Min'].default_value = TF_RANGE[0]
    mr.inputs['To Max'].default_value = TF_RANGE[1]
    nt.links.new(noise.outputs['Fac'], mr.inputs['Value'])
    pr = _n(nt, 'ShaderNodeBsdfPrincipled', (-500, 300))
    pr.inputs['Base Color'].default_value = (*SI_COLOR, 1)
    pr.inputs['Metallic'].default_value = 1.0
    pr.inputs['Roughness'].default_value = 0.10
    pr.inputs['Thin Film IOR'].default_value = 1.46
    nt.links.new(mr.outputs['Result'], pr.inputs['Thin Film Thickness'])
    geo = _n(nt, 'ShaderNodeNewGeometry', (-1000, -300))
    xw = _n(nt, 'ShaderNodeVectorTransform', (-1000, -500), Vector=(1, 0, 0))
    yw = _n(nt, 'ShaderNodeVectorTransform', (-1000, -700), Vector=(0, 1, 0))
    for vt in (xw, yw):
        vt.vector_type = 'VECTOR'
        vt.convert_from = 'OBJECT'
        vt.convert_to = 'WORLD'
    # normalise: Object->World includes the object's scale (SH_9's chip-copy is scaled 19x)
    xn = _n(nt, 'ShaderNodeVectorMath', (-880, -500)); xn.operation = 'NORMALIZE'
    yn = _n(nt, 'ShaderNodeVectorMath', (-880, -700)); yn.operation = 'NORMALIZE'
    nt.links.new(xw.outputs['Vector'], xn.inputs[0])
    nt.links.new(yw.outputs['Vector'], yn.inputs[0])
    xw, yw = xn, yn
    tints = [(0.10, 0.18, 1.0), (0.12, 0.85, 0.25), (1.0, 0.10, 0.22)]  # B, G, R
    acc = None
    y = -200
    for sign in (1, -1):
        for tint, off in zip(tints, DIFF_OFFSETS):
            sc = _n(nt, 'ShaderNodeVectorMath', (-750, y))
            sc.operation = 'SCALE'
            sc.inputs['Scale'].default_value = sign * off
            nt.links.new(yw.outputs['Vector'], sc.inputs[0])
            ad = _n(nt, 'ShaderNodeVectorMath', (-580, y))
            ad.operation = 'ADD'
            nt.links.new(geo.outputs['Normal'], ad.inputs[0])
            nt.links.new(sc.outputs['Vector'], ad.inputs[1])
            nz = _n(nt, 'ShaderNodeVectorMath', (-420, y))
            nz.operation = 'NORMALIZE'
            nt.links.new(ad.outputs['Vector'], nz.inputs[0])
            mb = _n(nt, 'ShaderNodeBsdfMetallic', (-220, y))
            mb.inputs['Base Color'].default_value = (*tint, 1)
            mb.inputs['Edge Tint'].default_value = (*tint, 1)
            mb.inputs['Roughness'].default_value = 0.16
            mb.inputs['Anisotropy'].default_value = 0.45
            nt.links.new(nz.outputs['Vector'], mb.inputs['Normal'])
            nt.links.new(xw.outputs['Vector'], mb.inputs['Tangent'])
            if acc is None:
                acc = mb
            else:
                a = _n(nt, 'ShaderNodeAddShader', (0, y))
                nt.links.new(acc.outputs[0], a.inputs[0])
                nt.links.new(mb.outputs[0], a.inputs[1])
                acc = a
            y -= 170
    # lobes / 3 so the six together stay near the base reflection's energy
    third = _n(nt, 'ShaderNodeMixShader', (250, -400), Fac=1.0 / 3.0)
    tr = _n(nt, 'ShaderNodeBsdfTransparent', (100, -300))
    tr.inputs['Color'].default_value = (0, 0, 0, 1)  # black transparent = nothing
    nt.links.new(tr.outputs[0], third.inputs[1])
    nt.links.new(acc.outputs[0], third.inputs[2])
    add = _n(nt, 'ShaderNodeAddShader', (600, 0))
    nt.links.new(pr.outputs[0], add.inputs[0])
    nt.links.new(third.outputs[0], add.inputs[1])
    mix = _n(nt, 'ShaderNodeMixShader', (900, 0), Fac=diff_weight)
    mix.name = mix.label = 'Diffraction amount'
    nt.links.new(pr.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def mat_simple(name, base, metallic, rough, tf=0.0, tf_ior=1.46, transmission=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (400, 0))
    pr = _n(nt, 'ShaderNodeBsdfPrincipled', (0, 0))
    pr.inputs['Base Color'].default_value = (*base, 1)
    pr.inputs['Metallic'].default_value = metallic
    pr.inputs['Roughness'].default_value = rough
    pr.inputs['Thin Film Thickness'].default_value = tf
    pr.inputs['Thin Film IOR'].default_value = tf_ior
    pr.inputs['Transmission Weight'].default_value = transmission
    pr.inputs['Coat Weight'].default_value = coat
    nt.links.new(pr.outputs[0], out.inputs['Surface'])
    return m


def die_materials():
    return {
        'face': mat_die_silicon(),
        'border': mat_simple('QS8_Die_Border', SI_COLOR, 1.0, 0.16, tf=420.0),
        'edge': mat_simple('QS8_Die_Edge', (0.035, 0.035, 0.04), 0.5, 0.5),
        'guide': mat_simple('QS8_Waveguide_Lite', (0.80, 0.83, 0.86), 0.0, 0.14, transmission=0.65),
        'gold': bpy.data.materials['gold'],
    }


def realize_network():
    """World-space copy of the hero's waveguide tubes and gold elements, fully drawn, no photons.
    Built at lower resolution than the hero (settings restored afterwards)."""
    s = bpy.context.scene
    restore = []
    for gname in ('Line_Trim.001', 'Line_Trim.002'):
        ng = bpy.data.node_groups[gname]
        for nname, val in (('QS_PathRes', DIE_PATH_RES), ('QS_ProfileRes', DIE_PROFILE_RES)):
            if nname in ng.nodes:
                sock = ng.nodes[nname].inputs['Resolution']
                restore.append((sock, 'default_value', sock.default_value))
                sock.default_value = val
    for oname in ('Cylinder', 'Cube'):
        for m in bpy.data.objects[oname].modifiers:
            if m.type == 'SUBSURF':
                restore.append((m, 'levels', m.levels)); m.levels = 0
            if m.type == 'BEVEL':
                restore.append((m, 'segments', m.segments)); m.segments = 1
    s.frame_set(NETWORK_FRAME)
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    slot_of = {}  # material name -> 'guide' / 'gold'
    tags = []
    for name in NETWORK_OBJS:
        oe = s.objects[name].evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=False, depsgraph=dg)
        me.transform(oe.matrix_world)
        mats = [mm.name if mm else '' for mm in me.materials]
        idx = [0] * len(me.polygons)
        me.polygons.foreach_get('material_index', idx)
        kind = ['gold' if 'gold' in mats[i].lower() else 'guide' for i in range(len(mats))] or ['guide']
        nf0 = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for j, f in enumerate(bm.faces[nf0:]):
            tags.append(kind[idx[j]] if idx[j] < len(kind) else 'guide')
        bpy.data.meshes.remove(me)
    for obj, attr, val in restore:
        setattr(obj, attr, val)
    bpy.context.view_layer.update()
    print(f"[die] network realized: {len(bm.verts)} verts, {len(bm.faces)} faces "
          f"(gold faces {tags.count('gold')}, guide faces {tags.count('guide')})")
    return bm, tags


_NET = []


def build_die(mesh_name='QS8_Die_mesh', size=DIE_SIZE, thick=DIE_THICK, crop_rows=False):
    """crop_rows: also crop in Y, with both cuts in empty gaps between waveguide rows."""
    mats = die_materials()
    order = ['face', 'border', 'edge', 'guide', 'gold']
    if not _NET:
        _NET.append(realize_network())
    bm, tags = _NET[0][0].copy(), list(_NET[0][1])
    lay = bm.faces.layers.int.new('qs_kind')
    for f, t in zip(bm.faces, tags):
        f[lay] = order.index(t)
    # extents
    gx = [v.co.x for f in bm.faces if f[lay] == order.index('gold') for v in f.verts]
    gy = [v.co.y for f in bm.faces if f[lay] == order.index('guide') for v in f.verts]
    gz = [v.co.z for v in bm.verts]
    x0 = min(gx) - DIE_LEADIN * size / DIE_SIZE
    x1 = x0 + size
    y0, y1 = min(gy), max(gy)
    zb = min(gz)
    planes = [((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0))]
    if crop_rows:
        binw = 0.004
        nb = int((y1 - y0) / binw) + 1
        occ = [False] * nb
        for f in bm.faces:
            if f[lay] == order.index('guide'):
                for v in f.verts:
                    if x0 <= v.co.x <= x1:
                        occ[min(nb - 1, int((v.co.y - y0) / binw))] = True
        gaps, i = [y0 - 0.002, y1 + 0.002], 0
        while i < nb:
            if not occ[i]:
                j = i
                while j < nb and not occ[j]:
                    j += 1
                if j - i >= 2:
                    gaps.append(y0 + (i + j) / 2 * binw)
                i = j
            else:
                i += 1
        gaps.sort()
        target = size - 2 * 0.05
        mid = (y0 + y1) / 2
        best = None
        for a in gaps:
            for b in gaps:
                if a < b and b - a <= target:
                    score = (b - a) - 0.5 * abs((a + b) / 2 - mid)
                    if best is None or score > best[0]:
                        best = (score, a, b)
        y0, y1 = best[1], best[2]
        planes += [((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))]
    print(f"[die] {mesh_name}: crop x {x0:.3f}..{x1:.3f}, y {y0:.3f}..{y1:.3f} (h {y1 - y0:.3f}), base z {zb:.4f}")
    for co, no in planes:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=co, plane_no=no, clear_outer=True)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bmesh.ops.translate(bm, verts=bm.verts, vec=(-cx, -cy, -zb + thick / 2))
    net_h = y1 - y0
    # body: bevelled box, top split into circuit area and border strips
    body = bmesh.new()
    bmesh.ops.create_cube(body, size=1.0)
    bmesh.ops.scale(body, vec=(size, size, thick), verts=body.verts)
    bmesh.ops.bevel(body, geom=body.edges[:], offset=0.004, segments=2, profile=0.5, affect='EDGES')
    hh = net_h / 2 + 0.012
    for yy in (-hh, hh):
        bmesh.ops.bisect_plane(body, geom=body.verts[:] + body.edges[:] + body.faces[:],
                               plane_co=(0, yy, 0), plane_no=(0, 1, 0))
    blay = body.faces.layers.int.new('qs_kind')
    for f in body.faces:
        c = f.calc_center_median()
        if f.normal.z > 0.9:
            f[blay] = order.index('face') if abs(c.y) < hh else order.index('border')
        else:
            f[blay] = order.index('edge')
    # bond pads along the two border strips
    strip_mid = (size / 2 + hh) / 2
    pad_w, pad_d, pad_h, pitch = 0.022, min(0.026, (size / 2 - hh) * 0.55), 0.0016, 0.046
    n = int((size - 0.24 * size / DIE_SIZE) / pitch)
    xs = [-(n - 1) * pitch / 2 + i * pitch for i in range(n)]
    for sy in (-1, 1):
        for x in xs:
            r = bmesh.ops.create_cube(body, size=1.0)
            vs = r['verts']
            bmesh.ops.scale(body, vec=(pad_w, pad_d, pad_h), verts=vs)
            bmesh.ops.translate(body, verts=vs, vec=(x, sy * strip_mid, thick / 2 + pad_h / 2))
            for f in {f for v in vs for f in v.link_faces}:
                f[blay] = order.index('gold')
    me = bpy.data.meshes.get(mesh_name) or bpy.data.meshes.new(mesh_name)
    tmp = bpy.data.meshes.new('_qs_tmp')
    body.to_mesh(tmp)
    body.free()
    bm2 = bmesh.new()
    bm2.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    tmp2 = bpy.data.meshes.new('_qs_tmp2')
    bm.to_mesh(tmp2)
    bm.free()
    bm2.from_mesh(tmp2)
    bpy.data.meshes.remove(tmp2)
    lay2 = bm2.faces.layers.int.get('qs_kind')
    for f in bm2.faces:
        f.material_index = f[lay2]
        f.smooth = f.material_index in (order.index('guide'), order.index('gold'))
    bm2.faces.layers.int.remove(lay2)
    bm2.to_mesh(me)
    bm2.free()
    me.materials.clear()
    for k in order:
        me.materials.append(mats[k])
    me['qs_die_size'] = size
    me['qs_die_thick'] = thick
    print(f"[die] {mesh_name}: {len(me.vertices)} verts, {len(me.polygons)} faces")
    return me


# ======================================================================
# 4. Hero tile: same wafer look as the new dies
# ======================================================================
def hero_tile():
    o = bpy.data.objects['Chip-Tile1']
    me = o.data
    face = bpy.data.materials['QS8_Die_Silicon']
    edge = bpy.data.materials['QS8_Die_Edge']
    me.materials.clear()
    me.materials.append(face)
    me.materials.append(edge)
    for p in me.polygons:
        p.material_index = 0 if p.normal.z > 0.5 else 1
    print(f"[hero_tile] Chip-Tile1 -> QS8_Die_Silicon (top) / QS8_Die_Edge (sides); modifiers kept")


# ======================================================================
# 5. BG tiles: the user's placeholders become floating wafer dies
# ======================================================================
PLACEHOLDERS = ['Chip-Tile1.place_holder', 'Chip-Tile1.place_holder.001', 'Chip-Tile1.place_holder.002',
                'Chip-Tile1.place_holder.003', 'Chip-Tile1.place_holder.004']
WIPE_FROM = 'Chip-Tile1.place_holder.003'   # off-screen right at the end of the shot: it flies into the lens
HERO_TOP_Z = 0.789                          # top of the hero tile; the dies sit flush with it
FLOAT_AMP_Z = 0.018                         # bob height
FLOAT_AMP_ROT = math.radians(1.2)           # gentle tilt
FLOAT_PERIOD = 110                          # frames (noise scale)


def add_noise(fc, strength, scale, phase, frame_end=None, blend_out=0):
    mod = fc.modifiers.new('NOISE')
    mod.strength = strength
    mod.scale = scale
    mod.phase = phase
    mod.blend_type = 'ADD'
    if frame_end is not None:
        mod.use_restricted_range = True
        mod.frame_start = 0
        mod.frame_end = frame_end
        mod.blend_out = blend_out
    return mod


def tiles():
    me = bpy.data.meshes['QS8_Die_mesh']
    coll = get_coll('QS8_Chips', bpy.data.collections['BG'])
    rnd = random.Random(8)
    made = {}
    for i, pname in enumerate(PLACEHOLDERS):
        ph = bpy.data.objects[pname]
        name = 'QS8_Chip_Wipe' if pname == WIPE_FROM else f'QS8_Chip_BG.{i:03d}'
        mesh = bpy.data.meshes['QS8_Die_Wipe_mesh'] if name == 'QS8_Chip_Wipe' else me
        o = bpy.data.objects.get(name) or bpy.data.objects.new(name, mesh)
        if o.name not in coll.objects:
            coll.objects.link(o)
        o.location = (ph.location.x, ph.location.y, HERO_TOP_Z - mesh['qs_die_thick'] / 2)
        o.rotation_mode = 'XYZ'
        o.rotation_euler = (0, 0, 0)
        o['qs_from_placeholder'] = pname
        # placeholders stay in the file, hidden
        ph.hide_render = True
        ph.hide_viewport = True
        # floating: one key per channel + smooth noise
        o.keyframe_insert('location', frame=188)
        o.keyframe_insert('rotation_euler', frame=188)
        end = None if name != 'QS8_Chip_Wipe' else WIPE_START
        for fc in fcurves_of(o.animation_data.action):
            if fc.data_path == 'location' and fc.array_index == 2:
                add_noise(fc, FLOAT_AMP_Z * 2, FLOAT_PERIOD, rnd.uniform(0, 100), end, 8)
            elif fc.data_path == 'rotation_euler' and fc.array_index in (0, 1):
                add_noise(fc, FLOAT_AMP_ROT * 2, FLOAT_PERIOD * 1.3, rnd.uniform(0, 100), end, 8)
        made[name] = o
    print(f"[tiles] {len(made)} dies in QS8_Chips (linked copies of QS8_Die_mesh); placeholders hidden")
    return made


# ======================================================================
# 6. Wipe: one die flies into the lens and ends in SH_9's opening chip pose
# ======================================================================
WIPE_START = 397         # launch from its floating spot (the card's message is done by ~375)
WIPE_EASE = (0.42, 0.0, 0.18, 1.0)   # cubic-bezier timing: gentle launch, long settle into the lens
WIPE_FOCUS_START = 401   # rack focus from the card (2.84) to the chip
WIPE_FOCUS_END = 418
# reflection card the wipe chip mirrors (behind/above the camera, light-linked to the wipe chip only).
# Placed in camera space; sh09_v06_build.py rebuilds the same card around SH_9's camera.
CARD_CAM_POS = (0.0, 0.95, 0.55)    # camera space (x right, y up, z backwards), metres at SH_8 scale
CARD_SIZE = (2.4, 0.55)             # a horizontal light strip: the chip shows one soft band, rest stays dark
CARD_STRENGTH = 1.3
# dim backdrop behind the camera (reflections only, light-linked to the wipe chip): the same in SH_9,
# so the chip face mirrors the same surroundings on both sides of the cut (SH_8's sky did this before)
BACKDROP_CAM_POS = (0.0, 0.2, 1.4)
BACKDROP_SIZE = 9.0
BACKDROP_STRENGTH = 0.12


def bezier_ease(t, x1, y1, x2, y2):
    # CSS-style cubic-bezier timing: solve x(s) = t, return y(s)
    lo, hi = 0.0, 1.0
    for _ in range(40):
        sm = (lo + hi) / 2
        x = 3 * (1 - sm) ** 2 * sm * x1 + 3 * (1 - sm) * sm ** 2 * x2 + sm ** 3
        lo, hi = (sm, hi) if x < t else (lo, sm)
    sm = (lo + hi) / 2
    return 3 * (1 - sm) ** 2 * sm * y1 + 3 * (1 - sm) * sm ** 2 * y2 + sm ** 3


def cam_matrix(cam):
    """Camera world matrix without scale (Dolly_Camera inherits the rig's 0.0878 root scale)."""
    loc, rot, _ = cam.matrix_world.decompose()
    return Matrix.Translation(loc) @ rot.to_matrix().to_4x4()


def handoff_matrix_cam():
    """Die pose in Dolly_Camera space that frames like SH_9's chip-copy at frame 275.
    SH_9 uses 35 mm, SH_8 50 mm (same sensor): keep depth, scale the lateral position by 35/50,
    and scale the whole layout so the chip is DIE_SIZE wide."""
    J = json.load(open(os.path.join(SCRIPT_DIR, 'sh09_handoff.json')))
    f = J['frames'][str(SH9_MATCH_FRAME)]
    k = J['lens'] / bpy.data.objects['Dolly_Camera'].data.lens
    u = WIPE_DIE_SIZE / (f['size_cam'][0] * k)
    c = Vector(f['center_cam'])
    pos = Vector((c.x * k * u, c.y * k * u, c.z * u))
    R = Matrix(f['rot_cam'])
    print(f"[wipe] handoff: lens ratio {k:.3f}, layout scale {u:.3f}, die centre in camera space "
          f"({pos.x:.3f}, {pos.y:.3f}, {pos.z:.3f})")
    return Matrix.Translation(pos) @ R.to_4x4(), pos.length


def make_card_material(name='QS8_Wipe_ReflCard_Mat', strength=None):
    """Soft horizontal light band with darker edges: the chip face shows a gradient, and the thin
    film and diffraction lobes turn its edges into colour."""
    strength = CARD_STRENGTH if strength is None else strength
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (600, 0))
    tc = _n(nt, 'ShaderNodeTexCoord', (-600, 0))
    sep = _n(nt, 'ShaderNodeSeparateXYZ', (-400, 0))
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    ramp = _n(nt, 'ShaderNodeValToRGB', (-200, 0))
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0, 0, 0, 1)
    els[1].position, els[1].color = 1.0, (0, 0, 0, 1)
    for pos, v in ((0.22, 0.05), (0.48, 1.0), (0.62, 0.55), (0.8, 0.12)):
        e = els.new(pos)
        e.color = (v, v, v, 1)
    nt.links.new(sep.outputs['Y'], ramp.inputs['Fac'])
    em = _n(nt, 'ShaderNodeEmission', (100, 0), Strength=strength)
    em.inputs['Color'].default_value = (1.0, 0.97, 0.93, 1)
    mul = _n(nt, 'ShaderNodeMix', (-50, 120))
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    mul.inputs['A'].default_value = (1.0, 0.97, 0.93, 1)
    nt.links.new(ramp.outputs['Color'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def wipe_card(cam_obj, chip, cam_pos=None, size=None, look_at=None, scale=1.0,
              name='QS8_Wipe_ReflCard', coll_parent=None):
    """Card parented to the camera (keeps world transform), facing the chip's end position."""
    cam_pos = CARD_CAM_POS if cam_pos is None else cam_pos
    size = CARD_SIZE if size is None else size
    s = bpy.context.scene
    coll = get_coll('QS8_Wipe_Light', coll_parent or bpy.data.collections['Lights'])
    me = bpy.data.meshes.get(name + '_mesh')
    if me is None:
        me = bpy.data.meshes.new(name + '_mesh')
        bm = bmesh.new()
        bm.loops.layers.uv.new('UVMap')  # calc_uvs needs an existing UV layer
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
        bm.to_mesh(me)
        bm.free()
    card = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    if card.name not in coll.objects:
        coll.objects.link(card)
    card.data.materials.clear()
    card.data.materials.append(make_card_material())
    C = cam_matrix(cam_obj)
    pos_cam = Vector(cam_pos) * scale
    target = look_at if look_at is not None else Vector((0, 0, -1))
    z_axis = (pos_cam - target).normalized()            # card +Z (front) faces the chip
    x_axis = Vector((1, 0, 0)) - z_axis * z_axis.dot(Vector((1, 0, 0)))
    x_axis.normalize()
    y_axis = z_axis.cross(x_axis)
    R = Matrix((x_axis, y_axis, z_axis)).transposed().to_4x4()
    S = Matrix.Diagonal((size[0] * scale, size[1] * scale, 1, 1))
    world = C @ Matrix.Translation(pos_cam) @ R @ S
    card.parent = cam_obj
    card.matrix_world = world
    card.matrix_parent_inverse = Matrix.Identity(4)
    card.matrix_world = world                             # re-apply with the parent in place
    card.visible_camera = False
    card.visible_diffuse = False
    card.visible_shadow = False
    card.visible_transmission = False
    card.visible_volume_scatter = False
    # light-link: only the chip receives it
    recv = bpy.data.collections.get(name + '_receivers') or bpy.data.collections.new(name + '_receivers')
    for ob in list(recv.objects):
        recv.objects.unlink(ob)
    recv.objects.link(chip)
    card.light_linking.receiver_collection = recv
    return card


def wipe_backdrop(cam_obj, chip, cam_pos, size, strength, show_from=None, hide_from=None,
                  name='QS8_Wipe_Backdrop', coll=None):
    """Uniform dim emitter behind the camera, seen only in reflections, lighting only the chip."""
    me = bpy.data.meshes.get(name + '_mesh')
    if me is None:
        me = bpy.data.meshes.new(name + '_mesh')
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        bm.to_mesh(me)
        bm.free()
    m = bpy.data.materials.get(name + '_Mat') or bpy.data.materials.new(name + '_Mat')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (300, 0))
    em = _n(nt, 'ShaderNodeEmission', (0, 0), Strength=strength)
    em.inputs['Color'].default_value = (0.82, 0.85, 0.9, 1)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    me.materials.clear()
    me.materials.append(m)
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    c = coll or get_coll('QS8_Wipe_Light', bpy.data.collections['Lights'])
    if o.name not in c.objects:
        c.objects.link(o)
    C = cam_matrix(cam_obj)
    o.parent = cam_obj
    o.matrix_parent_inverse = cam_obj.matrix_world.inverted()
    o.matrix_basis = C @ Matrix.Translation(cam_pos) @ Matrix.Diagonal((size, size, 1, 1))
    o.visible_camera = False
    o.visible_diffuse = False
    o.visible_shadow = False
    o.visible_transmission = False
    o.visible_volume_scatter = False
    recv = bpy.data.collections.get(name + '_receivers') or bpy.data.collections.new(name + '_receivers')
    for ob in list(recv.objects):
        recv.objects.unlink(ob)
    recv.objects.link(chip)
    o.light_linking.receiver_collection = recv
    if o.animation_data:
        o.animation_data_clear()
    if show_from is not None:
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=show_from - 1)
        o.hide_render = False
        o.keyframe_insert('hide_render', frame=show_from)
    if hide_from is not None:
        o.hide_render = False
        o.keyframe_insert('hide_render', frame=hide_from - 1)
        o.hide_render = True
        o.keyframe_insert('hide_render', frame=hide_from)
    return o


def exclude_from_lights(chip, light_names, coll_name='QS8_LL_Exclude_WipeChip'):
    """The scene's lights skip the wipe chip, so the camera-attached card alone decides its look
    (and SH_9 can reproduce it). A receiver collection holding only excluded objects means
    'everything except these'."""
    coll = bpy.data.collections.get(coll_name) or bpy.data.collections.new(coll_name)
    if chip.name not in coll.objects:
        coll.objects.link(chip)
    for ob, co in zip(coll.objects, coll.collection_objects):
        if ob == chip:
            co.light_linking.link_state = 'EXCLUDE'
    for n in light_names:
        L = bpy.data.objects[n]
        if L.light_linking.receiver_collection is None:
            L.light_linking.receiver_collection = coll
    return coll


def wipe():
    s = bpy.context.scene
    cam = bpy.data.objects['Dolly_Camera']
    o = bpy.data.objects['QS8_Chip_Wipe']
    H, dist = handoff_matrix_cam()
    s.frame_set(WIPE_START)
    rest = o.matrix_world.copy()
    P0 = (cam_matrix(cam).inverted() @ rest).translation
    q0 = (cam_matrix(cam).inverted() @ rest).to_quaternion()
    P2 = H.translation
    q2 = H.to_quaternion()
    if q0.dot(q2) < 0:
        q2.negate()
    # control point: comes in from the right at roughly the end depth, so it sweeps across the frame
    P1 = Vector((P0.x * 0.42 + P2.x * 0.58, P2.y + 0.06, P2.z * 0.75 + P0.z * 0.25))
    # bake per-frame keys (camera-relative motion; the camera keeps drifting)
    o.rotation_mode = 'QUATERNION'
    ad = o.animation_data
    remove_fcurves(ad.action, 'rotation_euler')
    o.rotation_quaternion = rest.to_quaternion()
    o.keyframe_insert('rotation_quaternion', frame=188)
    for f in range(WIPE_START, CUT + 1):
        t = (f - WIPE_START) / (CUT - WIPE_START)
        e = bezier_ease(t, *WIPE_EASE)
        p = (1 - e) ** 2 * P0 + 2 * (1 - e) * e * P1 + e ** 2 * P2
        q = q0.slerp(q2, min(1.0, bezier_ease(min(1.0, t * 1.08), *WIPE_EASE)))
        s.frame_set(f)
        W = cam_matrix(cam) @ Matrix.Translation(p) @ q.to_matrix().to_4x4()
        loc, rot, _ = W.decompose()
        o.location = loc
        o.rotation_quaternion = rot
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_quaternion', frame=f)
    for fc in fcurves_of(ad.action):
        for k in fc.keyframe_points:
            if k.co[0] >= WIPE_START:
                k.interpolation = 'LINEAR'
    # rack focus (Dolly rig drives dof.focus_distance from the Camera bone's property)
    rig = bpy.data.objects['Dolly_Rig']
    pb = rig.pose.bones['Camera']
    base_focus = pb['focus_distance']
    pb['focus_distance'] = base_focus
    pb.keyframe_insert('["focus_distance"]', frame=WIPE_FOCUS_START)
    s.frame_set(CUT)
    pb['focus_distance'] = (cam_matrix(cam).inverted() @ o.matrix_world.translation).length
    pb.keyframe_insert('["focus_distance"]', frame=WIPE_FOCUS_END)
    print(f"[wipe] QS8_Chip_Wipe baked {WIPE_START}-{CUT}; focus {base_focus:.2f} -> {pb['focus_distance']:.2f} "
          f"({WIPE_FOCUS_START}-{WIPE_FOCUS_END})")
    s.frame_end = CUT
    print(f"[wipe] scene frame_end -> {CUT}")
    s.frame_set(CUT)
    card = wipe_card(cam, o, look_at=H.translation)
    exclude_from_lights(o, ['edgel_ight', 'Key_1', 'Key_2', 'Fill_diffuse'])
    bd = wipe_backdrop(cam, o, BACKDROP_CAM_POS, BACKDROP_SIZE, BACKDROP_STRENGTH, show_from=WIPE_START)
    print(f"[wipe] {bd.name}: strength {BACKDROP_STRENGTH}, reflections only, from frame {WIPE_START}")
    # hand the card layout to sh09_v06_build.py
    J = json.load(open(os.path.join(SCRIPT_DIR, 'sh09_handoff.json')))
    k = J['lens'] / cam.data.lens
    u = WIPE_DIE_SIZE / (J['frames'][str(SH9_MATCH_FRAME)]['size_cam'][0] * k)
    with open(os.path.join(SCRIPT_DIR, 'sh08_wipe_handoff.json'), 'w') as fh:
        json.dump({'cut_frame': CUT, 'sh9_frame': SH9_MATCH_FRAME, 'lens_ratio_k': k, 'layout_scale_u': u,
                   'wipe_die_size': WIPE_DIE_SIZE, 'wipe_die_thick': WIPE_DIE_THICK,
                   'chip_center_cam8': list(H.translation),
                   'card_pos_cam8': list(CARD_CAM_POS), 'card_size8': list(CARD_SIZE),
                   'card_strength': CARD_STRENGTH, 'backdrop_strength': BACKDROP_STRENGTH,
                   # for an exact mirror-image match in SH_9: chip top-face plane and card corners (camera space)
                   'chip_normal_cam8': list(H.to_3x3().col[2].normalized()),
                   'chip_top_point_cam8': list(H.translation + H.to_3x3().col[2].normalized() * WIPE_DIE_THICK / 2),
                   'card_corners_cam8': [list(cam_matrix(cam).inverted() @ (card.matrix_world @ Vector(v.co)))
                                         for v in card.data.vertices],
                   'card_corner_uvs': [list(card.data.uv_layers[0].data[li].uv) for li in
                                       [next(l.index for l in card.data.loops if l.vertex_index == vi)
                                        for vi in range(len(card.data.vertices))]]}, fh, indent=1)
    print(f"[wipe] {card.name}: camera-space {CARD_CAM_POS}, {CARD_SIZE}, strength {CARD_STRENGTH}, "
          f"light-linked to {o.name} only")
    hero = bpy.data.objects['Chip-Tile1']
    hb = [hero.matrix_world @ Vector(c) for c in hero.bound_box]
    hx = (min(v.x for v in hb), max(v.x for v in hb))
    hy = (min(v.y for v in hb), max(v.y for v in hb))
    worst = 9.0
    for f in range(WIPE_START, CUT + 1):
        s.frame_set(f)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            if hx[0] <= w.x <= hx[1] and hy[0] <= w.y <= hy[1]:
                worst = min(worst, w.z - HERO_TOP_Z)
    print(f"[wipe] lowest clearance above the hero tile during the flight: {worst:.3f} m"
          + ("  <-- INTERSECTS" if worst < 0 else ""))


# ======================================================================
# main
# ======================================================================
# test overrides: card=1.6 cardh=0.55 cardy=0.95 tf=110,175 diff=0.35
if _over('card') is not None: CARD_STRENGTH = _over('card')
if _over('cardh') is not None: CARD_SIZE = (CARD_SIZE[0], _over('cardh'))
if _over('cardy') is not None: CARD_CAM_POS = (CARD_CAM_POS[0], _over('cardy'), CARD_CAM_POS[2])
if _over('tf', str) is not None: TF_RANGE = tuple(float(x) for x in _over('tf', str).split(','))
if _over('diff') is not None: DIFF_WEIGHT = _over('diff')


if __name__ == '__main__':
    if step_enabled('lighten'):
        lighten()
    if step_enabled('camera'):
        camera()
        print("[camera] pitch:", {f: round(camera_pitch(f), 2) for f in (188, 300, 350, 376, 390, 400, 412, 424, 440)})
    if step_enabled('die'):
        build_die()
        build_die('QS8_Die_Wipe_mesh', WIPE_DIE_SIZE, WIPE_DIE_THICK, crop_rows=True)
    if step_enabled('hero_tile'):
        hero_tile()
    if step_enabled('tiles'):
        tiles()
    if step_enabled('wipe'):
        wipe()
    bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
    print("[sh08_v13] saved", OUT)
