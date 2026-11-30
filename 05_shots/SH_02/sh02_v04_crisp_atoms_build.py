"""SH_02 v04 with crisp atoms (user, Nov 30): v04 unchanged except that the trapped atoms
are the clean dot and circle from frame 1. Haze, bloom, grain, bokeh, tweezers and the
drifting background atoms stay v04's.

Only change: in material sh02_atom, the Value node that reads SH02_CTRL["quantum"] loses
its driver and is set to 0 (0 = diagram look). SH02_CTRL["quantum"] still drives the
background atoms (material untrapped_atom), so they fade out at 86-114 as in v04.

    blender -b --factory-startup SH_02_Tweezers_to_logic_v04.blend --python sh02_v04_crisp_atoms_build.py
Writes SH_02_Tweezers_to_logic_v04_crisp_atoms.blend. Don't re-run over hand edits to that file.
"""
import os
import bpy

OUT = os.path.join(os.path.dirname(bpy.data.filepath), "SH_02_Tweezers_to_logic_v04_crisp_atoms.blend")
nt = bpy.data.materials["sh02_atom"].node_tree
done = []
for fc in list(nt.animation_data.drivers):
    if any('quantum' in v.targets[0].data_path for v in fc.driver.variables):
        node = nt.nodes[fc.data_path.split('"')[1]]
        nt.animation_data.drivers.remove(fc)
        node.outputs[0].default_value = 0.0
        node.label = "quantum: 0 = crisp atoms (crisp_atoms build)"
        done.append(node.name)
assert done, "no quantum driver found in sh02_atom"
print("CRISP ATOMS:", done)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
