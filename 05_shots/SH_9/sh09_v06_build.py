"""SH_9 v06 build: SH_8's wipe chip becomes SH_9's opening chip, so the cut is seamless.

  blender -b --factory-startup SH_09_factory_lights_reveal_v05.blend --python sh09_v06_build.py -- [sh8.blend] [out.blend]

Opens v05 (never re-run over a hand-edited v06). From SH_8 v13 it appends the wipe die
(QS8_Die_Wipe_mesh + materials), fits it into chip-copy's chip footprint and swaps chip-copy's mesh
(the old mesh is kept with a fake user). It also rebuilds SH_8's reflection card around SH_9's
camera so the chip face looks the same on both sides of the cut. Nothing else in SH_9 changes:
chip-copy's animation, the camera and the lights are untouched.

Reads ../SH_8/sh09_handoff.json and ../SH_8/sh08_wipe_handoff.json (written by the SH_8 scripts).
"""
import bpy, bmesh, json, os, sys, math
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HERE = os.path.dirname(bpy.data.filepath)
SH8 = os.path.normpath(os.path.join(HERE, '..', 'SH_8'))
blends = [a for a in ARGS if a.endswith('.blend')]
SRC = blends[0] if blends else os.path.join(SH8, 'SH_8_Why_Neither_Platform_Gets_There_Alone_13.blend')
OUT = blends[1] if len(blends) > 1 else os.path.join(HERE, 'SH_09_factory_lights_reveal_v06.blend')

CARD_FADE = (330, 360)   # the reflection card fades once the chip sits in the tray

H9 = json.load(open(os.path.join(SH8, 'sh09_handoff.json')))
H8 = json.load(open(os.path.join(SH8, 'sh08_wipe_handoff.json')))
F = H8['sh9_frame']

s = bpy.context.scene
cam = s.camera
chip = bpy.data.objects['chip-copy']

# ---------------------------------------------------------------- 1. append the die from SH_8
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.meshes = ['QS8_Die_Wipe_mesh']
    dst.materials = ['QS8_Wipe_ReflCard_Mat']
die = bpy.data.meshes['QS8_Die_Wipe_mesh']
card_mat_src = bpy.data.materials['QS8_Wipe_ReflCard_Mat']

# ---------------------------------------------------------------- 2. fit it into chip-copy's chip footprint
lo, hi = Vector(H9['chip_local_min']), Vector(H9['chip_local_max'])
centre = (lo + hi) / 2
sc = (hi - lo).x / die['qs_die_size']
me = die.copy()
me.name = 'QS9_Chip_PhotonicDie'
me.transform(Matrix.Translation(centre) @ Matrix.Scale(sc, 4))
old = chip.data
old.use_fake_user = True
chip.data = me
for slot in chip.material_slots:
    slot.link = 'DATA'
bpy.data.meshes.remove(die)
print(f"[sh09] chip-copy mesh -> {me.name} ({len(me.vertices)} verts), scale {sc:.5f}; old mesh '{old.name}' kept (fake user)")

# ---------------------------------------------------------------- 3. the same reflection card, around SH_9's camera
# The camera sees the card's mirror image behind the chip face. Mirror SH_8's card through SH_8's chip
# face, map that virtual image to SH_9's lens (depth / u, lateral / (k u): same screen position), and
# mirror it back through SH_9's chip face. The reflected light band lands on the same part of the frame.
def mirror(p, plane_pt, n):
    return p - 2 * (p - plane_pt).dot(n) * n


k, u = H8['lens_ratio_k'], H8['layout_scale_u']
n8 = Vector(H8['chip_normal_cam8']).normalized()
t8 = Vector(H8['chip_top_point_cam8'])
f9 = H9['frames'][str(F)]
n9 = Matrix(f9['rot_cam']).col[2].normalized()
t9 = Vector(f9['center_cam']) + n9 * f9['size_cam'][2] / 2
corners9 = []
for c8 in H8['card_corners_cam8']:
    v8 = mirror(Vector(c8), t8, n8)
    v9 = Vector((v8.x / (k * u), v8.y / (k * u), v8.z / u))
    corners9.append(mirror(v9, t9, n9))
s.frame_set(F)
cl, cr, _ = cam.matrix_world.decompose()
C = Matrix.Translation(cl) @ cr.to_matrix().to_4x4()
cmesh = bpy.data.meshes.new('QS9_Wipe_ReflCard_mesh')
bm = bmesh.new()
uvl = bm.loops.layers.uv.new('UVMap')
verts = [bm.verts.new(C @ c) for c in corners9]           # world space at frame F
uv_of = [Vector(uv) for uv in H8['card_corner_uvs']]
ctr = sum(corners9, Vector()) / 4
order = sorted(range(4), key=lambda i: math.atan2(uv_of[i].y - 0.5, uv_of[i].x - 0.5))  # around the quad
face = bm.faces.new([verts[i] for i in order])
for loop in face.loops:
    loop[uvl].uv = uv_of[verts.index(loop.vert)]
bm.to_mesh(cmesh)
bm.free()
mat = card_mat_src.copy()
mat.name = 'QS9_Wipe_ReflCard_Mat'
cmesh.materials.append(mat)
card = bpy.data.objects.new('QS9_Wipe_ReflCard', cmesh)
coll = bpy.data.collections.get('QS9_Wipe_Light') or bpy.data.collections.new('QS9_Wipe_Light')
if coll.name not in s.collection.children:
    s.collection.children.link(coll)
coll.objects.link(card)
card.parent = cam
card.matrix_parent_inverse = cam.matrix_world.inverted()  # mesh is in world space at frame F
card.visible_camera = False
card.visible_diffuse = False
card.visible_shadow = False
card.visible_transmission = False
card.visible_volume_scatter = False
recv = bpy.data.collections.new('QS9_Wipe_ReflCard_receivers')
recv.objects.link(chip)
card.light_linking.receiver_collection = recv
em = next(n for n in mat.node_tree.nodes if n.type == 'EMISSION')
strength = H8['card_strength']
em.inputs['Strength'].default_value = strength
em.inputs['Strength'].keyframe_insert('default_value', frame=CARD_FADE[0])
em.inputs['Strength'].default_value = 0.0
em.inputs['Strength'].keyframe_insert('default_value', frame=CARD_FADE[1])
em.inputs['Strength'].default_value = strength
print(f"[sh09] QS9_Wipe_ReflCard: mirror-matched to SH_8's card, centre camera-space "
      f"({ctr.x:.3f}, {ctr.y:.3f}, {ctr.z:.3f}); strength {strength} fading {CARD_FADE[0]}-{CARD_FADE[1]}; light-linked to chip-copy")

# ---------------------------------------------------------------- 4. same colour bands on a wider lens
# The rainbow bands come from normal tilts in QS8_Die_Silicon. On 35 mm the same tilt covers less of
# the frame than on 50 mm, so SH_9's copy tilts by 1/k to put the bands at the same screen height.
src_si = bpy.data.materials['QS8_Die_Silicon']
si9 = src_si.copy()
si9.name = 'QS9_Die_Silicon'
for nd in si9.node_tree.nodes:
    if nd.type == 'VECT_MATH' and nd.operation == 'SCALE':
        nd.inputs['Scale'].default_value /= k
for i, m in enumerate(me.materials):
    if m == src_si:
        me.materials[i] = si9
print(f"[sh09] QS9_Die_Silicon: diffraction tilts x {1 / k:.2f} for the 35 mm lens")

# ---------------------------------------------------------------- 4b. the chip ignores the factory lights
# SH_8's wipe chip ignores SH_8's lights (only the card lights it). Same here: otherwise the ceiling
# lights streak across the chip at the cut. A small light-linked glint light takes over in the tray.
excl = bpy.data.collections.new('QS9_LL_Exclude_Chip')
excl.objects.link(chip)
for ob, co in zip(excl.objects, excl.collection_objects):
    co.light_linking.link_state = 'EXCLUDE'
n_ex = 0
for L in bpy.data.objects:
    if L.type == 'LIGHT' and L.light_linking.receiver_collection is None:
        L.light_linking.receiver_collection = excl
        n_ex += 1
print(f"[sh09] chip-copy excluded from {n_ex} factory lights")

# ---------------------------------------------------------------- 5. black backdrop behind the camera
# SH_8's chip mirrors a dim backdrop plus the card. Here the chip would mirror the factory behind the
# camera, so the same dim backdrop (seen only by reflections, lighting only the chip) sits behind the
# camera until the chip heads into the tray.
BACKDROP_OFF = 300   # chip is small and heading into the tray
bmesh_ = bpy.data.meshes.new('QS9_Wipe_Backdrop_mesh')
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
bm.to_mesh(bmesh_)
bm.free()
black = bpy.data.materials.new('QS9_Wipe_Backdrop_Mat')
black.use_nodes = True
nt = black.node_tree
nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial')
e_ = nt.nodes.new('ShaderNodeEmission')
e_.inputs['Strength'].default_value = H8.get('backdrop_strength', 0.0)   # same dim surroundings as SH_8
e_.inputs['Color'].default_value = (0.82, 0.85, 0.9, 1)
nt.links.new(e_.outputs[0], o_.inputs['Surface'])
bmesh_.materials.append(black)
bd = bpy.data.objects.new('QS9_Wipe_Backdrop', bmesh_)
coll.objects.link(bd)
s.frame_set(F)
# 0.35 behind the camera (card is 0.14 behind), facing forward, 2.4 x 2.4 (covers the mirror cone)
bdw = C @ Matrix.Translation((0, 0.05, 0.35)) @ Matrix.Diagonal((2.4, 2.4, 1, 1))
bd.parent = cam
bd.matrix_parent_inverse = cam.matrix_world.inverted()
bd.matrix_basis = bdw
bd.visible_camera = False
bd.visible_diffuse = False
bd.visible_shadow = False
bd.visible_transmission = False
bd.visible_volume_scatter = False
recv_bd = bpy.data.collections.new('QS9_Wipe_Backdrop_receivers')
recv_bd.objects.link(chip)
bd.light_linking.receiver_collection = recv_bd
bd.hide_render = False
bd.keyframe_insert('hide_render', frame=BACKDROP_OFF - 1)
bd.hide_render = True
bd.keyframe_insert('hide_render', frame=BACKDROP_OFF)
print(f"[sh09] QS9_Wipe_Backdrop: strength {e_.inputs['Strength'].default_value}, reflections only, behind the camera until frame {BACKDROP_OFF - 1}")

bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print("[sh09] saved", OUT)
