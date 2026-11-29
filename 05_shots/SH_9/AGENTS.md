# SH_9: technical notes

Last updated: 2026-11-29. Story and science live in the root [AGENTS.md](../../AGENTS.md).

## What the user has said (Nov 29)

- SH_9 shows the large, expensive facility needed to brute-force linear-optics photonic quantum computing: the factory-sized small town PsiQuantum is building in the US (and possibly Australia). It follows SH_8, which presents linear photonics as the inefficient route.
- It used to open on a close-up of the chip: a low-resolution top-down texture of SH_8's chip. The idea has changed. The camera now starts in a horizontal position (not looking down), and the chip flies away from it into a tray, which gets tucked into its place in a larger machine.
- The user will **re-render SH_9** with SH_8's wipe chip at its start, so the cut is seamless.

## Files

| File | What |
|---|---|
| `SH_09_factory_lights_reveal_v06.blend` | **Current (v06, awaiting review).** v05 plus SH_8's wipe chip, built by `sh09_v06_build.py` |
| `SH_09_factory_lights_reveal_v05.blend` | v05, the user's. Frames 275–564, camera `Crane_Camera` (35 mm, focus object `focus_point_crane_cam` on the chip), 150 % of FHD, 256 samples, no motion blur, world strength 0, 116 lights. Linear Rec.709 |
| `sh09_v06_build.py` | Builds v06 from v05 and SH_8 v13 (`-- [sh8.blend] [out.blend]`). **Don't re-run it over a hand-edited v06** |
| `Sh09_v06_render_script.bat` | **Final render.** SH_8's safe-render template (`Sh08_v13_render_script.bat`): frames 275–575 (v05's range; the scene ends at 564), FHD (100 % of 1920×1080; the .blend says 150 %), 256 samples, Cycles time limit 75 s (the .blend has 90), resume on. GPU budget (user, Nov 29): never more than 90 s of work without a 30 s cool-down; a frame only starts if it's expected to fit in the 90 s window. Output `Render/sh_09_v06/sh_09_v06_####.exr`. Log: `SH_09_factory_lights_reveal_v06_render_log.txt` (shared with the draft) |
| `Sh09_v06_queue_after_SH08.bat` | Waits for SH_8 v13's last frame (`../SH_8/Render/sh_08_v13/sh_08_v13_0424.exr`), rests 60 s, then runs `Sh09_v06_render_script.bat` in the same window. Waits use `ping`, because `timeout` fails without a console keyboard |
| `Sh09_v05_render_script.bat` | The user's own v05 script (hang watchdog, retries, `--factory-startup` + `render_gpu_setup.py`, 150 %). Left as is |
| `Sh09_v06_draft_render_script.bat` | Transition draft, frames 275–310, 50 % of FHD, 128 samples (SH_8's safe-render template). Output `Render/sh_09_v06_draft/` |

## v06: what changed (nothing else in v05 moves)

- **`chip-copy`'s mesh** → `QS9_Chip_PhotonicDie`: SH_8's `QS8_Die_Wipe_mesh`, scaled 0.0191 and moved into the old chip's footprint (local bbox centre, 0.021 square, 0.0008 thick). Its waveguides run along local X, horizontal on screen at frame 275. The old mesh `TrayConnector_v3_with_chip.002` is kept with a fake user. **`chip-copy`'s animation, the camera and the tray are untouched.**
- **Materials** appended from SH_8: `QS8_Die_Border`, `QS8_Die_Edge`, `QS8_Waveguide_Lite`, `gold`, plus `QS9_Die_Silicon`, a copy of `QS8_Die_Silicon` with its rainbow-lobe tilts ×1.43 (50/35 mm), so the bands land at the same screen height.
- **Reflection card** `QS9_Wipe_ReflCard` (collection `QS9_Wipe_Light`), parented to the camera. Placed by mirroring SH_8's card through SH_8's chip face, mapping that mirror image to SH_9's lens (depth ÷3.92, lateral ÷(0.7 × 3.92)) and mirroring it back through SH_9's chip face. Light-linked to `chip-copy` only, strength 1.3, fading over 330–360.
- **Backdrop** `QS9_Wipe_Backdrop`: the same dim emitter as SH_8's (strength 0.12), behind the camera, reflections only, light-linked to the chip, **until frame 299**.
- **`chip-copy` ignores all 116 factory lights** (`QS9_LL_Exclude_Chip`). Otherwise the ceiling lights streak across the chip at the cut, and SH_8's chip has no such streaks. In the tray the chip still picks up indirect light and the card; it reads as a dark glossy die.

## Matching the cut

SH_8 v13 frame 424 → SH_9 v06 frame 275: same chip, same camera-relative pose, same reflection layout. Half-res test, mean RGB per third of the frame: bottom 0.095/0.066/0.070 vs 0.100/0.068/0.070; middle and top within 0.002. SH_9's chip holds still for a few frames (v05's eased start), so the motion is SH_8's settle into the lens, then SH_9's move away. SH_8 has motion blur and SH_9 doesn't; both are nearly still at the cut.

## Open points

- Final render **queued** (Nov 29, 14:05): the queue window starts `Sh09_v06_render_script.bat` once SH_8 v13 finishes (expected ~16:30–17:00; SH_8's middle frames run ~43 s). Expected frame times at FHD: ~20–50 s. From v05's last full run at 150 % (frames 275–575, average 57 s, slowest 74 s including file load), and FHD has 2.25× fewer pixels. So 1–3 frames per 90 s window, about 4–6 h in all. Check the first frames when it starts, especially the cut at 275.
- If a frame ever hits the 75 s time limit it stops short of 256 samples. Look for frames logged at ~85 s or more.
- If the chip looks too dark in the tray, add a light linked to `chip-copy` only (it ignores the factory lights).
