# SH_18 slide stills: brief for a new agent

Paste this into a new chat. It explains what we're making, what the client chose last round, and the traps we already hit.

Read first: the root `AGENTS.md` (story, science, brand) and `05_shots/SH_18/AGENTS.md` (object names, Blender 5.2 API traps). This brief only covers the **stills**, a separate deliverable from the SH_18 animation. Don't touch the animation files or their render setup.

## The task

Render new **transparent-background PNG stills** of the SH_18 architecture diagram, made from the **current** SH_18 file. The user hands them to **graphic designers**, who build them into Quantum Source presentation slides (first use: the "The hardware stack" slide, Q2B Chicago 2026).

The architecture shot changed after the last round of stills:

- The floor sketch has new numbering: 01 generators, 02 entangling unit cells, **03 router, 04 detectors, 05 classical processor**.
- The generator wafer has 3 cells, plus other v10–v15 changes (router mesh, delay-line photons, glass cavities, cell glows).

So the old stills are out of date.

**The client's choices (relayed by the user, Nov 29):**

1. Make two views, the ones the client liked last round:
   - **Top-down:** a flat, orthographic plan of the whole layout.
   - **Angled view with no background:** the "stack" camera, a three-quarter view from the front and above.

   The low-angle "hero" with the grid floor and depth of field was **not** picked.
2. **No logic card.** Hide the video plane `Card 18 Compute-B` and its backing plate `Card_bg`. In the old stack view, the cyan dashed risers ran up to the card, so they go too.
3. **Transparent background.** The client suggested a shadow catcher. Try one, but read the notes on it below.

## Source files

| What | Where |
|---|---|
| Current architecture shot | `05_shots/SH_18/sh_18_architecture_intro_15.blend` is the newest; the user saved it Nov 29. **Inspect it before relying on any name or number in this brief.** The user edits by hand, and `AGENTS.md` may lag behind |
| Look reference for the current state | A frontal render around frame 3146 (camera `Dolly_Camera.001`): grid floor, white sketch, 3D parts, logic card on top |
| Last round's build script | `05_shots/SH_18/sh18_slide_variants_build.py`. It was written against `_09` and has variants `topdown`, `stack` and `hero`. Use it as a recipe; **don't run it blindly on v15**, because names may have changed |
| Edge feather | `sh18_slide_feather.py`. **Not wanted (user, Nov 29): don't feather or vignette the edges.** Keep everything whole and in frame |
| Slide preview tool | `sh18_slide_mockup.py <png> <out.jpg>` fits a render into the real slide mockup at `11_reference/qs_slides_mockups/architecture_slide_mockup.jpg` |
| Last round's output | `08_renders/stills/slide/arch_slide_{topdown,stack,hero}.png` and `mockups/on_slide_*.jpg` |

## How to work (what worked last time)

1. **Copy, never edit the shot file.** Save copies such as `sh_18_architecture_slide_v15_topdown.blend` in **`05_shots/SH_18/` itself**. Texture paths are relative (`//..\..\04_assets\...`), and a copy in a subfolder renders magenta or empty. The user will tweak these copies by hand afterwards, so leave them tidy: name new things with a `SLIDE_` prefix and give each view its own camera.
2. **Render headless:**
   ```
   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --factory-startup -b <copy.blend> --python <script> -- <args>
   ```
   `--factory-startup` resets the device to CPU, so turn OptiX back on in the script (see the top of `sh18_slide_variants_build.py`).
3. **Do quick previews first,** at about 35 % resolution and 24 samples (a few seconds each). Check each one in the slide mockup. Only then render the finals: 256 samples with denoising last time, about a minute each on the RTX 3080.
4. Read every render back as an image and look at it before reporting.

## Traps already hit

- **Timeline markers drive the camera.** `F_2722`, `F_2979` and `F_3070` are bound to the animation cameras and override `scene.camera` at render time. Your new camera is silently ignored. Set `marker.camera = None` for every marker in the copy.
- **Frame 3146.** The stills come from frame 3146: everything has landed, glows are baked and the delay lines carry photons. Save the copies with `frame_current = 3146`. The cell and detector glows are baked custom properties, so leave the photon setups alone.
- **The sketch goes faint over transparency.** The floor drawing's alpha is its own luminance, so thin anti-aliased lines go grey. Last time: alpha = image colour × 2 (clamped), in a node named `SLIDE_alpha_boost`, and the emission multiplier raised from 6.3 to 10. In v15 the sketch material may be shared (`uc-circle-glow` uses the same image), and the sketch is split into pieces `.001`/`.002`. Check that each piece gets the boost and that the cell glows still look right.
- **Hide in the copy:** the grid floor `Plane.001` (or turn it into the shadow catcher), the four `dashed-line*` crosshairs, `Plane.009` (an animated lattice; check whether it still exists), `Card 18 Compute-B` and `Card_bg`.
- **Angled view lighting.** The three area lights blow out the processor top and the wafers from above. Scaling their energy to about 0.3× fixed it.
- **Film transparent + 16-bit RGBA PNG.** It worked fine, and the glass reads correctly over transparency.
- **Brand colours** are sRGB. If you add any coloured element, check `bpy.data.colorspace.working_space`; it may be ACEScg. See the root `AGENTS.md`.

## Last round's framing (a starting point; v15 geometry may differ)

| View | Camera | Output |
|---|---|---|
| Top-down | Ortho, straight down, at (2.5, 5.6, 150), ortho scale 74 | 3200×1900 |
| Angled ("stack") | Perspective, 45 mm, at (1, −66, 58), aimed at (1, 4.5, 7) | 2900×2000 |

Both framings included the logic card, which sat about 15 m high and tilted toward the camera in the stack view. **Without it, reframe tighter on the hardware and sketch.** The top-down will get much less tall, so recompute the aspect from the real bounds, from the router and delay lines up to the station labels. Leave an even margin of about 4–5 % on all sides so designers can place it freely, and don't crop anything.

## The shadow catcher: test it, don't assume it

- **What it does in Cycles:** an object with `is_shadow_catcher = True` renders transparent except where shadows and indirect light fall, and those become partly opaque black in the alpha.
- **The catch:** the slide background is **pure black (#000)**, so black shadows on it are invisible. On this slide a shadow catcher adds nothing visible. It would only show on a lighter background, and designers may use the image elsewhere.
- **The objects barely cast shadows anyway.** The parts are thin wafers lying almost flat on the sketch, so expect very soft, small shadows in the top-down view. The angled view will show a bit more.
- **Suggested approach:** keep `Plane.001` as a shadow catcher in a **separate render, or a second view layer**, so the designers get it as its own layer and can switch it on or off:
  - `arch_<view>.png`: the hardware with no shadow;
  - `arch_<view>_shadow.png`: the shadow only.

  Preview the shadow on mid-grey as well as on black, so you and the user can see whether it's worth anything. If it isn't, say so plainly rather than shipping an invisible layer.
- **Glass and emissive parts** (cavities, sketch, router) can make the shadow catcher pick up odd caustic or emission patches. Check for them.

## Deliverables (for graphic designers)

- One folder: `08_renders/stills/slide_v15/`.
- For each view: a full-quality **16-bit RGBA PNG** plus an **8-bit RGBA PNG** (smaller, works in every tool), and the optional `_shadow` layer.
- **High resolution.** Designers may scale up or crop, so aim for about 4000 px on the long side for the finals.
- **Clear file names:**
  - `QS_architecture_topdown_transparent.png`
  - `QS_architecture_angled_transparent.png`
  - the same names with `_shadow`
- A preview JPG of each view placed in the slide mockup (`sh18_slide_mockup.py`) for the user to check. These previews aren't for the designers.
- A short `README.txt` in the folder:
  - what each file is;
  - "transparent background, designed for dark slides";
  - which layers are optional;
  - the source .blend and frame.
- The small labels in the sketch are unreadable at slide size. Tell the user, so the designers can set the labels as live text instead.

## When done

- Add the new files and the change to the Files table and change log in `05_shots/SH_18/AGENTS.md`.
- Commit only if the user asks. .blend files go through LFS.
