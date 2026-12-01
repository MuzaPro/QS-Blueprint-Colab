"""Build website_pentet_loop_v02.blend from the user's hand-edited v01 (never writes v01).

v02 (user, Dec 1):
  1. One photon only. It is either travelling in a waveguide or inside a cell's photonic
     mode, never both: it emerges from the atom of the generator cell (left, separate),
     goes up into the waveguide, and at each of UC1-UC4 goes down into the photonic mode
     to visit the atom, then back up. Timings come from Card 16's own photon dot.
  2. The card faces the user's new camera.
  3. The card's UC call-outs are split into four pieces that hover above the real cells,
     with dashed leaders down to them; they then glide into the card's row, the swap to
     the full card is invisible, and the card folds the row into the cluster.

Run:  blender -b --factory-startup --python web_pentet_loop_v02_build.py -- [--force]
"""
import bpy, os, sys, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "website_pentet_loop_v01.blend")
OUT = os.path.join(HERE, "website_pentet_loop_v02.blend")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ------------------------------------------------------------------ card timing
# Card 16 (0-based clip index). The clip is retimed with holds: (clip index, scene frames).
HOLDS = [(63, 14),     # all four call-outs up with leaders: let them read
         (68, 16)]     # last frame with the row intact (it starts folding at 69): pieces glide into the card
SWAP_IDX = 71          # clip index where the full card takes over (its own leaders are gone by 71)
RING_MASK_LATE = 80    # mask radius for the pieces' last frames (clip 69-70), when the rings start to move
CARD_LEN = 257
FRAME_START, FRAME_END = 1, 280
CARD_FADE = (262, 277)                 # scene frames, opacity 1 -> 0

# Card photon dot (measured on the clip): arrival / departure at each UC, clip index.
#   enters from the left 79, UC1 97-106, UC2 114-122, UC3 130-138, UC4 147-156, centre 170
GEN_TO_UC1 = (79, 97)                  # photon in the guide: depart, arrive
STAYS = [(97, 107), (114, 123), (130, 139), (147, 157)]   # (arrive, depart) per UC
EXIT_ARRIVE = 170                      # card dot reaches the cluster centre
GEN_GLOW_LEN = 10                      # scene frames the generator mode glows before release
RAMP = 2                               # frames for the mode to fill / empty (no overlap with the guide photon)

# ------------------------------------------------------------------ card placement
CARD_CENTER = (0.652, 0.713)           # as v01, now relative to the user's camera
CARD_WIDTH = 0.875
CARD_PX = (2400, 880)
RING_CENTERS = [(643, 440), (1014, 440), (1385, 440), (1756, 440)]   # card px
PIECE_HALF_W, PIECE_TOP, PIECE_BOTTOM = 92, 352, 596                 # ring + label window
CELL_TOPS = [Vector((5, 6, 2.35)), Vector((5, 10, 2.35)), Vector((5, 14, 2.35)), Vector((5, 18, 2.35))]
RING_MASK_PX = 71                      # pieces show only the ring (radius) ...
LABEL_MASK = (64, 540, 588)            # ... and the label box (half width, top, bottom), card px
LEADER_GAP_PX = 8                      # space between label and leader top, card px
LEADER_W_PX, DASH_PX = 2.0, 24.0       # card's dashed leaders: 2 px wide, 12 on / 12 off
LEADER_GREY = 0.06                     # linear value of the card's leader grey (~70/255 sRGB)
# Leader draw / retract (clip index): starts when each label appears; all retract 64-70 as in the card
LEADER_DRAW = [(6, 14), (22, 30), (35, 43), (55, 62)]
LEADER_RETRACT = (64, 68)
GLIDE_EASE = "SINE"


def log(*a):
    print("[WEBLOOP2]", *a)


def scene_of(idx):
    """Scene frame showing clip index idx (first frame of a hold)."""
    s = idx + 1
    for h, n in HOLDS:
        if idx > h:
            s += n
    return s


if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.frame_start, sc.frame_end = FRAME_START, FRAME_END
sc.render.filepath = "//Render/web_loop_v02/web_loop_v02_"


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    out = []
    for l in ad.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                out += list(cb.fcurves)
    return out


def interp(idb, sub, kind, easing=None):
    for c in fcurves(idb):
        if sub in c.data_path:
            for k in c.keyframe_points:
                k.interpolation = kind
                if easing:
                    k.easing = easing


def key_prop(idb, prop, pairs, kind="LINEAR"):
    for f, v in pairs:
        idb[prop] = v
        idb.keyframe_insert('["%s"]' % prop, frame=f)
    interp(idb, '["%s"]' % prop, kind)


# ------------------------------------------------------------------ 1. photon: one at a time
SEG = ["Curve_Waveguide.003", "Curve_Waveguide.004", "Curve_Waveguide.005",
       "Curve_Waveguide.006", "Curve_Waveguide.007"]
legs = [GEN_TO_UC1] + [(STAYS[k][1], STAYS[k + 1][0]) for k in range(3)] + [(STAYS[3][1], EXIT_ARRIVE)]
legs_s = [(scene_of(a), scene_of(b)) for a, b in legs]
for name, (dep, arr) in zip(SEG, legs_s):
    o = bpy.data.objects[name]
    mod = [m for m in o.modifiers if m.type == "NODES"][0]
    o.animation_data_clear()
    dp_p = 'modifiers["%s"].properties.inputs.Socket_6.value' % mod.name
    dp_c = 'modifiers["%s"].properties.inputs.Socket_5.value' % mod.name
    # visible on dep .. arr-1, at the start of the guide on dep, at its end on arr-1, gone on arr
    for f, c, v in ((FRAME_START, 0, 0.0), (dep, 1, 0.0), (arr - 1, 1, 1.0), (arr, 0, 1.0)):
        mod.properties.inputs.Socket_5.value = c
        o.keyframe_insert(dp_c, frame=f)
        mod.properties.inputs.Socket_6.value = v
        o.keyframe_insert(dp_p, frame=f)
    interp(o, "Socket_5", "CONSTANT")
    interp(o, "Socket_6", "LINEAR")
    log("guide photon", name, "visible", dep, "-", arr - 1)

# modes: 0 on the guide photon's last frame, full RAMP frames later; empty again on the
# frame the guide photon reappears. PM_clone_0..3 = UC1..UC4, PM_clone_4 = generator.
gen_dep = legs_s[0][0]
mode_keys = {4: [(FRAME_START, 0.0), (gen_dep - GEN_GLOW_LEN - RAMP, 0.0), (gen_dep - GEN_GLOW_LEN, 1.0),
                 (gen_dep - RAMP, 1.0), (gen_dep, 0.0)]}
for k, (a, d) in enumerate(STAYS):
    A, D = scene_of(a), scene_of(d)
    mode_keys[k] = [(FRAME_START, 0.0), (A - 1, 0.0), (A - 1 + RAMP, 1.0), (D - RAMP, 1.0), (D, 0.0)]
for k, keys in mode_keys.items():
    vol = bpy.data.objects["PM_clone_%d_vol" % k]
    vol.animation_data_clear()
    key_prop(vol, "glow", keys)
    log("mode", vol.name, keys[1:])

# sanity: never a guide photon and a lit mode in the same frame
def glow_at(k, f):
    ks = mode_keys[k]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f0 <= f <= f1:
            return v0 + (v1 - v0) * (f - f0) / max(f1 - f0, 1)
    return 0.0
clash = [f for f in range(FRAME_START, FRAME_END + 1)
         if any(d <= f <= a - 1 for d, a in legs_s) and any(glow_at(k, f) > 0 for k in mode_keys)]
log("frames with photon in guide AND a lit mode:", clash)
assert not clash

# ------------------------------------------------------------------ 2. card retime + re-face
card = bpy.data.objects["Card_16_v2"]
mat = bpy.data.materials["Web_Card_16"]
img_node = [n for n in mat.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage"][0]
iu = img_node.image_user
iu.frame_start, iu.frame_duration, iu.use_cyclic = FRAME_START, CARD_LEN, False
if mat.node_tree.animation_data:
    mat.node_tree.animation_data_clear()
# displayed clip index = scene + offset - 1 ; offset 0, then -n for each hold
dp = 'nodes["%s"].image_user.frame_offset' % img_node.name
off, pairs = 0, [(FRAME_START, 0)]
for h, n in HOLDS:
    s0 = scene_of(h)
    pairs += [(s0, off), (s0 + n, off - n)]
    off -= n
for f, v in pairs:
    iu.frame_offset = v
    mat.node_tree.keyframe_insert(dp, frame=f)
interp(mat.node_tree, "frame_offset", "LINEAR")
log("card offset keys", pairs)

cam = sc.camera
cam_d = cam.data
focus = cam_d.dof.focus_object.matrix_world.translation if cam_d.dof.focus_object else None
bpy.context.view_layer.update()
aspect = sc.render.resolution_y / sc.render.resolution_x
cam_rot = cam.matrix_world.to_3x3().normalized()
fwd = cam_rot @ Vector((0, 0, -1))
depth = (focus - cam.location).dot(fwd)
frame_w = depth * cam_d.sensor_width / cam_d.lens
frame_h = frame_w * aspect
local = Vector(((CARD_CENTER[0] - 0.5 + cam_d.shift_x) * frame_w,
                (CARD_CENTER[1] - 0.5) * frame_h + cam_d.shift_y * frame_w, -depth))
vx = [v.co.x for v in card.data.vertices]; vy = [v.co.y for v in card.data.vertices]
MW, MH = max(vx) - min(vx), max(vy) - min(vy)
MX0, MY0 = min(vx), min(vy)
s = CARD_WIDTH * frame_w / MW
card.animation_data_clear()
card.parent = None
card.matrix_world = Matrix.Translation(cam.matrix_world @ local) @ cam_rot.to_4x4() @ Matrix.Scale(s, 4)
log("card faces camera at", tuple(round(v, 2) for v in card.location), "scale %.3f" % s)

# UV check: assume the plane's UVs span 0-1 over its bounds (verified below)
uvl = card.data.uv_layers.active.data
u_of = {}
for poly in card.data.polygons:
    for li in poly.loop_indices:
        vco = card.data.vertices[card.data.loops[li].vertex_index].co
        u_of[(round(vco.x, 4), round(vco.y, 4))] = tuple(round(c, 3) for c in uvl[li].uv)
log("card corner UVs", u_of)


def px_to_local(px, py):
    """Card pixel (top-down) -> card mesh local coordinates."""
    return Vector((MX0 + px / CARD_PX[0] * MW, MY0 + (1 - py / CARD_PX[1]) * MH, 0))


# full card hidden while the pieces are on stage; appears on the swap frame
SWAP = scene_of(SWAP_IDX)                             # full card takes over
key_prop(card, "card_opacity", [(FRAME_START, 0.0), (SWAP, 1.0), (CARD_FADE[0], 1.0), (CARD_FADE[1], 0.0)])
interp(card, "card_opacity", "LINEAR")
for c in fcurves(card):                                 # the swap itself is a cut
    for k in c.keyframe_points:
        if int(k.co[0]) == FRAME_START:
            k.interpolation = "CONSTANT"
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(card, attr, False)

# ------------------------------------------------------------------ 3. call-out pieces + leaders
coll = bpy.data.collections.get("web_callouts") or bpy.data.collections.new("web_callouts")
if coll.name not in sc.collection.children:
    sc.collection.children.link(coll)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# card-plane position of each cell top (ray from the camera through the cell, hits the card plane)
inv = card.matrix_world.inverted()
pn = card.matrix_world.to_3x3() @ Vector((0, 0, 1))
p0 = card.matrix_world.translation
def on_card(world_pt):
    d = (world_pt - cam.location).normalized()
    t = (p0 - cam.location).dot(pn) / d.dot(pn)
    return inv @ (cam.location + d * t)

# leader material
lm = bpy.data.materials.get("Web_Leader") or bpy.data.materials.new("Web_Leader")
lm.use_nodes = True
lt = lm.node_tree
lt.nodes.clear()
N = lambda t, x, y: (lambda n: (setattr(n, "location", (x, y)), n)[1])(lt.nodes.new(t))
out = N("ShaderNodeOutputMaterial", 900, 0)
mix = N("ShaderNodeMixShader", 700, 0)
tr = N("ShaderNodeBsdfTransparent", 450, 120)
em = N("ShaderNodeEmission", 450, -60)
em.inputs["Color"].default_value = (LEADER_GREY, LEADER_GREY, LEADER_GREY, 1)
em.inputs["Strength"].default_value = mat.node_tree.nodes["Emission"].inputs["Strength"].default_value
uv = N("ShaderNodeUVMap", -700, 0)
sep = N("ShaderNodeSeparateXYZ", -500, 0)
dash_div = N("ShaderNodeMath", -300, -120); dash_div.operation = "DIVIDE"
dash_fr = N("ShaderNodeMath", -120, -120); dash_fr.operation = "FRACT"
dash_lt = N("ShaderNodeMath", 60, -120); dash_lt.operation = "LESS_THAN"; dash_lt.inputs[1].default_value = 0.5
att_rev = N("ShaderNodeAttribute", -300, 160); att_rev.attribute_type = "OBJECT"; att_rev.attribute_name = "reveal"
att_per = N("ShaderNodeAttribute", -500, -260); att_per.attribute_type = "OBJECT"; att_per.attribute_name = "dash_period"
rev_lt = N("ShaderNodeMath", -100, 120); rev_lt.operation = "LESS_THAN"
m1 = N("ShaderNodeMath", 250, 40); m1.operation = "MULTIPLY"
L = lt.links
L.new(uv.outputs["UV"], sep.inputs[0])
L.new(sep.outputs["Y"], dash_div.inputs[0]); L.new(att_per.outputs["Fac"], dash_div.inputs[1])
L.new(dash_div.outputs[0], dash_fr.inputs[0]); L.new(dash_fr.outputs[0], dash_lt.inputs[0])
L.new(sep.outputs["X"], rev_lt.inputs[0]); L.new(att_rev.outputs["Fac"], rev_lt.inputs[1])
L.new(rev_lt.outputs[0], m1.inputs[0]); L.new(dash_lt.outputs[0], m1.inputs[1])
L.new(m1.outputs[0], mix.inputs["Fac"])
L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs["Surface"])

# piece mask in the shared card material: pieces (object prop piece_mask = 1) show only their
# ring and label, so the stubs of the card's own slanted leaders stay hidden. The card has no prop -> 0.
ct = mat.node_tree
if "web_piece_mask" not in ct.nodes:
    def n(tp, name, x, y, op=None):
        nd = ct.nodes.new(tp); nd.name = name; nd.label = name; nd.location = (x, y)
        if op: nd.operation = op
        return nd
    # second UV layer "ringpx" on each piece = (x, y) in card px relative to its ring centre (y down)
    uvn = n("ShaderNodeUVMap", "web_pm_uv", -1400, -500); uvn.uv_map = "ringpx"
    sp = n("ShaderNodeSeparateXYZ", "web_pm_sep", -1200, -500)
    a_m = n("ShaderNodeAttribute", "web_piece_mask", -400, -900); a_m.attribute_type = "OBJECT"; a_m.attribute_name = "piece_mask"
    cmb = n("ShaderNodeCombineXYZ", "web_pm_cmb", -1000, -600)
    ln = n("ShaderNodeVectorMath", "web_pm_len", -850, -600, "LENGTH")
    inring = n("ShaderNodeMath", "web_pm_inring", -700, -600, "LESS_THAN")
    a_r = n("ShaderNodeAttribute", "web_pm_ringr", -900, -800); a_r.attribute_type = "OBJECT"; a_r.attribute_name = "ring_r"
    ct.links.new(a_r.outputs["Fac"], inring.inputs[1])
    adx = n("ShaderNodeMath", "web_pm_adx", -1000, -450, "ABSOLUTE")
    inlx = n("ShaderNodeMath", "web_pm_inlx", -850, -450, "LESS_THAN"); inlx.inputs[1].default_value = LABEL_MASK[0]
    y_lo = n("ShaderNodeMath", "web_pm_ylo", -1000, -300, "GREATER_THAN"); y_lo.inputs[1].default_value = LABEL_MASK[1] - 440
    y_hi = n("ShaderNodeMath", "web_pm_yhi", -1000, -200, "LESS_THAN"); y_hi.inputs[1].default_value = LABEL_MASK[2] - 440
    lab1 = n("ShaderNodeMath", "web_pm_lab1", -850, -250, "MULTIPLY")
    lab = n("ShaderNodeMath", "web_pm_lab", -700, -350, "MULTIPLY")
    keep = n("ShaderNodeMath", "web_pm_keep", -550, -450, "MAXIMUM")
    inv_keep = n("ShaderNodeMath", "web_pm_invkeep", -400, -450, "SUBTRACT"); inv_keep.inputs[0].default_value = 1
    cut = n("ShaderNodeMath", "web_pm_cut", -250, -500, "MULTIPLY")
    passm = n("ShaderNodeMath", "web_pm_pass", -100, -500, "SUBTRACT"); passm.inputs[0].default_value = 1
    fin = n("ShaderNodeMath", "web_pm_apply", 350, -300, "MULTIPLY")
    Lk = ct.links
    Lk.new(uvn.outputs["UV"], sp.inputs[0])
    Lk.new(sp.outputs["X"], cmb.inputs["X"]); Lk.new(sp.outputs["Y"], cmb.inputs["Y"])
    Lk.new(cmb.outputs[0], ln.inputs[0]); Lk.new(ln.outputs["Value"], inring.inputs[0])
    Lk.new(sp.outputs["X"], adx.inputs[0]); Lk.new(adx.outputs[0], inlx.inputs[0])
    Lk.new(sp.outputs["Y"], y_lo.inputs[0]); Lk.new(sp.outputs["Y"], y_hi.inputs[0])
    Lk.new(y_lo.outputs[0], lab1.inputs[0]); Lk.new(y_hi.outputs[0], lab1.inputs[1])
    Lk.new(lab1.outputs[0], lab.inputs[0]); Lk.new(inlx.outputs[0], lab.inputs[1])
    Lk.new(inring.outputs[0], keep.inputs[0]); Lk.new(lab.outputs[0], keep.inputs[1])
    Lk.new(keep.outputs[0], inv_keep.inputs[1])
    Lk.new(inv_keep.outputs[0], cut.inputs[0]); Lk.new(a_m.outputs["Fac"], cut.inputs[1])
    Lk.new(cut.outputs[0], passm.inputs[1])
    mixn = ct.nodes["Mix Shader"]
    src = mixn.inputs["Fac"].links[0].from_socket          # the existing opacity product
    Lk.new(src, fin.inputs[0]); Lk.new(passm.outputs[0], fin.inputs[1])
    Lk.new(fin.outputs[0], mixn.inputs["Fac"])

px_local = MW / CARD_PX[0]                 # card-local units per card pixel
glide_start = scene_of(HOLDS[1][0]); glide_end = glide_start + HOLDS[1][1]
for k in range(4):
    rx, ry = RING_CENTERS[k]
    # --- piece mesh: the ring + label window, UVs = that window of the clip
    x0, x1 = rx - PIECE_HALF_W, rx + PIECE_HALF_W
    corners = [(x0, PIECE_BOTTOM), (x1, PIECE_BOTTOM), (x1, PIECE_TOP), (x0, PIECE_TOP)]
    me = bpy.data.meshes.new("Web_callout_UC%d" % (k + 1))
    me.from_pydata([tuple(px_to_local(*c)) for c in corners], [], [(0, 1, 2, 3)])
    uvl2 = me.uv_layers.new(name="UVMap")
    rp = me.uv_layers.new(name="ringpx")
    for li, (cx, cy) in zip(range(4), corners):
        uvl2.data[li].uv = (cx / CARD_PX[0], 1 - cy / CARD_PX[1])
        rp.data[li].uv = (cx - rx, cy - ry)
    me.uv_layers.active = uvl2
    uvl2.active_render = True
    me.materials.append(mat)
    pc = bpy.data.objects.new("Web_callout_UC%d" % (k + 1), me)
    coll.objects.link(pc)
    pc.parent = card
    pc.matrix_parent_inverse = Matrix.Identity(4)
    pc["piece_mask"] = 1.0
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(pc, attr, False)
    # phase A: ring straight above its cell (same height as the card's row)
    cell = on_card(CELL_TOPS[k])
    ring = px_to_local(rx, ry)
    dx = cell.x - ring.x
    pc.location = (dx, 0, 0.0005)
    pc.keyframe_insert("location", index=0, frame=FRAME_START)
    pc.keyframe_insert("location", index=0, frame=glide_start)
    pc.location = (0, 0, 0.0005)
    pc.keyframe_insert("location", index=0, frame=glide_end)
    interp(pc, "location", "BEZIER")
    for c in fcurves(pc):
        for kp in c.keyframe_points:
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    key_prop(pc, "card_opacity", [(FRAME_START, 1.0), (SWAP, 0.0)], "CONSTANT")
    key_prop(pc, "ring_r", [(FRAME_START, float(RING_MASK_PX)), (glide_end + 1, float(RING_MASK_LATE))], "CONSTANT")

    # --- leader: from just below the label down to the cell top (card plane, vertical)
    top = px_to_local(rx, PIECE_BOTTOM + LEADER_GAP_PX) + Vector((dx, 0, 0))
    bot = Vector((cell.x, cell.y, 0))
    length = top.y - bot.y
    w = LEADER_W_PX * px_local / 2
    lme = bpy.data.meshes.new("Web_leader_UC%d" % (k + 1))
    lme.from_pydata([(top.x - w, top.y, 0), (top.x + w, top.y, 0), (bot.x + w, bot.y, 0), (bot.x - w, bot.y, 0)],
                    [], [(0, 1, 2, 3)])
    luv = lme.uv_layers.new(name="UVMap")
    # U = 0 at the label .. 1 at the cell (for the reveal); V = distance from the label, card-local units
    for li, (u, v) in enumerate([(0, 0), (0, 0), (1, length), (1, length)]):
        luv.data[li].uv = (u, v)
    lme.materials.append(lm)
    ld = bpy.data.objects.new("Web_leader_UC%d" % (k + 1), lme)
    coll.objects.link(ld)
    ld.parent = card
    ld.matrix_parent_inverse = Matrix.Identity(4)
    ld.location = (0, 0, 0.0005)
    ld["dash_period"] = DASH_PX * px_local
    for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(ld, attr, False)
    d0, d1 = LEADER_DRAW[k]
    r0, r1 = LEADER_RETRACT
    key_prop(ld, "reveal", [(FRAME_START, 0.0), (scene_of(d0), 0.0), (scene_of(d1), 1.0),
                            (scene_of(r0), 1.0), (scene_of(r1), 0.0)], "LINEAR")
    for c in fcurves(ld):
        for kp in c.keyframe_points:
            kp.interpolation = "SINE"; kp.easing = "EASE_IN_OUT"
    log("UC%d" % (k + 1), "glide dx %.3f (card units)" % dx, "leader length %.3f" % length,
        "cell on card y %.3f vs ring y %.3f" % (cell.y, ring.y))

log("glide", glide_start, "->", glide_end, "swap to full card at", SWAP)
log("counter ticks now at scene", [scene_of(a) for a, _ in STAYS])
bpy.ops.wm.save_mainfile()
log("BUILT OK", OUT)
