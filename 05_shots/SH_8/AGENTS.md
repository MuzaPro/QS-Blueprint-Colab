# SH_8: technical notes

Last updated: 2026-11-29. Story and science live in the root [AGENTS.md](../../AGENTS.md).

## What the user has said (Nov 29)

- **What it shows:** linear photonics, the competitors' route. Photons fly in waveguides, and gates come from a sequence of interferometers and beam splitters. It's presented as the inefficient way to do photonic quantum computing, which is why SH_9 then shows the huge, expensive facility needed to brute-force it (like PsiQuantum's factory-sized site in the US, possibly Australia).
- **Beats:** first the waveguides lengthening (the trim-curve drawing), then the focus moves to the logic card: the vertical-standing MP4 above the chip (`Card_08_B.mp4`). It shows that the probabilistic photonic approach needs millions of photonic qubits to get one small cluster of about four qubits ("playing quantum lottery"). The card's important part is over **around frame 375**; the transition can start after that.
- **Transition (new idea):** SH_9 now starts with its camera horizontal (not looking down), and the chip flies away from it. So SH_8 must not end on a tilt-down to the chip; **the camera stays level**. Several chips float next to each other; one flies into the camera, showing its elaborate waveguides, and covers the lens (a Texas switch for the background). When it flies off we're in SH_9, where the chip goes into a tray and is tucked into a larger machine. A flyby, "like a wipe".
- **Look:** chips should resemble real photonic chips (reference `ref/chip-ref-psi.jpg`): the material should read as a silicon wafer that reacts to light and shifts colour. SH_17's wafer material is the starting point, but it isn't made for close-ups of single waveguides.
- **Performance:** v12 was heavy to load and work in. Fewer photons both for the computer and for the viewer.
- **SH_9 will be re-rendered** with the same chip model at its start, to make the cut seamless.

## What the user said after v14 (Nov 29, evening)

- The chip's entrance was still too sudden and sharp: **another half second, and a deeper arc**.
- **The transition must not rely on motion blur.** It's like a Texas switch of the scene behind the chip (except that a Texas switch brings in a double; here a completely different scene comes in).
- v14's chip **hid the logic card at the crucial moment**, when the card reveals its conclusion on the right side of the video (the cyan four-qubit cluster at the right end of the funnel, next to "SINGLE CLUSTER"; it pulses in around 356–368 and holds from ~374).
- Options discussed: A, from deep left around the card's left edge; B, deep right around its right edge; C, half a second longer shot (cut at 436); or shifting the card video earlier. **The user chose A.**

## What the user said after the v13 final render (Nov 29, later)

- SH_9 v06 "works perfectly" (44 frames rendered). SH_8 needs more work.
- **Photons:** "moving way too fast", "blasting the viewers' eyes the entire time", and still "very dominant for the composition". **Fewer photons; they're a very subtle aspect of the shot.**
- **Wipe chip:** its appearance was "very swift and surprising, out of nowhere". It should come floating from inside the screen and gently cover it, arriving casually from a respectable depth "where it almost intersects that logical card but doesn't". Reference `ref/distant_placement.jpg` with the user's placement: location (15.13, 83.549, 1.4613), quaternion (0.872, 0.481, −0.091, 0.030). Then: it should **enter the frame from the right side around frame 380 (390 at the latest)**, for a smooth, unsurprising appearance, and follow **a gentle arc toward the camera**.

## Files

| File | What |
|---|---|
| `SH_8_Why_Neither_Platform_Gets_There_Alone_15.blend` | **Current (v15, awaiting review).** v14 with the wipe chip entering from the left (option A), built by `sh08_v15_patch.py`. Frames 188–424 |
| `sh08_v15_patch.py` | Opens v14 and saves v15; re-bakes only the wipe (imports helpers from `sh08_v14_patch.py`). **Don't re-run it over a hand-edited v15.** Waypoint overrides like `w0f=362 w0x=-1.45 wmz=-2.36 w1lean=8 face=0.55 v0=0.35`; it prints card clearance, die/hero clearance, first frame in view, the frame the conclusion icon gets covered, screen spans and speeds |
| `Sh08_v15_render_script.bat`, `Sh08_v15_test_render_script.bat` | Final (200–424, **started Nov 29, 18:26** on the user's go-ahead) and test frames (372, 388, 398, 406, 414; `Render/sh_08_v15_test/`), same settings and GPU budget as v13/v14 |
| `SH_8_Why_Neither_Platform_Gets_There_Alone_14.blend` | v14: calmer photons (kept in v15) and the right-side wipe the user rejected. Built by `sh08_v14_patch.py` |
| `sh08_v14_patch.py` | Opens v13 and saves v14 (steps `photons`, `wipe`). **Don't re-run it over a hand-edited v14.** Knobs at the top; test overrides like `rate=0.0058 keep=0.15 emit=1.75 pscale=1.25 k0=366 k1=398 k0x=2.4 k0y=-0.15 k0yaw=-10 v1=1.4` |
| `Sh08_v14_render_script.bat` | Final render for v14 (same settings and GPU budget as v13's). Output `Render/sh_08_v14/`. Not started |
| `Sh08_v14_test_render_script.bat` | Final-quality test frames 260, 330, 386, 398, 410. Output `Render/sh_08_v14_test/` |
| `SH_8_Why_Neither_Platform_Gets_There_Alone_13.blend` | v13 (final render done, superseded by v14). Built from v12 by `sh08_v13_build.py` |
| `SH_8_Why_Neither_Platform_Gets_There_Alone_12.blend` | v12, the user's. Frames 188–428. **Working colour space Linear Rec.709** (v13 too) |
| `sh08_v13_build.py` | Builds v13 from v12 (steps: lighten, camera, die, hero_tile, tiles, wipe). **Don't re-run it over a hand-edited v13**: it starts from v12 and overwrites v13. Knobs at the top; test overrides like `spacing=0.12 emit=2.5 card=1.6 tf=130,330 diff=0.45` |
| `sh09_handoff_dump.py` / `sh09_handoff.json` | Read-only dump of SH_9 v05's `chip-copy` pose relative to SH_9's camera (frames 270–311). The wipe chip's end pose comes from frame 275 |
| `sh08_wipe_handoff.json` | Written by the wipe step: the card/backdrop layout and chip plane, read by `../SH_9/sh09_v06_build.py` |
| `Sh08_v13_render_script.bat` | Final render for v13: frames 200–424, FHD, 256 samples, 60 s render cap per frame, resume on. **GPU budget (user, Nov 29): never more than 90 s of work without a 30 s cool-down**: 90 s window, 30 s cooldown, plus a look-ahead added to the template, so a frame starts only if it's expected to fit (slower of last frame and average, +10 %). Output `Render/sh_08_v13/` |
| `Sh08_v13_draft_render_script.bat` | Transition draft: frames 376–424, 50 %, 128 samples. Output `Render/sh_08_v13_draft/` |
| `sh08_sh09_playblast.py` | Solid (Workbench) playblast of both shots, label and frame number burned in, stitched into one MP4 with Blender's sequencer (no ffmpeg on this machine). Optional `photons` mode for SH_8: tubes left out, photons drawn yellow and enlarged, to judge their count and speed. Usage in the script's docstring |
| `Sh08_v12_render_script.bat`, `Sh08_render_script.bat` | Older render scripts (v12, v11) |

## v13: what changed

### 1. Lighter (step `lighten`)

v12 evaluated about **16 M vertices per frame**, almost all waveguide tube (`Assamble_waveguides_rim.001`: 14.6 M), with a 52-point cross-section swept along curves sampled 12× per Bezier segment. The ring elements (`Cylinder` in `Chip_Element`) used subsurf level 1 in the viewport but **2 at render**, about 4× more again at render time.

- `Line_Trim.001/.002`: new nodes `QS_PathRes` (Set Spline Resolution 4, between Fillet Curve and Trim Curve) and `QS_ProfileRes` (resolution 2 on the profile). No visible change at FHD (compared against v12 final frames).
- `Cylinder` subsurf render level 2 → 1.
- Result: frame evaluation 0.35 s → **0.06 s**; hero network about 2 M vertices.

### 2. Fewer photons

- `GeometryNodes.001` on `rim.001` / `middle.001`: spacing (`distance between OBJ`) −0.015 → **−0.16**, jitter ±0.09, and `OBJ count` cut to what covers the animated progression range (rim 1800 → 67, middle 3000 → 280). About 6 photons per guide instead of about 67; around 140 on screen near the end instead of 6,000.
- Isolated photons are much fainter than v12's overlapping stream (they glow only through the tubes' volume scatter), so `ICO PHOTON` emission ×3.5 (`Math.001`: 1000 → 3500) and the `Icosphere` ×1.5.
- **Judge photons only at final quality** (FHD, 256 samples). At 64–128 samples the denoiser removes most of them, in v12 too.

### 3. Camera stays level (step `camera`)

- The tilt-down wasn't only after 444. From **376** the `Camera` bone dollied toward the rig's aim point while sitting above it, which steepened the pitch from −14° to −47°.
- v13 holds the `Camera` bone's location from 376 (its Bezier curve split exactly at 376, so frames 188–376 are identical: checked to 1e-7 m). The rig's drift, crane-down and yaw keep running. Pitch is **−14.4° from 376 to the cut**.
- Other rig keys after 460 (the old top-down ending, Root scale up to 0.59) were removed.
- **Trap:** `Dolly_Camera` inherits the rig's Root scale (0.0878). Normalise its world matrix before measuring pitch or placing things in camera space; unnormalised, the pitch reads about −1.5°.

### 4. Chip dies (step `die`)

- `QS8_Die_mesh` (1.83 × 1.83 × 0.07, about 0.9 M verts): the hero's **own** waveguide network (tubes + gold elements), realized at frame 424 (fully drawn, no photons) at lower resolution, cropped to a square from the lead-ins into the MZI mesh, on a bevelled die with border strips and gold bond pads. No modifiers, no node trees.
- `QS8_Die_Wipe_mesh` (1.10 × 1.10 × 0.042, about 0.26 M verts): the same network at the same scale, cropped to 4 rows (cuts in the gaps between rows). It's smaller because a 1.83 m die can't fill the frame without going through the hero chip: the camera is under a metre above it, looking down 14°.
- Materials:
  - `QS8_Die_Silicon` (die face): metallic silicon with an oxide thin film (130–330 nm, noise in Generated coordinates) plus six tinted metallic lobes with normals tilted across the waveguide direction. Like a grating, a highlight splits into rainbow fringes that slide as the chip turns. Knobs `SI_COLOR`, `TF_RANGE`, `DIFF_WEIGHT`, `DIFF_OFFSETS`.
  - `QS8_Die_Border` (border strips), `QS8_Die_Edge` (sides).
  - `QS8_Waveguide_Lite`: transmissive, no volume, because the dies carry no photons.
  - `gold` (the hero's).

### 5. Hero tile (step `hero_tile`)

`Chip-Tile1` now uses `QS8_Die_Silicon` (top) and `QS8_Die_Edge` (sides) instead of `Synth Surface`; its modifiers are kept. **The user approved the wafer material (Nov 29).**

### 6. Floating tiles (step `tiles`)

The 5 placeholders stay in `BG`, hidden. In their place, collection `BG/QS8_Chips` holds linked copies of the die: `QS8_Chip_BG.000/.001/.002/.004`, and `QS8_Chip_Wipe` (from `place_holder.003`, off-screen right). Tops are flush with the hero (z 0.789). They float with F-curve Noise modifiers: ±0.018 bob, ±1.2° tilt, period about 110 frames.

### 7. The wipe (step `wipe`)

| Frames | What happens |
|---|---|
| 188–396 | Unchanged (camera exact to 376, then level) |
| 397 | `QS8_Chip_Wipe` launches from its floating spot (off-screen right) |
| about 404–413 | It sweeps in from frame-right, turning to face the lens: the wipe |
| 413–424 | It settles into SH_9's opening pose and covers the whole frame (cubic-bezier ease 0.42, 0, 0.18, 1) |
| 401–418 | Rack focus from the card (2.84) to the chip (1.12); bone property `Camera["focus_distance"]` |
| **424** | Last frame. **Cut to SH_9 v06 frame 275** |

- Per-frame keys (location + quaternion), baked in camera space, so the camera's drift is accounted for. The end pose is SH_9's `chip-copy` at frame 275 in camera space: depth scaled ×3.92 (die 1.10 / SH_9 chip 0.40 / lens ratio), lateral position ×0.7 because SH_9 uses 35 mm and SH_8 50 mm. The waveguides end horizontal, like SH_9's old texture.
- Clearance above the hero tile during the flight: 0.51 m (printed by the build).
- **Lighting the wipe chip.** Facing the lens, the chip mirrors what's behind the camera, which was empty, so it rendered black. Collection `Lights/QS8_Wipe_Light`:
  - `QS8_Wipe_ReflCard`: a soft horizontal light strip (2.4 × 0.55, strength 1.3) behind and above the camera, parented to it, camera-invisible, light-linked to `QS8_Chip_Wipe` only. It makes the gold/violet band.
  - `QS8_Wipe_Backdrop`: a dim uniform emitter (strength 0.12) behind the camera, reflections only, light-linked to the chip, visible from 397.
  - The scene's 4 lights exclude the wipe chip (`QS8_LL_Exclude_WipeChip`). Without that, `Key_2` blew out to white as the chip passed it, and the look couldn't be reproduced in SH_9.
- Scene `frame_end` 428 → 424.

## v14: what changed (everything else is v13)

### Photons (step `photons`)

How the photon modifiers (`GeometryNodes.001` on `Assamble_waveguides_rim.001` / `middle.001`, groups `Line_Trim.002` / `.001`) work: N points per guide, slot i at factor `progression + i × spacing` (spacing −0.16), plus a fixed random jitter (±0.09) per photon. **Every guide carries the same train**; photons ride the full (untrimmed) curves. `progression` is in guide lengths (guides are about 2.6 m long), so its slope is the speed.

| | v13 | v14 |
|---|---|---|
| Speed | Bezier ramps peaking at 0.10 (rim) / 0.17 (middle) guide lengths per frame: **165–370 px per frame** at FHD | Linear, constant **0.0058 per frame** (about 0.015 m): **15–30 px per frame** |
| On screen | about 250–300 | 3 at 200, 9 at 260, about 40 from 330 |
| Emission / size | ×3.5 / ×1.5 of v12 | ×1.75 / ×1.25 |

- Rim photons start entering their guides at 214, after the guides' fast draw-on; middle guides are full all shot long.
- New nodes in both groups: `QS_StoreFactor` stores each photon's real (jittered) factor as `qs_f`, and the delete now uses it (`Named Attribute.003` reads `qs_f` instead of `progression`). Photons enter at a guide's start and leave at its end, instead of piling up on the end points. `QS_Drop` (random boolean, seed 8, by instance index) keeps 15 % of the photons, the same ones every frame.
- Counts: rim 12, middle 20 per guide (enough slots for the whole shot at the new speed).

### Wipe (step `wipe`)

| Frames | What happens |
|---|---|
| 188–365 | `QS8_Chip_Wipe` hidden (keyed `hide_render`/`hide_viewport`), waiting off the right edge |
| 366 | Starts gliding left, just off the frame's right edge, at the card's depth: the user's pose + (2.4, −0.15, 0.05) m, yawed −10° |
| **380** | First in view (top right) |
| 380–398 | Glides across in front of the card at a steady 0.075 m per frame |
| **398** | Passes exactly through the user's pose: the **deepest point of the arc**, 4.6 cm in front of the card (its top edge clears the card's top) |
| 398–424 | Arcs toward the camera, turning to face it, and eases into the lens |
| **424** | v13's end pose exactly (max matrix difference 2e-6 in camera space) = SH_9 v06 frame 275, so **SH_9 needs no change** |

- Path: Hermite spline in world space through the start, the user's pose and the lens pose (which moves with the camera). At the user's pose the chip moves parallel to the card: any motion toward the camera there would mean it had come from behind the card's plane. That's what made the first tries intersect.
- Rotation follows the distance travelled: start → user's quaternion → lens, eased slerps. Squad was tried and rejected: its control points tipped the chip further back, through the card.
- Focus (`Camera["focus_distance"]`) blends from the card (2.84) to the chip's depth over 377–395, then follows the chip into the lens.
- `QS8_Wipe_Backdrop` now shows from 366 (the chip's first frame).
- Lowest point above the hero tile 0.10 m.

## v15: the wipe chip enters from the left (everything else is v14)

Geometry found while building option A:
- The card fills the frame: its left edge is only ~15 % in from the frame's left edge (x −0.68 m in camera space at 2.6–2.8 m), and it stands on the hero tile.
- The floating die `QS8_Chip_BG.001` lies at floor height 4–6 m deep on the left.
- So a path from deep left that rounds the card's edge keeps the chip mostly outside the frame. Only a 100–340 px strip of it creeps along the edge, shrinking as it nears, which reads as backing away. Coming from behind the card would mean passing through it or through the conclusion side.
- v15 therefore enters from the left **just in front of the card's left end**. It glides along the card's angled face over its input side, ~0.12 m in front and drifting slightly deeper as the card recedes, then arcs forward into the lens. In top view the path goes back, then forward: the deeper arc.

| Frames | What happens |
|---|---|
| 188–361 | Hidden (keyed `hide_render`; viewport visibility is no longer keyed) |
| 362 | Starts just off the left edge, easing in |
| **365** | First in view (v14: 380) |
| 365–403 | Glides right in front of the card's input side; 25–40 px per frame entering, ~25 px per frame gliding; closest to the card 0.114 m (frame 380) |
| **412** | First frame the chip covers the conclusion icon (v14: 385) |
| 403–424 | Arcs forward into the lens, up to ~44 px per frame, easing to a stop |
| **424** | v14's end pose exactly (2e-6), = SH_9 v06 frame 275 |

- Waypoints (camera space at frame 396): 362 (−1.45, 0.50, −2.15), 386 (−0.85, 0.50, −2.36), 403 (−0.40, 0.48, −2.05). Hermite through them, then into the lens pose, which moves with the camera.
- Orientation: tipped back 45° → 40° → 22° → 0° at the lens, like the user's reference pose (~58°), so the chip is seen from above at an angle with its bottom edge showing. Its top passes above the card's top edge. Face turned 55 % toward the camera: fully turned, the chip's right edge swung back into the card. An upright variant (12° → 8°) looked like a flat wall sliding in (solid preview only).
- Screen speeds stay under ~45 px per frame (motion blur at shutter 0.5 ≤ ~22 px), so the move reads without blur.
- Focus stays on the card until 396 (its conclusion is showing), then moves to the chip by 408 and follows it into the lens.
- **Focus trap:** `Camera["focus_distance"]` has no keys of the user's before the transition; the card focus (2.84) was held only by v13/v14's keys. Clearing keys from 377 left the property at its stored value (1.11), so the first v15 build would have been out of focus for the whole shot. The patch now keys `CARD_FOCUS` 2.84 explicitly at 396 (constant before) and prints the focus at 200/372/396/404/412/424.
- Clearances: the dies and hero tile are never touched. The end pose (v13's, approved) sits within 3 cm of the foreground die `QS8_Chip_BG.000` from 422.

## Matching SH_9 (see `../SH_9/AGENTS.md`)

`sh09_v06_build.py` puts the same wipe die into `chip-copy` and rebuilds the card and backdrop around SH_9's camera. The card is placed by mirroring SH_8's card through the chip face, mapping it to SH_9's lens and mirroring it back. It also scales the rainbow lobes for 35 mm and excludes the chip from SH_9's 116 lights. Half-res test, SH_8 424 vs SH_9 275, mean RGB per third: bottom 0.095/0.066/0.070 vs 0.100/0.068/0.070; middle and top within 0.002.

## Traps

- **Workbench previews** show `Flag_Key_02` (a light blocker plane) as a big grey slab; Cycles doesn't. Hide it for previews.
- **Timeline markers bind cameras** (`F_184` → `Dolly_Camera`, `F_381` → `texture_cam`). A script that sets `scene.camera` gets overridden on the next frame change.
- `Chip_Element` and `Chip_Arrays` are excluded from the view layer but still evaluated through the Connectors' Object Info.
- Run Blender with `--factory-startup` for background scripts: the user's add-ons (rbc_addon_free, AI-Render…) spam frame-change handler errors.
- Any material that converts object directions to world space must normalise afterwards: SH_9's chip object is scaled ×19.

## Render log

- **v12 (Nov 29, done):** `Sh08_v12_render_script.bat`, frames 200–420, 221/221 frames, average 27.9 s per frame. Output `Render/sh_08_v12/`. Superseded by v13 once approved.
- **v13 final (Nov 29, done):** 225/225 frames in `Render/sh_08_v13/` with `Sh08_v13_render_script.bat` (average ~43 s per frame mid-shot). The queue then started SH_9's final; the user stopped it at 44 frames to review. The user's verdict led to v14.
- **v15 final (Nov 29): started 18:26** with `Sh08_v15_render_script.bat` in its own console window. Frames 200–424, FHD, 256 samples, 90 s work / 30 s cool-down, resume on. Output `Render/sh_08_v15/`, log `SH_8_Why_Neither_Platform_Gets_There_Alone_15_render_log.txt` (shared with the v15 test frames). To stop it, close the window; double-click the bat to resume. SH_9 v06 needs no re-render for this.
- **v15 final: stopped at 18:53** while frame 225 was rendering (200–224 done; how it stopped isn't known). **Resumed at 20:53** on the user's go-ahead: resume skipped the 25 finished frames, and frame 225 took 23 s. Expected to finish ~23:00. `SH_9/Sh09_v06_queue_after_SH08.bat` is waiting for frame 424 and starts the rest of SH_9 v06 60 s later. SH_18 v15 follows SH_9.
- **v15 test frames (Nov 29):** 372, 388, 398, 406, 414 in `Render/sh_08_v15_test/` plus `v15_test_sheet.png` (rendered after the focus fix).
- **v14 test frames (Nov 29):** 260, 330, 386, 398, 410 at FHD/256 in `Render/sh_08_v14_test/`, plus `v13_vs_v14_test_sheet.png` and `photons_330_v13_left_v14_right.png` (Standard view transform, for comparison only). 22–24 s per frame before the chip enters (v13: ~40 s; fewer photons), ~44 s with the chip. The photons read as a few small sparkles instead of v13's streaks. The chip is a dark glossy die in front of the card (398) and shows the rainbow band near the lens (410).
- **v14 playblasts (Nov 29):** `08_renders/playblast/SH08_v14_to_SH09_v06_transition_playblast.mp4` (SH_8 300–424, SH_9 275–350) and `SH08_v14_photons_playblast.mp4` (SH_8 200–424, photons only: tubes hidden, photons yellow and enlarged ×6, because in solid mode they hide inside the tubes and are about 1 mm).
- **v13 draft:** a half-res draft of 376–424 was rendered to `Render/sh_08_v13_draft/` (EXR, Linear Rec.709).
- **Motion playblast (Nov 29, user's request):** `08_renders/playblast/SH08_v13_to_SH09_v06_transition_playblast.mp4`. SH_8 336–424 then SH_9 275–375, Workbench solid, 1280×720, 25 fps, 7.6 s, cut at MP4 frame 89 → 90.

## Open points (for the user)

- v14 photons: speed `rate`, share kept `keep`, glow `emit`/`pscale` in `sh08_v14_patch.py`. Their brightness can only be judged at final quality (test frames).
- v14 wipe: enters at 380, the user's pose at 398. The chip ignores the scene's lights (only the camera card and backdrop light it), so it may look darker than the floating dies while it's near the card. Check the test frames.
- The thin film shows some blue/teal. It's generic wafer iridescence, not the brand cyan, but SH_8 is competitor hardware: `TF_RANGE` shifts it.
- The foreground die under the camera (`QS8_Chip_BG.000`) shows a row of bright bond pads along the bottom edge of the frame.
