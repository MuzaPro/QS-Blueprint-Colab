<!--
OPTIONAL MODULE for Blender projects. Either paste the sections you need into AGENTS.md
under "Working here", or keep this as a separate guide and link it from there.
Lessons from the QS Blueprint film (Blender 5.2, Cycles, Windows, Nov 2026). Check that
version-specific API notes still hold before relying on them.
-->

# Blender: notes for agents

## Setup

| Item | Value |
|---|---|
| Blender | 5.2 LTS, `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` on the work desktop (older versions installed: don't use them). Check the project's AGENTS.md for the version a film uses |
| Engine / device | Cycles on GPU: RTX 3080, OptiX (CUDA fallback). Set `prefs.compute_device_type`, call `prefs.get_devices()`, enable devices, `scene.cycles.device="GPU"` for every Cycles render including previews. Factory startup resets the device to CPU, so scripts must re-enable it |
| Frame rate / units | 25 fps, metres, scale 1.0, real-world sizes |
| Python | No system Python and no ffmpeg on the work desktop (`python` opens the Store stub): run Python only through Blender, encode video with its sequencer |

## Driving Blender headless

There is no live connection to the user's Blender. Work by running scripts in background mode:

```bash
"<blender.exe>" -b --factory-startup "<file>.blend" --python script.py 2>&1 | grep -iE "error|traceback|<YOUR_MARKER>"
```

- **Filter the output.** Add-ons print tracebacks that look like failures. `--factory-startup` avoids most of them; print your own marker (`BUILT OK`) at the end.
- **Inspect first.** Dump objects (name, type, parent, transform, world bounds, collections, modifiers), scene range, fps, engine, colour space and node groups before building anything. Names are case- and hyphen-sensitive.
- **Probe before guessing.** A five-line script printing `[(s.name, s.identifier) for s in node.inputs]` is cheaper than a failed build.
- **Scratch scripts go in the session scratchpad**, not the repo, unless the user wants them kept.

## Safety

- **Back up before saving.** Saving rotates `.blend1`, which overwrites the user's previous backup.
- **The user may have the file open.** After saving, tell them to use File → Revert, or their open copy will overwrite your changes.
- **Only build scripts save.** Verification and preview scripts never save, so temporary cameras and settings stay out of the file.
- **Build scripts are idempotent:** reuse existing objects and node groups, clear and rebuild groups, and never re-run one over a file the user has since edited by hand.
- **Check for a running render** before touching its .blend or render script.

## Verifying

1. **Logic check without rendering:** evaluate the depsgraph and read instance positions at several frames.
2. **Quick look:** Workbench render to PNG from a temporary camera (seconds).
3. **Look-dev:** Cycles preview on GPU with low samples and denoise; keep preview lights dim so blacks stay black.
4. **Drafts for the user:** in their review format and colour space (<e.g. EXR, ACEScg, for DaVinci>), not PNG/MP4, unless asked.
5. Say which of these you actually did.

## Geometry nodes conventions

- Small, readable trees. Controls as group inputs, grouped into panels, with tooltips.
- Hero objects stay real objects; arrays leave an empty slot for them.
- Read sizes from the instanced object's bounding box so models can be swapped later.
- Swap a placeholder by assigning `ob.data = new_mesh` (keeps name, animation, parenting, references); park the old mesh in a hidden `spare_parts` collection.

## Asset catalogue

Record each reusable asset's conventions here as you learn them, one bullet per file, so nobody has to re-measure:

- `<asset>.blend` (built by `<build script>`, or hand-made): origin = <where>, floor at z = <value>, front faces <axis>, real-world size <w × d × h>. Key objects/empties: `<name>` (<role>). Where it's used: <shots, linked or appended, at what transform>. **<"Don't re-run the builder: hand edits since <date>" if true>.**

## Pattern library

Reusable recipes that worked. Add one whenever a setup is worth repeating.

### Instance stack with hero slot and linear effector

- **Mesh Line** (Offset mode): Count; Offset Z = pitch (bounding-box Z + Gap); Start Z = −Hero Slot × pitch, so the hero sits at the origin and changing Count only adds or removes items at the top.
- **Delete Geometry** where `index == Hero Slot` and *Hide Hero Slot* is on; the hero stays a real, hand-animatable object.
- **Set Position** offset = −Distance × MapRange(smootherstep, clamped)(point.z, effZ → effZ + Falloff, 0 → 1), with a *Flip* toggle.
- **Instance on Points** with Object Info (As Instance, `ORIGINAL`). Animate the effector empty (Object Info `RELATIVE`) to sweep the effect through the stack.

### Swapping a placeholder for a detailed model

- Build the detailed mesh procedurally (bmesh helpers: prism, box, rounded box, cylinder, swept tube along a smoothed path), each part bevelled and given a material index, kept inside the placeholder's bounding box so spacing doesn't change.
- Swap with `ob.data = new_mesh`: keeps the object's name, animation, parenting and geometry-nodes references.
- Park the old mesh on a hidden `<name>_placeholder` object in `spare_parts`. Prefix the new materials; use generic blocks instead of real logos or text.
- Check medium close-ups from every angle the shots use, including the back.

### Build script that can also patch the shot

- One idempotent script that runs on the asset file and on the shot file (path after `--`, `--nosave` for dry runs), so bringing changes back into the shot is just running it again. Generated objects share a prefix (`XYZ_*`) so they're easy to find and replace.

## API traps (Blender 5.x)

- GN modifier inputs: `mod["Socket_1"] = v` fails; set `getattr(mod.properties.inputs, identifier).value`.
- Refer to node sockets by name, not index (Compare node in INT mode exposes only "A" and "B").
- Append mesh material slots **before** `bm.to_mesh()`; clearing them afterwards resets every face to slot 0.
- After `bmesh.ops.bevel`, "new verts by index" is unreliable; build parts in a scratch bmesh and merge.
- Timeline markers bound to cameras override `scene.camera` in renders.
- Don't put a GN Array / Realize Instances on a collection-instance Empty: it can freeze file loading intermittently.

## Long renders

See `rendering/RENDERING_GUIDE.md` and the `render_safe.bat` template next to it. In short: one Blender process per frame, GPU cool-downs, resume, an optional hang watchdog, quality overrides that never touch the .blend, and a one-frame test before every full run. Ask before changing the user's samples, resolution, time limits or output folders.
