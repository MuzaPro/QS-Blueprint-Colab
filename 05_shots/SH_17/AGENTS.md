# SH_17: wafer break and the tween to SH_18 (technical notes)

Last updated: 2026-11-28. Story and science live in the root [AGENTS.md](../../AGENTS.md).

## What the user has said (Nov 28)

- **SH_17** shows a wafer breaking apart into rectangular chips.
- **The tween** (`sh_17_QS_Tile_Break_Shot_*.blend`, render folder `Render/sh_17B_breaking_bit/`) connects SH_17 to SH_18: chips fly, and one of them breaks apart further.
- The tween's lighting must **match SH_17**: dramatic back lighting that helps us focus on the piece that breaks off.

## Files

| File | What |
|---|---|
| `sh_17_architecture_intro_10.blend` | SH_17 main shot, frames 113–213, camera `Crane_Camera` (70 mm, DoF). Output `Render/sh_17_wafer/` |
| `sh_17_QS_Tile_Break_Shot_03.blend` | Tween v03 (user's), frames 1–91, camera `Dolly_Camera` (85 mm), dolly along +X looking +Y |
| `sh_17_QS_Tile_Break_Shot_04.blend` | Tween v04: v03 plus SH_17's back-lighting rig (built by `sh17b_v04_lighting.py`) |
| `sh17b_v04_lighting.py` | Builds v04 from v03. **Don't re-run it over a hand-edited v04** |
| `sh_17_QS_Tile_Break_Shot_05.blend` | Tween v05: v04 plus SH_17's chip material and an overhead reflection card (built by `sh17b_v05_reflections.py`) |
| `sh17b_v05_reflections.py` | Builds v05 from v04. **Don't re-run it over a hand-edited v05** |

Both files: Cycles, 128 samples, ACEScg working space, Standard view transform, motion blur 0.5, EXR output.

## How SH_17 is lit

- `Area.003`: blue area light (colour 0.242/0.369/0.914, 563.6 W), behind the action.
- `Plane.002`: a 51-unit **translucent card** with the same rotation as `Area.003`, between it and the camera. The camera sees the card glowing from behind: that's the grey-to-blue gradient background. Its material is camera-visible translucent, transparent to other rays (Light Path mixes).
- `Point`: white, 2363.7 W, radius 1.27, further back; brightens the card's upper-left.
- World strength 0. `Area`/`Area.001` sit under the wafer facing down and contribute almost nothing.

## Tween v04 lighting

**Why v03 looked unlit:** its lights (`Fill_Top`, `Key_Area`, `Rim_Cyan`) sit near the origin, while the chips fly at x ≈ 5–13. They are kept in the hidden collection `OLD_v03_lights`.

Collection `SH17_Backlight_Rig`:

| Object | What |
|---|---|
| `BG_Backlit_Card`, `Back_Blue_Area`, `Back_White_Point` | SH_17's `Plane.002`, `Area.003` and `Point`, appended unchanged (same material and energies). Placed relative to the tween camera at frame 46 exactly as they sit relative to SH_17's camera at frame 213 (rotation 212.5° about Z, then translation) |
| `Hero_Glint_Area` | 1.2 × 0.4 area, 150 W, cool white. Follows `Strip_HERO` (Copy Location, offset (0, 0.6, 2.4)) and tracks it. The hero's face tilts toward camera, so the mirror direction points up: the light sits above and slightly behind, and the face flashes as it turns |
| `Hero_Rim_Spot` | Spot, 800 W, 14°, light blue. Follows the hero, offset (0.3, 2.5, 0.35): low behind it, rims its edges against the card |
| `Chips_Top_Fill` | 10 × 3 area, 250 W, static above the chip stream (9, 0.6, 4). Lets the other chips read teal like SH_17's, but stay below the hero |

- **Light linking:** the two hero lights illuminate only `Strip_HERO` (receiver collection `LL_Hero_Only`, not linked to the scene). That's what keeps the focus on the piece that breaks off.
- World strength set to 0, matching SH_17 (v03 was colour (0.004, 0.006, 0.009), strength 1).
- Tuning knobs at the top of the script: `HERO_GLINT_W`, `HERO_RIM_W`, `CHIPS_FILL_W`.

## Tween v05: making the pieces read as silicon

User (Nov 28): v04's hero looked good, but the other pieces didn't look like silicon chips; they needed something to reflect.

- **SH_17 solves it mostly with a material.** Its broken-off chips get `QS_Kunde_01.001`, set by the `QS_Wafer_Breakout.001` node tree (with `Innen` and `Side` on cut and side faces). It's an iridescent metallic shader with thin film, faceted normals and Fresnel glossy. SH_17's low camera also makes the chips mirror the glowing backlit card. The tween's `QS_Stack_Piece` used the plain dielectric `QS_Kunde_01`.
- v05 appends that material as **`QS_Chip_SH17`** and sets it in `QS_Stack_Piece`. **The hero keeps the old material** through its own copy of the node tree, `QS_Stack_Piece_HERO`, because the user liked its look.
- **`Refl_Card_Top`** (in `SH17_Backlight_Rig`): a 16 × 7 emissive card at (9.5, 1.2, 3.6), tipped 12°. It has soft wave bands, is brighter toward the back, and uses strength `REFL_STRENGTH` = 3. It's visible only in reflections (camera, diffuse and shadow rays off) and light-linked to the non-hero pieces (`LL_Non_Hero`). The tween camera looks down on the chips, so their faces mirror upward; this card gives them something to reflect.
- Chips seen from underneath, face-on to the camera, stay dark: their reflection points behind the camera. They read as silhouettes against the backlight. A dim lower card was tried and made no difference.

**The hero** is `Strip_HERO` (parent `Pivot_Strip_HERO`), a thin sliver 0.16 × 0.01. The camera keeps it near frame centre until about frame 70; it exits right by frame 91.

## Open points

- **Final render (user, Nov 28):** `Sh17B_v05_render_script.bat`, a copy of SH_20's safe-render script with only the settings changed. FHD 100 %, 256 samples, max 60 s per frame, a 45 s break after every 2 frames, resume on. EXR from the .blend's settings (32-bit float, DWAB, linear ACEScg). The script's `-o` sends output to `Render/sh_17B_v05/sh_17B_v05_####.exr`, overriding the .blend's own path (`Render/sh_17B_breaking_bit/`), so v03's frames stay. Log: `sh_17_QS_Tile_Break_Shot_05_render_log.txt`. Runs first in `05_shots/overnight_render_nov29.bat`, then SH_8 v12. **Done Nov 29, 00:13–01:02:** 91/91 frames, no errors, about 10 s per frame (15.5 min of pure render time).
- Matched against SH_17's frame 213 with half-res test renders only. v05 not yet reviewed by the user.

## Change log

- **v05 (Nov 28):** SH_17's chip material on the non-hero pieces; overhead reflection card.
- **v04 (Nov 28):** SH_17's back-lighting rig brought into the tween, plus hero glint/rim lights (light-linked to the hero) and a dim chip fill.
