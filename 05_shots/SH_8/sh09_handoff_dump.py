"""Read-only: dumps SH_9's chip-copy pose relative to SH_9's camera, so SH_8's wipe chip can end
in the same camera-relative pose. Writes sh09_handoff.json next to this script.

  blender -b ../SH_9/SH_09_factory_lights_reveal_v05.blend --python sh09_handoff_dump.py
"""
import bpy, json, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
s = bpy.context.scene
cam = s.camera
chip = bpy.data.objects['chip-copy']
bb = [Vector(c) for c in chip.bound_box]
lo = Vector([min(v[i] for v in bb) for i in range(3)])
hi = Vector([max(v[i] for v in bb) for i in range(3)])
center_local = (lo + hi) / 2
out = {
    'file': os.path.basename(bpy.data.filepath),
    'camera': cam.name, 'lens': cam.data.lens, 'sensor_width': cam.data.sensor_width,
    'sensor_fit': cam.data.sensor_fit,
    'res': [s.render.resolution_x, s.render.resolution_y],
    'chip_local_min': list(lo), 'chip_local_max': list(hi),
    'chip_size_local': list(hi - lo),
    'frames': {},
}
for f in range(270, 312):
    s.frame_set(f)
    cl, cr, cs = cam.matrix_world.decompose()
    camM = Matrix.Translation(cl) @ cr.to_matrix().to_4x4()  # camera without scale
    cm = camM.inverted() @ chip.matrix_world  # chip -> camera space (chip scale kept)
    loc, rot, sc = cm.decompose()
    ctr = cm @ center_local
    R = rot.to_matrix()
    out['frames'][str(f)] = {
        'cam_world': [list(r) for r in camM],
        'cam_scale': list(cs),
        'chip_world': [list(r) for r in chip.matrix_world],
        'center_cam': list(ctr),          # chip centre in camera space
        'rot_cam': [list(r) for r in R],  # chip axes in camera space (columns = local X, Y, Z)
        'scale': sc.x,
        'size_cam': [(hi - lo)[i] * sc.x for i in range(3)],
    }
f275 = out['frames']['275']
R = Matrix(f275['rot_cam'])
print("local X in cam:", tuple(round(x, 3) for x in R.col[0]), "local Y:", tuple(round(x, 3) for x in R.col[1]),
      "local Z:", tuple(round(x, 3) for x in R.col[2]))
print("centre cam 275:", [round(x, 4) for x in f275['center_cam']], "size", [round(x, 4) for x in f275['size_cam']])
with open(os.path.join(HERE, 'sh09_handoff.json'), 'w') as fh:
    json.dump(out, fh, indent=1)
print("WROTE sh09_handoff.json")
