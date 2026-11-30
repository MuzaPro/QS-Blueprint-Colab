"""SH_20 v10c (Nov 30): swap the hologram card video in sh_20_10.blend, in place.

architecture-flat.mp4 (123 f) -> architecture-top-view-polished-card.mp4 (74 f, loops).
Loads the new movie and assigns it to both nodes that used the old one (Holo_Architecture
and the kept original architecture-flat material). frame_start -48 and cyclic are kept,
so new card frame 50 = scene frame 1, as before. Backup: sh_20_10_before_card_swap.blend.
Run:  blender -b sh_20_10.blend --python sh20_v10c_card_swap.py
"""
import bpy

NEW = "//../../04_assets/textures/architecture-top-view-polished-card.mp4"
old = bpy.data.images["architecture-flat.mp4"]
img = bpy.data.images.load(bpy.path.abspath(NEW), check_existing=True)
img.filepath = NEW  # keep it relative
img.colorspace_settings.name = old.colorspace_settings.name
img.alpha_mode = old.alpha_mode
dur = img.frame_duration
print("NEWCARD duration", dur, img.size[:])
assert dur == 74, dur

for m in bpy.data.materials:
    if not m.node_tree:
        continue
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image == old:
            n.image = img
            n.image_user.frame_duration = dur
            u = n.image_user
            print("NEWCARD node", m.name, u.frame_duration, u.frame_start, u.frame_offset, u.use_cyclic)

bpy.context.preferences.filepaths.save_version = 0  # keep the existing .blend1 (pre-v10b)
bpy.ops.wm.save_mainfile()
print("NEWCARD saved", bpy.data.filepath)
