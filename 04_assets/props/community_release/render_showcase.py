"""Showcase stills for the community-release assets. Never saves the .blend.

  blender -b --factory-startup <Asset>.blend --python render_showcase.py -- preview [shot ...]
  blender -b --factory-startup <Asset>.blend --python render_showcase.py -- final   [shot ...]

preview: Workbench, half size, into <asset folder>/renders/_preview/ (framing check, no GPU load)
final:   Cycles on the GPU (OptiX), 1920x1080 JPEG into <asset folder>/renders/.
         GPU budget (studio rule): each still capped at 60 s of sampling, then a 30 s cool-down.
"""
import bpy, sys, os, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "preview"
ONLY = set(argv[1:])
TIME_LIMIT = 60
COOLDOWN = 30

sc = bpy.context.scene
blend_dir = os.path.dirname(bpy.data.filepath)
is_sc = "Superconducting" in bpy.data.filepath
out_dir = os.path.join(blend_dir, "renders", "_preview" if MODE == "preview" else "")
os.makedirs(out_dir, exist_ok=True)
prefix = "SCQC" if is_sc else "NAQC"
name = "Superconducting_QC" if is_sc else "Neutral_Atom_QC"

backdrop = bpy.data.materials["Showcase_Backdrop"].node_tree.nodes["Principled BSDF"]
world_bg = sc.world.node_tree.nodes["Background"]


def objs(*names):
    return [bpy.data.objects[n] for n in names if n in bpy.data.objects]


def coll_objs(cname):
    c = bpy.data.collections.get(cname)
    return list(c.all_objects) if c else []


def set_dark():
    backdrop.inputs["Base Color"].default_value = (0.012, 0.012, 0.013, 1)
    world_bg.inputs["Color"].default_value = (0.004, 0.004, 0.005, 1)


def set_light():
    backdrop.inputs["Base Color"].default_value = (0.55, 0.56, 0.58, 1)
    world_bg.inputs["Color"].default_value = (0.18, 0.18, 0.19, 1)


def clay_material():
    m = bpy.data.materials.get("_Showcase_ClayWire") or bpy.data.materials.new("_Showcase_ClayWire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    clay = nt.nodes.new("ShaderNodeBsdfDiffuse")
    clay.inputs["Color"].default_value = (0.62, 0.62, 0.6, 1)
    wire = nt.nodes.new("ShaderNodeBsdfDiffuse")
    wire.inputs["Color"].default_value = (0.03, 0.03, 0.035, 1)
    wf = nt.nodes.new("ShaderNodeWireframe")
    wf.use_pixel_size = True
    wf.inputs["Size"].default_value = 0.0  # plain clay: wireframe off (too dense at 1-5 M tris)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(wf.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(clay.outputs["BSDF"], mix.inputs[1])
    nt.links.new(wire.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


# shot = (label, camera, setup(), frame, square)
def setup_none():
    pass


hidden_state = {}


def hide(objlist, flag=True):
    for o in objlist:
        hidden_state.setdefault(o.name, o.hide_render)
        o.hide_render = flag


def restore():
    for n, v in hidden_state.items():
        bpy.data.objects[n].hide_render = v
    hidden_state.clear()
    bpy.context.view_layer.material_override = None
    set_dark()


def clay():
    bpy.context.view_layer.material_override = clay_material()


if is_sc:
    SHOTS = [
        ("01_hero", "CAM_Hero", setup_none, 1, False),
        ("02_hero_light_studio", "CAM_Hero", set_light, 1, False),
        ("03_chandelier", "CAM_Chandelier", setup_none, 1, False),
        ("04_qpu_closeup", "CAM_QPU", setup_none, 1, False),
        ("05_front", "CAM_Front", setup_none, 1, False),
        ("06_closed_vacuum_can", "CAM_Hero", lambda: hide(objs("SCQC_Vacuum_Can"), False), 1, False),
        ("07_clay", "CAM_Hero", clay, 1, False),
        ("thumbnail", "CAM_Hero", setup_none, 1, True),
    ]
else:
    end = sc.frame_end
    SHOTS = [
        ("01_hero", "CAM_Hero", setup_none, 1, False),
        ("02_hero_light_studio", "CAM_Hero", set_light, 1, False),
        ("03_vacuum_chamber", "CAM_Chamber", setup_none, end, False),
        ("04_front", "CAM_Front", setup_none, 1, False),
        ("05_control_rack", "CAM_Rack", setup_none, 1, False),
        ("06_clean_variant", "CAM_Hero",
         lambda: hide(coll_objs("NAQC_Cable_Mess (optional)") + coll_objs("NAQC_Lasers_And_Atoms (optional)")),
         1, False),
        ("07_clay", "CAM_Hero", clay, 1, False),
        ("thumbnail", "CAM_Hero", setup_none, 1, True),
    ]

if MODE == "final":
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    sc.cycles.denoising_use_gpu = True
    sc.cycles.time_limit = TIME_LIMIT
    sc.render.resolution_percentage = 100
    print("[showcase] GPU:", [d.name for d in p.devices if d.use] or "NONE (CPU)")
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"
    sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_shadows = True
    sc.render.resolution_percentage = 50

first = True
for label, cam, setup, frame, square in SHOTS:
    if ONLY and label not in ONLY:
        continue
    if not first and MODE == "final":
        print(f"[showcase] cool-down {COOLDOWN}s")
        time.sleep(COOLDOWN)
    first = False
    restore()
    setup()
    sc.frame_set(frame)
    c = bpy.data.objects[cam]
    sc.camera = c
    lens0 = c.data.lens
    if square:
        sc.render.resolution_x = sc.render.resolution_y = 1024
        c.data.lens = lens0 * 0.62
    else:
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    ext = ".png" if square else ".jpg"
    sc.render.image_settings.file_format = "PNG" if square else "JPEG"
    sc.render.filepath = os.path.join(out_dir, f"{name}_{label}{ext}")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    c.data.lens = lens0
    print(f"[showcase] {label}: {time.time() - t:.1f}s -> {sc.render.filepath}")
restore()
