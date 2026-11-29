"""Solid (Workbench) playblast of the SH_8 -> SH_9 transition, stitched into one MP4.

1. Frames, once per shot (burned-in label + frame number):
   blender -b --factory-startup SH_8_..._13.blend --python sh08_sh09_playblast.py -- frames OUTDIR LABEL START END [photons]
   'photons' (SH_8 only): the waveguide tubes are left out and the photons drawn yellow, so their
   count and speed can be judged (in solid mode they hide inside the tubes).
   blender -b --factory-startup ../SH_9/SH_09_..._v06.blend --python sh08_sh09_playblast.py -- frames OUTDIR LABEL START END
2. Stitch (no .blend needed):
   blender -b --factory-startup --python sh08_sh09_playblast.py -- stitch OUT.mp4 DIR_A DIR_B [...]

Nothing is saved back to the .blend files.
"""
import bpy, os, sys

A = sys.argv[sys.argv.index('--') + 1:]
RES = (1280, 720)
FPS = 25


def show_photons():
    """Preview only (never saved): drop the tube meshes from the photon modifiers' output so only the
    photon spheres are drawn (yellow) over the scene; the static dies and the hero tile stay."""
    for g in ('Line_Trim.001', 'Line_Trim.002'):
        ng = bpy.data.node_groups[g]
        jg = ng.nodes['Join Geometry']
        for l in list(ng.links):
            if l.to_node == jg and l.from_node.name != 'Rotate Instances':
                ng.links.remove(l)
    pm = bpy.data.materials['ICO PHOTON']
    pm.diffuse_color = (1.0, 0.8, 0.1, 1.0)
    # the spheres are about 1 mm (in Cycles a photon shows as glow in its tube): enlarge them to
    # roughly the size of that glow
    ico = bpy.data.objects['Icosphere']
    ico.scale = [c * 6 for c in ico.scale]


def frames(outdir, label, start, end, photons=False):
    s = bpy.context.scene
    if photons:
        show_photons()
    s.render.engine = 'BLENDER_WORKBENCH'
    sh = s.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'MATERIAL'
    sh.show_specular_highlight = True
    s.display.render_aa = '8'
    s.render.resolution_x, s.render.resolution_y = RES
    s.render.resolution_percentage = 100
    s.render.use_motion_blur = False
    s.render.film_transparent = False
    s.view_settings.view_transform = 'Standard'
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    # light blockers that only Cycles hides from the camera
    for n in ('Flag_Key_02',):
        if n in bpy.data.objects:
            bpy.data.objects[n].hide_render = True
    # burned-in label and frame number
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


def stitch(out, dirs):
    s = bpy.data.scenes.new('stitch')
    bpy.context.window_manager  # noqa
    s.render.resolution_x, s.render.resolution_y = RES
    s.render.resolution_percentage = 100
    s.render.fps = FPS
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
    print(f'[playblast] stitched {frame - 1} frames ({(frame - 1) / FPS:.1f} s) -> {out}')


if A[0] == 'frames':
    frames(A[1], A[2], int(A[3]), int(A[4]), len(A) > 5 and A[5] == 'photons')
elif A[0] == 'stitch':
    stitch(A[1], A[2:])
