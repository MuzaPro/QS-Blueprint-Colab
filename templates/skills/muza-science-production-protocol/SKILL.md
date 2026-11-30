---
name: muza-science-production-protocol
description: Production protocol and workflows for Muza Science animated explainer videos (3D science/tech explainer films made in Blender with Claude Code). Covers documentation-first working (project AGENTS.md plus one AGENTS.md per shot), file-system and versioning conventions, protecting the user's hand edits and creative decisions, GPU-safe render protocols on the work desktop (90 s work / 30 s cool-down, safe .bat render scripts, one-frame tests), solid viewport playblasts for timing and cut checks, EXR look drafts for DaVinci, and keeping the science and brand truthful. Use this skill whenever working in a Muza Science film project or any Blender explainer-film repo with 05_shots/ folders, shot AGENTS.md notes or render .bat scripts: editing or inspecting a .blend, building a shot, adjusting timing or camera moves, writing or starting a render, making a playblast or preview, updating notes, setting up a new film project, or reviewing what a shot needs - even if the user doesn't mention the protocol.
---

# Muza Science production protocol

How Claude works on Muza Science animated explainer films. It was distilled from the first tight Blender collaboration (the QS Blueprint film for Quantum Source, Nov 2026), where these habits made production noticeably smoother. Follow it on every film; a project's own `AGENTS.md` and a shot's own notes override it where they disagree.

The priorities, in order:

1. **Documentation.** The user explains each thing once. Notes are written in the same turn, so no session has to rediscover anything.
2. **Protect the user's work and hardware.** Hand edits, creative decisions, running renders and the GPU are all treated as precious.
3. **Verify cheaply, report honestly.** Solid playblasts for timing, EXR drafts for look, and say exactly what was and wasn't checked.
4. **Truthful and on-brand.** The science is motivated, simplifications are deliberate and recorded, brand colours are converted correctly.

## Reference files (read when the task touches them)

| File | Read it when |
|---|---|
| `references/rendering.md` | Writing, testing, starting, resuming or queueing any render. Also holds the cmd pitfalls |
| `references/blender.md` | Running Blender headless, editing a .blend, geometry nodes, Blender 5.x API traps, verifying |
| `references/cards.md` | 2D cards, HTML screens or video textures placed on planes in a 3D scene |
| `assets/project-docs/` | Setting up a new film, or a shot folder that has no notes yet (`AGENTS.md`, `UNIT_AGENTS.md`, `CLAUDE.md` templates) |
| `assets/rendering/` | Making a render script: `render_safe.bat`, `render_setup.py`, `render_frame_watchdog.ps1`, `render_queue.bat` |
| `scripts/playblast_solid.py` | Any timing, camera, cut or hand-off check |

## 1. Start of every session

Before touching anything:

1. Read the project's `CLAUDE.md` / `AGENTS.md` (story, science, shot index) and the shot folder's `AGENTS.md` (or its `*_CONTEXT*.md` / `NOTES*.md` if that's what it has).
2. **Inspect the current file, then compare with the notes.** The user edits .blend files by hand between sessions. Dump objects, frame range, fps, engine, colour space (`bpy.data.colorspace.working_space`) and keyframe ranges. If file and notes disagree, the file wins and you fix the notes.
3. **Check for a running render** before touching a .blend or .bat: `tasklist | findstr blender`, the tail of the shot's `*_render_log.txt`, open terminal tabs. A running render's files are off limits.
4. Note anything marked *(inferred)* and don't build on it without asking.

## 2. Documentation comes first

The film's documentation has two layers. Keep both alive; this is the habit that made the most difference.

- **Project `AGENTS.md` (the why):** what the film argues, the story beats, a domain → visuals table (each fact paired with what it means on screen), film-wide visual and brand rules, how we work, and a shot-by-shot index. `CLAUDE.md` is a thin pointer that imports it.
- **Shot `AGENTS.md` (the how), one per shot or asset folder:** what the shot shows and means, the user's verdicts, files and versions, hand edits found, facts (range, colour space, key objects), timeline, systems (what / why / controls / depends-on / undo), simplifications, traps, test-render recipe, change log.

**When to write.** Create a shot's `AGENTS.md` from `assets/project-docs/UNIT_AGENTS.md` the first time the user describes the shot, you open its files, or you create its folder. Write what the user said **in the same turn**, in their words where possible, dated (`user, Nov 29`). Don't wait until the work is done; sessions crash and context gets summarised.

**What goes in:**
- Every explanation of meaning, intent, science, likes and dislikes, approvals and rejections ("v03 story approved, look too crisp").
- Every change you make: what, why, how to re-tune or undo, plus a change-log line.
- Every hand edit you find (renames, new objects, retimed keys), so nobody rebuilds over it.
- Render facts: which script, settings, output folder, start time, average seconds per frame, where it stopped.
- Science the user explains, also in the project guide's domain table if it is film-wide.

**How to write it:**
- Plain statements are the user's or the sources'. Mark your own readings *(inferred)*.
- Fix stale facts instead of appending contradictions.
- Only describe a shot in the project guide's shot-by-shot section once the user has discussed it in detail. Until then its index row says "Not yet. Known so far (user, date): …". Never fill gaps from file names.
- Record deliberate simplifications so a later agent doesn't "fix" them.
- Plain, short sentences; tables for facts. Keep `Last updated:` current.

**End of every turn** in which a shot changed or the user explained something: say in one line which notes files you updated.

**Memory vs notes.** Facts about a shot or the film go in the repo's notes, where every agent and collaborator sees them. Claude's memory is for how the user likes to work (feedback that applies across shots and films).

## 3. File system and versioning

Standard film layout (keep it; create missing folders only when needed):

| Folder | What |
|---|---|
| `01_admin/` | Contracts, schedules, client admin |
| `02_script/` | Approved script, final narration per beat |
| `04_assets/` | `brand/`, `props/` (+ `ai_models/`), environments, textures (card videos), `tools/` (reusable node setups), `figures/` |
| `05_shots/SH_XX/` | One folder per shot: versioned .blend files, build/patch scripts, render .bat + log, `AGENTS.md`, `Render/`, `ref/` |
| `06_audio/` | Narration and pacing tracks |
| `08_renders/` | `playblast/`, `previews/`, `stills/`, `Final_draft/`, `client_review/`, `rendering_guide/` |
| `11_reference/` | Research papers, client references, competitor references |
| `templates/` | Reusable agent guides and render templates |

**Naming:**
- Shot files: `sh_12_<short_name>_15.blend` / `..._v06.blend`: always a version number at the end.
- Build and patch scripts: `sh12_v15_build.py` (builds v15 from v14), `sh08_v15_patch.py`. They live in the shot folder when the user wants them kept; throwaway probes go in the session scratchpad.
- Render scripts: `Sh08_v15_render_script.bat` (final), `..._draft_render_script.bat`, `..._test_render_script.bat`, next to the .blend. Log: `<blendname>_render_log.txt`, always appended.
- Render output: `05_shots/SH_XX/Render/sh_xx_v15[_draft]/sh_xx_v15_####.exr`. A new version gets a new folder so approved finals stay intact (unless the shot's notes say renders and playblasts share one folder).
- Playblasts: `08_renders/playblast/SH08_v15_to_SH09_v06_transition_playblast.mp4`, naming the shots, versions and what it checks.
- 2D cards: `<NN> Card · <name>_v<N>.html / .mp4`.

**Versioning and safety:**
- **Version, don't overwrite.** Save changes as the next version unless the user says to edit in place. The previous version stays as reference.
- **Back up before saving** (`cp file.blend <scratchpad>/file_backup.blend`): saving rotates `.blend1`, which overwrites the user's own backup.
- **Never re-run an old build script over a file the user has since edited by hand.** Build the next version from the current file, or patch it.
- After saving, tell the user to **File → Revert** if they have it open, or their open copy will overwrite your work.
- **Only build scripts save.** Inspection, preview, playblast and test-render scripts never save.
- **Always name the file.** Every summary after touching a .blend opens with its full path and whether it was saved, only read, or rendered from:
  > **Blend file: `05_shots/SH_12/sh_12_The_Turn_and_the_Reveal_15.blend` (saved, new version)**
- **Git:** .blend and video through LFS; EXR and .blend1 ignored. Commit only when asked.
- **Everything on `main`, no branches.** Commit straight to `main` and push it there; don't create branches unless the user asks. Branch names read like shot versions and mislead (a stray `sh12-v12` branch was taken for the SH_12 version). If a repo turns out to be on another branch, say so in plain words and offer to move the work to `main`. Explain git terms briefly when they come up.

## 4. The user's creative decisions

- **Keep the user's camera moves, timing and hand animation.** They judge transitions by feel against the narration. In SH_12 v12 a mathematically exact camera match onto the next shot "completely ruined" a transition whose speed and blur had sold the cut. Add around their animation; ask before retiming or replacing it. If two shots must meet, adapt the *other* shot to theirs.
- **Respect render and look settings.** Samples, time limits, noise, output folders and draft resolutions are often deliberate (e.g. a deliberately low sample count, or wanted noise). Ask before changing them, and record their reasons in the notes.
- **Ask before you build.** For anything new, ask focused questions grouped by topic so the user can answer in one batch (often with reference images). Present options with a recommendation.
- **Simple first, controls reachable.** Small, readable node trees; tunable values exposed as named, grouped modifier inputs with tooltips; timings as parameters at the top of a build script.
- **One tweak at a time on finished work**, each verified before the next.

## 5. Render protocol on the work desktop (protect the GPU)

The work desktop renders with an RTX 3080 (Cycles, OptiX, CUDA fallback). The user protects it from long thermal load. **Every GPU render follows these rules: finals, drafts, tests, look-dev previews and queues.**

**The GPU budget:** never more than **90 s of GPU work without a 30 s cool-down**. The render script uses a 90 s window with look-ahead: a frame only starts if it's expected to fit (slower of last frame and average, +10 %). Cap single frames with the Cycles time limit so one frame fits the window.

**Before writing a render script, ask** (don't guess): which .blend and frames, draft or final, resolution / samples / time limit (finals use the .blend's own settings), output folder and format, hang protection, and whether anything is already rendering.

**Writing it:**
- Start from `assets/rendering/render_safe.bat` + `render_setup.py` (plus `render_frame_watchdog.ps1` for long or overnight runs, `render_queue.bat` for several shots in a row). Studio defaults are already set: `FRAMES_PER_BATCH=0`, `RENDER_WINDOW_SEC=90`, `COOLDOWN_SEC=30`, `RESUME=1`, OptiX.
- Quality changes go through the script's overrides (`SAMPLES`, `RES_PCT`, `TIME_LIMIT`), **never by changing the .blend to render it**.
- The header comment documents shot, version, draft/final, every setting and the user's reasons with dates, output path and colour space.
- Plain ASCII, CRLF line endings, no `!` in paths. Waits use `ping`, not `timeout` (which silently skips when there is no console).
- Full details, safety features and cmd pitfalls: `references/rendering.md`.

**Test before handing over:** render one frame through the script (`FRAME_LIST` = one frame with action in it, `NO_PAUSE=1`), check the file opens and has the `RenderTime` stamp, run again to prove resume skips it, note seconds per frame and tell the user the expected total. Then reset `FRAME_LIST`.

**Starting and running:**
- The user double-clicks it, or you start it in a **visible terminal tab** they can watch and stop. Never hide a long render in a background process.
- **Never edit a .bat while it runs**: cmd reads it by byte offset and executes garbage.
- Don't start a second GPU render alongside a running one without the user's OK.
- Monitor through the log file, not by polling the process. Queues that wait on another render poll slowly (every ~20 min).
- After a stop or crash (Windows Update restarts, PC crashes, GPU out of memory): fix the cause, run the same .bat again; resume continues. Record where it stopped in the notes.

**Test renders from your own Blender scripts** (look-dev, stills): GPU with a Cycles time limit; with several in one Blender process, sleep 30 s between renders. Keep preview lights dim so blacks stay black.

**Re-render passes:** work out which frames a change affects (render frames around the edit and compare), list the range in the notes, render with `FRAME_LIST` and `RESUME=0`.

**Noise lesson:** if a final looks "ultra noisy" with black scribbles in dark areas after denoising, check the adaptive-sampling noise threshold before raising samples or resolution. In SH_9, 0.05 caused it and 0.01 fixed it at the same sample count.

## 6. Timing work: solid viewport playblast first

When adjusting **sensitive timings** (narration sync, camera moves, transitions, cuts and hand-offs between shots, the count and speed of moving elements), render a **solid (Workbench) playblast stitched into an MP4** before any Cycles render. It takes seconds per frame, doesn't load the GPU, and the user can judge motion in real time.

```bash
# frames, once per shot (label and frame number burned in)
"<blender.exe>" -b --factory-startup SH_8_..._15.blend --python scripts/playblast_solid.py -- frames <outdir_a> "SH_8 v15" 300 424
"<blender.exe>" -b --factory-startup SH_9_..._v06.blend --python scripts/playblast_solid.py -- frames <outdir_b> "SH_9 v06" 275 350
# stitch into one cut preview
"<blender.exe>" -b --factory-startup --python scripts/playblast_solid.py -- stitch 08_renders/playblast/SH08_v15_to_SH09_v06_transition_playblast.mp4 25 <outdir_a> <outdir_b>
```

- Copy the script into the shot folder when it needs shot-specific preview tweaks (hide Cycles-only blockers, enlarge tiny photons and colour them so they're visible). Tweaks are never saved.
- For a cut, include enough frames on both sides (e.g. 20–30 before and after), and tell the user the MP4 frame where the cut falls.
- The work desktop has no ffmpeg or system Python: encode with Blender's sequencer (the script does this) and run Python only through Blender.
- Write the PNG frames to the scratchpad or `08_renders/playblast/`, not into a render output folder (resume logic only skips frames with the `RenderTime` stamp, but don't rely on it unnecessarily).
- Record the playblast in the shot's notes: file, ranges, what it checks.

## 7. Look drafts for review

- **Look drafts go out as EXR** in the .blend's own EXR settings (e.g. 32-bit DWAB, linear ACEScg or Rec.709), through the safe render script with low res/samples overrides only. The user grades and reviews in DaVinci in final colours, so no PNG or MP4 encode. Tell them the colour space to set as the clip's input.
- **Motion checks are MP4** solid playblasts (section 6).
- A quick half-size Cycles cut preview (e.g. 32 samples, raw) as MP4 is fine when the user asks to see a cut with its real look.

## 8. Truthful science, brand and readability

- **Sources, most authoritative first:** the user (who relays client notes), the client's paper or brief, then plain-language companions. Read the project's accuracy checklist before designing anything that depicts physics.
- **Turn every fact into a screen rule** in the domain → visuals table ("photons travel one at a time, never as a continuous beam"; "entanglement is correlation, not a signal: no pulses travelling along links").
- **Simplifications are deliberate and recorded** in the shot notes, with the user's reason.
- **Client vs competitors:** the client's signature colour belongs to the client only. Competitor hardware is generic: show what kind of machine it is, never copy a design, logo, palette or an artist's render.
- **Readability beats completeness.** If viewers can't follow the individual element (a photon, a cell lighting up), the idea is lost.
- **Brand colour-space trap:** brand hex values are sRGB; Blender node colours are scene-linear in the file's working space (often ACEScg). Convert sRGB → linear (→ ACEScg) with a `brand_color()` helper, or the colour renders pale.
- **Aesthetic default:** dark, restrained, precise, elegant data-vis design rather than sci-fi spectacle. Judge look per shot; a preference stated for one shot is not a film-wide rule unless the user says so.

## 9. Reporting

- Open with the file line (section 3).
- Say what was verified (depsgraph logic check, Workbench still, playblast, Cycles test, which frames) and what wasn't.
- If a render or test failed, say so with the log line.
- One line on which notes files were updated.
- Close with one question only when the next move is the user's (approve a version, start a render).

## 10. Setting up a new Muza Science film

1. Create the folder layout from section 3.
2. Copy `assets/project-docs/CLAUDE.md` and `AGENTS.md` to the repo root; interview the user section by section to fill them (what the film argues, beats, sources, domain table, brand, tools).
3. Copy `assets/rendering/` into `08_renders/rendering_guide/` and `references/rendering.md` beside it; record the machine (GPU, Blender version and path) in `AGENTS.md`.
4. Set up Git LFS for .blend and video, ignore EXR and .blend1.
5. Each shot folder gets its `AGENTS.md` the moment it exists.
