"""Cover slide v03: builds cover_slide_v03.blend from a copy of v02 (it saves).
  blender -b cover_slide_v03.blend --python cover_slide_v03_build.py

Client (via user, Dec 3): the atom must stay visible while the photonic mode glows;
they accept a smaller, crisp, dark sphere in place of the current atom design.
The old atom (Icosphere.001, low-poly, emissive) is hidden from render, not deleted.
The new one sits on the camera's focus point (stills_focus, y = 0) so the very
shallow depth of field keeps it crisp.
"""
import bpy

ATOM_DIAMETER = 0.028        # old atom ~0.040
ATOM_POS = (2.6, 0.0, 0.976)
ATOM_BASE = 0.008            # linear albedo: near black
ATOM_ROUGH = 0.30            # small soft sheen so it holds its round shape

scene = bpy.context.scene
old = bpy.data.objects["Icosphere.001"]
old.hide_render = True

bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24,
                                     radius=ATOM_DIAMETER / 2, location=ATOM_POS)
atom = bpy.context.active_object
atom.name = "cover_atom"
atom.data.name = "cover_atom"
bpy.ops.object.shade_smooth()

m = bpy.data.materials.new("cover_atom_dark")
bs = m.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (ATOM_BASE,) * 3 + (1,)
bs.inputs["Roughness"].default_value = ATOM_ROUGH
atom.data.materials.append(m)

# The glowing mode volume in front of the atom veils it completely. On the hero
# mode only (local copy of Photon_Volume), clear a thin soft tube of the volume
# between the atom and the camera, so the atom reads as a crisp dark dot against
# the glow behind it (deliberate cheat; like the client's own cover).
from mathutils import Vector
TUBE_R0, TUBE_R1 = ATOM_DIAMETER * 0.55, ATOM_DIAMETER * 0.9   # fully clear .. full density
A = Vector(ATOM_POS)
u = (scene.camera.matrix_world.translation - A).normalized()
mode = bpy.data.objects["PhotonMode.004"]
pv = bpy.data.materials["Photon_Volume"].copy()
pv.name = "cover_photon_volume"
mode.material_slots[0].link = "OBJECT"
mode.material_slots[0].material = pv
nt = pv.node_tree
N, L = nt.nodes.new, nt.links.new
scatter = nt.nodes["Volume Scatter"]
src = scatter.inputs["Density"].links[0].from_socket
geo = N("ShaderNodeNewGeometry"); geo.location = (-900, -400)
d = N("ShaderNodeVectorMath"); d.operation = "SUBTRACT"; d.location = (-700, -400)
d.inputs[1].default_value = A
t = N("ShaderNodeVectorMath"); t.operation = "DOT_PRODUCT"; t.location = (-500, -300)
t.inputs[1].default_value = u
cr = N("ShaderNodeVectorMath"); cr.operation = "CROSS_PRODUCT"; cr.location = (-500, -500)
cr.inputs[1].default_value = u
ln = N("ShaderNodeVectorMath"); ln.operation = "LENGTH"; ln.location = (-300, -500)
mr = N("ShaderNodeMapRange"); mr.location = (-100, -500)
mr.interpolation_type = "SMOOTHSTEP"
mr.inputs["From Min"].default_value = TUBE_R0
mr.inputs["From Max"].default_value = TUBE_R1
mr.inputs["To Min"].default_value = 1.0     # inside the tube -> 1
mr.inputs["To Max"].default_value = 0.0
front = N("ShaderNodeMath"); front.operation = "GREATER_THAN"; front.location = (-300, -300)
front.inputs[1].default_value = 0.0
inside = N("ShaderNodeMath"); inside.operation = "MULTIPLY"; inside.location = (100, -400)
keep = N("ShaderNodeMath"); keep.operation = "SUBTRACT"; keep.location = (300, -400)
keep.inputs[0].default_value = 1.0
mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.location = (500, -200)
L(geo.outputs["Position"], d.inputs[0])
L(d.outputs["Vector"], t.inputs[0])
L(d.outputs["Vector"], cr.inputs[0])
L(cr.outputs["Vector"], ln.inputs[0])
L(ln.outputs["Value"], mr.inputs["Value"])
L(t.outputs["Value"], front.inputs[0])
L(front.outputs["Value"], inside.inputs[0])
L(mr.outputs["Result"], inside.inputs[1])
L(inside.outputs["Value"], keep.inputs[1])
L(src, mul.inputs[0])
L(keep.outputs["Value"], mul.inputs[1])
L(mul.outputs["Value"], scatter.inputs["Density"])

bpy.ops.wm.save_mainfile()
print("saved", bpy.data.filepath)
