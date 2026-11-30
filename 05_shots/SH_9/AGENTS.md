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
| `Sh09_v06_render_script.bat` | **Final render.** SH_8's safe-render template (`Sh08_v13_render_script.bat`): frames 275–575 (v05's range; the scene ends at 564), FHD (100 % of 1920×1080; the .blend says 150 %), 256 samples, Cycles time limit 75 s (the .blend has 90), **adaptive noise threshold 0.01 (`THRESHOLD`; the .blend has 0.05, see the noise point below)**, resume on. GPU budget (user, Nov 29): never more than 90 s of work without a 30 s cool-down; a frame only starts if it's expected to fit in the 90 s window. Output **`Render/sh_09_v06b/sh_09_v06b_####.exr`** since the noise fix (the first 74 frames at 0.05 stay in `Render/sh_09_v06/`). Log: `SH_09_factory_lights_reveal_v06_render_log.txt` (shared with the draft). CRLF, plain ASCII |
| `Sh09_v06_queue_after_SH08.bat` | Waits for SH_8 v15's last frame (`../SH_8/Render/sh_08_v15/sh_08_v15_0424.exr`; it pointed at v13 until Nov 29 evening), rests 60 s, then runs `Sh09_v06_render_script.bat` in the same window. Waits use `ping`, because `timeout` fails without a console keyboard. Used once (Nov 29, 22:5x); not needed again |
| `Sh09_v05_render_script.bat` | The user's own v05 script (hang watchdog, retries, `--factory-startup` + `render_gpu_setup.py`, 150 %). Left as is |
| `Sh09_v06_draft_render_script.bat` | Transition draft, frames 275–310, 50 % of FHD, 128 samples (SH_8's safe-render template). Output `Render/sh_09_v06_draft/` |

## v06: what changed (nothing else in v05 moves)

- **`chip-copy`'s mesh** → `QS9_Chip_PhotonicDie`: SH_8's `QS8_Die_Wipe_mesh`, scaled 0.0191 and moved into the old chip's footprint (local bbox centre, 0.021 square, 0.0008 thick). Its waveguides run along local X, horizontal on screen at frame 275. The old mesh `TrayConnector_v3_with_chip.002` is kept with a fake user. **`chip-copy`'s animation, the camera and the tray are untouched.**
- **Materials** appended from SH_8: `QS8_Die_Border`, `QS8_Die_Edge`, `QS8_Waveguide_Lite`, `gold`, plus `QS9_Die_Silicon`, a copy of `QS8_Die_Silicon` with its rainbow-lobe tilts ×1.43 (50/35 mm), so the bands land at the same screen height.
- **Reflection card** `QS9_Wipe_ReflCard` (collection `QS9_Wipe_Light`), parented to the camera. Placed by mirroring SH_8's card through SH_8's chip face, mapping that mirror image to SH_9's lens (depth ÷3.92, lateral ÷(0.7 × 3.92)) and mirroring it back through SH_9's chip face. Light-linked to `chip-copy` only, strength 1.3, fading over 330–360.
- **Backdrop** `QS9_Wipe_Backdrop`: the same dim emitter as SH_8's (strength 0.12), behind the camera, reflections only, light-linked to the chip, **until frame 299**.
- **`chip-copy` ignores all 116 factory lights** (`QS9_LL_Exclude_Chip`). Otherwise the ceiling lights streak across the chip at the cut, and SH_8's chip has no such streaks. In the tray the chip still picks up indirect light and the card; it reads as a dark glossy die.

## Matching the cut

SH_8 v13 frame 424 → SH_9 v06 frame 275: same chip, same camera-relative pose, same reflection layout. Half-res test, mean RGB per third of the frame: bottom 0.095/0.066/0.070 vs 0.100/0.068/0.070; middle and top within 0.002. SH_9's chip holds still for a few frames (v05's eased start), so the motion is SH_8's settle into the lens, then SH_9's move away. SH_8 has motion blur and SH_9 doesn't; both are nearly still at the cut. SH_8 v15 ends in exactly v13's pose (error 1.9e-6), so the match holds for SH_8 v15 → SH_9 v06 with no change to SH_9.

## Open points

- Final render: the first queue (Nov 29, 14:05) waited for SH_8 v13 and then rendered frames 275–318 (average 31 s per frame) before the user stopped it at 16:10. SH_9 itself works (user); SH_8 went on to v14 and v15.
- **Re-queued (Nov 29, 21:00)** behind the SH_8 v15 final render, which resumed at 20:53 from frame 225 after an unplanned stop at 18:53 (expected to finish ~23:00). The queue window starts `Sh09_v06_render_script.bat` 60 s after SH_8 v15's frame 424 appears. Resume skips the 44 finished frames, so it renders 319–575: about 2–3 h at ~31 s per frame plus cool-downs, finishing ~01:30–02:00. If SH_8 stops early, frame 424 never appears and SH_9 never starts.
- Check the cut at 275 once both shots are done.
- **Noise (user, Nov 29, 23:24):** the v06 final was "ultra noisy". The shadows lose their shape after denoising and "look like demons" (`Render/noise-example.jpg` = frame 313). The user stopped the render at frame 349; frames 275–348 in `Render/sh_09_v06/` have the problem.
  - **Cause:** the .blend's adaptive-sampling **noise threshold is 0.05** (Cycles' default is 0.01; min samples auto). Dark, defocused areas lit only by bounce light (f/2.8 depth of field, world strength 0) stop sampling far too early, and OIDN turns what's left into black scribbles. **150 % doesn't fix it:** v05's 150 % render (`Render/sh_09_polished_fab/`, Nov 23) has the same scribbles, just finer (`Render/noise_compare_0313_100_vs_150.png`).
  - **Tests (frame 313 floor crop, `Render/noise_test_0313_samples.png`):** threshold 0.01 at the same 256 samples removes the scribbles completely. 1024 samples at 0.01, or 2048 at 0.005, look the same. Full FHD frames at 0.01 / 256: 313 in 38.9 s, 500 in 60.8 s (render only, without the ~6 s file load), both clean (`Render/noise_test_full_frames.jpg`).
  - The denoiser itself is already at its best settings (OIDN, prefilter Accurate, quality High, albedo + normal).
  - **Re-render started Nov 29, 23:37** (user: "Yes, start it"): the whole range 275–575 at threshold 0.01, into `Render/sh_09_v06b/`. The .blend is unchanged (still 0.05); the override is in the bat. Expected: ~45 s per frame early, ~65 s in the wide factory frames, one frame per 90 s window, so about 7 h, finishing ~06:30–07:00 on Nov 30. The SH_8 v15 final had finished (22:5x) before SH_9 started.
  - **Stopped by a PC crash (Nov 30, ~03:08–03:09)** while frame 498 was rendering. **Frames 275–497 are done** (223 of 301; the last three were checked: complete, with the `RenderTime` stamp). 498–575 (78 frames) remain. Windows logged an unexpected shutdown (Kernel-Power 41, bugcheck 0, no crash dump, no power-button press), so the whole PC stopped, not just Blender: a power loss or a hard freeze. Sleep is set to never on AC, so it wasn't sleep. The PC came back at 08:30. The same signature happened on Nov 27 (~07:53). No render of ours was logged then. Frame times were steady (~38–40 s) up to the crash. **Resumed Nov 30, 08:42** on the user's go-ahead, from frame 498 (resume skipped 275–497), expected to finish ~09:45. **SH_18 is no longer queued behind it:** SH_18 will be revised first (user), so its queue window wasn't restarted.
- `SH_18/Sh_18_v15_queue_after_SH09.bat` (checks every 20 minutes for `Render/sh_09_v06b/sh_09_v06b_0575.exr`) isn't running since the Nov 30 crash, and SH_18 is being revised first (user).
- If a frame ever hits the 75 s time limit it stops short of 256 samples. Look for frames logged at ~85 s or more.
- If the chip looks too dark in the tray, add a light linked to `chip-copy` only (it ignores the factory lights).
