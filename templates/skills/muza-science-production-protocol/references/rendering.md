# Rendering guide for agents

> Muza Science studio rule: every GPU render on the work desktop (finals, drafts, tests, queues) keeps GPU work to 90 s max, then a 30 s cool-down. The `render_safe.bat` in `assets/rendering/` already defaults to this, with a look-ahead so a frame only starts if it fits the window.

How to write, test and start a safe render for a unit (shot, asset, sequence). Built from the QS Blueprint film's render scripts (Blender, Cycles, Windows, Nov 2026). A unit's own notes override this guide.

## The files

Copy them next to the .blend you're rendering:

| File | What it does |
|---|---|
| `render_safe.bat` | The render script. Renders one frame per Blender process, rests the GPU between batches, resumes, re-renders frame lists, applies quality overrides without touching the .blend, stops on any failure, logs everything |
| `render_setup.py` | Runs inside Blender before each frame: picks the GPU, forces overwrite and the render-time stamp, applies the overrides. Never saves |
| `render_frame_watchdog.ps1` | Optional (`WATCHDOG=1`): watches each frame, kills and retries Blender if it hangs, checks the file really was written, stops Windows throttling the render, cleans up temp tile buffers |
| `render_queue.bat` | Optional, goes in the units' parent folder: runs several units' render scripts one after the other (an overnight run), with retries and its own log |

## Before writing a render script, ask

Don't guess these. Defaults apply only if the user doesn't say otherwise.

| Question | Default |
|---|---|
| Which .blend, which frames? | Required |
| Draft or final? | Required |
| Resolution, samples, time limit per frame? | The .blend's own settings for a final; for a draft, ask (e.g. 50 %, 32 samples, 20 s) |
| Output folder and format? | The .blend's own output path and format. Drafts in the format the user reviews in (e.g. EXR for DaVinci), not PNG/MP4 unless asked |
| Cool-down cadence? | **Studio rule on the work desktop: never more than 90 s of GPU work, then a 30 s rest** (`FRAMES_PER_BATCH=0`, `RENDER_WINDOW_SEC=90`, `COOLDOWN_SEC=30`, look-ahead on; the template defaults). Set `TIME_LIMIT` so one frame fits the window. Only loosen it if the user says so for that render |
| Hang protection? | `WATCHDOG=1` for long or overnight renders, or any file that has hung before |
| Is something already rendering? | Check before starting (see below) |

## Rules

- **Never change the .blend to render it.** Quality and device changes go through the overrides (`SAMPLES`, `RES_PCT`, `TIME_LIMIT`, `DEVICE`), which apply to that render only. If the user asks you to change the file's own settings, do it in place, record it in the unit's notes, and check whether a build script would undo it.
- **Respect the user's settings.** Samples, limits, cool-downs and output folders are often deliberate. Ask before changing them; if the user changes them mid-render, record that in the script header and the notes.
- **Check for a running render first:** `tasklist | findstr blender`, the last lines of the unit's `*_render_log.txt`, the terminal tabs. Don't touch a running render's .blend or .bat, and don't start a second GPU render without the user's OK.
- **Never edit a .bat while it runs.** cmd reads the file as it goes; an edit mid-run makes it execute garbage.
- **Plain ASCII, CRLF line endings, no `!` in paths.** Convert with `unix2dos` after writing. Typographic quotes or dashes break cmd.
- **The header comment is documentation:** unit, version, draft/final, the settings and why (with the user's decisions and dates), output path and colour space.
- **Name files predictably:** `<UNIT>_v<N>_render_script.bat` (final) and `<UNIT>_v<N>_draft_render.bat` (draft), next to the .blend. Output in `Render/<name>_v<N>[_draft]/`. The log is `<blendname>_render_log.txt`, always appended.
- **Update the unit's notes:** which script, which settings, where the output goes, when it started, average time per frame.

## Safety features, and why each exists

Each one came from a real failure. Keep them all.

| Feature | Protects against |
|---|---|
| One Blender process per frame | A crash or memory leak costs one frame, not the run |
| GPU rests (by frame count or by time) | Overheating during long renders |
| `RESUME=1` | Restarting from scratch after a stop, crash or reboot |
| Resume checks the "RenderTime" stamp, not just the file | Viewport playblasts at the same path being taken for finished frames |
| Output check after every frame (exists + stamp; watchdog: written this attempt) | Blender exiting with code 0 without writing anything (GPU out of memory) |
| Stop on the first failure, with a box error and a log line | Silently skipped frames and a "finished" render full of holes |
| `FRAME_LIST` | Re-rendering only the frames a change affected |
| Overrides via `render_setup.py` | Draft settings leaking into the saved .blend |
| Device chosen every frame, with fallback | `--factory-startup` or preferences silently rendering on the CPU |
| Overwrite forced on, placeholders off | Frames skipped because an old file exists |
| GPU denoising | CPU-bound denoising slowing to a crawl when Windows throttles background apps |
| Watchdog timeout, kill, cleanup, retry | Blender freezing while loading or finishing a frame |
| Watchdog: high priority, power throttling off | Windows moving the render onto efficiency cores when another app is in front |
| `FACTORY_STARTUP=1` (optional) | User add-ons hanging background renders. It disables Python auto-run, so test a frame if the file uses Python drivers |
| Pre-flight checks | Wrong paths discovered an hour into the night |
| Live avg sec/frame, ETA, window title | The user not knowing how long it will take or whether it's stuck |
| `NO_PAUSE` | Queue runs stopping at a "press any key" prompt |

## Test before handing over

1. Run one frame: set `FRAME_LIST` to a single frame with action in it, then `set NO_PAUSE=1` and run the .bat.
2. Check the output path and file name, that the file opens, and that it contains `RenderTime` (`findstr /m RenderTime <file>`).
3. Run it again: the frame must be skipped. That proves resume works.
4. Note the time per frame; set `FRAME_TIMEOUT_SEC` to 3–5× that if the watchdog is on, and tell the user the expected total.
5. Clear `FRAME_LIST` back to empty and delete the test frame if the user wants a clean folder.

## Starting and monitoring

- Let the user double-click it, or start it in a visible terminal tab so they can watch and stop it. Never hide a long render in a background process they can't see.
- Read progress from the log file instead of polling the process. Each frame has one line: time, frame, seconds, average, progress.
- After a stop: fix the cause, run the same .bat again. Resume continues where it stopped.

## Re-render passes

When a unit changes after rendering, work out which frames changed. Render a few frames before and after the edit and compare them with the old renders, then list the changed ranges in the notes ("safe re-render range: 124–597"). Render them with `FRAME_LIST` and `RESUME=0`.

## Render queues

`render_queue.bat` calls each unit's own script with `NO_PAUSE=1`, retries a unit that stops with an error, rests between units and writes its own log. All settings stay in the units' scripts; the queue only decides the order.

## cmd pitfalls (if you edit the scripts)

- Inside a parenthesised `if (...)` / `for (...)` block, literal `(` `)` must be escaped `^(` `^)`, even inside `echo`. Unescaped ones end the block silently. `render_safe.bat` avoids most blocks by using `goto` labels; keep it that way.
- `%VAR%` inside a block is expanded once, when the block is read; use `!VAR!` for values that change inside it. Paths with `(` (like `Program Files (x86)`) break blocks when expanded with `%`: keep path commands outside blocks.
- `%` in `echo` text is written `%%`.
- Timing is integer centiseconds (`:get_cs`); add 8 640 000 when a frame crosses midnight. Convert to h/m via minutes first.
- `if errorlevel 1` means "1 or more", checked when the line runs.
- Don't use `timeout /t` for waits: it exits at once when the script has no console input (started by an agent, piped, some queues), so cool-downs silently vanish. The templates wait with `ping -n <seconds+1> 127.0.0.1 >nul`.

## Tested

The templates were tested on Nov 28, 2026 (Blender 5.2, Windows 11, CPU, a 64-px scene): a full run with batches and cool-downs; a fake playblast detected and re-rendered; resume skipping finished frames; `FRAME_LIST` with `RESUME=0` through the watchdog with factory startup; and a forced watchdog timeout, which killed, retried and stopped the script with exit code 1 and a log line. The GPU device path wasn't tested with these exact files (a final render was using the GPU); it's the same code the film's renders used.
