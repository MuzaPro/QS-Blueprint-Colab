"""SH_20 v08: everything tucked away by frame 100, door closes after the
chamber slides in, a more readable hologram, subtler rays, and low-poly RSG
units in every RackUnit server.

Run once on sh_20_07.blend -> saves sh_20_08.blend.
    blender -b sh_20_07.blend --python sh20_v08_build.py
Don't re-run over a hand-edited v08. Holo_Architecture is rebuilt here
(this script is now the source of truth for that material).
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

FOLD = (36, 64)          # hologram folds into the chamber
SLIDE_IN = (64, 82)      # chamber slides back into the server
DOOR = (82, 100)         # server door closes (was 37-72)
RAYS_STRENGTH = 0.9      # was 2.2
GLOW_STRENGTH = 2.0      # was 4.0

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

def retime(obj, mapping, path=None):
    """Move keys: mapping {old_frame: new_frame}; handles move with the key."""
    for fc in fcurves_of(obj.animation_data.action):
        if path and fc.data_path != path: continue
        for k in fc.keyframe_points:
            f = round(k.co[0])
            if f in mapping:
                d = mapping[f] - k.co[0]
                k.co[0] += d; k.handle_left[0] += d; k.handle_right[0] += d
        fc.update()

# ---------------------------------------------------------------- timing
retime(emitter, {150: FOLD[0], 190: FOLD[1]}, '["fold"]')
retime(bpy.data.objects["RSG_Bottom_Rail"], {195: SLIDE_IN[0], 225: SLIDE_IN[1]})
retime(bpy.data.objects["Fridge Door"], {37: DOOR[0], 72: DOOR[1]})

# ---------------------------------------------------------------- helpers (as in v06)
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
    def n(self, typ, loc=None, **props):
        node = self.t.nodes.new(typ)
        for k, v in props.items(): setattr(node, k, v)
        if loc: node.location = loc
        return node
    def link(self, a, b): self.t.links.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: self.link(v, m.inputs[i])
        return m.outputs[0]
    def mr(self, val, a, b, interp='SMOOTHSTEP'):
        m = self.n('ShaderNodeMapRange', interpolation_type=interp, clamp=True)
        if isinstance(val, (int, float)): m.inputs['Value'].default_value = val
        else: self.link(val, m.inputs['Value'])
        m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b
        return m.outputs['Result']
    def mix(self, fac, a, b):
        m = self.n('ShaderNodeMix', data_type='RGBA')
        for sock, v in ((m.inputs['Factor'], fac), (m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, tuple): sock.default_value = v
            else: self.link(v, sock)
        return m.outputs[2]
    def value(self, name):
        node = self.n('ShaderNodeValue'); node.name = node.label = name; return node.outputs[0]

# ---------------------------------------------------------------- hologram material v08: readable
mat = bpy.data.materials["Holo_Architecture"]
movie = next(nd.image for nd in mat.node_tree.nodes if nd.type == 'TEX_IMAGE')
nt = mat.node_tree
if nt.animation_data:
    for fc in list(nt.animation_data.drivers): nt.animation_data.drivers.remove(fc)
nt.nodes.clear(); B = NT(nt)
xs = [v.co.x for v in card.data.vertices]; ys = [v.co.y for v in card.data.vertices]
W, H = max(xs) - min(xs), max(ys) - min(ys)

fold = B.value("Fold"); add_driver_prop(nt, 'nodes["Fold"].outputs[0].default_value', emitter, 'fold')
t = B.value("Time"); add_driver_frame(nt, 'nodes["Time"].outputs[0].default_value')
tc = B.n('ShaderNodeTexCoord')
sep = B.n('ShaderNodeSeparateXYZ'); B.link(tc.outputs['UV'], sep.inputs[0]); u, v = sep.outputs[0], sep.outputs[1]
img = B.n('ShaderNodeTexImage'); img.image = movie; img.extension = 'CLIP'
iu = img.image_user; iu.frame_duration = 123; iu.frame_start = -48; iu.frame_offset = 0
iu.use_cyclic = True; iu.use_auto_refresh = True
B.link(tc.outputs['UV'], img.inputs['Vector'])
col = img.outputs['Color']
lumn = B.n('ShaderNodeRGBToBW'); B.link(col, lumn.inputs[0]); luma = lumn.outputs[0]
content = B.mr(luma, 0.035, 0.25, 'LINEAR')

du = B.math('MINIMUM', B.math('MULTIPLY', u, W), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, u), W))
dv = B.math('MINIMUM', B.math('MULTIPLY', v, H), B.math('MULTIPLY', B.math('SUBTRACT', 1.0, v), H))
d = B.math('MINIMUM', du, dv)
border = B.math('SUBTRACT', 1.0, B.mr(d, 0.0015, 0.0045))
edge_glow = B.math('SUBTRACT', 1.0, B.mr(d, 0.0, 0.035))

scan_ph = B.math('MULTIPLY', B.math('ADD', B.math('MULTIPLY', v, H * 110.0), B.math('MULTIPLY', t, 0.05)), 2 * math.pi)
scan = B.math('ADD', B.math('MULTIPLY', B.math('SINE', scan_ph), 0.06), 0.94)          # gentler
sweep_pos = B.math('SUBTRACT', B.math('MULTIPLY', B.math('FRACT', B.math('DIVIDE', t, 100.0)), 1.6), 0.3)
sweep = B.math('EXPONENT', B.math('MULTIPLY', B.math('POWER', B.math('MULTIPLY', B.math('SUBTRACT', v, sweep_pos), 7.0), 2.0), -1.0))

noise = B.n('ShaderNodeTexNoise', noise_dimensions='1D')
noise.inputs['Scale'].default_value = 1.0; noise.inputs['Detail'].default_value = 3.0
B.link(B.math('MULTIPLY', t, 0.35), noise.inputs['W'])
glitch = B.math('MULTIPLY', B.mr(fold, 0.0, 0.15), B.math('SUBTRACT', 1.0, B.mr(fold, 0.6, 0.9)))
flick = B.math('SUBTRACT', 1.0, B.math('MULTIPLY', B.mr(noise.outputs['Fac'], 0.35, 0.7, 'LINEAR'),
                                       B.math('ADD', 0.05, B.math('MULTIPLY', glitch, 0.55))), clamp=True)

# glass backing: dark deep-teal, mostly opaque (readable), thinning toward the top
# and a little toward the edges so it still reads as projected light
glass = B.math('SUBTRACT', 0.90, B.math('MULTIPLY', v, 0.15))
glass = B.math('MULTIPLY', glass, B.math('ADD', 0.85, B.math('MULTIPLY', B.mr(d, 0.0, 0.12), 0.15)))
glass = B.math('MULTIPLY', glass, scan)
alpha = B.math('MAXIMUM', content, glass)
alpha = B.math('MAXIMUM', alpha, B.math('MULTIPLY', border, 0.9))
alpha = B.math('MULTIPLY', alpha, flick, clamp=True)
alpha = B.math('MULTIPLY', alpha, B.math('SUBTRACT', 1.0, B.mr(fold, 0.88, 0.995)), clamp=True)

# colour: card colours over a dark teal backing; soft cyan edge glow and sweep in the glass
backing = tuple(c * 0.22 for c in DEEP[:3]) + (1.0,)
glass_col = B.mix(B.math('ADD', B.math('MULTIPLY', edge_glow, 0.18), B.math('MULTIPLY', sweep, 0.12), clamp=True), backing, CYAN)
c1 = B.mix(content, glass_col, col)
c2 = B.mix(border, c1, CYAN)

fold_bright = B.math('MULTIPLY', B.mr(fold, 0.15, 0.6), B.math('SUBTRACT', 1.0, B.mr(fold, 0.9, 1.0)))
strength = B.math('MULTIPLY', 1.25, B.math('ADD', 1.0, B.math('MULTIPLY', fold_bright, 3.0)))
strength = B.math('MULTIPLY', strength, B.math('ADD', 1.0, B.math('MULTIPLY', sweep, 0.25)))

emis = B.n('ShaderNodeEmission'); B.link(c2, emis.inputs['Color']); B.link(strength, emis.inputs['Strength'])
tr = B.n('ShaderNodeBsdfTransparent'); mixs = B.n('ShaderNodeMixShader')
B.link(alpha, mixs.inputs[0]); B.link(tr.outputs[0], mixs.inputs[1]); B.link(emis.outputs[0], mixs.inputs[2])
out = B.n('ShaderNodeOutputMaterial'); B.link(mixs.outputs[0], out.inputs['Surface'])
# tidy layout
for i, nd in enumerate(nt.nodes): nd.location = ((i % 12) * 200 - 1200, -(i // 12) * 220)
out.location = (1400, 0); mixs.location = (1200, 0); emis.location = (1000, 0); tr.location = (1000, 150)

# ---------------------------------------------------------------- subtler rays and glow
def scale_const(matname, old, new):
    for nd in bpy.data.materials[matname].node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeMath' and nd.operation == 'MULTIPLY' and not nd.inputs[1].is_linked \
                and abs(nd.inputs[1].default_value - old) < 1e-4:
            nd.inputs[1].default_value = new; return True
    raise RuntimeError(f"{matname}: constant {old} not found")
scale_const("Holo_Rays", 2.2, RAYS_STRENGTH)
scale_const("Holo_SourceGlow", 4.0, GLOW_STRENGTH)
# fewer, finer streaks: lower the constant haze floor
for nd in bpy.data.materials["Holo_Rays"].node_tree.nodes:
    if nd.bl_idname == 'ShaderNodeMath' and nd.operation == 'ADD' and not nd.inputs[0].is_linked \
            and abs(nd.inputs[0].default_value - 0.12) < 1e-4:
        nd.inputs[0].default_value = 0.04

# ---------------------------------------------------------------- low-poly RSG for the RackUnit servers
rack = bpy.data.collections["RackUnit"]
unit_srv = bpy.data.objects["ORIGIN-Detailed-LINKING.001"]

def lib_obj(name, libfile):
    return next(o for o in bpy.data.objects if o.name == name and o.library and libfile in o.library.filepath.replace('\\', '/'))
bpy.context.view_layer.update()
rsg_tray = lib_obj("Main-Tray", "ORIGIN_model_DETAILED")
tray_bot = lib_obj("Main-Tray", "ORIGIN_model-for_interactive_Linking")
tray_top = lib_obj("Main-Tray.002", "ORIGIN_model-for_interactive_Linking")

def lp_material(name, base, metal, rough):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Base Color'].default_value = base
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    return m
m_metal = lp_material("RSG_LowPoly_Metal", (0.55, 0.56, 0.58, 1), 1.0, 0.3)
m_dark = lp_material("RSG_LowPoly_Dark", (0.03, 0.03, 0.035, 1), 0.3, 0.45)

# geometry in the DETAILED file's coordinates for the bottom unit (body bbox
# x 0.723-1.074, y -0.582..-0.206, z 0.491-1.004): breadboard, vacuum chamber
# with flanges and viewports, four posts with a top rail, a few modules.
bm = bmesh.new()
def box(c, s, mi):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for vert in r['verts']:
        vert.co = Vector((c[0] + vert.co.x * s[0], c[1] + vert.co.y * s[1], c[2] + vert.co.z * s[2]))
    for f in {f for vert in r['verts'] for f in vert.link_faces}: f.material_index = mi
def cyl(c, r, h, axis, mi, seg=12):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    rot = {'Z': Matrix(), 'X': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'Y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ rot, verts=res['verts'])
    for f in {f for vert in res['verts'] for f in vert.link_faces}: f.material_index = mi
cx, cy = 0.900, -0.400
box((0.911, -0.44, 0.497), (0.44, 0.50, 0.014), 1)                      # breadboard
cyl((cx, cy, 0.70), 0.065, 0.24, 'Z', 0)                               # chamber
for z in (0.585, 0.815): cyl((cx, cy, z), 0.085, 0.02, 'Z', 0)          # flanges
cyl((cx, cy, 0.70), 0.028, 0.30, 'X', 0)                               # viewports
cyl((cx, cy, 0.70), 0.028, 0.28, 'Y', 0)
for px in (0.75, 1.05):
    for py in (-0.55, -0.26): cyl((px, py, 0.725), 0.008, 0.45, 'Z', 0, seg=6)
box((0.90, -0.55, 0.95), (0.32, 0.02, 0.02), 0); box((0.90, -0.26, 0.95), (0.32, 0.02, 0.02), 0)
box((0.78, -0.30, 0.54), (0.09, 0.12, 0.07), 1)                        # laser module
box((1.03, -0.52, 0.55), (0.06, 0.08, 0.10), 1)
box((1.02, -0.30, 0.62), (0.05, 0.05, 0.05), 0)                        # optics mount
cyl((0.77, -0.50, 0.60), 0.02, 0.14, 'Y', 0)                           # beam tube
me = bpy.data.meshes.get("RSG_LowPoly") or bpy.data.meshes.new("RSG_LowPoly")
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(m_metal); me.materials.append(m_dark)

for nm, tray in (("RSG_LowPoly_Bottom", tray_bot), ("RSG_LowPoly_Top", tray_top)):
    o = bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(nm, me); rack.objects.link(o)
    d = tray.matrix_world.translation - rsg_tray.matrix_world.translation
    o.matrix_world = unit_srv.matrix_world @ Matrix.Translation(-unit_srv.instance_collection.instance_offset) @ Matrix.Translation(d)
    o.visible_shadow = True

# sanity: does any RackUnit instance sit on the hero server?
hero = bpy.data.objects["ORIGIN-Detailed-LINKING"].matrix_world.translation
for f in (1, 100, 196):
    scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    near = [i.matrix_world.translation.copy() for i in dg.object_instances
            if i.is_instance and i.parent and i.parent.name == "Plane" and i.object.name == "RSG_LowPoly_Bottom"]
    clash = [p for p in near if (p.xy - Vector((hero.x, hero.y))).length < 0.3]
    print("frame", f, "low-poly units", len(near), "on hero:", len(clash))

out_path = bpy.path.abspath("//sh_20_08.blend")
bpy.ops.wm.save_as_mainfile(filepath=out_path, relative_remap=True)
print("SAVED", out_path)
