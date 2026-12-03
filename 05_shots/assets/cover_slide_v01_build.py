"""Cover slide v01: builds cover_slide_v01.blend from the copy of cavity_stills.blend.

Run once on the fresh copy (it saves). Never re-run over hand edits.
  blender -b cover_slide_v01.blend --python cover_slide_v01_build.py

What it does (user, Dec 3: match the client's cover slide, base metal + floor texture):
  1. Makes the hero unit-cell instance (unit-cell-Linked, x=2.6) real, so its mirror
     (the Fabry-Perot base) can take a local material: lathe-brushed chrome.
  2. Gives the floor (buttom_panel) its own textured material: smudges, roughness
     breakup, fine bump.
  3. Adds a soft white spot that pools light on the floor in front of the base.
     The chrome side reflects the floor right in front of it (the camera looks
     slightly down), so that pool is what puts the soft horizontal band on the metal.
Colours stay as they are; the client's desaturation is done in post (user).
"""
import bpy
from mathutils import Vector

# ---- parameters -------------------------------------------------------------
MIRROR_ROUGH_MIN, MIRROR_ROUGH_MAX = 0.05, 0.16
MIRROR_ANISO = 0.55          # circumferential (lathe) brushing
MIRROR_BASE = 0.85
FLOOR_BASE_A = 0.010         # linear albedo range of the smudges
FLOOR_BASE_B = 0.040
FLOOR_ROUGH_MIN, FLOOR_ROUGH_MAX = 0.10, 0.45
FLOOR_BUMP = 0.08
POOL_ENERGY = 700.0          # W
POOL_POS = Vector((2.6, -2.2, 4.2))
POOL_TARGET = Vector((2.6, -0.9, 0.49))
POOL_SPOT_DEG = 28.0
POOL_RADIUS = 0.35
BAND_ENERGY = 25.0           # wide soft strip in front of the base: its horizontal band on the chrome
BAND_SIZE = (8.0, 0.3)
BAND_POS = Vector((2.6, -3.0, 0.40))
BAND_TARGET = Vector((2.6, 0.0, 0.55))
# (Values above are the tuned ones from the Dec 3 session; the file was built with
#  first guesses and then tuned in place. Re-running gives the same result.)
# -----------------------------------------------------------------------------

scene = bpy.context.scene

# 1. hero cell real -----------------------------------------------------------
hero = bpy.data.objects["unit-cell-Linked"]
for o in bpy.context.view_layer.objects:
    o.select_set(False)
hero.select_set(True)
bpy.context.view_layer.objects.active = hero
with bpy.context.temp_override(selected_objects=[hero], active_object=hero, object=hero):
    bpy.ops.object.duplicates_make_real(use_base_parent=True, use_hierarchy=True)
made = [o for o in scene.objects if o.parent == hero]
print("made real:", [o.name for o in made])
mirror = next(o for o in made if o.data and o.data.materials and o.data.materials[0]
              and o.data.materials[0].name == "mirror")
mirror.name = "cover_mirror"

m = bpy.data.materials.new("cover_mirror_chrome")
nt = m.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (300, 0)
bs.inputs["Base Color"].default_value = (MIRROR_BASE,) * 3 + (1,)
bs.inputs["Metallic"].default_value = 1.0
bs.inputs["Anisotropic"].default_value = MIRROR_ANISO
tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-700, 0)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.location = (-450, 150)
nz.inputs["Scale"].default_value = 6.0
nz.inputs["Detail"].default_value = 6.0
mr = nt.nodes.new("ShaderNodeMapRange"); mr.location = (-200, 150)
mr.inputs["From Min"].default_value = 0.35
mr.inputs["From Max"].default_value = 0.65
mr.inputs["To Min"].default_value = MIRROR_ROUGH_MIN
mr.inputs["To Max"].default_value = MIRROR_ROUGH_MAX
wv = nt.nodes.new("ShaderNodeTexWave"); wv.location = (-450, -150)   # lathe rings
wv.bands_direction = "Z"
wv.inputs["Scale"].default_value = 60.0
wv.inputs["Distortion"].default_value = 2.0
wv.inputs["Detail"].default_value = 3.0
bp = nt.nodes.new("ShaderNodeBump"); bp.location = (0, -150)
bp.inputs["Strength"].default_value = 0.03
bp.inputs["Distance"].default_value = 0.002
L = nt.links.new
L(tc.outputs["Object"], nz.inputs["Vector"])
L(tc.outputs["Object"], wv.inputs["Vector"])
L(nz.outputs["Fac"], mr.inputs["Value"])
L(mr.outputs["Result"], bs.inputs["Roughness"])
L(wv.outputs["Fac"], bp.inputs["Height"])
L(bp.outputs["Normal"], bs.inputs["Normal"])
L(bs.outputs["BSDF"], out.inputs["Surface"])
mirror.material_slots[0].link = "OBJECT"
mirror.material_slots[0].material = m

# 2. floor ---------------------------------------------------------------------
floor = bpy.data.objects["buttom_panel"]
f = bpy.data.materials.new("cover_floor")
nt = f.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (400, 0)
bs.inputs["Metallic"].default_value = 0.0
tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
smudge = nt.nodes.new("ShaderNodeTexNoise"); smudge.location = (-600, 250)
smudge.inputs["Scale"].default_value = 1.6
smudge.inputs["Detail"].default_value = 10.0
smudge.inputs["Roughness"].default_value = 0.65
ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-300, 250)
ramp.color_ramp.elements[0].position = 0.35
ramp.color_ramp.elements[1].position = 0.7
cmix = nt.nodes.new("ShaderNodeMix"); cmix.location = (100, 300)
cmix.data_type = "RGBA"
cmix.inputs["A"].default_value = (FLOOR_BASE_A,) * 3 + (1,)
cmix.inputs["B"].default_value = (FLOOR_BASE_B,) * 3 + (1,)
rmr = nt.nodes.new("ShaderNodeMapRange"); rmr.location = (100, 50)
rmr.inputs["To Min"].default_value = FLOOR_ROUGH_MIN
rmr.inputs["To Max"].default_value = FLOOR_ROUGH_MAX
fine = nt.nodes.new("ShaderNodeTexNoise"); fine.location = (-600, -200)
fine.inputs["Scale"].default_value = 90.0
fine.inputs["Detail"].default_value = 4.0
bp = nt.nodes.new("ShaderNodeBump"); bp.location = (100, -200)
bp.inputs["Strength"].default_value = FLOOR_BUMP
bp.inputs["Distance"].default_value = 0.002
L = nt.links.new
L(tc.outputs["Object"], smudge.inputs["Vector"])
L(tc.outputs["Object"], fine.inputs["Vector"])
L(smudge.outputs["Fac"], ramp.inputs["Fac"])
L(ramp.outputs["Color"], cmix.inputs["Factor"])
L(ramp.outputs["Color"], rmr.inputs["Value"])
L(cmix.outputs["Result"], bs.inputs["Base Color"])
L(rmr.outputs["Result"], bs.inputs["Roughness"])
L(fine.outputs["Fac"], bp.inputs["Height"])
L(bp.outputs["Normal"], bs.inputs["Normal"])
L(bs.outputs["BSDF"], out.inputs["Surface"])
floor.material_slots[0].link = "OBJECT"
floor.material_slots[0].material = f

# 3. floor pool light ----------------------------------------------------------
ld = bpy.data.lights.new("cover_floor_pool", "SPOT")
ld.energy = POOL_ENERGY
ld.spot_size = POOL_SPOT_DEG * 3.14159265 / 180
ld.spot_blend = 1.0
ld.shadow_soft_size = POOL_RADIUS
lo = bpy.data.objects.new("cover_floor_pool", ld)
scene.collection.objects.link(lo)
lo.location = POOL_POS
lo.rotation_euler = (POOL_TARGET - POOL_POS).to_track_quat("-Z", "Y").to_euler()
lo.visible_camera = False

bd = bpy.data.lights.new("cover_band", "AREA")
bd.shape = "RECTANGLE"
bd.size, bd.size_y = BAND_SIZE
bd.energy = BAND_ENERGY
bo = bpy.data.objects.new("cover_band", bd)
scene.collection.objects.link(bo)
bo.location = BAND_POS
bo.rotation_euler = (BAND_TARGET - BAND_POS).to_track_quat("-Z", "Y").to_euler()
bo.visible_camera = False

# 4. clean cover: no bokeh specks (client's image has none), no lens glare (user)
for o in scene.objects:
    if o.name.startswith("speck_"):
        o.hide_render = True
scene.compositing_node_group.nodes["Bloom"].mute = True

bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
