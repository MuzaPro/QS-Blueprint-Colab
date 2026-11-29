"""Used by render_SH_02_v04.bat.

The .bat starts Blender with --factory-startup so user add-ons (AI-Render, rbc_addon_free,
Bagapie, ...) don't load in the background render (they throw errors on load / every frame).
Factory startup also resets the Cycles device preference to CPU, so this turns
OptiX (RTX 3080) back on before the frame renders.

Optional overrides after "--" (the .blend is not changed):
    --res-pct 75     render resolution percentage
    --samples 32     Cycles max samples
"""
import sys
import bpy

S = bpy.context.scene
p = bpy.context.preferences.addons['cycles'].preferences
p.compute_device_type = 'OPTIX'
p.get_devices()
for d in p.devices:
    d.use = d.type == 'OPTIX'
S.render.engine = 'CYCLES'
S.cycles.device = 'GPU'

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for flag, apply in (("--res-pct", lambda v: setattr(S.render, "resolution_percentage", int(v))),
                    ("--samples", lambda v: setattr(S.cycles, "samples", int(v)))):
    if flag in args:
        apply(args[args.index(flag) + 1])

print("RENDER GPU:", [d.name for d in p.devices if d.use] or "NONE - falling back to CPU",
      "| scene:", S.name, "| res %d%%" % S.render.resolution_percentage,
      "| samples", S.cycles.samples, flush=True)
