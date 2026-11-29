"""Make an EEVEE copy of SH_02 v04 (placeholder frames for the hazy part). Usage:
blender -b --factory-startup --python eevee_setup.py -- SRC.blend DST.blend [test_out_prefix frames...]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
src, dst = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=src)
S = bpy.data.scenes["Scene"]
bpy.context.window.scene = S
S.render.engine = "BLENDER_EEVEE"
e = S.eevee
e.taa_render_samples = 64
for k, v in (("use_volumetric_shadows", False), ("volumetric_samples", 128), ("volumetric_tile_size", "4"),
             ("volumetric_end", 200.0), ("bokeh_max_size", 400.0), ("use_shadows", False), ("use_raytracing", False)):
    if hasattr(e, k):
        try:
            setattr(e, k, v)
        except Exception as ex:
            print("SKIP", k, ex)
for m in bpy.data.materials:
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    if hasattr(m, "use_transparency_overlap"):
        m.use_transparency_overlap = True
S.camera.data.dof.use_dof = False   # blended surfaces write no depth, so EEVEE DOF blurs everything
S.eevee.bokeh_max_size = 100
S.render.filepath = "//../../08_renders/Final_draft/sh_02_v04_eevee/SH_02_v04_eevee_"
bpy.ops.wm.save_as_mainfile(filepath=dst)
print("SAVED", dst)
if len(a) > 2:
    S.render.image_settings.file_format = "PNG"
    S.render.use_compositing = True
    for f in a[3:]:
        S.frame_set(int(f))
        S.render.filepath = a[2] + "%04d.png" % int(f)
        t = time.time()
        bpy.ops.render.render(write_still=True, scene=S.name)
        print("EEVEE", f, round(time.time() - t, 1), flush=True)
