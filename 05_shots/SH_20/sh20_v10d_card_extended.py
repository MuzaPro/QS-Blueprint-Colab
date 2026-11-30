"""SH_20 v10d (Nov 30): swap the hologram card for the extended clip, in place in sh_20_10.blend.

architecture-top-view-polished-card.mp4 (74 f, does NOT loop: wrapped with a jump at scene 26)
-> architecture-card-updates-extended.mp4 (102 f, no jumps). The hologram is visible on
scene 1-95, so the clip's LAST 95 frames are used (user): card 8 = scene 1, card 102 = scene 95.
frame_start = -6, not cyclic (it would only hold past 102, where the hologram is gone).
Run:  blender -b sh_20_10.blend --python sh20_v10d_card_extended.py
"""
import bpy

NEW = "//../../04_assets/textures/architecture-card-updates-extended.mp4"
old = bpy.data.images["architecture-top-view-polished-card.mp4"]
img = bpy.data.images.load(bpy.path.abspath(NEW), check_existing=True)
img.filepath = NEW
img.colorspace_settings.name = old.colorspace_settings.name
img.alpha_mode = old.alpha_mode
dur = img.frame_duration
print("NEWCARD duration", dur, img.size[:])
assert dur == 102, dur

for m in bpy.data.materials:
    if not m.node_tree:
        continue
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image == old:
            n.image = img
            u = n.image_user
            u.frame_duration = dur
            if m.name == "Holo_Architecture":
                u.frame_start = -6
                u.frame_offset = 0
                u.use_cyclic = False
            print("NEWCARD node", m.name, u.frame_duration, u.frame_start, u.frame_offset, u.use_cyclic)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_mainfile()
print("NEWCARD saved", bpy.data.filepath)
