"""Patch website_pentet_loop_v02.blend in place (user, Dec 1: no v03 for this).

With glow = 0 the photonic-mode volumes still showed faintly grey. Key each
PM_clone_*_vol's camera visibility (CONSTANT) so it is only seen while its mode is lit:
on from the first frame its `glow` key rises above 0, off again on the frame it
returns to 0. Idempotent: clears its own visible_camera keys first.

Run: blender -b --factory-startup website_pentet_loop_v02.blend --python web_pentet_loop_v02_patch_mode_visibility.py
"""
import bpy

sc = bpy.context.scene


def fcurves(idb):
    ad = idb.animation_data
    out = []
    if ad and ad.action:
        for l in ad.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    out += list(cb.fcurves)
    return out


for k in range(5):
    vol = bpy.data.objects["PM_clone_%d_vol" % k]
    glow = [c for c in fcurves(vol) if c.data_path == '["glow"]'][0]
    for c in fcurves(vol):
        if c.data_path == "visible_camera":
            c.id_data.animation_data.action  # keep action, drop the curve
            for cb in [cb for l in vol.animation_data.action.layers for st in l.strips for cb in st.channelbags]:
                if c in list(cb.fcurves):
                    cb.fcurves.remove(c)
                    break
    lit = [f for f in range(sc.frame_start, sc.frame_end + 1) if glow.evaluate(f) > 1e-4]
    on, off = lit[0], lit[-1] + 1
    for f, v in ((sc.frame_start, False), (on, True), (off, False)):
        vol.visible_camera = v
        vol.keyframe_insert("visible_camera", frame=f)
    for c in fcurves(vol):
        if c.data_path == "visible_camera":
            for kp in c.keyframe_points:
                kp.interpolation = "CONSTANT"
    print("[VISPATCH]", vol.name, "visible to camera", on, "-", off - 1,
          "| glow at on-1/on/off-1/off:", [round(glow.evaluate(f), 2) for f in (on - 1, on, off - 1, off)])

bpy.ops.wm.save_mainfile()
print("[VISPATCH] saved", bpy.data.filepath)
