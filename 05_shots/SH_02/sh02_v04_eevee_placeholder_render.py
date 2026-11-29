"""Render the EEVEE placeholder frames of SH_02 v04 (the hazy part, 33-115) with a rest after each frame.
    blender -b --factory-startup SH_02_Tweezers_to_logic_v04_EEVEE_placeholder.blend --python sh02_v04_eevee_placeholder_render.py [-- first last rest_s]
Output: 08_renders/Final_draft/sh_02_v04_eevee/SH_02_v04_eevee_####.exr (frames that exist are skipped).
They are temporary: render the same frames in Cycles later (render_SH_02_v04.bat with START_FRAME=1)."""
import bpy, os, sys, time
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
first, last, rest = (int(a[0]), int(a[1]), float(a[2])) if len(a) >= 3 else (33, 115, 5.0)
S = bpy.data.scenes["Scene"]
base = bpy.path.abspath(S.render.filepath)
for f in range(first, last + 1):
    out = base + "%04d.exr" % f
    if os.path.exists(out) and os.path.getsize(out) > 0:
        print("SKIP", f, flush=True)
        continue
    t = time.time()
    S.frame_set(f)
    S.render.filepath = base + "%04d" % f
    S.render.use_file_extension = True
    bpy.ops.render.render(write_still=True, scene=S.name)
    print("FRAME %d %.1fs" % (f, time.time() - t), flush=True)
    time.sleep(rest)
S.render.filepath = base
print("EEVEE PLACEHOLDERS DONE", flush=True)
