"""Builds the free community-release asset files (CC0) from the film's production assets.

Run (one asset per Blender process):
  blender -b --factory-startup --python build_community_release.py -- scqc
  blender -b --factory-startup --python build_community_release.py -- naqc

Sources are only READ, never saved:
  scqc  Superconducting quantum computer = chandelier ('Quantum_Comp' in
        04_assets/props/Generic Superconducting Quantum Computer.blend)
        + support frame and services ('chandelier-holder' in ai_models/chandelier-holder.blend)
  naqc  Neutral-atom quantum computer = collection 'NAQC' in
        05_shots/SH_1/sh_01_04quantum_computers_room-AI-assisted.blend (the user's polished SH_1 version)

Output: 04_assets/props/community_release/<Asset>/<Asset>.blend (+ blender_assets.cats.txt)

Release conventions (see AGENTS.md in this folder):
  * Real-world metres, floor at z = 0, asset origin = floor centre, front faces -Y.
  * One root collection marked as an asset; everything is parented to one root empty.
  * Object, mesh, curve and material names carry the asset prefix (SCQC_ / NAQC_).
  * Everything packed, no linked libraries, no third-party textures of unknown licence.
  * A 'Showcase' collection (studio, lights, cameras) sits beside the asset, not inside it.
"""
import bpy, sys, os, re, math, uuid
from mathutils import Vector, Matrix

REPO = r"C:\Users\mrgav\Documents\GitHub\QS-Blueprint-Colab"
PROPS = os.path.join(REPO, "04_assets", "props")
OUT_ROOT = os.path.join(PROPS, "community_release")

SRC_QC = os.path.join(PROPS, "Generic Superconducting Quantum Computer.blend")
SRC_CHH = os.path.join(PROPS, "ai_models", "chandelier-holder.blend")
SRC_SH1 = os.path.join(REPO, "05_shots", "SH_1", "sh_01_04quantum_computers_room-AI-assisted.blend")

AUTHOR = "Muza Science"
LICENSE = "CC0 1.0 Universal (public domain)"
CATALOG_UUID = "6f1d3c52-8b0e-4f7a-9a51-2f3c4b7d9e10"
CATALOG_PATH = "Quantum Computing"

ACRONYMS = {"led": "LED", "lcd": "LCD", "ui": "UI", "qpu": "QPU", "peek": "PEEK", "alu": "Aluminium",
            "disp": "Display", "b": "B"}


# ---------------------------------------------------------------- helpers
def log(*a):
    print("[release]", *a)


def pretty(s):
    parts = [p for p in re.split(r"[_\s\.\-]+", s) if p]
    return "_".join(ACRONYMS.get(p.lower(), p[:1].upper() + p[1:]) for p in parts)


def reset_file():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    bpy.data.orphans_purge(do_recursive=True)


def append_collection(path, name):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        assert name in src.collections, f"{name} not in {path}"
        dst.collections = [name]
    c = dst.collections[0]
    bpy.context.scene.collection.children.link(c)
    log("appended", name, "from", os.path.basename(path), "->", c.name, len(c.all_objects), "objects")
    return c


def localise_everything():
    """Make every linked ID local and drop the libraries, so the file stands alone."""
    for lib in list(bpy.data.libraries):
        users = [i for coll in (bpy.data.node_groups, bpy.data.materials, bpy.data.objects,
                                bpy.data.meshes, bpy.data.collections, bpy.data.images)
                 for i in coll if i.library == lib]
        log("library", lib.name, "->", [u.name for u in users])
        for u in users:
            try:
                u.make_local()
            except Exception as e:
                log("  make_local failed", u.name, e)
    bpy.data.orphans_purge(do_recursive=True)
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    bpy.data.orphans_purge(do_recursive=True)


def lin(hexs):
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


def principled(name, base, metal=0.0, rough=0.5, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = base
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = aniso
    m.diffuse_color = base
    m.metallic = metal
    m.roughness = rough
    return m, b


def brushed_gold():
    """Procedural gold plating (replaces the old 'Gold.Steel', whose textures had an unknown licence)."""
    m, b = principled("SCQC_Gold_Plating", (1.0, 0.72, 0.33, 1.0), metal=1.0, rough=0.22, aniso=0.6)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 140.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.0
    nz.inputs["Detail"].default_value = 8.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.16
    mr.inputs["To Max"].default_value = 0.32
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m


def replace_material(old, new):
    for o in bpy.data.objects:
        for s in o.material_slots:
            if s.material == old:
                s.material = new
    for d in list(bpy.data.meshes) + list(bpy.data.curves):
        for i, mm in enumerate(d.materials):
            if mm == old:
                d.materials[i] = new
    bpy.data.materials.remove(old)


def name_data_after_objects(objs, strip=r"_(\d+|[A-Z]\d*)$"):
    """Mesh/curve data takes the object's name; shared data gets the name without the numeric suffix."""
    seen = {}
    for o in sorted(objs, key=lambda o: o.name):
        if o.data is None or o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        if o.data.users > 1:
            base = re.sub(strip, "", o.name)
            if o.data not in seen:
                seen[o.data] = base
                o.data.name = base
        else:
            o.data.name = o.name


def bbox(objs, meshes_only=False):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    types = {"MESH"} if meshes_only else {"MESH", "CURVE", "FONT"}
    for o in objs:
        if o.type in types and not o.hide_render:
            oe = o.evaluated_get(dg)
            pts += [oe.matrix_world @ Vector(v) for v in oe.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)])
    mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx


def objs_by_prefix(*names):
    return [bpy.data.objects[n] for n in names if n in bpy.data.objects]


def pack_images():
    for im in bpy.data.images:
        if im.source == "FILE" and not im.packed_file:
            try:
                im.pack()
                log("packed", im.name)
            except Exception as e:
                log("PACK FAILED", im.name, e)
        if im.packed_file:
            im.filepath = "//textures/" + bpy.path.clean_name(im.name) + os.path.splitext(im.filepath)[1]


def mark_asset(coll, desc, tags, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    coll.asset_mark()
    ad = coll.asset_data
    ad.description = desc
    ad.author = AUTHOR
    ad.license = LICENSE
    ad.copyright = ("CC0: no rights reserved. Made by Muza Science (muzascience.com); "
                    "credit is appreciated, not required.")
    for t in tags:
        ad.tags.new(t, skip_if_exists=True)
    ad.catalog_id = CATALOG_UUID
    with open(os.path.join(out_dir, "blender_assets.cats.txt"), "w", newline="\n") as f:
        f.write("# This is an Asset Catalog Definition file for Blender.\n#\n"
                "# Empty lines and lines starting with `#` will be ignored.\n"
                "# The first non-ignored line should be the version indicator.\n"
                "# Other lines are of the format \"UUID:catalog/path/for/assets:simple catalog name\"\n\n"
                "VERSION 1\n\n"
                f"{CATALOG_UUID}:{CATALOG_PATH}:{CATALOG_PATH}\n")


# ---------------------------------------------------------------- showcase studio
def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_showcase(prefix, size, cams, key_target):
    """A curved cyclorama, three area lights, a dark world and named cameras.
    Lives in 'Showcase (not part of asset)' so appending the asset brings none of it."""
    sc = bpy.context.scene
    show = bpy.data.collections.new("Showcase (not part of asset)")
    sc.collection.children.link(show)

    # cyclorama: floor that bends up into a back wall
    w, depth, h, r = size
    me = bpy.data.meshes.new("Showcase_Cyclorama")
    verts, faces = [], []
    prof = []
    for i in range(0, 9):  # floor runs far towards (and behind) the cameras
        prof.append((-2.5 * depth + i * (2.5 * depth / 8), 0.0))
    for i in range(1, 13):
        a = (i / 12) * math.pi / 2
        prof.append((r * math.sin(a), r - r * math.cos(a)))
    prof.append((r, h))
    yoff = depth * 0.5 - r
    for (y, z) in prof:
        verts += [(-w / 2, y + yoff, z), (w / 2, y + yoff, z)]
    for i in range(len(prof) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    cyc = bpy.data.objects.new("Showcase_Cyclorama", me)
    show.objects.link(cyc)
    bm, bb = principled("Showcase_Backdrop", (0.012, 0.012, 0.013, 1), rough=0.55)
    me.materials.append(bm)

    def area(name, loc, size_, power, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size_
        ld.energy = power
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        look_at(lo, key_target)
        show.objects.link(lo)
        return lo

    s = max(w, depth) / 30
    area("Showcase_Key", Vector((-7, -8, 9)) * s * 1.0, (5 * s, 5 * s), 2500 * s * s, (1.0, 0.97, 0.93))
    area("Showcase_Rim", Vector((8, 7, 6)) * s, (6 * s, 2 * s), 1800 * s * s, (0.92, 0.95, 1.0))
    area("Showcase_Fill", Vector((9, -9, 2.5)) * s, (8 * s, 8 * s), 400 * s * s)

    for name, loc, tgt, lens in cams:
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.05
        cd.clip_end = 300
        co = bpy.data.objects.new(name, cd)
        co.location = loc
        look_at(co, tgt)
        cd.dof.use_dof = False
        show.objects.link(co)
    sc.camera = bpy.data.objects[cams[0][0]]

    world = bpy.data.worlds.new("Showcase_World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.004, 0.004, 0.005, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.world = world
    return show


def render_settings():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "GPU"
    sc.cycles.samples = 256
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.01
    sc.cycles.use_denoising = True
    sc.cycles.time_limit = 0
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 25
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92


def finish(asset_coll, root, prefix, out_dir, blend_name):
    # tidy leftovers from the sources
    for w in list(bpy.data.worlds):
        if w != bpy.context.scene.world:
            bpy.data.worlds.remove(w)
    bpy.data.orphans_purge(do_recursive=True)
    pack_images()
    # Lighter viewport, identical render: subdivision one level lower and curves at half
    # resolution in the viewport only; render levels stay what they were in the film.
    for o in asset_coll.all_objects:
        for m in o.modifiers:
            if m.type == "SUBSURF" and m.levels >= m.render_levels and m.render_levels > 0:
                m.levels = m.render_levels - 1
        if o.type == "CURVE" and o.data.render_resolution_u == 0:
            o.data.render_resolution_u = o.data.resolution_u
            o.data.resolution_u = max(3, o.data.resolution_u // 2)
    # asset browser preview from the showcase thumbnail, when it has been rendered
    thumb = os.path.join(out_dir, "renders", blend_name.replace(".blend", "").replace(
        "Superconducting_Quantum_Computer", "Superconducting_QC").replace(
        "Neutral_Atom_Quantum_Computer", "Neutral_Atom_QC") + "_thumbnail.png")
    if os.path.exists(thumb):
        try:
            with bpy.context.temp_override(id=asset_coll):
                bpy.ops.ed.lib_id_load_custom_preview(filepath=thumb)
            log("asset preview set from", os.path.basename(thumb))
        except Exception as e:
            log("WARNING preview not set:", e)
    else:
        log("no thumbnail yet; run render_showcase.py final, then rebuild for the asset preview")
    for o in asset_coll.all_objects:
        for c in o.constraints:
            tgt = getattr(c, "target", None)
            if tgt and tgt.name not in asset_coll.all_objects:
                log("WARNING constraint target outside asset:", o.name, c.name, tgt.name)
        ad = o.animation_data
        if ad:
            for d in ad.drivers:
                for v in d.driver.variables:
                    for t in v.targets:
                        if t.id and getattr(t.id, "name", "") not in asset_coll.all_objects:
                            log("WARNING driver target outside asset:", o.name, d.data_path, t.id)
    bad = [m.name for m in bpy.data.materials if not m.name.startswith((prefix, "Showcase"))]
    if bad:
        log("WARNING materials without prefix:", bad)
    bad = [o.name for o in asset_coll.all_objects if not o.name.startswith(prefix)]
    if bad:
        log("WARNING objects without prefix:", bad)
    log("libraries left:", [l.name for l in bpy.data.libraries])
    log("images:", [(i.name, bool(i.packed_file)) for i in bpy.data.images])
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, blend_name)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    log("SAVED", path, round(os.path.getsize(path) / 1e6, 2), "MB")


# ---------------------------------------------------------------- SCQC
SCQC_OBJ = {
    "Computer Base": "SCQC_Chandelier_Plates",
    "Cylinder.002": "SCQC_Central_Column",
    "Cylinder.001": "SCQC_Twisted_Pair_Wiring",
    "Cylinder.003": "SCQC_Plate_Clamps",
    "Metal column": "SCQC_Coax_Lines",
    "Cylinder.004": "SCQC_Circulator_Stack",
    "Cube.003": "SCQC_QPU_Package",
    "Cube.006": "SCQC_QPU_Chip",
    "Cube": "SCQC_Readout_Block_A",
    "Cube.002": "SCQC_Readout_Block_B",
    "Cylinder.007": "SCQC_SMA_Connectors_A1",
    "Cylinder.008": "SCQC_SMA_Connectors_A2",
    "Cylinder.005": "SCQC_SMA_Connectors_B1",
    "Cylinder.006": "SCQC_SMA_Connectors_B2",
    "NurbsCurve": "SCQC_Still_Pumping_Line",
    "NurbsCurve.001": "SCQC_QPU_Flex_Cables_A",
    "NurbsCurve.002": "SCQC_QPU_Flex_Cables_B",
    "NurbsCurve.003": "SCQC_QPU_Chip_Leads",
    "Focus Point.001": "SCQC_Focus_Target",
    "CHH_Frame": "SCQC_Support_Frame",
    "CHH_TopHardware": "SCQC_Pulse_Tube_And_Plumbing",
    "CHH_Cables": "SCQC_Cable_Looms",
    "CHH_Rack": "SCQC_Control_Electronics_Rack",
    "CHH_Cabinets": "SCQC_Compressor_Cabinet",
    "CHH_Extras": "SCQC_Scroll_Pump_And_Bellows",
    "CHH_Extras.Gas": "SCQC_Gas_Cylinders",
}
SCQC_MAT = {
    "Ion trap metal": "SCQC_Gold_Plated_Copper",
    "Steel": "SCQC_Steel",
    "Black Metal.001": "SCQC_Black_Metal",
    "Grey metal matt": "SCQC_Grey_Metal_Matte",
    "Chip": "SCQC_QPU_Chip",
    "Chip2": "SCQC_QPU_Chip_Pattern",
}


def build_scqc():
    reset_file()
    sc = bpy.context.scene
    qc = append_collection(SRC_QC, "Quantum_Comp")
    chh = append_collection(SRC_CHH, "chandelier-holder")
    localise_everything()

    gold_old = bpy.data.materials.get("Gold.Steel")
    if gold_old:
        replace_material(gold_old, brushed_gold())
    bpy.data.orphans_purge(do_recursive=True)

    for old, new in SCQC_MAT.items():
        m = bpy.data.materials.get(old)
        if m:
            m.name = new
    for m in bpy.data.materials:
        if m.name.startswith("CHH_"):
            m.name = "SCQC_" + pretty(m.name[4:])
    for im in bpy.data.images:
        if im.name.startswith("CHH_"):
            im.name = "SCQC_" + pretty(im.name[4:])
        elif im.name.startswith("Metal028"):
            im.name = "SCQC_ambientCG_" + im.name.split(".jpg")[0]

    objs = list(qc.all_objects) + list(chh.all_objects)
    # coax loops: number them top to bottom
    from_qc = set(qc.all_objects)
    bpy.context.view_layer.update()  # appended objects report identity matrix_world until evaluated
    loops = sorted([o for o in objs if o.name.startswith(("Loop", "Spiral"))],
                   key=lambda o: (-round(o.matrix_world.translation.z, 1), o.name))
    for i, o in enumerate(loops, 1):
        o.name = f"SCQC_Coax_Loop_{i:02d}"
    for o in objs:
        if o.name in SCQC_OBJ:
            o.name = SCQC_OBJ[o.name]
    holder_empty = next((o for o in objs if o.type == "EMPTY" and o.name == "chandelier-holder"), None)

    # new structure
    root_coll = bpy.data.collections.new("SCQC_Superconducting_Quantum_Computer")
    sc.collection.children.link(root_coll)
    subs = {k: bpy.data.collections.new(v) for k, v in {
        "chand": "SCQC_Chandelier (cryostat insert)",
        "frame": "SCQC_Frame_And_Services",
        "elec": "SCQC_Electronics_And_Gas",
        "can": "SCQC_Vacuum_Can (optional, hidden)",
    }.items()}
    for c in subs.values():
        root_coll.children.link(c)

    root = bpy.data.objects.new("SCQC_root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 1.0
    root_coll.objects.link(root)

    FLOOR = -1.55  # the holder's floor (build_chandelier_holder.py)
    lift = Matrix.Translation((0, 0, -FLOOR))
    # In SH_1 the holder instance is turned -0.2371 rad against the chandelier. Keep that relative
    # turn, with the frame square to the axes: the chandelier gets +0.2371 rad about its own axis.
    turn = Matrix.Rotation(0.23713767528533936, 4, "Z")
    bpy.context.view_layer.update()
    for o in objs:
        if o == holder_empty:
            continue
        for c in list(o.users_collection):
            c.objects.unlink(o)
        n = o.name
        if n.startswith(("SCQC_Support_Frame", "SCQC_Pulse_Tube", "SCQC_Cable_Looms")):
            subs["frame"].objects.link(o)
        elif n.startswith(("SCQC_Control", "SCQC_Compressor", "SCQC_Scroll", "SCQC_Gas")):
            subs["elec"].objects.link(o)
        else:
            subs["chand"].objects.link(o)
    for o in objs:
        if o == holder_empty:
            continue
        if o.parent is None or o.parent == holder_empty:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_world = lift @ (turn @ mw if o in from_qc else mw)
    if holder_empty:
        bpy.data.objects.remove(holder_empty)
    for c in (qc, chh):
        bpy.data.collections.remove(c)

    # optional outer vacuum can (closed-fridge look), hidden by default
    plates = bpy.data.objects["SCQC_Chandelier_Plates"]
    pmn, pmx = bbox([plates])
    chand_mn, _ = bbox(list(subs["chand"].all_objects))
    can_top = pmx.z - 0.30
    can_bot = chand_mn.z - 0.25
    r = 0.78
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=can_top - can_bot,
                                        location=(0, 0, (can_top + can_bot) / 2))
    can = bpy.context.active_object
    can.name = can.data.name = "SCQC_Vacuum_Can"
    for c in list(can.users_collection):
        c.objects.unlink(can)
    subs["can"].objects.link(can)
    import bmesh
    bm_ = bmesh.new()
    bm_.from_mesh(can.data)
    top = [f for f in bm_.faces if f.normal.z > 0.9]
    bmesh.ops.delete(bm_, geom=top, context="FACES")
    bm_.to_mesh(can.data)
    bm_.free()
    for p in can.data.polygons:
        p.use_smooth = True
    sol = can.modifiers.new("Thickness", "SOLIDIFY")
    sol.thickness = 0.008
    bev = can.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 4
    bev.limit_method = "ANGLE"
    canm, _ = principled("SCQC_Vacuum_Can_Aluminium", (0.80, 0.80, 0.82, 1), metal=1.0, rough=0.28, aniso=0.4)
    can.data.materials.append(canm)
    can.parent = root
    can.hide_viewport = True
    can.hide_render = True

    name_data_after_objects(list(root_coll.all_objects))

    mn, mx = bbox(list(root_coll.all_objects))
    log("SCQC bbox", tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx))
    for o in root_coll.all_objects:
        if o.type in {"MESH", "CURVE"} and not o.hide_render and bbox([o])[0].z < -0.05:
            log("BELOW FLOOR", o.name, round(bbox([o])[0].z, 2), o.parent.name if o.parent else None)

    render_settings()
    cx = (mn.x + mx.x) / 2
    cmn, cmx = bbox(list(subs["chand"].all_objects), meshes_only=True)
    cc = (cmn + cmx) / 2
    qmn, qmx = bbox([bpy.data.objects["SCQC_QPU_Package"], bpy.data.objects["SCQC_QPU_Chip"]], meshes_only=True)
    qp = (qmn + qmx) / 2
    log("chandelier centre", tuple(round(v, 2) for v in cc), "QPU centre", tuple(round(v, 2) for v in qp))
    add_showcase("SCQC", (140, 30, 16, 6), [
        ("CAM_Hero", (cx - 6.7, -11.6, 3.9), (cx + 0.1, 0.2, 2.85), 35),
        ("CAM_Chandelier", (cc.x + 2.6, cc.y - 6.6, cc.z + 0.3), tuple(cc), 35),
        ("CAM_QPU", (qp.x + 0.9, qp.y - 2.2, qp.z + 0.2), (qp.x, qp.y, qp.z + 0.25), 50),
        ("CAM_Front", (cx, -13.5, 2.8), (cx, 0.0, 2.75), 40),
    ], key_target=(0, 0, 2.5))

    sc.frame_start, sc.frame_end = 1, 1
    out_dir = os.path.join(OUT_ROOT, "Superconducting_Quantum_Computer")
    mark_asset(root_coll,
               "Generic superconducting quantum computer: a dilution-refrigerator 'chandelier' with its QPU, "
               "coax and wiring, hung in an aluminium support frame with pulse-tube plumbing, control rack, "
               "compressor cabinet and gas cylinders. Real-world scale (metres), origin at floor centre, front faces -Y. "
               "Optional closed vacuum can in its own hidden collection. Made for science explainer films.",
               ["quantum computer", "superconducting", "dilution refrigerator", "cryostat", "chandelier",
                "qubit", "QPU", "laboratory", "science", "physics", "technology", "explainer", "CC0"],
               out_dir)
    finish(root_coll, root, "SCQC", out_dir, "Superconducting_Quantum_Computer.blend")


# ---------------------------------------------------------------- NAQC
NAQC_COLL = {
    "NAQC": "NAQC_Neutral_Atom_Quantum_Computer",
    "NAQC_Enclosure": "NAQC_Enclosure",
    "NAQC_Table_Optics": "NAQC_Optical_Table",
    "NAQC_Vacuum": "NAQC_Vacuum_System",
    "NAQC_Racks": "NAQC_Control_Racks",
    "NAQC_Cables": "NAQC_Cables",
    "NAQC_Beams": "NAQC_Lasers_And_Atoms (optional)",
    "NAQC_Helpers": "NAQC_Helpers",
    "NAQC_Cable_Mess": "NAQC_Cable_Mess (optional)",
}


def build_naqc():
    reset_file()
    sc = bpy.context.scene
    na = append_collection(SRC_SH1, "NAQC")
    localise_everything()

    for c in [na] + list(na.children_recursive):
        base = re.sub(r"\.\d{3}$", "", c.name)
        if base in NAQC_COLL:
            c.name = NAQC_COLL[base]

    objs = list(na.all_objects)
    dive = bpy.data.objects.get("NAQC_DiveTarget")
    if dive:  # SH_1 camera helper, not useful outside the film
        bpy.data.objects.remove(dive)
    objs = list(na.all_objects)

    for o in objs:
        n = o.name
        if n == "generic-quantum-logo":
            o.name = "NAQC_Logo_Plinth"
        elif n == "generic-quantum-logo.001":
            o.name = "NAQC_Logo_Service_Cabinet"
        elif n == "NAQC_Atoms":
            o.name = "NAQC_Focus_Target_Atoms"
        elif n.startswith("NAF_"):
            o.name = "NAQC_Mess_" + pretty(n[4:])
        elif n.startswith("NA_"):
            o.name = "NAQC_" + pretty(n[3:])
    root = bpy.data.objects["NAQC_root"]

    for m in bpy.data.materials:
        if m.name.startswith("NAF_"):
            m.name = "NAQC_" + pretty(m.name[4:])
        elif m.name.startswith("NA_"):
            m.name = "NAQC_" + pretty(m.name[3:])
    # the two logo materials share one image
    logo_img = None
    for mname, new in (("generic-quantum-logo", "NAQC_Logo_Generic_Quantum_A"),
                       ("generic-quantum-logo.001", "NAQC_Logo_Generic_Quantum_B")):
        m = bpy.data.materials.get(mname)
        if not m:
            continue
        m.name = new
        for nd in m.node_tree.nodes:
            if nd.type == "TEX_IMAGE" and nd.image:
                if logo_img is None:
                    logo_img = nd.image
                    logo_img.name = "NAQC_Generic_Quantum_Logo"
                else:
                    nd.image = logo_img

    # door animation: keep the user's slide, start it at frame 1
    door = bpy.data.objects.get("NAQC_Door_R")
    door_end = 1
    if door and door.animation_data and door.animation_data.action:
        act = door.animation_data.action
        act.name = "NAQC_Door_R_Slide_Open"
        fr0 = act.frame_range[0]
        shift = 1 - fr0

        def fcurves_of(a):
            if hasattr(a, "fcurves") and len(getattr(a, "fcurves", [])):
                return list(a.fcurves)
            out = []
            for layer in getattr(a, "layers", []):
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        out += list(cb.fcurves)
            return out
        for fc in fcurves_of(act):
            for kp in fc.keyframe_points:
                kp.co.x += shift
                kp.handle_left.x += shift
                kp.handle_right.x += shift
        door_end = int(act.frame_range[1] + shift)
        act.use_fake_user = True
        log("door action", act.name, "now 1 -", door_end)

    # strip anything left on other objects from the film (none expected)
    for o in objs:
        if o.name != "NAQC_Door_R" and o.animation_data and o.animation_data.action:
            log("WARNING other animation:", o.name, o.animation_data.action.name)

    root.location = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    name_data_after_objects(list(na.all_objects))

    mn, mx = bbox(list(na.all_objects))
    log("NAQC bbox", tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx))
    atoms = bpy.data.objects["NAQC_Focus_Target_Atoms"].matrix_world.translation.copy()
    log("atoms at", tuple(round(v, 3) for v in atoms))

    rmn, rmx = bbox(objs_by_prefix("NAQC_Rack_Instruments", "NAQC_Rack_Cabinet"), meshes_only=True)
    rc = (rmn + rmx) / 2
    mn, mx = bbox(list(na.all_objects), meshes_only=True)
    log("NAQC mesh bbox", tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx), "rack centre", tuple(round(v, 2) for v in rc))
    render_settings()
    add_showcase("NAQC", (100, 22, 12, 4), [
        ("CAM_Hero", (-3.9, -6.9, 2.35), (0.0, 0.0, 1.05), 40),
        ("CAM_Chamber", (atoms.x + 0.55, atoms.y - 1.55, atoms.z + 0.35), tuple(atoms), 55),
        ("CAM_Front", (-0.05, -8.6, 1.3), (-0.05, 0.0, 1.2), 45),
        ("CAM_Rack", (rc.x + 1.2, mn.y - 2.3, rc.z + 0.3), (rc.x, mn.y + 0.3, rc.z), 40),
    ], key_target=(0, 0, 1.0))
    sc.frame_start, sc.frame_end = 1, max(door_end, 1)
    sc.frame_set(1)

    out_dir = os.path.join(OUT_ROOT, "Neutral_Atom_Quantum_Computer")
    mark_asset(na,
               "Generic neutral-atom quantum computer: an enclosed optical table with a vacuum chamber, "
               "magnetic coils, optics, red trapping lasers and a glowing atom array, beside control racks. "
               "Fictional 'Generic Quantum' branding. Optional laser/atom and messy-cable collections, "
               "and a sliding-door animation (action 'NAQC_Door_R_Slide_Open'). Real-world scale, origin at floor "
               "centre, front faces -Y. Made for science explainer films.",
               ["quantum computer", "neutral atom", "optical tweezers", "laser", "vacuum chamber",
                "optical table", "qubit", "laboratory", "science", "physics", "technology", "explainer", "CC0"],
               out_dir)
    finish(na, root, "NAQC", out_dir, "Neutral_Atom_Quantum_Computer.blend")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = argv[0] if argv else "scqc"
    {"scqc": build_scqc, "naqc": build_naqc}[which]()
