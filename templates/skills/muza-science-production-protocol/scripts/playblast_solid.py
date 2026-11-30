"""Solid (Workbench) timing playblast for Muza Science shots, stitched into an MP4.

Use it whenever timing, camera moves, cuts or hand-offs between shots are being adjusted.
Workbench renders take seconds per frame, so it is safe to run on the work desktop without
the GPU cool-down protocol. NOTHING IS SAVED back to any .blend.

1. Render frames, once per shot (label + frame number burned in):
   blender -b --factory-startup <shot>.blend --python playblast_solid.py -- frames OUTDIR LABEL START END [WIDTH HEIGHT]

2. Stitch one or more frame folders into one MP4, in order (a cut preview across shots):
   blender -b --factory-startup --python playblast_solid.py -- stitch OUT.mp4 FPS DIR_A [DIR_B ...]

Notes
- Uses Blender's own sequencer to encode, because the work desktop has no ffmpeg or system Python.
- Default size 1280x720. FPS for 'frames' comes from the .blend.
- Objects that only Cycles hides (light blockers, holdouts) may show in solid mode: list them in
  HIDE_IN_PLAYBLAST, or add a preview-only tweak in preview_tweaks() (e.g. enlarge tiny photons
  and colour them yellow so their count and speed can be judged). Never save those tweaks.
- Write the PNG frames to the scratchpad or 08_renders/playblast/<name>_frames/, never into a
  shot's Render/ folder unless the user wants them there (resume logic relies on the RenderTime stamp).
"""
import bpy
import os
import sys

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
HIDE_IN_PLAYBLAST = ()  # object names that Cycles hides from camera but Workbench would show


def preview_tweaks(scene):
    """Shot-specific, preview-only changes. Leave empty unless needed."""
    for n in HIDE_IN_PLAYBLAST:
        ob = bpy.data.objects.get(n)
        if ob:
            ob.hide_render = True


def frames(outdir, label, start, end, res=(1280, 720)):
    s = bpy.context.scene
    preview_tweaks(s)
    s.render.engine = 'BLENDER_WORKBENCH'
    sh = s.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'MATERIAL'
    sh.show_specular_highlight = True
    s.display.render_aa = '8'
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = False
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    r = s.render
    r.use_stamp = True
    for k in dir(r):
        if k.startswith('use_stamp_') and k not in ('use_stamp_note', 'use_stamp_frame', 'use_stamp_labels'):
            try:
                setattr(r, k, False)
            except Exception:
                pass
    r.use_stamp_frame = True
    r.use_stamp_note = True
    r.stamp_note_text = label
    r.use_stamp_labels = False
    r.stamp_font_size = 22
    os.makedirs(outdir, exist_ok=True)
    for f in range(start, end + 1):
        s.frame_set(f)
        r.filepath = os.path.join(outdir, f'pb_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    print(f'[playblast] {label}: frames {start}-{end} -> {outdir}')


def stitch(out, fps, dirs, res=(1280, 720)):
    s = bpy.data.scenes.new('stitch')
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.view_settings.view_transform = 'Standard'
    ed = s.sequence_editor_create()
    strips = ed.strips if hasattr(ed, 'strips') else ed.sequences  # 'strips' since Blender 4.4
    frame = 1
    for d in dirs:
        files = sorted(f for f in os.listdir(d) if f.lower().endswith('.png'))
        st = strips.new_image(name=os.path.basename(d.rstrip('/\\')), filepath=os.path.join(d, files[0]),
                              channel=1, frame_start=frame)
        for f in files[1:]:
            st.elements.append(f)
        print(f'[playblast] {d}: {len(files)} frames, MP4 frames {frame}-{frame + len(files) - 1}')
        frame += len(files)
    s.frame_start, s.frame_end = 1, frame - 1
    im = s.render.image_settings
    if hasattr(im, 'media_type'):
        im.media_type = 'VIDEO'
    im.file_format = 'FFMPEG'
    ff = s.render.ffmpeg
    ff.format = 'MPEG4'
    ff.codec = 'H264'
    ff.constant_rate_factor = 'HIGH'
    ff.audio_codec = 'NONE'
    s.render.filepath = out
    s.render.use_file_extension = False
    bpy.ops.render.render(animation=True, scene=s.name)
    print(f'[playblast] stitched {frame - 1} frames ({(frame - 1) / fps:.1f} s) -> {out}')


if A and A[0] == 'frames':
    res = (int(A[5]), int(A[6])) if len(A) > 6 else (1280, 720)
    frames(A[1], A[2], int(A[3]), int(A[4]), res)
elif A and A[0] == 'stitch':
    stitch(A[1], int(A[2]), A[3:])
else:
    print(__doc__)
