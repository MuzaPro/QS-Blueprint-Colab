# 05_shots/assets: stills files

Last updated: 2026-12-03.

Blend files for stills (covers, slide backgrounds), not film shots. All link the unit cell from `04_assets/props/unit_cell_v7.blend`. Working colour space ACEScg, AgX Medium High Contrast, Cycles 256 samples, 45 s time limit, camera `Stills_cam` (300 mm), frame 312.

| File | What |
|---|---|
| `cavity_stills.blend` | Single unit cell cover (Nov 22). Renders: `08_renders/stills/cavity_cover_A/B/C*.png` |
| `cavity_multi_stills.blend` | Single-cavity looks (Nov 23). Renders: `08_renders/stills/cavity_multi/` |
| `pentet_stills*.blend` | Pentet stills (Nov 23) |
| `cover_slide_v01.blend` | Client cover slide visual (Dec 3), copy of `cavity_stills.blend`. Render: `08_renders/stills/cover_slide/cover_slide_v01.jpg` |
| `cover_slide_v02.blend` | Dimmer base. Renders: `cover_slide_v02_photon.jpg` / `_no_photon.jpg` |
| `cover_slide_v03.blend` | Current cover slide: crisp dark atom, visible inside the mode. Renders: `cover_slide_v03_photon.jpg` / `_no_photon.jpg` |

## Cover slide

**Brief (user, Dec 3):** the client used `cavity_cover_B_clean` for the cover slide of the CTO's talk ("Quantum at Scale"), desaturated and with the base relit. Match the lighting and texture of the bottom metal part (the Fabry–Pérot base, object `mirror`) and give the floor texture. **No desaturation in Blender** (done in post). **No text or logo in the blend**: it only makes visual assets for the slide. **No lens glare effects.** More adjustments will come.

**v01 (built by `cover_slide_v01_build.py`, then tuned; awaiting review):**
- The hero cell instance (`unit-cell-Linked`, x = 2.6) was made real so its mirror (`cover_mirror`) carries a local object-level material, `cover_mirror_chrome`: chrome, lathe-brushed (anisotropic 0.55), roughness 0.05–0.16 from noise, fine wave-ring bump. The other four instances stay linked.
- Floor `buttom_panel` has object-level material `cover_floor`: dark smudges (albedo 0.010–0.040), roughness 0.10–0.45, fine bump.
- Lights added, both invisible to camera, both white: `cover_floor_pool` (spot, 700 W, pools light on the floor in front of the base) and `cover_band` (8 × 0.3 area, 25 W, in front of the base). The camera looks slightly down, so the chrome's side mirrors the floor just in front of it; the pool and band are what put the soft horizontal band on the metal.
- Bokeh specks hidden; compositor `Bloom` glare node muted (the `LeftFade` stays).
- Camera, framing and the cyan rig are unchanged. The client's slide is cropped about 1.2× tighter.
- Rendered as JPG through a scratch script (not saved in the file): 100 %, 256 samples, 45 s limit, ~45 s.

**v01 verdict (user, Dec 3):** "great job", but the base mirror looked blown out by the light.

**Deliverables (user, Dec 3): two images, one with and one without the photonic mode.** Without the photon the atom still shows at the centre. In PowerPoint the user fades the mode in and out slowly so it reads as an elegant loop, so both images must come from the same file, camera and frame.

**v02 (`cover_slide_v02.blend`, copy of v01; awaiting review):** `cover_floor_pool` 700 → 150 W and `cover_band` 25 → 4 W, so the base reads as silver, not blown out. Nothing else changed. The file is saved **with** the mode visible.
- Renders: `08_renders/stills/cover_slide/cover_slide_v02_photon.jpg` and `cover_slide_v02_no_photon.jpg` (same settings as v01).
- **No-photon state:** hide `PhotonMode.004` (the mode volume) and its child `PhotonMode_Light.006` (200 W point light inside it) in render. That also removes the mode's light on the glass and base, which is right because there's no photon. The atom `Icosphere.001` stays visible as a tiny shine.

**v02 verdict (client via user, Dec 3):** loved it, but the atom must be visible while the photon glows. They accept replacing the atom with a smaller, crisp, dark sphere.

**v03 (`cover_slide_v03.blend`, built from a copy of v02 by `cover_slide_v03_build.py`; awaiting review):**
- Old atom `Icosphere.001` (low-poly, emissive, animated) hidden from render, not deleted. New `cover_atom`: smooth UV sphere, 0.028 diameter (old ~0.040), material `cover_atom_dark` (albedo 0.008, roughness 0.3). It sits at (2.6, 0, 0.976), on the camera focus point, so the f/0.1 depth of field keeps it crisp.
- **Deliberate cheat:** the mode volume in front of the atom veiled it completely. The hero mode `PhotonMode.004` now has its own copy of the volume material, `cover_photon_volume`. It clears a soft-edged tube (radius 0.015–0.025) of volume between the atom and the camera, so the atom reads as a dark dot against the glow, like the client's own cover. The tube is aimed at `Stills_cam`: if the camera or atom moves, re-run the step (A and u in the script). The other four modes keep `Photon_Volume`.
- The 200 W mode light sits 0.010 from the atom centre, inside the new sphere. The mode still renders as bright as in v02.
- Renders: `cover_slide_v03_photon.jpg` / `cover_slide_v03_no_photon.jpg`. No-photon state as in v02. Without the photon the atom is a small dark dot against the teal glow, quieter than with the photon.

**Known look issue:** the floor ends at the panel's front edge (y = −7.15), so the frame's bottom fifth is black, and the near floor reads as a slightly grey strip.
