"""Runs inside Blender before each frame of render_safe.bat (directly or via the watchdog).

It changes the scene for THIS render only. It never saves the .blend.

- GPU device: --factory-startup (and some user preferences) leave Cycles on the CPU,
  so the device is chosen here every time. RENDER_DEVICE = OPTIX / CUDA / HIP / METAL /
  ONEAPI / CPU; falls back to CUDA, then CPU, and prints what it used.
- Overwrite on, placeholders off: with Overwrite off Blender silently skips frames whose
  file exists (e.g. an old playblast).
- "Render Time" metadata on: render_safe.bat uses that stamp to tell real renders from
  playblasts and half-written files.
- GPU denoising: CPU denoising made frames CPU-bound and much slower whenever Windows
  throttled the background render.
- Optional overrides from the .bat: RENDER_SAMPLES, RENDER_RES_PCT, RENDER_TIME_LIMIT.
"""
import os
import bpy

scene = bpy.context.scene


def env_int(name):
    value = os.environ.get(name, "").strip()
    return int(value) if value else None


# ---- Device ----
wanted = os.environ.get("RENDER_DEVICE", "OPTIX").strip().upper() or "OPTIX"
used = []
if wanted != "CPU":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in dict.fromkeys([wanted, "CUDA"]):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue   # backend not available in this build / OS
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == backend
        used = [d.name for d in prefs.devices if d.use]
        if used:
            break
scene.cycles.device = "GPU" if used else "CPU"
print("RENDER DEVICE:", used or "CPU")

# ---- Safety ----
scene.render.use_overwrite = True
scene.render.use_placeholder = False
scene.render.use_stamp_render_time = True
if used:
    scene.cycles.denoising_use_gpu = True

# ---- Overrides for this render only ----
samples = env_int("RENDER_SAMPLES")
res_pct = env_int("RENDER_RES_PCT")
time_limit = env_int("RENDER_TIME_LIMIT")
if samples is not None:
    scene.cycles.samples = samples
if res_pct is not None:
    scene.render.resolution_percentage = res_pct
if time_limit is not None:
    scene.cycles.time_limit = time_limit

print("RENDER SETTINGS: samples=%s res=%s%% time_limit=%ss" % (
    scene.cycles.samples, scene.render.resolution_percentage, scene.cycles.time_limit))
