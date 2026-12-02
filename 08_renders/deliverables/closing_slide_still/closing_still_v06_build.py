"""Build closing_slide_still_v06.blend from closing_slide_still_v05.blend (never writes v05).

History: the first v06 (shallow DOF, f/0.008) was rejected: "the bokeh ruined this shot" (user,
Dec 2). User, Dec 2: "please try a version with a darker base. overrun v06". So v06 is now v05
with only the base plate darker; no DOF change (v05's f/2, no visible blur).

Base plate (`buttom_panel`, material `Material.006`, single user): metallic satin steel, base
colour 0.42 in v02-v05 -> BASE_COLOR (dark gunmetal). Roughness kept at 0.32, so it still catches
the reflection_elements and the rim light as bands, just lower in value.

Run:  blender -b --factory-startup --python closing_still_v06_build.py -- [--force]
"""
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "closing_slide_still_v05.blend")
OUT = os.path.join(HERE, "closing_slide_still_v06.blend")

BASE_COLOR = 0.12           # v05: 0.42 (linear, ACEScg working space); slight cool tint kept

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if os.path.exists(OUT) and "--force" not in ARGS:
    raise SystemExit(f"{OUT} exists; pass --force to rebuild")

bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
sc.render.filepath = "//Render/closing_still_v06_"

mat = bpy.data.objects["buttom_panel"].data.materials[0]
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
c = BASE_COLOR
bsdf.inputs["Base Color"].default_value = (c, c, c * 1.03, 1.0)
print("[STILL6] %s base colour %.2f, roughness %.2f, f/%g" % (mat.name, c,
      bsdf.inputs["Roughness"].default_value, sc.camera.data.dof.aperture_fstop))

bpy.ops.wm.save_mainfile()
print("[STILL6] BUILT OK", OUT)
