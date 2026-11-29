# Agent guide templates

Extracted from the QS Blueprint film (Nov 2026). Copy this folder's files into a new project:

| File | Goes to | Purpose |
|---|---|---|
| `CLAUDE.md` | project root | Thin pointer that imports `AGENTS.md`, so any agent tool reads the same guide |
| `AGENTS.md` | project root | The **why**: purpose, story, domain knowledge, project-wide rules, how we work, unit-by-unit index |
| `UNIT_AGENTS.md` | each unit folder, renamed `AGENTS.md` | The **how**: files, hand edits, systems, traps, test recipe, change log |
| `BLENDER_MODULE.md` | merge into `AGENTS.md` or keep as a linked guide (e.g. in the props folder) | Optional: headless Blender workflow, safety, verification, asset catalogue, pattern library, API traps |
| `CARDS_MODULE.md` | linked from `AGENTS.md` (e.g. in the props folder) | Optional: 2D cards and screens as planes in 3D: black background, value as alpha, authoring and export, video textures, overlays, reveals |
| `rendering/RENDERING_GUIDE.md` | e.g. `08_renders/rendering_guide/`, linked from `AGENTS.md` | How agents write, test, start and monitor safe renders |
| `rendering/render_safe.bat` | next to each .blend, renamed `<UNIT>_v<N>_render_script.bat` | The render script: GPU cool-downs, resume with playblast detection, frame lists, render-only quality overrides, stop on failure, live ETA, log |
| `rendering/render_setup.py` | next to each render script | Runs in Blender per frame: GPU device with fallback, overwrite and stamp on, overrides. Never saves |
| `rendering/render_frame_watchdog.ps1` | next to each render script (when `WATCHDOG=1`) | Watches each frame: kills and retries hung Blender, checks the file was written, stops Windows throttling, cleans temp files |
| `rendering/render_queue.bat` | the units' parent folder | Runs several units' render scripts in a row (overnight), with retries and its own log |

## The ideas that made the difference

1. **Two layers, explain once.** One project guide for meaning, and an `AGENTS.md` in every shot or asset folder holding everything the user said about it. The agent creates it the first time the user describes the unit or it touches the folder's files, and writes things down in the same turn, so nothing has to be repeated in a later session. Agents read both before touching anything.
2. **Mark guesses.** *(inferred)* on anything the user hasn't confirmed; sources ranked, the user first.
3. **Describe a unit only after discussing it.** No filling gaps from file names.
4. **Domain → visuals table.** Every fact paired with what it means on screen, so accuracy becomes concrete rules.
5. **Simplifications are recorded,** so later agents don't "fix" deliberate choices.
6. **Hand edits are sacred.** Inspect before trusting notes; never rebuild over the user's work; version instead of overwriting.
7. **Notes are kept current** after every change, with a change log.

Fill in the placeholders together with Claude in the first session of a new project: ask it to interview you section by section.
