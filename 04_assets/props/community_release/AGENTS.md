# Community release: notes for agents

Last updated: 2026-11-30. Free CC0 versions of two of the film's props, for Blendswap and BlenderKit.

## What it is (user, Nov 30)

- **Purpose:** first and foremost, help people get the models they need. Secondary: inspire people to move towards visual science communication (explainer videos about quantum computing), and perhaps invite collaborations.
- **Credit:** credit Muza Science and invite people to visit muzascience.com, **without plugging the studio awkwardly**. We do it through the asset's author/copyright metadata, one credit line, and a short "About Muza Science" at the end of each README. No logos or watermarks on models or renders.
- About the studio (user's words, used for the README "About"): peer-to-peer academic communication; transforming how peers engage with publications; conference presentations with interactive demonstrations; grant applications with visual narratives; lasting resources for research groups.
- **Licence: CC0** (user's choice). It works on both BlenderKit (free tier: CC0 or Royalty Free) and Blendswap.
- **The superconducting chandelier was modelled by the user.** Its old gold material `Gold.Steel` used packed `Steel_brushed_*` textures taken from a third-party ASUS motherboard model (licence unknown). The user chose to **replace them with a procedural material** (`SCQC_Gold_Plating`). Never ship those textures.
- **Neutral-atom machine:** keep the fictional **Generic Quantum** ψ logo (user). Ship as toggles: the cable-mess variant, the lasers and atom array, and the door-open animation.

## Files

| File | What |
|---|---|
| `build_community_release.py` | Builds both release .blend files from the production sources (`-- scqc` / `-- naqc`). Sources are only read. Re-running rebuilds the release files from scratch, so **hand edits to the release .blend files would be lost**: if the user edits them, patch instead |
| `render_showcase.py` | Showcase stills. `preview` = Workbench framing check in `renders/_preview/` (delete it before release); `final` = Cycles GPU, 60 s cap per still, 30 s cool-down between stills. Never saves. Order: render `final`, then rebuild so the thumbnail becomes the asset preview |
| `render_all_showcase.ps1` | Runs `final` for both assets in a row (30 s pause between them) |
| `<Asset>/<Asset>.blend` | The release file (compressed, everything packed) |
| `<Asset>/blender_assets.cats.txt` | Asset catalogue "Quantum Computing" (UUID `6f1d3c52-8b0e-4f7a-9a51-2f3c4b7d9e10`) |
| `<Asset>/README.md`, `LICENSE.txt` | Upload description and CC0 text |
| `<Asset>/renders/` | Showcase JPEGs (1920×1080) and a 1024² PNG thumbnail, which is also the Asset Browser preview |

## Sources

| Release | Built from |
|---|---|
| Superconducting_Quantum_Computer | Collection `Quantum_Comp` in `04_assets/props/Generic Superconducting Quantum Computer.blend` + collection `chandelier-holder` in `04_assets/props/ai_models/chandelier-holder.blend` |
| Neutral_Atom_Quantum_Computer | Collection `NAQC` in `05_shots/SH_1/sh_01_04quantum_computers_room-AI-assisted.blend` (the user's polished SH_1 version) |

## Conventions

- Real-world metres, floor at z = 0, origin at the floor centre on a root empty (`SCQC_root`, `NAQC_root`), front faces −Y.
- One root collection per file is marked as an asset, with author "Muza Science", licence, copyright line (with muzascience.com), description, tags and catalogue.
- Objects, mesh/curve data and materials carry the prefix `SCQC_` / `NAQC_`. Shared mesh data is named without the number suffix.
- `Showcase (not part of asset)` holds the cyclorama, lights, world and cameras, beside the asset collection, never inside it.
- No linked libraries, no add-on node groups; all images packed.
- Viewport is lighter than render: subdivision one level below render, curves at half resolution in the viewport (`render_resolution_u` keeps the film's value). Renders are identical to the film's levels.
- Scene: Cycles, 256 samples, adaptive 0.01, denoise, AgX Medium High Contrast, Linear Rec.709 working space.

## Decisions made while building

- **Relative turn kept:** in SH_1 the holder instance is rotated −0.2371 rad against the chandelier. The release keeps the frame square to the axes and turns the chandelier +0.2371 rad.
- **Optional vacuum can (new, hidden):** a simple outer can (r 0.78 m, aluminium) for the closed, running look. Real fridges run sealed; the open chandelier is the photogenic view.
- **Semantic names** for the chandelier parts were chosen from shapes and positions *(inferred)*: e.g. `Computer Base` → `SCQC_Chandelier_Plates`, `Cylinder.001` → `SCQC_Twisted_Pair_Wiring`, `Metal column` → `SCQC_Coax_Lines`, `Cube.003` → `SCQC_QPU_Package`, `Loop*/Spiral*` → `SCQC_Coax_Loop_01..15` (top to bottom). Holder parts from the comments in `build_chandelier_holder.py`. Full maps are at the top of the build script.
- **Door animation:** the SH_1 action (frames 4–172) is shifted to start at frame 1 (1–166), renamed `NAQC_Door_R_Slide_Open`, with a fake user. `NAQC_DiveTarget` (an SH_1 camera helper) is dropped; `NAQC_Atoms` becomes `NAQC_Focus_Target_Atoms`.
- **Mesh-only bounding boxes** for camera framing: evaluated curve bounding boxes include loose control points and overstate the size (NAQC curves reported up to 4.2 m tall).

## Traps

- Appended objects report an identity `matrix_world` until `view_layer.update()`. The build calls it before reading transforms.
- Appended collections must be linked to the scene before `orphans_purge`, or they're deleted.
- C: had only ~14 GB free on Nov 30; keep release files compressed and renders as JPEG.

## Status and change log

- 2026-11-30: folder created. Both .blend files built and verified by appending into a fresh factory scene (one asset each, 43 / 38 objects, all prefixed, no showcase leakage, no missing or unpacked images, 256 px preview, door action present; no libraries in the files). Workbench framing checks, then final Cycles stills (about 10 s of sampling each on the RTX 3080; 8 per asset). The clay still is plain clay: a wireframe overlay turned solid black at 1.8–5 M triangles and showed the backdrop edges. Sizes: SCQC 10.3 MB, NAQC 2.6 MB. Not uploaded anywhere yet: uploading is the user's step (BlenderKit through its add-on; Blendswap through its web form, usually as a .zip of the asset folder).
