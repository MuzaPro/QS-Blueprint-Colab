# SH_20: notes for agents

Last updated: 2026-11-28. Read the root `AGENTS.md` first.

## What the shot is (user, Nov 28)

**The closing scene of the whole film**, showing what the company is building: a quantum computer the size of a server rack, able to connect with similar units to form a larger quantum computer. The company's claim is that a useful quantum computer can be the size of a server room, and that's exactly what this shot depicts. It comes right before the closing logo screen.

The room fakes a **dolly zoom**: the servers move in the room (the `Plane` geometry nodes, `Scale` 1.77 → 1) while the camera rig moves and its focal length compensates (user). The effect relies on the servers being clean and rectangular. So everything (hologram, chamber, door) must be tucked away by **frame 100** (user).

Transition out of SH_18. A mesh plane in the server room plays the looping SH_18 architecture card as a **hologram** showing the interior architecture of a single server unit. The hologram comes out of the **bottom of two vacuum-chamber units (RSG)** in the hero server's left cabinet; the bottom one is used because it keeps the hologram more central in frame. The unit is slid out on a rail. The camera pulls back to reveal the server room, the hologram folds into the chamber, the chamber slides back in, the server door closes, and the camera ends wide.

- Style reference: `hologram-style-ref.png` (there the hologram comes out of a drawer).
- RSG reference: the user's render of the server with two RSG units stacked vertically in the left cabinet, door omitted.

## The transition (user)

The plane is in the hologram material **from frame 1**. The camera is locked so the card fills the frame exactly. The user dissolves from SH_18's full-screen flat card to SH_20 during frames 1–16, which relies on the camera match. Since v08c the lock holds until frame 36 (user: zoom-out 20 frames later, and faster). Then the camera zooms out to a **flat, near-orthographic front view of the whole room** (about 88–115), which the user finds an interesting shot. The orbit and dolly zoom follow.

## Timing

- `04_assets/textures/architecture-flat.mp4`: the SH_18 card, 123 frames, loops. **Card frame 50 = SH_20 frame 1.** The image node uses `frame_start = -48`, cyclic. Blender adds `frame_offset` *after* the cyclic wrap, so don't use the offset for this.

| Scene frames | What happens |
|---|---|
| 1–36 | Camera locked: the card fills 1920×1080 exactly (the SH_18 dissolve uses 1–16) |
| 36–100 | Zoom-out from the card lock, blending into the user's original zoom (see "Camera v10") |
| 60–96 | `fold` 0 → 1: the hologram dissolves top-down (feathered shader wipe, see below), starting before the zoom-out ends (user, v09) |
| 96–110 | Bottom RSG slides back in (`RSG_Bottom_Rail`, local Y +0.45) |
| 110–162 | **Server door shuts gently (v10b, user: "like an elegant device", practically the film's product shot).** `Fridge Door` rotation Z 2.453 → 0, two keys with FREE flat handles: ease-in 0.35 × span, ease-out 0.55 × span. A soft start, fastest around 126–138, then a long soft-close settle with no bounce. Was 110–124 (14 f) in v10 |
| 81–216 | The user's orbit, crane dolly and room fake dolly zoom, +20 frames, with the original `lens_offset` curve and its linear drift to the end |

The table is the v10/v10b timing. The v08/v09 tables are superseded.

Retiming in v08 moved keys only (fold 150/190, rail 195/225, door 37/72), so the curve shapes are unchanged.

## Files

- `sh_20_05.blend`: the user's layout.
- `sh_20_06.blend`: + hologram (`sh20_v06_hologram_build.py`).
- `sh_20_07.blend`: + RSG units, hologram anchored, camera lock (`sh20_v07_rsg_camera_build.py`, run on v06).
- `sh_20_08.blend`: + retiming (all done by 100), readable hologram, subtler rays, low-poly RSGs in the RackUnit servers (`sh20_v08_build.py`, run on v07). 
- `sh20_v08b_patch.py` (Nov 28): fine-tune of v08 **in place** (user: no new .blend). It adds the dissolve, the rays/glow fade, fold 28–64 and low-poly RSG v2. **This patch is now the source of truth for `Holo_Architecture` and `RSG_LowPoly`.** Its MapRange edits key on the old values, so it can't be applied twice; re-apply it to the pre-patch file (`sh_20_08.blend1`, or v08 rebuilt from v07).
- `sh20_v08c_patch.py` (Nov 28): the projection tail moves to the user's empty `hologram_source`, the camera is retimed (see Camera), and the hologram, slide and door move later (timing table). It writes `sh_20_08_wip.blend`, which was moved over `sh_20_08.blend` once the user had closed Blender. The user's 14:08 save is kept as `sh_20_08.blend1`. It's built from the pre-v08c file and re-solves the lock itself.
- `sh_20_09.blend` (Nov 28, the user asked for a copy): built by `sh20_v08c_patch.py` from the user's 14:08 v08 save (`sh_20_08.blend1`). It has the v09 timing above and near-black overhead cables. The local materials `cable` and `cable.001` (Bézier curves) go from teal to 0.010 grey, roughness 0.45; the linked `cable` inside the servers is untouched. `sh_20_08.blend` keeps the v08c timing.
- `Sh20_v09_draft_render.bat`: the same safe draft settings for v09, output `Render/sh_20_v09_draft/`.
- `Sh20_v08_draft_render.bat`: the safe render (SH_12 template). Low-res draft: 50 %, 32 samples, 20 s per frame, PNG, 120 s render windows with 60 s cool-downs, resume on. Output `Render/sh_20_v08_draft/`.
- **Don't re-run either script over a hand-edited file.**

## Camera v10: why v09 felt wrong, and the fix (user, Nov 28)

**What made the original work (user):** only one server unit sits in the centre of the composition. All the others are either straight behind it (near-orthographic lens, ~169 m away) or out of frame at the sides (the room spread out, `Plane` `Scale` 1.77). The dolly zoom and camera slide then reveal the other units.

Per-frame motion (`motion.py`-style tables, F = lens + lens_offset = subject size):

| | Original v05 | v09 (rejected: "sluggish, frozen 88–105, zooms too far back") |
|---|---|---|
| Zoom-out | F 75 → 38, never stops; slow at first, peaks ~1.3 %/frame at ~160 while orbit and crane decelerate | Alone at 36–88, up to 4.2 %/frame, still orthographic; reached F 38 (~8 m wide flat view, neighbours in frame) before any dolly |
| 88–108 | Everything moving | Nothing moves |
| Dolly / orbit | Overlap with the zoom; all settle together ~196 | Ran with zero zoom |

**v10 (`sh_20_10.blend`, `sh20_v10_build.py`, built from `sh_20_08.blend1`):**
- **Your curves:** the user's original curves are restored exactly, +20 frames: orbit 81–216, crane dolly and room 91–216, Floor 145–215, and the original `lens_offset` curve (read from `sh_20_05.blend`, including its linear drift).
- **The only addition:** the extra zoom from the card lock, as a log-space factor. F(t) = F_orig(t − 20) × (F_lock / F_orig(16))^(1 − smoothstep(36, 100, t)), with F_lock = 143.02. It peaks at 1.67 %/frame around 70 and fades out as the orbit and dolly start.
- **Composition:** the original opening (hero alone, F ≈ 74) is reached around 88; the original reveal follows.
- **Keys:** `lens_offset` and the camera shift are baked as linear keys every 2 frames (1, then 36–307); the shift fades with the same factor.
- **Timing:** fold 60–96, slide 96–110, door 110–124. Overhead cables near-black as in v09.
- **Approved by the user (Nov 28): "nailed it".** v10 is the final SH_20 version.
- **Final render:** `Sh20_v10_render_script.bat`. FHD 100 %, 256 samples, max 60 s per frame, resume on. The cool-down is 30 s after every 3 frames: the user changed it from every frame after 48 frames, via a new `FRAMES_PER_BATCH` setting added to the script (0 = use `RENDER_WINDOW_SEC` instead). The template's "Frames done" counter only counts the current session; the remaining-time estimate is correct. EXR from the .blend's settings, output `Render/sh_20_v10/sh_20_v10_####.exr`. Started Nov 28, 18:13, in a Terminal tab.

**v10b door (Nov 28, `sh20_v10b_door_patch.py`, in place in `sh_20_10.blend`):** after the full final render, the user asked for a slower, gentler door. Only the door curve changed (110–124 → 110–162). Motion blur is off, so only frames 111–161 differ. The old frames were deleted once the user approved the new door. The same .bat was re-run unchanged, and resume re-rendered only the missing 111–161. The pre-patch .blend is `sh_20_10.blend1`.

**v10c/v10d card swap (Nov 30, user, in place in `sh_20_10.blend`):** the hologram now plays **`04_assets/textures/architecture-card-updates-extended.mp4`** (102 frames, 1920×1080, no jumps), **using its last 95 frames** (user): card frame 8 = scene frame 1, card 102 = scene 95. Image node: `frame_start -6`, **not cyclic**. Script `sh20_v10d_card_extended.py`. Both image nodes were repointed (`Holo_Architecture` and the kept `architecture-flat` material).
- **Why:** v10c (`sh20_v10c_card_swap.py`) first swapped in `architecture-top-view-polished-card.mp4` (74 frames) with the old cyclic offset (card 50 = scene 1). That clip doesn't loop (its last frame is very different from its first), so it jumped at scene frame 26 (1 s). The hologram is visible for 95 frames, so a clip shorter than that can't fill it without a jump or a freeze.
- **Trap:** the card's match to SH_18's last frame (the 1–16 dissolve) hasn't been checked with the new clip.
- Pre-swap backup: `sh_20_10_before_card_swap.blend` (the `.blend1` is still the pre-v10b file).
- **Render:** the hologram is visible on frames 1–95 (`fold` reaches 1 at 96), so only those are re-rendered with `Sh20_v10c_card_render.bat`. Same settings as the v10 final (FHD, 256 samples, 60 s per frame, EXR) but 90 s render windows with 30 s cool-downs. Output `Render/sh_20_v10c/sh_20_v10c_####.exr`; in the edit these replace v10 frames 1–95, and v10 frames 96–307 stay. The first pass (with the jump) was deleted; the re-render started Nov 30, ~18:35, in a Terminal tab.

**Test renders are now EXR (user: no PNG/MP4, grades in DaVinci):** `Sh20_v10_draft_render.bat` (SH_12 safe template). 50 %, 32 samples, 20 s per frame, the .blend's EXR settings (32-bit float, DWAB, linear ACEScg). Output `Render/sh_20_v10_draft/`.

## Camera (v07, retimed v08c)

`Crane_Camera` hangs on a dolly-zoom crane rig: the camera sits ~169 m away on a ~1480 mm lens. The camera lens is driven by `pose.bones["Camera"]["lens_without_breathing"]` = distance × (lens + lens_offset) / 8.548 / root_scale, so the **subject size is set by `lens + lens_offset`**, not by the distance.

- **`lens_offset` keys (v09):** 1 and 36 = 93.02 (the lock), 88 = −11.91 (the user's final value), 240 = −11.91, then linear to 307 = −15.05. Extrapolation is CONSTANT.
- **Trap:** the user's original curve extrapolated LINEARLY after its last key. A new last key at 88 made the lens collapse to 1 mm and the frames went black, so the tail is now explicit keys.
- **Camera-data shift:** `shift_x` 0.0109, `shift_y` 0.2581 at 1 and 36, 0 at 88 (auto-clamped).
- **Rig keys:** `Root` rotation, `Crane_Arm` scale and the constant `Camera` / `Camera_Offset` keys are the user's, shifted as above. `Crane_Arm` also extrapolates linearly after its last key, as in the original.
- **If the hologram moves**, re-solve the lock. The v07 script does this numerically from the card's projected corners.

## RSG units (v07)

- **Source:** collection `RSG` linked from `04_assets/props/ORIGIN_model_DETAILED.blend`. It's heavy: ~6M verts, shared by both instances. A low-poly version for the other visible servers is planned (user).
- **Instances:** `RSG_Top` (parent: hero server instance `ORIGIN-Detailed-LINKING`) and `RSG_Bottom` (parent: `RSG_Bottom_Rail` → hero server).
- **Seating:** each RSG tray lands exactly on the hero server's own trays from `ORIGIN_model-for_interactive_Linking.blend` (`Main-Tray` z≈0.43, `Main-Tray.002` z≈1.09). That's the scene server's spacing (0.663 m). The DETAILED file's own instance is offset 0.583 m; the scene server's trays win.
- **Seating trap:** a linked object's `matrix_world` (the RSG `Main-Tray`) is only valid once an RSG instance has been evaluated. Seat by translation only, after a view-layer update.
- **Rail:** slide-out is 0.45 m toward −Y. When slid out, the server's own static bottom tray stays inside the cabinet. That's a minor visual leftover; the tray lives in the linked library.

## The dissolve (v08b, user: "very feathered and elegant", premium)

The user's lazy version was a heavily feathered top-to-bottom gradient driving transparency. The shader builds that, plus the following, all driven by `fold` (f):

1. **Power-down cue:** one soft brightness dip at the very start (f 0–0.14). The sweep band stops.
2. **The glass backing thins first** (f 0–0.45), so the diagram floats alone.
3. **A dissolve front moves top → bottom** (smootherstep over f 0.06–0.88).
   - Its edge is broken by two noise layers: large billows plus fine horizontal wisps.
   - It has a very soft feather, about 0.3 of the panel height.
4. **A pale-cyan glow rides the front** (`band`): colour mixes toward `#A9ECFC` and the emission rises ×2.6.
5. **Inside the dissolving zone the image breaks into horizontal scanline strips**, with a tiny horizontal UV shimmer (0.0012) near the front.
6. **Safety fade to zero** at f 0.93–1.0.

## Low-poly RSG in the other servers (v08)

- **How the room is built:** the other servers are the `RackUnit` collection, instanced on the vertices of `Plane` by its geometry nodes (Collection Info in ORIGINAL space; `Scale` animates the spacing, which is the room half of the fake dolly zoom). There are 19 servers, and none lands on the hero server.
- **What I added:** `RSG_LowPoly_Bottom` and `RSG_LowPoly_Top` (one shared mesh, `RSG_LowPoly`, ~720 faces) live in `RackUnit`, so they appear in every server. They're seated on the servers' own trays the same way as the hero's RSGs.
- **The mesh (v2, v08b patch):** modelled on the real unit:
  - a black support table (legs, rails, top) with a controller box under it;
  - an angled optics plate with three capped barrels on posts;
  - a vertical chamber tower with collars, a central cube with four viewports and a thin rod on top;
  - a square frame around the tower, an arm, knobs and a cable.
- **Materials:** the real RSG materials, linked from the DETAILED file: `Component`, `Accent Metal.003`, `frame.001` and `Brushed Copper`. They're dark metals, so the units are darker and less visible behind the glass. The user found the v1 boxes too visible and clearly fake.

## How the hologram is built

All in collection **HOLO**. Two custom properties on **HOLO_Emitter** drive it:

- `["holo"]` is now constant 1.
- `["fold"]` is keyed, with linear keys; the easing lives inside the shaders.
- Since v08b the `HOLO_Fold` modifier (the geometric shrink) is **disabled**: the user found the shrink cheap. The plane stays put and dissolves in the shader.

| Object / data | What it does |
|---|---|
| `HOLO_Emitter` (empty) | Projector aperture (the tail of the rays): fold target, ray source, glow position. Parented to `RSG_Bottom_Rail`, so it slides with the chamber. **Since v08c it sits on the user's empty `hologram_source`** at (−0.195, −0.351, 0.782). If the user moves that empty, re-snap the emitter and shift the plane by the same offset, then re-solve the camera lock |
| `architecture-flat` | Centre (0.023, −0.766, 1.654), moved with the emitter in v08c (+0.123, +0.034, −0.239). Material `Holo_Architecture` (v08): **readable** — the card's lines over a dark deep-teal backing (`#0F3843` × 0.22) that is mostly opaque (alpha 0.90 at the bottom → 0.75 at the top, a little thinner at the edges), so the room shows only faintly through it (user: not entirely transparent). Also: hairline cyan frame, thin inner edge glow, gentle scanlines, upward sweep band, slight flicker, fold glitch and flare. Modifier `HOLO_Fold` moves vertices toward the emitter. No shadow casting. The original material is kept as `architecture-flat` (fake user) |
| `HOLO_Rays` | Node group `HOLO_Rays`: 3 fanned sheets from a 0.20 m slit at the emitter to the card's evaluated bottom edge (so they follow the fold). Additive streak material, subtle since v08: strength 0.9 (was 2.2), haze floor 0.04 (was 0.12). Since v08b they fade over fold 0.35–0.80. Camera and glossy rays only |
| `HOLO_SourceGlow` | Billboard at the aperture: soft glow while on, flash at the end of the fold. Strength 2.0 (was 4.0). Since v08b it dims over fold 0.5–0.92 with only a faint flash (×0.4) |
| `PS_Standbild_01`, `Plane.019` | Old placeholder, hidden, not deleted |

Colours are brand colours converted to ACEScg (`brand()` in the v06 script).

## Open questions

- The timings (fold 28–64, slide 64–82, door 82–100) follow the user's "done by 100" brief, but the exact split is an agent's choice, not yet reviewed.
- The rays assume the card stays axis-aligned, facing −Y.
