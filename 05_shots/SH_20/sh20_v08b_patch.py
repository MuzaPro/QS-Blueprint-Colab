"""SH_20 v08b patch (user, Nov 28: fine-tune in place, no new .blend).

Applies to sh_20_08.blend and saves it IN PLACE (Blender keeps a .blend1):
  * the hologram no longer shrinks: it dissolves top-down with a heavily
    feathered, noise-broken front, a soft glowing edge, horizontal scanline
    breakup and a slight shimmer, after its glass backing thins out first;
  * rays fade as the front reaches the bottom; softer source glow;
  * fold starts at 28 (was 36), still finished by 64;
  * low-poly RSG rebuilt with more detail and the real RSG materials (linked
    from ORIGIN_model_DETAILED.blend: Component, Accent Metal.003, frame.001,
    Brushed Copper), so it's darker and less visible.

This script is now the source of truth for Holo_Architecture and RSG_LowPoly.
    blender -b sh_20_08.blend --python sh20_v08b_patch.py
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

FOLD = (28, 64)
scene = bpy.context.scene
emitter = bpy.data.objects["HOLO_Emitter"]
card = bpy.data.objects["architecture-flat"]

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

# ---------------------------------------------------------------- fold timing
for fc in fcurves_of(emitter.animation_data.action):
    if fc.data_path == '["fold"]':
        ks = sorted(fc.keyframe_points, key=lambda k: k.co[0])
        ks[0].co[0], ks[-1].co[0] = FOLD
        for k in ks: k.interpolation = 'LINEAR'
        fc.update()

# no more geometric shrink: the plane stays put and dissolves in the shader
fm = card.modifiers.get("HOLO_Fold")
if fm: fm.show_render = fm.show_viewport = False

# ---------------------------------------------------------------- helpers
def brand(hexstr):
    h = hexstr.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    if 'ACES' in bpy.data.colorspace.working_space:
        m = ((0.6131, 0.3395, 0.0474), (0.0702, 0.9164, 0.0134), (0.0206, 0.1096, 0.8698))
        c = [sum(m[r][k] * c[k] for k in range(3)) for r in range(3)]
    return (*c, 1.0)
CYAN, ICE, DEEP = brand("#4DDDEC"), brand("#A9ECFC"), brand("#0F3843")

def add_driver_prop(id_block, path, target, prop):
    fc = id_block.driver_add(path); d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'var'; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'; v.targets[0].id = target; v.targets[0].data_path = f'["{prop}"]'
    d.expression = 'var'

def add_driver_frame(id_block, path):
    fc = id_block.driver_add(path); fc.driver.type = 'SCRIPTED'; fc.driver.expression = 'frame'

class NT:
    def __init__(self, tree): self.t = tree
    def n(self, typ, **props):
        node = self.t.nodes.new(typ)
        for k, v in props.items(): setattr(node, k, v)
        return node
    def link(self, a, b): self.t.links.new(a, b)
    def _in(self, sock, v):
        if isinstance(v, (int, float, tuple)): sock.default_value = v
        else: self.link(v, sock)
    def math(self, op, a, b=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is not None: self._in(m.inputs[i], v)
        return m.outputs[0]
    def mr(self, val, a, b, interp='SMOOTHSTEP'):
        m = self.n('ShaderNodeMapRange', interpolation_type=interp, clamp=True)
        self._in(m.inputs['Value'], val)
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        return m.outputs['Result']
    def mix(self, fac, a, b):
        m = self.n('ShaderNodeMix', data_type='RGBA')
        self._in(m.inputs['Factor'], fac); self._in(m.inputs[6], a); self._in(m.inputs[7], b)
        return m.outputs[2]
    def noise(self, vec, scale=1.0, detail=2.0, rough=0.5):
        nz = self.n('ShaderNodeTexNoise', noise_dimensions='3D')
        nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
        nz.inputs['Roughness'].default_value = rough
        self.link(vec, nz.inputs['Vector']); return nz.outputs['Fac']
    def xyz(self, x, y, z=0.0):
        c = self.n('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): self._in(c.inputs[i], v)
        return c.outputs[0]
    def value(self, name):
        node = self.n('ShaderNodeValue'); node.name = node.label = name; return node.outputs[0]
    def gauss(self, x, width):   # exp(-(x/width)^2)
        return self.math('EXPONENT', self.math('MULTIPLY', self.math('POWER', self.math('DIVIDE', x, width), 2.0), -1.0))

# ---------------------------------------------------------------- hologram material (v08b)
mat = bpy.data.materials["Holo_Architecture"]
movie = next(nd.image for nd in mat.node_tree.nodes if nd.type == 'TEX_IMAGE')
nt = mat.node_tree
if nt.animation_data:
    for fc in list(nt.animation_data.drivers): nt.animation_data.drivers.remove(fc)
nt.nodes.clear(); B = NT(nt)
xs = [v.co.x for v in card.data.vertices]; ys = [v.co.y for v in card.data.vertices]
W, H = max(xs) - min(xs), max(ys) - min(ys)

f = B.value("Fold"); add_driver_prop(nt, 'nodes["Fold"].outputs[0].default_value', emitter, 'fold')
t = B.value("Time"); add_driver_frame(nt, 'nodes["Time"].outputs[0].default_value')
tc = B.n('ShaderNodeTexCoord')
sep = B.n('ShaderNodeSeparateXYZ'); B.link(tc.outputs['UV'], sep.inputs[0]); u, v = sep.outputs[0], sep.outputs[1]

# --- the dissolve front: travels top -> bottom, broken up by two noise layers
active = B.math('MULTIPLY', B.mr(f, 0.0, 0.06), B.math('SUBTRACT', 1.0, B.mr(f, 0.94, 1.0)))
front = B.math('SUBTRACT', 1.30, B.math('MULTIPLY', B.mr(f, 0.06, 0.88, 'SMOOTHERSTEP'), 1.75))
billow = B.noise(B.xyz(B.math('MULTIPLY', u, 2.2), B.math('MULTIPLY', v, 1.3), B.math('MULTIPLY', t, 0.015)), detail=3.0)
wisps = B.noise(B.xyz(B.math('MULTIPLY', u, 5.0), B.math('MULTIPLY', v, 55.0), B.math('MULTIPLY', t, 0.04)), detail=2.0)
offset = B.math('ADD', B.math('MULTIPLY', B.math('SUBTRACT', billow, 0.5), 0.30),
                B.math('MULTIPLY', B.math('SUBTRACT', wisps, 0.5), 0.12))
dist = B.math('SUBTRACT', B.math('ADD', v, offset), front)          # > 0: already dissolved
vis = B.math('SUBTRACT', 1.0, B.mr(dist, -0.22, 0.10))               # very soft feather
band = B.math('MULTIPLY', B.gauss(B.math('ADD', dist, 0.04), 0.11), active)

# --- shimmer: a slight horizontal UV wobble inside the front
wob = B.math('MULTIPLY', B.math('SINE', B.math('ADD', B.math('MULTIPLY', v, 140.0), B.math('MULTIPLY', t, 0.9))), 0.0012)
uvw = B.xyz(B.math('ADD', u, B.math('MULTIPLY', wob, band)), v)
img = B.n('ShaderNodeTexImage'); img.image = movie; img.extension = 'CLIP'
iu = img.image_user; iu.frame_duration = 123; iu.frame_start = -48; iu.frame_offset = 0
iu.use_cyclic = True; iu.use_auto_refresh = True
B.link(uvw, img.inputs['Vector'])
col = img.outputs['Color']
lumn = B.n('ShaderNodeRGBToBW'); B.link(col, lumn.inputs[0]); luma = lumn.outputs[0]
content = B.mr(luma, 0.035, 0.25, 'LINEAR')

# --- panel frame, edge glow, scanlines, sweep, flicker (as v08)
du = B.math('MINIMUM', B.math('MULTIPLY', u, W), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, u), W))
dv = B.math('MINIMUM', B.math('MULTIPLY', v, H), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, v), H))
d = B.math('MINIMUM', du, dv)
border = B.math('SUBTRACT', 1.0, B.mr(d, 0.0015, 0.0045))
edge_glow = B.math('SUBTRACT', 1.0, B.mr(d, 0.0, 0.035))
scan_ph = B.math('MULTIPLY', B.math('ADD', B.math('MULTIPLY', v, H * 110.0), B.math('MULTIPLY', t, 0.05)), 2 * math.pi)
scan = B.math('ADD', B.math('MULTIPLY', B.math('SINE', scan_ph), 0.06), 0.94)
sweep_pos = B.math('SUBTRACT', B.math('MULTIPLY', B.math('FRACT', B.math('DIVIDE', t, 100.0)), 1.6), 0.3)
sweep = B.math('MULTIPLY', B.gauss(B.math('SUBTRACT', v, sweep_pos), 0.14), B.math('SUBTRACT', 1.0, B.mr(f, 0.0, 0.2)))
fl = B.n('ShaderNodeTexNoise', noise_dimensions='1D')
fl.inputs['Scale'].default_value = 1.0; fl.inputs['Detail'].default_value = 3.0
B.link(B.math('MULTIPLY', t, 0.35), fl.inputs['W'])
shutdown_tick = B.math('MULTIPLY', B.mr(f, 0.0, 0.03), B.math('SUBTRACT', 1.0, B.mr(f, 0.05, 0.14)))   # one soft dip as it powers down
flick = B.math('SUBTRACT', 1.0, B.math('ADD', B.math('MULTIPLY', B.mr(fl.outputs['Fac'], 0.35, 0.7, 'LINEAR'), 0.05),
                                       B.math('MULTIPLY', shutdown_tick, 0.25)), clamp=True)

# --- horizontal scanline breakup where the image is dissolving
lines = B.noise(B.xyz(B.math('MULTIPLY', u, 0.6), B.math('MULTIPLY', v, 160.0), B.math('MULTIPLY', t, 0.25)), detail=0.0)
strips = B.mr(lines, 0.38, 0.62)
breakup = B.math('ADD', B.math('MULTIPLY', B.math('SUBTRACT', 1.0, vis), 0.6), B.math('MULTIPLY', band, 0.35), clamp=True)
strip_mul = B.math('ADD', B.math('SUBTRACT', 1.0, breakup), B.math('MULTIPLY', breakup, strips))

# --- alpha: the backing thins first, then everything goes with the front
glass = B.math('SUBTRACT', 0.90, B.math('MULTIPLY', v, 0.15))
glass = B.math('MULTIPLY', glass, B.math('ADD', 0.85, B.math('MULTIPLY', B.mr(d, 0.0, 0.12), 0.15)))
glass = B.math('MULTIPLY', B.math('MULTIPLY', glass, scan), B.math('SUBTRACT', 1.0, B.mr(f, 0.0, 0.45)))
lines_a = B.math('MAXIMUM', content, B.math('MULTIPLY', border, 0.9))
alpha = B.math('MAXIMUM', lines_a, glass)
alpha = B.math('MULTIPLY', alpha, B.math('MULTIPLY', vis, strip_mul))
alpha = B.math('MULTIPLY', alpha, flick)
alpha = B.math('MULTIPLY', alpha, B.math('SUBTRACT', 1.0, B.mr(f, 0.93, 1.0)), clamp=True)

# --- colour: card over dark teal glass; the front glows pale cyan
backing = tuple(c * 0.22 for c in DEEP[:3]) + (1.0,)
glass_col = B.mix(B.math('ADD', B.math('MULTIPLY', edge_glow, 0.18), B.math('MULTIPLY', sweep, 0.12), clamp=True), backing, CYAN)
c1 = B.mix(content, glass_col, col)
c2 = B.mix(border, c1, CYAN)
c3 = B.mix(B.math('MULTIPLY', band, 0.55), c2, ICE)
strength = B.math('MULTIPLY', 1.25, B.math('ADD', 1.0, B.math('MULTIPLY', band, 1.6)))
strength = B.math('MULTIPLY', strength, B.math('ADD', 1.0, B.math('MULTIPLY', sweep, 0.25)))

emis = B.n('ShaderNodeEmission'); B.link(c3, emis.inputs['Color']); B.link(strength, emis.inputs['Strength'])
tr = B.n('ShaderNodeBsdfTransparent'); mixs = B.n('ShaderNodeMixShader')
B.link(alpha, mixs.inputs[0]); B.link(tr.outputs[0], mixs.inputs[1]); B.link(emis.outputs[0], mixs.inputs[2])
out = B.n('ShaderNodeOutputMaterial'); B.link(mixs.outputs[0], out.inputs['Surface'])
for i, nd in enumerate(nt.nodes): nd.location = ((i % 14) * 190 - 1400, -(i // 14) * 220)
out.location = (1500, 0); mixs.location = (1300, 0); emis.location = (1100, 0); tr.location = (1100, 160)

# ---------------------------------------------------------------- rays and glow follow the dissolve
def set_maprange(matname, old, new):
    hit = 0
    for nd in bpy.data.materials[matname].node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeMapRange':
            a, b = nd.inputs['From Min'].default_value, nd.inputs['From Max'].default_value
            if abs(a - old[0]) < 1e-4 and abs(b - old[1]) < 1e-4:
                nd.inputs['From Min'].default_value, nd.inputs['From Max'].default_value = new; hit += 1
    return hit
# rays: were gone over fold 0.75-0.97; now fade while the front crosses the lower half
if not set_maprange("Holo_Rays", (0.75, 0.97), (0.35, 0.80)):
    print("WARN rays maprange already patched?")
# glow: soft dim instead of a bright flash
for nd in bpy.data.materials["Holo_SourceGlow"].node_tree.nodes:
    if nd.bl_idname == 'ShaderNodeMath' and nd.operation == 'MULTIPLY' and not nd.inputs[1].is_linked \
            and abs(nd.inputs[1].default_value - 3.0) < 1e-4:
        nd.inputs[1].default_value = 0.4
set_maprange("Holo_SourceGlow", (0.9, 1.0), (0.5, 0.92))      # steady glow dims with the image
set_maprange("Holo_SourceGlow", (0.7, 0.92), (0.65, 0.85))

# ---------------------------------------------------------------- low-poly RSG v2
def linked_mat(name):
    return next(m for m in bpy.data.materials if m.name == name and m.library
                and "ORIGIN_model_DETAILED" in m.library.filepath)
SLOTS = [linked_mat("Component"), linked_mat("Accent Metal.003"), linked_mat("frame.001"), linked_mat("Brushed Copper")]
COMP, ACC, FRAME, COPPER = range(4)

bm = bmesh.new()
def _tag(verts, mi, smooth):
    for fa in {fa for vv in verts for fa in vv.link_faces}:
        fa.material_index = mi; fa.smooth = smooth
def box(c, s, mi, rot=None):
    r = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((*s, 1.0))
    bmesh.ops.transform(bm, matrix=M, verts=r['verts']); _tag(r['verts'], mi, False)
def cyl(c, r, h, axis, mi, seg=16, rot=None):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    a = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ (rot or Matrix()) @ a, verts=res['verts'])
    _tag(res['verts'], mi, True)

# coordinates: ORIGIN_model_DETAILED space, bottom unit (tray floor ~0.44, body 0.723-1.074 / -0.582..-0.206)
Z0 = 0.445
# support table: legs, rails, top plate
TX, TY, TZ = (0.74, 1.06), (-0.57, -0.24), 0.625
for x in TX:
    for y in TY: box((x, y, (Z0 + TZ) / 2), (0.022, 0.022, TZ - Z0), FRAME)
for y in TY: box((sum(TX) / 2, y, Z0 + 0.03), (TX[1] - TX[0], 0.016, 0.016), FRAME)
for x in TX: box((x, sum(TY) / 2, Z0 + 0.03), (0.016, TY[1] - TY[0], 0.016), FRAME)
box((sum(TX) / 2, sum(TY) / 2, TZ + 0.006), (TX[1] - TX[0] + 0.03, TY[1] - TY[0] + 0.03, 0.012), FRAME)
# controller box under the table
box((0.86, -0.33, Z0 + 0.06), (0.16, 0.12, 0.09), ACC)
box((0.86, -0.395, Z0 + 0.06), (0.12, 0.004, 0.05), COMP)             # front panel inset
# angled optics plate with three barrels (lasers / optics)
tilt = Matrix.Rotation(math.radians(-24), 4, 'Y')
box((0.83, -0.40, 0.70), (0.20, 0.22, 0.010), ACC, rot=tilt)
box((0.83, -0.29, 0.68), (0.20, 0.010, 0.10), ACC, rot=tilt)          # side cheek
for i, (y, r, L) in enumerate(((-0.47, 0.016, 0.17), (-0.40, 0.020, 0.20), (-0.33, 0.014, 0.15))):
    c = Vector((0.84, y, 0.735 + i * 0.005))
    cyl(c, r, L, 'X', COMP, rot=tilt)
    for s in (-1, 1):                                                  # end caps
        cyl(c + tilt @ Vector((s * L / 2, 0, 0)), r * 1.25, 0.012, 'X', ACC, rot=tilt)
    cyl(c + Vector((0, 0, -r - 0.012)), 0.006, 0.03, 'Z', ACC, seg=8)  # post under barrel
# vertical chamber tower with collars, central cube with viewports, thin rod on top
TXc, TYc = 0.965, -0.40
cyl((TXc, TYc, 0.79), 0.022, 0.33, 'Z', COMP)
for z in (0.66, 0.70, 0.86, 0.93): cyl((TXc, TYc, z), 0.031, 0.014, 'Z', ACC)
cyl((TXc, TYc, 0.775), 0.030, 0.012, 'Z', COPPER)
box((TXc, TYc, 0.74), (0.065, 0.065, 0.065), COMP)
for ax, dvec in (('X', (1, 0, 0)), ('Y', (0, 1, 0))):
    for s in (-1, 1):
        p = Vector((TXc, TYc, 0.74)) + Vector(dvec) * s * 0.045
        cyl(p, 0.018, 0.03, ax, ACC)
        cyl(Vector((TXc, TYc, 0.74)) + Vector(dvec) * s * 0.061, 0.023, 0.006, ax, COMP)
box((TXc, TYc, 0.965), (0.05, 0.05, 0.03), ACC)
cyl((TXc, TYc, 1.00), 0.0025, 0.07, 'Z', COMP, seg=6)
# square frame around the tower
for x in (TXc - 0.06, TXc + 0.06):
    for y in (TYc - 0.06, TYc + 0.06): box((x, y, 0.75), (0.012, 0.012, 0.25), FRAME)
for z in (0.64, 0.87):
    for y in (TYc - 0.06, TYc + 0.06): box((TXc, y, z), (0.13, 0.012, 0.012), FRAME)
    for x in (TXc - 0.06, TXc + 0.06): box((x, TYc, z), (0.012, 0.13, 0.012), FRAME)
# horizontal arm from the tower to the optics, with a small mount and knobs
box((0.90, -0.40, 0.80), (0.12, 0.016, 0.016), ACC)
box((0.88, -0.40, 0.79), (0.03, 0.035, 0.035), COMP)
for (x, y, z) in ((1.00, -0.47, 0.66), (0.93, -0.33, 0.66), (1.03, -0.36, 0.86)):
    cyl((x, y, z), 0.008, 0.012, 'Y', COPPER, seg=10)
# a bent cable (tube) from the controller up to the tower
for i in range(6):
    a = i / 5
    p = Vector((0.88 + a * 0.08, -0.30, Z0 + 0.1 + math.sin(a * math.pi / 2) * 0.2))
    cyl(p, 0.005, 0.05, 'Z', FRAME, seg=8, rot=Matrix.Rotation(-a * 0.9, 4, 'Y'))

me = bpy.data.meshes.get("RSG_LowPoly")
bm.to_mesh(me); bm.free()
me.materials.clear()
for m in SLOTS: me.materials.append(m)
print("RSG_LowPoly faces", len(me.polygons))
for nm in ("RSG_LowPoly_Metal", "RSG_LowPoly_Dark"):
    m = bpy.data.materials.get(nm)
    if m and m.users == 0: bpy.data.materials.remove(m)

bpy.ops.wm.save_mainfile()
print("SAVED", bpy.data.filepath)
