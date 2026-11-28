"""SH_20 v06: hologram material, projector rays and fold-off animation.

Run once on sh_20_05.blend (the user's file) -> saves sh_20_06.blend.
    blender -b sh_20_05.blend --python sh20_v06_hologram_build.py

Do NOT re-run over a hand-edited v06: it rebuilds the HOLO objects and the
architecture-flat material from scratch.

Everything is driven by two custom properties on the empty HOLO_Emitter:
    ["holo"]  0 = plain flat card (matches the end of SH_18), 1 = full hologram
    ["fold"]  0 = hologram on, 1 = folded away into the emitter
Move HOLO_Emitter to wherever the vacuum chamber's aperture ends up: the
fold target, the rays and the source glow all follow it live.
"""
import bpy, math

# ---------------------------------------------------------------- parameters
CARD_OBJ       = "architecture-flat"
CARD_FRAMES    = 123          # length of architecture-flat.mp4
CARD_FRAME_AT_1 = 50          # card frame shown on scene frame 1 (user)
HOLO_RAMP      = (1, 16)      # flat card -> hologram (card frames 50 -> 65)
FOLD_RANGE     = (150, 190)   # hologram folds into the emitter
EMITTER_LOC    = (-0.30, -0.62, 0.86)   # guess: left cabinet blank space, chamber slid out
SLIT_WIDTH     = 0.20         # width of the projector aperture (m)
OLD_PLACEHOLDERS = ["PS_Standbild_01", "Plane.019"]

scene = bpy.context.scene

# ---------------------------------------------------------------- colours
def brand(hexstr):
    """sRGB hex -> linear, converted to ACEScg if that's the working space."""
    h = hexstr.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    if 'ACES' in bpy.data.colorspace.working_space:
        m = ((0.6131, 0.3395, 0.0474), (0.0702, 0.9164, 0.0134), (0.0206, 0.1096, 0.8698))
        c = [sum(m[r][k] * c[k] for k in range(3)) for r in range(3)]
    return (*c, 1.0)

CYAN  = brand("#4DDDEC")   # logo cyan
ICE   = brand("#A9ECFC")   # P.2975 pale blue
TEAL  = brand("#165065")   # P.548 deep teal (panel fill)

# ---------------------------------------------------------------- helpers
def add_driver_prop(id_block, path, target, prop, index=-1):
    fc = id_block.driver_add(path, index) if index >= 0 else id_block.driver_add(path)
    d = fc.driver
    d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'var'; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'OBJECT'; v.targets[0].id = target
    v.targets[0].data_path = f'["{prop}"]'
    d.expression = 'var'
    return fc

def add_driver_frame(id_block, path):
    fc = id_block.driver_add(path)
    fc.driver.type = 'SCRIPTED'
    fc.driver.expression = 'frame'
    return fc

class NT:
    """Tiny node-building helper."""
    def __init__(self, tree): self.t = tree; self.x = 0
    def n(self, typ, loc=None, **props):
        node = self.t.nodes.new(typ)
        for k, v in props.items(): setattr(node, k, v)
        if loc: node.location = loc
        return node
    def link(self, a, b): self.t.links.new(a, b)
    def math(self, op, a, b=None, clamp=False, loc=None):
        m = self.n('ShaderNodeMath', loc, operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.link(v, m.inputs[i])
        return m.outputs[0]
    def mr(self, val, a, b, interp='SMOOTHSTEP', to=(0.0, 1.0), loc=None):
        m = self.n('ShaderNodeMapRange', loc, interpolation_type=interp, clamp=True)
        if isinstance(val, (int, float)): m.inputs['Value'].default_value = val
        else: self.link(val, m.inputs['Value'])
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        m.inputs['To Min'].default_value = to[0]; m.inputs['To Max'].default_value = to[1]
        return m.outputs['Result']
    def value(self, name, v=0.0, loc=None):
        node = self.n('ShaderNodeValue', loc); node.name = node.label = name
        node.outputs[0].default_value = v
        return node

# ---------------------------------------------------------------- collection
coll = bpy.data.collections.get("HOLO") or bpy.data.collections.new("HOLO")
if coll.name not in scene.collection.children:
    scene.collection.children.link(coll)

def fresh_object(name, data=None):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    o = bpy.data.objects.new(name, data)
    coll.objects.link(o)
    return o

# ---------------------------------------------------------------- control empty
emitter = fresh_object("HOLO_Emitter")
emitter.empty_display_type = 'SPHERE'; emitter.empty_display_size = 0.05
emitter.location = EMITTER_LOC
emitter["holo"] = 0.0
emitter["fold"] = 0.0
for p in ("holo", "fold"):
    emitter.id_properties_ui(p).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)

emitter["holo"] = 0.0; emitter.keyframe_insert('["holo"]', frame=HOLO_RAMP[0])
emitter["holo"] = 1.0; emitter.keyframe_insert('["holo"]', frame=HOLO_RAMP[1])
emitter["fold"] = 0.0; emitter.keyframe_insert('["fold"]', frame=FOLD_RANGE[0])
emitter["fold"] = 1.0; emitter.keyframe_insert('["fold"]', frame=FOLD_RANGE[1])
# fold: linear keys, the easing lives in the node groups
def _fcurves(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
for fc in _fcurves(emitter.animation_data.action):
    if fc.data_path == '["fold"]':
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ---------------------------------------------------------------- hologram material
card = bpy.data.objects[CARD_OBJ]
# mesh size in local units (plane in local XY)
xs = [v.co.x for v in card.data.vertices]; ys = [v.co.y for v in card.data.vertices]
W, H = max(xs) - min(xs), max(ys) - min(ys)

old_mat = card.data.materials[0] if card.data.materials else None
movie = None
if old_mat and old_mat.use_nodes:
    for nd in old_mat.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image: movie = nd.image
if old_mat: old_mat.use_fake_user = True   # keep the user's original

mat = bpy.data.materials.get("Holo_Architecture") or bpy.data.materials.new("Holo_Architecture")
mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
B = NT(nt)

out = B.n('ShaderNodeOutputMaterial', (1800, 0))
v_fold = B.value("Fold", 0, (-1400, -500)); add_driver_prop(nt, 'nodes["Fold"].outputs[0].default_value', emitter, 'fold')
v_holo = B.value("Holo", 0, (-1400, -600)); add_driver_prop(nt, 'nodes["Holo"].outputs[0].default_value', emitter, 'holo')
v_time = B.value("Time", 0, (-1400, -700)); add_driver_frame(nt, 'nodes["Time"].outputs[0].default_value')
fold, holo, t = v_fold.outputs[0], v_holo.outputs[0], v_time.outputs[0]

tc = B.n('ShaderNodeTexCoord', (-1400, 200))
sep = B.n('ShaderNodeSeparateXYZ', (-1200, 200)); B.link(tc.outputs['UV'], sep.inputs[0])
u, v = sep.outputs[0], sep.outputs[1]

img = B.n('ShaderNodeTexImage', (-1200, 500))
img.image = movie
img.extension = 'CLIP'
iu = img.image_user
iu.frame_duration = CARD_FRAMES
iu.frame_start = 1 - (CARD_FRAME_AT_1 - 1)   # scene 1 -> card frame 50
iu.frame_offset = 0
iu.use_cyclic = True
iu.use_auto_refresh = True
B.link(tc.outputs['UV'], img.inputs['Vector'])
col = img.outputs['Color']
luma = B.n('ShaderNodeRGBToBW', (-900, 500)); B.link(col, luma.inputs[0]); luma = luma.outputs[0]

# content alpha: black = see-through, lines/glyphs = solid
content = B.mr(luma, 0.035, 0.28, 'LINEAR', loc=(-700, 500))

# distance to panel edge in metres
du  = B.math('MINIMUM', B.math('MULTIPLY', u, W), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, u), W))
dv  = B.math('MINIMUM', B.math('MULTIPLY', v, H), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, v), H))
d   = B.math('MINIMUM', du, dv)
border = B.math('SUBTRACT', 1.0, B.mr(d, 0.0015, 0.0045))        # hairline frame
edge_glow = B.math('MULTIPLY', B.math('SUBTRACT', 1.0, B.mr(d, 0.0, 0.08)), 0.12)

# scanlines (fine, drifting slowly upward)
scan_ph = B.math('MULTIPLY', B.math('ADD', B.math('MULTIPLY', v, H * 110.0), B.math('MULTIPLY', t, 0.05)), 2 * math.pi)
scan = B.math('ADD', B.math('MULTIPLY', B.math('SINE', scan_ph), 0.12), 0.88)

# a soft brightness band sweeping up every 4 s
sweep_ph = B.math('FRACT', B.math('DIVIDE', t, 100.0))
sweep_pos = B.math('SUBTRACT', B.math('MULTIPLY', sweep_ph, 1.6), 0.3)
sweep = B.math('EXPONENT', B.math('MULTIPLY', B.math('POWER', B.math('MULTIPLY', B.math('SUBTRACT', v, sweep_pos), 7.0), 2.0), -1.0))

# flicker: subtle while on, stronger glitch while folding
noise = B.n('ShaderNodeTexNoise', (-900, -800), noise_dimensions='1D')
noise.inputs['Scale'].default_value = 1.0; noise.inputs['Detail'].default_value = 3.0
B.link(B.math('MULTIPLY', t, 0.35), noise.inputs['W'])
fold_glitch = B.math('MULTIPLY', B.mr(fold, 0.0, 0.15), B.math('SUBTRACT', 1.0, B.mr(fold, 0.6, 0.9)))
flick_amt = B.math('ADD', 0.08, B.math('MULTIPLY', fold_glitch, 0.55))
flick = B.math('SUBTRACT', 1.0, B.math('MULTIPLY', B.mr(noise.outputs['Fac'], 0.35, 0.7, 'LINEAR'), flick_amt), clamp=True)

# panel is a touch denser near the bottom (the projector side)
vgrad = B.math('SUBTRACT', 1.0, B.math('MULTIPLY', v, 0.3))

body = B.math('MAXIMUM', content, 0.05)                           # faint glass fill
body = B.math('MULTIPLY', B.math('MULTIPLY', body, scan), vgrad)
body = B.math('ADD', body, B.math('MULTIPLY', sweep, B.math('ADD', B.math('MULTIPLY', content, 0.35), 0.03)))
holo_a = B.math('ADD', B.math('ADD', body, B.math('MULTIPLY', border, 0.7)), edge_glow)
holo_a = B.math('MULTIPLY', holo_a, flick, clamp=True)

# blend flat card -> hologram, then fade out at the very end of the fold
alpha = B.math('ADD', B.math('MULTIPLY', B.math('SUBTRACT', 1.0, holo), 1.0), B.math('MULTIPLY', holo, holo_a))
alpha = B.math('MULTIPLY', alpha, B.math('SUBTRACT', 1.0, B.mr(fold, 0.88, 0.995)), clamp=True)

# colour: card colours, lifted toward pale cyan; frame lines in logo cyan
tint = B.n('ShaderNodeMix', (300, 400), data_type='RGBA', blend_type='MULTIPLY')
tint.inputs['Factor'].default_value = 1.0
tint.inputs[6].default_value = ICE
lum_rgb = B.n('ShaderNodeCombineColor', (100, 500))
for i in range(3): B.link(luma, lum_rgb.inputs[i])
B.link(lum_rgb.outputs[0], tint.inputs[7])
mixcol = B.n('ShaderNodeMix', (500, 400), data_type='RGBA')
B.link(B.math('MULTIPLY', holo, 0.35), mixcol.inputs['Factor'])
B.link(col, mixcol.inputs[6]); B.link(tint.outputs[2], mixcol.inputs[7])
edgecol = B.n('ShaderNodeMix', (700, 400), data_type='RGBA')
B.link(B.math('MULTIPLY', B.math('MAXIMUM', border, B.math('MULTIPLY', edge_glow, 2.0)), holo, clamp=True), edgecol.inputs['Factor'])
B.link(mixcol.outputs[2], edgecol.inputs[6]); edgecol.inputs[7].default_value = CYAN
# where the panel is only "glass", give it the deep-teal fill colour
fillcol = B.n('ShaderNodeMix', (900, 400), data_type='RGBA')
B.link(B.math('MULTIPLY', B.math('SUBTRACT', 1.0, content), B.math('MULTIPLY', holo, B.math('SUBTRACT', 1.0, border))), fillcol.inputs['Factor'])
B.link(edgecol.outputs[2], fillcol.inputs[6]); fillcol.inputs[7].default_value = TEAL

# strength: 1.0 = flat card match; hologram a little hotter; flare as it folds
fold_bright = B.math('MULTIPLY', B.mr(fold, 0.15, 0.6), B.math('SUBTRACT', 1.0, B.mr(fold, 0.9, 1.0)))
strength = B.math('ADD', 1.0, B.math('MULTIPLY', holo, 0.5))
strength = B.math('MULTIPLY', strength, B.math('ADD', 1.0, B.math('MULTIPLY', fold_bright, 3.0)))
strength = B.math('MULTIPLY', strength, B.math('ADD', 1.0, B.math('MULTIPLY', sweep, B.math('MULTIPLY', holo, 0.5))))

emis = B.n('ShaderNodeEmission', (1300, 100))
B.link(fillcol.outputs[2], emis.inputs['Color']); B.link(strength, emis.inputs['Strength'])
transp = B.n('ShaderNodeBsdfTransparent', (1300, 250))
mix = B.n('ShaderNodeMixShader', (1550, 100))
B.link(alpha, mix.inputs[0]); B.link(transp.outputs[0], mix.inputs[1]); B.link(emis.outputs[0], mix.inputs[2])
B.link(mix.outputs[0], out.inputs['Surface'])

card.data.materials.clear(); card.data.materials.append(mat)
card.visible_shadow = False          # a hologram casts no shadow
card.visible_volume_scatter = False

# ---------------------------------------------------------------- fold node group (on the card)
def gn_tree(name):
    ng = bpy.data.node_groups.get(name)
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    return ng

fold_ng = gn_tree("HOLO_Fold")
s_fold = fold_ng.interface.new_socket('Fold', in_out='INPUT', socket_type='NodeSocketFloat')
s_fold.min_value, s_fold.max_value = 0.0, 1.0
s_emit = fold_ng.interface.new_socket('Emitter', in_out='INPUT', socket_type='NodeSocketObject')
G = NT(fold_ng)
gi = G.n('NodeGroupInput', (-1000, 0)); go = G.n('NodeGroupOutput', (800, 0))
oi = G.n('GeometryNodeObjectInfo', (-800, -300)); oi.transform_space = 'RELATIVE'
G.link(gi.outputs['Emitter'], oi.inputs['Object'])
e = G.n('ShaderNodeSeparateXYZ', (-600, -300)); G.link(oi.outputs['Location'], e.inputs[0])
pos = G.n('GeometryNodeInputPosition', (-800, 200))
p = G.n('ShaderNodeSeparateXYZ', (-600, 200)); G.link(pos.outputs[0], p.inputs[0])
f = gi.outputs['Fold']
# phase 1: squash vertically onto the emitter's height (folds down into the chamber)
f1 = G.mr(f, 0.0, 0.55, 'SMOOTHERSTEP')
sy = G.math('SUBTRACT', 1.0, G.math('MULTIPLY', f1, 0.985))
# phase 2: the bright line collapses sideways and in depth into the aperture
f2 = G.mr(f, 0.4, 1.0, 'SMOOTHERSTEP')
sxz = G.math('SUBTRACT', 1.0, f2)
def toward(c, ec, s):
    return G.math('ADD', ec, G.math('MULTIPLY', G.math('SUBTRACT', c, ec), s))
cx = toward(p.outputs[0], e.outputs[0], sxz)
cy = toward(p.outputs[1], e.outputs[1], sy)     # local Y = world up
cz = toward(p.outputs[2], e.outputs[2], sxz)
comb = G.n('ShaderNodeCombineXYZ', (300, 100))
G.link(cx, comb.inputs[0]); G.link(cy, comb.inputs[1]); G.link(cz, comb.inputs[2])
sp = G.n('GeometryNodeSetPosition', (550, 0))
G.link(gi.outputs['Geometry'], sp.inputs['Geometry']); G.link(comb.outputs[0], sp.inputs['Position'])
G.link(sp.outputs[0], go.inputs['Geometry'])

for m in [m for m in card.modifiers if m.name == "HOLO_Fold"]: card.modifiers.remove(m)
mod = card.modifiers.new("HOLO_Fold", 'NODES'); mod.node_group = fold_ng
ins = mod.properties.inputs
def sock_id(ng, name):
    return next(it.identifier for it in ng.interface.items_tree if getattr(it, 'in_out', '') == 'INPUT' and it.name == name)
getattr(ins, sock_id(fold_ng, 'Emitter')).value = emitter
add_driver_prop(card, f'modifiers["HOLO_Fold"].properties.inputs.{sock_id(fold_ng, "Fold")}.value', emitter, 'fold')

# ---------------------------------------------------------------- rays material
rmat = bpy.data.materials.get("Holo_Rays") or bpy.data.materials.new("Holo_Rays")
rmat.use_nodes = True
nt = rmat.node_tree; nt.nodes.clear(); R = NT(nt)
r_fold = R.value("Fold", 0, (-1400, -500)); add_driver_prop(nt, 'nodes["Fold"].outputs[0].default_value', emitter, 'fold')
r_holo = R.value("Holo", 0, (-1400, -600)); add_driver_prop(nt, 'nodes["Holo"].outputs[0].default_value', emitter, 'holo')
r_time = R.value("Time", 0, (-1400, -700)); add_driver_frame(nt, 'nodes["Time"].outputs[0].default_value')
uva = R.n('ShaderNodeAttribute', (-1400, 200)); uva.attribute_name = 'holo_uv'
sha = R.n('ShaderNodeAttribute', (-1400, 0)); sha.attribute_name = 'sheet'
rs = R.n('ShaderNodeSeparateXYZ', (-1200, 200)); R.link(uva.outputs['Vector'], rs.inputs[0])
ru, rv = rs.outputs[0], rs.outputs[1]
sheet = sha.outputs['Fac']
rt = r_time.outputs[0]
def streak(freq, seed, lo, hi, drift):
    nz = R.n('ShaderNodeTexNoise', noise_dimensions='2D')
    nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 1.0
    vec = R.n('ShaderNodeCombineXYZ')
    R.link(R.math('MULTIPLY', ru, freq), vec.inputs[0])
    R.link(R.math('ADD', R.math('MULTIPLY', sheet, 7.3 + seed), R.math('MULTIPLY', rt, drift)), vec.inputs[1])
    R.link(vec.outputs[0], nz.inputs['Vector'])
    return R.mr(nz.outputs['Fac'], lo, hi)
s1 = streak(28.0, 0.0, 0.45, 0.75, 0.012)
s2 = streak(110.0, 3.1, 0.5, 0.8, 0.03)
streaks = R.math('ADD', 0.12, R.math('ADD', R.math('MULTIPLY', s1, 0.6), R.math('MULTIPLY', s2, 0.45)))
along = R.math('POWER', R.math('SUBTRACT', 1.0, rv), 0.7)                      # brightest at the source
along = R.math('MULTIPLY', along, R.math('ADD', 0.35, R.math('MULTIPLY', R.mr(rv, 0.0, 0.03), 0.65)))
along = R.math('MULTIPLY', along, R.math('SUBTRACT', 1.0, R.math('MULTIPLY', R.mr(rv, 0.8, 1.0), 0.5)))
edge = R.math('MULTIPLY', R.mr(ru, 0.0, 0.15), R.math('SUBTRACT', 1.0, R.mr(ru, 0.85, 1.0)))
ra = R.math('MULTIPLY', R.math('MULTIPLY', streaks, along), edge)
r_on = R.math('MULTIPLY', r_holo.outputs[0], R.math('SUBTRACT', 1.0, R.mr(r_fold.outputs[0], 0.75, 0.97)))
ra = R.math('MULTIPLY', ra, r_on)
rcol = R.n('ShaderNodeMix', (300, 300), data_type='RGBA')
R.link(rv, rcol.inputs['Factor']); rcol.inputs[6].default_value = ICE; rcol.inputs[7].default_value = CYAN
r_emis = R.n('ShaderNodeEmission', (600, 100))
R.link(rcol.outputs[2], r_emis.inputs['Color']); R.link(R.math('MULTIPLY', ra, 2.2), r_emis.inputs['Strength'])
r_tr = R.n('ShaderNodeBsdfTransparent', (600, 250))
r_add = R.n('ShaderNodeAddShader', (850, 150))
R.link(r_tr.outputs[0], r_add.inputs[0]); R.link(r_emis.outputs[0], r_add.inputs[1])
r_out = R.n('ShaderNodeOutputMaterial', (1100, 150)); R.link(r_add.outputs[0], r_out.inputs['Surface'])

# ---------------------------------------------------------------- rays geometry
rays_ng = gn_tree("HOLO_Rays")
for nm, typ in (('Hologram', 'NodeSocketObject'), ('Emitter', 'NodeSocketObject'), ('Slit Width', 'NodeSocketFloat')):
    rays_ng.interface.new_socket(nm, in_out='INPUT', socket_type=typ)
Rg = NT(rays_ng)
gi = Rg.n('NodeGroupInput', (-1600, 0)); go = Rg.n('NodeGroupOutput', (1400, 0))
oh = Rg.n('GeometryNodeObjectInfo', (-1400, 300)); oh.transform_space = 'RELATIVE'
Rg.link(gi.outputs['Hologram'], oh.inputs['Object'])
bb = Rg.n('GeometryNodeBoundBox', (-1200, 300)); Rg.link(oh.outputs['Geometry'], bb.inputs[0])
mn = Rg.n('ShaderNodeSeparateXYZ', (-1000, 400)); Rg.link(bb.outputs['Min'], mn.inputs[0])
mx = Rg.n('ShaderNodeSeparateXYZ', (-1000, 200)); Rg.link(bb.outputs['Max'], mx.inputs[0])
oe = Rg.n('GeometryNodeObjectInfo', (-1400, -200)); oe.transform_space = 'RELATIVE'
Rg.link(gi.outputs['Emitter'], oe.inputs['Object'])
es = Rg.n('ShaderNodeSeparateXYZ', (-1200, -200)); Rg.link(oe.outputs['Location'], es.inputs[0])
top_y = Rg.math('MULTIPLY', Rg.math('ADD', mn.outputs[1], mx.outputs[1]), 0.5)
join = Rg.n('GeometryNodeJoinGeometry', (1000, 0))
SHEETS = [(-1, 0.000), (0, 0.37), (1, 0.71)]
for k, seed in SHEETS:
    grid = Rg.n('GeometryNodeMeshGrid')
    grid.inputs['Size X'].default_value = 1.0; grid.inputs['Size Y'].default_value = 1.0
    grid.inputs['Vertices X'].default_value = 48; grid.inputs['Vertices Y'].default_value = 2
    gp = Rg.n('GeometryNodeInputPosition'); gs = Rg.n('ShaderNodeSeparateXYZ'); Rg.link(gp.outputs[0], gs.inputs[0])
    uu = Rg.math('ADD', gs.outputs[0], 0.5); vv = Rg.math('ADD', gs.outputs[1], 0.5)
    # bottom: the aperture slit at the emitter
    bx = Rg.math('ADD', es.outputs[0], Rg.math('MULTIPLY', Rg.math('SUBTRACT', uu, 0.5), gi.outputs['Slit Width']))
    by = Rg.math('ADD', es.outputs[1], k * 0.010)
    bz = es.outputs[2]
    # top: the hologram's bottom edge (follows the fold automatically)
    tx = Rg.math('ADD', mn.outputs[0], Rg.math('MULTIPLY', uu, Rg.math('SUBTRACT', mx.outputs[0], mn.outputs[0])))
    ty = Rg.math('ADD', top_y, k * 0.025)
    tz = Rg.math('ADD', mn.outputs[2], 0.003)
    def lerp(a, b): return Rg.math('ADD', a, Rg.math('MULTIPLY', Rg.math('SUBTRACT', b, a), vv))
    c = Rg.n('ShaderNodeCombineXYZ')
    Rg.link(lerp(bx, tx), c.inputs[0]); Rg.link(lerp(by, ty), c.inputs[1]); Rg.link(lerp(bz, tz), c.inputs[2])
    uvc = Rg.n('ShaderNodeCombineXYZ'); Rg.link(uu, uvc.inputs[0]); Rg.link(vv, uvc.inputs[1])
    st_uv = Rg.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT')
    st_uv.inputs['Name'].default_value = 'holo_uv'
    Rg.link(grid.outputs['Mesh'], st_uv.inputs['Geometry']); Rg.link(uvc.outputs[0], st_uv.inputs['Value'])
    st_sh = Rg.n('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT')
    st_sh.inputs['Name'].default_value = 'sheet'; st_sh.inputs['Value'].default_value = seed
    Rg.link(st_uv.outputs[0], st_sh.inputs['Geometry'])
    sp = Rg.n('GeometryNodeSetPosition'); Rg.link(st_sh.outputs[0], sp.inputs['Geometry']); Rg.link(c.outputs[0], sp.inputs['Position'])
    Rg.link(sp.outputs[0], join.inputs[0])
sm = Rg.n('GeometryNodeSetMaterial', (1200, 0)); sm.inputs['Material'].default_value = rmat
Rg.link(join.outputs[0], sm.inputs['Geometry']); Rg.link(sm.outputs[0], go.inputs['Geometry'])

rays_me = bpy.data.meshes.new("HOLO_Rays")
rays = fresh_object("HOLO_Rays", rays_me)
rays_me.materials.append(rmat)
rmod = rays.modifiers.new("HOLO_Rays", 'NODES'); rmod.node_group = rays_ng
rins = rmod.properties.inputs
getattr(rins, sock_id(rays_ng, 'Hologram')).value = card
getattr(rins, sock_id(rays_ng, 'Emitter')).value = emitter
getattr(rins, sock_id(rays_ng, 'Slit Width')).value = SLIT_WIDTH

# ---------------------------------------------------------------- source glow (billboard at the aperture)
gmat = bpy.data.materials.get("Holo_SourceGlow") or bpy.data.materials.new("Holo_SourceGlow")
gmat.use_nodes = True
nt = gmat.node_tree; nt.nodes.clear(); Gm = NT(nt)
g_fold = Gm.value("Fold"); add_driver_prop(nt, 'nodes["Fold"].outputs[0].default_value', emitter, 'fold')
g_holo = Gm.value("Holo"); add_driver_prop(nt, 'nodes["Holo"].outputs[0].default_value', emitter, 'holo')
gtc = Gm.n('ShaderNodeTexCoord'); gsep = Gm.n('ShaderNodeSeparateXYZ'); Gm.link(gtc.outputs['Generated'], gsep.inputs[0])
dx = Gm.math('SUBTRACT', gsep.outputs[0], 0.5); dy = Gm.math('SUBTRACT', gsep.outputs[1], 0.5)
r2 = Gm.math('ADD', Gm.math('MULTIPLY', dx, dx), Gm.math('MULTIPLY', dy, dy))
core = Gm.math('EXPONENT', Gm.math('MULTIPLY', r2, -260.0))
halo = Gm.math('MULTIPLY', Gm.math('EXPONENT', Gm.math('MULTIPLY', r2, -30.0)), 0.25)
shape = Gm.math('ADD', core, halo)
gf = g_fold.outputs[0]
steady = Gm.math('MULTIPLY', Gm.math('MULTIPLY', g_holo.outputs[0], 0.6), Gm.math('SUBTRACT', 1.0, Gm.mr(gf, 0.9, 1.0)))
flash = Gm.math('MULTIPLY', Gm.mr(gf, 0.7, 0.92), Gm.math('SUBTRACT', 1.0, Gm.mr(gf, 0.92, 1.0)))
amt = Gm.math('ADD', steady, Gm.math('MULTIPLY', flash, 3.0))
ge = Gm.n('ShaderNodeEmission'); ge.inputs['Color'].default_value = ICE
Gm.link(Gm.math('MULTIPLY', Gm.math('MULTIPLY', shape, amt), 4.0), ge.inputs['Strength'])
gtr = Gm.n('ShaderNodeBsdfTransparent'); gadd = Gm.n('ShaderNodeAddShader')
Gm.link(gtr.outputs[0], gadd.inputs[0]); Gm.link(ge.outputs[0], gadd.inputs[1])
gout = Gm.n('ShaderNodeOutputMaterial'); Gm.link(gadd.outputs[0], gout.inputs['Surface'])

gme = bpy.data.meshes.new("HOLO_SourceGlow")
s = 0.18
gme.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
glow = fresh_object("HOLO_SourceGlow", gme)
gme.materials.append(gmat)
glow.parent = emitter
tr = glow.constraints.new('TRACK_TO'); tr.target = scene.camera
tr.track_axis = 'TRACK_Z'; tr.up_axis = 'UP_Y'

for o in (rays, glow):
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_volume_scatter = False
    o.visible_transmission = True; o.visible_glossy = True; o.visible_camera = True

# ---------------------------------------------------------------- retire the old placeholder
for nm in OLD_PLACEHOLDERS:
    o = bpy.data.objects.get(nm)
    if o: o.hide_render = True; o.hide_viewport = True

out_path = bpy.path.abspath("//sh_20_06.blend")
bpy.ops.wm.save_as_mainfile(filepath=out_path, relative_remap=True)
print("SAVED", out_path)
