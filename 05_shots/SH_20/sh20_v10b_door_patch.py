"""SH_20 v10b (user, Nov 28): the server door shuts gently and slower, like an
elegant device. This is practically the product shot of the film.

Only the `Fridge Door` rotation Z curve changes, in place in sh_20_10.blend
(Blender keeps the previous save as sh_20_10.blend1).
  v10:  110 -> 124 (14 f, 0.56 s), symmetric auto-clamped ease.
  v10b: 110 -> DOOR_END, asymmetric bezier: a soft start, then a long
        deceleration into the frame, like a soft-close hinge. Handles are flat,
        so there is no overshoot or bounce. Two keys only, easy to hand-edit.
    blender -b sh_20_10.blend --python sh20_v10b_door_patch.py
"""
import bpy

DOOR_START, DOOR_END = 110, 162
EASE_IN, EASE_OUT = 0.35, 0.55        # handle lengths as fractions of the span (out > in = soft landing)

door = bpy.data.objects["Fridge Door"]

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for l in action.layers:
            for st in l.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

fc = next(f for f in fcurves_of(door.animation_data.action)
          if f.data_path == "rotation_euler" and f.array_index == 2)
k_open = next(k for k in fc.keyframe_points if round(k.co[0]) == DOOR_START)
k_shut = max(fc.keyframe_points, key=lambda k: k.co[0])          # the closing key (was 124)
open_val, shut_val = k_open.co[1], k_shut.co[1]
span = DOOR_END - DOOR_START

for k in (k_open, k_shut):
    k.interpolation = 'BEZIER'
    k.handle_left_type = k.handle_right_type = 'FREE'
k_shut.co = (DOOR_END, shut_val)
k_open.handle_right = (DOOR_START + EASE_IN * span, open_val)
k_shut.handle_left = (DOOR_END - EASE_OUT * span, shut_val)
k_shut.handle_right = (DOOR_END + 10, shut_val)
fc.update()

s = bpy.context.scene
for f in range(DOOR_START, DOOR_END + 1, 4):
    s.frame_set(f); print("door", f, round(door.rotation_euler.z, 4))
bpy.ops.wm.save_mainfile()
print("SAVED", bpy.data.filepath)
