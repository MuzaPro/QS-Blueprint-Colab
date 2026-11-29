"""SH_17 tween v05: make the flying pieces read as silicon, like SH_17's chips.
Opens sh_17_QS_Tile_Break_Shot_04.blend and saves v05.
1. SH_17's broken-off chips use QS_Kunde_01.001 (iridescent metallic, thin film, faceted normals,
   Fresnel glossy), set by its QS_Wafer_Breakout node tree. The tween used the plain QS_Kunde_01.
   v05 appends QS_Kunde_01.001 and sets it in QS_Stack_Piece. The hero keeps the old look via
   its own copy of the node tree (QS_Stack_Piece_HERO).
2. Adds Refl_Card_Top: an emissive card above the chip stream, seen only in reflections
   (camera/diffuse/shadow off), so the chip faces have something bright to mirror.
   Light-linked to the non-hero pieces only.
Run:  blender -b sh_17_QS_Tile_Break_Shot_04.blend -P sh17b_v05_reflections.py
Don't re-run over a hand-edited v05."""
import bpy, os, math

REFL_STRENGTH = 3.0
HERE = os.path.dirname(bpy.data.filepath)
SRC = os.path.join(HERE, "sh_17_architecture_intro_10.blend")
OUT = os.path.join(HERE, "sh_17_QS_Tile_Break_Shot_05.blend")
s = bpy.context.scene

# --- 1. SH_17 chip material
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.materials = ["QS_Kunde_01.001"]
chip = dst.materials[0]; chip.name = "QS_Chip_SH17"
gn = bpy.data.node_groups["QS_Stack_Piece"]
gn_hero = gn.copy(); gn_hero.name = "QS_Stack_Piece_HERO"
for n in gn.nodes:
    if n.type == 'SET_MATERIAL' and n.inputs['Material'].default_value and n.inputs['Material'].default_value.name == "QS_Kunde_01":
        n.inputs['Material'].default_value = chip
hero = bpy.data.objects["Strip_HERO"]
for md in hero.modifiers:
    if md.type == 'NODES' and md.node_group == gn: md.node_group = gn_hero
others = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(("Tile_", "Strip_")) and o != hero]

# --- 2. reflection card above the stream
rig = bpy.data.collections["SH17_Backlight_Rig"]
bpy.ops.mesh.primitive_plane_add(size=1)
card = bpy.context.active_object; card.name = "Refl_Card_Top"
for c in list(card.users_collection): c.objects.unlink(card)
rig.objects.link(card)
card.location = (9.5, 1.2, 3.6); card.scale = (16, 7, 1)
card.rotation_euler = (math.radians(-12), 0, 0)   # tipped a little toward the chips/camera side
card.visible_camera = False; card.visible_diffuse = False; card.visible_shadow = False
card.visible_volume_scatter = False
m = bpy.data.materials.new("Refl_Card_Emission"); m.use_nodes = True
nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = REFL_STRENGTH
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
# soft bands across the card (like SH_17's streaky wafer reflections), brighter toward the back
wave = nt.nodes.new("ShaderNodeTexWave"); wave.bands_direction = 'Y'
wave.inputs["Scale"].default_value = 2.2; wave.inputs["Distortion"].default_value = 1.5
wave.inputs["Detail"].default_value = 0.0
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.05, 0.07, 0.12, 1)
ramp.color_ramp.elements[1].position = 1.0;  ramp.color_ramp.elements[1].color = (0.75, 0.88, 1.0, 1)
grad = nt.nodes.new("ShaderNodeMapRange")   # local Y -0.5..0.5 -> 0.25..1 (back brighter)
grad.inputs["From Min"].default_value = -0.5; grad.inputs["From Max"].default_value = 0.5
grad.inputs["To Min"].default_value = 0.25; grad.inputs["To Max"].default_value = 1.0
mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
mul.inputs["Factor"].default_value = 1.0
L = nt.links.new
L(tc.outputs["Object"], wave.inputs["Vector"]); L(wave.outputs["Fac"], ramp.inputs["Fac"])
L(tc.outputs["Object"], sep.inputs[0]); L(sep.outputs["Y"], grad.inputs["Value"])
L(ramp.outputs["Color"], mul.inputs["A"]); L(grad.outputs["Result"], mul.inputs["B"])
L(mul.outputs["Result"], em.inputs["Color"]); L(em.outputs[0], out.inputs["Surface"])
card.data.materials.append(m)
ll = bpy.data.collections.new("LL_Non_Hero")
for o in others: ll.objects.link(o)
card.light_linking.receiver_collection = ll

bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print("SAVED", OUT, "others:", [o.name for o in others])
