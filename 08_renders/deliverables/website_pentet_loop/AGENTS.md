# Website pentet loop: notes for agents

Last updated: 2026-12-01 (beauty v01). Read the [project guide](../../../AGENTS.md) first. Keep this file updated: what changed, why, how to undo or re-tune it.

Statements marked *(inferred)* are agent readings the user hasn't confirmed.

## What it is (user, Dec 1)

- A **seamless looping animation for the client's Webflow site** (the Origin interactive experience, state 4 "The Science"). It replaces the old `state4` WebM loop and WebP still. References: `11_reference/interactive_experience/` (old stills, page screenshot, `CONTENT_GUIDE.md`: 1920×1080, WebM VP9, loop under 10 MB, first and last frames must match).
- **Science:** the ideas of SH_15. Five unit cells (the user's **pentet**) make the simplest cluster: **one photon entangled with four atoms**. The loop shows the photon entangling the atoms in the cells.
- **Look:** the slide stills (`08_renders/stills/pentet_E_side30.png`, from `05_shots/assets/pentet_stills.blend`): their lighting, and the 800 mm telephoto camera far away that makes the cells look tiny.
- **Logic card included** (Card 16), because the logic is very important. Composition closer to the old site design, so the card has room and doesn't cover the pentet.
- **Agent's job is the .blend only.** The user renders the EXR sequence, grades in Resolve and makes the WebM and WebP.
- v01 verdict (user): "an excellent beginning … not that far from the final result".

### The photon (user, Dec 1): one photon, one place at a time

The photon **emerges from the atom in the generator cell** (the left cell, separate from the other four), **moves up into the waveguide**, and the waveguide takes it to each of UC1–UC4, where it **goes down into the photonic mode to visit the atom**, then back up. So it is **either** in a waveguide **or** in one cell's mode, never both: seeing a lit mode and a travelling photon at the same time means two photons. Each mode must light up at exactly the right time and for the right length of time.

### User's answers (Dec 1)

| Question | Answer |
|---|---|
| Folder | `08_renders/deliverables/website_pentet_loop/` |
| Card loop | Card in the 3D scene; plays once, holds, fades, restarts. Photon timed to the card |
| Layout | Card above, pentet lower right (the site's sidebar covers the left ~30 % of the frame) |
| Background | Dark floor with a soft pool of light, like the other site states |
| Call-outs (v02) | The UC call-outs should reach the physical cells. User's idea: split the card so each call-out is its own mesh facing the camera, placed at its cell, then physically moving to combine with the cluster. (The user offered to splice the card by hand; it was done in Blender instead.) |

## Files

| File | What |
|---|---|
| `website_pentet_loop_v02.blend` | **Current, approved** (user on the draft: "looks perfect!"). Note: the file itself now holds draft settings (32 samples, 50 %); the FHD .bat overrides them (100 %, 256 samples) |
| `web_pentet_loop_v02_build.py` | Builds v02 from the user's hand-edited v01 (never writes v01). `-- --force` to rebuild. Timings and placement are parameters at the top. **Don't re-run it over a hand-edited v02** |
| `web_pentet_loop_v02_patch_mode_visibility.py` | Patches v02 in place (user: no v03 for it): keys each mode volume's camera visibility so it is only seen while lit. **If v02 is ever rebuilt, run this patch after the build** |
| `website_pentet_loop_v01.blend` | v01 **with the user's hand edits** (camera moved, samples 128). Keep as reference |
| `web_pentet_loop_v01_build.py` | Built v01 from `pentet_stills.blend`. **Don't re-run it**: it would overwrite the user's camera |
| `assets/unit_cell_v7.blend` | Copy of `04_assets/props/unit_cell_v7.blend`, linked (cavity glass, mirror). The folder is self-contained |
| `assets/Card_16_v2.mp4` | Copy of the After Effects card (`04_assets/props/2D-Overlays_FrameK/03_Render/Card_16/`), 2400×880, 257 frames |
| `web_loop_v02_draft_render.bat` + `render_setup.py` | **Draft render** (user, Dec 1): v02, frames 1–280, 50 % (960×540), 32 samples, 20 s limit, studio GPU rule (90 s window, 30 s cool-down), resume on, factory startup. Output `Render/web_loop_v02_draft/web_loop_v02_draft_####.exr` (EXR half DWAB, ACEScg). Log: `website_pentet_loop_v02_render_log.txt`. One-frame test (129): 5.3 s/frame including Blender start, resume skip confirmed. Started 14:26 on Dec 1 in a terminal tab; about 35 min with cool-downs. **Finished 15:16: 280/280, avg 8.1 s/frame, 37 min** |
| `web_loop_v02_FHD_render.bat` + `render_frame_watchdog.ps1` | **Final FHD render** (user, Dec 1: "slow and safe … 45 seconds render time followed by 60 seconds cooldown … we shouldn't treat the workstation like a render farm"). v02, frames 1–280, 100 % (1920×1080), **256 samples** (user, Dec 1: "at least 256 samples for the final"; **frames 1–14 were rendered at 128 and kept**, user: no need to re-render them), 38 s time limit so a frame fits the window, **45 s window, 60 s cool-down** (stricter than the studio 90/30), watchdog on (300 s, 3 tries), resume on, factory startup. Output `Render/web_loop_v02_FHD/web_loop_v02_FHD_####.exr` (EXR half DWAB, ACEScg). Same log file. One-frame tests (129): 10.9 s at 128, 15.1 s at 256 (the 128 test frame was moved to `Render/web_loop_v02_FHD_128spp_test/`), resume skip confirmed. Started 15:33 at 128; stopped after frame 14 and restarted at 256 (~15:45) in terminal tab "web loop v02 FHD 256 render"; 2 frames per window, about 3.5 h with cool-downs |
| `Render/state4.webp` | **Site still** (user, Dec 1): from the user's graded `Render/colored_state-4-for-webm.jpg`, WebP quality 85 (as `CONTENT_GUIDE.md` asks), 1920×1080, 27 KB, made with Blender's image writer (no cwebp on this PC). The user made the WebM |
| `Render/web_loop_v02/` | Output path set in v02 (`web_loop_v02_####.exr`). `Render/frame93-photon-in-cavity-and-waveguide.exr` is the user's v01 frame showing the two-photon problem |

## Instagram vertical version (user, Dec 1)

The user asked for a vertical version for Instagram, with the focus moving along the pentet "to make the blur more natural": **a few people didn't understand the blur isn't a render defect**. Answers (Dec 1): **9:16 Reel, 1080×1920**; **focus follows the photon**; **card above, pentet below**; **keep the blur amount** (f/0.02 unchanged, only the focus point moves).

| File | What |
|---|---|
| `website_pentet_loop_vertical_v01.blend` | Vertical v01, built from v02 (v02 untouched) |
| `web_pentet_loop_vertical_v01_build.py` | Builds it: runs the v02 build logic on a copy of v02 with a vertical frame, then keys focus, card depth and mode visibility. Parameters at the top. `-- --force` to rebuild; don't re-run over hand edits |
| `web_loop_vertical_v01_render.bat` | Final render: 1080×1920, 256 samples, 38 s cap, 45 s window / 60 s cool-down, watchdog, resume. Output `Render/web_loop_vertical_v01/web_loop_vertical_v01_####.exr` (ACEScg). Log `website_pentet_loop_vertical_v01_render_log.txt`. Test frame 129: 14.0 s, resume skip confirmed. Started Dec 1, 19:00; **finished 21:38, 280/280, avg 13.8 s/frame** |

- **Framing:** camera position, rotation, lens 800 mm and f-stop are the user's. Only the sensor (horizontal fit, 23 mm) and the lens shift change: the generator→UC4 midpoint (3.8, 9, 1.1) sits at frame (0.5, 0.27). The pentet is ~0.88× its size in the website frame. Content stays inside Reels' safe zone (roughly y 0.18–0.87).
- **Card:** centred at (0.5, 0.60), 1.725 frame widths wide (the ring row spans 0.8 of the width). The call-out pieces start above their cells (closer together than the card's rings) and glide out into the row, as in v02.
- **Focus follows the photon** (`Web_focus` keyed, eased holds): home (5, 9) 1–84 → generator 98–110 → UC1 127–137 → UC2 144–153 → UC3 160–169 → UC4 177–200 → home 272–280 (loop seam matches). The racks happen while the photon travels in the guides.
- **Card rides the focus distance:** the card is keyed every frame along the camera rays (location and scale about the camera, ±0.8 %), so it stays at the focus distance and always sharp, with the same size on screen; pieces and leaders are its children, so the leaders still land on the cells.
- Mode volumes' camera visibility keyed as in the v02 patch (included in the build).
- Checked: half-size 32-sample stills at 1, 70, 104, 132, 182, 230 (focus on the lit cell, leaders on the cells, card sharp). **Not checked:** a playblast of the focus racks in motion.
- **Open point** *(inferred)*: the lit floor in front of the chip is the brightest area in the lower fifth; it sits behind Instagram's caption area. Could be darkened in grade or in the scene if the user wants.

## Beauty version, 16:9 without the card (user, Dec 1)

"A beauty version of the horizontal composition (16:9) without the logic card. Don't change the composition, it's kinda cool that it's all in the right third mostly, but please apply the focus shift that follows the photon, it was good." The vertical version was approved ("perfect").

| File | What |
|---|---|
| `website_pentet_loop_beauty_v01.blend` | Built from v02 (v02 untouched): `Card_16_v2` and the `web_callouts` collection hidden (not deleted); `Web_focus` keyed with the vertical version's focus keys. Camera, photon, modes and lights are v02's |
| `web_pentet_loop_beauty_v01_build.py` | Builds it. `-- --force` to rebuild; don't re-run over hand edits |
| `web_loop_beauty_v01_render.bat` | Final render: 1920×1080, 256 samples, 38 s cap, 45 s window / 60 s cool-down, watchdog, resume. Output `Render/web_loop_beauty_v01/web_loop_beauty_v01_####.exr` (ACEScg). Log `website_pentet_loop_beauty_v01_render_log.txt`. Test frame 129: 14.0 s, resume skip confirmed. Started Dec 1, 23:55, in terminal tab "beauty v01 render"; about 3.5 h |

Checked: half-size 32-sample stills at 70, 132, 182 (no card or call-outs, focus on the lit cell).

## Hand edits found

- **v01 (user, Dec 1):** `Web_cam` moved to see the generator cell better: about 44° azimuth (was −18°), 13.6° elevation (was 18°), same distance (695.7) and lens shift; location (490.0, −462.0, 164.8), rotation (76.4°, 0, 45.8°). Cycles samples 256 → 128. Both kept in v02.

## Scene facts (v02)

- Blender 5.2, **frames 1–280** (11.2 s, 25 fps), 1920×1080. **Frame 281 = frame 1**: render 1–280 and loop them.
- Cycles 128 samples (user), adaptive 0.01, 45 s limit, denoise on, motion blur off. EXR half, DWAB, RGBA.
- **Colour:** working space **ACEScg**, view AgX Medium High Contrast. EXRs are scene-linear ACEScg: set that as the clip's input colour space in Resolve. The compositor (`Pentet_Comp`, Bloom) is on, so bloom is baked in.
- Camera `Web_cam` (user's pose), 800 mm, f/0.02, focus empty `Web_focus` at (5, 9, 1.1).
- Cells: generator `unit-cell-Linked` at (2.6, 0); UC1–UC4 at (5, 6 / 10 / 14 / 18).

## Timeline (v02)

The card is **retimed with two holds** (keyed `image_user.frame_offset` on material `Web_Card_16`): clip index 63 held 14 frames (all four call-outs up, so they read), clip index 68 held 16 frames (the glide; 68 is the last frame before the card's row starts folding at 69). Scene frame = clip index + 1, +14 after index 63, +30 after index 68.

| Scene | What happens |
|---|---|
| 1–78 | Call-out pieces appear one by one above UC1–UC4 (clip timing), each with a dashed leader drawing down to its cell |
| 64–77 | Hold: all four call-outs and leaders |
| 79–83 | Leaders retract up into the labels (clip 64–68) |
| 83–99 | Pieces glide into the card's row (held at clip 68) |
| 100–101 | Pieces play clip 69–70 in place (mask widened to 80 px as the rings start to move) |
| 102 | Swap to the full card at clip 71 (its own leaders gone), which folds the row into the cluster |
| 98–109 | Generator mode glows: the photon emerges from its atom |
| 110–127 | Photon in `Curve_Waveguide.003`, generator → UC1 (card's photon dot travels in from the left) |
| 128–137 | Photon in UC1's mode (counter 1/4) |
| 138–144 | Photon in `.004` → UC2 |
| 145–153 | UC2's mode (2/4) |
| 154–160 | `.005` → UC3 |
| 161–169 | UC3's mode (3/4) |
| 170–177 | `.006` → UC4 |
| 178–187 | UC4's mode (4/4) |
| 188–200 | `.007`, UC4 → off the chip (card's dot goes to the cluster centre) |
| 262–277 | Card fades out (holding its last frame); 278–280 empty = frame 1 |

**Where the photon timings come from:** the card's own cyan photon dot, measured per frame on the clip (clip index): enters 79, sits on UC1 97–106, UC2 114–122, UC3 130–138, UC4 147–156, reaches the cluster centre 170. A mode is lit exactly while the card's dot sits on that UC; the guide photon shows exactly while the dot travels.

**Hand-off rule (no two photons):** the guide photon is visible from its departure frame to the frame before arrival (at the guide's end on that last frame) and gone on the arrival frame. The mode's `glow` is 0 on the photon's last guide frame, 0.5 on arrival, 1 one frame later; it falls to 0.5 the frame before departure and 0 on departure, the frame the guide photon reappears. The build script asserts that no frame has both.

## Systems and controls

| System | How | Controls |
|---|---|---|
| Photon | The waveguides' geometry nodes instance the `photon` collection (a point light) along the curve | Modifier inputs `movement progression` (Socket_6, LINEAR 0→1) and `OBJ count` (Socket_5, CONSTANT 0/1) on `Curve_Waveguide.003`–`.007` |
| Mode glow | `PM_clone_0..3_vol` = UC1–UC4, `PM_clone_4_vol` = generator. Material `Web_Photon_Volume` multiplies density by object property `glow`; each `PM_clone_*_light` energy = `web_base_energy` (250) × `glow` (driver) | Key `glow` on the vol objects. `RAMP` (2 frames) and `GEN_GLOW_LEN` in the build script. `visible_camera` keyed (CONSTANT) on only while `glow` > 0: generator 99–109, UC1 128–137, UC2 145–153, UC3 161–169, UC4 178–187. At `glow` 0 the volumes still showed faintly grey (user, Dec 1) |
| Card | `Card_16_v2`, material `Web_Card_16` (value as alpha), image `Web_Card_16_v2.mp4`. Faces the user's camera at the focus depth, centre (65 %, 71 %) of the frame, 0.875 × frame width. Camera rays only | Object property `card_opacity`: 0 until 102 (pieces on stage), 1, fade 262–277. Emission strength 4 |
| Call-out pieces | `Web_callout_UC1..4` (collection `web_callouts`), children of the card, same material. Each mesh is a window of the clip (UVs = that window) around one ring + label; a second UV layer `ringpx` holds card-pixel offsets from the ring centre, and the material keeps only the ring (radius 71 px) and the label box when the object's `piece_mask` = 1, hiding the stubs of the card's own slanted leaders | X location keyed: above its cell until 83, then glides (Bézier, auto-clamped) to 0 = its place in the card by 99. `card_opacity` 1 → 0 at 102. `ring_r` (mask radius) 71, 80 from 100 |
| Leaders | `Web_leader_UC1..4`, vertical strips in the card plane from below each label to the cell top (z 2.35), material `Web_Leader`: dashes 12 px on / 12 px off at the card's scale, 2 px wide, grey like the card's leaders | Object property `reveal` (0 → 1 draws down from the label, back to 0 retracts up); `dash_period` |
| Floor + pool | `Web_floor` (near-black), `Web_floor_pool` (12 000 W disk, floor only). `Area`, `Area.001` and the dome `Icosphere.002` don't light the floor (`web_floor_exclude`) | As v01 |

Card measurements (clip pixels): ring centres x 643 / 1014 / 1385 / 1756 at y 440, radius ~66; labels y 548–578, ±50 px; call-outs appear at clip ~6 / 22 / 35 / 55; the clip's leaders retract 64–70; the row starts folding at 71.

## Traps

- **Don't hold the glide later than clip 68:** the card's row starts folding at 69, and the moving rings leave the pieces' masks (seen in a test at 71).
- **Ring centres:** the blob centroids of the clip's rings are off by up to 10 px (the leader stubs touch them). Use the row/column edges, as above. Wrong centres clip the outer rings.
- **Inherited SH_15 animation is frozen at frame 850** (done by the v01 build): `light_control`/`Plane.001` would cut a dark edge before 588, the hero atom would fly in at 124–152, the dome would rotate.
- **Missing HDRIs:** the dome's two HDRIs point to `C:\Users\_Ressourcen\...` (not on this machine). The stills were rendered the same way; don't "fix" it without comparing.
- The pieces and the full card share one material and image user, so the retime keys apply to both. In EEVEE/Material Preview that's fine too (same frame on all).

## Checked (Dec 1, v02)

Half/full-size Cycles tests (64 samples, raw PNG, ungraded): 50, 75 (call-outs and leaders landing on UC1–UC4, no stubs), 91 (mid-glide), 100–102 (hand-over to the full card: rings whole, no jump), 103, 105 (generator glowing, no guide photon), 118/120 (photon in the guide, no mode lit), 127 (photon at the guide's end, UC1 dark), 129 (UC1 lit, no guide photon), 1 vs 280 (loop seam, mean difference 0.003 of 255). The build asserts no frame shows a guide photon and a lit mode together. **Not checked:** a full playblast of the motion; full-quality render time.

## Simplifications

- The dual rail isn't shown (one photon per path), as in SH_18; SH_15 shows it only from above.
- The photon's visit is shown as the cell's mode glowing while the photon is there; the photon doesn't fly through the cell.
- The atoms are tiny and not highlighted; the card carries the entanglement.
- After UC4 the photon leaves the chip along `.007` (towards measurement *(inferred)*); on the card it becomes the cluster's centre node.

## Change log

- **2026-12-01, beauty v01:** 16:9 without the card, v02 composition, focus follows the photon. Final render started.
- **2026-12-01, Instagram vertical v01:** 9:16 version from v02; focus follows the photon; card rides the focus distance. Final render started.
- **2026-12-01, site still:** `state4.webp` made from the user's graded JPG; the user rendered the WebM.
- **2026-12-01, v02 final:** draft approved ("looks perfect!"). FHD final render started with the user's 45 s / 60 s GPU rhythm; raised to 256 samples after frame 14 (1–14 stay at 128, user).
- **2026-12-01, v02 patch (in place):** mode volumes' camera visibility keyed, because at glow 0 they still showed faintly grey (user). User on v02: "looks good".
- **2026-12-01, v02:** from the user's v01 (their camera and samples kept). One photon at a time with strict hand-offs, timed to the card's photon dot. Card re-faced to the new camera. Call-outs split into four pieces with dashed leaders to the real cells, which glide into the card's row; the card holds twice (63, 68). Loop 1–280.
- **2026-12-01, v01:** built from `pentet_stills.blend` with the user's answers above. User then moved the camera and set 128 samples by hand.
