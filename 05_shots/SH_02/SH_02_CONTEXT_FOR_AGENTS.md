# SH_02 — Shot context for AI agents

**Current version: `SH_02_Tweezers_to_logic_v04.blend`** (Nov 25 2026, look under review). v03 is the same shot with a clean look; the user approved its story and transitions ("The transitions are smooth and the story works well") but found the atoms "too bright and crisp", "crisp and soulless". v02 is untouched; its notes start at "v02" below.

## What the shot must do (user, Nov 25)

- Introduce the competing neutral-atom technology, then its 2D representation, then errors and scale. Connectivity matters most overall, but shot 3 and the card after it cover it.
- Teach the **dot and circle = atom** language here, so SH_15 is easier to read. The atom is SH_15 v22's: nucleus, S-orbital cloud, circle.
- The user **loves the noise** of the atomic part ("feels more quantum"). Keep grain, bokeh and drifting atoms.
- **Crisp is reserved for the clean logic cards (user). The real-world atoms should be noisy, washed down, mystical and quantum-like. The haze washing the image down is wanted: never reduce it.**
- v02's problem: the "2D" logic layer was clearly still in 3D space. **The diagram must be truly flat.**
- **The red circles are errors.** "The narration doesn't really switch us to the logic, the errors do." Errors start around **frame 70** (v02's started at 90, which forced the crossfade to 66).
- The camera rises, new grids appear, and we end on "WHAT WE HAVE" (approved idea).
- Next shot (the chasm) is planned as a **2D card** again: the earlier 3D version needed a camera moving backwards. The card after it (11, matter-only limits) is 2D too and needs no clever transition.

## The chasm card that follows (12c, Nov 30)

The card goes into the final delivery. Narration: [02_script/Final_narration_beats_1-2.md](../../02_script/Final_narration_beats_1-2.md) ("That's the quantum chasm … It takes unrestricted connectivity").

- **User's direction:** entirely flat and logical (dots = qubits, platform not specified). The chasm is **crossed by numbers plus connectivity**. Words and numbers are welcome but must stay clearly secondary. The old card's arcs felt "strange", its conveyor made qubits appear mid-screen, and its right side didn't read as millions of qubits. The 3D animators' version is out, but its clear **THE QUANTUM CHASM** label is liked.
- **v2 prototype:** `04_assets/props/12c Card v2 · Bridging the chasm, count + connectivity.html` (canvas, 350 frames at 25 fps; timings in `T` at the top; `?f=N&export=1` shows one frame), plus `…_preview.mp4`. The left grid stays pixel-matched to SH_02's last frame and is present from frame 0.
  1. The "need" block stays bounded and **subdivides in place** three times, ×4 each time. Children stay grouped around their parent (`Q = 0.8`), so it becomes a grid of clusters, not a grey texture. A small Overpass Mono counter runs ≈1,000 → 1,000,000+.
  2. "More than raw qubit counts": a nearest-neighbour bridge grows into the gap, slows and stalls, with SH_02's red error rings at its tip.
  3. "Unrestricted connectivity": long, shallow straight links span the gap inside the bridge's band of rows (a truss). The bridge then completes, and the far block lights up from where it lands.
  - Links are white, not cyan, because the card is platform-neutral *(agent's choice, unconfirmed)*.
- **User on v2:** the numbers are good. The subdividing block was "alright", but **drop the subdividing concept**. The connectivity was "horrible": the lines were scary, and they **connected different scales** (a big qubit to the centre of a cluster of tiny ones), "which is insane". **No errors in this card**: SH_02 has already established them.
- **v3 prototype:** `04_assets/props/12c Card v3 · Bridging the chasm, tiles + paired links.html` (+ `_preview.mp4`). It uses **one scale for everything that connects: the tile**, an 8 × 6 copy of the "have" grid.
  1. The big grid (SH_02's last frame) shrinks into one tile at the left cliff edge (2.5–3.5 s).
  2. The "need" block fills with 11 × 12 copies of that tile, outward from the landing corner and faster and faster, while the counter runs.
  3. Neighbour-by-neighbour growth of tiles into the gap slows and stalls (no errors).
  4. Connectivity: the remaining bridge tiles appear **anywhere** in the gap. Each one lights up together with a distant partner tile (a soft brightening plus a thin rounded outline). **No line or pulse travels between them** (entanglement is a correlation, not a signal). The first pairs come one at a time, then speed up.
  5. Short links join neighbouring tiles. The bridge meets the block, the block lights up and gains its own links, and calm paired highlights continue.
  - Awaiting the user's review.

## v03 and v04

Built by `sh02_v04_build.py` (v03: `sh02_v03_build.py`) from v02. **Don't re-run it once the user has edited v04 by hand.** Everything is in `Scene` (1–250), collection `SH02_v04`. `Scene.001` is still in the file but unused.

| Frames | What happens |
|---|---|
| 1–40 | v02's dive and drift, sampled onto the new rig |
| 40–116 | The camera climbs until it looks straight down the tweezers (the view of the microscope that images the array) |
| 70, 80, 93 … 145 | Nine errors. An atom's cloud flares and its circle breaks, then both turn red, on a dark disc so it reads against the beams. Its tweezer dims first |
| 54–104 | Tweezers fade; chamber goes black; grain and lens fringing fade to almost nothing |
| 98–128 | Nearest-neighbour links grow from the centre (white, never teal) |
| 148–174 | A line closes around the patch = one logical qubit; the errors inside go back to white *(agent's idea, unconfirmed)* |
| 160–236 | Pull-back. 47 more patches appear, with blinking errors |
| 194–234 | Each patch becomes a circle with a dot, then a dot *(agent's idea, unconfirmed)* |
| 226–250 | Links between dots. **Frame 242–250 = the chasm card's "WHAT WE HAVE" grid** |

8 × 6 patches × 144 atoms = 6,912 atoms, about the largest arrays shown so far (agent knowledge, unchecked).

**Controls:** `SH02_CTRL` → custom properties, keyframed, with tooltips. `err_1`–`err_9` are the frames at which each error starts (positions: `ERRORS` in the script). Materials read them through drivers.

**Camera:** `Camera_v04` under `CamPitch` under `CamRig`. `CamRig`: rotation Z = azimuth, `zoom` = log of the distance, `pan_x`/`pan_y` = where the hero patch sits, in pixels from the centre. `CamPitch`: rotation X = 90° − elevation.


**v04 look (physics only, gone by frame 114):**
- **Atoms** (`sh02_atom`): `soft` = grainy, translucent, breathing cloud of points without an outline, trembling in its trap; `crisp` = dot and circle. `quantum` cross-fades them, so the icon condenses out of the cloud. Warm and dim (`WARM`, `P_STR`) in the physics, white in the diagram.
- **Errors in the physics** are red clouds on a soft dark disc; they condense into red icons with the rest.
- **Tweezers** (`sh02_tweezers`): v02's salmon wash with v03's narrow waist; animated shimmer along the light.
- **Haze** back to 1, **bloom** (compositor Glare, Fog Glow, strength 0.40 → 0 over 82–112), shallower focus (f/0.22 at 72).
- Background atoms have soft edges: they must never be sharper than the trapped ones.
- About 80 s per 1080p frame at 48 samples while another render shared the GPU.

**Handover:** the last frame is pixel-aligned with card 12c (dots at x = 120 + 30 c, y = 650 − 30 r; checked to 0.2 px; links 22 % white). The animators' card in `04_assets/props/2D-Overlays_FrameK/01_Assets/QS_12c_Bridging/` has the same grid. So the chasm can follow by dissolving into the card once its grid exists (from about 1.8 s). Changing the final `zoom`/`pan` or the compositor's lens distortion breaks this.

**Traps:**
- v02's timeline markers switched the camera back to the old one; the build unbinds them.
- `sh02_atoms`, `sh02_tweezers`: one mesh each, sites stored in attributes (`site`, `err_id`, `rnd`). Analytic line-of-sight shaders, so the circle always faces the camera. `transparent_max_bounces` must stay high (128).
- `sh02_patch_*` share one plane and one material. Pass index 1 = hero. Below about 15 px between atoms the icons become plain dots, or they shimmer.
- **Render cost (Nov 26):** frames 14–32 took 100–106 s each at full GPU load (80 °C). The haze volume is re-entered at every transparent beam surface, so haze × beam surfaces is the cost (haze off: −50 %; beams off: −60 %). The tweezers' bounding cylinders were shrunk from radius 0.42 to 0.252 (`MESH_R`), measured identical to the seed-noise level and 20–35 % faster. Don't widen them again. The haze material's volume step rate has no effect in Blender 5.2. Full-strength haze (`haze` = 1) stays: the user wants it.
- Tweezers start long (`beam_len`) so frame 1 continues SH_1.
- Previews: `previews/SH_02_v04_preview.mp4` (16 samples; frames 136–250 are v03 renders, the diagram is unchanged), `SH_02_v04_still_0084.png`, `SH_02_v03_into_chasm_card_preview.mp4` (handover to the 12c movie).
- Render: `render_SH_02_v04.bat` (rests 45 s after every frame, user's choice Nov 26, because of GPU heat; 1–250, to `08_renders/Final_draft/sh_02_v04/`; same logic as SH_15's script). `../overnight-render-nov25.bat` runs it, then SH_15 v22. `render_SH_02.bat` still renders v02.
- **Open (user, Nov 26, sleeping on it):** "maybe a faint circle will be good to keep, something in between". Test: `SH_02_Tweezers_to_logic_v04_faint_circle_TEST.blend` (`circ` in its build script; 0.14 faint, 0.30 soft, 0.62 strong). It writes to its own output folder. Client comparison page: `08_renders/client_review/QS_atom_styles_nov25/index.html` (self-contained).

## v03 draft render (Nov 30, supersedes the crisp-atoms variant below)

The user then showed a reference frame for the look they want: it is **v03's look** (tight ring around a glowing core, deep red beams, lighter haze), not v04 with crisp atoms. So v03 is rendered unchanged: `render_SH_02_v03.bat` → `08_renders/Final_draft/sh_02_v03_draft/SH_02_v03_####.exr`, 50 %, 16 samples, frames 1–250, 15 s rest after every 5 frames (`BATCH_SIZE=5`, user; draft first). The v04 crisp-atoms draft was stopped after 6 frames; its file and bat are kept.

**FHD render (Nov 30, user: "looks perfect"):** `render_SH_02_v03_FHD.bat` → `08_renders/Final_draft/sh_02_v03_FHD/SH_02_v03_####.exr`, frames 1–250, 100 %, **16 samples on purpose: the user likes the noise in this shot ("it adds charm")**. Don't raise the samples. GPU budget: 90 s render window, then 30 s cool-down (made from SH_8's v15 time-window script, plus `--factory-startup` and `render_gpu_setup.py`). Resume on.

## v04 crisp atoms (Nov 30)

The user asked to render SH_02 "with the atoms looking in the crisp version", and chose **v04 + crisp atoms** over v03's whole clean look. This overrides the Nov 25 "crisp only for the diagram" note for this variant; v04 itself is unchanged.

- File: `SH_02_Tweezers_to_logic_v04_crisp_atoms.blend`, made by `sh02_v04_crisp_atoms_build.py` from v04. Only change: in material `sh02_atom`, the Value node reading `SH02_CTRL["quantum"]` (`Value.001`) loses its driver and is set to 0, so the trapped atoms are dot and circle from frame 1. `quantum` still drives the background atoms (`untrapped_atom`), which fade out at 86–114 as in v04. Haze, bloom, grain, bokeh, tweezers: v04's. Error flares stay cloud-like (the flare `pulse` term is separate from `quantum`).
- Render: `render_SH_02_v04_crisp_atoms.bat` → `08_renders/Final_draft/sh_02_v04_crisp_atoms_draft/` (EXR). Draft first (user): 50 %, 16 samples, frames 1–250, 15 s rest per frame, started Nov 30. Test stills took 8–13 s a frame. For a full pass, change `RES_PCT`, `SAMPLES` and the output folder in the bat.

---

# v02

Read this before editing `SH_02_Tweezers_and_logic_grid_v02.blend` or the scripts in this folder.

## The film and where this shot sits

An explainer about neutral-atom quantum computing, aimed at engineers and investors (35–60). The tone is
restrained, precise and elegant. It is not sci-fi spectacle; every visual idea should be physically
motivated or a clean graphic abstraction.

- **SH_1** dives through the front viewport of a vacuum chamber. Its last frame shows a column of red
  tweezer beams standing in front of a dark circular aperture with a violet ring
  (`11_reference/vacuum_chamber/vacuum_chamber_fron_window_right_before_transition2.jpg`).
  SH_1 shows generic technology: red lasers, no cyan, no photonics, no Pasqal branding.
- **SH_02** (this shot) continues inside the chamber at atomic scale. A 12×12 grid of atoms is held by
  vertical red optical tweezers. The camera dives in (frames 1–16), then drifts slowly around and above
  the array.
- Partway through SH_02 the edit **crossfades from the atomic layer to the logic layer** (around frame
  100–120; the director picks the exact frame after seeing both renders). The logic layer is a 2D visual
  language (each qubit drawn as a dot inside a ring, plus lines between them) used to explain errors in the
  surface code. Red glyphs mark errors.

## File structure

One blend, two scenes. **The camera animation must stay identical in both**, because they are rendered
separately and crossfaded in the edit.

| Scene | Role | Frames | Camera |
|---|---|---|---|
| `Scene` | Atomic layer: beams, atoms, vacuum chamber | 1–177 | `Camera` (tracks `tracking_point`) |
| `Scene.001` | Logic layer: qubit icons, error glyphs, wireframe reveal | 1–250 | `Camera.001`: same keys to 178, then pulls back to frame 247 |

Lens: 85 mm, **f/0.15**, focused on the grid about 11–12 units away. Depth of field is extreme: anything more
than a few units off the focal plane becomes bokeh. Fine detail far from the grid can't be seen. Far
geometry only contributes soft light and colour. Design for that.

Scale: the atom grid spans ±2.44 units at z = 1.78. Beams run from about z −12.7 to +16.2. Atom radius is 0.05.

## The atomic scene (`Scene`)

Built by `sh02_atomic_chamber_build.py` (re-runnable; it rebuilds its own objects).

- `atomic_chamber` collection:
  - `chamber_shell`: inward-facing sphere, r = 140, centred on the grid. Material `chamber_wall`: dark
    violet metallic steel, faint latitude ribs every 10° (emission), an equator glow, and slight gloss
    that smears beam reflections.
  - `port_*`: viewport windows on the shell (dark glass, a violet halo ring, a steel flange with bolts),
    all instances of one unit-radius mesh scaled per port. `port_main` sits directly behind the array
    at the start, so frame 1 echoes SH_1's last frame.
  - `objective_lower` / `objective_upper` and their front lenses: stacked objective housings below and
    above the array. The beam ends are buried inside them.
  - `untrapped_atoms`: 260 faint background atoms (geometry nodes group `UntrappedAtoms`) that drift
    with a 4D noise driven by scene time. Their material is emission plus transparent, so they only add
    light and never occlude the beams. They're kept away from the trapped plane so they can't be read
    as grid sites.
  - `trap_cloud_haze`: a faint emission-only volume, a residual cold-atom glow around the array.
- `tweezers_atomic`: a render-hidden copy of `tweezers` with material `tweezers-atomic`
  (brightest at the focal plane, a small hot spot at each atom, 45% at the beam ends). The `Tweezers`
  node group points at this copy. **The original `tweezers` object is also instanced by the logic scene,
  so don't change the original.**
- The old background (`Cube`, `bg`) is in `old_bg_RETIRED`, which is excluded from the view layer.

## The logic scene (`Scene.001`)

Built by `sh02_logic_wireframe_build.py` (re-runnable; it replaces the `logic_wireframe` collection).

- Concept: when we cross into the logic layer, a wireframe ghost of the physical chamber glows
  briefly and then fades to black, leaving only the information layer.
- `logic_wireframe` collection (curve objects, emission plus transparent, no light emission sampling, no
  shadows):
  - `wire_ghost_tweezers`: hairline columns through every qubit site, faded vertically and by camera
    distance so only the in-focus band shows. This layer takes over from the red beams during the
    crossfade.
  - `wire_shell_latitudes`, `wire_ports`, `wire_port_main_bolts`, `wire_objective_lower`: the chamber
    outline. The shell is **r = 32 here, not 140**, so it fits inside the existing room (see below).
    Through the lens blur it only reads as a soft streak of light.
- Timing is driven by the Scene.001 custom property `wire_reveal_frame` (see `SH_02_ANIMATOR_NOTES.md`).
- **Don't remove `Cube.001` (room) or `bg.001` (huge floor).** They render pure black during the
  transition, but they hide far-away arrays (`atoms-geo-nodes.002`–`.005`, `Text`) and set up the
  pull-back reveal at frames ~180–247. Removing them exposes a grey curtain of beams.
- The material `bg` is shared with `atomic-logic.001`, so don't edit it for background purposes.

## Gotchas learned the hard way

- Batch renders need `--factory-startup`. The user's add-ons (AI-Render, rbc_addon_free, Bagapie,
  population) throw errors on load and on every frame. Factory startup resets Cycles to CPU;
  `render_gpu_setup.py` turns OptiX back on.
- To render a specific scene from Python in background mode, `frame_set` + `render.render(scene=...)`
  on a non-active scene silently renders the wrong camera state. Use the command line instead:
  `blender -b file -S "Scene.001" -o ... -f N`.
- Object-type Attribute nodes reading custom properties were unreliable on curve objects here. Use
  per-layer materials with Value nodes instead.
- Port meshes are unit radius: geometry offsets are multiplied by the object scale, so keep depth
  offsets proportional, or the window ends up outside the shell.

## Rendering

`render_SH_02.bat` renders `Scene` (1–177) and then `Scene.001` (1–250) to
`08_renders/Final_draft/sh_02_tweezers_v02/` and `.../sh_02_logic_v02/` (32-bit EXR). It skips frames
that already exist, so re-running resumes. The older renders in `sh_02_tweezers/` and `sh_02_logic/` are
kept for comparison. Low-res previews are in `previews/`.

## Render state (Nov 26 morning)

- **Current render (user's choice, Nov 26, 9:05):** frames 9–250 in Cycles at **100 % resolution and 32 samples** → `08_renders/Final_draft/sh_02_v04_100pct/`, with a **15 s rest** after every frame. Frame 9 took 36.5 s. The .blend still says 64 samples; the bat's `RES_PCT` and `SAMPLES` are passed to `render_gpu_setup.py` (`--res-pct`, `--samples`), which overrides them at render time.
- Frames 1–8 of this pass aren't in that folder. They exist at 75 % / 32 samples in `sh_02_v04_75pct/` (a short first attempt that morning; frame 84 tested at 17.6 s) and at 100 % / 64 samples in `sh_02_v04/` from the night.
- Launch the bat by double-clicking it or with PowerShell `Start-Process`. Launched from an agent's bash (`cmd //c start`), `timeout` fails and the rests are silently skipped; that happened on Nov 26 night for frames 116–125.
- **Older, superseded:** see below. The overnight run was stopped and SH_02 skipped ("something's wrong with the render", user). The cause wasn't investigated; the user chose the lower settings instead.

### Nov 26 night (superseded)

- **Cycles at 100 %:** frames 1–32 and 116–125 in `08_renders/Final_draft/sh_02_v04/`.
- **EEVEE placeholders for 33–115** (the hazy, expensive part; user's request because the GPU sat at 80 °C): `SH_02_Tweezers_to_logic_v04_EEVEE_placeholder.blend` → `08_renders/Final_draft/sh_02_v04_eevee/`, made with `sh02_v04_eevee_placeholder_setup.py`, rendered with `sh02_v04_eevee_placeholder_render.py` (5 s rest per frame, ~8 s a frame).
- EEVEE can't match this shot exactly: the beams must be **blended** (dithered makes the additive beams vanish), blended surfaces write no depth, so EEVEE's depth of field blurs the whole frame. The placeholder file therefore has **no depth of field**: sharper and without bokeh in the hazy part. The diagram part looks the same.
- To finish properly: set `START_FRAME=1` again and render 33–115 in Cycles. A cheaper option measured on frame 32: Cycles at 16 samples ≈ 22 s, nearly identical to 64 samples at this size.
