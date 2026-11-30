"""Slide stills from SH_18 v15: transparent PNGs for the graphic designers.

Run (one view per call), from 05_shots/SH_18:
  blender --factory-startup -b sh_18_architecture_intro_15.blend --python sh18_slide_v15_build.py -- <view> [preview] [shadow]

  view    topdown | angled (angled also raises the station-label strip: labeltilt=39.8)
  preview 35 % resolution, 24 samples, written to the scratchpad-style folder slide_v15/_previews
  shadow  render the optional shadow-only layer instead (Plane.001 as shadow catcher,
          everything else held out), saved as its own copy *_shadow.blend

Never edits the shot file: saves sh_18_architecture_slide_v15_<view>[_shadow].blend next to it
(relative texture paths need that folder) and renders to 08_renders/stills/slide_v15/.
Everything added is named SLIDE_*. Frame 3146 (all landed, glows baked, delay lines busy).
No logic card: Card 18 Compute-B and Card_bg are hidden. Framing is computed from the real
bounds (sketch drawing + hardware) with an even margin on every side.
"""
import bpy, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VIEW = argv[0] if argv else "topdown"
PREVIEW = "preview" in argv
SHADOW = "shadow" in argv
BG = "bg" in argv                      # opaque version: glossy dark floor + soft gradient light
CYAN = BG or "cyan" in argv            # station numbers in brand cyan
KV = dict(a.split('=') for a in argv if '=' in a)
FRAME = 3146
VER = KV.get('ver', 'v15')    # names the output folder and the saved copies (v16: ver=v16)
LONG_SIDE = 4000          # px, finals
MARGIN = 0.045            # of the long side, same pixel margin on all four sides

HERE = os.path.dirname(bpy.data.filepath)
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "..", "08_renders", "stills", "slide_" + VER))
if PREVIEW:
    OUT_DIR = os.path.join(OUT_DIR, "_previews")
os.makedirs(OUT_DIR, exist_ok=True)

scene = bpy.context.scene
O = bpy.data.objects

# ------------------------------------------------------------------ GPU (factory startup resets it)
try:
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception as e:
    print("GPU setup failed:", e)

scene.frame_current = FRAME
scene.frame_set(FRAME)

# Markers are bound to the animation cameras and would override scene.camera.
for mk in scene.timeline_markers:
    mk.camera = None

# ------------------------------------------------------------------ hide: card, crosshairs
for n in ['Card 18 Compute-B', 'Card_bg', 'dashed-line', 'dashed-line.001', 'dashed-line.002',
          'dashed-line.003', 'Plane.009']:
    ob = O.get(n)
    if ob:
        ob.hide_render = ob.hide_viewport = True

grid = O['Plane.001']
grid.hide_render = grid.hide_viewport = True

# ------------------------------------------------------------------ sketch over transparency
# The drawing's alpha is its own luminance, so thin anti-aliased lines go grey over
# transparency. Boost alpha (x2, clamped) on every sketch-type material; raise emission
# on the plain sketch materials (not on the glow circles, whose emission is driven).
SKETCH_MATS = ['08b_Card_Architecture-simplified_still_v3_4K',
               '08b_Card_Architecture-simplified_still_v3_4K.001',
               'circles-glow', 'uc-circle-glow']
for mn in SKETCH_MATS:
    m = bpy.data.materials.get(mn)
    if not m:
        print("missing material", mn)
        continue
    nt = m.node_tree
    if 'SLIDE_alpha_boost' in nt.nodes:
        continue
    img = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage')
    for l in list(nt.links):
        if l.from_node == img and l.to_socket.name == 'Alpha':
            bsdf_alpha = l.to_socket
            amul = nt.nodes.new('ShaderNodeMath')
            amul.name = amul.label = 'SLIDE_alpha_boost'
            amul.operation = 'MULTIPLY'
            amul.use_clamp = True
            amul.inputs[1].default_value = 2.0
            amul.location = img.location + Vector((250, -300))
            nt.links.remove(l)
            nt.links.new(img.outputs['Color'], amul.inputs[0])
            nt.links.new(amul.outputs[0], bsdf_alpha)
            break
    if mn.startswith('08b_') or mn == 'circles-glow':
        emul = nt.nodes.get('Math')
        if emul and emul.operation == 'MULTIPLY' and abs(emul.inputs[1].default_value - 6.3) < 1e-3:
            emul.inputs[1].default_value = 10.0

# ------------------------------------------------------------------ render settings
scene.render.film_transparent = True
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '16'
scene.cycles.samples = 24 if PREVIEW else 256
scene.cycles.use_adaptive_sampling = True
scene.cycles.time_limit = float(KV.get('tlimit', 85))   # GPU budget: <= 90 s of work, then 30 s cool-down
scene.cycles.use_denoising = True
scene.render.use_motion_blur = False
scene.render.resolution_percentage = 35 if PREVIEW else 100

# ------------------------------------------------------------------ framing points
def card_px_to_world(px, py):
    return (-34.862 + 0.037092 * px, 22.53 - 0.037092 * py)

# Drawn content of the v5 sketch (labels, router, delay lines): card px x 120..1705, y 219..971
x0, y1 = card_px_to_world(120, 219)
x1, y0 = card_px_to_world(1705, 971)
# Convex hull of the drawn pixels (card px, measured from the v5 4K jpg, luminance > 60).
# The bounding rectangle's near-right corner is empty, which unbalanced the angled framing.
HULL = [(120, 303), (131, 220), (1411, 219), (1700, 265), (1700, 274), (1655, 533),
        (1638, 565), (1411, 795), (916, 933), (753, 960), (672, 971), (637, 971),
        (556, 960), (124, 859), (120, 802)]
PTS = [Vector((*card_px_to_world(px, py), z)) for px, py in HULL for z in (-0.07, 0.1)]
HW = ['Plane', 'Plane.003', 'entangling-cells-wafer', 'optic-fiber-cavity', 'Cylinder.001',
      'photonic-router-wafer', 'snspd', 'snspd.001', 'snspd.002', 'snspd.003',
      'Curve_Waveguide.001', 'Curve_Waveguide.002', 'Curve_Waveguide.004',
      'DelayLine_Outer', 'DelayLine_Middle', 'DelayLine_Inner']
for n in HW:
    ob = O.get(n)
    if ob:
        PTS += [ob.matrix_world @ Vector(c) for c in ob.bound_box]


def new_camera(name, loc, target, ortho=False, lens=45.0):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cd.type = 'ORTHO' if ortho else 'PERSP'
    cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'
    cd.sensor_width = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 1000
    scene.camera = cam
    bpy.context.view_layer.update()
    return cam


def fit(cam, pts):
    """Set resolution, lens/ortho scale and shift so pts fill the frame with an even margin."""
    inv = cam.matrix_world.inverted()
    ortho = cam.data.type == 'ORTHO'
    a, b = [], []
    for p in pts:
        q = inv @ p
        if ortho:
            a.append(q.x); b.append(q.y)
        else:
            a.append(q.x / -q.z); b.append(q.y / -q.z)
    aw, bh = max(a) - min(a), max(b) - min(b)
    if aw >= bh:
        W = LONG_SIDE; m = MARGIN * W
        k = (W - 2 * m) / aw
        H = round(k * bh + 2 * m)
    else:
        H = LONG_SIDE; m = MARGIN * H
        k = (H - 2 * m) / bh
        W = round(k * aw + 2 * m)
    scene.render.resolution_x, scene.render.resolution_y = int(W), int(H)
    frame_w = W / k                       # frame width in tan (persp) or metres (ortho)
    if ortho:
        cam.data.ortho_scale = frame_w
    else:
        cam.data.lens = 36.0 / frame_w
    big = max(W, H) / k                    # shift is relative to the larger dimension
    cam.data.shift_x = ((max(a) + min(a)) / 2) / big
    cam.data.shift_y = ((max(b) + min(b)) / 2) / big
    print(f"FIT {cam.name}: {W}x{H}, lens {cam.data.lens:.2f}, ortho {cam.data.ortho_scale:.2f}, "
          f"shift {cam.data.shift_x:.4f} {cam.data.shift_y:.4f}")


# ------------------------------------------------------------------ views
if VIEW == 'topdown':
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cam = new_camera('SLIDE_cam_topdown', (cx, cy, 150), (cx, cy, 0), ortho=True)
    fit(cam, PTS)
elif VIEW == 'angled':
    # Three-quarter view from the front and above (last round's "stack" direction).
    # Tunables (key=value args): elev = degrees above the floor, yaw = degrees round Z
    # (0 = straight from the front), dist = metres from the layout centre, light = area-light scale.
    import math
    elev = math.radians(float(KV.get('elev', 55)))
    yaw = math.radians(float(KV.get('yaw', 0)))
    dist = float(KV.get('dist', 90))
    # Light energy is keyframed (AreaAction), which would override a plain edit at render
    # time: freeze each light's value at FRAME, drop the animation, then scale it.
    for ld in {O[l].data for l in ('Area', 'Area.001', 'Area.002')}:
        e = ld.energy
        ld.animation_data_clear()
        ld.energy = e * float(KV.get('light', 0.3))
        print("LIGHT", ld.name, e, "->", ld.energy)
    # Station-label strip (sketch piece .001, hinged on its bottom edge at y 11.7): the user
    # raises it in the film (rot X 129.8 deg = ~40 deg up, until 3073) and lowers it flat by
    # 3161 for the frontal camera, so at FRAME it is nearly flat. Raise it here so the labels
    # face the camera. labeltilt = degrees above the floor (default: the user's 39.8).
    strip = O['08b_Card_Architecture-simplified_still_v3_4K.001']
    strip.animation_data_clear()
    strip.rotation_euler = (math.radians(90.0), 0, 0)
    bpy.context.view_layer.update()
    m_flat_inv = strip.matrix_world.inverted()
    strip.rotation_euler = (math.radians(90.0 + float(KV.get('labeltilt', 39.8))), 0, 0)
    bpy.context.view_layer.update()
    hinge_y = strip.matrix_world.to_translation().y
    # Framing: move the drawing's points that lie on the strip with it.
    PTS = [strip.matrix_world @ (m_flat_inv @ p) if p.y > hinge_y + 1e-3 else p for p in PTS]
    tgt = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0.3))
    off = Vector((math.sin(yaw) * math.cos(elev), -math.cos(yaw) * math.cos(elev), math.sin(elev))) * dist
    cam = new_camera('SLIDE_cam_angled', tgt + off, tgt, lens=45)
    fit(cam, PTS)
else:
    raise SystemExit("unknown view " + VIEW)

# ------------------------------------------------------------------ optional shadow layer
if SHADOW:
    # Floor becomes a shadow catcher; every other visible object is held out so the layer
    # carries only the shadow (it goes UNDER the main image). The sketch is camera-invisible
    # so its lines don't punch holes.
    grid.hide_render = grid.hide_viewport = False
    grid.is_shadow_catcher = True
    # The grid floor sits ~1 m below the parts, which throws the shadows metres away from
    # them. Lift the catcher to just under the lowest part (generator wafer, z -0.13).
    grid.location.z += (-0.15 - (-0.98))
    # Plain matte catcher: the Blueprint Grid texture would print into the shadow layer.
    cm = bpy.data.materials.new('SLIDE_shadow_catcher')
    cm.use_nodes = True
    bs = cm.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1)
    bs.inputs['Roughness'].default_value = 1.0
    grid.data = grid.data.copy()
    grid.data.materials.clear()
    grid.data.materials.append(cm)
    for ob in scene.objects:
        if ob == grid or ob.name == 'GlassEnv_Sphere' or ob.type not in {'MESH', 'CURVE'} or ob.hide_render:
            continue
        if ob.name.startswith(('08b_Card', 'glowing-diagram-circle', 'Card 18 Compute-B.001')):
            ob.visible_camera = False
            ob.visible_shadow = False   # flat drawing: its hashed alpha casts solid slabs
        else:
            ob.is_holdout = True

# ------------------------------------------------------------------ cyan station numbers
def brand_color(hexstr):
    """sRGB hex -> scene-linear in the file's working space (Rec.709 or ACEScg)."""
    c = [int(hexstr[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    ws = getattr(getattr(bpy.data, 'colorspace', None), 'working_space', '')
    if 'ACES' in str(ws):
        M = ((0.6131, 0.3395, 0.0474), (0.0702, 0.9164, 0.0134), (0.0206, 0.1096, 0.8698))
        lin = [sum(M[r][k] * lin[k] for k in range(3)) for r in range(3)]
    return (*lin, 1.0)


if CYAN:
    # Mask of the five station numbers (01 02 04 05 on the label strip, 03 by the router),
    # made from the dim number glyphs of the v5 4K sketch: tex/slide_number_mask.png.
    # Where the mask is on, the sketch's colour and emission colour go brand cyan #4DDDEC
    # and the emission is boosted (the numbers are drawn at ~45 % grey).
    # v16 (card v6) moved the '05' label: use tex/slide_number_mask_<ver>.png when it exists.
    mname = f'slide_number_mask_{VER}.png'
    if not os.path.exists(os.path.join(HERE, 'tex', mname)):
        mname = 'slide_number_mask.png'
    mimg = bpy.data.images.load(os.path.join(HERE, 'tex', mname), check_existing=True)
    mimg.filepath = '//tex/' + mname
    mimg.colorspace_settings.name = 'Non-Color'
    cyan = brand_color('4DDDEC')
    for mn in ('08b_Card_Architecture-simplified_still_v3_4K',
               '08b_Card_Architecture-simplified_still_v3_4K.001'):
        nt = bpy.data.materials[mn].node_tree
        img = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeTexImage' and n.image != mimg)
        bsdf = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
        ramp = next(n for n in nt.nodes if n.bl_idname == 'ShaderNodeValToRGB')
        emul = nt.nodes['Math']
        mt = nt.nodes.new('ShaderNodeTexImage'); mt.name = mt.label = 'SLIDE_number_mask'
        mt.image = mimg; mt.interpolation = img.interpolation; mt.extension = img.extension
        mt.location = img.location + Vector((0, -320))
        if img.inputs['Vector'].is_linked:
            nt.links.new(img.inputs['Vector'].links[0].from_socket, mt.inputs['Vector'])
        tint = nt.nodes.new('ShaderNodeMix'); tint.name = tint.label = 'SLIDE_number_tint'
        tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
        tint.inputs['B'].default_value = cyan
        tint.location = ramp.location + Vector((250, -250))
        nt.links.new(mt.outputs['Color'], tint.inputs['Factor'])
        nt.links.new(ramp.outputs['Color'], tint.inputs['A'])
        nt.links.new(tint.outputs['Result'], bsdf.inputs['Base Color'])
        ecol = nt.nodes.new('ShaderNodeMix'); ecol.name = ecol.label = 'SLIDE_number_emcolor'
        ecol.data_type = 'RGBA'
        ecol.inputs['A'].default_value = tuple(bsdf.inputs['Emission Color'].default_value)
        ecol.inputs['B'].default_value = cyan
        nt.links.new(mt.outputs['Color'], ecol.inputs['Factor'])
        nt.links.new(ecol.outputs['Result'], bsdf.inputs['Emission Color'])
        boost = nt.nodes.new('ShaderNodeMapRange'); boost.name = boost.label = 'SLIDE_number_boost'
        boost.inputs['To Min'].default_value = 1.0
        boost.inputs['To Max'].default_value = float(KV.get('numboost', 2.5))
        nt.links.new(mt.outputs['Color'], boost.inputs['Value'])
        em2 = nt.nodes.new('ShaderNodeMath'); em2.operation = 'MULTIPLY'; em2.name = 'SLIDE_number_em'
        nt.links.new(emul.outputs[0], em2.inputs[0])
        nt.links.new(boost.outputs['Result'], em2.inputs[1])
        nt.links.new(em2.outputs[0], bsdf.inputs['Emission Strength'])

# ------------------------------------------------------------------ opaque background version
if BG:
    # Dark glossy floor instead of transparency, lit by one large soft area light on the far
    # side whose reflection pools as a gradient behind the hardware and falls off to black at
    # the frame edges (lighting, not a post vignette). Like the client's reference.
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = 'RGB'
    grid.hide_render = grid.hide_viewport = False
    fm = bpy.data.materials.new('SLIDE_floor')
    fm.use_nodes = True
    bs = fm.node_tree.nodes.get('Principled BSDF')
    v = float(KV.get('floor', 0.006))
    bs.inputs['Base Color'].default_value = (v, v, v, 1)
    bs.inputs['Roughness'].default_value = float(KV.get('rough', 0.4))
    grid.data = grid.data.copy()
    grid.data.materials.clear()
    grid.data.materials.append(fm)
    import math
    tgt = Vector(((x0 + x1) / 2, (y0 + y1) / 2 + float(KV.get('pooly', 6.0)), grid.location.z))
    cam_dir = (cam.matrix_world.to_translation() - tgt).normalized()
    mirror = Vector((-cam_dir.x, -cam_dir.y, cam_dir.z))   # specular mirror direction at tgt
    ld = bpy.data.lights.new('SLIDE_bg_light', 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y = float(KV.get('lw', 90)), float(KV.get('lh', 35))
    ld.energy = float(KV.get('bgw', 14000))
    ld.color = (1.0, 1.0, 1.0)
    lo = bpy.data.objects.new('SLIDE_bg_light', ld)
    scene.collection.objects.link(lo)
    lo.location = tgt + mirror * float(KV.get('ld', 80))
    lo.rotation_euler = (tgt - lo.location).to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False
    # Light-linked to the floor only: it makes the background gradient without touching the
    # hardware or the sketch (unlinked, it blew the processor out and thickened every line).
    rc = bpy.data.collections.new('SLIDE_bg_receivers')
    rc.objects.link(grid)
    lo.light_linking.receiver_collection = rc
    # The scene's three Area lights reflected in the glossy floor as hot spots in the top
    # corners: exclude the floor from them (they still light the hardware).
    xc = bpy.data.collections.new('SLIDE_floor_excluded')
    xc.objects.link(grid)
    xc.collection_objects[0].light_linking.link_state = 'EXCLUDE'   # its only member: the floor
    for l in ('Area', 'Area.001', 'Area.002'):
        O[l].light_linking.receiver_collection = xc
    # The floor sits ~1 m under the drawing, so its reflection of every line showed as a soft
    # offset double (bold lines, ghost "ROUTER"/"DELAY LINES"): the drawing doesn't reflect.
    for ob in scene.objects:
        if ob.name.startswith(('08b_Card', 'glowing-diagram-circle')):
            ob.visible_glossy = False
    # The alpha/emission boost only exists to survive transparency; undo it over the floor.
    for mn in SKETCH_MATS:
        nt = bpy.data.materials[mn].node_tree
        if 'SLIDE_alpha_boost' in nt.nodes:
            nt.nodes['SLIDE_alpha_boost'].inputs[1].default_value = 1.0
        e = nt.nodes.get('Math')
        if e and abs(e.inputs[1].default_value - 10.0) < 1e-3:
            e.inputs[1].default_value = 6.3

tag = ('_shadow' if SHADOW else '') + ('_preview' if PREVIEW else '')
kind = 'background' if BG else 'transparent'
scene.render.filepath = os.path.join(OUT_DIR, f"QS_architecture_{VIEW}_{kind}{tag}.png")

if not PREVIEW:
    suffix = '_shadow' if SHADOW else ('_bg' if BG else '')
    blend_out = os.path.join(HERE, f"sh_18_architecture_slide_{VER}_{VIEW}{suffix}.blend")
    scene.render.resolution_percentage = 100
    bpy.ops.wm.save_as_mainfile(filepath=blend_out, copy=True)
    print("SAVED BLEND", blend_out)
bpy.ops.render.render(write_still=True)
print("RENDERED", scene.render.filepath)
